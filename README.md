# GradPath

> Work in progress for the SVC AI/ML Buildathon 2026, Problem Statement 01:
> AI-Powered Education & Career Intelligence Platform.

Students usually get academic warnings and career advice separately. GradPath
combines them into one weekly plan that fits the hours a student really has.

1. Estimates dropout risk from first-semester results.
2. Shows the main reasons behind the estimate.
3. Finds the skills missing for a target job.
4. Splits the student's weekly hours between study and career.

**Status:** the risk model and skill matching work in the app. The planner is
not built yet. See [docs/TASKS.md](docs/TASKS.md).

## Run it

Requires Python 3.12. No API keys are needed.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/download_data.py
python -m gradpath.risk
streamlit run app.py
```

On macOS or Linux, activate with `source .venv/bin/activate`.
`python -m gradpath.risk` retrains the model and recreates its results.
`python -m gradpath.skills` measures the skill matching and ranking.

Run the tests with `python -m pytest`. Unbuilt parts show as skipped.

## Structure

| Path | Purpose |
|---|---|
| `app.py` | Web app |
| `gradpath/contracts.py` | Data shapes shared by all parts |
| `gradpath/data.py` | Dataset loading and column choices |
| `gradpath/risk.py` | Dropout-risk model |
| `gradpath/skills.py` | Resume and job comparison |
| `gradpath/skill_names.py` | Skill spellings and links |
| `data/samples/` | Invented resumes for testing |
| `gradpath/planner.py` | Weekly plan |
| `scripts/download_data.py` | Downloads the datasets |
| `docs/` | Task list, submission document, screenshots |

## Data

- Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021).
  *Predict Students' Dropout and Academic Success*. UCI Machine Learning
  Repository. https://doi.org/10.24432/C5MC89 (CC BY 4.0)
- O*NET 31.0 Database by the U.S. Department of Labor, Employment and Training
  Administration (CC BY 4.0). https://www.onetcenter.org/database.html

## Limits

The risk estimate is guidance, not a decision about a student. It is trained on
one public dataset and may not represent students elsewhere.
