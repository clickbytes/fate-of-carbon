# The research programme

Where this repository comes from, what it was asked, and how the asking maps onto its records. The state of the work is not here: it is in the records and in [build/BRIEF.md](../build/BRIEF.md), which is generated from them.

## Where it comes from

On 3 December 2026 the author wrote a research prompt for the project *Recurrent Abiogenesis on Earth* (<https://github.com/clickbytes/recurrent-abiogenesis>, the *parent project* below), asking for the first iteration of a comparative study of the fate of carbon. The prompt is kept whole and unchanged, in Polish, in [research-prompt-2026-12-03.pl.md](research-prompt-2026-12-03.pl.md) (SHA-256 `f5a77b86f17b9820f1da48a0c68b1c281ba581e3721f39d4b8bba5a66417a476`). It is the author's text; everything else in this file is the project's rendering of it, and where the two differ the prompt governs.

The prompt reads the parent project at one commit, `f9111495eec3fe3e1996fb3a1d5c7274114014cf` (its version 5.204). Identifiers that appear inside the prompt (questions, decisions, tasks, entities of the parent) are the parent's and name nothing in this repository.

The first iteration was run the same day in a working folder outside version control. The author had set the condition for a repository of its own beforehand: that the iteration find data in which composition and function were measured on the same objects, and give a calculation from them. The iteration found such data for composition, exchange and kept structure, not for function in the strict sense, and the author then asked for this repository. It starts with a licence and holds no third-party file: every input is fetched by a script and checked against a recorded checksum.

## The question

Rendered from the prompt:

> Does a share of organic carbon close to the share found in a named biomass help to point out natural structures that keep a function while the material responsible for it is exchanged? Or do the place of the carbon, its chemical form, the way it is bound or its supply from the surroundings explain more? The possibility that another component decides the function, for example calcium, iron or sulfur, is to be checked as well.

Marine microgels are the parent project's best-worked reference. The prompt puts the main effort on two systems outside them:

1. particles that form from dissolved organic matter in lake water;
2. mineral-organic particles, including those with a recognised organic coating where a source confirms one.

They are to be compared on one measurable property if the data allow it. If they do not, a precise account of why the comparison cannot be made today is a result in its own right.

## What the prompt asks to be done

1. **Define a comparable carbon share**: numerator, denominator, unit and method; organic against total carbon, wet against dry mass, the whole particle against a separated coating; a reference biomass named with its organism, conditions and source. No threshold of a "percentage of life". Where a paper gives only a concentration in water, a particle size or a signal intensity, that is reported in its own unit and no missing percentage is computed.
2. **Set the mechanisms of the other materials side by side** in a short table: iron and sulfide minerals that transform carbon dioxide; clays, silica and carbonates that bind organic compounds; carbon-sulfur structures and chemical gardens; cryoconite; droplets and vesicles; microgels; a carbon surface such as graphite if a fitting measurement exists. For each: source of the carbon, mechanism, place in the object, observable effect; and whether the material was found in the field, formed on incubating a natural sample, or was a synthetic model.
3. **Audit the two chosen groups in depth**, beyond the parent's bibliography: primary publications, supplements, data dictionaries, data and methods papers. Look for a shared identifier of the object, the time, a measure of carbon or of the exchange of the active component, and a readout of function independent of that measure. Name the figure, the sheet and the columns that allow the join. Keep technical repeats, independent samples and lost objects apart. Record the queries, how far each source was read and the access that failed.
4. **Say what a measurement would decide.** Before opening a new dataset or recomputing an unknown result, write a dated prediction, the measure, the competing explanation and the condition of rejection. Check the loss of old active material and the arrival of new material separately; estimate the largest function the remaining old material could explain.
5. **Check the dependence on the surroundings and the scope of the conclusion**: what the mineral provides, what the dissolved products of the biosphere provide, what a living cell present provides; how a steady supply of binder is told apart from a function kept by the structure. Keeping a function, acquiring heredity and the independent origin of a lineage stay three separate things.

## What the prompt asks to be delivered

- an answer for the author in five sentences: whether the next iteration should select samples by carbon share, in which materials the place or the exchange of carbon tells more, and in what role microgels should be kept;
- one comparative table: material, origin, form and share of carbon with its denominator, unit observed, function, result, the best ordinary explanation, the gap and the source, with fields that have no data marked as such;
- the result of the first iteration: one new calculation where comparable data exist, or the exact columns, identifiers or methods at which the join breaks;
- one next step: one system outside microgels, with the comparison, the measurement, the cheapest way to the data, and the outcomes that would support, weaken or leave it undecided.

## How it maps onto the records

| In the prompt | In this repository |
| --- | --- |
| the research question | a question record, the first one opened after the framework's own; the formulation of a hypothesis from it is the author's and is asked for by the first question and the first task |
| task 1, the comparable carbon share | a decision record on how a share is stated, and claims that each carry numerator, denominator, method and unit observed |
| task 3, the audit of the two groups | source records with their reading levels; claims with the mark saying whether each statement was found in what was read; the access that failed, in the source records and tasks |
| task 4, predictions before results | the *Prediction* section of an iteration, and the stamped file kept beside this one for the first iteration |
| tasks 2 and 5 | tasks, until an iteration takes them |
| the deliverables | the *Result*, *Decision* and *What it opens* sections of the iteration; the report to the author is given in conversation and is not a file here |

The predictions of the first iteration as they were stamped, and its first report of results as it was written, are in [iteration-1/](iteration-1/README.md).

## The change of direction of 4 December 2026

Everything above describes the programme that the prompt of 3 December 2026 set. On 4 December 2026 the author changed the direction and the character of the repository. The author's words are kept as typed in the record of the first question, [Q-0001](../questions/Q-0001.md), and the decision is [D-0003](../decisions/D-0003.md). The prompt stays as it is, and its tasks stay as records.

| | Under the prompt | Since the change |
| --- | --- | --- |
| The hypothesis | none adopted | the parent's, that life may still be arising on the Earth, held loosely |
| The object | natural structures that keep a function while their material is exchanged | the road that carbon takes, atom by atom, from compounds of a single carbon atom to an entity that is copied and to a material that rebuilds itself |
| The question of the programme | whether a share of carbon picks out such structures ([Q-0002](../questions/Q-0002.md)) | how far each step of the road is shown, and where the showing first needs something that a living thing made ([Q-0009](../questions/Q-0009.md)) |
| The unit | an object, a preparation or a water ([D-0002](../decisions/D-0002.md)) | the atom; the earlier decision still governs a share of carbon |
| The part of the parent it works on | its search for structures that keep a function | the chain that its Lines 1 and 2 hold in twelve clues, of which it says that it was seen link by link and never whole |

The steps of the road and the marks that say how far a step is shown are defined by [D-0004](../decisions/D-0004.md). The questions that the change opens are Q-0009 to Q-0014, and the order in which they are to be taken is in [HYPOTHESIS.md](../HYPOTHESIS.md). The questions of the prompt stay open behind them, as questions about one step of the road.
