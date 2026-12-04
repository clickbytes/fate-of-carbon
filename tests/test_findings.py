"""The findings the clickbytes index reads: a document that parses, has every key of its schema, and reports
every claim once, in the words of its record. Holds with or without the worked example."""

import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import findings as F  # noqa: E402
import records as R  # noqa: E402


class Findings(unittest.TestCase):
    def setUp(self):
        self.data = F.collect()

    def test_every_key_of_the_schema_is_there(self):
        self.assertEqual(self.data["schema"], F.SCHEMA)
        for key in F.KEYS:
            self.assertIn(key, self.data, "the findings lack the key '%s'" % key)

    def test_every_claim_is_reported_once(self):
        recorded = sorted(r["id"] for r in R.load("claim") if r["fields"] is not None)
        reported = [c["id"] for c in self.data["claims"]]
        self.assertEqual(sorted(reported), recorded)
        self.assertEqual(len(reported), len(set(reported)), "a claim is reported twice")

    def test_counts_agree_with_the_claims(self):
        self.assertEqual(sum(self.data["counts"]["claims"].values()), len(self.data["claims"]))
        for c in self.data["claims"]:
            self.assertIn(c["status"], R.KINDS["claim"]["enums"]["status"], c["id"])

    def test_overturned_are_the_refuted_and_the_withdrawn(self):
        fallen = sorted(c["id"] for c in self.data["claims"] if c["status"] in ("refuted", "withdrawn"))
        self.assertEqual(sorted(self.data["overturned"]), fallen)

    def test_a_claim_placed_on_the_road_reports_both_the_step_and_the_mark(self):
        for c in self.data["claims"]:
            self.assertEqual(bool(c["step"]), bool(c["shown"]), c["id"])
            if c["step"]:
                self.assertIn(c["step"], [name for name, _ in R.STEPS], c["id"])
                self.assertIn(c["shown"], [name for name, _ in R.MARKS], c["id"])

    def test_the_road_reports_every_step_in_order_and_places_nothing_overturned(self):
        reported = [s["step"] for s in self.data["road"]["steps"]]
        self.assertEqual(reported, [name for name, _ in R.STEPS])
        self.assertEqual([m["mark"] for m in self.data["road"]["marks"]], [name for name, _ in R.MARKS])
        fallen = {c["id"] for c in self.data["claims"] if c["status"] in ("refuted", "withdrawn")}
        for step in self.data["road"]["steps"]:
            self.assertEqual(sorted(step["claims"]), step["claims"], step["step"])
            self.assertEqual(set(step["claims"]) & fallen, set(), step["step"])
            for one in step["claims"]:
                placed = [c for c in self.data["claims"] if c["id"] == one][0]
                self.assertEqual(placed["step"], step["step"])
                self.assertIn(placed["shown"], step["shown"])

    def test_a_claim_names_the_published_work_it_rests_on(self):
        known, identified = R.bibkeys(), F.dois()
        for key in identified:
            self.assertIn(key, known, "references.bib gives an identifier under no key of its own")
        for c in self.data["claims"]:
            for key in c["cites"]:
                self.assertIn(key, known, c["id"])
            self.assertEqual(c["dois"], [identified[k] for k in c["cites"] if k in identified], c["id"])
            self.assertLessEqual(len(c["cites"]), len(c["sources"]), c["id"])

    def test_every_clue_is_reported_once_with_the_grades_its_record_gives(self):
        recorded = {r["id"]: r["fields"] for r in R.load("clue") if r["fields"] is not None}
        reported = {c["id"]: c for c in self.data["clues"]}
        self.assertEqual(sorted(reported), sorted(recorded))
        enums = R.KINDS["clue"]["enums"]
        for ident, c in reported.items():
            for key in ("status", "step", "shown", "certainty", "discriminates", "strength"):
                self.assertEqual(c[key], recorded[ident][key], "%s: %s is copied, not computed" % (ident, key))
                self.assertIn(c[key], enums[key], ident)

    def test_the_command_prints_the_document(self):
        r = subprocess.run([sys.executable, os.path.join("tools", "findings.py")], cwd=ROOT, capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        printed = json.loads(r.stdout.decode("utf-8"))
        self.assertEqual(printed, json.loads(F.render()))


if __name__ == "__main__":
    unittest.main()
