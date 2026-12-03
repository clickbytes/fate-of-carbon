# The first iteration: its predictions as they were stamped, and its first report

`predictions-2026-12-03.md` is the file of predictions of the first iteration, copied byte for byte from the working folder in which the iteration was run on 3 December 2026 (5,886 bytes, SHA-256 `2c75b2be6184241f3f53dad5754e0150e9d122e9947847eda67250d6b0487c46`). It is kept as it was and is never edited; the iteration record I-0001 restates it, and where the two differ this file governs.

## What can and cannot be shown about its date

- The predictions were written in three parts, each before the data it concerns were opened: W1, W2 and L1 first; F1 after those three had been read off; F2 after F1 had been read off and before the last supplement was opened. The file says so in its own headings.
- After each part the session printed the time of its clock and the checksum of the file: 15:52:00Z, 16:04:05Z and 16:13:24Z, all on 3 December 2026 (UTC). The checksum above is the one printed at the third time, when the file reached its present state.
- **Nobody outside that session witnessed those times.** The working folder was not under version control, and this repository was created afterwards, so its history shows the predictions arriving after the results were known. The order rests on the session's own record and on nothing else.

A reader weighing a prediction that held should weigh that. From the second iteration on, a prediction is committed on its own before anything is computed, and the history carries its date.

## Words in the file that need a key

- *The repository* means the parent project, <https://github.com/clickbytes/recurrent-abiogenesis>, at its version 5.204. `analysis/lake_particles.py` and "version 5.130" are the parent's.
- *The binder* is EDTA, the compound the lake paper adds to take calcium and iron out of the particles.
- W1 and W2 concern Wu and others 2016; L1 concerns Reche and others 2025; F1 concerns ThomasArrigo and others 2017 and 2018; F2 concerns Zhou and others 2018. Each has a source record in [sources/](../../sources/README.md).

## The first report of the results

`results-2026-12-03.md` is the report of what came of the predictions, written in the same working folder on the same day and copied byte for byte (7,933 bytes, SHA-256 `eaec612635b75fe33b0f2af09015c09de9339109a5877fe6024437829926b2d6`). It is kept because the records of this repository correct it, and a correction can be weighed only beside what it corrects. It is never edited.

**It is not the result of the iteration.** That is the *Result* section of the iteration record I-0001, with the claims it names. Where the report and the records differ, the records govern. The report was written from two scripts that read the fetched files directly; the records rest on calculations rewritten to read working tables, with tests that hold every number a claim quotes.

What in the report does not stand, each with the claim that holds what is now said:

| In the report | What the records say |
| --- | --- |
| F1, part (3): "held for the made solid" | It held at the two lower doses and failed by its letter at the highest, where the ratio is 0.49 (C-0013) |
| F1, part (2): rank correlations of +0.89, +0.94 and +1.00 | Those are by carbon per dry mass. The prediction was worded in carbon per iron, by which they are +0.77, +0.89 and +0.94. The verdict is the same (C-0009) |
| "At the two lower doses the old iron could account for all the ferrihydrite seen" | That is so at the lowest dose, within half a point. It is not so at the middle one, where the ferrihydrite found is 4.4 and 7.6 points beyond what the old iron could be (C-0010) |
| "The second method sees where the new iron sits: 41.5 percent of it in ferrihydrite-like or goethite-like sites, 38.7 in lepidocrocite-like clusters" | Those are shares of the iron-57 signal of one spectrum, of one of the two solids. They are not shares of the new iron. What can be said of the new iron is a range for each kind of site (C-0011) |
| F1, part (4): "0.1 to 18.1 percent of dry mass in the made solids" | 0.1 to 16.7 percent. The 18.1 is the natural floc (C-0016) |
| L1, part (b): the rank correlation over the ten vials, -0.89, with the verdict "failed" | The verdict stands, on another number. Over the ten vials the correlation is short of the 0.9 that the condition of rejection names. The measure of the prediction is the mean size at each concentration, and over the five means it is -0.90 (C-0004) |
| The table of F1: an exchange "above 100: the label was buried in new mineral" | A value above 100 percent shows that the model of even mixing fails for that solid. That the label was buried is one reading of it and is not shown (C-0007) |

Three statements of the report are in no record, because nothing that was read supports them, and none is used: the share of the calcium that the binder holds at the lake's acidity, which the report gives "from memory" (the calculation is owed, T-0004); the factor by which the binder raises the ionic strength; and the size of the salted preparation at time zero, read from a figure by eye.
