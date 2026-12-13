"""Download the public datasets into data/raw (both CC BY 4.0)."""
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gradpath.data import OCCUPATIONS_CSV, RAW, SOFTWARE_SKILLS_CSV, STUDENTS_CSV

UCI = (
    "https://archive.ics.uci.edu/static/public/697/"
    "predict+students+dropout+and+academic+success.zip"
)
ONET = "https://www.onetcenter.org/dl_files/database/db_31_0_csv/"


def fetch(url: str) -> bytes:
    print("Downloading", url)
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(fetch(UCI))) as archive:
        STUDENTS_CSV.write_bytes(archive.read("data.csv"))
    for path in (OCCUPATIONS_CSV, SOFTWARE_SKILLS_CSV):
        path.write_bytes(fetch(ONET + path.name))
    print("Saved to", RAW)


if __name__ == "__main__":
    main()
