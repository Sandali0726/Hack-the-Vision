"""PERSON C: split the student's weekly hours between study and career."""
from gradpath.contracts import PlanItem, RiskResult, SkillsResult


def build_plan(
    risk: RiskResult, skills: SkillsResult, weekly_hours: float
) -> list[PlanItem]:
    """Return a plan whose hours add up to weekly_hours.

    Higher risk must never mean fewer study hours.
    Raise ValueError if weekly_hours is not positive.
    """
    raise NotImplementedError("Person C: build the weekly plan")
