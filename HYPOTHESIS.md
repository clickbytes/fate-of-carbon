# Fate of Carbon: the hypothesis

**Version:** 0.2.0

**Status:** a research programme, not a confirmed theory. Unpublished and not peer reviewed.

This file holds the current formulation and nothing else: no number that a record holds, no history. A change to the statement below is a decision (`decisions/`) with `formulation: changed`; the version that introduced it shows it in [VERSIONS.md](VERSIONS.md). A new result that leaves the statement unchanged is recorded without that field.

## Statement

Life may still be arising on the Earth. This is the hypothesis of the parent project, *Recurrent Abiogenesis on Earth*, which states it of heredity: systems that copy themselves with heritable variation continue to form from matter that was not part of an existing lineage. This repository holds the same hypothesis and no other. It is held loosely. What can be noticed now are materials at stages on the way. The whole may never be observed, because it is a matter of chance and no laboratory holds the setting it needs. It may have been easier early, which does not exclude that it still happens.

What this repository does is follow carbon along the road, atom by atom: from the compounds of a single carbon atom that form where nothing lives, to an entity that is copied, and to a material that keeps or rebuilds itself without being copied, since life need not replicate. It ties together the processes that are known and those that can be shown, and says of each step how far it is shown: found where nothing lives, made in a laboratory with nothing that a living thing made, made only with something that a living thing made, or not shown. The scenario is the chain of these steps, and it is as near as its least shown step.

## What is assumed

Each assumption is a claim of type `assumption` with status `assumed`, kept apart from what is derived or computed.

The scenario takes three:

- C-0024: steps that were each shown apart can follow one another in one place;
- C-0025: what a source says was supplied to an experiment is all that was supplied;
- C-0026: no step makes or unmakes an atom, and a balance of formulas says which atoms a product needs and nothing of the path.

The calculations of the first iteration take three more, and each claim that rests on one names it:

- C-0007: a share of iron exchanged, computed from the dissolved iron, assumes that the exchanged iron is mixed evenly;
- C-0019: in a spectrum of the second method, the share of the signal in a kind of site is the share of the solid's iron-57 in it;
- C-0020: the iron of the solids holds the natural share of iron-57 before the reaction.

## What would refute it

The observations that would end the hypothesis, as distinct from the ones that would end a single claim. Written before the results they concern, dated, and never reworded after a result without a decision saying so.

Written on 4 December 2026, before the road was read.

The hypothesis is the parent's. What would end it is stated there, one falsifier for each strength of the claim (its Section 2.3, as read at its commit `af7b51f`), and is not restated here. Nothing in this repository can end it.

That the whole road has not been seen in one place counts neither for it nor against it. The author says that it may never be observed, and what is not observed supports nothing.

What can be ended here is a part of the scenario:

1. *A step, as one taken without living things.* It is ended when every showing of it is traced to something that a living thing made (C-0025).
2. *A step, as one that goes on today.* It is ended when, for every known route to it, what the route needs is measured to be absent from the Earth of today, or its product is measured to be removed faster than it is made wherever it was looked for. A missing observation does not do this, and a measured negative does.
3. *The chain between two neighbouring steps.* It is ended when every known route to the second needs conditions under which the product of the first does not last (C-0024).

