"""The inputs that are not committed, and the working tables read out of them.

The inputs are third-party files and are not in the repository, so the comparisons that need one are skipped,
with the reason, where it is absent: `python analysis/fetch_inputs.py` brings them. What always runs: the form
of the manifest, the refusal of a file that changed, and the committed working tables against values read by
eye from the sources.
"""

import csv
import io
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import extract_iron  # noqa: E402
import extract_lake  # noqa: E402
import extract_wu  # noqa: E402
import inputs  # noqa: E402
import pdf_text  # noqa: E402
import xls_cells  # noqa: E402


def saved(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8", newline="") as f:
        return f.read().replace("\r\n", "\n")


def table(rel):
    return list(csv.DictReader(io.StringIO(saved(rel))))


def need(test, *paths):
    absent = [p for p in paths if not inputs.have(p)]
    if absent:
        test.skipTest("not fetched: %s (python analysis/fetch_inputs.py)" % ", ".join(absent))


class Manifest(unittest.TestCase):
    def test_every_row_is_well_formed(self):
        rows = inputs.manifest()
        self.assertTrue(rows, "data/inputs.tsv names no input")
        self.assertEqual(len({r["path"] for r in rows}), len(rows), "a path is listed twice")
        for r in rows:
            self.assertTrue(r["path"].startswith("external/"), r["path"])
            self.assertTrue(r["source"].startswith("https://"), r["source"])
            self.assertRegex(r["version_or_access_date"], r"^\d{4}-\d{2}-\d{2}$")
            self.assertGreater(r["bytes"], 0)
            self.assertRegex(r["sha256"], r"^[0-9a-f]{64}$")

    def test_an_input_that_is_here_is_the_file_the_manifest_names(self):
        here = [r for r in inputs.manifest() if inputs.have(r["path"])]
        if not here:
            self.skipTest("no input is fetched (python analysis/fetch_inputs.py)")
        for r in here:
            inputs.read(r["path"])

    def test_a_file_that_changed_is_refused(self):
        row = inputs.manifest()[0]
        with self.assertRaises(inputs.Changed) as caught:
            inputs.verify(b"not the file", row)
        self.assertIn(row["path"], str(caught.exception))

    def test_an_input_that_is_absent_is_named(self):
        row, root = inputs.manifest()[0], inputs.ROOT
        try:
            inputs.ROOT = tempfile.mkdtemp(prefix="no-inputs-")
            with self.assertRaises(inputs.Missing) as caught:
                inputs.read(row["path"])
            self.assertIn(row["path"], str(caught.exception))
        finally:
            os.rmdir(inputs.ROOT)
            inputs.ROOT = root


class Readers(unittest.TestCase):
    def test_the_spreadsheet_reader_on_constructed_bytes(self):
        out, sys.stdout = sys.stdout, io.StringIO()
        try:
            code = xls_cells.self_test()
        finally:
            sys.stdout = out
        self.assertEqual(code, 0)

    def test_a_tool_that_is_not_poppler_is_refused(self):
        """Two programs are called pdftotext and lay a page out differently. What each says of itself, quoted."""
        poppler = "pdftotext version 26.09.0\nCopyright 2005-2026 The Poppler Developers - http://poppler.freedesktop.org"
        xpdf = "pdftotext version 4.06 [www.xpdfreader.com]\nCopyright 1996-2025 Glyph & Cog, LLC"
        self.assertEqual(pdf_text.version_of(poppler), "26.09.0")
        for other in (xpdf, "", "usage: something else"):
            with self.assertRaises(pdf_text.NoTool):
                pdf_text.version_of(other)


class WorkingTables(unittest.TestCase):
    def test_the_lake_tables_are_what_the_spreadsheet_gives(self):
        need(self, extract_lake.SOURCE)
        for name, text in extract_lake.texts().items():
            self.assertEqual(text, saved("data/reche2025/" + name), name)

    def test_the_typed_lake_water_is_in_the_article(self):
        need(self, extract_lake.ARTICLE)
        self.assertEqual(extract_lake.missing_quotes(), [])

    def test_the_water_table_is_what_the_supplement_gives(self):
        need(self, extract_wu.SUPPLEMENT)
        for name, text in extract_wu.texts().items():
            self.assertEqual(text, saved("data/wu2016/" + name), name)

    def test_the_typed_fragments_are_in_the_article(self):
        need(self, extract_wu.ARTICLE)
        self.assertEqual(extract_wu.missing_quotes(), [])

    def test_the_iron_tables_are_what_the_supplements_give(self):
        need(self, extract_iron.TA2018, extract_iron.TA2017, extract_iron.ZHOU2018)
        try:
            version = pdf_text.tool()[1]
        except pdf_text.NoTool as e:
            self.skipTest(str(e))
        differing = [rel for rel, text in extract_iron.texts().items() if text != saved(rel)]
        if differing and version != pdf_text.MADE_WITH:
            self.skipTest("Poppler %s lays these out otherwise than %s, which made the tables: %s"
                          % (version, pdf_text.MADE_WITH, ", ".join(differing)))
        self.assertEqual(differing, [])

    def test_the_committed_tables_are_whole(self):
        for rel, rows in (("data/reche2025/edta-readings.csv", 520), ("data/reche2025/edta-columns.csv", 70),
                          ("data/reche2025/edta-final.csv", 12), ("data/reche2025/phase1-final.csv", 12),
                          ("data/reche2025/water.csv", 8), ("data/wu2016/table-s1.csv", 23),
                          ("data/wu2016/formation.csv", 6), ("data/thomasarrigo2018/table-s1.csv", 6),
                          ("data/thomasarrigo2018/table-s3.csv", 5), ("data/thomasarrigo2018/isotopes.csv", 126),
                          ("data/thomasarrigo2018/minerals.csv", 126), ("data/thomasarrigo2018/table-s11.csv", 42),
                          ("data/thomasarrigo2017/solids.csv", 4), ("data/thomasarrigo2017/table-s3.csv", 8),
                          ("data/thomasarrigo2017/isotopes.csv", 64), ("data/zhou2018/table-s1.csv", 5),
                          ("data/zhou2018/table-s2.csv", 5), ("data/zhou2018/table-s5.csv", 5)):
            self.assertEqual(len(table(rel)), rows, rel)

    def test_values_read_by_eye_from_the_sources(self):
        """Typed here from the pages, apart from the scripts that read the tables."""
        iso = {(r["sample"], r["dose_mmol_per_l"], r["hours"]): r for r in table("data/thomasarrigo2018/isotopes.csv")}
        mineral = {(r["sample"], r["dose_mmol_per_l"], r["hours"]): r for r in table("data/thomasarrigo2018/minerals.csv")}
        self.assertEqual(iso[("Fh", "0.5", "840")]["f57_dissolved_pct"], "5.47")
        self.assertEqual(mineral[("Fh", "0.5", "840")]["ferrihydrite_pct"], "24.97")
        self.assertEqual(iso[("Floc 5S", "0.5", "168")]["f57_dissolved_pct"], "14.81")
        self.assertEqual(mineral[("Floc 5S", "0.5", "168")]["ferrihydrite_pct"], "61.75")
        self.assertEqual(iso[("Fh-PGA_2.5", "5.0", "840")]["f57_solid_pct"], "32.42")
        solids = {r["sample"]: r for r in table("data/thomasarrigo2018/table-s1.csv")}
        self.assertEqual((solids["Fh-PGA_2.5"]["carbon_mg_per_g"], solids["Fh-PGA_2.5"]["iron_mg_per_g"]), ("167", "314"))
        self.assertEqual(solids["Floc 5S"]["c_to_fe_final_mol_per_mol"], "2.18")
        old = {(r["table"], r["sample"], r["hours"]): r for r in table("data/thomasarrigo2017/isotopes.csv")}
        self.assertEqual(old[("S4", "5S", "168")]["iron_atoms_exchanged_pct"], "21.9")
        self.assertEqual(old[("S4", "Fh-PGA", "168")]["iron_atoms_exchanged_pct"], "9.2")
        self.assertEqual(old[("S4", "Fh", "168")]["iron_atoms_exchanged_pct"], "75.7")
        system = {(r["iron"], r["dose_mmol_per_l"]): r for r in table("data/thomasarrigo2018/table-s3.csv")}
        self.assertEqual(system[("added iron", "")]["f57_pct"], "95.08")
        self.assertEqual(system[("natural iron of the solids", "")]["f57_pct"], "2.12")
        self.assertEqual(system[("whole system", "5.0")]["f57_pct"], "33.11")
        balance = {(r["sample"], r["fe2_added_mmol_per_l"], r["ph"]): r for r in table("data/thomasarrigo2017/table-s3.csv")}
        self.assertEqual(balance[("5S", "1.0", "7")]["f57_at_equilibrium_pct"], "8.37")
        kinds = {r["organic_matter"]: r for r in table("data/zhou2018/table-s2.csv")}
        self.assertEqual((kinds["PPHA"]["c_to_fe_measured_mol_per_mol"], kinds["PPHA"]["end_minerals"]), ("1.6", "G"))
        self.assertEqual((kinds["SRFA"]["c_to_fe_measured_mol_per_mol"], kinds["SRFA"]["end_minerals"]), ("1.1", "Fh"))
        matters = {r["organic_matter"]: r for r in table("data/zhou2018/table-s1.csv")}
        self.assertEqual(matters["Suwannee River NOM"]["carbon_of_the_matter_pct"], "50.7")
        days = {r["days"]: r for r in table("data/zhou2018/table-s5.csv")}
        self.assertEqual((days["0"]["fe2_dissolved_umol"], days["0"]["iron_of_solid_umol"]), ("30.11", "152.7"))
        self.assertEqual((days["14"]["f57_dissolved"], days["14"]["f57_solid"]), ("0.19", "0.18"))
        waters = {r["quantity_as_printed"]: r for r in table("data/wu2016/table-s1.csv")}
        self.assertEqual(waters["DOC (ppm)"]["soil_water"], "3.206")
        self.assertEqual(waters["DOC (ppm)"]["seawater"], "0.547")
        final = {(r["concentration_mmol_per_l"], r["vial"]): r for r in table("data/reche2025/edta-final.csv")}
        self.assertTrue(re.match(r"^1648\.88", final[("10", "2")]["mean_of_vials_nm"]))
        before = {(r["hours"], r["vial"]): r for r in table("data/reche2025/phase1-final.csv")}
        self.assertTrue(re.match(r"^542\.95", before[("0", "2")]["mean_of_vials_nm"]))
        self.assertTrue(re.match(r"^9014\.75", before[("119", "2")]["mean_of_vials_nm"]))
        # the first phase ends where the binder's block begins: its last time is that block's concentration 0
        self.assertEqual(before[("119", "2")]["mean_of_vials_nm"], final[("0", "2")]["mean_of_vials_nm"])


if __name__ == "__main__":
    unittest.main()
