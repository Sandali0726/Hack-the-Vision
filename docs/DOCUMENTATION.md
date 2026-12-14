# GradPath: project documentation

**One weekly plan for grades and career**

SVC AI/ML Buildathon 2026 · Problem Statement 01: AI-Powered Education & Career Intelligence Platform

**Code:** https://github.com/Sandali0726/Hack-the-Vision

## 1. Project overview

Students often get academic warnings and career advice separately. A student who is falling behind may be told to learn three new skills, with no thought for how many hours they have.

GradPath combines both. A student enters their first-semester results, resume, target job and free hours. GradPath then:

1. estimates their dropout risk and shows the main factors
2. finds the skills they are missing for the job
3. suggests up to three careers that fit the skills they already have
4. builds a day-by-day plan that fits their free hours

The higher the risk, the more time goes to studying.

**Main results**

- The risk model found 79% of the students who dropped out, in a test on 849 students it had not seen.
- Our skill ranking recovered a hidden job skill 67% of the time, compared with 47% for a simpler method.
- On 10 outside resumes, the app found 34 of 35 skills, with 2 wrong extras. The reference labels were AI-assisted, so this result is preliminary.

## 2. Problem statement

Some students do not finish their degree on time, and some leave without finishing.

Two kinds of help exist, but they are often separate:

- **Academic warnings** say a student is at risk, but not what to do this week.
- **Career tools** list missing skills, but ignore whether the student is passing.

Both compete for the same limited free time. **The problem we chose is how a student should split that time.**

## 3. Proposed solution

GradPath turns a student's results and career goal into one plan. Here is one example.

**The student** passed 3 of 6 units with an average of 12 out of 20. They want to be an accountant, know QuickBooks and Excel, and have 10 free hours a week.

1. **Risk:** GradPath estimates a 54% dropout risk. The main reason is the small share of units passed.
2. **Skills:** they already have QuickBooks and Excel. SAP is the most important missing skill.
3. **Plan:** 5.5 hours go to study and 4.5 to career.

| Type | Activity | Hours |
|---|---|---|
| Study | Take practice tests for the units not passed, in 4 sessions | 5.5 |
| Career | Learn SAP, in 2 sessions | 2.5 |
| Career | Learn Outlook, in 2 sessions | 2 |

The app places these sessions on days from Monday to Saturday, with one clear task for each. Every skill comes with a small goal and, where we found a good one, a link to start learning.

With the same 10 hours, our low-risk example student gets 3.5 hours of study and our high-risk example gets 7.5. Section 10 shows both.

**Students stay in control.** They can correct the skills found in their resume or switch to a suggested career, and the plan updates at once. A what-if tool shows how the estimate reacts to different first-semester results.

**What makes it different:** the risk score and the skill gaps are not two separate reports. They lead to one decision about the student's time.

## 4. System architecture

![How GradPath works](architecture.png)

| Part | File | What it does |
|---|---|---|
| Web app | `app.py` | Shows the form and the results |
| Risk model | `gradpath/risk.py` | Estimates the risk and explains it |
| Resume reader | `gradpath/resume.py` | Gets the text from an uploaded PDF |
| Skill matching | `gradpath/skills.py` | Compares the resume with the target job and suggests careers |
| Planner | `gradpath/planner.py` | Turns both results into a day-by-day plan |
| Analysis | `gradpath/analysis.py` | Runs the risk, skills and planner parts for one student |
| Learning goals | `gradpath/resources.py` | A small goal and starting link for each common skill |
| Shared data shapes | `gradpath/contracts.py` | Defines what each part passes to the next |

The shared data shapes also reject impossible values, such as an average above 20. This let each part be built and tested separately.

Everything runs on one computer. The risk model is trained once and saved, so the app does not retrain it for each student. The app does not save student data.

## 5. Technologies and tools used

| Tool | Why we used it |
|---|---|
| Python 3.12 | One language for the data, the models and the app |
| pandas and NumPy | Reading and preparing the data |
| scikit-learn | Logistic regression, random forest, TF-IDF and evaluation |
| Streamlit | A simple web app written in Python |
| pypdf | Reading PDF resumes |
| Matplotlib and Altair | Charts in this document and in the app |
| pytest | Automated tests |
| Git and GitHub | Sharing code and tracking changes |

