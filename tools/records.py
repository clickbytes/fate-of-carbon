"""Records: Markdown files with a small frontmatter block. Standard library only.

A record is one file, `<folder>/<ID>.md`: `key: value` lines between two `---`
fences, lists written inline as `[a, b]`, then `## ` sections. That subset is all
the framework uses, so the tooling needs no YAML library.

This module is the one place that knows the kinds, their fields and their
sections. The validator, the generators and the command line all read it here:
two parsers of one fact is a defect, not a convenience.
"""

import io
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# What a question or a task needs before it can move. `data` is the only value
# that means the project can do it unaided.
NEEDS = ["data", "access", "laboratory", "field", "author", "person"]

# Which way a change cut for the hypothesis. Every changelog entry carries one.
DIRECTIONS = ["for", "against", "neutral"]

# How far a source was read. A claim may be compared only with a source read
# at least as an extract.
READ_ENOUGH = ["fulltext", "abstract", "extract"]

# The road that carbon is followed along, in the order of the decision D-0004, and the marks that say how
# far a step is shown. A claim that shows a step carries both in its fields `step` and `shown`; a claim that
# shows none carries neither. The glosses are a short form of the decision, which governs.
STEPS = [
    ("atom", "the atom itself: what carbon can bond to, counted by formula"),
    ("one-carbon", "a compound of a single carbon atom forms, other than carbon dioxide and carbonate"),
    ("small-compounds", "carbon is joined to carbon, or to nitrogen, in a small compound: an amino acid, a sugar, a base, a fatty acid, a nucleotide"),
    ("chains", "small compounds are joined in a row, giving off water: a peptide, a strand of nucleotides"),
    ("bodies", "compounds gather, with no bond made between them, into a body with an inside: a vesicle, a droplet, a particle"),
    ("keeping", "a body, a material or a set of reactions keeps a form or a function while its material is replaced, or builds it again after a loss, and is not copied"),
    ("copied", "an entity is made again from other material because one like it was there"),
    ("variation", "copies differ, the differences are copied, and which kinds persist depends on them"),
    ("lineage", "a body keeps itself and is copied with variation, generation after generation"),
]
MARKS = [
    ("earth", "found on the Earth, and by its source formed there without living things"),
    ("space", "found in material from beyond the Earth"),
    ("laboratory", "made in a laboratory where, by what was read of the source, nothing made by a living thing was supplied"),
    ("with-life", "shown only with something that a living thing made"),
    ("calculation", "holds by arithmetic or in a model; no process was observed"),
    ("not-shown", "its source says that it has not been done"),
]

