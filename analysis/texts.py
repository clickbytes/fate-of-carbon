"""The text of a fetched input, by the kind of file: one reading for every search and every check of a quotation.

An input is a path of `data/inputs.tsv`; its bytes are verified before they are read. The text comes in
pieces, each with its place, so that a hit can be found again:

    .xml    an article in JATS, as Europe PMC serves it     one piece per paragraph, heading, caption or cell
    .txt    a text already extracted                        one piece per line
    .doc    an old Word file                                one piece per line of `doc_text.text`
    .pdf    a PDF                                           one piece per line of Poppler's `pdftotext -layout`
    .xls    an old Excel file                               one piece per cell that holds text

    pieces(path)    [(place, text)]
    flat(path)      all of it as one string with single spaces, for looking up a quotation

    python analysis/texts.py PATH        print the pieces

Standard library only; a PDF needs Poppler's pdftotext (see `pdf_text.py`).
"""

import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import doc_text  # noqa: E402
import inputs  # noqa: E402
import pdf_text  # noqa: E402
import xls_cells  # noqa: E402

BLOCK_END = re.compile(r"</(?:p|title|caption|td|th|ref|label|article-title|abstract|kwd)>")


def squeeze(text):
    return re.sub(r"\s+", " ", text).strip()


def xml_pieces(data):
    """Paragraphs, headings, captions and cells of a JATS article, tags removed, in the order of the file."""
    text = BLOCK_END.sub("\n", data.decode("utf-8", "replace").replace("\r", " ").replace("\n", " "))
    out = []
    for block in text.split("\n"):
        piece = squeeze(html.unescape(re.sub(r"<[^>]+>", "", block)))
        if piece:
            out.append(("piece %d" % (len(out) + 1), piece))
    return out


def line_pieces(text):
    return [("line %d" % i, squeeze(line)) for i, line in enumerate(text.replace("\r\n", "\n").split("\n"), 1)
            if line.strip()]


def xls_pieces(data):
    out = []
    for name, cells in xls_cells.sheets(data):
        for (row, col), value in sorted(cells.items()):
            if isinstance(value, str) and value.strip():
                out.append(("sheet '%s' row %d column %d" % (name, row + 1, col + 1), squeeze(value)))
    return out


def pieces(rel):
    """[(place, text)] of an input named in the manifest. Its bytes are verified first."""
    data = inputs.read(rel)
    kind = os.path.splitext(rel)[1].lower()
    if kind == ".xml":
        return xml_pieces(data)
    if kind == ".txt":
        return line_pieces(data.decode("utf-8", "replace"))
    if kind == ".doc":
        return line_pieces(doc_text.text(data))
    if kind == ".pdf":
        return line_pieces(pdf_text.text(os.path.join(inputs.ROOT, rel)))
    if kind == ".xls":
        return xls_pieces(data)
    raise ValueError("no reading is written for a file of kind %s: %s" % (kind, rel))


def flat(rel):
    """All the text of an input as one string with single spaces."""
    return squeeze(" ".join(text for _, text in pieces(rel)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    for place, text in pieces(sys.argv[1]):
        print("%s\t%s" % (place, text))
