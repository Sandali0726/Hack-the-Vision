"""Shared data shapes. All three members build against these.

Agree as a team before changing anything here: a change affects everyone.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class StudentInput:
    """What the student types in. Grades use the dataset's own scales."""

    admission_grade: float  # 0-200
    previous_grade: float  # 0-200
    units_credited: int
    units_enrolled: int
    units_evaluations: int
    units_approved: int
    units_grade: float  # first-semester average, 0-20
    units_without_evaluations: int

    def __post_init__(self):
        for name in ("admission_grade", "previous_grade"):
            if not 0 <= getattr(self, name) <= 200:
                raise ValueError(f"{name} must be between 0 and 200")
        if not 0 <= self.units_grade <= 20:
            raise ValueError("units_grade must be between 0 and 20")
        for name in (
            "units_credited",
            "units_enrolled",
            "units_evaluations",
            "units_approved",
            "units_without_evaluations",
        ):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} cannot be negative")


@dataclass(frozen=True)
class Factor:
    """One reason behind a prediction. Positive impact raises the risk."""

    label: str
    impact: float


@dataclass(frozen=True)
class RiskResult:
    probability: float  # 0-1, chance of dropout
    factors: list[Factor]  # strongest first

    def __post_init__(self):
        if not 0 <= self.probability <= 1:
            raise ValueError("probability must be between 0 and 1")


@dataclass(frozen=True)
class SkillGap:
    skill: str
    importance: float  # 0-1, how much the target job needs it


@dataclass(frozen=True)
class SkillsResult:
    matched: list[str]
    gaps: list[SkillGap]  # most important first


@dataclass(frozen=True)
class JobMatch:
    job: str
    fit: float  # 0-1, how close the student's skill mix is to the job's
    matched: list[str]
    total: int  # how many skills we check for this job


@dataclass(frozen=True)
class Session:
    """One block of work on one day."""

    day: str
    category: str  # "study" or "career"
    activity: str
    task: str
    hours: float


@dataclass(frozen=True)
class PlanItem:
    category: str  # "study" or "career"
    activity: str
    hours: float
    reason: str
    skill: str | None = None  # set when the activity is learning one skill

    def __post_init__(self):
        if self.category not in ("study", "career"):
            raise ValueError("category must be 'study' or 'career'")
        if self.hours <= 0:
            raise ValueError("hours must be positive")
