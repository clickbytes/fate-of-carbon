"""A blind sheet for a second reader of the clues (D-0006). Standard library only.

A clue is graded by its author: how certain its observation is, whether the two views predict it differently, what
was supplied, and where on the road it stands. A second reader grades it again from the sources it names and from
nothing else. `sheet()` is built from the fields a reader may see, so a record's own grades cannot reach it; the test
changes the grades and checks that the sheet does not move. `key()` writes the author's grading, to be read only after
the sheet has come back, and `agreement()` reports how often the two agree, with the number of placings it compared.

    python research.py grader              writes external/grading/clue-sheet.md (blind)
    python research.py grader --key        writes external/grading/clue-key.md (the author's, read after the return)
    python research.py grader --agree FILE  compares the returned sheet FILE with the key and prints the agreement

external/ is not committed, so neither file is published with the repository.
"""
import os
import re

import records as R

SHEET = "clue-sheet.md"
KEY = "clue-key.md"
SECTIONS = ["What was observed", "The standard explanation", "What was supplied, and how it was made",
            "The span and the exposure", "What would raise it"]
# The placings a reader gives, with the label each carries on the sheet. The label is what `agreement()` reads back.
GRADED = [
    ("certainty", "Certainty", "A, B or C"),
    ("discriminates", "Discriminates", "0, 1 or 2"),
    ("strength", "Strength", "S1, S2 or S3"),
    ("step", "Step", "one of the steps"),
    ("shown", "Shown", "one of the marks"),
]


def out_dir():
    return R.path("external", "grading")


def _sources(by_id, clue):
    out = []
    for sid in R.aslist(clue, "sources"):
        s = by_id.get(sid)
        if s is None:
            out.append("- `%s`: no record of it is held; nothing can be read from it" % sid)
        else:
            out.append("- `%s`: %s, read as **%s**" % (sid, R.one_line(s["fields"].get("title", "")),
                                                    s["fields"].get("reading_level", "not recorded")))
    return out or ["- none: **the clue names no source.**"]


def sheet(clues, sources):
    """The blind sheet. It reads only the title, the sections, the sources and their reading level of each clue."""
    by_id = {s["id"]: s for s in sources}
    out = ["# A second reading of the clues", "",
           "You are asked to read %d clue%s that the author of this project graded, and to grade %s again without seeing "
           "the grades. Judge **only from the sources named under each clue**. Where a source does not say what the clue "
           "needs, write that down: *not stated in the source* is a good answer and is more useful than a guess."
           % (len(clues), "" if len(clues) == 1 else "s", "it" if len(clues) == 1 else "them"), "",
           "## What the grades mean", ""]
    for name, _label, _allowed in GRADED[:3]:
        out.append("**%s**" % name)
        out += ["- **%s** %s" % (code, words) for code, words in R.GRADE_MEANINGS[name]]
        out.append("")
    out += ["**The steps of the road** (D-0004)", ""]
    out += ["- **%s** %s" % (name, gloss) for name, gloss in R.STEPS]
    out += ["", "**The marks of a step** (D-0004)", ""]
    out += ["- **%s** %s" % (name, gloss) for name, gloss in R.MARKS]
    out += ["", "## The clues", ""]
    if not clues:
        out += ["No clue is recorded yet.", ""]
    for c in sorted(clues, key=lambda r: r["id"]):
        out += ["## %s: %s" % (c["id"], R.one_line(c["fields"].get("title", ""))), ""]
        for name in SECTIONS:
            out += ["### %s" % name, "", R.section(c["body"], name) or "not written", ""]
        out += ["### Sources named", ""] + _sources(by_id, c) + [""]
        out += ["- **Certainty (A, B or C):** ____",
                "- **Discriminates (0, 1 or 2):** ____",
                "- **Strength (S1, S2 or S3):** ____",
                "- **Step (one of the steps):** ____",
                "- **Shown (one of the marks):** ____",
                "- **What the sources do not say that the clue needs:** ____", ""]
    return "\n".join(out).rstrip() + "\n"


def key(clues):
    """The author's grading, beside the same ids. To be read only after the sheet has come back."""
    out = ["# The author's grading of the clues (do not show before the sheet is back)", "",
           "| Id | Title | Certainty | Discriminates | Strength | Step | Shown |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for c in sorted(clues, key=lambda r: r["id"]):
        f = c["fields"]
        out.append("| %s | %s | %s | %s | %s | %s | %s |" % (
            c["id"], R.one_line(f.get("title", "")), f.get("certainty", ""), f.get("discriminates", ""),
            f.get("strength", ""), f.get("step", ""), f.get("shown", "")))
    return "\n".join(out) + "\n"


def _returned(text, clue_id):
    """The lines of one clue's section in a returned sheet, or None when the sheet has no such clue."""
    m = re.search(r"^## %s:.*?$(.*?)(?=^## |\Z)" % re.escape(clue_id), text, re.S | re.M)
    return m.group(1) if m else None


def _answer(section, label):
    m = re.search(r"^- \*\*%s \([^)]*\):\*\* ?(.*)$" % re.escape(label), section, re.M)
    if not m:
        return None
    answer = m.group(1).strip()
    return None if answer in ("", "____") else answer


def agreement(text, clues):
    """How often a returned sheet and the author's grading agree, per placing and in all.

    A placing the returned sheet leaves blank, or a clue it does not contain, is counted as not compared and is not
    counted as a disagreement; the number compared is always reported beside the agreement."""
    per = {name: [0, 0] for name, _, _ in GRADED}
    for c in clues:
        section = _returned(text, c["id"])
        for name, label, _ in GRADED:
            if section is None:
                continue
            answer = _answer(section, label)
            if answer is None:
                continue
            per[name][1] += 1
            if answer.strip("*` ").lower() == str(c["fields"].get(name, "")).lower():
                per[name][0] += 1
    compared = sum(n for _, n in per.values())
    agreed = sum(a for a, _ in per.values())
    return {"per": per, "compared": compared, "agreed": agreed,
            "share": (agreed / compared) if compared else None}


def report(result):
    lines = []
    for name, (agreed, compared) in result["per"].items():
        share = ("%d of %d, %d%%" % (agreed, compared, round(100 * agreed / compared))) if compared else "not compared"
        lines.append("%-14s %s" % (name, share))
    if result["compared"]:
        lines.append("all placings  %d of %d, %d%%" % (result["agreed"], result["compared"],
                                                      round(100 * result["share"])))
    else:
        lines.append("all placings  not compared: the returned sheet answers none of the placings")
    return "\n".join(lines)
