"""Task B9: an independent test of the resume matching on outside resumes.

Run this, follow what it says, then run it again:
    python -m gradpath.team_resumes

The resumes come from two public Kaggle datasets and are picked at random. A
person who has not read skill_names.py or used the app ticks the skills.

The resume texts may describe real people, so they stay in data/raw, which Git
ignores. Only dataset IDs, ticked skills and scores are saved in docs/results.
"""
import json
import re
import zipfile
from pathlib import Path

import pandas as pd

from gradpath import skills
from gradpath.data import ROOT

SOURCE = ROOT / "data" / "raw" / "outside_resumes"
FOLDER = ROOT / "data" / "raw" / "independent_test"
RESULTS = ROOT / "docs" / "results" / "independent_test.json"
SEED = 42
LENGTH = (300, 6000)  # characters: long enough to be a resume, short enough to read

# Dataset -> (file inside archive.zip, text column, Kaggle page)
DATASETS = {
    "livecareer": ("Resume/Resume.csv", "Resume_str", "snehaanbhawal/resume-dataset"),
    "updated": ("UpdatedResumeDataSet.csv", "Resume", "jillanisofttech/updated-resume-dataset"),
}
# Our job -> (dataset, what its category or job title must match)
PICKS = {
    "Accountants and Auditors": ("livecareer", r"^(?:staff |senior |junior )?accountant"),
    "Civil Engineers": ("updated", r"^civil engineer$"),
    "Data Scientists": ("updated", r"^data science$"),
    "Graphic Designers": ("livecareer", r"graphic designer"),
    "Human Resources Specialists": ("livecareer", r"^(?:hr|human resources) specialist"),
    "Information Security Analysts": ("updated", r"^network security engineer$"),
    "Marketing Managers": ("livecareer", r"marketing (?:manager|coordinator|specialist)"),
    "Mechanical Engineers": ("updated", r"^mechanical engineer$"),
    "Software Developers": ("updated", r"^(?:java|python|dotnet) developer$"),
    "Web Developers": ("updated", r"^web designing$"),
}

LABEL_HELP = """Resume {number} of {total}. Target job: {job}

Read the resume, then put an x next to every skill it shows, like this: [x]
- Tick a skill if you think a recruiter would agree the person has it.
- If using one tool clearly proves another skill in the list, tick both.
- Do not tick a skill the person only wants to learn or says they lack.
- If the resume shows none of them, tick the last line.
- Judge for yourself. Do not check what the app says, and do not use an AI tool.

The resume:
{text}

Skills:
"""
NONE = "None of these"


def _clean(text: str) -> str:
    """Restore line breaks and hide contact details. The wording stays the same."""
    try:
        text = text.encode("latin-1").decode("utf-8")  # repairs bullets saved wrongly
    except UnicodeError:
        pass
    text = re.sub(r"[ \t]{3,}", "\n", text.replace("\r", ""))
    text = re.sub(r"\S+@\S+|https?://\S+|www\.\S+", "[removed]", text)
    text = re.sub(
        r"\+?\(?\d[\d ().-]{7,}\d",  # phone numbers, but not "2015 - 2018"
        lambda m: m[0] if re.search(r"\b(?:19|20)\d\d\b", m[0]) else "[removed]", text)
    return re.sub(r"\n\s*\n+", "\n", text).strip()


def _load(dataset: str) -> pd.DataFrame:
    name, column, page = DATASETS[dataset]
    archive = SOURCE / dataset / "archive.zip"
    if not archive.exists():
        raise FileNotFoundError(
            f"Download https://www.kaggle.com/datasets/{page} and save it as {archive}")
    with zipfile.ZipFile(archive) as z, z.open(name) as file:
        table = pd.read_csv(file).drop_duplicates(column)
    ids = table["ID"] if "ID" in table else table.index  # else the row number
    text = table[column].astype(str)
    title = text.str.strip().str.split(r"\s{3,}", regex=True).str[0]
    kind = title if dataset == "livecareer" else table["Category"]
    return pd.DataFrame({"id": ids, "kind": kind.str.strip(), "text": text.map(_clean)})


def pick_resumes() -> list[dict]:
    """Pick one resume per job at random. The same ones are picked every time."""
    tables = {name: _load(name) for name in DATASETS}
    picked = []
    for job, (dataset, pattern) in PICKS.items():
        table = tables[dataset]
        match = table["kind"].str.contains(pattern, case=False, regex=True)
        pool = table[match & table["text"].str.len().between(*LENGTH)]
        row = pool.sample(1, random_state=SEED).iloc[0]
        picked.append({"dataset": dataset, "id": int(row["id"]), "job": job,
                       "text": row["text"], "chosen_from": len(pool)})
    return picked


def _ticked(path: Path, job: str) -> list[str] | None:
    """Return the ticked skills, or None if nothing is ticked yet."""
    rows = path.read_text(encoding="utf-8-sig").rpartition("Skills:\n")[2].splitlines()
    ticks = {row[3:].strip(): row[1:2].strip().lower() for row in rows if row.startswith("[")}
    if set(ticks) != {*skills.job_skills(job), NONE} or set(ticks.values()) - {"", "x"}:
        raise ValueError(f"{path.name}: keep every skill line, and only change [ ] to [x].")
    names = sorted(name for name, tick in ticks.items() if tick)
    if NONE in names and len(names) > 1:
        raise ValueError(f"{path.name}: tick skills or '{NONE}', not both.")
    return None if not names else [name for name in names if name != NONE]


def _report(results: dict) -> str:
    lines = ["Labels are locked. This is the score to report, even if it is low."]
    for name, key in (("GradPath", "gradpath"), ("Exact names", "baseline")):
        m = results[key]
        lines.append(f"{name}: precision {m['precision']:.1%}, recall {m['recall']:.1%}, "
                     f"F1 {m['f1']:.2f}")
    for e in results["gradpath"]["errors"]:
        lines.append(f"Resume {e['resume']}: missed {e['missed']}, "
                     f"wrongly found {e['wrongly_found']}")
    return "\n".join(lines)


def next_step() -> str:
    """Do the next step and return a message saying what happens now."""
    if RESULTS.exists():
        return _report(json.loads(RESULTS.read_text(encoding="utf-8")))

    samples = pick_resumes()
    FOLDER.mkdir(parents=True, exist_ok=True)
    todo = []
    for number, sample in enumerate(samples, 1):
        path = FOLDER / f"resume_{number:02}.txt"
        if not path.exists():
            names = sorted(skills.job_skills(sample["job"]), key=str.lower)
            path.write_text(
                LABEL_HELP.format(number=number, total=len(samples), **sample)
                + "\n".join(f"[ ] {name}" for name in [*names, NONE]) + "\n",
                encoding="utf-8")
        sample["number"], sample["skills"] = number, _ticked(path, sample["job"])
        if sample["skills"] is None:
            todo.append(path.name)
    if todo:
        return (f"Tick the skills in these files in {FOLDER}:\n  " + "\n  ".join(todo)
                + "\nCheck all ten before you run this again. Labels lock once scored.")

    tests = [{**s, "id": s["number"]} for s in samples]
    results = {
        "resumes": [{k: s[k] for k in ("number", "dataset", "id", "job", "chosen_from", "skills")}
                    for s in samples],
        "gradpath": skills._measure(tests, lambda text, job: skills.find_gaps(text, job).matched),
        "baseline": skills._measure(tests, skills._exact_name_baseline),
    }
    RESULTS.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return _report(results)


if __name__ == "__main__":
    try:
        print(next_step())
    except (ValueError, FileNotFoundError) as e:
        print(e)
