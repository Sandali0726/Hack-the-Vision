"""Dataset locations, column choices and loaders."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
STUDENTS_CSV = RAW / "students.csv"
OCCUPATIONS_CSV = RAW / "occupation_data.csv"
SOFTWARE_SKILLS_CSV = RAW / "software_skills.csv"
MODEL_FILE = ROOT / "models" / "risk_model.joblib"

TARGET = "Target"

# StudentInput field -> dataset column. These are the model's inputs.
FEATURES = {
    "admission_grade": "Admission grade",
    "previous_grade": "Previous qualification (grade)",
    "units_credited": "Curricular units 1st sem (credited)",
    "units_enrolled": "Curricular units 1st sem (enrolled)",
    "units_evaluations": "Curricular units 1st sem (evaluations)",
    "units_approved": "Curricular units 1st sem (approved)",
    "units_grade": "Curricular units 1st sem (grade)",
    "units_without_evaluations": "Curricular units 1st sem (without evaluations)",
}

# Never model inputs. Use them only to check whether errors differ by group.
FAIRNESS_COLUMNS = ["Gender", "Age at enrollment", "International"]

# Left out because the timing is unclear: a student who has already left may
# stop paying, so these could reveal the answer instead of predicting it.
POSSIBLE_LEAKAGE = ["Tuition fees up to date", "Debtor"]


def _require(path: Path) -> Path:
    if not path.exists():
        raise FileNotFoundError(
            f"{path.name} is missing. Run: python scripts/download_data.py"
        )
    return path


def load_students() -> pd.DataFrame:
    df = pd.read_csv(_require(STUDENTS_CSV), sep=None, engine="python")
    df.columns = df.columns.str.strip()
    missing = [c for c in [*FEATURES.values(), TARGET] if c not in df.columns]
    if missing:
        raise ValueError(f"Student data is missing columns: {missing}")
    return df


def load_occupations() -> pd.DataFrame:
    return pd.read_csv(_require(OCCUPATIONS_CSV))


def load_software_skills() -> pd.DataFrame:
    return pd.read_csv(_require(SOFTWARE_SKILLS_CSV))
