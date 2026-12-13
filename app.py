"""GradPath web app. Run with: streamlit run app.py"""
import altair as alt
import pandas as pd
import streamlit as st

from gradpath import planner, resume, risk, skills
from gradpath.contracts import StudentInput

RAISES, LOWERS = "#ec4647", "#257de0"

# Invented students, for trying the app quickly.
SAMPLES = {
    "Struggling, wants to be an accountant": dict(
        admission=120.0, previous=120.0, enrolled=6, approved=3, evaluations=7,
        unassessed=0, credited=0, average=12.0, job="Accountants and Auditors",
        resume="Skills: QuickBooks, MS Excel", hours=10),
    "Doing well, wants to be a data scientist": dict(
        admission=140.0, previous=140.0, enrolled=6, approved=6, evaluations=7,
        unassessed=0, credited=0, average=15.0, job="Data Scientists",
        resume="Skills: Python (pandas), SQL, Excel. No experience with R.", hours=10),
    "High risk, wants to be a designer": dict(
        admission=120.0, previous=120.0, enrolled=6, approved=0, evaluations=7,
        unassessed=0, credited=0, average=0.0, job="Graphic Designers",
        resume="Skills: Photoshop, Canva", hours=10),
}
START = {**SAMPLES["Struggling, wants to be an accountant"], "approved": 5, "resume": ""}


def use_sample():
    """Fill the form with the chosen sample student."""
    st.session_state.update(SAMPLES.get(st.session_state.sample, START))
    st.session_state.pop("results", None)
    # A new key empties the upload box, so an old PDF can't replace the sample.
    st.session_state.upload_number = st.session_state.get("upload_number", 0) + 1


def build_results(pdf) -> dict:
    """Run every part once. Raises ValueError if the answers cannot be right."""
    s = st.session_state
    resume_text = resume.read_pdf(pdf.getvalue()) if pdf else s.resume
    student = StudentInput(
        admission_grade=s.admission, previous_grade=s.previous,
        units_credited=s.credited, units_enrolled=s.enrolled,
        units_evaluations=s.evaluations, units_approved=s.approved,
        units_grade=s.average, units_without_evaluations=s.unassessed,
    )
    risk_result = risk.predict_risk(student)
    skills_result = skills.find_gaps(resume_text, s.job)
    plan = planner.build_plan(risk_result, skills_result, s.hours)
    return dict(
        risk=risk_result, warning=risk.warning_level(), unusual=risk.unusual_inputs(student),
        compare=risk.compare_to_typical(student), skills=skills_result, job=s.job,
        careers=skills.recommend_jobs(resume_text), plan=plan, schedule=planner.make_schedule(plan),
    )


def show_form():
    """Return the uploaded PDF, if any, and whether the form was submitted."""
    for name, value in START.items():
        st.session_state.setdefault(name, value)
    st.selectbox("Try a sample student", ["My own details", *SAMPLES], key="sample",
                 on_change=use_sample)
    with st.form("student"):
        left, right = st.columns(2, gap="large")
        with left:
            st.subheader("Your studies")
            a, b = st.columns(2)
            a.number_input("Units enrolled, first semester", 1, 30, key="enrolled")
            b.number_input("Units passed", 0, 30, key="approved")
            a.number_input("First-semester average (0-20)", 0.0, 20.0, key="average",
                           help="Enter 0 only if you passed no units.")
            b.number_input("Assessments taken", 0, 50, key="evaluations")
            a.number_input("Admission grade (0-200)", 0.0, 200.0, key="admission")
            b.number_input("Previous grade (0-200)", 0.0, 200.0, key="previous",
                           help="Your final grade from the study you finished before this course.")
            a.number_input("Units without an assessment", 0, 30, key="unassessed")
            b.number_input("Units credited from earlier study", 0, 30, key="credited")
        with right:
            st.subheader("Your career")
            st.selectbox("Target job", skills.list_jobs(), key="job")
            pdf = st.file_uploader(
                f"Upload your resume (PDF, up to {resume.MAX_MB} MB)", type="pdf",
                key=f"pdf_{st.session_state.get('upload_number', 0)}",
                help="We read the text and do not save the file.")
            st.text_area("Or paste your resume text", key="resume", height=110,
                         help="Used only if you do not upload a PDF. Leave out your name and "
                              "contact details. They are not needed.")
            st.slider("Free hours per week", 1, 40, key="hours")
        return pdf, st.form_submit_button("Build my plan", type="primary")


def show_summary(r):
    flagged = r["risk"].probability >= r["warning"]
    study = sum(p.hours for p in r["plan"] if p.category == "study")
    career = sum(p.hours for p in r["plan"] if p.category == "career")
    have = len(r["skills"].matched)
    a, b, c = st.columns(3)
    a.metric("Dropout risk", f"{r['risk'].probability:.0%}")
    a.caption(f"{'Above' if flagged else 'Below'} our warning level of {r['warning']:.0%}")
    b.metric("Skills for your target job", f"{have} of {have + len(r['skills'].gaps)}")
    b.caption(r["job"])
    c.metric("Study and career hours", f"{study:g} + {career:g}")
    c.caption("Higher risk means more study time")
    if flagged:
        st.warning("Your results look similar to those of students who later left. "
                   "Consider talking to a tutor or adviser as well as using this plan.")
    if r["unusual"]:
        st.warning("Treat the risk with extra care. These values are outside the range the "
                   "model learned from: " + ", ".join(r["unusual"]).lower() + ".")


