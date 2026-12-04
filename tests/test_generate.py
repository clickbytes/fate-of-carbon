"""The parts of the generated README that make it an index: the list of its sections, and the index of each kind
of record (D-0005).

Each case builds the records it needs in memory and reads or writes nothing on disk, so it keeps testing when the
project's own records change. One case reads the repository as it stands: that every record is linked from the
README, which is the promise of the index.
"""

import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import generate  # noqa: E402
import records as R  # noqa: E402


def rec(ident, folder, body="", **fields):
    fields.setdefault("title", "The title of %s" % ident)
    return {"id": ident, "path": "%s/%s.md" % (folder, ident), "fields": fields, "body": body}


def kinds(**given):
    k = {kind: [] for kind in R.KINDS}
    k.update(given)
    return k


def row(table, ident):
    found = [line for line in table.split("\n") if line.startswith("| [%s]" % ident)]
    assert len(found) == 1, "%s is in %d rows of:\n%s" % (ident, len(found), table)
    return found[0]


class Contents(unittest.TestCase):
    def test_each_section_after_the_marker_is_listed_with_the_anchor_that_github_gives_it(self):
        text = ("# Title\n\n## Before\n\n<!-- contents -->\n\n## What is open, and who has to move it\n\n"
                "### A part of a section\n\n## The road, step by step\n")
        out = generate.render(text, kinds())
        self.assertIn("- [What is open, and who has to move it](#what-is-open-and-who-has-to-move-it)\n"
                      "- [The road, step by step](#the-road-step-by-step)", out)
        self.assertNotIn("(#before)", out, "a section before the marker is listed")
        self.assertNotIn("a-part-of-a-section", out, "a part of a section is listed as a section")

    def test_a_heading_met_again_gets_the_suffix_that_github_gives_it(self):
        self.assertEqual(generate.contents_block("## Data\n\n## Data\n"), "- [Data](#data)\n- [Data](#data-1)")

    def test_the_anchor_drops_what_github_drops_and_keeps_letters_of_any_alphabet(self):
        self.assertEqual(generate.anchor("Citing and licence"), "citing-and-licence")
        self.assertEqual(generate.anchor("The `road`: step by step?"), "the-road-step-by-step")
        self.assertEqual(generate.anchor("Źródła i dane"), "źródła-i-dane")

    def test_a_text_with_no_section_after_the_marker_says_so(self):
        self.assertEqual(generate.contents_block("No heading here.\n"), "No section follows.")


