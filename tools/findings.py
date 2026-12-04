#!/usr/bin/env python3
"""The project's findings as one JSON document, for the clickbytes index. Standard library only.

    python tools/findings.py              print the findings as JSON
    python tools/findings.py --out FILE   write them to FILE

The index (github.com/clickbytes/clickbytes) runs this command on a fresh clone of each project and compiles
its README from what every project prints. Nothing is written into the repository, so nothing here can drift
from the records: like every view of the project, the findings are computed from them.

The shape is the contract between a project and the index, `clickbytes-findings/1`. A change that removes or
renames a key takes a new number; a key may be added under the same one.

Nothing here judges. A claim's interest is not computed here: the index ranks, and this reports what the
records say, in their words.
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import records as R  # noqa: E402
import generate as G  # noqa: E402

SCHEMA = "clickbytes-findings/1"
KEYS = ["schema", "title", "repository", "version", "state", "released", "hypothesis", "counts",
        "claims", "overturned", "last_iteration", "open_questions", "road", "clues"]
STATEMENT_LIMIT = 400
NOT_WRITTEN = "The statement of the hypothesis is not written yet."

# A key may be added under the same schema number, and `road`, `clues`, and `step`, `shown`, `sources`,
# `cites` and `dois` on a claim, were added so that one project's findings can be set beside another's. Two
# things are needed for that and were missing: where a claim stands on the road of this project, and
# which published work it rests on. A digital object identifier is the only name of a work that two
# projects are likely to spell the same way, so it is what they can be joined on.


def dois():
    """What work each key of `references.bib` names, where the entry gives an identifier."""
    text = R.read_text(R.path("references.bib"))
    out = {}
    for entry in re.finditer(r"@\w+\{\s*([^,\s]+)\s*,(.*?)\n\}", text, re.S):
        found = re.search(r"\bdoi\s*=\s*[{\"]\s*(.*?)\s*[}\"]", entry.group(2), re.I | re.S)
        if found:
            out[entry.group(1)] = " ".join(found.group(1).split())
    return out


def title():
    """The project's name: the heading of the README template, which `init.py` names."""
    for line in R.read_text(R.path("tools", "readme-template.md")).split("\n"):
        if line.startswith("# "):
            return line[2:].strip()
    return ""


def hypothesis():
    text = G.statement_block()
    return None if text == NOT_WRITTEN else G._plain(text, 1200)


def claim(c, bibkey_of=None, doi_of=None):
    f = c["fields"]
    cited = R.aslist(c, "sources")
    keys = [bibkey_of[s] for s in cited if (bibkey_of or {}).get(s)]
    return {
        "id": c["id"],
        "path": c["path"],
        "title": G._plain(f.get("title", "")),
        "type": f.get("type", ""),
        "status": f.get("status", ""),
        "novelty": f.get("novelty", ""),
        "statement_check": f.get("statement_check", ""),
        "introduced": f.get("introduced", ""),
        "statement": G._plain(R.section(c["body"], "Statement"), STATEMENT_LIMIT),
        # Where it stands on the road of this project, and nothing where it stands nowhere (D-0004).
        "step": f.get("step") or None,
        "shown": f.get("shown") or None,
        "sources": cited,
        "cites": keys,
        "dois": [doi_of[k] for k in keys if (doi_of or {}).get(k)],
    }


def clue(c, bibkey_of, doi_of):
    """A clue as the records state it (D-0006): its place on the road, its two grades and what was supplied.

    The grades are the project's own, copied and not computed. Nothing here ranks or judges a clue.
    """
    f = c["fields"]
    cited = R.aslist(c, "sources")
    keys = [bibkey_of[s] for s in cited if bibkey_of.get(s)]
    return {
        "id": c["id"],
        "path": c["path"],
        "title": G._plain(f.get("title", "")),
        "status": f.get("status", ""),
        "step": f.get("step", ""),
        "shown": f.get("shown", ""),
        "certainty": f.get("certainty", ""),
        "discriminates": f.get("discriminates", ""),
        "strength": f.get("strength", ""),
        "introduced": f.get("introduced", ""),
        "observed": G._plain(R.section(c["body"], "What was observed"), STATEMENT_LIMIT),
        "standard_explanation": G._plain(R.section(c["body"], "The standard explanation"), STATEMENT_LIMIT),
        "sources": cited,
        "cites": keys,
        "dois": [doi_of[k] for k in keys if doi_of.get(k)],
    }


