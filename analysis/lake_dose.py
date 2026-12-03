"""The binder at five concentrations: does the size after the binder follow its concentration? (prediction L1)

Inputs, all committed working tables read out of the spreadsheet of Reche and others 2025 by `extract_lake.py`:

    data/reche2025/edta-readings.csv    every reading of the sheet `Exp. EDTA`
    data/reche2025/edta-columns.csv     the mean under each column, as computed here and as the sheet holds it
    data/reche2025/edta-final.csv       the source's own final block: five of seven column means for each vial
    data/reche2025/phase1-final.csv     the source's own final block for the first phase, before the binder

and one typed by hand from the article, each value with the fragment of the sentence that gives it:

    data/reche2025/water.csv            dissolved organic carbon, pH, calcium and iron of the two lake waters

The experiment with the binder at several concentrations was run on the water of Hummingbird Lake: the article
says its second experiment was, and the spreadsheet names no lake.

The unit is a vial: two at each of five concentrations, ten in all. A reading of the instrument is not an
independent sample, so the readings of a vial are first made one number, in three ways that are all reported:
the mean of all its readings, their median, and the source's own vial mean, which keeps five of the seven
column means.

Measures.

- The rank correlation (Spearman) of concentration and size over the ten vials.
- How often chance alone gives one as extreme: every distinct way of giving the ten vial values to the five
  concentrations, two to each, is enumerated, 10!/(2!)^5 = 113,400 of them, and the share whose correlation is
  at least as far from zero is reported. Exact; no random numbers. The functions are in `rank_statistics.py`.
- The rank correlation over the five means of two vials; the size at the lowest concentration over the size at
  the highest; the smallest vial value at any concentration.
- The smallest vial value over the source's own mean size at each hour of the first phase, the first of which
  is the size before anything assembled.
- The lowest concentration of the binder over the calcium and iron of the water together, in moles, with the
  atomic masses of `formula_carbon.py`.

What it writes, under `analysis/results/`:

    lake-dose-vials.csv               one row per vial
    lake-dose-summary.csv             one row per way of making a vial one number
    lake-dose-readings.csv            one row per concentration: single readings under 1000 nm and above 5000 nm
    lake-size-before-the-binder.csv   one row per hour of the first phase
    lake-binder-over-cations.csv      one row per lake

    python analysis/lake_dose.py

Standard library only.
"""

import csv
import io
import os
import statistics
import sys
from math import fsum

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formula_carbon  # noqa: E402
from rank_statistics import exact_share, spearman  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "reche2025")
OUT = os.path.join(ROOT, "analysis", "results")
DOSES = [2, 4, 6, 8, 10]


