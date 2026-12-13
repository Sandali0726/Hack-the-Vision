"""Turn docs/DOCUMENTATION.md into docs/GradPath_Documentation.pdf.

Needs pandoc, and Chrome or Edge.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
SOURCE = DOCS / "DOCUMENTATION.md"
PDF = DOCS / "GradPath_Documentation.pdf"
MAX_MB = 10  # SVC's upload limit

BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "google-chrome",
    "chromium",
]

STYLE = """<style>
@page { size: A4; margin: 18mm 17mm; }
html { font: 10.5pt/1.5 "Segoe UI", Arial, sans-serif; color: #1b2733; }
body { max-width: none; margin: 0; padding: 0; }
h1 { font-size: 24pt; line-height: 1.2; margin: 0 0 6pt; color: #174a84; }
h2 { font-size: 16pt; margin: 22pt 0 6pt; color: #174a84; border-bottom: 1px solid #c8d3de; }
h3 { font-size: 12.5pt; margin: 14pt 0 4pt; }
h4 { font-size: 11pt; margin: 12pt 0 4pt; }
h1, h2, h3, h4 { break-after: avoid; }
p, ul, ol { margin: 0 0 7pt; } li { margin: 2pt 0; }
table { display: table; width: 100%; border-collapse: collapse; margin: 6pt 0 10pt; font-size: 9.5pt; }
th, td { border: 1px solid #c8d3de; padding: 4pt 6pt; text-align: left; vertical-align: top; }
th { background: #eef3f8; } table, tr, img, li { break-inside: avoid; }
img { display: block; max-width: 100%; max-height: 118mm; margin: 6pt auto; }
img[src^="results/"] { max-height: 72mm; }
p:has(+ p > img), p:has(+ table) { break-after: avoid; }
mark { background: #ffe66b; }
a { color: #1f5fa8; overflow-wrap: anywhere; } code { font-size: 9.5pt; }
</style>"""


def main() -> None:
    text = SOURCE.read_text(encoding="utf-8")
    notes = re.findall(r"\[TEAM: .*?\]", text)
    browser = next((b for b in BROWSERS if Path(b).exists() or shutil.which(b)), None)
    if not shutil.which("pandoc") or not browser:
        sys.exit("Install pandoc, and Chrome or Edge, then try again.")

    page = DOCS / "_print.html"
    try:
        body = subprocess.run(
            ["pandoc", "-f", "gfm", "-t", "html", str(SOURCE)],
            check=True, capture_output=True, encoding="utf-8",
        ).stdout
        # Highlight unfinished notes so they cannot be missed.
        body = re.sub(r"\[TEAM: .*?\]", r"<mark>\g<0></mark>", body, flags=re.S)
        page.write_text(
            f'<!doctype html><html lang="en"><meta charset="utf-8">'
            f"<title>GradPath: project documentation</title>{STYLE}<body>{body}</body></html>",
            encoding="utf-8",
        )
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
            subprocess.run(
                [browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                 f"--user-data-dir={profile}", f"--print-to-pdf={PDF}", page.as_uri()],
                check=True, capture_output=True, timeout=120,
            )
    finally:
        page.unlink(missing_ok=True)

    size = PDF.stat().st_size / 1_000_000
    print(f"Saved {PDF} ({size:.1f} MB)")
    if size > MAX_MB:
        print(f"WARNING: over SVC's {MAX_MB} MB limit")
    for note in notes:
        print("NOT READY:", note)


if __name__ == "__main__":
    main()
