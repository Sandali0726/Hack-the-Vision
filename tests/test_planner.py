"""Checks the planner against the rule in docs/DOCUMENTATION.md."""
import pytest

from gradpath import planner
from gradpath.contracts import Factor, RiskResult, SkillGap, SkillsResult

GAPS = SkillsResult(
    ["Python"], [SkillGap("SQL", 0.9), SkillGap("Docker", 0.7), SkillGap("Git", 0.6)]
)
NO_GAPS = SkillsResult(["Python", "SQL"], [])


def plan(probability, hours, skills=GAPS, factors=()):
    try:
        return planner.build_plan(RiskResult(probability, list(factors)), skills, hours)
    except NotImplementedError as e:
        pytest.skip(str(e))


def hours_for(items, category):
    return sum(i.hours for i in items if i.category == category)


@pytest.mark.parametrize("probability, study", [(0, 3), (0.5, 5.5), (1, 8)])
def test_step_2_hours_follow_the_rule(probability, study):
    items = plan(probability, 10)
    assert hours_for(items, "study") == pytest.approx(study)
    assert hours_for(items, "career") == pytest.approx(10 - study)


@pytest.mark.parametrize("probability, count", [(0, 2), (0.5, 2), (1, 1)])
def test_step_3_picks_the_right_number_of_top_skills(probability, count):
    career = [i for i in plan(probability, 10) if i.category == "career"]
    assert len(career) == count
    for item, skill in zip(career, ["SQL", "Docker"]):
        assert skill in item.activity


def test_step_3_no_gaps_means_a_portfolio_project():
    career = [i for i in plan(0.2, 10, NO_GAPS) if i.category == "career"]
    assert len(career) == 1
    assert "project" in career[0].activity.lower()


def test_step_3_study_activity_depends_on_the_risk_factors():
    units = plan(0.6, 10, factors=[Factor("Share of units passed", 1.0)])
    average = plan(0.6, 10, factors=[Factor("First-semester average", 0.5)])
    first_study = [next(i.activity for i in p if i.category == "study") for p in (units, average)]
    assert first_study[0] != first_study[1]


@pytest.mark.parametrize("label", ["Admission grade", "Previous grade"])
def test_step_3_does_not_ask_students_to_change_the_past(label):
    for item in plan(0.6, 10, factors=[Factor(label, 1.0)]):
        assert label.lower() not in item.activity.lower()


@pytest.mark.parametrize("hours", [1, 2, 3, 5, 10, 25, 40])
@pytest.mark.parametrize("probability", [0, 0.33, 0.56, 1])
def test_step_4_hours_are_half_hour_blocks_and_add_up(hours, probability):
    items = plan(probability, hours)
    assert sum(i.hours for i in items) == pytest.approx(hours)
    assert all(float(i.hours * 2).is_integer() for i in items)


def test_every_item_has_a_reason():
    assert all(i.reason.strip() for i in plan(0.6, 10))


@pytest.mark.parametrize("probability", [0, 0.5, 1])
def test_one_free_hour_still_covers_both(probability):
    items = plan(probability, 1)
    assert hours_for(items, "study") == hours_for(items, "career") == 0.5


@pytest.mark.parametrize("hours", [1, 3, 10, 25, 40])
@pytest.mark.parametrize("probability", [0, 0.5, 1])
def test_schedule_matches_the_plan(hours, probability):
    items = plan(probability, hours)
    sessions = planner.make_schedule(items)
    for item in items:
        mine = [s for s in sessions if s.activity == item.activity]
        assert sum(s.hours for s in mine) == pytest.approx(item.hours)
        assert len({s.day for s in mine}) == len(mine)  # never twice in one day
        assert all(s.hours > 0 for s in mine)


@pytest.mark.parametrize("hours", [1, 2, 3, 5, 10, 25, 40])
@pytest.mark.parametrize("probability", [0, 0.33, 0.56, 1])
def test_every_skill_ends_with_its_goal(hours, probability):
    items = plan(probability, hours)
    sessions = planner.make_schedule(items)
    for item in (i for i in items if i.skill):
        tasks = [s.task for s in sessions if s.activity == item.activity]
        assert tasks[0].startswith("Follow a beginner lesson")
        assert planner.small_goal(item.skill).lower() in tasks[-1].lower()


@pytest.mark.parametrize("hours", [1, 2, 3, 5, 10, 25, 40])
def test_every_project_ends_with_a_write_up(hours):
    sessions = planner.make_schedule(plan(0.2, hours, NO_GAPS))
    tasks = [s.task for s in sessions if s.category == "career"]
    assert "write it up" in tasks[-1].lower()


@pytest.mark.parametrize("hours", [1, 2, 3, 4, 5, 6, 8, 10, 25, 40])
@pytest.mark.parametrize("probability", [0, 0.5, 1])
def test_every_study_activity_ends_with_a_retry(hours, probability):
    factors = [Factor("Share of units passed", 1.0), Factor("First-semester average", 0.5)]
    items = plan(probability, hours, factors=factors)
    sessions = planner.make_schedule(items)
    for item in (i for i in items if i.category == "study"):
        tasks = [s.task for s in sessions if s.activity == item.activity]
        assert "retry" in tasks[-1].lower()
