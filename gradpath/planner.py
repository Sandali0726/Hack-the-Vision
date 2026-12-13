"""PERSON C: split the student's weekly hours between study and career.

The rule and the reasons behind it are in docs/TASKS.md, "Planning rule".
"""
import math

from gradpath.contracts import PlanItem, RiskResult, SkillsResult

MIN_STUDY_SHARE = 0.30  # study share at 0% risk
EXTRA_STUDY_SHARE = 0.50  # added as risk rises to 100%, so the most is 80%
HOURS_PER_ACTIVITY = 2  # add a second activity only when there is time for it
MAX_ACTIVITIES = 2  # of each kind
MAX_SESSIONS = 6

# Risk factor -> (activity, reason). Only factors a student can work on now.
# Factors about the past, such as admission grade, are left out on purpose.
STUDY_ACTIVITIES = {
    "Share of units passed": (
        "Take practice tests for the units you have not passed",
        "You passed a smaller share of your units than the typical student in our data.",
    ),
    "First-semester average": (
        "Practise past questions in your lowest-graded unit",
        "Your first-semester average is below the typical student's in our data.",
    ),
}
GENERAL_STUDY = (
    "Test yourself on this week's classes",
    "Regular self-testing is one of the best-supported ways to study.",
)


def _activity_count(hours: float) -> int:
    """One activity for every 2 hours, at least 1 and at most 2."""
    return max(1, min(MAX_ACTIVITIES, int(hours // HOURS_PER_ACTIVITY)))


def _share_hours(hours: float, count: int) -> list[float]:
    """Split hours into half-hour blocks. The first activity gets any extra."""
    blocks = int(hours * 2)
    shares = [(blocks // count) / 2] * count
    shares[0] = hours - sum(shares[1:])
    return shares


def _with_sessions(activity: str, hours: float) -> str:
    """Suggest several short sessions, because spreading study out works better."""
    sessions = min(MAX_SESSIONS, math.ceil(hours / 1.5))
    if sessions == 1:
        return f"{activity} (1 session)"
    return f"{activity} ({sessions} sessions on different days)"


def _study_choices(risk: RiskResult) -> list[tuple[str, str]]:
    """Activities for the factors that raise the risk, strongest first."""
    choices = [
        STUDY_ACTIVITIES[f.label]
        for f in risk.factors
        if f.impact > 0 and f.label in STUDY_ACTIVITIES
    ]
    return choices or [GENERAL_STUDY]


def _career_choices(skills: SkillsResult) -> list[tuple[str, str]]:
    """The most important missing skills, or a project if none are missing."""
    if not skills.gaps:
        used = " and ".join(skills.matched[:2])
        return [(
            f"Build a portfolio project using {used}" if used else "Build a portfolio project",
            "You already have the skills we checked for this job. A project helps you prove it.",
        )]
    reasons = [
        "The most important skill you are missing for this job.",
        "The next most important skill you are missing for this job.",
    ]
    return [(f"Learn {gap.skill}", reason) for gap, reason in zip(skills.gaps, reasons)]


def _make_items(category: str, choices: list[tuple[str, str]], hours: float) -> list[PlanItem]:
    if hours <= 0:
        return []
    chosen = choices[:_activity_count(hours)]
    return [
        PlanItem(category, _with_sessions(activity, share), share, reason)
        for (activity, reason), share in zip(chosen, _share_hours(hours, len(chosen)))
    ]


def build_plan(
    risk: RiskResult, skills: SkillsResult, weekly_hours: float
) -> list[PlanItem]:
    """Return a plan whose hours add up to weekly_hours.

    Higher risk must never mean fewer study hours.
    Raise ValueError if weekly_hours is not positive.
    """
    if weekly_hours <= 0:
        raise ValueError("Weekly hours must be more than zero.")

    study_share = MIN_STUDY_SHARE + EXTRA_STUDY_SHARE * risk.probability
    study_hours = min(weekly_hours, round(weekly_hours * study_share * 2) / 2)
    career_hours = weekly_hours - study_hours

    return _make_items("study", _study_choices(risk), study_hours) + _make_items(
        "career", _career_choices(skills), career_hours
    )
