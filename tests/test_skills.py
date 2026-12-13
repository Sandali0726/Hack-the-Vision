import pytest

from gradpath import skills
from gradpath.data import SOFTWARE_SKILLS_CSV
from gradpath.skill_names import SKILLS, UMBRELLAS


@pytest.mark.parametrize("text, expected", [
    ("Skills: Python, R.", {"Python", "R"}),
    ("C/C++", {"C", "C++"}),
    ("Microservices written in Go", {"Go"}),
    ("Advanced Excel skills", {"Excel"}),
    ("Excel spreadsheets for budgets", {"Excel"}),
    ("Built UIs with React", {"React", "JavaScript"}),
    ("Node.js/Express", {"Node.js", "JavaScript"}),
    ("SQL-based reporting", {"SQL"}),
    ("No-SQL databases", {"NoSQL"}),
    ("Python3.11", {"Python"}),
    ("No experience with Docker, but I use Git daily", {"Git"}),
    ("Interested in learning Rust. Skilled in Python.", {"Python"}),
])
def test_real_skills_are_found(text, expected):
    assert skills.find_skills(text) == expected


@pytest.mark.parametrize("text", [
    "",
    "JavaScripting is not a word",
    "Vitamin C supplements and R&D work",
    "Grade: C",
    "We go live every Friday. Go Team!",
    "R. Perera was my supervisor",
    "R-squared of 0.9",
    "Access to cloud systems. Outlook on life is good.",
    "Excel in teamwork and leadership",
    "React quickly under pressure",
    "Graduated Spring 2024",
    "Spring internship at a bank",
    "A normal workday starts early",
    "I have no experience in Python, Java or SQL.",
    "I do not know Python",
    "someone@docker.example and https://example.com/python",
])
def test_ordinary_words_are_not_skills(text):
    assert skills.find_skills(text) == set()


needs_data = pytest.mark.skipif(not SOFTWARE_SKILLS_CSV.exists(), reason="Data not downloaded")


@needs_data
@pytest.mark.parametrize("job", skills.JOBS)
def test_every_job_has_named_and_ranked_skills(job):
    scores = list(skills.job_skills(job).values())
    assert len(scores) >= 5
    assert scores == sorted(scores, reverse=True)
    assert all(0 <= s <= 1 for s in scores)


@needs_data
def test_job_tools_rank_above_office_basics():
    ranked = list(skills.job_skills("Accountants and Auditors"))
    assert ranked.index("QuickBooks") < ranked.index("PowerPoint")


@needs_data
def test_matched_and_missing_skills_cover_the_job():
    job = "Data Scientists"
    result = skills.find_gaps("Python, SQL", job)
    assert set(result.matched) == {"Python", "SQL"}
    assert set(result.matched) | {g.skill for g in result.gaps} == set(skills.job_skills(job))


def test_shown_names_are_unique():
    names = [shown for shown, _ in SKILLS.values()]
    assert len(names) == len(set(names))
    assert not UMBRELLAS & set(SKILLS)
