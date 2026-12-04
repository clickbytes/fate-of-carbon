"""Carbon as a share of mass: from a formula, from two mass shares, and from a molar ratio with its denominator.

A carbon share means nothing without what it is a share of (D-0002). This script holds the three small
calculations that turn what the sources print into a share with a stated denominator, and compares each with
what the source prints.

1. From a formula. The carbon of cellulose, (C6H10O5)n, and of polygalacturonic acid, which the supplement of
   ThomasArrigo and others 2018 writes (C6H8O6)n: carbon over the mass of the repeating unit. And of eight small
   compounds, six that are known to form where nothing lives and two that living things make, to see what a
   share by mass can tell apart (C-0023). Their formulas, and which is which, are typed from general knowledge.
2. From two mass shares. The molar ratio of carbon to iron of each solid of ThomasArrigo and others 2018,
   from carbon and iron in mg per g of the freeze-dried solid (their Table S1), beside the ratio they print.
3. From a molar ratio. The carbon share of each solid of Zhou and others 2018, from the measured molar ratio
   of carbon to iron (their Table S2), under two denominators: iron as FeOOH plus the carbon alone, which is
   what their footnote describes, and iron as FeOOH plus the whole organic matter, whose own carbon share is
   in their Table S1. The source's printed share stands beside both.

Atomic masses: the abridged standard atomic weights, C 12.011, H 1.008, N 14.007, O 15.999, Ca 40.078,
Fe 55.845. They are typed here from general reference knowledge and not from a source read for this repository;
the other calculations take them from this file.

What it writes, under `analysis/results/`:

    carbon-of-formulas.csv        the formulas: two repeating units and eight small compounds
    carbon-per-iron-2018.csv      the six solids of ThomasArrigo and others 2018
    carbon-share-zhou.csv         the five solids of Zhou and others 2018

    python analysis/formula_carbon.py

Standard library only.
"""

import csv
import io
import os
import re
import sys
from math import fsum

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "analysis", "results")
MASS = {"C": 12.011, "H": 1.008, "N": 14.007, "O": 15.999, "Ca": 40.078, "Fe": 55.845}
ROUNDING = 0.05  # half a step of a value printed to one decimal
FORMULAS = [("cellulose, repeating unit", "C6H10O5"), ("polygalacturonic acid, repeating unit", "C6H8O6"),
            # C-0023. Six compounds that form where nothing lives, then two that living things make.
            ("methane", "CH4"), ("hydrogen cyanide", "HCN"), ("formaldehyde", "CH2O"), ("glycine", "C2H5NO2"),
            ("formic acid", "CH2O2"), ("urea", "CH4N2O"),
            ("glucose", "C6H12O6"), ("palmitic acid", "C16H32O2")]
# Zhou and others 2018 abbreviate the five organic matters in Table S2 and name them in Table S1.
ZHOU_NAMES = {"PPHA": "Pahokee Peat Humic Acid", "ESHA": "Elliot Soil Humic Acid", "SRFA": "Suwannee River Fulvic Acid",
              "PPFA": "Pahokee Peat Fulvic Acid", "SRNOM": "Suwannee River NOM"}


