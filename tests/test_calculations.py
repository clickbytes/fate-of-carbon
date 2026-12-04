"""The calculations of the first iteration, and the balances of formulas of the second.

Every calculation reads committed working tables and nothing else, so all of this runs wherever the repository
is cloned, with no input fetched. Three things are checked:

- the measures themselves, on small cases built here whose answer is known beforehand;
- that every committed table of results is what its script gives;
- for each claim, the numbers its statement quotes, typed here by hand and compared with what the scripts give.
  A claim names its test as evidence, so a number that moves fails where the claim can be found.
"""

import csv
import io
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import formula_balance  # noqa: E402
import formula_carbon  # noqa: E402
import iron_exchange  # noqa: E402
import lake_dose  # noqa: E402
import rank_statistics  # noqa: E402
import water_chemistry  # noqa: E402

MODULES = (lake_dose, water_chemistry, iron_exchange, formula_carbon, formula_balance)
_made = {}


def made():
    """{file name: text} of every table of results, computed once for the run."""
    if not _made:
        for module in MODULES:
            _made.update(module.texts())
    return _made


def results(name):
    return list(csv.DictReader(io.StringIO(made()[name])))


def saved(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8", newline="") as f:
        return f.read().replace("\r\n", "\n")


def by(rows, *names):
    return {tuple(r[n] for n in names): r for r in rows}


class Measures(unittest.TestCase):
    def test_ranks_share_the_mean_of_tied_places(self):
        self.assertEqual(rank_statistics.ranks([10, 20, 20, 30]), [1.0, 2.5, 2.5, 4.0])
        self.assertAlmostEqual(rank_statistics.spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)
        self.assertAlmostEqual(rank_statistics.spearman([1, 2, 3, 4], [40, 30, 20, 10]), -1.0)

    def test_the_exact_share_on_a_case_small_enough_to_count_by_hand(self):
        """Two doses with two vials each: six ways to choose which two values get the higher dose. With the values
        in order, the observed way and its mirror are the two at least as extreme. With the two middle values
        changed over, the statistic is half as large, and four of the six ways reach it: the two that put the
        two largest or the two smallest together, the observed one, and its mirror."""
        share, seen = rank_statistics.exact_share([1, 1, 2, 2], [1, 2, 3, 4])
        self.assertEqual(seen, 6)
        self.assertAlmostEqual(share, 2 / 6)
        share, seen = rank_statistics.exact_share([1, 1, 2, 2], [1, 3, 2, 4])
        self.assertEqual(seen, 6)
        self.assertAlmostEqual(share, 4 / 6)
        self.assertEqual(sum(1 for _ in rank_statistics.arrangements({"a": 2, "b": 2, "c": 2, "d": 2, "e": 2})), 113400)

    def test_the_mixed_share_gives_back_a_mixture_built_here(self):
        """A solid of 100 with 2 percent of the label, 10 added with 95 percent, and four tenths of the solid mixed in."""
        n_solid, f_solid, n_added, f_spike, x = 100.0, 2.0, 10.0, 95.0, 0.4
        f = (x * n_solid * f_solid + n_added * f_spike) / (x * n_solid + n_added)
        self.assertAlmostEqual(f, 20.6)
        self.assertAlmostEqual(iron_exchange.mixed_share(n_added, n_solid, f_spike, f_solid, f), 40.0)
        even = iron_exchange.even_mixing(n_added, n_solid, f_spike, f_solid)
        self.assertAlmostEqual(iron_exchange.mixed_share(n_added, n_solid, f_spike, f_solid, even), 100.0)
        self.assertAlmostEqual(iron_exchange.approach(f_spike, even, even), 100.0)
        self.assertGreater(iron_exchange.mixed_share(n_added, n_solid, f_spike, f_solid, even - 1.0), 100.0)

    def test_old_and_new_iron_make_the_whole_pool(self):
        self.assertAlmostEqual(iron_exchange.old_share(95.0, 2.0, 2.0), 1.0)
        self.assertAlmostEqual(iron_exchange.new_share(95.0, 2.0, 95.0), 1.0)
        self.assertAlmostEqual(iron_exchange.old_share(95.0, 2.0, 33.0) + iron_exchange.new_share(95.0, 2.0, 33.0), 1.0)

    def test_the_bounds_on_new_iron_in_one_kind_of_site(self):
        """A third of the solid is new; nine tenths of the signal is new iron; four tenths of the signal is of
        one kind. At least three tenths of the signal there is new iron, at most four tenths."""
        least, most = iron_exchange.new_iron_in_sites(30.0, 90.0, 40.0)
        self.assertAlmostEqual(least, 30.0 * 30.0 / 90.0)
        self.assertAlmostEqual(most, 30.0 * 40.0 / 90.0)
        self.assertEqual(iron_exchange.new_iron_in_sites(30.0, 90.0, 5.0)[0], 0.0)
        # a kind of site holding more of the signal than the new iron has: all the new iron can be there, no more
        self.assertAlmostEqual(iron_exchange.new_iron_in_sites(30.0, 90.0, 95.0)[1], 30.0)

    def test_the_rounding_of_printed_fractions_is_carried(self):
        low, high = iron_exchange.corners(lambda a, b: a - b, 0.95, 0.02)
        self.assertAlmostEqual(low, 0.92)
        self.assertAlmostEqual(high, 0.94)

    def test_a_formula_is_read_as_written(self):
        self.assertEqual(formula_carbon.atoms("C6H10O5"), {"C": 6, "H": 10, "O": 5})
        self.assertEqual(formula_carbon.atoms("FeOOH"), {"Fe": 1, "O": 2, "H": 1})
        self.assertAlmostEqual(formula_carbon.carbon_share("C"), 100.0)
        self.assertEqual(formula_carbon.atoms("C2H5NO2"), {"C": 2, "H": 5, "N": 1, "O": 2})
        with self.assertRaises(ValueError):
            formula_carbon.atoms("C6H10S")

    def test_not_detected_is_below_every_number_and_tied_with_itself(self):
        values = {"a": water_chemistry.value("ND"), "b": water_chemistry.value("0.0001"), "c": water_chemistry.value("1,592")}
        self.assertEqual(values["c"], 1592.0)
        self.assertEqual(water_chemistry.place(values, "a"), "alone at the bottom")
        self.assertEqual(water_chemistry.place(values, "c"), "alone at the top")
        self.assertEqual(water_chemistry.place(dict(values, b=water_chemistry.value("ND")), "a"), "neither")


class Tables(unittest.TestCase):
    def test_every_table_of_results_is_what_its_script_gives(self):
        self.assertEqual(len(made()), 19)
        for name, text in made().items():
            self.assertEqual(text, saved("analysis/results/" + name), name)


class Balances(unittest.TestCase):
    def test_the_counter_of_atoms_reads_a_formula_as_written(self):
        self.assertEqual(formula_balance.count("H3PO4"), {"H": 3, "P": 1, "O": 4})
        # A second reader of formulas, written for the first iteration, gives the same counts.
        for formula in ("C6H10O5", "C2H5NO2", "HCN", "CH2O"):
            self.assertEqual(formula_balance.count(formula), formula_carbon.atoms(formula), formula)
        with self.assertRaises(ValueError):
            formula_balance.count("(CH2O)5")
        self.assertEqual(formula_balance.written({"O": 7, "P": 1, "N": 5, "H": 14, "C": 10}), "C10H14N5O7P")

    def test_a_balance_that_does_not_hold_is_seen_not_to(self):
        # Guanine is adenine with one oxygen more: five hydrogen cyanides leave that oxygen unaccounted for.
        self.assertEqual(formula_balance.left_over("C5H5N5O", [(5, "HCN")]), {"O": 1})
        # Five formaldehydes less a water are not ribose.
        self.assertEqual(formula_balance.left_over("C5H10O5", [(5, "CH2O"), (-1, "H2O")]), {"H": 2, "O": 1})
        # Six hydrogen cyanides hold one of each atom too many for adenine.
        self.assertEqual(formula_balance.left_over("C5H5N5", [(6, "HCN")]), {"C": -1, "H": -1, "N": -1})

    def test_the_balances_of_formulas(self):
        """C-0067. Each balance named in the prediction of the second iteration holds, atom for atom."""
        rows = by(results("formula-balances.csv"), "formula", "built_from")
        expected = [("C5H5N5", "5 HCN", "5", "0"), ("C5H10O5", "5 CH2O", "5", "0"), ("C2H5NO2", "HCN + CH2O + H2O", "2", "0"),
                    ("C10H14N5O7P", "C5H5N5 + C5H10O5 + H3PO4 - 2 H2O", "10", "2"),
                    ("C10H14N5O7P", "5 HCN + 5 CH2O + H3PO4 - 2 H2O", "10", "2"),
                    ("C4H8N2O3", "2 C2H5NO2 - H2O", "4", "1"), ("C6H11N3O4", "3 C2H5NO2 - 2 H2O", "6", "2")]
        self.assertEqual(len(rows), len(expected))
        for formula, parts, carbon, waters in expected:
            row = rows[(formula, parts)]
            self.assertEqual((row["the_balance_holds"], row["left_over"]), ("yes", ""), parts)
            self.assertEqual((row["atoms_of_the_parts"], row["carbon_atoms"], row["waters_given_off"]),
                             (formula, carbon, waters), parts)
        # A chain of n units holds the atoms of the n units less n - 1 waters: the two chains of the table,
        # a chain of one, which gives off none, and the oxygen of a chain of ten.
        self.assertEqual(formula_balance.written(formula_balance.chain("C2H5NO2", 2)), "C4H8N2O3")
        self.assertEqual(formula_balance.written(formula_balance.chain("C2H5NO2", 3)), "C6H11N3O4")
        self.assertEqual(formula_balance.chain("C2H5NO2", 1), formula_balance.count("C2H5NO2"))
        ten = formula_balance.chain("C2H5NO2", 10)
        self.assertEqual((ten["C"], ten["O"]), (20, 20 - 9))


class Lake(unittest.TestCase):
    def test_size_falls_with_the_concentration_of_the_binder(self):
        s = by(results("lake-dose-summary.csv"), "size_of_a_vial")
        mean = s[("mean of all readings of the vial",)]
        median = s[("median of all readings of the vial",)]
        source = s[("the source's vial mean, five of seven column means",)]
        for row in (mean, median, source):
            self.assertEqual(row["assignments_enumerated"], "113400")
            self.assertEqual(row["rank_correlation_over_five_means"], "-0.90")
        self.assertEqual((mean["rank_correlation_over_ten_vials"], mean["share_of_assignments_at_least_as_extreme"]),
                         ("-0.886", "0.00162"))
        self.assertEqual((source["rank_correlation_over_ten_vials"], source["share_of_assignments_at_least_as_extreme"]),
                         ("-0.886", "0.00162"))
        self.assertEqual((median["rank_correlation_over_ten_vials"], median["share_of_assignments_at_least_as_extreme"]),
                         ("-0.788", "0.01085"))
        self.assertEqual([mean["size_at_%d_mmol_per_l_nm" % d] for d in (2, 4, 6, 8, 10)],
                         ["7205.6", "5261.2", "3178.0", "4048.2", "1719.6"])
        self.assertEqual([source["size_at_%d_mmol_per_l_nm" % d] for d in (2, 4, 6, 8, 10)],
                         ["7422.8", "5103.0", "3168.1", "4112.0", "1648.9"])
        self.assertEqual((mean["size_at_2_over_size_at_10"], median["size_at_2_over_size_at_10"],
                          source["size_at_2_over_size_at_10"]), ("4.19", "4.44", "4.50"))
        vials = results("lake-dose-vials.csv")
        self.assertEqual([v["readings"] for v in vials], ["54", "54", "56", "59", "46", "43", "51", "45", "52", "60"])
        self.assertTrue(all(v["sheet_column_means_agree"] == "yes" for v in vials))
        left_out = [v["column_means_left_out_by_the_source"] for v in vials]
        self.assertEqual(left_out.count("places 1 and 7 of 7 from the smallest"), 9)
        self.assertEqual(left_out[0], "places 1 and 6 of 7 from the smallest")
        readings = by(results("lake-dose-readings.csv"), "concentration_mmol_per_l")
        self.assertEqual((readings[("2",)]["under_1000_nm"], readings[("2",)]["single_readings"]), ("2", "108"))
        self.assertEqual((readings[("10",)]["under_1000_nm"], readings[("10",)]["single_readings"]), ("33", "112"))
        self.assertEqual((readings[("2",)]["above_5000_nm"], readings[("10",)]["above_5000_nm"]), ("60", "5"))

    def test_the_lowest_concentration_is_forty_times_the_cations(self):
        lakes = by(results("lake-binder-over-cations.csv"), "lake")
        self.assertEqual(lakes[("hummingbird",)]["calcium_and_iron_mmol_per_l"], "0.0490")
        self.assertEqual(lakes[("hummingbird",)]["lowest_binder_over_calcium_and_iron"], "40.8")
        self.assertEqual(lakes[("hummingbird",)]["highest_binder_over_calcium_and_iron"], "204.0")
        self.assertEqual(lakes[("paul",)]["calcium_and_iron_mmol_per_l"], "0.0290")

    def test_no_vial_returns_to_the_size_before_assembly(self):
        s = by(results("lake-dose-summary.csv"), "size_of_a_vial")
        self.assertEqual([r["smallest_vial_value_nm"] for r in s.values()], ["1673.6", "1256.5", "1605.6"])
        before = by(results("lake-size-before-the-binder.csv"), "hours_of_the_first_phase")
        start = before[("0",)]
        self.assertEqual((start["source_mean_of_two_vials_nm"], start["standard_error_nm"]), ("543.0", "117.2"))
        self.assertEqual((start["smallest_vial_mean_after_the_binder_over_it"],
                          start["smallest_vial_median_after_the_binder_over_it"],
                          start["smallest_source_vial_mean_after_the_binder_over_it"]), ("3.08", "2.31", "2.96"))
        self.assertEqual(before[("119",)]["source_mean_of_two_vials_nm"], "9014.8")
        without = before[("0 with the 3 column means under 1 nm left out",)]
        self.assertEqual((without["source_mean_of_two_vials_nm"], without["smallest_vial_mean_after_the_binder_over_it"],
                          without["smallest_vial_median_after_the_binder_over_it"],
                          without["smallest_source_vial_mean_after_the_binder_over_it"]), ("862.2", "1.94", "1.46", "1.86"))
        day = before[("23",)]
        self.assertEqual((day["source_mean_of_two_vials_nm"], day["smallest_vial_mean_after_the_binder_over_it"]), ("2444.8", "0.68"))
        readings = by(results("lake-dose-readings.csv"), "concentration_mmol_per_l")
        self.assertEqual([readings[(d,)]["under_1000_nm"] for d in ("2", "4", "6", "8", "10")], ["2", "10", "17", "10", "33"])

    def test_the_articles_size_after_the_binder_is_the_six_millimolar_mean(self):
        final = by(list(csv.DictReader(io.StringIO(saved("data/reche2025/edta-final.csv")))), "concentration_mmol_per_l", "vial")
        means = {dose: float(final[(dose, "2")]["mean_of_vials_nm"]) for dose in ("0", "2", "4", "6", "8", "10")}
        self.assertEqual(["%.1f" % (means[d] / 1000) for d in ("0", "2", "4", "6", "8", "10")],
                         ["9.0", "7.4", "5.1", "3.2", "4.1", "1.6"])
        self.assertEqual("%.0f" % means["6"], "3168")


class Waters(unittest.TestCase):
    def test_dissolved_organic_carbon_does_not_order_the_waters(self):
        q = by(results("water-chemistry.csv"), "quantity_as_printed")
        doc = q[("DOC (ppm)",)]
        self.assertEqual([doc[w] for w in water_chemistry.WATERS], ["0.547", "1.520", "1.436", "14.415", "3.206"])
        self.assertEqual((doc["soil_water_stands"], doc["waters_that_formed_particles_above_the_soil_water"]),
                         ("neither", "1 of 4"))
        self.assertEqual(len(q), 21)
        bottom = [name[0] for name, r in q.items() if r["soil_water_stands"] == "alone at the bottom"]
        top = [name[0] for name, r in q.items() if r["soil_water_stands"] == "alone at the top"]
        self.assertEqual([b.split(" ")[0] for b in bottom], ["Salinity", "EC", "Na"])
        self.assertEqual([t.split(" ")[0] for t in top], ["TP", "Al", "Co", "Cu", "Fe", "Zn"])
        self.assertEqual(q[("Ca (ppm)",)]["soil_water_stands"], "neither")
        ends = by(results("water-extremes.csv"), "water")
        self.assertEqual([ends[(w,)]["alone_at_either_end"] for w in water_chemistry.WATERS], ["15", "6", "1", "5", "9"])
        self.assertEqual([ends[(w,)]["size_increase_marked_significant"] for w in water_chemistry.WATERS],
                         ["yes", "yes", "yes", "yes", "no"])


class Iron(unittest.TestCase):
    def end(self):
        return by(results("iron-exchange-end.csv"), "sample", "dose_mmol_per_l")

    def course(self, hours):
        return by([r for r in results("iron-exchange.csv") if r["hours"] == hours], "sample", "dose_mmol_per_l")

    def test_the_measure_gives_back_the_printed_exchange(self):
        rows = results("iron-exchange-2017.csv")
        self.assertEqual(len(rows), 56)
        worst = max(abs(float(r["recomputed_minus_printed_points"])) for r in rows)
        self.assertEqual("%.2f" % worst, "0.47")
        apart = [(r["table"], r["sample"], r["hours"]) for r in rows if abs(float(r["recomputed_minus_printed_points"])) > 0.1]
        self.assertEqual(apart, [("S4", "Fh", "120"), ("S4", "Fh", "168"), ("S6", "Fh", "72"), ("S6", "Fh", "120"), ("S6", "Fh", "168")])
        self.assertEqual(sum(1 for r in rows if r["printed_within_the_rounding"] == "yes"), 48)
        last = by(results("iron-exchange-2017-end.csv"), "table", "sample")
        self.assertEqual([(last[k]["exchange_printed_pct"], last[k]["exchange_recomputed_pct"]) for k in
                          (("S4", "5S"), ("S4", "5L"), ("S4", "Fh"), ("S4", "Fh-PGA"), ("S5", "5S"), ("S5", "Fh"),
                           ("S6", "5S"), ("S6", "Fh"))],
                         [("21.9", "21.96"), ("24.6", "24.50"), ("75.7", "75.27"), ("9.2", "9.17"), ("13.9", "13.92"),
                          ("10.0", "10.03"), ("29.7", "29.79"), ("89.0", "88.53")])
        even = results("iron-even-mixing.csv")
        self.assertEqual(len(even), 11)
        self.assertLessEqual(max(abs(float(r["computed_minus_printed_points"])) for r in even), 0.005)

    def test_the_solids_start_at_the_natural_share_of_the_label(self):
        """The source of 2018 takes it and does not measure it; the earlier study measured it in four solids."""
        zero = [r for r in iron_exchange.table("data/thomasarrigo2018/isotopes.csv") if r["hours"] == "0"]
        self.assertEqual(len(zero), 18)
        self.assertEqual({r["f57_solid_pct"] for r in zero}, {"2.12"})
        natural = [r for r in iron_exchange.table("data/thomasarrigo2018/table-s3.csv") if r["iron"].startswith("natural")]
        self.assertEqual([r["f57_pct"] for r in natural], ["2.12"])
        earlier = {r["sample"]: r["f57_solid_pct"] for r in iron_exchange.table("data/thomasarrigo2017/isotopes.csv")
                   if r["hours"] == "0" and r["table"] == "S4"}
        self.assertEqual(earlier, {"5S": "2.09", "5L": "2.12", "Fh": "2.04", "Fh-PGA": "2.10"})
        # how much rides on it: the new iron of each solid, with the lowest measured value in place of 2.12
        spike = {float(r["f57_dissolved_pct"]) for r in zero}
        self.assertEqual(spike, {95.08})
        moved = [abs(iron_exchange.new_share(95.08, 2.12, float(r["f57_solid_pct"]))
                     - iron_exchange.new_share(95.08, 2.04, float(r["f57_solid_pct"]))) for r in self.end().values()]
        self.assertEqual(len(moved), 18)
        self.assertLess(100.0 * max(moved), 0.1)

    def test_the_measure_exceeds_what_a_share_can_be(self):
        last = self.course("840")
        beyond = sorted(k for k, r in last.items() if r["beyond_even_mixing"] == "yes")
        self.assertEqual(beyond, [("Fh", "0.5"), ("Fh", "1.0"), ("Fh", "5.0"), ("Fh-PGA_0.05", "1.0"), ("Fh-PGA_0.05", "5.0"),
                                  ("Fh-PGA_0.7", "0.5"), ("Fh-PGA_0.7", "1.0"), ("Fh-PGA_0.7", "5.0")])
        self.assertEqual(len(last), 18)
        self.assertEqual(last[("Fh", "5.0")]["mixed_share_pct"], "171.4")
        self.assertTrue(all(float(r["mixed_share_pct"]) > 100 for k, r in last.items() if k in beyond))
        self.assertTrue(all(float(r["mixed_share_pct"]) < 100 for k, r in last.items() if k not in beyond))

    def test_ferrihydrite_kept_rises_with_carbon(self):
        last = self.course("840")
        order = ["Fh", "Fh-PGA_0.05", "Fh-PGA_0.7", "Fh-PGA_1.2", "Floc 5S", "Fh-PGA_2.5"]
        kept = {dose: [last[(s, dose)]["ferrihydrite_kept_pct"] for s in order] for dose in ("0.5", "1.0", "5.0")}
        self.assertEqual(kept["0.5"], ["25.1", "10.0", "57.0", "97.0", "106.7", "95.0"])
        self.assertEqual(kept["1.0"], ["24.7", "19.9", "56.2", "95.9", "105.9", "98.9"])
        self.assertEqual(kept["5.0"], ["24.0", "30.1", "48.3", "86.2", "102.2", "93.8"])
        ranks = by(results("iron-exchange-ranks.csv"), "hours", "dose_mmol_per_l", "carbon_stated_as")
        self.assertEqual([ranks[("840", d, "moles per mole of iron")]["carbon_with_ferrihydrite_kept"] for d in ("0.5", "1.0", "5.0")],
                         ["+0.77", "+0.89", "+0.94"])
        self.assertEqual([ranks[("840", d, "percent of dry mass")]["carbon_with_ferrihydrite_kept"] for d in ("0.5", "1.0", "5.0")],
                         ["+0.89", "+0.94", "+1.00"])
        self.assertEqual([ranks[("840", d, "percent of dry mass")]["approach_with_ferrihydrite_kept"] for d in ("0.5", "1.0", "5.0")],
                         ["-0.66", "-0.77", "-1.00"])
        for dose in ("0.5", "1.0", "5.0"):
            for stated in ("moles per mole of iron", "percent of dry mass"):
                self.assertEqual(ranks[("168", dose, stated)]["carbon_with_ferrihydrite_kept"],
                                 ranks[("840", dose, stated)]["carbon_with_ferrihydrite_kept"])
        start = {s: last[(s, "5.0")]["ferrihydrite_at_start_pct"] for s in order}
        self.assertEqual(start["Floc 5S"], "56.50")
        self.assertTrue(all(float(start[s]) > 98 for s in order if s != "Floc 5S"))

    def test_the_first_and_the_last_of_the_series(self):
        """Prediction F1, part 3, by its own letter: under half is a failure."""
        rows = by(results("iron-exchange-first-and-last.csv"), "hours", "dose_mmol_per_l", "solid")
        made_solid = [rows[("840", d, "Fh-PGA_2.5")] for d in ("0.5", "1.0", "5.0")]
        self.assertEqual([r["ratio"] for r in made_solid], ["0.71", "0.72", "0.49"])
        self.assertEqual([r["under_half"] for r in made_solid], ["no", "no", "yes"])
        self.assertEqual([r["ratio_with_the_measure_held_to_100"] for r in made_solid], ["0.95", "0.89", "0.84"])
        self.assertEqual([r["mixed_share_pct"] for r in made_solid], ["95.4", "89.0", "84.5"])
        floc = [rows[("840", d, "Floc 5S")] for d in ("0.5", "1.0", "5.0")]
        self.assertEqual([r["ratio"] for r in floc], ["0.34", "0.38", "0.26"])
        self.assertEqual([r["under_half"] for r in floc], ["yes", "yes", "yes"])

    def test_new_iron_and_old_iron_in_the_carbon_rich_coprecipitates(self):
        end = self.end()
        most, second = end[("Fh-PGA_2.5", "5.0")], end[("Fh-PGA_1.2", "5.0")]
        self.assertEqual((most["new_iron_in_the_solid_pct"], most["new_iron_low_pct"], most["new_iron_high_pct"],
                          most["new_iron_in_the_solid_by_balance_pct"]), ("32.6", "31.9", "33.3", "32.7"))
        self.assertEqual((most["old_iron_now_dissolved_umol_per_l"], most["old_iron_now_dissolved_pct_of_the_solid"]),
                         ("1407", "14.1"))
        self.assertEqual((most["ferrihydrite_by_diffraction_pct"], most["old_iron_at_most_pct"],
                          most["ferrihydrite_beyond_the_old_iron_points"]), ("93.68", "67.4", "+26.3"))
        self.assertEqual((second["new_iron_in_the_solid_pct"], second["new_iron_in_the_solid_by_balance_pct"],
                          second["old_iron_now_dissolved_pct_of_the_solid"]), ("36.7", "32.5", "20.0"))
        self.assertEqual((second["ferrihydrite_by_diffraction_pct"], second["old_iron_at_most_pct"],
                          second["ferrihydrite_beyond_the_old_iron_points"]), ("84.85", "63.3", "+21.6"))
        lower = [end[(s, d)]["ferrihydrite_beyond_the_old_iron_points"] for d in ("0.5", "1.0") for s in ("Fh-PGA_1.2", "Fh-PGA_2.5")]
        self.assertEqual(lower, ["+0.5", "-0.3", "+4.4", "+7.6"])
        self.assertEqual([end[(s, d)]["new_iron_in_the_solid_pct"] for d in ("0.5", "1.0") for s in ("Fh-PGA_1.2", "Fh-PGA_2.5")],
                         ["4.9", "4.9", "9.9", "8.8"])
        positive = sorted(k for k, r in end.items() if float(r["ferrihydrite_beyond_the_old_iron_points"]) > 1.0)
        self.assertEqual(positive, [("Fh-PGA_1.2", "1.0"), ("Fh-PGA_1.2", "5.0"), ("Fh-PGA_2.5", "1.0"), ("Fh-PGA_2.5", "5.0")])
        self.assertEqual([self.course("840")[("Fh-PGA_2.5", d)]["mixed_share_pct"] for d in ("0.5", "1.0", "5.0")],
                         ["95.4", "89.0", "84.5"])
        self.assertEqual(self.course("840")[("Fh-PGA_1.2", "5.0")]["mixed_share_pct"], "86.7")
        self.assertEqual((second["iron_recovered_pct"], most["iron_recovered_pct"]), ("82", "87"))
        self.assertEqual((self.course("840")[("Fh-PGA_1.2", "5.0")]["ferrihydrite_kept_pct"],
                          self.course("840")[("Fh-PGA_2.5", "5.0")]["ferrihydrite_kept_pct"]), ("86.2", "93.8"))

    def test_where_the_second_method_puts_the_new_iron(self):
        end = self.end()
        most, second, floc = end[("Fh-PGA_2.5", "5.0")], end[("Fh-PGA_1.2", "5.0")], end[("Floc 5S", "5.0")]
        self.assertEqual((most["added_iron_share_of_the_solids_57fe_pct"], second["added_iron_share_of_the_solids_57fe_pct"]),
                         ("95.6", "96.3"))
        self.assertEqual((most["moessbauer_lepidocrocite_pct"], most["moessbauer_ferrihydrite_or_goethite_pct"],
                          most["moessbauer_adsorbed_fe2_pct"], most["moessbauer_poorly_ordered_fe3_pct"]),
                         ("38.7", "41.5", "9.7", "10.1"))
        self.assertEqual((second["moessbauer_lepidocrocite_pct"], second["moessbauer_ferrihydrite_or_goethite_pct"],
                          second["moessbauer_adsorbed_fe2_pct"], second["moessbauer_poorly_ordered_fe3_pct"]),
                         ("53.4", "31.9", "5.4", "9.3"))
        self.assertEqual((most["new_iron_in_lepidocrocite_like_sites_least_pct_of_the_solid"],
                          most["new_iron_in_lepidocrocite_like_sites_most_pct_of_the_solid"],
                          most["lepidocrocite_by_diffraction_pct"]), ("11.7", "13.2", "0.00"))
        self.assertEqual((second["new_iron_in_lepidocrocite_like_sites_least_pct_of_the_solid"],
                          second["new_iron_in_lepidocrocite_like_sites_most_pct_of_the_solid"],
                          second["lepidocrocite_by_diffraction_pct"]), ("18.9", "20.4", "4.34"))
        self.assertEqual((floc["new_iron_in_lepidocrocite_like_sites_least_pct_of_the_solid"],
                          floc["new_iron_in_lepidocrocite_like_sites_most_pct_of_the_solid"],
                          floc["lepidocrocite_by_diffraction_pct"]), ("19.2", "20.7", "19.72"))
        like = "new_iron_in_ferrihydrite_or_goethite_like_sites_%s_pct_of_the_solid"
        self.assertEqual((second[like % "least"], second[like % "most"], most[like % "least"], most[like % "most"]),
                         ("10.8", "12.2", "12.6", "14.2"))
        # the five fitted spectra of the two solids richest in carbon, against lepidocrocite by diffraction
        five = [("Fh-PGA_1.2", "1.0"), ("Fh-PGA_1.2", "5.0"), ("Fh-PGA_2.5", "0.5"), ("Fh-PGA_2.5", "1.0"), ("Fh-PGA_2.5", "5.0")]
        self.assertEqual([end[k]["moessbauer_lepidocrocite_pct"] for k in five], ["34.2", "53.4", "38.7", "33.6", "38.7"])
        self.assertEqual([end[k]["lepidocrocite_by_diffraction_pct"] for k in five], ["0.12", "4.34", "0.04", "0.11", "0.00"])
        self.assertEqual([end[k]["added_iron_share_of_the_solids_57fe_pct"] for k in five], ["83.1", "96.3", "69.7", "81.3", "95.6"])
        self.assertEqual((second["moessbauer_lepidocrocite_pct"], second["moessbauer_ferrihydrite_or_goethite_pct"]), ("53.4", "31.9"))
        for row in (most, second):
            total = sum(float(row[c]) for c in ("moessbauer_lepidocrocite_pct", "moessbauer_ferrihydrite_or_goethite_pct",
                                                 "moessbauer_adsorbed_fe2_pct", "moessbauer_poorly_ordered_fe3_pct"))
            self.assertAlmostEqual(total, 100.0, places=6)
        unfitted = sorted(k for k, r in end.items() if r["moessbauer_lepidocrocite_pct"] == "")
        self.assertEqual(unfitted, [("Fh", "0.5"), ("Fh", "5.0"), ("Fh-PGA_0.05", "0.5"), ("Fh-PGA_0.05", "5.0"),
                                    ("Fh-PGA_0.7", "0.5"), ("Fh-PGA_0.7", "5.0"), ("Fh-PGA_1.2", "0.5")])

    def test_the_natural_floc(self):
        end, last = self.end(), self.course("840")
        doses = ("0.5", "1.0", "5.0")
        self.assertEqual([last[("Floc 5S", d)]["mixed_share_pct"] for d in doses], ["45.9", "46.1", "44.1"])
        self.assertEqual([last[("Floc 5S", d)]["ferrihydrite_pct"] for d in doses], ["60.27", "59.83", "57.73"])
        self.assertEqual({last[("Floc 5S", d)]["ferrihydrite_at_start_pct"] for d in doses}, {"56.50"})
        self.assertEqual([last[("Floc 5S", d)]["ferrihydrite_kept_pct"] for d in doses], ["106.7", "105.9", "102.2"])
        self.assertEqual([end[("Floc 5S", d)]["old_iron_now_dissolved_pct_of_the_solid"] for d in doses], ["3.0", "3.9", "16.2"])
        self.assertEqual([end[("Floc 5S", d)]["new_iron_in_the_solid_pct"] for d in doses], ["5.7", "10.9", "32.1"])
        self.assertEqual([end[("Floc 5S", d)]["new_iron_in_the_solid_by_balance_pct"] for d in doses], ["4.6", "8.7", "27.4"])
        self.assertEqual([end[("Floc 5S", d)]["iron_recovered_pct"] for d in doses], ["55", "57", "65"])
        self.assertEqual([end[("Floc 5S", d)]["ferrihydrite_beyond_the_old_iron_points"] for d in doses],
                         ["-34.0", "-29.2", "-10.1"])
        self.assertEqual([last[("Floc 5S", d)]["beyond_even_mixing"] for d in doses], ["no", "no", "no"])
        self.assertEqual([last[("Floc 5S", d)]["lepidocrocite_pct"] for d in doses], ["28.70", "28.98", "19.72"])
        self.assertEqual([last[("Floc 5S", d)]["goethite_pct"] for d in doses], ["10.36", "10.28", "19.51"])
        self.assertEqual([end[("Floc 5S", d)]["moessbauer_lepidocrocite_pct"] for d in doses], ["72.5", "73.2", "61.5"])
        self.assertEqual([(end[("Floc 5S", d)]["new_iron_in_lepidocrocite_like_sites_least_pct_of_the_solid"],
                           end[("Floc 5S", d)]["new_iron_in_lepidocrocite_like_sites_most_pct_of_the_solid"]) for d in doses],
                         [("3.6", "5.7"), ("7.5", "9.5"), ("19.2", "20.7")])
        first = by(results("iron-exchange-first-and-last.csv"), "hours", "dose_mmol_per_l", "solid")
        self.assertEqual([first[("840", d, "Floc 5S")]["ratio_with_the_measure_held_to_100"] for d in doses], ["0.46", "0.46", "0.44"])
        # what the floc starts as, in the working tables of the source's Tables S7 and S11
        start = [r for r in iron_exchange.table("data/thomasarrigo2018/minerals.csv")
                 if r["sample"] == "Floc 5S" and r["hours"] == "0" and r["dose_mmol_per_l"] == "5.0"][0]
        self.assertEqual((start["ferrihydrite_pct"], start["lepidocrocite_pct"], start["goethite_pct"]), ("56.50", "35.71", "6.23"))
        before = {r["species"]: r["population_pct"] for r in iron_exchange.table("data/thomasarrigo2018/table-s11.csv")
                  if r["sample"] == "Floc 5S" and r["treatment"] == "initial"}
        self.assertEqual(before, {"Fh": "67.0", "Lp": "33.0"})

    def test_exchange_at_a_low_supply_of_iron(self):
        last = by(results("iron-exchange-2017-end.csv"), "table", "sample")
        low = [last[("S4", s)] for s in ("Fh", "Fh-PGA", "5S", "5L")]
        self.assertEqual([r["exchange_printed_pct"] for r in low], ["75.7", "9.2", "21.9", "24.6"])
        self.assertEqual([r["added_iron_pct_of_the_solids_iron"] for r in low], ["0.51", "0.88", "0.72", "0.88"])
        self.assertEqual([r["carbon_pct_of_dry_mass"] for r in low], ["", "16.7", "18.1", "21.8"])
        self.assertLess(float(low[1]["exchange_printed_pct"]) / float(low[0]["exchange_printed_pct"]), 0.125)
        for floc in (low[2], low[3]):
            self.assertLess(float(floc["exchange_printed_pct"]) / float(low[0]["exchange_printed_pct"]), 1 / 3)
            self.assertGreater(float(floc["exchange_printed_pct"]) / float(low[0]["exchange_printed_pct"]), 1 / 4)
        self.assertEqual([r["old_iron_now_dissolved_pct_of_the_solid"] for r in low], ["0.10", "0.46", "0.25", "0.40"])
        self.assertEqual([r["new_iron_in_the_solid_pct"] for r in low], ["0.38", "0.70", "0.73", "0.84"])
        self.assertEqual((low[1]["carbon_per_iron_mol_per_mol"], low[3]["carbon_per_iron_mol_per_mol"]), ("2.46", "3.22"))
        solids = by(results("carbon-per-iron-2018.csv"), "sample")
        earlier = {r["sample"]: r for r in iron_exchange.table("data/thomasarrigo2017/solids.csv")}
        self.assertEqual((solids[("Fh-PGA_2.5",)]["carbon_mg_per_g"], solids[("Fh-PGA_2.5",)]["iron_mg_per_g"]), ("167", "314"))
        self.assertEqual((earlier["Fh-PGA"]["carbon_mg_per_g"], earlier["Fh-PGA"]["iron_mg_per_g"]), ("167", "315"))
        self.assertEqual((last[("S5", "5S")]["exchange_printed_pct"], last[("S5", "Fh")]["exchange_printed_pct"]), ("13.9", "10.0"))
        self.assertEqual((last[("S6", "5S")]["exchange_printed_pct"], last[("S6", "Fh")]["exchange_printed_pct"]), ("29.7", "89.0"))
        week = self.course("168")
        self.assertEqual([week[("Fh-PGA_2.5", d)]["mixed_share_pct"] for d in ("0.5", "1.0", "5.0")], ["85.6", "76.9", "77.0"])
        self.assertEqual([week[("Floc 5S", d)]["mixed_share_pct"] for d in ("0.5", "1.0", "5.0")], ["31.6", "35.0", "34.4"])
        flocs = [21.9, 13.9, 29.7, 24.6, 45.9, 46.1, 44.1]
        self.assertEqual(sum(1 for x in flocs if x > 25), 4)
        self.assertGreater(min(flocs), 10)

    def test_the_kind_of_organic_matter_against_its_amount(self):
        solids = by(results("carbon-share-zhou.csv"), "organic_matter")
        turned = [float(r["carbon_per_iron_measured"]) for r in solids.values() if r["end_minerals"] == "G"]
        stayed = [float(r["carbon_per_iron_measured"]) for r in solids.values() if r["end_minerals"] == "Fh"]
        self.assertEqual((turned, sorted(stayed)), ([1.6, 1.6], [1.1, 1.2, 1.4]))
        self.assertGreater(min(turned), max(stayed))
        days = by(results("iron-exchange-zhou.csv"), "days")
        end = days[("14",)]
        self.assertEqual((end["mixed_share_pct"], end["mixed_share_least_by_rounding_pct"], end["mixed_share_most_by_rounding_pct"]),
                         ("88.2", "82.2", "94.9"))
        self.assertEqual((end["new_iron_in_the_solid_pct"], end["new_iron_least_by_rounding_pct"], end["new_iron_most_by_rounding_pct"]),
                         ("17.2", "16.1", "18.3"))
        self.assertEqual((end["old_iron_now_dissolved_pct_of_the_solid"], end["old_iron_in_the_extract_pct_of_the_solid"]),
                         ("5.7", "6.4"))

    def test_the_denominator_of_a_computed_carbon_share(self):
        solids = by(results("carbon-share-zhou.csv"), "organic_matter")
        order = ("PPHA", "ESHA", "SRFA", "PPFA", "SRNOM")
        self.assertEqual([solids[(s,)]["carbon_pct_as_the_source_prints_it"] for s in order], ["17.7", "17.7", "11.3", "15.9", "13.9"])
        self.assertEqual([solids[(s,)]["carbon_pct_of_feooh_plus_carbon"] for s in order], ["17.78", "17.78", "12.95", "15.91", "13.96"])
        self.assertEqual([solids[(s,)]["carbon_pct_of_feooh_plus_organic_matter"] for s in order],
                         ["15.63", "15.86", "11.58", "13.83", "12.29"])
        apart = [s for s in order if abs(float(solids[(s,)]["carbon_pct_of_feooh_plus_carbon"])
                                         - float(solids[(s,)]["carbon_pct_as_the_source_prints_it"])) > 0.1]
        self.assertEqual(apart, ["SRFA"])
        # with the ratio anywhere within its rounding: four fit one denominator only, the fifth the other only
        self.assertEqual([solids[(s,)]["the_printed_share_is_within_the_rounding_of"] for s in order],
                         ["FeOOH and carbon", "FeOOH and carbon", "FeOOH and the organic matter", "FeOOH and carbon",
                          "FeOOH and carbon"])
        fifth = solids[("SRFA",)]
        self.assertEqual((fifth["feooh_plus_carbon_least_by_rounding_pct"], fifth["feooh_plus_carbon_most_by_rounding_pct"],
                          fifth["feooh_plus_organic_matter_least_by_rounding_pct"],
                          fifth["feooh_plus_organic_matter_most_by_rounding_pct"]), ("12.43", "13.45", "11.16", "11.98"))
        matter = [float(solids[(s,)]["carbon_of_the_organic_matter_pct"]) for s in order]
        self.assertEqual((min(matter), max(matter)), (50.7, 59.5))
        lower = [float(solids[(s,)]["carbon_pct_of_feooh_plus_carbon"]) - float(solids[(s,)]["carbon_pct_of_feooh_plus_organic_matter"])
                 for s in order]
        self.assertTrue(all(1.3 < d < 2.2 for d in lower))

    def test_the_carbon_of_the_iron_solids(self):
        solids = by(results("carbon-per-iron-2018.csv"), "sample")
        order = ("Fh", "Fh-PGA_0.05", "Fh-PGA_0.7", "Fh-PGA_1.2", "Floc 5S", "Fh-PGA_2.5")
        self.assertEqual([solids[(s,)]["carbon_pct_of_dry_mass"] for s in order], ["0.1", "0.6", "6.7", "11.5", "18.1", "16.7"])
        self.assertEqual([solids[(s,)]["carbon_per_iron_from_the_mass_shares"] for s in order],
                         ["0.008", "0.051", "0.683", "1.186", "2.180", "2.473"])
        self.assertEqual([solids[(s,)]["carbon_per_iron_as_the_source_prints_it"] for s in order],
                         ["", "0.05", "0.68", "1.19", "2.18", "2.46"])
        earlier = by(results("iron-exchange-2017-end.csv"), "table", "sample")
        self.assertEqual((earlier[("S4", "5S")]["carbon_pct_of_dry_mass"], earlier[("S4", "5L")]["carbon_pct_of_dry_mass"]),
                         ("18.1", "21.8"))

    def test_carbon_of_two_formulas(self):
        formulas = by(results("carbon-of-formulas.csv"), "formula")
        self.assertEqual(formulas[("C6H10O5",)]["carbon_pct_of_mass"], "44.45")
        self.assertEqual(formulas[("C6H8O6",)]["carbon_pct_of_mass"], "40.92")

    def test_carbon_of_eight_small_formulas(self):
        """C-0023. A share by mass, of compounds that form where nothing lives and of compounds living things make."""
        share = {f[0]: float(r["carbon_pct_of_mass"]) for f, r in by(results("carbon-of-formulas.csv"), "formula").items()}
        printed = {f[0]: r["carbon_pct_of_mass"] for f, r in by(results("carbon-of-formulas.csv"), "formula").items()}
        without_life = ["CH4", "HCN", "CH2O", "C2H5NO2", "CH2O2", "CH4N2O"]
        of_life = ["C6H10O5", "C6H8O6", "C6H12O6", "C16H32O2"]
        self.assertEqual([printed[f] for f in without_life], ["74.87", "44.44", "40.00", "32.00", "26.10", "20.00"])
        self.assertEqual([printed[f] for f in of_life], ["44.45", "40.92", "40.00", "74.94"])
        # The masses of the units, as the statement prints them.
        mass = {f[0]: r["mass_of_the_unit_g_per_mol"] for f, r in by(results("carbon-of-formulas.csv"), "formula").items()}
        self.assertEqual([mass[f] for f in without_life], ["16.043", "27.026", "30.026", "75.067", "46.025", "60.056"])
        self.assertEqual([mass[f] for f in of_life], ["162.141", "176.124", "180.156", "256.430"])
        # Three pairs, one of each kind in each, stand within a tenth of a point.
        for a, b in (("CH4", "C16H32O2"), ("HCN", "C6H10O5"), ("CH2O", "C6H12O6")):
            self.assertLess(abs(share[a] - share[b]), 0.1, (a, b))
        # The six run from 20.00 to 74.87 and the four from 40.00 to 74.94: three of the four lie inside the range
        # of the six, and the fourth stands 0.07 of a point above its top.
        low, high = min(share[f] for f in without_life), max(share[f] for f in without_life)
        self.assertEqual((low, high), (20.0, 74.87))
        self.assertEqual((min(share[f] for f in of_life), max(share[f] for f in of_life)), (40.0, 74.94))
        self.assertEqual(sorted(f for f in of_life if low <= share[f] <= high), ["C6H10O5", "C6H12O6", "C6H8O6"])
        self.assertAlmostEqual(share["C16H32O2"] - high, 0.07)


if __name__ == "__main__":
    unittest.main()
