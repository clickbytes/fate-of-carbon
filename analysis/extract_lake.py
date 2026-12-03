"""The binder at five concentrations, read out of the lake paper's spreadsheet into working tables.

Source: Reche and others 2025, supplementary data `10533_2025_1284_MOESM1_ESM.xls` (CC BY 4.0), fetched into
`external/` and checked against `data/inputs.tsv`. Two sheets are read:

- `Exp. EDTA`: five blocks side by side, one per concentration of the binder (2, 4, 6, 8, 10 mmol/L). Each
  block has seven columns of readings, for a first vial (sheet rows 8 to 16) and a second (rows 20 to 28),
  and the sheet's own mean under each column.
- `Final Data`, block `Experimento EDTA`: for 0, 2, 4, 6, 8 and 10 mmol/L and each vial, five of the seven
  column means, the mean of those five, and for each concentration the mean of the two vials and its
  standard error.
- `Final Data`, block `Experimento Inicial- Control`: the same for the first phase, the assembly before the
  binder, at 0, 23, 47, 79, 94 and 119 hours.

What it writes, under `data/reche2025/`:

    edta-readings.csv     every reading: concentration, vial, column of the block, row of the block, size in nm
    edta-columns.csv      every column: how many readings, their mean, and the mean the sheet holds for it
    edta-final.csv        the paper's own final block for the binder, as it stands in the sheet
    phase1-final.csv      the paper's own final block for the first phase, as it stands in the sheet

The layout is asserted and not assumed: the labels of the blocks, of the vials and of the rows of means are
compared with the sheet, and a sheet that differs stops the run.

One more table of that folder is not made here: `water.csv`, the chemistry of the two lake waters, is typed by
hand from the article, each row with the fragment of the sentence it rests on. `--quotes` looks every fragment
up in the article's text and checks that each value stands in its own fragment.

    python analysis/extract_lake.py
    python analysis/extract_lake.py --quotes

Standard library only.
"""

import csv
import io
import os
import sys
from math import fsum

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inputs  # noqa: E402
import texts as source_texts  # noqa: E402  (this script has a function of its own called texts)
import xls_cells  # noqa: E402

SOURCE = "external/reche2025/10533_2025_1284_MOESM1_ESM.xls"
ARTICLE = "external/reche2025/article.txt"
OUT = os.path.join(inputs.ROOT, "data", "reche2025")
BLOCKS = [(2, 1), (4, 9), (6, 17), (8, 25), (10, 33)]          # concentration in mmol/L, first column of its block
VIALS = [(1, 6, range(7, 16), 16), (2, 18, range(19, 28), 28)]  # vial, row of its label, rows of readings, row of means
FINAL_FIRST_ROW = 20
FINAL_DOSES = [0, 2, 4, 6, 8, 10]
PHASE1_FIRST_ROW = 4
PHASE1_HOURS = [0, 23, 47, 79, 94, 119]


def number(x):
    """A float as the shortest text that reads back to it."""
    return repr(float(x)) if not float(x).is_integer() else str(int(x))


def expect(cells, where, test, what):
    value = cells.get(where)
    if not test(value):
        raise ValueError("cell %s holds %r, and %s was expected: the sheet is not laid out as this script reads it"
                         % (where, value, what))