### Human-led development and AI assistance

GradPath followed a human-led, AI-assisted approach. The team owns the project's vision and direction: we chose the problem, the idea, the features and the final planning rule. AI use was substantial. **Under the team's direction, AI tools wrote the code, the tests and the first version of this document.**

| Development area | What the team did | What AI tools did |
|---|---|---|
| Problem identification | Chose the problem statement and the GradPath idea | Researched the options |
| Solution design | Chose which features to add, such as PDF upload | Suggested improvements and designed the code |
| Dataset selection | Approved the dropout and job-skill datasets, and brought in the outside resume datasets | Suggested the first datasets, then checked, cleaned and loaded them |
| Planning rule | Asked for better options than the first answers, then chose the final rule | Researched the options and wrote the code |
| Software development | Decided what the app should do | Wrote and debugged the code |
| Testing and evaluation | Brought in project reviews and extra test resumes, which exposed weak points such as "has not used SAP" being read as a skill. Chose to test on outside resumes | Wrote the tests, ran the experiments and made the skill labels for the 10 outside resumes (section 7, part 4) |
| Documentation | Chose what to keep in this document | Wrote the first version |

#### Human ownership and decisions

We treated AI suggestions as options, not final decisions. The team chose the direction of the project and is responsible for what it submits.

## 6. Implementation methodology

### Risk model

**Goal.** Estimate, after the first semester, the chance that a student drops out. "Graduate" and "Enrolled" students both count as "did not drop out".

**Data preparation.** We removed 180 of the 4,424 students because they had no enrolled units, so they had no first-semester results to learn from. That left 4,244. Unit counts were turned into shares, such as units passed divided by units taken, so students with different course loads can be compared.

**Averages of zero.** The lowest real average in the training data is 9.8 out of 20. An average of 0 always means the student passed nothing, not that they scored 0. For those students we use a neutral pass mark of 10 and let the share of units passed carry the information. Before this change, the model gave the average almost no weight.

**Training and testing.** We kept 20% of students (849) as a test set and trained on the other 3,395. Both parts have the same share of dropouts. Model comparison, data preparation choices and the warning level were all decided on training students only.

**Model comparison.** We used 5-fold cross-validation, repeated three times. Our rule was to keep the simpler model if its ROC-AUC was within one standard deviation of the best.

**Automated tests.** These check that passing more units or scoring higher lowers the risk, that impossible inputs are rejected, that the factors add up to the prediction, and that no excluded column is used.

**Unusual inputs.** The model only knows the range of values in its training data. If a student is outside it, the app says which values are unusual and asks them to treat the risk with extra care. The model then uses the nearest value it knows.

**Possible inputs.** The app rejects results that no student in the data has, such as more credited units than enrolled units. In this dataset the average appears to cover only the units a student passed, so the form asks for that and for 0 if they passed none. All 4,244 students we use pass these checks.

**What-if tool.** Students can move two sliders, units passed and average, and see the new estimate. Each what-if result goes through the same checks, and the app says when one is outside the model's range. The app says clearly that past results can't be changed and that a lower estimate is not a promise.

### Skill matching

**Choosing skills.** For 11 jobs, we use the software skills O*NET marks as "In Demand". We tried its "Hot Technology" mark too, but that covers too much: it lists Perl for data scientists. We removed five vague or umbrella entries, such as "Web application software".

**Finding skills in a resume.** We look for whole words and common spellings, such as "k8s" for Kubernetes. Some skills are ordinary words (Go, R, Excel, Spring), so the matcher also checks the words around them. "Go to every event" and "Grade: C" are not skills. Sentences such as "no experience with Docker" are ignored. Some skills count as evidence of others: MySQL shows SQL.

**Reading PDF resumes.** Students can upload a PDF or paste text. PDFs often break a sentence over two lines, so the app joins those lines again. Otherwise, "No experience with" on one line and "Docker" on the next would count as knowing Docker. Files that are too large, damaged, scanned or protected by a password get a clear message.

**Ranking what to learn next.** See section 7.

