"""The chemistry of the five waters, read out of the supplement of Wu and others 2016 into a working table.

Source: Wu and others 2016, Scientific Reports 6:28817, supplementary information
`41598_2016_BFsrep28817_MOESM60_ESM.doc` (CC BY 4.0), fetched into `external/` and checked against
`data/inputs.tsv`. Its Supplementary Table S1 gives, for five waters, the place and date of sampling and
twenty-one measured quantities. The values are kept as printed, commas and `ND` included: turning them into
numbers is the analysis's step, where the reading of each mark is stated.

What it writes:

    data/wu2016/table-s1.csv      one row per quantity: its label as printed, then the five waters

What it checks and does not write: `data/wu2016/formation.csv` is typed by hand from the article (which water
showed a size increase the authors mark as significant, with the figure and a fragment of the sentence). With
`--quotes` every fragment is looked for in the full text fetched from Europe PMC, and one that is not there
stops the run: a quotation is the source's own words.

    python analysis/extract_wu.py
    python analysis/extract_wu.py --quotes

Standard library only.
"""

import csv
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import doc_text  # noqa: E402
import inputs  # noqa: E402
import texts as source_texts  # noqa: E402  (this script has a function of its own called texts)

SUPPLEMENT = "external/wu2016/41598_2016_BFsrep28817_MOESM60_ESM.doc"
ARTICLE = "external/wu2016/PMC4923871.xml"
OUT = os.path.join(inputs.ROOT, "data", "wu2016")
WATERS = ["seawater", "jiaoxi_spring", "wulai_spring", "yms_spring", "soil_water"]
HEAD = ["Sample", "Seawater", "Spring Water", "Soil Water", "", "", "", "Jiaoxi", "Wulai", "YMS", "", ""]
FIRST, LAST = "GPS Location", "Zn (ppm)"


def table_s1(data):
    """The rows of Supplementary Table S1: [label, five values], in the order printed."""
    lines = doc_text.text(data).split("\n")
    at = [i for i, line in enumerate(lines) if line.startswith("Supplementary Table S1.")]
    if len(at) != 1:
        raise ValueError("the heading of Supplementary Table S1 was found %d times" % len(at))
    cells = [c.strip() for c in lines[at[0] + 1].split(" | ")]
    if cells[:len(HEAD)] != HEAD:
        raise ValueError("the head of the table reads %r, and %r was expected" % (cells[:len(HEAD)], HEAD))
    rest, rows = cells[len(HEAD):], []
    while rest:
        label, values, end = rest[0], rest[1:6], rest[6] if len(rest) > 6 else None
        if end != "" or len(values) != 5 or any(v == "" for v in values):
            raise ValueError("the row beginning %r does not have a label, five values and an end" % label)
        rows.append([label] + values)
        rest = rest[7:]
        if label == LAST:
            break
    if rows[0][0] != FIRST or rows[-1][0] != LAST:
        raise ValueError("the table runs from %r to %r, and %r to %r was expected" % (rows[0][0], rows[-1][0], FIRST, LAST))
    return rows


def as_csv(rows):
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="\n").writerows(rows)
    return buffer.getvalue()


def texts():
    """{file name: text} of the working table, from the fetched input."""
    rows = [["quantity_as_printed"] + WATERS] + table_s1(inputs.read(SUPPLEMENT))
    return {"table-s1.csv": as_csv(rows)}


def formation():
    with io.open(os.path.join(OUT, "formation.csv"), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def missing_quotes():
    """The fragments of formation.csv that are not in the article's full text."""
    text = source_texts.flat(ARTICLE)
    return [row["fragment_of_the_sentence"] for row in formation() if row["fragment_of_the_sentence"] not in text]


def main(argv):
    if argv == ["--quotes"]:
        gone = missing_quotes()
        for fragment in gone:
            print("NOT IN THE TEXT: %s" % fragment)
        print("%d of %d fragments found in the full text" % (len(formation()) - len(gone), len(formation())))
        return 1 if gone else 0
    os.makedirs(OUT, exist_ok=True)
    for name, text in texts().items():
        with io.open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote data/wu2016/%s (%d rows)" % (name, text.count("\n") - 1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
