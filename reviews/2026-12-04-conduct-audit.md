# Audit of how the research is conducted, 4 December 2026

**From:** an assistant (Claude Fable 5.2) in a working conversation with the author, who asked whether the research is conducted properly. It was given in Polish in that conversation; this is its English version, by the same reviewer on the same day, with the same points in the same order. Nothing was changed in the repository while it was made.

**What it was made on:** the branch `version/0.2` at the commit `3e4e16e`, with the working tree of the session recorded in T-0018 still uncommitted on top of it.

**What it is:** a secondary source. A statement in it holds only as far as it is found in the record or the source it names.

## Verdict

As a map of evidence from the literature the work is conducted soundly. As a test of the hypothesis it is not one, and the repository says so itself.

## What was checked independently

- The validator and the tests: `python build.py --check` passes (176 records, 16 checks), and `python build.py --test` passes (83 tests, 1 skipped).
- Quotations from abstracts: six were compared with the PubMed index and all are word for word, the numbers included: C-0029 (PMID 35588195), C-0034 (41678588), C-0046 (32123322), C-0064 (19265013), C-0066 (27013737) and the three sentences of S-0020 (40424147).
- Claims from full texts: the figures of C-0068 and C-0069 were found in the two PDFs held (11 and 4, and 18 and 23, pmol/g; 0.4 to 7.9 fmol; the word *tentative*).
- The prediction of the second iteration: its commit `fddd06f` (00:32) comes before the commit of the reading `c18d3ab` (00:53), and the sections *Prediction* and *Method* of I-0002 have not changed by a character since.
- The checker of quotations: 79 found, none that differs, 258 from sources of which no text is held, and 32 not checked on the reviewer's run, where the script did not find `pdftotext`.

## What is done well

Assumptions are kept apart from results, and predictions that failed stay in the record (C-0021, C-0022). Every source carries how far it was read, no claim claims to be new, and a negative search carries its queries. The project corrects itself: I-0002 says outright that six predictions that held show little.

## What needs correcting

1. **Work done after the iteration was closed goes around the recording of predictions.** The task T-0018 (ten claims, nine sources) describes four rounds, each a prediction and then a reading. All of it is in one uncommitted file, so the order rests on the record's word alone. T-0018 has also gathered data for Q-0010 and Q-0011 (Kidd Creek; Budin and Devaraj), which are the questions of the third iteration. Its prediction will be written after part of the data was seen, and both questions should say so, as Q-0004 does.

2. **Prose written by hand has fallen behind the records.** `HYPOTHESIS.md` (the paragraph that says Q-0009 is answered, and item 1 of the queue) and `manuscript/00-front.md` (the second paragraph of the abstract) say that the first step with no showing without living things is `lineage`, and that `chains` are known from laboratories alone. The records say otherwise: C-0062 has moved to `with-life`, so `variation` has no such showing, and C-0068 puts `chains` at `space`. The validator does not catch this. The changelog does not say that C-0068 goes against the second half of the prediction R2.

3. **The marks `laboratory` are fragile.** Four sources were read in full, and the marks of two of the six claims compared changed (C-0061, C-0062), which moved the main finding of the iteration. The other marks `laboratory` still rest on what an abstract does not say. Until T-0015 is done the table of the road is provisional, and whatever is decided in T-0019 should be applied at once to every claim of the same kind; C-0034 itself names the same difficulty.

4. **The sources of the second iteration come from the memory of a model, the same memory as the predictions.** The first real search (T-0017, 41 queries) changed the picture at once. Every step of the road needs such a search, with its criteria fixed beforehand. A cheap addition: fetch the index's record for every abstract quoted, so that the 258 quotations can be checked by the script.

5. **Nobody outside has read this.** `reviews/` is empty, and the independent readers of T-0018 are agents of one session. The records agree with one another very well, and no specialist has judged how the claims are placed on the road.

## Where it stands toward the hypothesis

All 34 entries of the changelog are neutral, and by the decision D-0003 that is how it should be. The one question whose result can cut against the hypothesis is Q-0010. The conditions in `HYPOTHESIS.md` that would end a part of the scenario each ask for something to be shown of every known route, so in practice they will not be met.