KINDS = {
    "claim": {
        "folder": "claims",
        "prefix": "C",
        "required": ["id", "kind", "title", "type", "status", "novelty",
                     "statement_check", "introduced", "sources", "assumes", "evidence"],
        "lists": ["sources", "assumes", "evidence"],
        "enums": {
            "type": ["assumption", "observation", "computation", "theorem", "conjecture"],
            "status": ["assumed", "reported", "checked", "reproduced", "computed",
                       "derived", "open", "refuted", "withdrawn"],
            "novelty": ["known", "reformulation", "new", "unknown"],
            "statement_check": ["found", "found in part", "differs", "not found", "not compared"],
            # Optional, and both or neither (D-0004).
            "step": [name for name, _ in STEPS],
            "shown": [name for name, _ in MARKS],
        },
        "sections": ["Statement", "Evidence", "Alternative explanation",
                     "What would end it", "Against the source"],
        "nonempty": ["Statement", "What would end it"],
    },
    "question": {
        "folder": "questions",
        "prefix": "Q",
        "required": ["id", "kind", "title", "status", "needs", "blocks",
                     "blocked_by", "answered_by", "introduced"],
        "lists": ["needs", "blocks", "blocked_by", "answered_by"],
        "enums": {"status": ["proposed", "open", "answered", "closed"]},
        "sections": ["The question", "What would close it", "Where it stands"],
        "nonempty": ["The question", "What would close it"],
    },
    "decision": {
        "folder": "decisions",
        "prefix": "D",
        "required": ["id", "kind", "title", "status", "date", "introduced", "supersedes"],
        "lists": ["supersedes"],
        # `formulation` is optional: a decision that reformulates the hypothesis says `changed`, and the
        # index of versions shows it. A decision that says nothing is read as `unchanged`.
        "enums": {"status": ["accepted", "superseded"], "formulation": ["changed", "unchanged"]},
        "sections": ["Context", "Decision", "Consequence", "Reversal condition"],
        "nonempty": ["Context", "Decision"],
    },
    "task": {
        "folder": "tasks",
        "prefix": "T",
        "required": ["id", "kind", "title", "status", "sort", "needs", "raised"],
        "lists": ["needs"],
        "enums": {
            "status": ["open", "done", "dropped", "superseded"],
            "sort": ["work", "decide", "blocked"],
        },
        "sections": ["The item", "Where it stands"],
        "nonempty": ["The item"],
    },
    "source": {
        "folder": "sources",
        "prefix": "S",
        "required": ["id", "kind", "title", "bibkey", "reading_level", "accessed"],
        "lists": [],
        "enums": {"reading_level": ["fulltext", "abstract", "extract", "secondary", "not read"]},
        "sections": ["What it is", "What was taken from it", "Limits"],
        "nonempty": ["What it is"],
    },
    "iteration": {
        "folder": "iterations",
        "prefix": "I",
        "required": ["id", "kind", "title", "status", "question", "version", "opened", "closed"],
        "lists": [],
        "enums": {"status": ["planned", "running", "closed", "abandoned"]},
        "sections": ["Question", "Prediction, written before the result", "Method",
                     "Result", "Decision", "What it opens"],
        "nonempty": ["Question", "Prediction, written before the result", "Method"],
    },
    # A clue (D-0006): an observation that fits a step of the road being taken with no living thing making it,
    # and that also has a standard explanation. It is graded on the two axes of the parent project, which are
    # kept under their names there so that the two registers can be set side by side, and it is never evidence.
    # The span of time and the exposure of the place are a section and not a field, since what *still* covers
    # (Q-0015) is the author's to decide and a field would decide it.
    "clue": {
        "folder": "clues",
        "prefix": "L",
        "required": ["id", "kind", "title", "status", "step", "shown", "certainty", "discriminates",
                     "strength", "sources", "introduced"],
        "lists": ["sources"],
        "enums": {
            "status": ["recorded", "short-listed", "withdrawn"],
            "step": [name for name, _ in STEPS],
            "shown": [name for name, _ in MARKS],
            # How certain the observation is: A reproduced or measured and not in dispute, B reported once or
            # in part, C disputed or an inference of ours.
            "certainty": ["A", "B", "C"],
            # Whether the two views predict differently: 0 equally, 1 in a way that is not yet measured, 2 in a
            # way a stated measurement could tell apart.
            "discriminates": ["0", "1", "2"],
            # What was supplied to the measured step: S1 parts of living things, S2 debris of the biosphere,
            # S3 matter that was never alive.
            "strength": ["S1", "S2", "S3"],
        },
        "sections": ["What was observed", "The standard explanation", "What was supplied, and how it was made",
                     "The span and the exposure", "What would raise it"],
        "nonempty": ["What was observed", "The standard explanation", "What would raise it"],
    },
}

# What each grade of a clue means, as the parent project defines them, read by the blind sheet (tools/grader.py) and
# by nothing else: a reader grades from these words, never from the record's own grade.
GRADE_MEANINGS = {
    "certainty": [
        ("A", "reproduced or measured, and not in dispute among those who have measured it"),
        ("B", "reported once, or reported in part, or measured without a control"),
        ("C", "disputed, or an inference of the record's own and not a measurement"),
    ],
    "discriminates": [
        ("0", "the two views predict it alike"),
        ("1", "the two views may predict it differently, in a way no measurement yet tests"),
        ("2", "the two views predict it differently, and a stated measurement could tell them apart"),
    ],
    "strength": [
        ("S1", "parts of living things were supplied to the measured step"),
        ("S2", "debris of the biosphere was supplied to the measured step"),
        ("S3", "matter that was never alive was supplied to the measured step"),
    ],
}

PREFIX_KIND = {spec["prefix"]: kind for kind, spec in KINDS.items()}
ID_RE = re.compile(r"\b([%s])-(\d{4})\b" % "".join(sorted(PREFIX_KIND)))
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
MINOR_RE = re.compile(r"^\d+\.\d+$")          # an iteration's version: 0.Y
BRANCH_RE = re.compile(r"^version/(\d+\.\d+)$")  # the branch of one iteration and one version
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

LEDGER = "IDS.txt"
GENERATED_NOTE = "<!-- Generated by `python build.py` from the records. Do not edit by hand. -->"


def read_text(path):
    with io.open(path, encoding="utf-8") as f:
        return f.read()


def write_text(path, text):
    folder = os.path.dirname(path)
    if folder and not os.path.isdir(folder):
        os.makedirs(folder)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def path(*parts):
    return os.path.join(ROOT, *parts)


