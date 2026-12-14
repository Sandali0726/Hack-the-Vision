"""Dropout-risk model.

Train and evaluate with: python -m gradpath.risk
"""
import json
from functools import lru_cache

import joblib
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, average_precision_score, brier_score_loss, confusion_matrix,
    f1_score, precision_recall_curve, precision_score, recall_score, roc_auc_score,
)
from sklearn.model_selection import (
    RepeatedStratifiedKFold, StratifiedKFold, cross_val_predict, cross_validate,
    train_test_split,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from gradpath.contracts import Factor, RiskResult, StudentInput
from gradpath.data import FEATURES, MODEL_FILE, ROOT, TARGET, load_students

SEED = 42
RESULTS = ROOT / "docs" / "results"

# The lowest pass is about 10 out of 20. In the data, an average of 0 always
# means "passed nothing", not a real mark of 0. The pass share already covers
# that, so those students get a neutral grade here instead of an extreme one.
PASS_MARK = 10.0

# Model input -> name shown to the student. The planner may rely on these names.
LABELS = {
    "pass_share": "Share of units passed",
    "average": "First-semester average",
    "enrolled": "Number of units taken",
    "assessments_per_unit": "Assessments taken per unit",
    "unassessed_share": "Units without an assessment",
    "credited_share": "Units credited from earlier study",
    "admission": "Admission grade",
    "previous": "Previous grade",
}

MAX_FACTORS = 4
MIN_IMPACT = 0.05  # smaller effects are too weak to be worth showing


def build_features(raw: pd.DataFrame) -> pd.DataFrame:
    """Turn StudentInput-style columns into the model's inputs."""
    enrolled = raw["units_enrolled"]
    return pd.DataFrame(
        {
            "pass_share": raw["units_approved"] / enrolled,
            "average": raw["units_grade"].where(raw["units_approved"] > 0, PASS_MARK),
            "enrolled": enrolled,
            "assessments_per_unit": raw["units_evaluations"] / enrolled,
            "unassessed_share": raw["units_without_evaluations"] / enrolled,
            "credited_share": raw["units_credited"] / enrolled,
            "admission": raw["admission_grade"],
            "previous": raw["previous_grade"],
        }
    ).astype(float)


def _logistic():
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))


def _forest():
    return RandomForestClassifier(
        n_estimators=400, min_samples_leaf=10, random_state=SEED
    )


def _scores(y, probability, threshold) -> dict:
    flagged = probability >= threshold
    return {
        "students": int(len(y)),
        "dropouts": int(y.sum()),
        "accuracy": accuracy_score(y, flagged),
        "precision": precision_score(y, flagged, zero_division=0),
        "recall": recall_score(y, flagged),
        "f1": f1_score(y, flagged),
        "roc_auc": roc_auc_score(y, probability),
        "average_precision": average_precision_score(y, probability),
        "brier": brier_score_loss(y, probability),
    }


def _bootstrap_interval(y, probability, metric, rounds=2000) -> list[float]:
    """95% range for a test score, from resampling the test students."""
    rng = np.random.default_rng(SEED)
    y, probability = np.asarray(y), np.asarray(probability)
    values = []
    for _ in range(rounds):
        i = rng.integers(0, len(y), len(y))
        values.append(metric(y[i], probability[i]))
    return [float(v) for v in np.percentile(values, [2.5, 97.5])]


def _share_interval(hits: int, total: int) -> list[float] | None:
    """95% range for a share (Wilson), which also suits small groups."""
    if total == 0:
        return None
    z, share = 1.96, hits / total
    middle = share + z**2 / (2 * total)
    spread = z * np.sqrt(share * (1 - share) / total + z**2 / (4 * total**2))
    return [float((middle + sign * spread) / (1 + z**2 / total)) for sign in (-1, 1)]


def _group_errors(people, y, flagged) -> list[dict]:
    """Recall and false alarms per group. These columns are never model inputs."""
    groups = {
        "Women": people["Gender"] == 0,
        "Men": people["Gender"] == 1,
        "Aged 25 or under": people["Age at enrollment"] <= 25,
        "Aged over 25": people["Age at enrollment"] > 25,
        "Local": people["International"] == 0,
        "International": people["International"] == 1,
    }
    rows = []
    for name, mask in groups.items():
        dropped, stayed = mask & (y == 1), mask & (y == 0)
        rows.append(
            {
                "group": name,
                "students": int(mask.sum()),
                "dropouts": int(dropped.sum()),
                "recall": float(flagged[dropped].mean()) if dropped.any() else None,
                "recall_95": _share_interval(int(flagged[dropped].sum()), int(dropped.sum())),
                "false_alarm_rate": float(flagged[stayed].mean()) if stayed.any() else None,
            }
        )
    return rows


