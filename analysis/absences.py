"""What was looked for and how often it was found: the searches behind every statement that something is absent.

"Not found" without the query is an assertion; with it, it can be checked. Each search here names an input of
`data/inputs.tsv`, a pattern and what the pattern is meant to catch. A run counts the occurrences and writes
every one with the words around it, so that a reader can see what the hits are and that none of them is the
thing said to be absent.

What it writes, under `analysis/results/`:

    searches.csv       one row per search: the input, its SHA-256, the pattern, how many occurrences
    search-hits.csv    one row per occurrence: its place in the input and the words around it

    python analysis/absences.py                  run the searches and write the two tables
    python analysis/absences.py PATH PATTERN     try a pattern on one input and print the occurrences

The searches run on the article texts, the Word supplement and the spreadsheet. None runs on a PDF, so the
tables do not depend on which pdftotext a machine has.

Standard library only.
"""

import csv
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inputs  # noqa: E402
import texts  # noqa: E402

OUT = os.path.join(inputs.ROOT, "analysis", "results")
WU = "external/wu2016/PMC4923871.xml"
WU_SUPP = "external/wu2016/41598_2016_BFsrep28817_MOESM60_ESM.doc"
LAKE = "external/reche2025/article.txt"
LAKE_DATA = "external/reche2025/10533_2025_1284_MOESM1_ESM.xls"

MASS_SHARE = (r"wt\.? ?%|weight ?%|% ?\(?w/w\)?|dry[ -](?:weight|mass|matter)|mg/g|µg/mg|μg/mg|per gram|"
              r"elemental analy|(?-i:\bCHNS?\b)|loss on ignition|ash[- ]free")

# (name, input, what the pattern is meant to catch, pattern, ignore case)
SEARCHES = [
    ("wu-carbon", WU, "any mention of carbon, carbonates included", r"carbon", True),
    ("wu-carbon-not-carbonate", WU, "carbon other than in the word carbonate", r"carbon(?!at)", True),
    ("wu-carbon-abbreviations", WU, "organic carbon by its abbreviations", r"\b(?:DOC|TOC|POC|TIC)\b", False),
    ("wu-mass-share", WU, "a quantity given as a share of mass", MASS_SHARE, True),
    ("wu-elements-of-the-particles", WU, "the methods that name what the particles are made of",
     r"energy-dispersive|\bEDX\b|X-ray diffraction|\bXRD\b|proteomic", True),
    ("wu-supplement-carbon", WU_SUPP, "any mention of carbon, by word or abbreviation", r"carbon|\b(?:DOC|TOC|POC|TIC)\b", True),
    ("lake-carbon", LAKE, "any mention of carbon, carbonates included", r"carbon", True),
    ("lake-carbon-not-carbonate", LAKE, "carbon other than in the word carbonate", r"carbon(?!at)", True),
    ("lake-carbon-abbreviations", LAKE, "organic carbon by its abbreviations", r"\b(?:DOC|TOC|POC|TIC)\b", False),
    ("lake-mass-share", LAKE, "a quantity given as a share of mass", MASS_SHARE, True),
    ("lake-binder", LAKE, "every mention of the binder", r"EDTA", False),
    ("lake-binder-concentrations", LAKE, "a concentration of 2, 4 or 8 mmol/L, or a series of concentrations",
     r"\b[248] ?(?:mmol/L|mM)\b|\bdoses?\b|dosage|concentration series|series of concentrations|"
     r"increasing concentrations?|concentration gradient", True),
    ("lake-data-carbon", LAKE_DATA, "any mention of carbon or of mass in a cell that holds text",
     r"carbon|\b(?:DOC|TOC|POC|COD|COT)\b|\bpeso\b|\bmasa\b|\bmass\b|weight", True),
    ("lake-data-binder", LAKE_DATA, "every cell that names the binder", r"EDTA", False),
]


def occurrences(rel, pattern, ignore_case, width=70):
    """[(place, context)] of every occurrence of a pattern in an input."""
    out = []
    for place, text in texts.pieces(rel):
        for m in re.finditer(pattern, text, re.I if ignore_case else 0):
            a, b = max(0, m.start() - width), min(len(text), m.end() + width)
            out.append((place, ("…" if a else "") + text[a:b] + ("…" if b < len(text) else "")))
    return out


def tables():
    """(searches, hits): two lists of rows, each led by its header."""
    searches = [["search", "input", "sha256_of_input", "meant_to_catch", "pattern", "case", "occurrences"]]
    hits = [["search", "occurrence", "place", "words_around_it"]]
    for name, rel, meant, pattern, ignore_case in SEARCHES:
        found = occurrences(rel, pattern, ignore_case)
        searches.append([name, rel, inputs.row(rel)["sha256"], meant, pattern,
                         "ignored" if ignore_case else "as written", len(found)])
        for i, (place, context) in enumerate(found, 1):
            hits.append([name, i, place, context])
    return searches, hits


def as_csv(rows):
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="\n").writerows(rows)
    return buffer.getvalue()


NAMES = ["searches.csv", "search-hits.csv"]


def texts_out():
    """{file name: text} of the two tables, from the fetched inputs."""
    return dict(zip(NAMES, (as_csv(t) for t in tables())))


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(argv) == 2:
        found = occurrences(argv[0], argv[1], True)
        for place, context in found:
            print("%s\t%s" % (place, context))
        print("%d occurrences, case ignored" % len(found))
        return 0
    if argv:
        sys.exit(__doc__)
    os.makedirs(OUT, exist_ok=True)
    for name, text in texts_out().items():
        with io.open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote analysis/results/%s (%d rows)" % (name, len(list(csv.reader(io.StringIO(text)))) - 1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
