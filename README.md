# GradPath

> Work in progress for the SVC AI/ML Buildathon 2026, Problem Statement 01:
> AI-Powered Education & Career Intelligence Platform.

Students usually get academic warnings and career advice separately. GradPath
combines them into one weekly plan that fits the hours a student really has.

1. Estimates dropout risk from first-semester results.
2. Shows the main reasons behind the estimate.
3. Finds the skills missing for a target job.
4. Suggests careers that fit the student's current skills.
5. Builds a day-by-day plan that balances study and career.

![A weekly plan](docs/screenshots/2-medium-week.png)

## Results

| What we tested | Result |
|---|---|
| Dropouts found, 849 unseen students | 79% recall, 68% precision |
| ROC-AUC on the same students | 0.883 |
| Hidden job skill found in the top 10 | 67%, against 47% for a simpler method |

More results, including weaknesses and errors by group, are in the
[project documentation](docs/DOCUMENTATION.md).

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

Upload a PDF resume or paste the text. Uploaded files are read but not saved.
Pick a sample student at the top of the app to try it quickly.

Run the tests with `python -m pytest`. Tests that need the data or the model are
skipped until you run the steps above.

## Structure

| Path | Purpose |
|---|---|
| `app.py` | Web app |
| `gradpath/contracts.py` | Data shapes shared by all parts |
| `gradpath/data.py` | Dataset loading and column choices |
| `gradpath/risk.py` | Dropout-risk model |
| `gradpath/resume.py` | Reads PDF resumes |
| `gradpath/skills.py` | Resume and job comparison |
| `gradpath/skill_names.py` | Skill spellings and links |
| `data/samples/` | Invented resumes for testing |
| `gradpath/planner.py` | Weekly plan and daily schedule |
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
one public dataset and may not represent students elsewhere. Career suggestions
cover 11 jobs and software skills only.
