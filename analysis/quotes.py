"""Every quotation in a record is looked up in the text of its source. A quotation is the source's own words.

The convention: in a source record or a claim, a quotation that is to be checked is a Markdown block
quotation, one or more lines beginning with `> `. Words left out inside it are marked `[…]`, and each part
between the marks must be in the text.

Where the text comes from: a source record names, in its field `locator`, the input of `data/inputs.tsv` that
holds it. A quotation in a source record is looked up in that input; a quotation in a claim is looked up in
the inputs of the sources the claim cites. A source read only as an abstract has no input here, and its
quotations are reported as not held: they were typed from the service's reply and nothing in this repository
can check them.

White space is compared as single spaces, and the two signs for micro (µ and μ) as one. Nothing else is
forgiven.

    python analysis/quotes.py          list every quotation with its verdict; exit 1 if one is not in its text

Standard library only; a quotation from a PDF needs Poppler's pdftotext (see `pdf_text.py`).
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))
import inputs  # noqa: E402
import pdf_text  # noqa: E402
import records as R  # noqa: E402
import texts  # noqa: E402

FOUND, MISSING, NOT_HELD, NOT_FETCHED, NO_TOOL = "found", "NOT IN THE TEXT", "not held", "not fetched", "no pdftotext"


def plain(text):
    return re.sub(r"\s+", " ", text.replace("µ", "μ")).strip()


def quotations(body):
    """The block quotations of a record's body, each as one string."""
    out, run = [], []
    for line in body.replace("\r\n", "\n").split("\n") + [""]:
        if line.startswith(">"):
            run.append(line[1:].strip())
        elif run:
            out.append(plain(" ".join(run)))
            run = []
    return [q for q in out if q]


def parts(quotation):
    return [p for p in (plain(x) for x in quotation.split("[…]")) if p]


def held_by(record, by_id, manifest):
    """The inputs in which a record's quotations are looked up."""
    if record["kind"] == "source":
        sources = [record]
    else:
        sources = [by_id[i] for i in R.aslist(record, "sources") if i in by_id]
    return [s["fields"].get("locator", "") for s in sources if s["fields"].get("locator", "") in manifest]


def check(records=None, text_of=None, have=None, manifest=None):
    """[(record id, quotation, verdict, where)] for every block quotation of the source records and the claims.

    The arguments are for the tests, which pass records, texts and a manifest of their own."""
    by_id = R.load_all() if records is None else records
    manifest = {r["path"] for r in inputs.manifest()} if manifest is None else set(manifest)
    text_of = text_of or texts.flat
    have = have or inputs.have
    cache, out = {}, []

    def text(rel):
        if rel not in cache:
            if not have(rel):
                cache[rel] = NOT_FETCHED
            else:
                try:
                    cache[rel] = plain(text_of(rel))
                except pdf_text.NoTool:
                    cache[rel] = NO_TOOL
        return cache[rel]

    for rid in sorted(by_id):
        record = by_id[rid]
        if record["kind"] not in ("source", "claim"):
            continue
        places = held_by(record, by_id, manifest)
        for quotation in quotations(record["body"]):
            if not places:
                out.append((rid, quotation, NOT_HELD, ""))
                continue
            seen = []
            for rel in places:
                t = text(rel)
                if t in (NOT_FETCHED, NO_TOOL):
                    seen.append((t, rel))
                else:
                    seen.append((FOUND if all(p in t for p in parts(quotation)) else MISSING, rel))
            # found in one text is found; a text that could not be read leaves the question open; otherwise missing
            best = ([s for s in seen if s[0] == FOUND] or [s for s in seen if s[0] in (NOT_FETCHED, NO_TOOL)] or seen)[0]
            out.append((rid, quotation, best[0], best[1]))
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    rows = check()
    for rid, quotation, verdict, where in rows:
        short = quotation if len(quotation) <= 70 else quotation[:69] + "…"
        print("%-7s %-16s %-45s %s" % (rid, verdict, where, short))
    count = {v: sum(1 for r in rows if r[2] == v) for v in (FOUND, MISSING, NOT_HELD, NOT_FETCHED, NO_TOOL)}
    print("%d quotations: %d found in the text held, %d not in it, %d from sources of which no text is held, "
          "%d whose input is not fetched, %d that need pdftotext"
          % (len(rows), count[FOUND], count[MISSING], count[NOT_HELD], count[NOT_FETCHED], count[NO_TOOL]))
    return 1 if count[MISSING] else 0


if __name__ == "__main__":
    sys.exit(main())
