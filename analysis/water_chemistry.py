"""Which measured quantity of five waters goes with whether particles formed in them? (prediction W1)

Inputs, both committed working tables:

    data/wu2016/table-s1.csv     Supplementary Table S1 of Wu and others 2016, every value as printed
    data/wu2016/formation.csv    for each water, whether the article marks its size increase as significant;
                                 typed by hand from the article, each row with the fragment it rests on

The unit is a water: five of them, of which four showed a size increase after filtration through 0.22 µm and
one week, and one, the soil water, did not. With one water on one side there is nothing to test. What can be
done is a count, and that is all this script does.

For each of the twenty-one measured quantities of Table S1 (the place and the date of sampling are left out)
it says where the soil water stands among the five: alone at the bottom, alone at the top, or neither. A
quantity for which it stands alone at one end separates the water that formed no particles from the four that
did. The same is counted for each of the other four waters, because a water picked at random from five stands
alone at one end of a quantity without ties two times in five: about eight of twenty-one, if the quantities
were independent, which they are not.

How a printed cell is read. A comma that groups thousands is removed. `ND`, not detected, is taken as lower
than every detected value and as tied with every other `ND`; the detection limits are not in the supplement.

What it writes, under `analysis/results/`:

    water-chemistry.csv     one row per quantity: the five values as printed and where the soil water stands
    water-extremes.csv      one row per water: in how many quantities it stands alone at the bottom or the top

    python analysis/water_chemistry.py

Standard library only.
"""

import csv
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "analysis", "results")
WATERS = ["seawater", "jiaoxi_spring", "wulai_spring", "yms_spring", "soil_water"]
NOT_MEASURED = ["GPS Location", "Sampling Date"]
NOT_DETECTED = float("-inf")


def table(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def value(cell):
    """A printed cell as a number; `ND` is below every number."""
    cell = cell.strip()
    if cell == "ND":
        return NOT_DETECTED
    return float(cell.replace(",", ""))


def place(values, water):
    """Where one water stands among the five: 'alone at the bottom', 'alone at the top' or 'neither'."""
    mine = values[water]
    others = [v for w, v in values.items() if w != water]
    if all(mine < v for v in others):
        return "alone at the bottom"
    if all(mine > v for v in others):
        return "alone at the top"
    return "neither"


def quantities():
    """[(name as printed, {water: printed cell}, {water: number})] for the measured quantities."""
    out = []
    for r in table("data/wu2016/table-s1.csv"):
        if r["quantity_as_printed"] in NOT_MEASURED:
            continue
        printed = {w: r[w] for w in WATERS}
        out.append((r["quantity_as_printed"], printed, {w: value(c) for w, c in printed.items()}))
    return out


def formed():
    """{water: 'yes' or 'no'} for the five waters as filtered, without the preparation with added salt."""
    return {r["water"]: r["size_increase_marked_significant"] for r in table("data/wu2016/formation.csv")
            if r["water"] in WATERS}


def tables():
    q = quantities()
    did = formed()
    first = [["quantity_as_printed"] + WATERS + ["soil_water_stands", "waters_not_detected",
                                                  "waters_that_formed_particles_above_the_soil_water"]]
    for name, printed, values in q:
        above = sum(1 for w in WATERS if did[w] == "yes" and values[w] > values["soil_water"])
        first.append([name] + [printed[w] for w in WATERS]
                     + [place(values, "soil_water"), sum(1 for v in values.values() if v == NOT_DETECTED),
                        "%d of %d" % (above, sum(1 for w in WATERS if did[w] == "yes"))])
    second = [["water", "size_increase_marked_significant", "quantities", "alone_at_the_bottom", "alone_at_the_top",
               "alone_at_either_end"]]
    for w in WATERS:
        low = sum(1 for _, _, values in q if place(values, w) == "alone at the bottom")
        high = sum(1 for _, _, values in q if place(values, w) == "alone at the top")
        second.append([w, did[w], len(q), low, high, low + high])
    return first, second


def as_csv(rows):
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="\n").writerows(rows)
    return buffer.getvalue()


NAMES = ["water-chemistry.csv", "water-extremes.csv"]


def texts():
    """{file name: text} of the two tables of results."""
    return dict(zip(NAMES, (as_csv(t) for t in tables())))


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, text in texts().items():
        with io.open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote analysis/results/%s" % name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
