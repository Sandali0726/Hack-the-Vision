# GradPath

> Built for the SVC AI/ML Buildathon 2026, Problem Statement 01:
> AI-Powered Education & Career Intelligence Platform.

Students usually get academic warnings and career advice separately. GradPath
combines them into one weekly plan that fits the hours a student really has.

1. Estimates dropout risk from first-semester results.
2. Shows the main reasons behind the estimate.
3. Finds the skills missing for a target job.
4. Suggests careers that fit the student's current skills.
5. Builds a day-by-day plan that balances study and career.
6. Lets students correct their skills, switch careers and try what-if results.

![A weekly plan](docs/screenshots/2-medium-week.png)

## Results

| What we tested | Result |
|---|---|
| Dropouts found, 849 unseen students | 79% recall, 68% precision |
| ROC-AUC on the same students | 0.883 |
| Skills found in 10 outside resumes, against AI-assisted labels (preliminary) | 97% recall, 94% precision |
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

The outside resume test also needs two public Kaggle datasets. Running
`python -m gradpath.team_resumes --rerun` says where to get them, then scores the
saved labels again. Those labels were made with ChatGPT, so this is not a human
test. The resumes may describe real people, so this repository has only their
IDs, skill labels and scores, never the text.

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
| `gradpath/risk_experiments.py` | Ideas tried to improve the risk model |
| `gradpath/analysis.py` | Runs every part for one student |
| `gradpath/resources.py` | Learning goals and links |
| `gradpath/skills.py` | Resume and job comparison |
| `gradpath/skill_names.py` | Skill spellings and links |
| `gradpath/team_resumes.py` | Test of the skill matching on outside resumes |
| `data/samples/` | Invented resumes for testing |
| `gradpath/planner.py` | Weekly plan and daily schedule |
| `scripts/download_data.py` | Downloads the datasets |
| `docs/` | Project documentation, results, screenshots |

## Data

- Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021).
  *Predict Students' Dropout and Academic Success*. UCI Machine Learning
  Repository. https://doi.org/10.24432/C5MC89. Used under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We removed students
  with no enrolled units and turned unit counts into shares.
- This project includes information from the
  [O*NET 31.0 Database](https://www.onetcenter.org/database.html) by the U.S.
  Department of Labor, Employment and Training Administration (USDOL/ETA). Used
  under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). O*NET® is a
  trademark of USDOL/ETA. The GradPath team has modified some of this
  information. USDOL/ETA has not approved, endorsed, or tested these
  modifications.

## Limits

The risk estimate is guidance, not a decision about a student. It is trained on
one public dataset and may not represent students elsewhere. Career suggestions
cover 11 jobs and software skills only.
