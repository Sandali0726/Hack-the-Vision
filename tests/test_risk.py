import math

import pytest

from gradpath import risk
from gradpath.analysis import what_if
from gradpath.contracts import StudentInput
from gradpath.data import (
    FAIRNESS_COLUMNS, FEATURES, MODEL_FILE, POSSIBLE_LEAKAGE, STUDENTS_CSV, load_students,
)

pytestmark = pytest.mark.skipif(not MODEL_FILE.exists(), reason="Model not trained")

BASE = dict(
    admission_grade=127, previous_grade=133, units_credited=0, units_enrolled=6,
    units_evaluations=8, units_approved=4, units_grade=12, units_without_evaluations=0,
)


def student(**changes):
    return StudentInput(**{**BASE, **changes})


def test_passing_more_units_lowers_risk():
    risks = [risk.predict_risk(student(units_approved=n)).probability for n in range(1, 7)]
    assert risks == sorted(risks, reverse=True)


def test_better_average_lowers_risk():
    low = risk.predict_risk(student(units_grade=10)).probability
    assert risk.predict_risk(student(units_grade=17)).probability < low


@pytest.mark.parametrize("changes", [
    {"units_enrolled": 0, "units_approved": 0},
    {"units_approved": 7},
    {"units_evaluations": 3},
    {"units_grade": 0},
    {"units_credited": 7},
    {"units_approved": 0},  # but with an average above 0
])
def test_impossible_results_are_rejected(changes):
    with pytest.raises(ValueError):
        risk.predict_risk(student(**changes))


def test_factors_add_up_to_the_prediction(monkeypatch):
    monkeypatch.setattr(risk, "MAX_FACTORS", 99)
    monkeypatch.setattr(risk, "MIN_IMPACT", 0)
    result = risk.predict_risk(student())
    score = risk._load()["model"][-1].intercept_[0] + sum(f.impact for f in result.factors)
    assert 1 / (1 + math.exp(-score)) == pytest.approx(result.probability)


def test_no_sensitive_second_semester_or_payment_inputs():
    used = set(FEATURES.values())
    assert not used & set(FAIRNESS_COLUMNS + POSSIBLE_LEAKAGE)
    assert not any("2nd sem" in c for c in used)


def test_more_unassessed_units_than_enrolled_is_rejected():
    student = StudentInput(120, 120, 0, 6, 7, 3, 12.0, 7)
    with pytest.raises(ValueError, match="without an assessment"):
        risk._check(student)


@pytest.mark.skipif(not STUDENTS_CSV.exists(), reason="Data not downloaded")
def test_every_real_student_passes_the_input_checks():
    table = load_students()[list(FEATURES.values())]
    table.columns = list(FEATURES)
    for row in table[table["units_enrolled"] > 0].to_dict("records"):
        risk._check(StudentInput(**row))


@pytest.mark.parametrize("units, average", [(0, 10.0), (1, 10.0), (6, 20.0)])
@pytest.mark.parametrize("start", [
    {}, {"units_approved": 0, "units_grade": 0, "units_evaluations": 0}, {"units_credited": 5},
])
def test_what_if_only_makes_possible_students(start, units, average):
    other = what_if(student(**start), units, average)
    risk._check(other)
    assert (other.units_grade == 0) == (units == 0)