def table(name):
    with io.open(os.path.join(DATA, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def vials():
    """One dict per vial, in the order of the sheet."""
    readings, columns, final = table("edta-readings.csv"), table("edta-columns.csv"), table("edta-final.csv")
    out = []
    for dose in DOSES:
        for vial in (1, 2):
            mine = [float(r["size_nm"]) for r in readings
                    if int(r["concentration_mmol_per_l"]) == dose and int(r["vial"]) == vial]
            cols = [r for r in columns if int(r["concentration_mmol_per_l"]) == dose and int(r["vial"]) == vial]
            means = [float(r["mean_nm"]) for r in cols]
            agree = all(r["mean_in_sheet_nm"] and abs(float(r["mean_in_sheet_nm"]) - float(r["mean_nm"])) < 0.001 for r in cols)
            row = [r for r in final if int(r["concentration_mmol_per_l"]) == dose and int(r["vial"]) == vial][0]
            kept = [float(row["kept_%d_nm" % k]) for k in range(1, 6)]
            # which two of the seven column means the source's block leaves out, as places from the smallest (1) to
            # the largest (7). The block holds the means of the 8 mmol/L vials to one decimal, so 0.06 nm is allowed.
            order = sorted(range(7), key=lambda i: means[i])
            left_out = [place + 1 for place, i in enumerate(order) if not any(abs(means[i] - k) < 0.06 for k in kept)]
            if len(left_out) != 2:
                raise ValueError("at %d mmol/L, vial %d, %d of the seven column means are not among the five the "
                                 "source keeps, and two were expected" % (dose, vial, len(left_out)))
            out.append({"dose": dose, "vial": vial, "readings": mine, "column_means": means, "sheet_agrees": agree,
                        "mean": fsum(mine) / len(mine), "median": statistics.median(mine),
                        "source_mean": float(row["vial_mean_nm"]), "left_out": left_out})
    return out


WAYS = [("mean of all readings of the vial", "mean"), ("median of all readings of the vial", "median"),
        ("the source's vial mean, five of seven column means", "source_mean")]


def tables():
    v = vials()
    first = [["concentration_mmol_per_l", "vial", "readings", "mean_of_readings_nm", "median_of_readings_nm",
              "mean_of_the_seven_column_means_nm", "source_vial_mean_nm", "column_means_left_out_by_the_source",
              "sheet_column_means_agree"]]
    for x in v:
        first.append([x["dose"], x["vial"], len(x["readings"]), "%.1f" % x["mean"], "%.1f" % x["median"],
                      "%.1f" % (fsum(x["column_means"]) / 7), "%.1f" % x["source_mean"],
                      "places %s of 7 from the smallest" % " and ".join(str(p) for p in x["left_out"]),
                      "yes" if x["sheet_agrees"] else "no"])
    second = [["size_of_a_vial"] + ["size_at_%d_mmol_per_l_nm" % d for d in DOSES]
              + ["rank_correlation_over_ten_vials", "share_of_assignments_at_least_as_extreme", "assignments_enumerated",
                 "rank_correlation_over_five_means", "size_at_2_over_size_at_10", "smallest_vial_value_nm"]]
    dose = [x["dose"] for x in v]
    for label, key in WAYS:
        value = [x[key] for x in v]
        by = {d: fsum(val for dd, val in zip(dose, value) if dd == d) / 2 for d in DOSES}
        share, seen = exact_share(dose, value)
        second.append([label] + ["%.1f" % by[d] for d in DOSES]
                      + ["%.3f" % spearman(dose, value), "%.5f" % share, seen,
                         "%.2f" % spearman(DOSES, [by[d] for d in DOSES]), "%.2f" % (by[2] / by[10]), "%.1f" % min(value)])
    third = [["concentration_mmol_per_l", "single_readings", "under_1000_nm", "above_5000_nm"]]
    for d in DOSES:
        every = [r for x in v if x["dose"] == d for r in x["readings"]]
        third.append([d, len(every), sum(1 for r in every if r < 1000), sum(1 for r in every if r > 5000)])
    return first, second, third


def before_the_binder():
    """The source's own means of two vials in the first phase: {hours: (mean in nm, standard error)}."""
    return {int(r["hours"]): (float(r["mean_of_vials_nm"]), float(r["standard_error_nm"]))
            for r in table("phase1-final.csv") if r["mean_of_vials_nm"]}


def before_table():
    """What the size is compared with: the source's own means of the first phase, hour by hour, and the smallest
    vial value after the binder beside the first of them."""
    v = vials()
    least = {key: min(x[key] for x in v) for _, key in WAYS}
    rows = [["hours_of_the_first_phase", "source_mean_of_two_vials_nm", "standard_error_nm",
             "smallest_vial_mean_after_the_binder_over_it", "smallest_vial_median_after_the_binder_over_it",
             "smallest_source_vial_mean_after_the_binder_over_it"]]
    for hours, (mean, error) in sorted(before_the_binder().items()):
        rows.append([hours, "%.1f" % mean, "%.1f" % error] + ["%.2f" % (least[key] / mean) for _, key in WAYS])
    # The start once more, with the column means under 1 nm left out: no particle is that small, and three of the
    # five column means of the second vial at zero hours are. The source's own mean keeps them.
    start = [r for r in table("phase1-final.csv") if r["hours"] == "0"]
    kept = [[float(r["kept_%d_nm" % k]) for k in range(1, 6)] for r in start]
    left_out = sum(1 for vial in kept for x in vial if x < 1.0)
    mean = fsum(fsum(x for x in vial if x >= 1.0) / sum(1 for x in vial if x >= 1.0) for vial in kept) / len(kept)
    rows.append(["0 with the %d column means under 1 nm left out" % left_out, "%.1f" % mean, ""]
                + ["%.2f" % (least[key] / mean) for _, key in WAYS])
    return rows


def cations_table():
    """The lowest concentration of the binder over the calcium and iron of each lake water, in moles."""
    water = {(r["lake"], r["quantity"]): float(r["value"]) for r in table("water.csv")}
    rows = [["lake", "calcium_mg_per_l", "iron_mg_per_l", "calcium_mmol_per_l", "iron_mmol_per_l",
             "calcium_and_iron_mmol_per_l", "lowest_concentration_of_the_binder_mmol_per_l",
             "lowest_binder_over_calcium_and_iron", "highest_concentration_of_the_binder_mmol_per_l",
             "highest_binder_over_calcium_and_iron"]]
    for lake in ("hummingbird", "paul"):
        ca, fe = water[(lake, "calcium")], water[(lake, "iron")]
        ca_mol, fe_mol = ca / formula_carbon.MASS["Ca"], fe / formula_carbon.MASS["Fe"]
        rows.append([lake, "%.2f" % ca, "%.2f" % fe, "%.4f" % ca_mol, "%.4f" % fe_mol, "%.4f" % (ca_mol + fe_mol),
                     DOSES[0], "%.1f" % (DOSES[0] / (ca_mol + fe_mol)), DOSES[-1], "%.1f" % (DOSES[-1] / (ca_mol + fe_mol))])
    return rows


def as_csv(rows):
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="\n").writerows(rows)
    return buffer.getvalue()


NAMES = ["lake-dose-vials.csv", "lake-dose-summary.csv", "lake-dose-readings.csv", "lake-size-before-the-binder.csv",
         "lake-binder-over-cations.csv"]


def texts():
    """{file name: text} of the five tables of results."""
    return dict(zip(NAMES, [as_csv(t) for t in tables()] + [as_csv(before_table()), as_csv(cations_table())]))


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, text in texts().items():
        with io.open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote analysis/results/%s" % name)
    start = before_the_binder()
    print("the source's mean size before the binder: %.0f nm at 0 h and %.0f nm at 119 h" % (start[0][0], start[119][0]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
