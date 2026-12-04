# Fate of Carbon

This is a research compendium, and this page is its index. What the project knows is held in records, one file each: claims with their evidence and status, questions with what would close them, decisions, iterations, sources with how far each was read, and outstanding work. Evidence is append-only; a claim changes status and is never reworded to earn one; a wrong claim stays, marked as refuted. Every statement below the title is either a fixed description of this form or computed from those records.

Every record is listed on this page, kind by kind. Every file is named on it, in [the map of the repository](#the-map-of-the-repository), or in the README of its folder, to which the map links. The validator refuses a file that no README names, by [a decision](decisions/D-0005.md) of the author's.

<!-- contents -->

## What the project proposes

<!-- statement -->

The full formulation, with what is assumed and what would refute it, and the order in which the open questions are to be taken, is in [`HYPOTHESIS.md`](HYPOTHESIS.md).

## Where to start

| To | Read |
| --- | --- |
| know what is proposed, and how far it is shown | [`HYPOTHESIS.md`](HYPOTHESIS.md), then the paper, [`build/paper.md`](build/paper.md) |
| review the work, or take it up where it stopped | [`build/BRIEF.md`](build/BRIEF.md), then `python research.py work`, then [`AGENTS.md`](AGENTS.md) |
| see what one record rests on | `python research.py context ID` |
| reproduce a number | the [analysis guide](analysis/README.md) |
| change anything | [`AGENTS.md`](AGENTS.md), then the procedure for that change, among [the tools and the rules](#the-tools-and-the-rules) |
| know why the rules are as they are | [`docs/FRAMEWORK.md`](docs/FRAMEWORK.md) |
| find a file | [the map of the repository](#the-map-of-the-repository) |

## The road, step by step

A claim that shows a step of the road carries the step and a mark of how far the step is shown. [A decision](decisions/D-0004.md) defines both. The tables are computed from those two fields: the steps, the marks, and the claims that stand at each. A step shown in a laboratory is not thereby one that goes on anywhere, and steps shown apart are not thereby a chain.

<!-- table: road -->

## State

<!-- state -->

## What is happening now

<!-- now -->

## The iterations

Each takes one question from a prediction, written before the result, to a decision. Each closed one is one version.

<!-- index: iterations -->

## The questions

Every question, settled or not. What would close each open one is in [`OPEN_QUESTIONS.md`](OPEN_QUESTIONS.md), and the order in which they are to be taken is in [`HYPOTHESIS.md`](HYPOTHESIS.md).

<!-- index: questions -->

## The decisions

Definitions, criteria, rules of this repository, and every reformulation of the hypothesis. A decision is never edited: a later one supersedes it.

<!-- index: decisions -->

## What has been overturned

<!-- overturned -->

## What stands

Each claim that stands, with the start of its statement. Every claim, with its type, its status, its novelty and how its statement compares with its source, is in [`claims/README.md`](claims/README.md).

<!-- standing -->

## The sources

Every publication and dataset recorded, how far it was read, and the claims that cite it. An abstract supports its own words and nothing more. The entries are in [`references.bib`](references.bib).

<!-- index: sources -->

## The clues

Every clue recorded: an observation that fits a step of the road being taken with no living thing making it, and that also has a standard explanation. A clue is not evidence and cannot support the hypothesis; it says what there is to be explained. Each carries the two grades of the parent project and what was supplied to the measured step, as [a decision](decisions/D-0006.md) sets out.

<!-- index: clues -->

## The tasks

Everything owed, open or closed. The open tasks, by who can move them, are in [`TODO.md`](TODO.md).

<!-- index: tasks -->

## What is open, and who has to move it

<!-- open -->

## Recent versions

<!-- versions -->

## The map of the repository

Every file and folder, by what it is for. A file marked *generated* is written by `python build.py` from the records, is never edited by hand, and is compared by the validator with what its sources give. Where a folder has a README of its own, that README names each of its files.

### What the project says

| Path | What it holds |
| --- | --- |
| [`HYPOTHESIS.md`](HYPOTHESIS.md) | the hypothesis: its statement, what it assumes, what would end a part of it, and the queue of open questions in the order they are to be taken |
| [`README.md`](README.md) | generated from `tools/readme-template.md`: this page |
| [`build/BRIEF.md`](build/BRIEF.md) | generated: the state on one page, leading with what was overturned, for a reviewer or an agent that starts cold |
| [`build/paper.md`](build/paper.md) | generated: the paper, the sections of `manuscript/` in order, with their tables filled from the records |
| [`manuscript/`](manuscript/) | the sections of the paper: `manuscript/00-front.md`, the title and the abstract; `manuscript/01-hypothesis.md`, the hypothesis and the road; `manuscript/02-evidence.md`, the claims; `manuscript/03-open.md`, the open questions. `manuscript/ORDER.txt` gives their order, and a section it does not list reaches no reader |
| [`CHANGELOG.md`](CHANGELOG.md) | what changed for a reader, version by version, and which way each change cut |
| [`VERSIONS.md`](VERSIONS.md) | generated: every released version, with its iteration, its question and its decision |
| [`OPEN_QUESTIONS.md`](OPEN_QUESTIONS.md) | generated: the open questions with what would close each, and the settled ones |
| [`TODO.md`](TODO.md) | generated: the open tasks, by who can move them |

### The records

One file per record, named by its identifier. A record is never deleted and an identifier is never given twice.

| Folder | One file holds | Listed in |
| --- | --- | --- |
| [`claims/`](claims/README.md) | one statement, its evidence, the competing reading, what would end it | [`claims/README.md`](claims/README.md), generated, and [what stands](#what-stands) |
| [`questions/`](questions/README.md) | a fork in the thinking, and what would close it | [the questions](#the-questions) |
| [`decisions/`](decisions/README.md) | a definition, a criterion, a rule of this repository, or a reformulation of the hypothesis | [the decisions](#the-decisions) |
| [`iterations/`](iterations/README.md) | one question taken from a prediction to a decision | [the iterations](#the-iterations) |
| [`sources/`](sources/README.md) | one publication or dataset, and how far it was read | [the sources](#the-sources) |
| [`clues/`](clues/README.md) | one observation that fits a step of the road with no living thing making it, graded, and never evidence | [the clues](#the-clues) |
| [`tasks/`](tasks/README.md) | one thing owed, and what it needs | [the tasks](#the-tasks) |
| [`proofs/`](proofs/README.md) | the written proof of a derived claim, or the counterexample that refutes one | the claim that names it |
| [`reviews/`](reviews/README.md) | outside reviews and audits, kept whole, and whether each was acted on | its README |
| [`IDS.txt`](IDS.txt) | the ledger: every identifier given, so that none is given twice | |
| [`references.bib`](references.bib) | the bibliography: a source record names its entry by its key | [the sources](#the-sources) |
| [`templates/`](templates/) | the form of each kind of record, which `python research.py new` fills: `templates/claim.md`, `templates/question.md`, `templates/decision.md`, `templates/iteration.md`, `templates/source.md`, `templates/task.md`, `templates/clue.md` | |

### Data and analysis

| Path | What it holds |
| --- | --- |
| [`data/`](data/README.md) | the working tables read out of each source, one folder per source with a README that says where they came from; `data/inputs.tsv` lists the inputs that are not committed, with their sizes and checksums |
| `external/` | not committed, and left out by git: the inputs that `python analysis/fetch_inputs.py` fetches and checks against `data/inputs.tsv` |
| [`analysis/`](analysis/README.md) | the scripts that compute every number, and under `analysis/results/` the tables they write. Its README is the guide: each calculation with its claim, its inputs, its command and what a run verifies, and each file that the scripts write |
| [`tests/`](tests/) | the suites that `python build.py --test` runs: `tests/test_calculations.py`, every calculation against its saved tables and against cases whose answer is known beforehand; `tests/test_inputs.py`, the inputs that are not committed and the tables read out of them; `tests/test_grader.py`, the blind sheet of the clues: that the grades and the placings of the author do not reach it, and how the agreement of a returned sheet is counted; `tests/test_sources.py`, what the records say a source says, against the text of the source; `tests/test_generate.py`, the list of sections and the indexes of this page; `tests/test_cli.py`, the command line for records; `tests/test_check.py`, every check of the validator, seen to fail; `tests/test_findings.py`, the shape that `tools/findings.py` prints, which is a contract with the index outside this repository. `tests/__init__.py` makes the folder a package |

### The documents behind the programme

| Path | What it holds |
| --- | --- |
| [`docs/RESEARCH_PROGRAMME.md`](docs/RESEARCH_PROGRAMME.md) | where the programme comes from: the author's research prompt mapped onto the records, and the change of direction |
| [`docs/research-prompt-2026-12-03.pl.md`](docs/research-prompt-2026-12-03.pl.md) | the author's research prompt, kept whole, in Polish |
| [`docs/iteration-1/`](docs/iteration-1/README.md) | the predictions of the first iteration as they were stamped, and its first report |
| [`docs/FRAMEWORK.md`](docs/FRAMEWORK.md) | the research framework: its principles and where each came from, the records, the cycle, what is generated from what, and how to extend it |

### The tools and the rules

| Path | What it does |
| --- | --- |
| [`build.py`](build.py) | `python build.py` validates and writes every generated file; `--check` validates and compares, and writes nothing; `--test` runs every suite |
| [`research.py`](research.py) | the command line for records: `stat`, `show`, `context`, `work`, `new`, `set`, `check` |
| [`init.py`](init.py) | run once per clone: installs the commit gate and validates. From the boilerplate it also names a new project |
| [`tools/check.py`](tools/check.py) | the validator: every rule is a named check, and each is seen to fail in `tests/test_check.py` |
| [`tools/generate.py`](tools/generate.py) | writes every generated file from the records and the templates |
| [`tools/records.py`](tools/records.py) | reads the records: the kinds, their fields and sections, and the names of the steps and marks of the road |
| [`tools/cli.py`](tools/cli.py) | the commands behind `research.py` |
| [`tools/release.py`](tools/release.py) | opens a version, closes it, and says whether a merge into `main` is a release |
| [`tools/grader.py`](tools/grader.py) | the blind sheet of the clues for a second reader, the author's grading read only after it is back, and the agreement of the two; the sheet is built from what a reader may see, so the grades cannot reach it, as [a decision](decisions/D-0006.md) sets out |
| [`tools/findings.py`](tools/findings.py) | prints the findings of this project as one JSON document, for the index that compiles several projects into one page; it writes nothing into the repository, so it cannot drift from the records |
| [`tools/render.py`](tools/render.py) | prints a Markdown file to HTML and PDF where Pandoc and a browser are installed; not part of the validated build |
| [`tools/readme-template.md`](tools/readme-template.md) | the source of this page: its fixed text, and a marker for each part computed from the records |
| [`tools/hooks/pre-commit`](tools/hooks/pre-commit) | the commit gate that `python init.py` installs: it refuses a commit that `python build.py --check` refuses |
| [`AGENTS.md`](AGENTS.md) | the rules for anyone, human or agent, who changes anything here |
| [`CLAUDE.md`](CLAUDE.md) | the notes that point an assistant to `AGENTS.md` and to the brief |
| [`.claude/skills/`](.claude/skills/) | the procedures, written as skills so that they are followed and not remembered: `.claude/skills/record/SKILL.md`, adding or changing a record; `.claude/skills/iteration/SKILL.md`, one question from its prediction to its decision; `.claude/skills/version-bump/SKILL.md`, closing a version; `.claude/skills/integrate-review/SKILL.md`, taking in an outside review |
| [`.github/`](.github/) | `.github/workflows/ci.yml` validates and tests every pull request and every push to a branch `version/` or `research/`; `.github/workflows/release.yml`, on a push to `main`, decides whether it is a release, and if it is, tests it, tags it and publishes it; `.github/workflows/findings.yml`, on a push to `main`, checks that `python tools/findings.py` runs on what was pushed and tells the index to compile again, and fails nothing; `.github/pull_request_template.md` is the form of the pull request that releases a version |
| [`pyproject.toml`](pyproject.toml) | the version, and the Python packages that the analyses need: none so far |
| [`CITATION.cff`](CITATION.cff) | how to cite a version |
| [`LICENSES/`](LICENSES/) | the full texts of the licences: `LICENSES/CC-BY-4.0.txt`, under which the text is offered, and `LICENSES/MIT.txt`, under which the code is |
| [`.gitattributes`](.gitattributes), [`.gitignore`](.gitignore) | the line endings that git keeps, and what git leaves out |

## Reproducing the numbers

Each number is produced by a command listed in the [analysis guide](analysis/README.md). `python research.py context ID` prints one record and what it rests on; `python research.py check ID` runs the tests a claim names as its evidence.

```sh
python init.py              # once per clone: installs the commit gate and validates
python build.py --check     # before a commit
python build.py --test      # before a version
```

Nothing needs installing: the framework runs on the Python standard library. Anyone, human or agent, who changes anything here reads [`AGENTS.md`](AGENTS.md) first. The reasons for the rules are in [`docs/FRAMEWORK.md`](docs/FRAMEWORK.md).

## Citing and licence

[`CITATION.cff`](CITATION.cff). Cite the tag you read, not the branch. The text is offered under the Creative Commons Attribution licence and the code under the MIT licence; both texts are in [`LICENSES/`](LICENSES/). The licence of the working tables read out of three supplements under a non-commercial licence is not settled: the README of each of their folders under [`data/`](data/README.md) says so, and the choice is the author's, in [an open decision](tasks/T-0010.md).
