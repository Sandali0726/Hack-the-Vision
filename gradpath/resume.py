"""Reads the text of an uploaded PDF resume. Nothing is saved."""
import io
import re
import unicodedata

from pypdf import PdfReader

MAX_MB = 5
MAX_PAGES = 10
MIN_CHARACTERS = 20  # less than this usually means the PDF is a scanned picture
MIN_WRAP_WIDTH = 40  # shorter lines are usually lists, not wrapped sentences


def join_wrapped_lines(text: str) -> str:
    """Rejoin sentences that a PDF splits over several lines.

    Without this, "No experience with / Docker" would count as knowing Docker.
    A line was probably wrapped if the next line's first word had no room on it.
    """
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    width = max(map(len, lines), default=0)
    if width < MIN_WRAP_WIDTH:
        return "\n".join(lines)
    joined = lines[0]
    for line, following in zip(lines, lines[1:]):
        full = len(line) + 1 + len(following.split()[0]) > 0.85 * width
        # A bullet point, or a heading such as "Skills:" or "EDUCATION"
        new_item = re.match(r"[^\w\s(]|[A-Z][\w &/]{0,30}:|[A-Z][A-Z &/]{3,}$", following)
        joined += (" " if full and not new_item else "\n") + following
    return joined


def read_pdf(data: bytes) -> str:
    """Return the text of a PDF. Raise ValueError with clear advice if we can't."""
    if len(data) > MAX_MB * 1024 * 1024:
        raise ValueError(f"This PDF is too large. Use one under {MAX_MB} MB.")
    try:
        reader = PdfReader(io.BytesIO(data))
        # Some PDFs are marked as protected but open with an empty password.
        locked = reader.is_encrypted and not reader.decrypt("")
        pages = 0 if locked else len(reader.pages)
        text = ""
        if 0 < pages <= MAX_PAGES:
            text = "\n".join(page.extract_text() for page in reader.pages)
    except Exception as e:  # damaged files can fail in many different ways
        raise ValueError("We could not read this PDF. Paste your resume text instead.") from e

    if locked:
        raise ValueError("This PDF has a password. Remove it, or paste your resume text instead.")
    if pages > MAX_PAGES:
        raise ValueError(f"This PDF has {pages} pages. Use a resume of up to {MAX_PAGES} pages.")
    # PDFs can store letter pairs such as "fi" as one character. This splits them.
    text = unicodedata.normalize("NFKC", text)
    text = join_wrapped_lines(text)
    if len(text) < MIN_CHARACTERS:
        raise ValueError(
            "We found no text in this PDF. It may be a scanned picture. "
            "Paste your resume text instead."
        )
    return text
