"""GradPath web app. Run with: streamlit run app.py"""
import altair as alt
import pandas as pd
import streamlit as st

from gradpath import planner, resume, risk, skills
from gradpath.analysis import Analysis, analyse, hours_for, what_if
from gradpath.contracts import StudentInput
from gradpath.resources import small_goal, where_to_start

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
    st.session_state.pop("plan_student", None)
    # A new key empties the upload box, so an old PDF can't replace the sample.
    st.session_state.upload_number = st.session_state.get("upload_number", 0) + 1


def read_form(pdf) -> None:
    """Save the submitted answers. Raises ValueError if the PDF can't be read."""
    s = st.session_state
    found = skills.find_skills(resume.read_pdf(pdf.getvalue()) if pdf else s.resume)
    s.plan_student = StudentInput(
        admission_grade=s.admission, previous_grade=s.previous,
        units_credited=s.credited, units_enrolled=s.enrolled,
        units_evaluations=s.evaluations, units_approved=s.approved,
        units_grade=s.average, units_without_evaluations=s.unassessed,
    )
    s.plan_job, s.plan_hours = s.job, s.hours
    s.my_skills = sorted(found, key=str.lower)  # the student can correct this list
    s.plan_number = s.get("plan_number", 0) + 1


def choose_job(job: str) -> None:
    """Switch the plan, and the form, to another job."""
    st.session_state.plan_job = st.session_state.job = job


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
                           help="The average of the units you passed. Enter 0 if you passed none.")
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
            st.text_area("Or paste your resume text", key="resume", height=110, max_chars=20_000,
                         help="Used only if you do not upload a PDF. Leave out your name and "
                              "contact details. They are not needed.")
            st.slider("Free hours per week", 1, 40, key="hours")
        return pdf, st.form_submit_button("Build my plan", type="primary")


def show_risk(probability: float, warning_level: float) -> str:
    """Whole percent, or one decimal when rounding would hide which side of the level it is."""
    close = round(probability * 100) == round(warning_level * 100)
    return f"{probability:.1%}" if close else f"{probability:.0%}"


def show_summary(r: Analysis):
    flagged = r.risk.probability >= r.warning_level
    study, career = hours_for(r.plan, "study"), hours_for(r.plan, "career")
    have = len(r.skills.matched)
    a, b, c = st.columns(3)
    a.metric("Dropout risk", show_risk(r.risk.probability, r.warning_level))
    a.caption(f"{'Above' if flagged else 'Below'} our warning level of {r.warning_level:.1%}")
    b.metric("Skills for your target job", f"{have} of {have + len(r.skills.gaps)}")
    b.caption(r.job)
    c.metric("Study and career hours", f"{study:g} + {career:g}")
    c.caption("Higher risk means more study time")
    if flagged:
        st.warning("Your results look similar to those of students who later left. "
                   "Consider talking to a tutor or adviser as well as using this plan.")
    if r.unusual:
        st.warning("Treat the risk with extra care. These values are outside the range the "
                   "model learned from: " + ", ".join(r.unusual).lower() + ". "
                   "It uses the nearest value it knows instead.")
    if not st.session_state.my_skills:
        st.info("We found no skills in your resume, so this plan starts from the beginning. "
                "You can add your skills in the My career tab.")


def show_week(r: Analysis):
    for column, day in zip(st.columns(len(planner.DAYS)), planner.DAYS):
        column.markdown(f"**{day}**")
        today = [s for s in r.schedule if s.day == day]
        for s in today:
            with column.container(border=True):
                st.caption(f"{s.category.title()} · {s.hours:g} h")
                st.markdown(f"**{s.activity}**")
                st.write(s.task)
        if not today:
            column.caption("Free")

    st.markdown("##### Why these activities")
    for p in r.plan:
        line = f"- **{p.activity}** ({p.hours:g} h). {p.reason}"
        if p.skill:
            link = where_to_start(p.skill)
            line += f" Goal: {small_goal(p.skill)[0].lower()}{small_goal(p.skill)[1:]}."
            line += f" [Where to start]({link})" if link else ""
        st.markdown(line)
    table = pd.DataFrame(
        [(s.day, s.category.title(), s.activity, s.task, s.hours) for s in r.schedule],
        columns=["Day", "Type", "Activity", "Task", "Hours"],
    )
    st.download_button("Download my week (CSV)", table.to_csv(index=False).encode("utf-8-sig"),
                       "gradpath-week.csv", "text/csv")


