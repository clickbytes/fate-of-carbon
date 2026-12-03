"""Carbon, the exchange of iron and the mineral kept, solid by solid (predictions F1 and F2).

Inputs, all committed working tables read out of three supporting informations by `extract_iron.py`:

    data/thomasarrigo2018/table-s1.csv     carbon and iron of six solids, mg per g of the freeze-dried solid
    data/thomasarrigo2018/table-s3.csv     isotope composition of the natural iron, the added iron, the whole system
    data/thomasarrigo2018/isotopes.csv     dissolved iron and its fraction of iron-57 over 840 hours; the solid at the end
    data/thomasarrigo2018/minerals.csv     mineral fractions by X-ray diffraction at the same hours
    data/thomasarrigo2018/table-s11.csv    iron-57 by kind of site, from Mössbauer spectra
    data/thomasarrigo2017/solids.csv       carbon and iron of four solids
    data/thomasarrigo2017/table-s3.csv     the isotope composition the source prints for even mixing
    data/thomasarrigo2017/isotopes.csv     the same measurements over 168 hours, with the exchange the source prints
    data/zhou2018/table-s5.csv             one solid over fourteen days

The unit is a batch of solid at one dose of added iron. The source reacted each in triplicate reactors and
prints a mean and a spread; the reactors are not separate rows here.

Every amount and every isotope fraction a calculation needs is read from the zero-hour row of its own series:
the iron added (dissolved iron at zero hours), the iron of the solid, and the fraction of iron-57 in each.
Nothing is typed into this script. Fractions are percentages in the two studies of ThomasArrigo and others and
plain fractions in Zhou and others; each table is computed in its own unit.

Measures.

With a model, which is an assumption and is recorded as one. If a share x of the solid's iron and all of the
added iron were mixed evenly, the dissolved iron would hold the fraction of iron-57

    f = (x N_solid f_solid + N_added f_spike) / (x N_solid + N_added),

and so the share that would have to be mixed to give the measured fraction f is

    x = N_added (f_spike - f) / (N_solid (f - f_solid)).              `mixed_share`

Applied to the tables of ThomasArrigo and others 2017 it gives back the exchange they print, which is the only
reason to think it is their measure: their article, where the equation is, was not read. A value above 100
percent is not an exchange. It means the dissolved iron is poorer in the label than even mixing of all the iron
allows, so the model does not hold for that row, and the row is flagged.

    approach = (f_spike - f) / (f_spike - f_even), where f_even is the fraction all the iron has when mixed.

Without the model. Two kinds of iron with known fractions make any pool, so a pool holding the fraction f is
old iron, iron of the starting solid, to the share (f_spike - f) / (f_spike - f_solid), and new iron to the rest.

- Old iron now dissolved: dissolved iron times its old share. At least that much iron has left the solid.
- New iron in the solid: the new share of the solid, from the fraction measured in the solid at the end.
- The same by balance: added iron no longer dissolved, over the iron the solid then holds. The two routes use
  different measurements and are set side by side.
- Of the solid's iron-57, the share that is added iron: new share times f_spike over the solid's fraction.
  Mössbauer spectra record iron-57 only, so this is how much of what that method sees is new iron. From it and
  from the share of the signal fitted as lepidocrocite follow bounds on the new iron in such sites.

What the solid kept: ferrihydrite by X-ray diffraction at an hour over ferrihydrite at zero hours.

What it writes, under `analysis/results/`:

    iron-exchange.csv              2018: every solid, dose and hour after the start
    iron-exchange-end.csv          2018: every solid and dose at 840 hours, with and without the model
    iron-exchange-ranks.csv        2018: rank correlations over the six solids; six points, a description, not a test
    iron-exchange-first-and-last.csv  2018: the solid with the most carbon per iron, and the floc, against the solid with none
    iron-exchange-2017.csv         2017: the exchange the source prints against the measure applied to the same rows
    iron-exchange-2017-end.csv     2017: every run at 168 hours
    iron-even-mixing.csv           both studies: the fraction of even mixing, computed here and as printed
    iron-exchange-zhou.csv         Zhou and others 2018: one solid, with the rounding of the printed fractions carried

    python analysis/iron_exchange.py

Standard library only.
"""

import csv
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formula_carbon  # noqa: E402
from rank_statistics import spearman  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "analysis", "results")
DOSES = ["0.5", "1.0", "5.0"]
HOURS = ["6", "24", "72", "168", "336", "840"]
LAST = "840"
NONE_SOLID, MOST_PER_IRON, FLOC = "Fh", "Fh-PGA_2.5", "Floc 5S"