def _save_charts(y, probability, threshold) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sklearn.calibration import calibration_curve
    from sklearn.metrics import ConfusionMatrixDisplay

    fig, ax = plt.subplots(figsize=(5, 4))
    ConfusionMatrixDisplay.from_predictions(
        y, probability >= threshold, display_labels=["Did not drop out", "Dropped out"],
        cmap="Blues", colorbar=False, ax=ax,
    )
    ax.set(xlabel="Model's prediction", ylabel="What happened", title="Test students")
    fig.tight_layout()
    fig.savefig(RESULTS / "confusion_matrix.png", dpi=150)
    plt.close(fig)

    actual, predicted = calibration_curve(y, probability, n_bins=8, strategy="quantile")
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.plot([0, 1], [0, 1], "--", color="grey", label="Perfect match")
    ax.plot(predicted, actual, "o-", color="#1f5fa8", label="GradPath")
    ax.set(xlabel="Predicted risk", ylabel="Share who dropped out",
           title="Can the percentage be trusted?")
    ax.legend()
    fig.tight_layout()
    fig.savefig(RESULTS / "calibration.png", dpi=150)
    plt.close(fig)


def split_students():
    """Return X_train, X_test, y_train, y_test, all students used, and how many were left out."""
    data = load_students()
    taking_units = data[FEATURES["units_enrolled"]] > 0
    excluded = int((~taking_units).sum())
    data = data[taking_units]  # no first-semester results to learn from otherwise

    raw = data[list(FEATURES.values())].rename(columns={v: k for k, v in FEATURES.items()})
    y = (data[TARGET] == "Dropout").astype(int)
    split = train_test_split(
        build_features(raw), y, test_size=0.2, stratify=y, random_state=SEED
    )
    return *split, data, excluded


def train() -> dict:
    """Compare models, train the chosen one, test it once and save everything."""
    X_train, X_test, y_train, y_test, data, excluded = split_students()

    # 1. Compare models using training students only.
    folds = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=SEED)
    comparison = {}
    for name, model in {"Logistic regression": _logistic(), "Random forest": _forest()}.items():
        cv = cross_validate(
            model, X_train, y_train, cv=folds, scoring=["roc_auc", "average_precision"]
        )
        comparison[name] = {
            "roc_auc": float(cv["test_roc_auc"].mean()),
            "roc_auc_std": float(cv["test_roc_auc"].std()),
            "average_precision": float(cv["test_average_precision"].mean()),
        }

    # 2. Choose the warning level with the best F1, still on training students.
    held_out = cross_val_predict(
        _logistic(), X_train, y_train, method="predict_proba",
        cv=StratifiedKFold(5, shuffle=True, random_state=SEED),
    )[:, 1]
    precision, recall, levels = precision_recall_curve(y_train, held_out)
    f1 = 2 * precision * recall / np.maximum(precision + recall, 1e-12)
    threshold = float(levels[np.argmax(f1[:-1])])

    # 3. Train the final model, then use the test students once.
    model = _logistic().fit(X_train, y_train)
    probability = model.predict_proba(X_test)[:, 1]
    flagged = pd.Series(probability >= threshold, index=y_test.index)
    baseline = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
    passed_some = (X_test["pass_share"] > 0).to_numpy()

    tn, fp, fn, tp = confusion_matrix(y_test, flagged).ravel()
    results = {
        "excluded_no_units": excluded,
        "training_students": int(len(y_train)),
        "threshold": threshold,
        "cross_validation": comparison,
        "baseline_accuracy": float(baseline.score(X_test, y_test)),
        "test": _scores(y_test, probability, threshold),
        "test_roc_auc_95": _bootstrap_interval(y_test, probability, roc_auc_score),
        "test_recall_95": _bootstrap_interval(
            y_test, probability, lambda a, p: recall_score(a, p >= threshold)
        ),
        "confusion": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
        "test_passed_some_units": _scores(
            y_test[passed_some], probability[passed_some], threshold
        ),
        "groups": _group_errors(data.loc[y_test.index], y_test, flagged),
        "coefficients": dict(zip(X_train.columns, model[-1].coef_[0].tolist())),
    }

    MODEL_FILE.parent.mkdir(exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": model,
            "threshold": threshold,
            "low": X_train.min().to_dict(),
            "high": X_train.max().to_dict(),
        },
        MODEL_FILE,
    )
    _load.cache_clear()
    (RESULTS / "risk_metrics.json").write_text(json.dumps(results, indent=2))
    _save_charts(y_test, probability, threshold)
    return results