class Indexes(unittest.TestCase):
    def test_every_source_is_listed_with_its_key_how_far_it_was_read_and_the_claims_that_cite_it(self):
        k = kinds(source=[rec("S-0001", "sources", bibkey="one2001", reading_level="abstract"),
                          rec("S-0002", "sources", bibkey="two2002", reading_level="not read")],
                  claim=[rec("C-0001", "claims", sources=["S-0001"]), rec("C-0002", "claims", sources=["S-0001"]),
                         rec("C-0003", "claims", sources=[])])
        out = generate.index_sources(k, "")
        self.assertTrue(row(out, "S-0001").endswith(
            "| `one2001` | abstract | [C-0001](claims/C-0001.md), [C-0002](claims/C-0002.md) |"), row(out, "S-0001"))
        self.assertTrue(row(out, "S-0002").endswith("| `two2002` | not read | none |"), row(out, "S-0002"))

    def test_every_question_is_listed_settled_or_not_with_what_answered_it(self):
        k = kinds(question=[rec("Q-0001", "questions", status="answered", needs=["data"], answered_by=["I-0001", "C-0009"]),
                            rec("Q-0002", "questions", status="open", needs=["author"], answered_by=[])],
                  iteration=[rec("I-0001", "iterations")])
        out = generate.index_questions(k, "../")
        # An identifier that is a record here is a link; one that is not stays as it was written.
        self.assertTrue(row(out, "Q-0001").endswith("| answered | data | [I-0001](../iterations/I-0001.md), C-0009 |"),
                        row(out, "Q-0001"))
        self.assertTrue(row(out, "Q-0002").endswith("| open | author |  |"), row(out, "Q-0002"))

    def test_a_superseded_decision_stays_listed_and_points_to_the_one_that_replaced_it(self):
        k = kinds(decision=[rec("D-0001", "decisions", date="2026-01-01", status="superseded", formulation="changed",
                                superseded_by="D-0002"),
                            rec("D-0002", "decisions", date="2026-02-01", status="accepted", formulation="unchanged")])
        out = generate.index_decisions(k, "")
        self.assertTrue(row(out, "D-0001").endswith(
            "| 2026-01-01 | superseded | changed | [D-0002](decisions/D-0002.md) |"), row(out, "D-0001"))
        self.assertTrue(row(out, "D-0002").endswith("| 2026-02-01 | accepted | unchanged |  |"), row(out, "D-0002"))

    def test_an_iteration_is_listed_with_its_question_and_once_closed_the_first_sentence_of_its_decision(self):
        k = kinds(question=[rec("Q-0001", "questions", title="Is it so?")],
                  iteration=[rec("I-0001", "iterations", "## Decision\n\nIt is so. Then more.\n", question="Q-0001",
                                 version="0.1", status="closed", opened="2026-01-01", closed="2026-01-02"),
                             rec("I-0002", "iterations", "## Decision\n\nNot yet.\n", question="Q-0001",
                                 version="0.2", status="running", opened="2026-01-03", closed="")])
        out = generate.index_iterations(k, "")
        self.assertEqual(row(out, "I-0001"), "| [I-0001](iterations/I-0001.md) | [Q-0001](questions/Q-0001.md) Is it so? "
                                             "| 0.1 | closed | 2026-01-01 | 2026-01-02 | It is so. |")
        self.assertTrue(row(out, "I-0002").endswith("| 0.2 | running | 2026-01-03 |  |  |"), row(out, "I-0002"))

    def test_every_task_is_listed_open_or_closed(self):
        k = kinds(task=[rec("T-0001", "tasks", sort="work", status="done", needs=["data"]),
                        rec("T-0002", "tasks", sort="decide", status="open", needs=["author", "person"])])
        out = generate.index_tasks(k, "")
        self.assertTrue(row(out, "T-0001").endswith("| work | done | data |"), row(out, "T-0001"))
        self.assertTrue(row(out, "T-0002").endswith("| decide | open | author, person |"), row(out, "T-0002"))

    def test_a_kind_with_no_record_says_so_in_a_row_of_the_right_width(self):
        for name, index in generate.INDEXES.items():
            lines = index(kinds(), "").split("\n")
            self.assertEqual(len(lines), 3, name)
            self.assertEqual(lines[2].count("|"), lines[0].count("|"), name)
            self.assertIn("recorded yet", lines[2], name)

    def test_a_bar_in_a_title_does_not_break_the_table(self):
        out = generate.index_tasks(kinds(task=[rec("T-0001", "tasks", title="This | that", sort="work", status="open")]), "")
        self.assertIn("This \\| that", row(out, "T-0001"))


class TheReadmeAsItStands(unittest.TestCase):
    def test_every_record_is_linked_from_the_readme(self):
        k = generate._by_kind()
        text = generate.readme(k)
        missing = [r["id"] for recs in k.values() for r in recs if "](%s)" % r["path"] not in text]
        self.assertEqual(missing, [], "records that the README does not link to")

    def test_every_section_of_the_readme_is_in_its_list_of_sections(self):
        text = generate.readme(generate._by_kind())
        headings = re.findall(r"^## +(.+?)[ \t]*$", text, re.M)
        for heading in headings:
            self.assertIn("- [%s](#%s)" % (heading, generate.anchor(heading)), text, heading)


if __name__ == "__main__":
    unittest.main()
