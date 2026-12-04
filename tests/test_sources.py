"""What the records say a source says, against the text of the source: quotations, and the searches behind an absence.

The cases built here always run. The comparisons with the fetched inputs are skipped, with the reason, where an
input is absent.
"""

import csv
import io
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import absences  # noqa: E402
import inputs  # noqa: E402
import quotes  # noqa: E402
import texts  # noqa: E402


def saved(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8", newline="") as f:
        return f.read().replace("\r\n", "\n")


def record(rid, kind, body, **fields):
    return {"id": rid, "kind": kind, "path": "x/%s.md" % rid, "fields": dict(fields, id=rid, kind=kind), "body": body}


class BuiltQuotations(unittest.TestCase):
    """Constructed records and texts: a quotation that is not in its text must be reported."""

    def test_publisher_html_reads_article_words_only(self):
        page = (b"<nav>menu</nav><article><p>A <i>hollow</i> shell &amp; core.</p>"
                b"<script>hidden</script><nav>link</nav><article>related</article></article>"
                b"<article>recommendation</article>")
        self.assertEqual(["A hollow shell & core."], [s for _, s in texts.html_pieces(page)])
        with self.assertRaisesRegex(ValueError, "article element"):
            texts.html_pieces(b"<html>Please sign in</html>")

    TEXT = {"external/a.txt": "The cat sat on the mat. Pores of 0.22 μm let nothing through. The dog, tired, barked twice."}

    def run_check(self, records, have=lambda rel: True):
        by_id = {r["id"]: r for r in records}
        return {(rid, q): verdict for rid, q, verdict, _ in
                quotes.check(by_id, text_of=lambda rel: self.TEXT[rel], have=have, manifest=self.TEXT)}

    def test_a_quotation_in_the_text_is_found_and_one_that_is_not_is_reported(self):
        source = record("S-9001", "source", "## What was taken from it\n\n> The cat sat on the mat.\n\n> The cat sat on the hat.\n",
                        locator="external/a.txt")
        got = self.run_check([source])
        self.assertEqual(got[("S-9001", "The cat sat on the mat.")], quotes.FOUND)
        self.assertEqual(got[("S-9001", "The cat sat on the hat.")], quotes.MISSING)

    def test_words_left_out_are_marked_and_each_part_is_looked_up(self):
        source = record("S-9001", "source", "> The dog […] barked twice.\n\n> The dog […] barked thrice.\n", locator="external/a.txt")
        got = self.run_check([source])
        self.assertEqual(got[("S-9001", "The dog […] barked twice.")], quotes.FOUND)
        self.assertEqual(got[("S-9001", "The dog […] barked thrice.")], quotes.MISSING)

    def test_a_quotation_runs_over_lines_and_the_two_micro_signs_are_one(self):
        source = record("S-9001", "source", "> Pores of 0.22 µm\n> let nothing through.\n", locator="external/a.txt")
        self.assertEqual(list(self.run_check([source]).values()), [quotes.FOUND])

    def test_a_claim_is_looked_up_in_the_texts_of_the_sources_it_cites(self):
        source = record("S-9001", "source", "", locator="external/a.txt")
        claim = record("C-9001", "claim", "## Against the source\n\n> The cat sat on the mat.\n", sources=["S-9001"])
        self.assertEqual(self.run_check([source, claim])[("C-9001", "The cat sat on the mat.")], quotes.FOUND)

    def test_a_source_with_no_text_held_is_said_to_have_none(self):
        source = record("S-9002", "source", "> Anything at all.\n", locator="https://doi.org/10.1000/example")
        self.assertEqual(list(self.run_check([source]).values()), [quotes.NOT_HELD])

    def test_an_input_that_is_not_fetched_is_not_called_missing(self):
        source = record("S-9001", "source", "> The cat sat on the hat.\n", locator="external/a.txt")
        self.assertEqual(list(self.run_check([source], have=lambda rel: False).values()), [quotes.NOT_FETCHED])


class Quotations(unittest.TestCase):
    def test_every_quotation_whose_text_is_held_is_in_that_text(self):
        rows = quotes.check()
        self.assertTrue(rows, "the records hold no quotation at all")
        missing = [(rid, q) for rid, q, verdict, _ in rows if verdict == quotes.MISSING]
        self.assertEqual(missing, [])
        if not any(verdict == quotes.FOUND for _, _, verdict, _ in rows):
            self.skipTest("no input is fetched, so no quotation could be looked up (python analysis/fetch_inputs.py)")


class Searches(unittest.TestCase):
    def test_the_pattern_for_a_share_of_mass_catches_what_it_is_meant_to(self):
        for text in ("16.7 wt % C", "18.1 wt.% carbon", "167 mg/g", "per gram of dry weight", "dry mass", "CHNS analyser",
                     "determined by CHN", "loss on ignition", "ash-free"):
            self.assertTrue(re.search(absences.MASS_SHARE, text, re.I), text)
        for text in ("University of Technology", "a technique that", "0.9% w/v", "18.2 mg/L"):
            self.assertFalse(re.search(absences.MASS_SHARE, text, re.I), text)

    def test_every_occurrence_is_counted_with_its_place(self):
        pieces, texts.pieces = texts.pieces, lambda rel: [("piece 1", "Carbon and carbonate."), ("piece 2", "No such word.")]
        try:
            self.assertEqual([place for place, _ in absences.occurrences("x", r"carbon", True)], ["piece 1", "piece 1"])
            self.assertEqual(len(absences.occurrences("x", r"carbon(?!at)", True)), 1)
            self.assertEqual(absences.occurrences("x", r"carbon", False), [("piece 1", "Carbon and carbonate.")])
        finally:
            texts.pieces = pieces

    def test_the_tables_are_what_the_inputs_give(self):
        absent = [rel for rel in sorted({s[1] for s in absences.SEARCHES}) if not inputs.have(rel)]
        if absent:
            self.skipTest("not fetched: %s (python analysis/fetch_inputs.py)" % ", ".join(absent))
        for name, text in absences.texts_out().items():
            self.assertEqual(text, saved("analysis/results/" + name), name)

    def test_the_two_committed_tables_agree(self):
        counted = {r["search"]: int(r["occurrences"]) for r in csv.DictReader(io.StringIO(saved("analysis/results/searches.csv")))}
        listed = {}
        for r in csv.DictReader(io.StringIO(saved("analysis/results/search-hits.csv"))):
            listed[r["search"]] = listed.get(r["search"], 0) + 1
        self.assertEqual(sorted(counted), sorted(s[0] for s in absences.SEARCHES))
        for name, n in counted.items():
            self.assertEqual(listed.get(name, 0), n, name)

    def test_what_the_absences_rest_on(self):
        """The counts the claims of absence quote, read from the committed table."""
        counted = {r["search"]: int(r["occurrences"]) for r in csv.DictReader(io.StringIO(saved("analysis/results/searches.csv")))}
        self.assertEqual(counted["wu-mass-share"], 0)
        self.assertEqual(counted["lake-mass-share"], 0)
        self.assertEqual(counted["lake-data-carbon"], 0)
        self.assertEqual(counted["lake-binder-concentrations"], 0)
        self.assertEqual((counted["wu-carbon"], counted["wu-carbon-not-carbonate"], counted["wu-carbon-abbreviations"]), (20, 4, 3))
        self.assertEqual((counted["lake-carbon"], counted["lake-carbon-not-carbonate"], counted["lake-binder"]), (41, 38, 9))


if __name__ == "__main__":
    unittest.main()