**Automated tests.** These cover real skills, ordinary words that look like skills, and the ranking of all 11 jobs.

### Planner

**The rule.** Study share = 30% + (50% x risk). Career gets the rest.

| Risk, 10 free hours | Study | Career | Career skills |
|---|---|---|---|
| 0% | 3 h | 7 h | 2 |
| 50% | 5.5 h | 4.5 h | 2 |
| 100% | 8 h | 2 h | 1 |

**From hours to days.** Each activity is split into sessions of about 1.5 hours on different days, choosing the days that keep the busiest day lightest. With very many free hours, sessions get longer. Sunday stays free. Study tasks move from a first attempt to reviewing mistakes to a retry. Shorter plans combine these steps, so they still end with the retry. Skill tasks move from a lesson to practice to a small goal. With two sessions, the second is the goal. With one, the lesson and the goal share it. Portfolio projects always end with a write-up. Students with at least one free hour always get both study and career time.

**Learning goals.** The final session for a skill ends in something a student can show, such as "Make two charts from a public dataset". We opened every link to check it. One link we had expected to work was dead, so we replaced it.

**Why at least 30% study?** About 12% of the training students below the warning level still dropped out.

**Why at most 80%?** 72% of flagged training students dropped out, so they need a strong focus on study. We stop at 80% so that every student keeps a career goal.

**Why so few activities?** Planning in detail helped people with one goal, but not people with several (Dalton & Spiller, 2012). That study compared one goal with six, so our limit of two career skills is our own choice.

**Why practice tests and several sessions?** A review of ten study methods rated practice testing and spreading study over time the highest (Dunlosky et al., 2013).

These percentages are design choices. We found no study that gives exact numbers. The planner is a set of rules that uses the model's output. It is not a trained model.

**Patterns are not always advice.** The model links taking fewer units with higher risk. The planner does not tell a struggling student to take more units, because that could make things worse. It gives specific advice only for units passed and the first-semester average.

**Automated tests.** These check that the hours always add up, that higher risk never means less study time, and that students are not told to change the past, such as their admission grade.

**Sources**

- Dalton, A. N., & Spiller, S. A. (2012). Too Much of a Good Thing: The Benefits of Implementation Intentions Depend on the Number of Goals. *Journal of Consumer Research*, 39(3), 600-614. https://doi.org/10.1086/664500
- Dunlosky, J., Rawson, K. A., Marsh, E. J., Nathan, M. J., & Willingham, D. T. (2013). Improving Students' Learning With Effective Learning Techniques. *Psychological Science in the Public Interest*. [Summary](https://www.psychologicalscience.org/news/releases/which-study-strategies-make-the-grade.html)

## 7. AI/ML model details

### Part 1: risk model

**Inputs.** Share of units passed, first-semester average, number of units taken, assessments per unit, share of units without an assessment, share of units credited, admission grade and previous grade.

**Left out on purpose.**
- Second-semester results: an early warning would not have them.
- Tuition and debt status: students who have already left may stop paying, so these could reveal the outcome.
- Gender, age and international status: never used to predict, only to check for unequal errors.

#### Models compared (training students)

| Model | ROC-AUC | Average precision |
|---|---|---|
| Logistic regression (chosen) | 0.860 ± 0.014 | 0.784 |
| Random forest | 0.867 ± 0.011 | 0.805 |

Random forest scored slightly higher, but within our one-standard-deviation rule. We chose logistic regression because each prediction can be explained exactly.

#### Results on 849 test students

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

#### How explanations work

Each factor's impact is its model weight multiplied by how far the student is from the average training student. The app shows up to four factors, strongest first. The share of units passed has by far the largest weight. Explanations describe patterns in the data, not causes.

#### Can we find more of the less obvious dropouts?

Recall is lower for students who passed at least one unit, so we tried four ideas on the training students. The scores below are only for that harder group, from 5-fold cross-validation repeated three times.

| Idea | ROC-AUC | Average precision |
|---|---|---|
| Current model | 0.797 ± 0.019 | 0.603 |
| Train only on students who passed a unit | 0.798 ± 0.019 | 0.603 |
| Give dropouts more weight | 0.798 ± 0.019 | 0.602 |
| Add combinations of factors | 0.795 ± 0.019 | 0.588 |
| Random forest | 0.807 ± 0.019 | 0.610 |