def parse(text):
    """Return (fields, body); fields is None when there is no frontmatter."""
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 3)
    if end < 0:
        return None, text
    fields = {}
    for line in text[4:end].split("\n"):
        m = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if not m:
            continue
        key, raw = m.group(1), m.group(2).strip()
        if raw.startswith("[") and raw.endswith("]"):
            fields[key] = [x.strip().strip('"') for x in raw[1:-1].split(",") if x.strip()]
        else:
            fields[key] = raw.strip('"')
    return fields, text[end + 5:]


def section(body, name):
    """The text under a `## name` heading, with comments removed, or None."""
    m = re.search(r"^## %s[ \t]*\n(.*?)(?=^## |\Z)" % re.escape(name), body, re.S | re.M)
    if not m:
        return None
    return re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S).strip()


def one_line(text, limit=0):
    text = " ".join((text or "").split())
    if limit and len(text) > limit:
        text = text[:limit - 1].rstrip() + "…"
    return text


def files(kind):
    """Relative paths of the record files of a kind, sorted."""
    folder = KINDS[kind]["folder"]
    d = path(folder)
    if not os.path.isdir(d):
        return []
    return ["%s/%s" % (folder, n) for n in sorted(os.listdir(d))
            if n.endswith(".md") and n != "README.md"]


def load(kind):
    """Records of a kind as dicts: path, id, kind, fields, body."""
    out = []
    for rel in files(kind):
        fields, body = parse(read_text(path(rel)))
        out.append({"path": rel, "id": os.path.basename(rel)[:-3], "kind": kind,
                    "fields": fields, "body": body})
    return out


def load_all():
    """Every record that parses, by id."""
    out = {}
    for kind in KINDS:
        for rec in load(kind):
            if rec["fields"] is not None:
                out[rec["id"]] = rec
    return out


def aslist(rec, key):
    value = rec["fields"].get(key, [])
    return value if isinstance(value, list) else ([value] if value else [])


def version():
    m = re.search(r'^version\s*=\s*"([^"]+)"', read_text(path("pyproject.toml")), re.M)
    return m.group(1) if m else ""


def vkey(v):
    return tuple(int(x) for x in v.split("."))


def minor_of(v):
    """0.Y.Z -> 0.Y"""
    return ".".join(v.split(".")[:2])


def state(v=None, log=None):
    """'released' when the changelog has a section for the version, otherwise 'in progress'. Computed from files."""
    v = v or version()
    log = changelog() if log is None else log
    return "released" if any(h.split(" ")[0] == v for h, _ in log) else "in progress"


def released(log=None):
    """[(version, date, entries)] of the released sections, newest first."""
    out = []
    for heading, entries in (changelog() if log is None else log):
        m = re.match(r"^(\d+\.\d+\.\d+) \((\d{4}-\d{2}-\d{2})\)$", heading)
        if m:
            out.append((m.group(1), m.group(2), entries))
    return out


def repo_url():
    m = re.search(r'^repository-code:\s*"?([^"\s]+)"?', read_text(path("CITATION.cff")), re.M)
    return m.group(1).rstrip("/") if m else ""


def branch():
    """The branch this checkout stands for, or '' when it is not known.

    RESEARCH_BRANCH wins, even when empty: tests set it. In CI the pull request's head, then the pushed ref;
    elsewhere git. A detached head is not a branch."""
    if "RESEARCH_BRANCH" in os.environ:
        return os.environ["RESEARCH_BRANCH"].strip()
    for name in ("GITHUB_HEAD_REF", "GITHUB_REF_NAME"):
        if os.environ.get(name):
            return os.environ[name].strip()
    try:
        r = subprocess.run(["git", "branch", "--show-current"], cwd=ROOT, capture_output=True, text=True)
    except OSError:
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def bibkeys():
    return re.findall(r"^@\w+\{\s*([^,\s]+)\s*,", read_text(path("references.bib")), re.M)


def ledger():
    p = path(LEDGER)
    if not os.path.isfile(p):
        return []
    return [line.strip() for line in read_text(p).split("\n")
            if line.strip() and not line.startswith("#")]


def changelog():
    """The changelog as [(heading, [entry, ...])], in the order written."""
    out = []
    for line in read_text(path("CHANGELOG.md")).split("\n"):
        if line.startswith("## "):
            out.append((line[3:].strip(), []))
        elif line.startswith("- ") and out:
            out[-1][1].append(line[2:].strip())
        elif line.startswith("  ") and out and out[-1][1] and line.strip():
            out[-1][1][-1] += " " + line.strip()
    return out


def next_id(kind):
    prefix = KINDS[kind]["prefix"]
    used = [int(i[2:]) for i in ledger() if i.startswith(prefix + "-")]
    used += [int(os.path.basename(f)[2:6]) for f in files(kind)
             if re.match(r"^%s-\d{4}\.md$" % prefix, os.path.basename(f))]
    return "%s-%04d" % (prefix, max(used + [0]) + 1)
