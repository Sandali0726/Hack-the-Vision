"""Checks each part against the shared rules. Skipped if the data or model is missing."""
import pytest

from gradpath import planner, risk, skills
from gradpath.contracts import (
    Factor, PlanItem, RiskResult, SkillGap, SkillsResult, StudentInput,
)

STRONG = dict(
    admission_grade=150, previous_grade=150, units_credited=0, units_enrolled=6,
    units_evaluations=6, units_approved=6, units_grade=16, units_without_evaluations=0,
)
WEAK = {**STRONG, "units_approved": 0, "units_grade": 0}
SKILLS = SkillsResult(["Python"], [SkillGap("SQL", 0.9), SkillGap("Docker", 0.5)])


def built(func, *args):
    try:
        return func(*args)
    except NotImplementedError as e:
        pytest.skip(str(e))
    except FileNotFoundError as e:
        pytest.skip(str(e))


def test_bad_input_is_rejected():
    with pytest.raises(ValueError):
        StudentInput(**{**STRONG, "units_grade": 25})
    with pytest.raises(ValueError):
        RiskResult(1.2, [])
    with pytest.raises(ValueError):
        PlanItem("sleep", "Nap", 1, "Tired")


def test_failing_student_has_higher_risk():
    weak = built(risk.predict_risk, StudentInput(**WEAK))
    strong = built(risk.predict_risk, StudentInput(**STRONG))
    assert weak.probability > strong.probability
    impacts = [abs(f.impact) for f in weak.factors]
    assert impacts and impacts == sorted(impacts, reverse=True)


def test_skill_gaps_are_ranked():
    job = built(skills.list_jobs)[0]
    result = built(skills.find_gaps, "", job)
    assert result.matched == []
    scores = [g.importance for g in result.gaps]
    assert scores and scores == sorted(scores, reverse=True)


def test_unknown_job_is_rejected():
    built(skills.list_jobs)
    with pytest.raises(ValueError):
        built(skills.find_gaps, "Python", "Not a real job")


@pytest.mark.parametrize("hours", [1, 7, 10, 40])
def test_plan_uses_exactly_the_available_hours(hours):
    for p in (0.0, 0.5, 1.0):
        plan = built(planner.build_plan, RiskResult(p, [Factor("Units passed", 0.4)]), SKILLS, hours)
        assert sum(i.hours for i in plan) == pytest.approx(hours)


def test_higher_risk_never_means_less_study():
    study = []
    for p in (0.0, 0.25, 0.5, 0.75, 1.0):
        plan = built(planner.build_plan, RiskResult(p, []), SKILLS, 10)
        study.append(sum(i.hours for i in plan if i.category == "study"))
    assert study == sorted(study) and study[-1] > study[0]


def test_plan_rejects_zero_hours():
    built(planner.build_plan, RiskResult(0.5, []), SKILLS, 10)
    with pytest.raises(ValueError):
        planner.build_plan(RiskResult(0.5, []), SKILLS, 0)