@lru_cache(maxsize=1)
def _load() -> dict:
    if not MODEL_FILE.exists():
        raise FileNotFoundError("The risk model is missing. Run: python -m gradpath.risk")
    return joblib.load(MODEL_FILE)


def _check(student: StudentInput) -> None:
    """Reject results that no student in the dataset has.

    Two rules are left out on purpose, because some real students break them:
    passed plus unassessed units can be more than enrolled, and a student can
    pass fewer units than were credited.
    """
    if student.units_enrolled == 0:
        raise ValueError("Enter at least one enrolled unit.")
    if student.units_approved > student.units_enrolled:
        raise ValueError("Units passed cannot be more than units enrolled.")
    if student.units_evaluations < student.units_approved:
        raise ValueError("Assessments taken cannot be fewer than units passed.")
    if student.units_without_evaluations > student.units_enrolled:
        raise ValueError("Units without an assessment cannot be more than units enrolled.")
    if student.units_credited > student.units_enrolled:
        raise ValueError("Units credited cannot be more than units enrolled.")
    if student.units_approved > 0 and student.units_grade == 0:
        raise ValueError("Enter your first-semester average.")
    if student.units_approved == 0 and student.units_grade > 0:
        raise ValueError("Enter 0 as your average if you passed no units. "
                         "The average covers only the units you passed.")


def _student_features(student: StudentInput) -> pd.DataFrame:
    return build_features(pd.DataFrame([{name: getattr(student, name) for name in FEATURES}]))


def warning_level() -> float:
    """Return the risk at which a student counts as flagged."""
    return _load()["threshold"]


def training_size() -> int:
    """Return how many students the model learned from."""
    return int(_load()["model"][0].n_samples_seen_)


def unusual_inputs(student: StudentInput) -> list[str]:
    """Return the inputs outside the range seen in training."""
    _check(student)
    saved, X = _load(), _student_features(student).iloc[0]
    return [LABELS[c] for c in X.index if not saved["low"][c] <= X[c] <= saved["high"][c]]


def compare_to_typical(student: StudentInput) -> dict[str, tuple[str, str]]:
    """Return {factor: (this student's value, average training student's value)}."""
    _check(student)
    X = _student_features(student).iloc[0]
    typical = dict(zip(X.index, _load()["model"][0].mean_))

    def show(column, value):
        return f"{value:.0%}" if column.endswith("_share") else f"{value:.1f}"

    rows = {LABELS[c]: (show(c, X[c]), show(c, typical[c])) for c in X.index}
    if student.units_approved == 0:
        rows[LABELS["average"]] = ("No units passed", show("average", typical["average"]))
    return rows


def predict_risk(student: StudentInput) -> RiskResult:
    """Return the dropout risk and the strongest factors behind it.

    Each impact compares this student with the average training student.
    Positive raises the risk, negative lowers it (in log-odds).
    """
    _check(student)
    saved = _load()
    # Keep inputs inside the range the model has seen. See unusual_inputs().
    X = _student_features(student).clip(saved["low"], saved["high"], axis=1)

    scaler, logistic = saved["model"]
    impacts = logistic.coef_[0] * scaler.transform(X)[0]
    factors = sorted(
        (Factor(LABELS[c], float(i)) for c, i in zip(X.columns, impacts)),
        key=lambda f: abs(f.impact),
        reverse=True,
    )
    shown = [f for f in factors if abs(f.impact) >= MIN_IMPACT][:MAX_FACTORS]
    return RiskResult(float(saved["model"].predict_proba(X)[0, 1]), shown or factors[:1])


if __name__ == "__main__":
    print(json.dumps(train(), indent=2))