def table(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def keyed(rows, *names):
    return {tuple(r[n] for n in names): r for r in rows}


# The measures.

def even_mixing(n_added, n_solid, f_spike, f_solid):
    """The fraction of iron-57 all the iron of the system has when mixed evenly."""
    return (n_solid * f_solid + n_added * f_spike) / (n_solid + n_added)


def mixed_share(n_added, n_solid, f_spike, f_solid, f):
    """Percent of the solid's iron that would have to be mixed evenly with the added iron for the dissolved iron
    to hold the fraction f. An assumption; above 100 it is not an exchange."""
    return 100.0 * n_added * (f_spike - f) / (n_solid * (f - f_solid))


def approach(f_spike, f_even, f):
    """Percent of the way the dissolved iron has gone from the fraction of the added iron to that of even mixing."""
    return 100.0 * (f_spike - f) / (f_spike - f_even)


def old_share(f_spike, f_solid, f):
    """Of a pool holding the fraction f, the share that is iron of the starting solid. No model: two end members."""
    return (f_spike - f) / (f_spike - f_solid)


def new_share(f_spike, f_solid, f):
    """Of a pool holding the fraction f, the share that is added iron."""
    return (f - f_solid) / (f_spike - f_solid)


# Every isotope fraction used from the tables of 2017 and of Zhou and others is printed to two decimals, in
# percent in the first and as a plain fraction in the second, so each stands for anything within 0.005 of itself.
ROUNDING = 0.005


def corners(function, *fractions):
    """(least, most) of a function of printed fractions when each may be anywhere within its rounding."""
    values, seen = [], [[]]
    for f in fractions:
        seen = [s + [f + step] for s in seen for step in (-ROUNDING, ROUNDING)]
    for s in seen:
        values.append(function(*s))
    return min(values), max(values)


# ThomasArrigo and others 2018.

def solids_2018():
    """{sample: carbon as percent of dry mass, moles of carbon per mole of iron}, in the order of Table S1."""
    out = {}
    for r in table("data/thomasarrigo2018/table-s1.csv"):
        c, fe = float(r["carbon_mg_per_g"]), float(r["iron_mg_per_g"])
        out[r["sample"]] = {"carbon_pct": c / 10.0, "per_iron": formula_carbon.molar_ratio(c, fe)}
    return out


def start_2018(zero):
    """(iron added, iron of the solid, fraction of iron-57 in the added iron, in the solid) of a zero-hour row."""
    return (float(zero["fe2_dissolved_umol_per_l"]), float(zero["iron_of_solid_umol_per_l"]),
            float(zero["f57_dissolved_pct"]), float(zero["f57_solid_pct"]))


def sites_2018():
    """{(sample, dose): {kind of site: percent of the iron-57 signal}} from Table S11, where it was fitted."""
    out = {}
    for r in table("data/thomasarrigo2018/table-s11.csv"):
        dose = r["treatment"].split(" ")[0]
        if r["population_pct"] and dose in DOSES:
            out.setdefault((r["sample"], dose), {})[r["species"]] = float(r["population_pct"])
    return out


def course_2018():
    """One dict per solid, dose and hour after the start."""
    solids = solids_2018()
    iso = keyed(table("data/thomasarrigo2018/isotopes.csv"), "sample", "dose_mmol_per_l", "hours")
    minerals = keyed(table("data/thomasarrigo2018/minerals.csv"), "sample", "dose_mmol_per_l", "hours")
    out = []
    for dose in DOSES:
        for sample, solid in solids.items():
            n_added, n_solid, f_spike, f_solid = start_2018(iso[(sample, dose, "0")])
            f_even = even_mixing(n_added, n_solid, f_spike, f_solid)
            first = float(minerals[(sample, dose, "0")]["ferrihydrite_pct"])
            for hours in HOURS:
                i, m = iso[(sample, dose, hours)], minerals[(sample, dose, hours)]
                f, spread = float(i["f57_dissolved_pct"]), float(i["f57_dissolved_spread"])
                row = dict(solid, sample=sample, dose=dose, hours=hours, f=f, spread=spread, f_even=f_even,
                           approach=approach(f_spike, f_even, f),
                           mixed=mixed_share(n_added, n_solid, f_spike, f_solid, f),
                           mixed_low=mixed_share(n_added, n_solid, f_spike, f_solid, f + spread),
                           mixed_high=mixed_share(n_added, n_solid, f_spike, f_solid, f - spread),
                           beyond=f < f_even, ferrihydrite_start=first, ferrihydrite=float(m["ferrihydrite_pct"]),
                           kept=100.0 * float(m["ferrihydrite_pct"]) / first, minerals=m)
                if hours == LAST:
                    fe2, fs, fs_spread = float(i["fe2_dissolved_umol_per_l"]), float(i["f57_solid_pct"]), float(i["f57_solid_spread"])
                    old_out = fe2 * old_share(f_spike, f_solid, f)
                    added_in = n_added - fe2 * new_share(f_spike, f_solid, f)
                    new = 100.0 * new_share(f_spike, f_solid, fs)
                    row.update(fe2=fe2, f_solid_end=fs, f_solid_spread=fs_spread, old_out=old_out,
                               old_out_pct=100.0 * old_out / n_solid, added_in=added_in,
                               new_by_balance=100.0 * added_in / (n_solid - old_out + added_in), new=new,
                               new_low=100.0 * new_share(f_spike, f_solid, fs - fs_spread),
                               new_high=100.0 * new_share(f_spike, f_solid, fs + fs_spread),
                               added_of_57=new * f_spike / fs, recovered=i["iron_recovered_pct"])
                out.append(row)
    return out


def new_iron_in_sites(new, added_of_57, population):
    """(least, most) of the solid's iron that is new iron in sites of one kind, in percent.

    `population` is the percent of the iron-57 signal in sites of that kind, `added_of_57` the percent of the
    solid's iron-57 that is added iron, `new` the percent of the solid's iron that is new. Of the signal,
    100 - added_of_57 percent is old iron: if all of that sat in such sites, the new iron there is least; if none
    of it did, the new iron there is most."""
    least = max(0.0, population - (100.0 - added_of_57)) / added_of_57
    most = min(population, added_of_57) / added_of_57
    return new * least, new * most


def one(x, digits=1):
    return "%.*f" % (digits, x)


def exchange_table(course):
    rows = [["sample", "carbon_pct_of_dry_mass", "carbon_per_iron_mol_per_mol", "dose_mmol_per_l", "hours",
             "f57_dissolved_pct", "f57_dissolved_spread", "f57_at_even_mixing_pct", "approach_to_even_mixing_pct",
             "mixed_share_pct", "mixed_share_low_pct", "mixed_share_high_pct", "beyond_even_mixing",
             "ferrihydrite_at_start_pct", "ferrihydrite_pct", "ferrihydrite_kept_pct", "goethite_pct",
             "lepidocrocite_pct", "magnetite_pct", "siderite_pct"]]
    for r in course:
        m = r["minerals"]
        rows.append([r["sample"], one(r["carbon_pct"]), one(r["per_iron"], 2), r["dose"], r["hours"], one(r["f"], 2),
                     one(r["spread"], 2), one(r["f_even"], 2), one(r["approach"]), one(r["mixed"]), one(r["mixed_low"]),
                     one(r["mixed_high"]), "yes" if r["beyond"] else "no", one(r["ferrihydrite_start"], 2),
                     one(r["ferrihydrite"], 2), one(r["kept"]), m["goethite_pct"], m["lepidocrocite_pct"],
                     m["magnetite_pct"], m["siderite_pct"]])
    return rows


def end_table(course):
    sites = sites_2018()
    rows = [["sample", "carbon_pct_of_dry_mass", "carbon_per_iron_mol_per_mol", "dose_mmol_per_l",
             "fe2_dissolved_umol_per_l", "f57_dissolved_pct", "old_iron_now_dissolved_umol_per_l",
             "old_iron_now_dissolved_pct_of_the_solid", "added_iron_no_longer_dissolved_umol_per_l",
             "new_iron_in_the_solid_by_balance_pct", "f57_solid_pct", "f57_solid_spread", "new_iron_in_the_solid_pct",
             "new_iron_low_pct", "new_iron_high_pct", "old_iron_at_most_pct", "added_iron_share_of_the_solids_57fe_pct",
             "ferrihydrite_by_diffraction_pct", "ferrihydrite_beyond_the_old_iron_points", "lepidocrocite_by_diffraction_pct",
             "moessbauer_lepidocrocite_pct", "moessbauer_ferrihydrite_or_goethite_pct", "moessbauer_adsorbed_fe2_pct",
             "moessbauer_poorly_ordered_fe3_pct", "new_iron_in_lepidocrocite_like_sites_least_pct_of_the_solid",
             "new_iron_in_lepidocrocite_like_sites_most_pct_of_the_solid",
             "new_iron_in_ferrihydrite_or_goethite_like_sites_least_pct_of_the_solid",
             "new_iron_in_ferrihydrite_or_goethite_like_sites_most_pct_of_the_solid", "iron_recovered_pct"]]
    for r in course:
        if r["hours"] != LAST:
            continue
        s = sites.get((r["sample"], r["dose"]), {})
        lp = s.get("Lp")
        like = s.get("Fh/Gt", s.get("Gt"))
        bounds = new_iron_in_sites(r["new"], r["added_of_57"], lp) if lp is not None else None
        alike = new_iron_in_sites(r["new"], r["added_of_57"], like) if like is not None else None
        rows.append([r["sample"], one(r["carbon_pct"]), one(r["per_iron"], 2), r["dose"], one(r["fe2"], 0), one(r["f"], 2),
                     one(r["old_out"], 0), one(r["old_out_pct"]), one(r["added_in"], 0), one(r["new_by_balance"]),
                     one(r["f_solid_end"], 2), one(r["f_solid_spread"], 2), one(r["new"]), one(r["new_low"]),
                     one(r["new_high"]), one(100.0 - r["new"]), one(r["added_of_57"]), one(r["ferrihydrite"], 2),
                     "%+.1f" % (r["ferrihydrite"] - (100.0 - r["new"])), r["minerals"]["lepidocrocite_pct"],
                     "" if lp is None else one(lp), "" if like is None else one(like),
                     one(s["Fe(II)-D"]) if "Fe(II)-D" in s else "", one(s["Fe(III)-S3"]) if "Fe(III)-S3" in s else "",
                     "" if bounds is None else one(bounds[0]), "" if bounds is None else one(bounds[1]),
                     "" if alike is None else one(alike[0]), "" if alike is None else one(alike[1]), r["recovered"]])
    return rows


def ranks_table(course):
    """Rank correlations over the six solids, by hour and dose, with carbon stated both ways."""
    rows = [["hours", "dose_mmol_per_l", "carbon_stated_as", "carbon_with_ferrihydrite_kept",
             "carbon_with_approach_to_even_mixing", "approach_with_ferrihydrite_kept", "carbon_with_new_iron_in_the_solid",
             "carbon_with_old_iron_now_dissolved"]]
    for hours in ("168", LAST):
        for dose in DOSES:
            six = [r for r in course if r["hours"] == hours and r["dose"] == dose]
            for label, key in (("percent of dry mass", "carbon_pct"), ("moles per mole of iron", "per_iron")):
                carbon = [r[key] for r in six]
                last = hours == LAST
                rows.append([hours, dose, label, "%+.2f" % spearman(carbon, [r["kept"] for r in six]),
                             "%+.2f" % spearman(carbon, [r["approach"] for r in six]),
                             "%+.2f" % spearman([r["approach"] for r in six], [r["kept"] for r in six]),
                             "%+.2f" % spearman(carbon, [r["new"] for r in six]) if last else "",
                             "%+.2f" % spearman(carbon, [r["old_out_pct"] for r in six]) if last else ""])
    return rows


def first_and_last_table(course):
    """Prediction F1, part 3: the exchange at the most carbon per iron over the exchange at none, as the measure
    stands and with it held to the 100 percent that is the most a share can be."""
    rows = [["hours", "dose_mmol_per_l", "solid", "mixed_share_pct", "mixed_share_of_the_solid_with_no_carbon_pct",
             "ratio", "ratio_with_the_measure_held_to_100", "ratio_of_approach_to_even_mixing", "under_half"]]
    for hours in ("168", LAST):
        for dose in DOSES:
            by = {r["sample"]: r for r in course if r["hours"] == hours and r["dose"] == dose}
            none = by[NONE_SOLID]
            for sample in (MOST_PER_IRON, FLOC):
                r = by[sample]
                ratio = r["mixed"] / none["mixed"]
                rows.append([hours, dose, sample, one(r["mixed"]), one(none["mixed"]), one(ratio, 2),
                             one(min(r["mixed"], 100.0) / min(none["mixed"], 100.0), 2),
                             one(r["approach"] / none["approach"], 2), "yes" if ratio < 0.5 else "no"])
    return rows


# ThomasArrigo and others 2017.

def start_2017(zero):
    return (float(zero["fe2_dissolved_umol"]), float(zero["iron_of_solid_umol"]), float(zero["f57_dissolved_pct"]),
            float(zero["f57_solid_pct"]))


def series_2017():
    """[(zero-hour row, later rows)] in the order of the tables."""
    out, index = [], {}
    for r in table("data/thomasarrigo2017/isotopes.csv"):
        key = (r["table"], r["sample"])
        if key not in index:
            index[key] = len(out)
            out.append([None, []])
        if r["hours"] == "0":
            out[index[key]][0] = r
        else:
            out[index[key]][1].append(r)
    return out


def reproduce_2017():
    """One dict per row for which the source prints an exchange: printed, and the measure applied to the same row."""
    out = []
    for zero, later in series_2017():
        n_added, n_solid, f_spike, f_solid = start_2017(zero)
        for r in later:
            f, printed = float(r["f57_dissolved_pct"]), float(r["iron_atoms_exchanged_pct"])
            low, high = corners(lambda a, b, c: mixed_share(n_added, n_solid, a, b, c), f_spike, f_solid, f)
            out.append({"row": r, "zero": zero, "printed": printed, "low": low, "high": high,
                        "recomputed": mixed_share(n_added, n_solid, f_spike, f_solid, f),
                        # the printed value has one decimal, so it stands for anything within 0.05 of itself
                        "within": low - 0.05 <= printed <= high + 0.05})
    return out


def table_2017(done):
    rows = [["table", "sample", "fe2_added_mmol_per_l", "ph", "hours", "exchange_printed_pct", "exchange_printed_spread",
             "exchange_recomputed_pct", "recomputed_minus_printed_points", "recomputed_least_by_rounding_pct",
             "recomputed_most_by_rounding_pct", "printed_within_the_rounding"]]
    for d in done:
        r = d["row"]
        rows.append([r["table"], r["sample"], r["fe2_added_mmol_per_l"], r["ph"], r["hours"], r["iron_atoms_exchanged_pct"],
                     r["iron_atoms_exchanged_spread"], one(d["recomputed"], 2), "%+.2f" % (d["recomputed"] - d["printed"]),
                     one(d["low"], 2), one(d["high"], 2), "yes" if d["within"] else "no"])
    return rows


def end_table_2017(done):
    solids = {r["sample"]: r for r in table("data/thomasarrigo2017/solids.csv")}
    rows = [["table", "sample", "carbon_pct_of_dry_mass", "carbon_per_iron_mol_per_mol", "fe2_added_mmol_per_l", "ph",
             "added_iron_pct_of_the_solids_iron", "exchange_printed_pct", "exchange_recomputed_pct",
             "old_iron_now_dissolved_umol_per_l", "old_iron_now_dissolved_pct_of_the_solid", "f57_solid_pct",
             "new_iron_in_the_solid_pct", "iron_recovered_pct"]]
    for d in done:
        r, zero = d["row"], d["zero"]
        if r["hours"] != "168":
            continue
        n_added, n_solid, f_spike, f_solid = start_2017(zero)
        s = solids[r["sample"]]
        carbon = float(s["carbon_mg_per_g"]) if s["carbon_mg_per_g"] else None
        old_out = float(r["fe2_dissolved_umol"]) * old_share(f_spike, f_solid, float(r["f57_dissolved_pct"]))
        rows.append([r["table"], r["sample"], "" if carbon is None else one(carbon / 10.0),
                     "" if carbon is None else one(formula_carbon.molar_ratio(carbon, float(s["iron_mg_per_g"])), 2),
                     r["fe2_added_mmol_per_l"], r["ph"], one(100.0 * n_added / n_solid, 2), r["iron_atoms_exchanged_pct"],
                     one(d["recomputed"], 2), one(old_out), one(100.0 * old_out / n_solid, 2), r["f57_solid_pct"],
                     one(100.0 * new_share(f_spike, f_solid, float(r["f57_solid_pct"])), 2), r["iron_recovered_pct"]])
    return rows


def even_mixing_table():
    rows = [["study", "sample", "fe2_added_mmol_per_l", "ph", "f57_at_even_mixing_computed_pct",
             "f57_at_even_mixing_printed_pct", "computed_minus_printed_points"]]
    iso = keyed(table("data/thomasarrigo2018/isotopes.csv"), "sample", "dose_mmol_per_l", "hours")
    printed = {r["dose_mmol_per_l"]: r["f57_pct"] for r in table("data/thomasarrigo2018/table-s3.csv") if r["iron"] == "whole system"}
    for dose in DOSES:
        got = even_mixing(*start_2018(iso[(NONE_SOLID, dose, "0")]))
        rows.append(["2018", "every solid", dose, "", one(got, 3), printed[dose], "%+.3f" % (got - float(printed[dose]))])
    there = {(r["sample"], float(r["fe2_added_mmol_per_l"]), float(r["ph"])): r["f57_at_equilibrium_pct"]
             for r in table("data/thomasarrigo2017/table-s3.csv")}
    for zero, _ in series_2017():
        got = even_mixing(*start_2017(zero))
        was = there[(zero["sample"], float(zero["fe2_added_mmol_per_l"]), float(zero["ph"]))]
        rows.append(["2017", zero["sample"], zero["fe2_added_mmol_per_l"], zero["ph"], one(got, 3), was,
                     "%+.3f" % (got - float(was))])
    return rows


# Zhou and others 2018: fractions, not percentages, printed to two decimals.

def zhou_table():
    rows = [["days", "f57_dissolved", "mixed_share_pct", "mixed_share_least_by_rounding_pct", "mixed_share_most_by_rounding_pct",
             "old_iron_now_dissolved_umol", "old_iron_now_dissolved_pct_of_the_solid", "old_iron_in_the_extract_umol",
             "old_iron_in_the_extract_pct_of_the_solid", "f57_solid", "new_iron_in_the_solid_pct",
             "new_iron_least_by_rounding_pct", "new_iron_most_by_rounding_pct"]]
    data = table("data/zhou2018/table-s5.csv")
    zero = data[0]
    if zero["days"] != "0":
        raise ValueError("the first row of Table S5 is not the start")
    n_added, n_solid = float(zero["fe2_dissolved_umol"]), float(zero["iron_of_solid_umol"])
    f_spike, f_solid = float(zero["f57_dissolved"]), float(zero["f57_solid"])
    for r in data[1:]:
        f, fs, fx = float(r["f57_dissolved"]), float(r["f57_solid"]), float(r["f57_extracted"])
        low, high = corners(lambda a, b, c: mixed_share(n_added, n_solid, a, b, c), f_spike, f_solid, f)
        new_low, new_high = corners(lambda a, b, c: 100.0 * new_share(a, b, c), f_spike, f_solid, fs)
        old_out = float(r["fe2_dissolved_umol"]) * old_share(f_spike, f_solid, f)
        old_extract = float(r["fe2_extracted_umol"]) * old_share(f_spike, f_solid, fx)
        rows.append([r["days"], r["f57_dissolved"], one(mixed_share(n_added, n_solid, f_spike, f_solid, f)), one(low),
                     one(high), one(old_out, 2), one(100.0 * old_out / n_solid), one(old_extract, 2),
                     one(100.0 * old_extract / n_solid), r["f57_solid"], one(100.0 * new_share(f_spike, f_solid, fs)),
                     one(new_low), one(new_high)])
    return rows


def as_csv(rows):
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="\n").writerows(rows)
    return buffer.getvalue()


def texts():
    """{file name: text} of the eight tables of results."""
    course, done = course_2018(), reproduce_2017()
    return {"iron-exchange.csv": as_csv(exchange_table(course)),
            "iron-exchange-end.csv": as_csv(end_table(course)),
            "iron-exchange-ranks.csv": as_csv(ranks_table(course)),
            "iron-exchange-first-and-last.csv": as_csv(first_and_last_table(course)),
            "iron-exchange-2017.csv": as_csv(table_2017(done)),
            "iron-exchange-2017-end.csv": as_csv(end_table_2017(done)),
            "iron-even-mixing.csv": as_csv(even_mixing_table()),
            "iron-exchange-zhou.csv": as_csv(zhou_table())}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, text in texts().items():
        with io.open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote analysis/results/%s (%d rows)" % (name, text.count("\n") - 1))
    done = reproduce_2017()
    worst = max(done, key=lambda d: abs(d["recomputed"] - d["printed"]))
    print("the measure against the %d values of exchange printed in 2017: largest difference %.2f points (%s, %s, %s h)"
          % (len(done), abs(worst["recomputed"] - worst["printed"]), worst["row"]["table"], worst["row"]["sample"],
             worst["row"]["hours"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
