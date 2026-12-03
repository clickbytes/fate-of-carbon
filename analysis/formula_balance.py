"""Balances of formulas: the atoms of a compound beside the atoms of the small compounds it could be built from.

No chemical step makes or unmakes an atom (C-0026). So a compound can be built from a set of others only if
the atoms balance, element by element. This script holds the balances that the second iteration named in its
prediction, before anything was read (I-0002), and says of each whether it holds.

A balance says which atoms are needed. It says nothing of a path: that the atoms of five molecules of hydrogen
cyanide are those of adenine does not say that adenine forms from them, how fast, or beside what else. Other
sets of small compounds balance for the same product.

The balances:

1. adenine from hydrogen cyanide alone;
2. ribose from formaldehyde alone;
3. glycine from hydrogen cyanide, formaldehyde and water;
4. a nucleotide, adenosine monophosphate, from its base, its sugar and phosphoric acid, with water given off;
5. the same nucleotide from hydrogen cyanide, formaldehyde and phosphoric acid;
6. two chains of amino acids, of two and of three units of glycine: one water given off for each join.

A part with a negative count is given off. The formulas are typed from general knowledge and not from a source
read for this repository; the test holds the arithmetic and cannot hold the formulas.

What it writes, under `analysis/results/`:

    formula-balances.csv      one row for each balance

    python analysis/formula_balance.py

Standard library only.
"""

import csv
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "analysis", "results")
WATER = "H2O"
# (the product, its formula, the parts as (how many, formula); a negative count is given off)
BALANCES = [
    ("adenine", "C5H5N5", [(5, "HCN")]),
    ("ribose", "C5H10O5", [(5, "CH2O")]),
    ("glycine", "C2H5NO2", [(1, "HCN"), (1, "CH2O"), (1, WATER)]),
    ("adenosine monophosphate, from its base, its sugar and phosphoric acid", "C10H14N5O7P",
     [(1, "C5H5N5"), (1, "C5H10O5"), (1, "H3PO4"), (-2, WATER)]),
    ("adenosine monophosphate, from hydrogen cyanide, formaldehyde and phosphoric acid", "C10H14N5O7P",
     [(5, "HCN"), (5, "CH2O"), (1, "H3PO4"), (-2, WATER)]),
    ("glycylglycine, a chain of two", "C4H8N2O3", [(2, "C2H5NO2"), (-1, WATER)]),
    ("triglycine, a chain of three", "C6H11N3O4", [(3, "C2H5NO2"), (-2, WATER)]),
]
NAMES = ["formula-balances.csv"]


def count(formula):
    """{element: how many} of a formula written without brackets, such as C5H5N5 or H3PO4."""
    if not re.fullmatch(r"(?:[A-Z][a-z]?\d*)+", formula):
        raise ValueError("not a formula written without brackets: %r" % formula)
    out = {}
    for element, n in re.findall(r"([A-Z][a-z]?)(\d*)", formula):
        out[element] = out.get(element, 0) + (int(n) if n else 1)
    return out


def total(parts):
    """The atoms of a list of (how many, formula), added up; a negative count takes atoms away."""
    out = {}
    for n, formula in parts:
        for element, k in count(formula).items():
            out[element] = out.get(element, 0) + n * k
    return {element: k for element, k in out.items() if k}


def left_over(product, parts):
    """{element: atoms of the product that the parts do not account for}; empty where the balance holds.
    A negative number is an atom that the parts hold and the product does not."""
    have, need = total(parts), count(product)
    return {e: need.get(e, 0) - have.get(e, 0) for e in sorted(set(have) | set(need)) if need.get(e, 0) != have.get(e, 0)}


def chain(unit, n):
    """The atoms of a chain of n units joined in a row: the n units less one water for each of the n - 1 joins."""
    if n < 1:
        raise ValueError("a chain has at least one unit")
    return total([(n, unit), (-(n - 1), WATER)])


def written(atoms):
    """A count of atoms as a formula, carbon first, then hydrogen, then the rest by letter."""
    order = [e for e in ("C", "H") if e in atoms] + sorted(e for e in atoms if e not in ("C", "H"))
    return "".join("%s%s" % (e, atoms[e] if atoms[e] != 1 else "") for e in order)


def parts_written(parts):
    out = ""
    for i, (n, formula) in enumerate(parts):
        sign = "- " if n < 0 else ("+ " if i else "")
        out += "%s%s%s " % (sign, "%d " % abs(n) if abs(n) != 1 else "", formula)
    return out.strip()


def tables():
    rows = [["product", "formula", "built_from", "atoms_of_the_parts", "carbon_atoms", "waters_given_off",
             "the_balance_holds", "left_over"]]
    for name, formula, parts in BALANCES:
        rest = left_over(formula, parts)
        rows.append([name, formula, parts_written(parts), written(total(parts)), count(formula).get("C", 0),
                     sum(-n for n, part in parts if part == WATER and n < 0),
                     "no" if rest else "yes", " ".join("%s:%+d" % (e, k) for e, k in rest.items())])
    return (rows,)


def as_csv(rows):
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="\n").writerows(rows)
    return buffer.getvalue()


def texts():
    """{file name: text} of the one table of results."""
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
