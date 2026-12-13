# GradPath: project documentation

Outline for the final PDF. Replace every _To write_ note before submitting.

## 1. Project overview
_To write (C): what GradPath does, who it helps and the main result, in under 150 words._

## 2. Problem statement
Problem Statement 01: AI-Powered Education & Career Intelligence Platform.

_To write (C): why separate academic and career advice fails students. Cite a source for any statistic._

## 3. Proposed solution
_To write (C): follow one example student from form to plan._

## 4. System architecture
_To write (C): diagram and a short explanation of each part._

## 5. Technologies and tools used
_To write (C): each tool and why it was chosen. Include the AI tools the team used and what for._

## 6. Implementation methodology

_To write (C): how the planner was built and tested._

### Risk model

**Goal.** Estimate, after the first semester, the chance that a student drops out. "Graduate" and "Enrolled" students both count as "did not drop out".

**Data preparation.** We removed 180 of the 4,424 students because they had no enrolled units, so they had no first-semester results to learn from. That left 4,244. Unit counts were turned into shares, such as units passed divided by units taken, so students with different course loads can be compared.

**Averages of zero.** The lowest real average in the training data is 9.8 out of 20. An average of 0 always means the student passed nothing, not that they scored 0. For those students we use a neutral pass mark of 10 and let the share of units passed carry the information. Before this change, the model gave the average almost no weight.

**Training and testing.** We kept 20% of students (849) as a test set and trained on the other 3,395. Both parts have the same share of dropouts. Model comparison, data preparation choices and the warning level were all decided on training students only.

**Model comparison.** We used 5-fold cross-validation, repeated three times. Our rule was to keep the simpler model if its ROC-AUC was within one standard deviation of the best.

**Automated tests.** These check that passing more units or scoring higher lowers the risk, that impossible inputs are rejected, that the factors add up to the prediction, and that no excluded column is used.

### Skill matching

**Choosing skills.** For 11 jobs, we use the software skills O*NET marks as "In Demand". We tried its "Hot Technology" mark too, but that covers too much: it lists Perl for data scientists. We removed five vague or umbrella entries, such as "Web application software".

**Finding skills in a resume.** We look for whole words and common spellings, such as "k8s" for Kubernetes. Some skills are ordinary words (Go, R, Excel, Spring), so the matcher also checks the words around them. "Go to every event" and "Grade: C" are not skills. Sentences such as "no experience with Docker" are ignored. Some skills count as evidence of others: MySQL shows SQL.

**Ranking what to learn next.** See section 7.

**Automated tests.** These cover real skills, ordinary words that look like skills, and the ranking of all 11 jobs.

## 7. AI/ML model details

### Part 1: risk model

**Inputs.** Share of units passed, first-semester average, number of units taken, assessments per unit, share of units without an assessment, share of units credited, admission grade and previous grade.

**Left out on purpose.**
- Second-semester results: an early warning would not have them.
- Tuition and debt status: students who have already left may stop paying, so these could reveal the outcome.
- Gender, age and international status: never used to predict, only to check for unequal errors.

### Models compared (training students)

| Model | ROC-AUC | Average precision |
|---|---|---|
| Logistic regression (chosen) | 0.860 ± 0.014 | 0.784 |
| Random forest | 0.867 ± 0.011 | 0.805 |

Random forest scored slightly higher, but within our one-standard-deviation rule. We chose logistic regression because each prediction can be explained exactly.

### Results on 849 test students

A student is flagged when the risk is 30.6% or higher. This level gave the best F1 on training students.

| Measure | All test students | Only students who passed at least one unit |
|---|---|---|
| Students (dropouts) | 849 (269) | 740 (167) |
| Recall | 78.8% | 65.9% |
| Precision | 67.7% | 53.9% |
| F1 | 0.729 | 0.593 |
| Accuracy | 81.4% | 79.6% |
| ROC-AUC | 0.883 | 0.824 |

- Always guessing "did not drop out" is 68.3% accurate but finds no dropouts.
- The 95% range is 73.7% to 83.7% for recall and 0.858 to 0.907 for ROC-AUC.
- The second column is the harder and more useful test. Students who passed nothing are easy to spot, and some may already have left.

![Confusion matrix](results/confusion_matrix.png)

The model found 212 of 269 dropouts, missed 57, and wrongly flagged 101 of 580 others.

![Calibration](results/calibration.png)

Predicted percentages stay close to what happened (Brier score 0.123), so the app can show the risk as a percentage.

### How explanations work

Each factor's impact is its model weight multiplied by how far the student is from the average training student. The app shows up to four factors, strongest first. The share of units passed has by far the largest weight. Explanations describe patterns in the data, not causes.

### Errors by group

