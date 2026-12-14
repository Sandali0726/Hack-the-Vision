"""Ideas we tried to find less obvious dropouts. Uses training students only.

Run with: python -m gradpath.risk_experiments
"""
import json

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

from gradpath import risk


def _balanced():
    return make_pipeline(
        StandardScaler(), LogisticRegression(max_iter=3000, class_weight="balanced"))


def _interactions():
    return make_pipeline(
        StandardScaler(), PolynomialFeatures(2, include_bias=False), StandardScaler(),
        LogisticRegression(C=0.1, max_iter=5000))


def run() -> dict:
    X, _, y, _, _, _ = risk.split_students()
    passed_some = (X["pass_share"] > 0).to_numpy()
    ideas = {  # name -> (model, train only on students who passed a unit)
        "Current model": (risk._logistic, False),
        "Trained only on students who passed a unit": (risk._logistic, True),
        "More weight on dropouts": (_balanced, False),
        "Factor combinations": (_interactions, False),
        "Random forest": (risk._forest, False),
    }
    folds = list(RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=7).split(X, y))
    results = {}
    for name, (model, only_passed) in ideas.items():
        scores = []
        for train, check in folds:
            if only_passed:
                train = train[passed_some[train]]
            check = check[passed_some[check]]  # score the harder students only
            chance = model().fit(X.iloc[train], y.iloc[train]).predict_proba(X.iloc[check])[:, 1]
            scores.append([roc_auc_score(y.iloc[check], chance),
                           average_precision_score(y.iloc[check], chance)])
        auc, precision = np.mean(scores, axis=0)
        results[name] = {"roc_auc": float(auc), "roc_auc_std": float(np.std(scores, axis=0)[0]),
                         "average_precision": float(precision)}

    chance = cross_val_predict(
        risk._logistic(), X, y, method="predict_proba",
        cv=StratifiedKFold(5, shuffle=True, random_state=risk.SEED))[:, 1]
    levels = {
        f"{level:.3f}": {
            "recall": float(recall_score(y, chance >= level)),
            "precision": float(precision_score(y, chance >= level)),
            "flagged": float((chance >= level).mean()),
        }
        for level in (0.2, 0.25, risk.warning_level(), 0.4)
    }
    return {"students_who_passed_a_unit": results, "warning_levels": levels}


if __name__ == "__main__":
    output = run()
    (risk.RESULTS / "risk_experiments.json").write_text(json.dumps(output, indent=2))
    print(json.dumps(output, indent=2))
