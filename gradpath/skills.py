"""PERSON B: compare a resume with a target job.

Measure the matching with: python -m gradpath.skills
"""
import json
import re
from functools import lru_cache

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.metrics.pairwise import cosine_similarity

from gradpath.contracts import JobMatch, SkillGap, SkillsResult
from gradpath.data import ROOT, load_software_skills
from gradpath.skill_names import (
    COMMON_WORDS, IMPLIES, SKILLS, STRICT_WORDS, SUITES, UMBRELLAS,
)

JOBS = [
    "Accountants and Auditors",
    "Civil Engineers",
    "Data Scientists",
    "Database Administrators",
    "Graphic Designers",
    "Human Resources Specialists",
    "Information Security Analysts",
    "Marketing Managers",
    "Mechanical Engineers",
    "Software Developers",
    "Web Developers",
]

# A skill needed by more than a quarter of all jobs is an office basic. Only
# Excel, PowerPoint and Outlook pass this. The next highest, Python, is at 13%.
OFFICE_BASIC = 0.25

# How many similar jobs to learn from when ranking skills.
NEIGHBOURS = 8

SAMPLES = ROOT / "data" / "samples" / "resumes.json"
RESULTS = ROOT / "docs" / "results" / "skills_metrics.json"

# Links and email addresses can contain skill names by accident.
LINKS = re.compile(r"\S+@\S+|https?://\S+|www\.\S+|\b(?:github|linkedin)\.com\S*", re.I)

# "No experience with Docker or Kubernetes yet" must not count as having them.
NOT_YET = re.compile(
    r"\b(?:no (?:\w+ )?(?:experience|knowledge)|not (?:familiar|experienced)|never used|new to|"
    r"(?:do not|don't) know|(?:wants?|like|hopes?|hoping|plan|planning|eager|keen|interested) (?:to learn|in learning))\b"
    r".*?(?=[.;\n]|\bbut\b|$)",
    re.I | re.S,
)

LIST_BEFORE = re.compile(r"(?:^|[\n,/|;:•(+&]|^\s*[-*]|\n\s*[-*]|\band|\bor)\s*$", re.I)
LIST_AFTER = re.compile(r"^\s*(?:$|[\n,/|;•)+&]|\.(?:\s|$)|and\b|or\b)", re.I)
LANGUAGE_AFTER = re.compile(r"^\s+(?:programming|language|developer|scripts?)\b", re.I)
SKILL_AFTER = re.compile(
    r"\s+(?:skills?|spreadsheets?|reports?|dashboards?|macros?|components?|framework|apps?|databases?)\b", re.I
)
GRADE_BEFORE = re.compile(r"\b(?:grade|class|section|level)s?\s*:?\s*$", re.I)


def list_jobs() -> list[str]:
    return list(JOBS)


@lru_cache(maxsize=1)
def _job_table() -> pd.DataFrame:
    """One row per O*NET job, one column per skill, 1 if it is "In Demand"."""
    df = load_software_skills()
    df = df[(df["In Demand"] == "Y") & ~df["Workplace Example"].isin(UMBRELLAS)]
    return pd.crosstab(df["Title"], df["Workplace Example"]).clip(upper=1)


@lru_cache(maxsize=1)
def _job_weights():
    """TF-IDF gives less weight to skills that most jobs share, such as Excel."""
    tfidf = TfidfTransformer().fit(_job_table())
    return tfidf, tfidf.transform(_job_table())


def similar_jobs(job_title: str) -> pd.Series:
    """Return the jobs whose in-demand skills are closest to this one's.

    Cosine similarity compares the weighted skills: 1 is the same, 0 is unrelated.
    """
    table = _job_table()
    _, weights = _job_weights()
    row = table.index.get_loc(job_title)
    scores = pd.Series(cosine_similarity(weights[row], weights)[0], index=table.index)
    return scores.drop(job_title).nlargest(NEIGHBOURS)


@lru_cache(maxsize=None)
def job_skills(job_title: str) -> dict[str, float]:
    """Return the job's in-demand skills and their importance, highest first.

    share = how many of the most similar jobs also need the skill (0 to 1)
    Job-specific skills score 0.5 + share / 2, so always 0.5 or more.
    Office basics such as Excel score share / 2, so never more than 0.5.
    """
    if job_title not in JOBS:
        raise ValueError(f"Choose one of the listed jobs, not '{job_title}'.")
    table = _job_table()
    share = table.loc[similar_jobs(job_title).index].mean()
    overall = table.mean()
    scores = {
        SKILLS[name][0]: float(share[name] / 2 + (0 if overall[name] > OFFICE_BASIC else 0.5))
        for name in table.columns[table.loc[job_title] == 1]
    }
    return dict(sorted(scores.items(), key=lambda item: (-item[1], item[0].lower())))