| Group | Students | Dropouts | Recall | False alarms |
|---|---|---|---|---|
| Women | 542 | 138 | 74.6% | 14.9% |
| Men | 307 | 131 | 83.2% | 23.3% |
| Aged 25 or under | 637 | 142 | 72.5% | 17.6% |
| Aged over 25 | 212 | 127 | 85.8% | 16.5% |
| Local | 824 | 263 | 78.7% | 17.1% |
| International | 25 | 6 | 83.3% | 26.3% |

Errors are not equal. The model misses more women and younger students who drop out, and wrongly flags more men. The international group is too small to judge. This is one reason GradPath should only offer support, never make decisions about students.

### Known weaknesses

- It misses about one in five dropouts, and about one in three among students who passed at least one unit.
- It was trained on one public dataset and has not been tested on students elsewhere.
- Admission and previous grades add very little.
- Grades must be converted to the dataset's 0 to 20 and 0 to 200 scales.

Every risk-model number comes from `docs/results/risk_metrics.json`, created by running `python -m gradpath.risk`.

### Part 2: skill ranking

O*NET only says whether a skill is in demand for a job, not how important it is. We learn the order from similar jobs, a nearest-neighbour method:

1. Describe every job by its in-demand skills, weighted with TF-IDF so that skills most jobs share count less.
2. Find the 8 most similar jobs with cosine similarity.
3. Rank a skill higher when more of those jobs also need it.
4. Always place job-specific tools above office basics (Excel, PowerPoint and Outlook), so an accountant sees QuickBooks before PowerPoint.

**Does it work?** We hid one job-specific skill from a job and checked whether the method suggested it again in its top 10. We repeated this for 1,015 skills, using O*NET's own data.

| Method | Hidden skill found in top 10 |
|---|---|
| Similar jobs (chosen) | 67.3% |
| All jobs in the same field | 47.4% |
| Most common skills overall | 29.4% |

Using 12 or 20 similar jobs gave almost the same result (67.6% and 66.6%).

### Part 3: finding skills in resumes

This part uses rules, not a trained model. We compared it with searching for O*NET's exact skill names on 20 invented resumes.

| Method | Precision | Recall | F1 |
|---|---|---|---|
| GradPath, 10 held-back resumes | 100% | 100% | 1.00 |
| Exact names, same 10 resumes | 89.5% | 27.9% | 0.43 |

**The perfect score is not independent evidence.** The same author wrote the resumes, the labels and the rules. Expect a lower score on real resumes.

_To do (team): add resumes written by someone who has not read the rules, with `"split": "team"`, and report that score here._

Every skills number comes from `docs/results/skills_metrics.json`, created by running `python -m gradpath.skills`. The 12 and 20 job results come from changing `NEIGHBOURS`.

### Known weaknesses of the skills part

- It finds skill names, not how good the student is.
- Only software skills are covered, not communication or other people skills.
- O*NET describes jobs in the United States. Demand may differ elsewhere.
- Unusual spellings, spelling mistakes and languages other than English are missed.

## 8. Dataset information

### Student outcomes

- **Source:** Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021). *Predict Students' Dropout and Academic Success*. UCI Machine Learning Repository. https://doi.org/10.24432/C5MC89
- **Licence:** CC BY 4.0
- **Size:** 4,424 students and 37 columns, with no missing values or duplicate rows
- **Outcomes:** 2,209 graduated, 1,421 dropped out, 794 still enrolled
- **Used:** 8 admission and first-semester columns, plus the outcome. Three more were used only to check fairness.
- **Cleaning:** 180 students with no enrolled units were removed

### Job skills

- **Source:** O*NET 31.0 Database by the U.S. Department of Labor, Employment and Training Administration. https://www.onetcenter.org/database.html
- **Licence:** CC BY 4.0. We changed the data by shortening skill names and removing umbrella entries.
- **Size:** 31,821 rows linking jobs to software skills, of which 2,425 are marked "In Demand"
- **Used:** the in-demand skills of 11 jobs, with all other jobs used to find similar ones

### Sample resumes

We use 20 invented resumes with labelled skills, only for testing. They contain no real people's data.

### Limits

The two public datasets describe different people and places. We never claim that a skill affects dropout risk, or the other way round. They meet only in the planner.

## 9. API integrations

GradPath does not call any external API. It uses open datasets that are downloaded once, and both models run on the same computer as the app.

- **Privacy:** grades and resumes are not sent to another company.
- **Cost:** there are no keys or usage fees.
- **Reliability:** after setup, the app does not depend on an outside service.

The setup script downloads the data from the UCI and O*NET websites.

## 10. Screenshots of the application
_To write (C): form, risk result, skill gaps, plan, and a low-risk versus high-risk comparison._

## 11. Challenges faced
_To write (everyone): real problems you hit and how you solved them._

## 12. Future enhancements
_To write (C): for example PDF resumes, interview practice, college accounts, local student data._
