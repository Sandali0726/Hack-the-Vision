"""GradPath web app. Run with: streamlit run app.py"""
import streamlit as st

from gradpath import planner, risk, skills
from gradpath.contracts import StudentInput


def attempt(label, func, *args):
    """Run one part of the app. Show a notice, not a crash, if it can't run."""
    try:
        return func(*args)
    except NotImplementedError as e:
        st.info(f"{label}: not built yet. {e}")
    except (FileNotFoundError, ValueError) as e:
        st.error(f"{label}: {e}")
    return None


st.set_page_config(page_title="GradPath", layout="wide")
st.title("GradPath")
st.write("One weekly plan that balances your grades and your career.")

jobs = attempt("Job list", skills.list_jobs) or []

with st.form("student"):
    left, right = st.columns(2)
    with left:
        st.subheader("Your studies")
        admission = st.number_input("Admission grade (0-200)", 0.0, 200.0, 120.0)
        previous = st.number_input("Previous grade (0-200)", 0.0, 200.0, 120.0)
        enrolled = st.number_input("First-semester units enrolled", 0, 30, 6)
        approved = st.number_input("Units passed", 0, 30, 5)
        evaluations = st.number_input("Assessments taken", 0, 50, 7)
        unassessed = st.number_input("Units without an assessment", 0, 30, 0)
        credited = st.number_input("Units credited from earlier study", 0, 30, 0)
        grade = st.number_input("First-semester average (0-20)", 0.0, 20.0, 12.0)
    with right:
        st.subheader("Your career")
        job = st.selectbox("Target job", jobs, disabled=not jobs)
        resume = st.text_area("Paste your resume text", height=260)
        hours = st.slider("Free hours per week", 1, 40, 10)
    submitted = st.form_submit_button("Build my plan", type="primary")

if submitted:
    student = StudentInput(
        admission_grade=admission,
        previous_grade=previous,
        units_credited=credited,
        units_enrolled=enrolled,
        units_evaluations=evaluations,
        units_approved=approved,
        units_grade=grade,
        units_without_evaluations=unassessed,
    )
    risk_col, skills_col = st.columns(2)

    with risk_col:
        st.subheader("Dropout risk")
        risk_result = attempt("Risk model", risk.predict_risk, student)
        if risk_result:
            st.metric("Estimated risk", f"{risk_result.probability:.0%}")
            for f in risk_result.factors:
                st.write(f"- {f.label} {'raises' if f.impact > 0 else 'lowers'} the risk")

    with skills_col:
        st.subheader("Skill gaps")
        skills_result = attempt("Skill gaps", skills.find_gaps, resume, job)
        if skills_result:
            st.write("**You have:** " + (", ".join(skills_result.matched) or "none found"))
            st.write("**Learn next:**")
            for g in skills_result.gaps[:8]:
                st.write(f"- {g.skill}")
            if len(skills_result.gaps) > 8:
                st.caption(f"Less common skills not shown: {len(skills_result.gaps) - 8}")

    st.subheader("Your weekly plan")
    if risk_result and skills_result:
        plan = attempt("Planner", planner.build_plan, risk_result, skills_result, hours)
        if plan:
            st.table(
                [
                    {"Type": p.category.title(), "Activity": p.activity,
                     "Hours": f"{p.hours:g}", "Why": p.reason}
                    for p in plan
                ]
            )
    else:
        st.write("The plan appears once the risk and skill results are ready.")

st.caption(
    "Guidance only, not a decision about any student. Job data: O*NET 31.0 Database, "
    "U.S. Department of Labor, Employment and Training Administration (CC BY 4.0)."
)