def _pattern(words: str) -> re.Pattern:
    """Match whole words, so "Java" does not match "JavaScript".

    The words of one skill may be split over two lines, as PDFs often do.
    """
    words = r"\s+".join(re.escape(word) for word in words.split())
    return re.compile(rf"(?<![\w+#])(?<!\bno-){words}(?![\w+#]|\.[a-z]|&\w)", re.I)


def _is_skill(name: str, text: str, start: int, end: int) -> bool:
    """Decide whether an easily confused word is being used as a skill."""
    before, after, word = text[:start], text[end:], text[start:end]
    listed_before, listed_after = LIST_BEFORE.search(before), LIST_AFTER.search(after)
    capital = word[0].isupper()
    if name in STRICT_WORDS:
        if re.match(r"-\w", after):  # "R-squared", "C-level", "go-to"
            return False
        if name != "Illustrator" and not capital:
            return False
        if GRADE_BEFORE.search(before):
            return False
        if LANGUAGE_AFTER.search(after):
            return True
        if name == "Illustrator" and not capital:
            return bool(listed_before and listed_after)
        # "R. Perera" is a person, not a skill.
        initial = re.match(r"\.\s+[A-Z][a-z]", after)
        sentence_start = re.search(r"(?:^|[.\n])\s*$", before)
        if initial and sentence_start:
            return False
        return bool(listed_after or (listed_before and not re.match(r"\s+[a-z]", after)))
    if name == "Spring" and re.match(r"\s+(?:\d|semester|term|intake)", after, re.I):
        return False
    if capital:
        # "React quickly" starts a sentence, so its capital letter proves nothing.
        starts_sentence = re.search(r"(?:^|[.!?\n])\s*$", before)
        return not (starts_sentence and re.match(r"\s+[a-z]", after)
                    and not SKILL_AFTER.match(after) and not listed_after)
    return bool(listed_before and listed_after)


def find_skills(text: str) -> set[str]:
    """Return every known skill the text shows, including implied ones."""
    text = NOT_YET.sub(" ", LINKS.sub(" ", text))
    found = set()
    for name, other_names in SKILLS.values():
        confusing = name in COMMON_WORDS or name in STRICT_WORDS
        for match in _pattern(name).finditer(text):
            if not confusing or _is_skill(name, text, *match.span()):
                found.add(name)
        if any(_pattern(other).search(text) for other in other_names):
            found.add(name)
    for suite, programs in SUITES.items():
        if _pattern(suite).search(text):
            found.update(programs)

    waiting = list(found)
    while waiting:
        for implied in IMPLIES.get(waiting.pop(), []):
            if implied not in found:
                found.add(implied)
                waiting.append(implied)
    return found


def find_gaps(resume_text: str, job_title: str) -> SkillsResult:
    """Return the job's skills found in the resume, and the ranked missing ones."""
    wanted = job_skills(job_title)
    found = find_skills(resume_text)
    return SkillsResult(
        matched=[s for s in wanted if s in found],
        gaps=[SkillGap(s, score) for s, score in wanted.items() if s not in found],
    )


def _office_basics() -> set[str]:
    overall = _job_table().mean()
    return {SKILLS[n][0] for n in overall.index[overall > OFFICE_BASIC]}


def _job_fit(found: set[str]) -> pd.Series:
    """Compare a student's whole skill mix with each of our jobs (0 to 1)."""
    table = _job_table()
    tfidf, weights = _job_weights()
    student = [[int(n in SKILLS and SKILLS[n][0] in found) for n in table.columns]]
    rows = [table.index.get_loc(job) for job in JOBS]
    student = pd.DataFrame(student, columns=table.columns)
    return pd.Series(cosine_similarity(tfidf.transform(student), weights[rows])[0], index=JOBS)


def _rank_jobs(found: set[str]) -> list[tuple[str, float]]:
    """Return the jobs worth suggesting, best fit first.

    The best job needs one job-specific skill. Others need two, because sharing
    only Python does not make a data student a mechanical engineer. Office
    basics never count: Excel says little about which career suits someone.
    """
    specific = found - _office_basics()
    ranked = []
    for job, score in _job_fit(found).sort_values(ascending=False, kind="stable").items():
        shared = len(specific & set(job_skills(job)))
        if shared >= (2 if ranked else 1):
            ranked.append((job, float(score)))
    return ranked


def recommend_jobs(resume_text: str, top: int = 3) -> list[JobMatch]:
    """Return up to three jobs that fit the resume, or none if it shows too little."""
    found = find_skills(resume_text)
    return [
        JobMatch(job, score, [s for s in job_skills(job) if s in found], len(job_skills(job)))
        for job, score in _rank_jobs(found)[:top]
    ]


def _exact_name_baseline(text: str, job_title: str) -> set[str]:
    """Simplest alternative: look for O*NET's own names, whole words only."""
    table = _job_table()
    names = table.columns[table.loc[job_title] == 1]
    return {
        SKILLS[n][0] for n in names if _pattern(n).search(text)
    }


