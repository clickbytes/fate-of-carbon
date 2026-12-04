"""The blind sheet of the clues (D-0006): a reader sees no grade and no placement the author gave, and the agreement
of a returned sheet is counted over the placings it actually answers."""

import copy
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import grader as G  # noqa: E402
import records as R  # noqa: E402


def clue(ident, certainty, discriminates, strength, step, shown, sources=("S-0001",)):
    body = "".join("## %s\n\nWhat was written under %s.\n\n" % (name, name) for name in G.SECTIONS)
    return {"path": "clues/%s.md" % ident, "id": ident, "kind": "clue", "body": body,
            "fields": {"id": ident, "kind": "clue", "title": "A clue of the test %s" % ident, "status": "recorded",
                       "step": step, "shown": shown, "certainty": certainty, "discriminates": discriminates,
                       "strength": strength, "sources": list(sources), "introduced": "0.3.0"}}


SOURCES = [{"path": "sources/S-0001.md", "id": "S-0001", "kind": "source", "body": "",
            "fields": {"id": "S-0001", "kind": "source", "title": "A work of the test", "reading_level": "abstract"}}]


class Blindness(unittest.TestCase):
    def test_the_sheet_does_not_move_when_the_authors_grades_and_placings_change(self):
        graded = [clue("L-0001", "A", "2", "S1", "chains", "laboratory"),
                  clue("L-0002", "C", "0", "S3", "lineage", "with-life")]
        regraded = copy.deepcopy(graded)
        regraded[0]["fields"].update(certainty="B", discriminates="1", strength="S2", step="bodies", shown="earth")
        regraded[1]["fields"].update(certainty="A", discriminates="2", strength="S1", step="atom", shown="calculation")
        self.assertEqual(G.sheet(graded, SOURCES), G.sheet(regraded, SOURCES))

    def test_the_sheet_carries_the_sections_and_the_sources_a_reader_needs(self):
        text = G.sheet([clue("L-0001", "A", "2", "S1", "chains", "laboratory")], SOURCES)
        self.assertIn("## L-0001: A clue of the test L-0001", text)
        for name in G.SECTIONS:
            self.assertIn("What was written under %s." % name, text)
        self.assertIn("`S-0001`: A work of the test, read as **abstract**", text)

    def test_a_clue_that_names_no_source_says_so_on_the_sheet(self):
        text = G.sheet([clue("L-0001", "A", "2", "S1", "chains", "laboratory", sources=())], SOURCES)
        self.assertIn("the clue names no source", text)

    def test_the_sheet_of_an_empty_register_says_that_no_clue_is_recorded(self):
        self.assertIn("No clue is recorded yet.", G.sheet([], SOURCES))

    def test_the_grades_of_the_road_are_the_definitions_of_the_record_kind(self):
        text = G.sheet([], SOURCES)
        for name, _label, _allowed in G.GRADED[:3]:
            for code, words in R.GRADE_MEANINGS[name]:
                self.assertIn("**%s** %s" % (code, words), text)


class Key(unittest.TestCase):
    def test_the_key_carries_the_authors_grading_beside_the_same_ids(self):
        text = G.key([clue("L-0002", "C", "0", "S3", "lineage", "with-life"),
                      clue("L-0001", "A", "2", "S1", "chains", "laboratory")])
        self.assertLess(text.index("| L-0001 |"), text.index("| L-0002 |"))
        self.assertIn("| L-0001 | A clue of the test L-0001 | A | 2 | S1 | chains | laboratory |", text)


class Agreement(unittest.TestCase):
    def returned(self, answers):
        """A sheet as a reader would return it, with the given answers filled in, for each clue in turn."""
        text = G.sheet([clue("L-0001", "A", "2", "S1", "chains", "laboratory"),
                        clue("L-0002", "C", "0", "S3", "lineage", "with-life")], SOURCES)
        for ident, label, answer in answers:
            head, _, rest = text.partition("## %s:" % ident)
            section, sep, tail = rest.partition("\n## ")
            section = re.sub(r"(- \*\*%s \([^)]*\):\*\*) ____" % re.escape(label), r"\1 " + answer, section, count=1)
            text = head + "## %s:" % ident + section + sep + tail
        return text

    def test_agreement_is_counted_per_placing_and_only_over_the_placings_answered(self):
        clues = [clue("L-0001", "A", "2", "S1", "chains", "laboratory"),
                 clue("L-0002", "C", "0", "S3", "lineage", "with-life")]
        text = self.returned([("L-0001", "Certainty", "A"), ("L-0001", "Discriminates", "1"),
                              ("L-0002", "Certainty", "C"), ("L-0002", "Step", "lineage")])
        result = G.agreement(text, clues)
        self.assertEqual(result["per"]["certainty"], [2, 2])
        self.assertEqual(result["per"]["discriminates"], [0, 1])
        self.assertEqual(result["per"]["step"], [1, 1])
        self.assertEqual(result["per"]["strength"], [0, 0])
        self.assertEqual((result["agreed"], result["compared"]), (3, 4))
        self.assertIn("all placings  3 of 4, 75%", G.report(result))

    def test_a_sheet_with_no_answer_is_reported_as_not_compared_not_as_disagreement(self):
        clues = [clue("L-0001", "A", "2", "S1", "chains", "laboratory")]
        result = G.agreement(G.sheet(clues, SOURCES), clues)
        self.assertIsNone(result["share"])
        self.assertIn("not compared", G.report(result))


if __name__ == "__main__":
    unittest.main()