def show_week(r):
    for column, day in zip(st.columns(len(planner.DAYS)), planner.DAYS):
        column.markdown(f"**{day}**")
        today = [s for s in r["schedule"] if s.day == day]
        for s in today:
            with column.container(border=True):
                st.caption(f"{s.category.title()} · {s.hours:g} h")
                st.markdown(f"**{s.activity}**")
                st.write(s.task)
        if not today:
            column.caption("Free")

    st.markdown("##### Why these activities")
    for p in r["plan"]:
        st.markdown(f"- **{p.activity}** ({p.hours:g} h). {p.reason}")
    table = pd.DataFrame(
        [(s.day, s.category.title(), s.activity, s.task, s.hours) for s in r["schedule"]],
        columns=["Day", "Type", "Activity", "Task", "Hours"],
    )
    st.download_button("Download my week (CSV)", table.to_csv(index=False).encode("utf-8-sig"),
                       "gradpath-week.csv", "text/csv")


def show_grades(r):
    st.markdown("##### What affects your estimate most")
    rows = pd.DataFrame(
        [{"Factor": f.label, "Effect": f.impact,
          "Direction": "Raises your risk" if f.impact > 0 else "Lowers your risk",
          "You": r["compare"][f.label][0], "Typical student": r["compare"][f.label][1]}
         for f in r["risk"].factors]
    )
    reach = max(rows["Effect"].abs().max(), 0.5)
    bars = alt.Chart(rows).encode(
        x=alt.X("Effect:Q", scale=alt.Scale(domain=[-reach, reach]),
                axis=alt.Axis(labels=False, ticks=False, grid=False, domain=False, title=None)),
        y=alt.Y("Factor:N", sort=list(rows["Factor"]),
                axis=alt.Axis(title=None, labelLimit=260, ticks=False, domain=False)),
        color=alt.Color("Direction:N", legend=alt.Legend(title=None, orient="top"),
                        scale=alt.Scale(domain=["Raises your risk", "Lowers your risk"],
                                        range=[RAISES, LOWERS])),
        tooltip=["Factor", "Direction", "You", "Typical student"],
    )
    middle = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color="#9c9c9c").encode(x="x:Q")
    # Round only the outer end of each bar.
    right = bars.transform_filter("datum.Effect > 0").mark_bar(
        size=18, cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
    left = bars.transform_filter("datum.Effect <= 0").mark_bar(
        size=18, cornerRadiusTopLeft=4, cornerRadiusBottomLeft=4)
    st.altair_chart((right + left + middle).properties(height=44 * len(rows) + 40),
                    use_container_width=True)
    st.dataframe(rows[["Factor", "You", "Typical student", "Direction"]],
                 hide_index=True, use_container_width=True)
    st.caption("Typical student means the average of the 3,395 students the model learned from. "
               "These are patterns in past data, not proven causes.")


def show_career(r):
    have, need = st.columns(2, gap="large")
    with have:
        st.markdown(f"##### Skills you have for {r['job']}")
        st.write(", ".join(r["skills"].matched) or "We did not find any in your resume.")
    with need:
        st.markdown("##### Learn next")
        gaps = [g.skill for g in r["skills"].gaps]
        if gaps:
            st.markdown("\n".join(f"{i}. {g}" for i, g in enumerate(gaps[:5], 1)))
            if len(gaps) > 5:
                st.caption("Then: " + ", ".join(gaps[5:]))
        else:
            st.write("You have every skill we check for this job.")

    st.markdown("##### Careers that fit your skills")
    if not r["careers"]:
        st.info("Add more skills to your resume to see career suggestions. "
                "Office programs alone are not enough to suggest a career.")
        return
    for column, m in zip(st.columns(3), r["careers"]):
        with column.container(border=True):
            st.markdown(f"**{m.job}**")
            st.write(f"You have {len(m.matched)} of {m.total} skills: {', '.join(m.matched)}")
    st.caption("Best fit first, out of the 11 jobs we cover. We compare your software skills "
               "with each job. This is not your chance of being hired.")


st.set_page_config(page_title="GradPath", page_icon="🎓", layout="wide")
st.title("GradPath")
st.write("One weekly plan that balances your grades and your career.")

uploaded, submitted = show_form()
if submitted:
    st.session_state.pop("results", None)
    try:
        with st.spinner("Building your plan..."):
            st.session_state.results = build_results(uploaded)
    except (ValueError, FileNotFoundError) as e:
        st.error(str(e))

# Kept in session_state so results stay when the student clicks something else.
if "results" in st.session_state:
    results = st.session_state.results
    show_summary(results)
    week, grades, career = st.tabs(["My week", "My grades", "My career"])
    with week:
        show_week(results)
    with grades:
        show_grades(results)
    with career:
        show_career(results)

st.caption(
    "Guidance only, not a decision about any student. Job data: O*NET 31.0 Database, "
    "U.S. Department of Labor, Employment and Training Administration (CC BY 4.0)."
)