def _measure(samples, method) -> dict:
    right = extra = missed = 0
    errors = []
    for s in samples:
        expected, found = set(s["skills"]), set(method(s["text"], s["job"]))
        right += len(expected & found)
        extra += len(found - expected)
        missed += len(expected - found)
        if expected != found:
            errors.append({"resume": s["id"], "wrongly_found": sorted(found - expected),
                           "missed": sorted(expected - found)})
    precision = right / (right + extra) if right + extra else 0.0
    recall = right / (right + missed) if right + missed else 0.0
    return {
        "resumes": len(samples), "labelled_skills": right + missed,
        "correct": right, "wrongly_found": extra, "missed": missed,
        "precision": precision, "recall": recall,
        "f1": 2 * precision * recall / (precision + recall) if right else 0.0,
        "errors": errors,
    }


def _samples() -> list[dict]:
    return json.loads(SAMPLES.read_text(encoding="utf-8"))


def evaluate(split: str) -> dict:
    """Compare GradPath with the baseline on the labelled sample resumes."""
    samples = [s for s in _samples() if s["split"] == split]
    for s in samples:
        unknown = set(s["skills"]) - set(job_skills(s["job"]))
        if unknown:
            raise ValueError(f"Resume {s['id']}: not skills for this job: {sorted(unknown)}")
    return {
        "gradpath": _measure(samples, lambda text, job: find_gaps(text, job).matched),
        "baseline": _measure(samples, _exact_name_baseline),
    }


def evaluate_ranking(top: int = 10) -> dict:
    """Hide one skill from a job. How often do other jobs suggest it again?

    This uses O*NET's own data, so it does not depend on labels we wrote.
    Office basics are skipped because they are too easy to guess.
    """
    table = _job_table()
    values = table.to_numpy(float)
    fields = load_software_skills().drop_duplicates("Title").set_index("Title")[
        "O*NET-SOC Code"].str[:2].reindex(table.index).to_numpy()
    basic = values.mean(axis=0) > OFFICE_BASIC
    found = {"similar_jobs": 0, "same_field": 0, "most_common": 0}
    hidden_skills = 0

    for row in np.flatnonzero(values.sum(axis=1) >= 5):
        others = np.arange(len(values)) != row
        # Skill weights come from the other jobs only.
        tfidf = TfidfTransformer().fit(values[others])
        weights = tfidf.transform(values[others])
        for hidden in np.flatnonzero((values[row] == 1) & ~basic):
            profile = values[row].copy()
            profile[hidden] = 0
            closeness = cosine_similarity(tfidf.transform(profile[None, :]), weights)[0]
            nearest = np.argsort(-closeness, kind="stable")[:NEIGHBOURS]
            same_field = values[others][fields[others] == fields[row]]
            common = values[others].mean(axis=0)
            suggestions = {
                "similar_jobs": values[others][nearest].mean(axis=0),
                "same_field": same_field.mean(axis=0) if len(same_field) else common,
                "most_common": common,
            }
            hidden_skills += 1
            for method, share in suggestions.items():
                score = share + common / 1000  # common skills win ties
                score[(profile == 1) | basic] = -1  # suggest only new, specific skills
                found[method] += hidden in np.argsort(-score, kind="stable")[:top]
    return {
        "hidden_skills": hidden_skills, "top": top,
        **{method: count / hidden_skills for method, count in found.items()},
    }


def evaluate_careers(share: float = 0.3, rounds: int = 200) -> dict:
    """Show only some of a job's skills. Is that job suggested?

    The skills come from the job's own O*NET list, so this is easier than using
    real resumes. It is a fair way to compare methods, not a promise of accuracy.
    """
    rng = np.random.default_rng(42)
    methods = {
        "skill_mix": lambda found: [job for job, _ in _rank_jobs(found)],
        "skill_coverage": lambda found: sorted(
            JOBS, reverse=True,
            key=lambda job: sum(w for s, w in job_skills(job).items() if s in found)
            / sum(job_skills(job).values()),
        ),
    }
    results = {m: {"first": 0, "top_3": 0} for m in methods}
    for job in JOBS:
        known = list(job_skills(job))
        for _ in range(rounds):
            found = set(rng.choice(known, max(2, round(len(known) * share)), replace=False))
            for name, method in methods.items():
                ranked = method(found)
                results[name]["first"] += ranked[:1] == [job]
                results[name]["top_3"] += job in ranked[:3]
    total = len(JOBS) * rounds
    return {
        "profiles": total, "share_of_skills_shown": share,
        **{m: {k: v / total for k, v in r.items()} for m, r in results.items()},
    }


if __name__ == "__main__":
    results = {split: evaluate(split) for split in sorted({s["split"] for s in _samples()})}
    results["ranking"] = evaluate_ranking()
    results["careers"] = evaluate_careers()
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))