def table(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def atoms(formula):
    """{element: how many} of a formula written without brackets, such as C6H10O5 or FeOOH."""
    out = {}
    for element, count in re.findall(r"([A-Z][a-z]?)(\d*)", formula):
        if element not in MASS:
            raise ValueError("no atomic mass is held for %s" % element)
        out[element] = out.get(element, 0) + (int(count) if count else 1)
    return out


def mass(formula):
    return fsum(MASS[e] * n for e, n in atoms(formula).items())


def carbon_share(formula):
    """Carbon as a percentage of the mass of the formula."""
    return 100.0 * MASS["C"] * atoms(formula).get("C", 0) / mass(formula)


def molar_ratio(carbon_mg_per_g, iron_mg_per_g):
    """Moles of carbon per mole of iron, from the two mass shares of one solid."""
    return (carbon_mg_per_g / MASS["C"]) / (iron_mg_per_g / MASS["Fe"])


def share_from_ratio(ratio, carbon_of_the_matter_pct=None):
    """Carbon as a percentage of the solid, from moles of carbon per mole of iron, the iron counted as FeOOH.
    With no carbon share of the organic matter, the denominator is FeOOH plus the carbon alone; with one, it is
    FeOOH plus the whole organic matter."""
    carbon = ratio * MASS["C"]
    matter = carbon if carbon_of_the_matter_pct is None else carbon / (carbon_of_the_matter_pct / 100.0)
    return 100.0 * carbon / (mass("FeOOH") + matter)


def tables():
    first = [["substance", "formula", "mass_of_the_unit_g_per_mol", "carbon_pct_of_mass"]]
    for name, formula in FORMULAS:
        first.append([name, formula, "%.3f" % mass(formula), "%.2f" % carbon_share(formula)])
    second = [["sample", "carbon_mg_per_g", "iron_mg_per_g", "carbon_pct_of_dry_mass", "carbon_per_iron_from_the_mass_shares",
               "carbon_per_iron_as_the_source_prints_it"]]
    for r in table("data/thomasarrigo2018/table-s1.csv"):
        c, fe = float(r["carbon_mg_per_g"]), float(r["iron_mg_per_g"])
        second.append([r["sample"], r["carbon_mg_per_g"], r["iron_mg_per_g"], "%.1f" % (c / 10), "%.3f" % molar_ratio(c, fe),
                       r["c_to_fe_final_mol_per_mol"]])
    matter = {r["organic_matter"]: float(r["carbon_of_the_matter_pct"]) for r in table("data/zhou2018/table-s1.csv")}
    third = [["organic_matter", "carbon_per_iron_measured", "carbon_pct_as_the_source_prints_it",
              "carbon_pct_of_feooh_plus_carbon", "carbon_of_the_organic_matter_pct", "carbon_pct_of_feooh_plus_organic_matter",
              "end_minerals", "feooh_plus_carbon_least_by_rounding_pct", "feooh_plus_carbon_most_by_rounding_pct",
              "feooh_plus_organic_matter_least_by_rounding_pct", "feooh_plus_organic_matter_most_by_rounding_pct",
              "the_printed_share_is_within_the_rounding_of"]]
    for r in table("data/zhou2018/table-s2.csv"):
        ratio, own = float(r["c_to_fe_measured_mol_per_mol"]), matter[ZHOU_NAMES[r["organic_matter"]]]
        printed = float(r["carbon_of_solid_pct_as_the_source_computes_it"])
        # The ratio is printed to one decimal and so is the share: the ratio may be anywhere within half a step
        # of what is printed, and the share rises with the ratio under either denominator.
        alone = (share_from_ratio(ratio - ROUNDING), share_from_ratio(ratio + ROUNDING))
        whole = (share_from_ratio(ratio - ROUNDING, own), share_from_ratio(ratio + ROUNDING, own))
        fits = [name for name, (low, high) in (("FeOOH and carbon", alone), ("FeOOH and the organic matter", whole))
                if low - ROUNDING <= printed <= high + ROUNDING]
        third.append([r["organic_matter"], r["c_to_fe_measured_mol_per_mol"], r["carbon_of_solid_pct_as_the_source_computes_it"],
                      "%.2f" % share_from_ratio(ratio), "%.1f" % own, "%.2f" % share_from_ratio(ratio, own), r["end_minerals"],
                      "%.2f" % alone[0], "%.2f" % alone[1], "%.2f" % whole[0], "%.2f" % whole[1],
                      " or ".join(fits) if fits else "neither"])
    return first, second, third


def as_csv(rows):
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="\n").writerows(rows)
    return buffer.getvalue()


NAMES = ["carbon-of-formulas.csv", "carbon-per-iron-2018.csv", "carbon-share-zhou.csv"]


def texts():
    """{file name: text} of the three tables of results."""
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
