"""Split the student's weekly hours between study and career.

The rule and the reasons behind it are in docs/DOCUMENTATION.md, "Planner".
"""
import math

from gradpath.contracts import PlanItem, RiskResult, Session, SkillsResult
from gradpath.resources import small_goal

MIN_STUDY_SHARE = 0.30  # study share at 0% risk
EXTRA_STUDY_SHARE = 0.50  # added as risk rises to 100%, so the most is 80%
HOURS_PER_ACTIVITY = 2  # add a second activity only when there is time for it
MAX_ACTIVITIES = 2  # of each kind
SESSION_HOURS = 1.5  # aim for sessions of about this length
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]  # Sunday off

# What to do across an activity's sessions, from first to last.
STUDY_TASKS = [
    "Answer practice questions without your notes",
    "Go over your mistakes and fill the gaps",
    "Retry the questions you got wrong",
]
SHORT_STUDY = {  # with fewer than three sessions, still reach the retry
    1: ["Answer practice questions without your notes, then retry the ones you got wrong"],
    2: ["Answer practice questions without your notes",
        "Go over your mistakes, then retry the questions you got wrong"],
}
PROJECT_TASKS = ["Plan the project", "Build the main part", "Write it up for your portfolio"]
SHORT_PROJECT = {  # with fewer than three sessions, still finish with something to show
    1: ["Build one small part and write it up for your portfolio"],
    2: ["Plan the project and build the main part", "Write it up for your portfolio"],
}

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
    """Split hours evenly in half-hour blocks. Earlier ones get any extra."""
    blocks, extra = divmod(int(hours * 2), count)
    shares = [(blocks + (i < extra)) / 2 for i in range(count)]
    shares[0] += hours - sum(shares)  # only if hours is not a whole half hour
    return shares


def _study_choices(risk: RiskResult) -> list[tuple[str, str, None]]:
    """Activities for the factors that raise the risk, strongest first."""
    choices = [
        (*STUDY_ACTIVITIES[f.label], None)
        for f in risk.factors
        if f.impact > 0 and f.label in STUDY_ACTIVITIES
    ]
    return choices or [(*GENERAL_STUDY, None)]


def _career_choices(skills: SkillsResult) -> list[tuple[str, str, str | None]]:
    """The most important missing skills, or a project if none are missing."""
    if not skills.gaps:
        used = " and ".join(skills.matched[:2])
        return [(
            f"Build a portfolio project using {used}" if used else "Build a portfolio project",
            "You already have the skills we checked for this job. A project helps you prove it.",
            None,
        )]
    reasons = [
        "The most important skill you are missing for this job.",
        "The next most important skill you are missing for this job.",
    ]
    return [(f"Learn {gap.skill}", reason, gap.skill) for gap, reason in zip(skills.gaps, reasons)]


def _make_items(category: str, choices: list[tuple], hours: float) -> list[PlanItem]:
    if hours <= 0:
        return []
    chosen = choices[:_activity_count(hours)]
    return [
        PlanItem(category, activity, share, reason, skill)
        for (activity, reason, skill), share in zip(chosen, _share_hours(hours, len(chosen)))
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
    if weekly_hours >= 1:
        # Rounding must not remove study or career completely.
        study_hours = min(max(study_hours, 0.5), weekly_hours - 0.5)
    career_hours = weekly_hours - study_hours

    return _make_items("study", _study_choices(risk), study_hours) + _make_items(
        "career", _career_choices(skills), career_hours
    )


def _skill_tasks(skill: str, count: int) -> list[str]:
    """One task per session. The last one always reaches the skill's small goal."""
    goal = small_goal(skill)
    if count == 1:
        return [f"Follow a beginner lesson, then {goal[0].lower()}{goal[1:]}"]
    lessons = math.ceil(count / 3)
    return ["Follow a beginner lesson"] * lessons + [
        "Do practice exercises"] * (count - lessons - 1) + [goal]


def make_schedule(plan: list[PlanItem]) -> list[Session]:
    """Spread each activity over different days, because spacing helps learning."""
    load = dict.fromkeys(DAYS, 0.0)
    sessions = []
    for item in plan:
        count = min(len(DAYS), math.ceil(item.hours / SESSION_HOURS))
        lengths = _share_hours(item.hours, count)

        # Space the days evenly, starting wherever keeps the busiest day lightest.
        options = [
            sorted(
                (DAYS[(start + i * len(DAYS) // count) % len(DAYS)] for i in range(count)),
                key=DAYS.index,
            )
            for start in range(len(DAYS))
        ]
        days = min(options, key=lambda o: max(load[d] + h for d, h in zip(o, lengths)))

        if item.skill:
            tasks = _skill_tasks(item.skill, count)
        else:
            short, full = ((SHORT_STUDY, STUDY_TASKS) if item.category == "study"
                           else (SHORT_PROJECT, PROJECT_TASKS))
            tasks = short.get(count, full)
        for i, (day, hours) in enumerate(zip(days, lengths)):
            load[day] += hours
            task = tasks[i * len(tasks) // count]
            sessions.append(Session(day, item.category, item.activity, task, hours))
    return sorted(sessions, key=lambda s: DAYS.index(s.day))
