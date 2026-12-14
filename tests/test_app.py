"""Uses the whole app the way a student would."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from gradpath import risk, skills
from gradpath.contracts import RiskResult
from gradpath.data import MODEL_FILE, SOFTWARE_SKILLS_CSV

pytestmark = pytest.mark.skipif(
    not (MODEL_FILE.exists() and SOFTWARE_SKILLS_CSV.exists()), reason="Needs model and data"
)
APP = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.fixture
def app():
    return AppTest.from_file(APP, default_timeout=60).run()


def submit(app, **answers):
    for key, value in answers.items():
        next(w for kind in (app.number_input, app.selectbox, app.text_area, app.slider)
             for w in kind if w.key == key).set_value(value)
    button = next(b for b in app.button if b.label == "Build my plan")
    button.click().run()
    assert not app.exception
    return app


def text(app):
    return " ".join(m.value for m in app.markdown)


@pytest.mark.parametrize("sample, risk", [(1, "54%"), (2, "7%"), (3, "94%")])
def test_sample_students(app, sample, risk):
    box = next(s for s in app.selectbox if s.key == "sample")
    box.set_value(box.options[sample]).run()
    assert submit(app).metric[0].value == risk
    assert not app.error


def test_results_stay_when_another_widget_changes(app):
    submit(app)
    app.run()
    assert app.metric


@pytest.mark.parametrize("answers", [
    {"approved": 9}, {"evaluations": 1}, {"average": 0.0},
])
def test_impossible_answers_show_an_error_and_no_old_results(app, answers):
    submit(app)
    submit(app, **answers)
    assert len(app.error) == 1
    assert not app.metric


def test_unusual_values_are_pointed_out(app):
    submit(app, admission=60.0)
    assert any("admission grade" in w.value for w in app.warning)


def test_empty_resume_gives_guidance_not_careers(app):
    submit(app, resume="")
    assert any("Add more skills" in i.value for i in app.info)


def test_second_submission_replaces_the_first(app):
    submit(app, resume="Photoshop", job="Graphic Designers")
    submit(app, resume="AutoCAD", job="Civil Engineers")
    assert "Photoshop" not in text(app)
    assert "AutoCAD" in text(app)


@pytest.mark.parametrize("part", ["gradpath.risk._load", "gradpath.skills.load_software_skills"])
def test_missing_files_show_setup_help(app, monkeypatch, part):
    def missing():
        raise FileNotFoundError("Run the setup first.")

    skills.job_skills.cache_clear()
    skills._job_table.cache_clear()
    monkeypatch.setattr(part, missing)
    submit(app)
    assert app.error[0].value == "Run the setup first."
    assert not app.metric


def pick(app, kind, start):
    return next(w for w in getattr(app, kind) if (w.key or "").startswith(start))


def test_choosing_a_suggested_career_replans(app):
    submit(app, resume="Python, pandas, SQL", job="Accountants and Auditors")
    pick(app, "button", "choose_Data Scientists").click().run()
    assert not app.exception
    assert any(c.value == "Data Scientists" for c in app.caption)
    assert pick(app, "selectbox", "job").value == "Data Scientists"


def test_correcting_skills_updates_the_plan(app):
    submit(app, resume="QuickBooks", job="Accountants and Auditors")
    assert "Learn SAP" in text(app)
    pick(app, "multiselect", "my_skills").set_value(["QuickBooks", "SAP"]).run()
    assert not app.exception
    assert "Learn SAP" not in text(app)


def test_no_skills_is_pointed_out(app):
    submit(app, resume="")
    assert any("no skills" in i.value for i in app.info)


def test_what_if_changes_the_estimate_but_not_the_plan(app):
    submit(app, approved=3)
    before = [m.value for m in app.metric]
    pick(app, "slider", "if_units").set_value(6).run()
    after = [m.value for m in app.metric]
    assert after[:3] == before[:3]
    assert int(after[3].rstrip("%")) < int(before[3].rstrip("%"))


def test_what_if_starts_at_the_students_own_results(app):
    for answers in ({"approved": 3}, {"approved": 0, "average": 0.0}, {"approved": 3, "average": 8.0}):
        submit(app, **answers)
        assert app.metric[3].value == app.metric[0].value


def test_risk_close_to_the_warning_level_is_not_rounded_away(app, monkeypatch):
    real = risk.predict_risk
    for value, shown, side in ((0.302, "30%", "Below"), (0.3055, "30.6%", "Below"),
                               (0.309, "30.9%", "Above"), (0.32, "32%", "Above")):
        monkeypatch.setattr(risk, "predict_risk",
                            lambda student, v=value: RiskResult(v, real(student).factors))
        submit(app)
        assert app.metric[0].value == shown
        assert any(c.value == f"{side} our warning level of 30.6%" for c in app.caption)


def test_what_if_points_out_values_the_model_has_not_seen(app):
    submit(app, approved=5)
    pick(app, "slider", "if_average").set_value(20.0).run()
    assert any("nearest value it knows" in c.value for c in app.caption)
    assert not app.warning