def show_grades(r: Analysis):
    st.markdown("##### What affects your estimate most")
    rows = pd.DataFrame(
        [{"Factor": f.label, "Effect": f.impact,
          "Direction": "Raises your risk" if f.impact > 0 else "Lowers your risk",
          "You": r.compare[f.label][0], "Typical student": r.compare[f.label][1]}
         for f in r.risk.factors]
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
    st.caption(f"Typical student means the average of the {risk.training_size():,} students the "
               "model learned from. These are patterns in past data, not proven causes.")
    show_what_if(r)


def show_what_if(r: Analysis):
    st.markdown("##### What if your first semester had been different?")
    s = st.session_state
    student, number = s.plan_student, s.plan_number  # new sliders for each new plan
    passed_some = student.units_approved > 0
    average = student.units_grade if passed_some else risk.PASS_MARK
    a, b = st.columns(2, gap="large")
    units = a.slider("Units passed", 0, student.units_enrolled, student.units_approved,
                     key=f"if_units_{number}")
    grade = b.slider("First-semester average", min(risk.PASS_MARK, average), 20.0, average, 0.5,
                     key=f"if_average_{number}", disabled=units == 0)
    other = analyse(what_if(student, units, grade), set(s.my_skills), r.job, s.plan_hours)
    change = round(other.risk.probability * 100) - round(r.risk.probability * 100)
    hours, usual = hours_for(other.plan, "study"), hours_for(r.plan, "study")
    a.metric("Dropout risk", show_risk(other.risk.probability, r.warning_level),
             f"{change:+d} points" if change else None, delta_color="inverse")
    b.metric("Study hours in the plan", f"{hours:g}",
             f"{hours - usual:+g} h" if hours != usual else None, delta_color="off")
    if set(other.unusual) - set(r.unusual):
        st.caption("These results are outside the range the model learned from, so it uses the "
                   "nearest value it knows.")
    st.caption("Past results can't be changed, and your plan stays the same. This shows how the "
               "estimate reacts to different results. It does not promise a lower risk.")


def show_career(r: Analysis):
    st.multiselect("Your skills. Remove mistakes or add what we missed, and your plan updates.",
                   skills.all_skills(), key="my_skills")
    have, need = st.columns(2, gap="large")
    with have:
        st.markdown(f"##### Skills you have for {r.job}")
        st.write(", ".join(r.skills.matched) or "None yet.")
    with need:
        st.markdown("##### Learn next")
        gaps = [g.skill for g in r.skills.gaps]
        if gaps:
            st.markdown("\n".join(f"{i}. {g}" for i, g in enumerate(gaps[:5], 1)))
            if len(gaps) > 5:
                st.caption("Then: " + ", ".join(gaps[5:]))
        else:
            st.write("You have every skill we check for this job.")

    st.markdown("##### Careers that fit your skills")
    if not r.careers:
        st.info("Add more skills above to see career suggestions. "
                "Office programs alone are not enough to suggest a career.")
        return
    for column, m in zip(st.columns(3), r.careers):
        with column.container(border=True):
            st.markdown(f"**{m.job}**")
            st.write(f"You have {len(m.matched)} of {m.total} skills: {', '.join(m.matched)}")
            if m.job == r.job:
                st.caption("Your plan is for this job.")
            else:
                st.button("Plan for this job", key=f"choose_{m.job}",
                          on_click=choose_job, args=(m.job,))
    st.caption("Best fit first, out of the 11 jobs we cover. We compare your software skills "
               "with each job. This is not your chance of being hired.")


st.set_page_config(page_title="GradPath", page_icon="🎓", layout="wide")
st.title("GradPath")
st.write("One weekly plan that balances your grades and your career.")

uploaded, submitted = show_form()
try:
    if submitted:
        st.session_state.pop("plan_student", None)
        read_form(uploaded)
    # Kept in session_state, so the plan follows later changes to skills or job.
    if "plan_student" in st.session_state:
        s = st.session_state
        results = analyse(s.plan_student, set(s.my_skills), s.plan_job, s.plan_hours)
        show_summary(results)
        week, grades, career = st.tabs(["My week", "My grades", "My career"])
        with week:
            show_week(results)
        with grades:
            show_grades(results)
        with career:
            show_career(results)
except (ValueError, FileNotFoundError) as e:
    st.session_state.pop("plan_student", None)
    st.error(str(e))

st.caption(
    "Guidance only, not a decision about any student. Student data: Realinho et al. (2021), UCI "
    "Machine Learning Repository. Job data: O*NET 31.0 Database, U.S. Department of Labor, "
    "Employment and Training Administration, modified by us and not endorsed by them. Both "
    "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)."
)
