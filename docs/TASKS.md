# Task list

**Target: submit by Tuesday 15 December 2026, early afternoon India time.**
SVC also mentioned Wednesday. Treat that as spare time unless they confirm it.

Swap names in once you agree who does what:
**A** = ______  **B** = ______  **C** = ______

## Working rules

- Each person edits mainly their own file. Agree together before changing `contracts.py`.
- Work on your own branch and merge at each checkpoint.
- Run `python -m pytest` before merging. Your skipped tests should turn into passes.
- Write your own part and be able to explain it. SVC rejects fully AI-generated projects.
- Never report a number you did not produce by running the code.
- Save results and screenshots as you go.

## Everyone, first

- [ ] Email contact@svctechai.com to confirm the deadline and time zone
- [ ] Follow the SVC WhatsApp channel and Instagram page
- [ ] Clone the repo, install requirements, download the data, open the app
- [ ] Read `contracts.py` together (10 minutes)

## Person A: risk model (`gradpath/risk.py`)

Sunday
- [x] **A1** Explore the data: class counts, odd values, first-semester patterns
- [x] **A2** Set the target to Dropout versus everyone else. Hold back a 20% stratified test set
- [x] **A3** Train logistic regression in a pipeline with scaling. Save it to `MODEL_FILE`

Monday
- [x] **A4** Compare with a tree-based model using cross-validation on training data only
- [x] **A5** Choose the model, then use the test set once. Report recall, precision, F1, ROC-AUC and a confusion matrix, next to an "always predict the majority" baseline
- [x] **A6** Build `predict_risk` with the strongest factors. For logistic regression, use coefficient x scaled value
- [x] **A7** Compare recall across `FAIRNESS_COLUMNS` groups

Tuesday morning
- [x] **A8** Write document sections 6 and 7
- [x] **A9** Try four ideas for finding less obvious dropouts (`python -m gradpath.risk_experiments`)

Done when: the risk test passes and every reported number can be reproduced.

## Person B: career skills (`gradpath/skills.py`)

Sunday
- [x] **B1** Pick about 10 jobs students want and find their O*NET titles
- [x] **B2** Look at the software skills for those jobs. Choose between `Element Name` (category) and `Workplace Example` (product)
- [x] **B3** Build `list_jobs`

Monday
- [x] **B4** Match skills in resume text using whole words, so "R" does not match every letter r. Add common alternatives such as "JS" for JavaScript
- [x] **B5** Rank the gaps from 0 to 1, for example using `Hot Technology` and `In Demand`. Write down the rule
- [x] **B6** Hand-label 15 to 20 made-up resumes and measure matching precision and recall
- [x] **B7** If time allows, try TF-IDF or embeddings and compare them with simple matching

Tuesday morning
- [x] **B8** Write document sections 8 and 9, then test the whole app

- [x] **B9** Score the skill matching on 10 outside resumes ticked by a person (`python -m gradpath.team_resumes`). The result is locked in `docs/results/independent_test.json`

Done when: both skill tests pass and the matching has measured results. Use invented resumes, never real people's.

## Person C: app, planner and document (`app.py`, `gradpath/planner.py`)

Sunday
- [ ] **C1** Run the app and learn how `app.py` connects the parts
- [x] **C2** Design the planning rule on paper and review it with the team (see "Planning rule" below)
- [x] **C3** Draft document sections 1 to 3

Monday
- [x] **C4** Build `build_plan`. Use the risk factors to choose study activities and the top gaps to choose career activities
- [x] **C5** Connect everything and test three students: low, medium and high risk
- [x] **C9** Add career suggestions, a daily schedule, sample students and a plan download
- [x] **C10** Read PDF resumes
- [x] **C11** Add the what-if tool, skill corrections, career switching and learning goals
- [x] **C6** Draw the architecture diagram. Write sections 4 and 5

Tuesday morning
- [x] **C7** Take up to 8 screenshots (PNG or JPG, under 5 MB each)
- [ ] **C8** Resolve every `[TEAM: ...]` note in the document, rewrite it in your own words, then run `python scripts/build_pdf.py`

Done when: all planner tests pass and a new student can go from form to plan without help.

## Checkpoints

| When | What must be true |
|---|---|
| Sunday night | Data loads, baseline trained, jobs listed, planning rule agreed |
| Monday 18:00 | All parts connected and working once, end to end |
| Monday night | **Feature freeze.** Only fixes and writing after this |
| Tuesday 11:00 | Document finished and read by all three |
| Tuesday early afternoon | Submitted |

## If you fall behind, cut in this order

1. B7, embeddings
2. A4, the second model
3. Reduce 10 jobs to 5

Do not cut A5, B6 or C8. Measured results and the document are what judges see.

## Before submitting

- [ ] GitHub repo is **public** and opens in a private browser window
- [ ] README steps work on a computer that has never run the project
- [ ] No passwords, keys or real personal data in the repo
- [ ] All 12 document sections are complete
- [ ] Names, emails and phone numbers of all three are correct
- [ ] Problem Statement 01 is selected
- [ ] One person submits once and saves the reference number

## Data notes (checked 13 December 2026)

**Student data:** 4,424 rows, 37 columns, no missing values, no duplicate rows.

- Classes: 2,209 Graduate, 1,421 Dropout, 794 Enrolled. Always guessing "not dropout" is already 67.9% accurate, so accuracy alone proves little.
- 718 students have a first-semester average of 0, and 79% of them dropped out. Some may have left already. Also report results without this group, to show how well the model spots less obvious cases.
- 180 students have 0 units enrolled. Person A should decide whether to keep them and write down why.
- Admission and previous grades run from 95 to 190. Person C should limit the form to that range or warn outside it.

**Job skills:** 31,821 rows. These jobs exist in O*NET and have skills marked "In Demand":
Software Developers, Data Scientists, Web Developers, Database Administrators,
Information Security Analysts, Graphic Designers, Mechanical Engineers,
Civil Engineers, Human Resources Specialists, Marketing Managers,
Accountants and Auditors.

- Registered Nurses has no skills marked "In Demand", so a ranking based only on that column would fail for it.
- `Element Name` is a category ("Document management software"). `Workplace Example` is a product ("Adobe Acrobat"), which is closer to what people write in a resume.

## Planning rule (agreed 13 December 2026)

1. **Study share = 30% + (50% x risk).** Career gets the rest. Round study time to the nearest half hour.
2. **Career skills:** one for every 2 career hours, with at least 1 and at most 2. Take them from the top of the gap list.
3. **No skill gaps:** use the career time for a portfolio project.
4. **Study activities:** prefer practice testing and several short sessions on different days.
5. **Daily schedule:** sessions of about 1.5 hours, Monday to Saturday. With one or more free hours, both study and career get time.

| Risk, 10 free hours | Study | Career | Career skills |
|---|---|---|---|
| 0% | 3 h | 7 h | 2 |
| 50% | 5.5 h | 4.5 h | 2 |
| 100% | 8 h | 2 h | 1 |

Why:

- **30% minimum:** about 12% of training students below the warning level still dropped out.
- **80% maximum:** 72% of flagged training students dropped out, so they need a strong focus on study. We stop at 80% to keep a career goal.
- **Few skills:** planning helped people with one goal but not several. The study compared one with six, so "2" is our choice. Dalton & Spiller (2012), https://doi.org/10.1086/664500
- **Study methods:** practice testing and distributed practice were rated highest of ten techniques. Dunlosky et al. (2013), https://www.psychologicalscience.org/news/releases/which-study-strategies-make-the-grade.html

The exact percentages are design choices. No study we found prescribes them.