No idea helped by more than the normal variation between runs, so we kept the simpler model. First-semester results alone may not hold enough information to find these students. Attendance or contact with tutors might help, but the dataset does not include them.

**A lower warning level finds more dropouts but flags more students.** These numbers also come from training students.

| Warning level | Recall | Precision | Students flagged |
|---|---|---|---|
| 20% | 81.7% | 58.6% | 44.2% |
| 25% | 78.2% | 66.4% | 37.3% |
| 30.6% (chosen) | 75.2% | 71.5% | 33.3% |
| 40% | 66.4% | 77.8% | 27.0% |

A college with enough tutors could choose a lower level. Run `python -m gradpath.risk_experiments` to repeat these tests.

#### Errors by group

| Group | Students | Dropouts | Recall | 95% range for recall | False alarms |
|---|---|---|---|---|---|
| Women | 542 | 138 | 74.6% | 67% to 81% | 14.9% |
| Men | 307 | 131 | 83.2% | 76% to 89% | 23.3% |
| Aged 25 or under | 637 | 142 | 72.5% | 65% to 79% | 17.6% |
| Aged over 25 | 212 | 127 | 85.8% | 79% to 91% | 16.5% |
| Local | 824 | 263 | 78.7% | 73% to 83% | 17.1% |
| International | 25 | 6 | 83.3% | 44% to 97% | 26.3% |

Errors are not equal. The model misses more women and younger students who drop out, and wrongly flags more men. The international group has only 6 dropouts, so its range is too wide to judge. Leaving gender, age and nationality out of the model does not make it fair by itself. This is one reason GradPath should only offer support, never make decisions about students.

#### Known weaknesses

- It misses about one in five dropouts, and about one in three among students who passed at least one unit.
- 794 students in the data were still enrolled. We count them as "did not drop out", but some may have left later.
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

### Part 3: career suggestions

Each of our 11 jobs gets a score made of two parts:

- **Skill mix (75%):** how similar the student's whole set of skills is to the job's, using the same TF-IDF weights and cosine similarity.
- **Skill coverage (25%):** how much of the job's skills the student already has.

The app shows up to three jobs. The first must share at least one job-specific skill with the student, and the others at least two. Excel, PowerPoint and Outlook do not count. If there are too few skills, the app asks for more instead of guessing.

**Does it work?** We took 30% of a job's skills at random and checked whether that job was suggested. Real students also have skills from elsewhere, so we repeated the test with two unrelated skills added. Each test used 1,100 made-up profiles. We chose the weights on one set of profiles, and the table shows a different set.

| Method | Right job first | In top three | First, with unrelated skills | In top three, with unrelated skills |
|---|---|---|---|---|
| Skill mix only | 88.6% | 89.5% | 81.5% | 84.1% |
| Combined (chosen) | 88.6% | 89.5% | 83.6% | 86.5% |
| Coverage only | 79.1% | 88.7% | 73.4% | 88.1% |

The combined score helps when a student has unrelated skills. Coverage alone does slightly better in the last column, but puts the right job first much less often. An equal mix scored about the same on these profiles, but it suggested Marketing Manager first to a student who knows Python, pandas, SQL and Excel. That is why we chose 75%.

**This test is easier than real life,** because the skills come from each job's own O*NET list. The result compares the two methods. It does not predict accuracy on real resumes, and a suggestion is not a chance of being hired.

### Part 4: finding skills in resumes

This part uses rules, not a trained model. We compared it with searching for O*NET's exact skill names on 20 invented resumes.

| Method | Precision | Recall | F1 |
|---|---|---|---|
| GradPath, 10 held-back resumes | 100% | 100% | 1.00 |
| Exact names, same 10 resumes | 89.5% | 27.9% | 0.43 |

**The perfect score is not independent evidence.** The same author wrote the resumes, the labels and the rules. The test below uses resumes we did not write, but its labels are AI-assisted.