def road(k):
    """How far each step of the road is shown, by the claims placed on it (D-0004).

    A claim that was refuted or withdrawn places nothing, which is how the generated table of the
    road reads it too; the step is then reported with no mark, not left out.
    """
    placed = [c for c in k["claim"]
              if c["fields"].get("step") and c["fields"].get("status") not in ("refuted", "withdrawn")]
    marks = [name for name, _ in R.MARKS]
    out = []
    for name, gloss in R.STEPS:
        here = [c for c in placed if c["fields"]["step"] == name]
        shown = sorted({c["fields"]["shown"] for c in here}, key=marks.index)
        out.append({
            "step": name,
            "means": gloss,
            "shown": shown,
            "claims": sorted(c["id"] for c in here),
        })
    return {"steps": out, "marks": [{"mark": name, "means": gloss} for name, gloss in R.MARKS]}


def last_iteration(k):
    closed = sorted([i for i in k["iteration"] if i["fields"].get("status") == "closed"],
                    key=lambda i: (i["fields"].get("closed", ""), i["id"]))
    if not closed:
        return None
    i = closed[-1]
    f = i["fields"]
    return {
        "id": i["id"],
        "path": i["path"],
        "title": G._plain(f.get("title", "")),
        "question": f.get("question", ""),
        "closed": f.get("closed", ""),
        "decision": G.first_sentence(R.section(i["body"], "Decision")),
        "direction": G.direction_of(f.get("version", "")) or None,
    }


def counts(k):
    by_status = dict.fromkeys(R.KINDS["claim"]["enums"]["status"], 0)
    for c in k["claim"]:
        s = c["fields"].get("status", "")
        by_status[s] = by_status.get(s, 0) + 1
    return {
        "claims": by_status,
        "questions_open": len([q for q in k["question"] if q["fields"].get("status") in ("proposed", "open")]),
        "questions": len(k["question"]),
        "decisions_in_force": len([d for d in k["decision"] if d["fields"].get("status") == "accepted"]),
        "iterations_closed": len([i for i in k["iteration"] if i["fields"].get("status") == "closed"]),
        "sources": len(k["source"]),
        "changes": G.directions(),
    }


def collect():
    k = G._by_kind()
    done = R.released()
    bibkey_of = {s["id"]: s["fields"].get("bibkey", "") for s in k["source"] if s["fields"]}
    doi_of = dois()
    return {
        "schema": SCHEMA,
        "title": title(),
        "repository": R.repo_url(),
        "version": R.version(),
        "state": R.state(),
        "released": {"version": done[0][0], "date": done[0][1]} if done else None,
        "hypothesis": hypothesis(),
        "counts": counts(k),
        "claims": [claim(c, bibkey_of, doi_of) for c in k["claim"]],
        "road": road(k),
        "clues": [clue(c, bibkey_of, doi_of) for c in k["clue"]],
        "overturned": [c["id"] for c in k["claim"] if c["fields"].get("status") in ("refuted", "withdrawn")],
        "last_iteration": last_iteration(k),
        "open_questions": [{"id": q["id"], "title": G._plain(q["fields"].get("title", "")),
                            "needs": R.aslist(q, "needs")}
                           for q in k["question"] if q["fields"].get("status") in ("proposed", "open")],
    }


def render():
    return json.dumps(collect(), indent=2, ensure_ascii=False) + "\n"


def main(argv):
    if argv == []:
        # Bytes, not text: a console on Windows may not encode every character a record holds.
        sys.stdout.buffer.write(render().encode("utf-8"))
        return 0
    if len(argv) == 2 and argv[0] == "--out":
        R.write_text(argv[1], render())
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
