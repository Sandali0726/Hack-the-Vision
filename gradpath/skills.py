"""PERSON B: compare a resume with a target job."""
from gradpath.contracts import SkillsResult


def list_jobs() -> list[str]:
    """Return the job titles the app supports (about 10)."""
    raise NotImplementedError("Person B: list the supported jobs")


def find_gaps(resume_text: str, job_title: str) -> SkillsResult:
    """Return the skills found in the resume and the ranked missing ones.

    Raise ValueError if the job title is not supported.
    """
    raise NotImplementedError("Person B: find the skill gaps")