**Test on outside resumes.** We picked 10 resumes at random from two public datasets, one for each of 10 jobs. The reference labels, meaning which skills each resume shows, were made with ChatGPT. We have no record of a person checking them. **This shows how far GradPath agrees with AI-assisted labels. It is not independent human validation.**

| Method, 10 outside resumes, AI-assisted labels | Precision | Recall | F1 |
|---|---|---|---|
| GradPath | 94.4% | 97.1% | 0.96 |
| Exact names | 93.3% | 40.0% | 0.56 |

GradPath found 34 of the 35 skills and made three mistakes:

- It read "JAVA SCRIPT", written as two words, as Java.
- It read "Go" in the name of a project as the Go language.
- It missed HRIS (HR software) in one resume that never uses that name.

We did not change the rules after seeing these mistakes, so the score is not tuned to this test. With only 10 resumes and 35 skills, it is a first check, not a final accuracy figure. Every result, and who made the labels, is in `docs/results/independent_test.json`. Running `python -m gradpath.team_resumes --rerun` scores the same labels again without changing the saved result.

Every skills number comes from `docs/results/skills_metrics.json`, created by running `python -m gradpath.skills`. The 12 and 20 job results come from changing `NEIGHBOURS`.

**Skills a student says they lack.** "Has not used SAP" must not count as knowing SAP, or the plan would never suggest learning it. Our first rules missed most of these phrases. We wrote 24 new test sentences, then improved the rules using 9 different practice examples, and scored the 24 once.

| 24 held-back sentences | Before | After |
|---|---|---|
| Lacked skills wrongly counted as known (of 19) | 18 | 5 |
| Known skills wrongly removed (of 21) | 0 | 2 |

The rules still miss phrases such as "SAP: no experience" and "No Docker". We left these errors in the score instead of tuning the rules to the test. The same author wrote the sentences and the rules, so this is a stress test, not independent evidence. Students can correct the skill list in the app.

**PDF check.** We saved the 20 resumes as PDFs in five page layouts and compared the skills found with those from the pasted text. We fixed line-break problems using the first two layouts, where all 40 PDFs now match. In the three layouts we had not used, 59 of 60 match. We made all of these PDFs with one browser, so files from other programs may behave differently.

#### Known weaknesses of the skills part

- It finds skill names, not how good the student is.
- Only software skills are covered, not communication or other people skills.
- O*NET describes jobs in the United States. Demand may differ elsewhere.
- Scanned PDFs cannot be read. In very narrow columns, a split sentence can be misread.
- Unusual spellings, spelling mistakes and languages other than English are missed.

## 8. Dataset information

### Student outcomes

- **Source:** Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021). *Predict Students' Dropout and Academic Success*. UCI Machine Learning Repository. https://doi.org/10.24432/C5MC89
- **Licence:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Our changes are listed under Cleaning below and in section 6.
- **Size:** 4,424 students and 37 columns, with no missing values or duplicate rows
- **Outcomes:** 2,209 graduated, 1,421 dropped out, 794 still enrolled
- **Used:** 8 admission and first-semester columns, plus the outcome. Three more were used only to check fairness.
- **Cleaning:** 180 students with no enrolled units were removed

### Job skills

- **Source:** O*NET 31.0 Database by the U.S. Department of Labor, Employment and Training Administration. https://www.onetcenter.org/database.html
- **Licence:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We changed the data by shortening skill names and removing umbrella entries. O*NET® is a trademark of USDOL/ETA, which has not approved, endorsed, or tested these changes.
- **Size:** 31,821 rows linking jobs to software skills, of which 2,425 are marked "In Demand"
- **Used:** the in-demand skills of 11 jobs, with all other jobs used to find similar ones

### Sample resumes

We use 20 invented resumes with labelled skills, only for testing. They contain no real people's data.

### Outside resumes

