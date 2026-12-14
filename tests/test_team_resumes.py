"""Uses made-up resumes in a temporary folder, never the real ones."""
import json

import pytest

from gradpath import team_resumes
from gradpath.data import SOFTWARE_SKILLS_CSV

pytestmark = pytest.mark.skipif(not SOFTWARE_SKILLS_CSV.exists(), reason="Needs the data")
PRIVATE = "Invented text for an automated test."


@pytest.fixture
def folder(tmp_path, monkeypatch):
    def made_up_picks():
        return [{"dataset": "made-up", "id": 100 + i, "job": job, "chosen_from": 1,
                 "text": f"{PRIVATE}\nI use Excel and Python.\nSkills:\nExcel"}
                for i, job in enumerate(team_resumes.PICKS)]

    monkeypatch.setattr(team_resumes, "pick_resumes", made_up_picks)
    monkeypatch.setattr(team_resumes, "FOLDER", tmp_path / "forms")
    monkeypatch.setattr(team_resumes, "RESULTS", tmp_path / "result.json")
    return tmp_path / "forms"


def tick(path, name):
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace(f"[ ] {name}\n", f"[x] {name}\n"), encoding="utf-8")


def tick_all(folder):
    team_resumes.next_step()
    for path in folder.glob("*.txt"):
        tick(path, "Excel" if "[ ] Excel\n" in path.read_text(encoding="utf-8")
             else team_resumes.NONE)


def test_nothing_is_scored_until_every_list_is_ticked(folder):
    assert "resume_10.txt" in team_resumes.next_step()
    tick(folder / "resume_01.txt", "Excel")
    message = team_resumes.next_step()
    assert "resume_01.txt" not in message and "resume_02.txt" in message
    assert not team_resumes.RESULTS.exists()


def test_labels_lock_after_the_first_score(folder):
    tick_all(folder)
    first = team_resumes.next_step("a tester")
    assert "precision" in first
    for path in folder.glob("*.txt"):
        path.write_text(path.read_text(encoding="utf-8").replace("[x]", "[ ]"), encoding="utf-8")
    assert team_resumes.next_step().startswith(first)


def test_resume_text_is_not_published(folder):
    tick_all(folder)
    team_resumes.next_step("a tester")
    assert PRIVATE not in team_resumes.RESULTS.read_text(encoding="utf-8")
    assert len(json.loads(team_resumes.RESULTS.read_text(encoding="utf-8"))["resumes"]) == 10


def test_no_score_without_saying_who_made_the_labels(folder):
    tick_all(folder)
    assert "--labelled-by" in team_resumes.next_step()
    assert not team_resumes.RESULTS.exists()
    team_resumes.next_step("a tester")
    saved = json.loads(team_resumes.RESULTS.read_text(encoding="utf-8"))
    assert saved["labels"]["made_by"] == "a tester"


def test_rerun_scores_again_without_changing_the_saved_result(folder, monkeypatch):
    with pytest.raises(ValueError, match="Nothing has been scored"):
        team_resumes.rerun()
    tick_all(folder)
    team_resumes.next_step("a tester")
    saved = team_resumes.RESULTS.read_bytes()
    assert "matches the saved result" in team_resumes.rerun()
    monkeypatch.setattr(team_resumes.skills, "_exact_name_baseline", lambda text, job: set())
    assert "differs from the saved result" in team_resumes.rerun()
    assert team_resumes.RESULTS.read_bytes() == saved


def test_unclear_answers_are_explained(folder):
    team_resumes.next_step()
    tick(folder / "resume_01.txt", "Excel")
    tick(folder / "resume_01.txt", team_resumes.NONE)
    with pytest.raises(ValueError, match="not both"):
        team_resumes.next_step()


def test_contact_details_are_hidden():
    text = team_resumes._clean("Call +94 77 123 4567 or me@example.com     Uses Python 2015 - 2018")
    assert "4567" not in text and "@" not in text
    assert "Uses Python 2015 - 2018" in text
