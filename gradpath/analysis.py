"""Runs every part for one student. The web app only shows the result."""
from dataclasses import dataclass, replace

from gradpath import planner, risk, skills
from gradpath.contracts import (
    JobMatch, PlanItem, RiskResult, Session, SkillsResult, StudentInput,
)


@dataclass(frozen=True)
class Analysis:
    job: str
    risk: RiskResult
    warning_level: float
    unusual: list[str]
    compare: dict[str, tuple[str, str]]
    skills: SkillsResult
    careers: list[JobMatch]
    plan: list[PlanItem]
    schedule: list[Session]


def hours_for(plan: list[PlanItem], category: str) -> float:
    return sum(item.hours for item in plan if item.category == category)


def analyse(student: StudentInput, found: set[str], job: str, hours: float) -> Analysis:
    """Return all results. Raises ValueError if the answers cannot be right."""
    risk_result = risk.predict_risk(student)
    skills_result = skills.compare_skills(found, job)
    plan = planner.build_plan(risk_result, skills_result, hours)
    return Analysis(
        job=job,
        risk=risk_result,
        warning_level=risk.warning_level(),
        unusual=risk.unusual_inputs(student),
        compare=risk.compare_to_typical(student),
        skills=skills_result,
        careers=skills.recommend_jobs(found),
        plan=plan,
        schedule=planner.make_schedule(plan),
    )


def what_if(student: StudentInput, units_passed: int, average: float) -> StudentInput:
    """Return the same student with a different first semester."""
    return replace(
        student,
        units_approved=units_passed,
        units_grade=average if units_passed else 0.0,
        # Passing a unit needs at least one assessment.
        units_evaluations=max(student.units_evaluations, units_passed),
    )
