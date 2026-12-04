"""The text of a fetched input, by the kind of file: one reading for every search and every check of a quotation.

An input is a path of `data/inputs.tsv`; its bytes are verified before they are read. The text comes in
pieces, each with its place, so that a hit can be found again:

    .xml    an article or indexed abstract in XML           one piece per recognised block
    .html   a publisher's article page                      visible text of the first article element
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
from html.parser import HTMLParser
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


class ArticleText(HTMLParser):
    """Read the article in a publisher page, leaving out scripts, navigation and related articles."""

    def __init__(self):
        super().__init__()
        self.started = False
        self.depth = 0
        self.hidden = 0
        self.fragments = []

    def handle_starttag(self, tag, attrs):
        if tag == "article" and (not self.started or self.depth):
            self.started = True
            self.depth += 1
        if self.depth and tag in ("script", "style", "nav"):
            self.hidden += 1
        if self.depth and tag == "br":
            self.fragments.append(" ")

    def handle_endtag(self, tag):
        if self.depth and tag in ("script", "style", "nav"):
            self.hidden -= 1
        if self.depth and tag in ("p", "h1", "h2", "h3", "li", "td", "div", "section"):
            self.fragments.append("\n")
        if self.depth and tag == "article":
            self.depth -= 1

    def handle_data(self, data):
        if self.depth == 1 and not self.hidden:
            self.fragments.append(data)


def html_pieces(data):
    article = ArticleText()
    article.feed(data.decode("utf-8"))
    article.close()
    pieces = line_pieces("".join(article.fragments))
    if not pieces:
        raise ValueError("the HTML input contains no readable article element")
    return pieces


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
    if kind == ".html":
        return html_pieces(data)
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