In this repository, the words *living* and *of living origin* carry four senses that must not be conflated. *Made by a living thing* is `alive:made-by-living`: a step falls on this sense. Comparisons with *living things* as a class, such as the amino acids living things use, are `alive:reference-class`: a comparison uses this sense and ends no step. *Of living origin* is `origin:provenance`, the origin of a sample or material. Claims that something is itself living use `alive:itself-living`, and the hypothesis is about this fourth sense. The senses are defined in the [vocabulary of likeness](https://github.com/clickbytes/recurrent-abiogenesis/blob/research/vocabulary/docs/VOCABULARY.md) (vocabulary of likeness, 4 December 2026), Section 4.

## What is meant by the words

Each term is defined once, where it is introduced. When a word has several meanings that the evidence can reach separately, name them here and make every claim say which one it reaches.

- *The road*, its *steps* and the *marks* that say how far a step is shown are defined by the decision D-0004: `atom`, `one-carbon`, `small-compounds`, `chains`, `bodies`, then two branches, `keeping` and `copied` with `variation`, and `lineage`, which needs both. A claim that shows a step says which, and carries the mark of what was supplied to it.
- *Made by a living thing* is said of a compound, an enzyme or a cell as it was supplied to an experiment or found in a sample, and never of atoms (D-0004).
- *Copied* is said of an entity that is made again from other material because one like it was there. A claim says what does the copying, the entity itself or something supplied, and how many forms the entity could have had (D-0004).
- *Carbon share*, *unit observed*, *kept through exchange*, *structure* and *function* are defined by the decision D-0002. A claim says which of structure and function it reaches.

## What remains

The queue of the programme: the open questions in the order they should be taken, each with the first step that would decide it. The full list is generated in [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md); this section holds only the order and the reason for it.

Q-0003 is answered and has left the queue (I-0001). Q-0009 is answered at the level of abstracts and has left it (I-0002): each step of the road has been read once. On the branch of keeping the first step with no claim marked as shown without living things is the lineage. On the branch of copying it is variation, provisionally, until the choice T-0019 is made (C-0061, C-0062).

The questions of the road come first (D-0003).

1. Q-0010: which steps go on somewhere on the Earth of today, and what removes their products. It is the nearest of all to the hypothesis, which says *still*, and it is where a result can cut against it. Three steps are marked from laboratories alone: bodies, keeping and copying. Chains have one mark from beyond the Earth, on a report that a later search did not confirm (C-0068, C-0069), and variation has no mark without living things. The search for chains and bodies reported from nature is made (T-0017). One site now has concentrations and a conditional bound on turnover (C-0072, C-0073), and the next step is whether the making and the loss of acetate there can be assigned to named processes. Part of this was read before any iteration took the question, and the question says so.
2. Q-0011: whether one experiment or one place has carried material through two neighbouring steps. It tries the assumption C-0024. It moves up because the first reading found that every join of nucleotides, and every copying of a strand, starts from what was supplied as triphosphates, activated, or already in order. Its first step is the reading in full of the seven sources in which two steps meet (T-0015). Four are read, and one pair is shown in one mixture, small compounds to bodies, in a designed system (C-0077, C-0074).
3. Q-0012: the smallest entity known to be copied, counted in carbon atoms, and what its copying takes from outside it. It is the author's question about RNA viruses. Its first step is a count of atoms from published sequences.
4. Q-0013: whether a material with nothing in it that a living thing made keeps or rebuilds itself. It is the second end of the road. Its first step is a recorded search, and Q-0007 is part of it.
5. Q-0014: what singles out carbon among the elements, the number of forms or that they last. Its first step is a count that needs no source.

The questions of the first programme follow. They concern one step of the road, the keeping of a form, and their order among themselves is as it was.

6. Q-0007: whether the keeping found in the one system needs the organic carbon. Its first step is the reading in full of two studies of a mineral without organic matter, whose abstracts are recorded (C-0037, C-0038).
7. Q-0004: whether the natural floc of that system goes on holding its arsenic while its iron is exchanged. Its data are in hand, and it decides whether the one system found can speak of a function.
8. Q-0006: whether there is a second system of another kind. Its first step is the reading of the prompt's other materials (T-0007), looking first where the carbon itself is exchanged.
9. Q-0005: whether anyone has measured the carbon of the particles themselves in the two groups the prompt names. Its first step is a recorded search.
10. Q-0002: the question the repository started from. It waits for Q-0004 and Q-0006.
11. Q-0008: whether carbon compounds made without life are anywhere narrowed to a few. It concerns the first steps of the road, and is open since the decision D-0003 widened the programme.
12. Q-0001: the formulation. It is written (D-0003) and waits for the author's reading of it.
13. Q-0016: what clues there are, at each step and each span, that carbon takes the road with no living thing making it. It is the question the third iteration takes, and it carries the table of what counts as a clue at each step, fixed before any search. It stands here and not at the head only because the order of this queue is the one the author has not yet read (T-0022).
14. Q-0015: what the word *still* covers, a moment, a window of years, the conditions of the present Earth, or the time a place has been running. It is the author's to decide, and it stands last only because it needs no reading: it is best decided before an iteration takes Q-0010, whose answer it words.

The order is a recommendation. The third iteration takes Q-0010, and reads in full, where it can, the sources it leans on (T-0015).