def tables(data):
    """(readings, columns, final, first phase): four lists of rows, each led by its header."""
    book = dict(xls_cells.sheets(data))
    sheet, final = book["Exp. EDTA"], book["Final Data"]
    for dose, c0 in BLOCKS:
        expect(sheet, (5, c0), lambda v, d=dose: isinstance(v, str) and ("EDTA %d mM" % d) in v, "the label of %d mM" % dose)
    for vial, label_row, _, mean_row in VIALS:
        expect(sheet, (label_row, 1), lambda v, n=vial: isinstance(v, str) and v.strip().endswith("plica %d" % n),
               "the label of vial %d" % vial)
        expect(sheet, (mean_row, 0), lambda v: v == "Media", "the label of the row of means")
    readings = [["concentration_mmol_per_l", "vial", "column", "row", "size_nm"]]
    columns = [["concentration_mmol_per_l", "vial", "column", "readings", "mean_nm", "mean_in_sheet_nm"]]
    for dose, c0 in BLOCKS:
        for vial, _, rows, mean_row in VIALS:
            for k in range(7):
                got = [(i + 1, sheet[(r, c0 + k)]) for i, r in enumerate(rows) if isinstance(sheet.get((r, c0 + k)), float)]
                for i, v in got:
                    readings.append([dose, vial, k + 1, i, number(v)])
                held = sheet.get((mean_row, c0 + k))
                mean = fsum(v for _, v in got) / len(got)
                columns.append([dose, vial, k + 1, len(got), "%.3f" % mean,
                                number(held) if isinstance(held, float) else ""])
    kept = ["kept_1_nm", "kept_2_nm", "kept_3_nm", "kept_4_nm", "kept_5_nm", "vial_mean_nm", "mean_of_vials_nm",
            "standard_error_nm"]

    def block(first_row, steps, what):
        rows, r = [], first_row
        for step in steps:
            expect(final, (r, 0), lambda v, s=step: v == float(s), "the %s %d" % (what, step))
            for vial in (1, 2):
                expect(final, (r, 1), lambda v, n=vial: isinstance(v, str) and v.strip().endswith("plica %d" % n),
                       "the label of vial %d" % vial)
                total = [final.get((r, 8)), final.get((r, 9))] if vial == 2 else ["", ""]
                rows.append([step, vial] + [number(final[(r, c)]) for c in range(2, 8)]
                            + [number(x) if isinstance(x, float) else "" for x in total])
                r += 1
        return rows

    expect(final, (1, 0), lambda v: isinstance(v, str) and v.startswith("Experimento Inicial"), "the heading of the first block")
    expect(final, (3, 0), lambda v: v == "Tiempo (h)", "the head of the column of times")
    first = [["hours", "vial"] + kept] + block(PHASE1_FIRST_ROW, PHASE1_HOURS, "time")
    expect(final, (17, 0), lambda v: v == "Experimento EDTA", "the heading of the block")
    out = [["concentration_mmol_per_l", "vial"] + kept] + block(FINAL_FIRST_ROW, FINAL_DOSES, "concentration")
    return readings, columns, out, first


def as_csv(rows):
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="\n").writerows(rows)
    return buffer.getvalue()


NAMES = ["edta-readings.csv", "edta-columns.csv", "edta-final.csv", "phase1-final.csv"]


def texts():
    """{file name: text} of the four working tables, from the fetched input."""
    return dict(zip(NAMES, (as_csv(t) for t in tables(inputs.read(SOURCE)))))


def water():
    """The chemistry of the two lake waters, typed by hand from the article: data/reche2025/water.csv."""
    with io.open(os.path.join(OUT, "water.csv"), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def missing_quotes():
    """What is wrong with water.csv, as a list of sentences: a fragment that is not in the article's text, or a
    row whose value or whose lake is not inside its own fragment."""
    text = source_texts.flat(ARTICLE)
    wrong = []
    for row in water():
        fragment = row["fragment_of_the_sentence"]
        if fragment not in text:
            wrong.append("not in the text: %s" % fragment)
        if row["value"] not in fragment or row["lake"] not in fragment.lower():
            wrong.append("%s of %s, %s, is not in its own fragment" % (row["quantity"], row["lake"], row["value"]))
    return wrong


def main(argv):
    if argv == ["--quotes"]:
        wrong = missing_quotes()
        for line in wrong:
            print(line)
        print("%d rows of water.csv, %d of them wrong" % (len(water()), len(wrong)))
        return 1 if wrong else 0
    os.makedirs(OUT, exist_ok=True)
    for name, text in texts().items():
        with io.open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote data/reche2025/%s (%d rows)" % (name, text.count("\n") - 1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
