import io

import matplotlib
import pytest
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.figure import Figure
from pypdf import PdfReader, PdfWriter

from gradpath import resume


def make_pdf(*pages):
    """Make a PDF with one page of real, selectable text per string."""
    out = io.BytesIO()
    with matplotlib.rc_context({"pdf.fonttype": 42}), PdfPages(out) as pdf:
        for text in pages:
            figure = Figure()
            figure.text(0.1, 0.5, text)
            pdf.savefig(figure)
    return out.getvalue()


def rewrite(data, change):
    writer = PdfWriter(clone_from=PdfReader(io.BytesIO(data)))
    change(writer)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def test_reads_every_page():
    text = resume.read_pdf(make_pdf("Skills: Python and SQL", "Also QuickBooks"))
    assert "Python" in text and "QuickBooks" in text


def test_joined_letters_are_split():
    assert "workflow" in resume.read_pdf(make_pdf("I improved the work\ufb02ow last year"))


def test_pdf_with_a_password_is_explained():
    locked = rewrite(make_pdf("Skills: Python and SQL"),
                     lambda w: w.encrypt("secret", algorithm="RC4-128"))
    with pytest.raises(ValueError, match="password"):
        resume.read_pdf(locked)


def test_pdf_that_opens_without_a_password_is_read():
    protected = rewrite(make_pdf("Skills: Python and SQL"),
                        lambda w: w.encrypt("", "owner", algorithm="RC4-128"))
    assert "Python" in resume.read_pdf(protected)


@pytest.mark.parametrize("data, message", [
    (b"", "could not read"),
    (b"this is not a PDF", "could not read"),
    (b"%PDF-1.7\nbroken", "could not read"),
    (b"0" * (resume.MAX_MB * 1024 * 1024 + 1), "too large"),
], ids=["empty", "not a PDF", "damaged", "too large"])
def test_bad_files_are_explained(data, message):
    with pytest.raises(ValueError, match=message):
        resume.read_pdf(data)


def test_scanned_pdf_is_explained():
    with pytest.raises(ValueError, match="no text"):
        resume.read_pdf(make_pdf(""))


def test_too_many_pages_is_explained():
    with pytest.raises(ValueError, match="pages"):
        resume.read_pdf(make_pdf(*["A page of text"] * (resume.MAX_PAGES + 1)))


def test_wrapped_sentences_are_joined():
    text = "I have used Python and SQL at work for two years. No\nexperience with Docker yet."
    assert "No experience" in resume.join_wrapped_lines(text)


@pytest.mark.parametrize("text", [
    "No experience with R\nPhotoshop\nExcel",
    "Built a booking system for a small local hotel chain\n- Python\n- SQL",
])
def test_lists_keep_their_lines(text):
    assert resume.join_wrapped_lines(text) == text


@pytest.mark.parametrize("heading", ["Languages: Python, SQL", "TECHNICAL SKILLS"])
def test_headings_start_a_new_line(heading):
    text = f"I have no experience with Docker or Kubernetes in a job\n{heading}"
    assert resume.join_wrapped_lines(text) == text