- **Sources:** [Resume Dataset](https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset) (2,484 resume examples from LiveCareer) and [Updated Resume Dataset](https://www.kaggle.com/datasets/jillanisofttech/updated-resume-dataset). Both are marked CC0 on Kaggle.
- **Used:** 10 resumes, only to test skill matching
- **Duplicates:** the second dataset has 962 rows but only 166 different resumes, so we removed the copies first.
- **Privacy:** the texts may describe real people. We hide email addresses and phone numbers in the test forms and do not publish the texts. Only the dataset IDs, skill labels and scores are in our repository.

### Limits

The two public datasets describe different people and places. We never claim that a skill affects dropout risk, or the other way round. They meet only in the planner.

## 9. API integrations

GradPath does not call any external API. It uses open datasets that are downloaded once, and the model runs on the same computer as the app.

- **Privacy:** when you run GradPath on your own computer, grades and resumes stay on it. If someone hosts it on a server, what students enter is sent to that server, so this promise no longer holds and the host must protect the data.
- **Cost:** there are no keys or usage fees.
- **Reliability:** after setup, the app does not need an outside service.

The setup script downloads the data from the UCI and O*NET websites.

## 10. Screenshots of the application

All three students are invented, and each has 10 free hours a week.

**Figure 1. The student form**

![The student form](screenshots/1-form.png)

**Figure 2. Medium risk (54%), future accountant: the week**

![Weekly plan for a medium-risk student](screenshots/2-medium-week.png)

**Figure 3. The same student: what affects the risk**

![Risk factors for a medium-risk student](screenshots/3-medium-grades.png)

**Figure 4. The same student: skills and careers**

![Career results for a medium-risk student](screenshots/4-medium-career.png)

**Figure 5. Low risk (7%), future data scientist.** Most time goes to career skills.

![Weekly plan for a low-risk student](screenshots/5-low-week.png)

**Figure 6. High risk (94%), future graphic designer.** Most time goes to study, with one career skill.

![Weekly plan for a high-risk student](screenshots/6-high-week.png)

**Figure 7. The low-risk student: skills and careers.** "No experience with R" is understood, so R is listed as a skill to learn.

![Career results for a low-risk student](screenshots/7-low-career.png)

## 11. Challenges faced

**A grade of zero was misleading.** In the data, an average of 0 means the student passed nothing, not that they scored 0. At first this hid the effect of grades. We now treat these students separately, and better grades lower the risk as expected.

**Some students were too easy to predict.** Students who passed nothing mostly dropped out, which made the results look better. We also report results without them. Recall falls from 79% to 66%, which is closer to the hard part of the problem.

**The first skill ranking gave poor advice.** It told accountants to learn PowerPoint before QuickBooks. We now compare each job with its 8 most similar jobs and place job tools above office basics.

**Skill names are also ordinary words.** Early versions read "React quickly under pressure" as the React library. We added checks on the surrounding words and turned each mistake into a test.

**Career suggestions were too generous.** A data student was shown Mechanical Engineer because both use Python. We now need two shared job-specific skills for every suggestion after the first.

**A better test score gave worse advice.** An equal mix of our two career scores did well on made-up profiles, but it suggested marketing to a data student. We now check single examples as well as averages.

**A perfect score hid a real problem.** Our resume test gave 100%, but new examples showed that the app counted "has not used SAP" as knowing SAP. Our test resumes had too few sentences like that. We wrote a stress test for them and report its mistakes.

**PDFs changed the meaning of sentences.** A line break after "No experience with" made the app credit students with skills they said they did not have. We found this by comparing PDFs with pasted text, and now join split lines.

**Our resume test was too easy.** The same author wrote the resumes, labels and rules, so a perfect score proved little. We added a test on outside resumes, but its labels are AI-assisted, so a test labelled by people is still needed. Skill ranking is a separate part, and we test it on O*NET's own data.

## 12. Future enhancements

- **Label the outside resumes by hand.** Ask people who have not seen our rules to tick the skills, then report that score.
- **Test with local students.** Work with a college to check the model on its own data before anyone relies on it.
- **Learn what helps.** Follow whether students who use the plan improve. We have not measured this yet.
- **Reduce unequal errors.** Find out why the model misses more women and younger students, and correct it.
- **Read scanned resumes** and Word files. Today the app reads PDFs with selectable text.
- **Cover more jobs and skills,** including people skills such as communication, and job data from other countries.
- **Track progress.** Let students mark activities as done and update next week's plan.
- **Connect students with support,** such as tutors or advisers, when the risk is high.
