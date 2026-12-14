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


@needs_data
@pytest.mark.parametrize("resume, job", [
    ("Python, SQL, R, Tableau", "Data Scientists"),
    ("AutoCAD, Civil 3D, MicroStation", "Civil Engineers"),
    ("Photoshop, Illustrator, Figma", "Graphic Designers"),
])
def test_careers_fit_the_resume(resume, job):
    assert skills.recommend_jobs(skills.find_skills(resume))[0].job == job


@needs_data
@pytest.mark.parametrize("resume", ["", "I like music", "Excel, PowerPoint and Outlook"])
def test_no_career_is_suggested_without_job_skills(resume):
    assert skills.recommend_jobs(skills.find_skills(resume)) == []


@needs_data
def test_one_shared_skill_is_not_enough_for_a_second_career():
    jobs = [m.job for m in skills.recommend_jobs(skills.find_skills("Python (pandas), SQL, Excel"))]
    assert jobs[0] == "Data Scientists"
    assert "Mechanical Engineers" not in jobs


@pytest.mark.parametrize("resume, skill", [
    ("Built with Spring\nBoot", "Spring Boot"), ("Premiere and After\nEffects", "After Effects"),
])
def test_skills_split_over_two_lines_are_found(resume, skill):
    assert skill in skills.find_skills(resume)


@pytest.mark.parametrize("resume, expected", [
    ("I haven't used SAP yet, but I know QuickBooks", {"QuickBooks"}),
    ("havent used sap yet", set()),
    ("Has never worked with tools such as Splunk. Uses Linux.", {"Linux"}),
    ("Lacks practical experience with Kubernetes", set()),
    ("Still learning Figma; confident in Canva", {"Canva"}),
    ("I have never missed a deadline and I use Tableau", {"Tableau"}),
    ("I do not have a degree, I taught myself PHP", {"PHP"}),
])
def test_skills_a_student_lacks_are_not_counted(resume, expected):
    assert skills.find_skills(resume) == expected


def test_lacked_skills_stress_test_does_not_get_worse():
    results = skills.evaluate_missing_skills()
    assert results["practice"]["wrongly_credited"] == 0
    assert results["held_back"]["wrongly_credited"] <= 5
    assert results["held_back"]["wrongly_removed"] <= 2
