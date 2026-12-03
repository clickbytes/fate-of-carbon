# The first iteration: its predictions as they were stamped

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
