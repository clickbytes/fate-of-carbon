# The lake paper: the binder at five concentrations

Working tables read out of the supplementary data of Reche, Pace, Peralta-Maraver, Mazuecos, Fernandez-Barbero, Calvo and Verdugo, *Calcium and iron promote reversible self-assembly of dissolved organic matter into particles*, Biogeochemistry 168:95 (2025), doi 10.1007/s10533-025-01284-x, © The Author(s) 2025, under a Creative Commons Attribution 4.0 International licence (<https://creativecommons.org/licenses/by/4.0/>).

The spreadsheet itself, `10533_2025_1284_MOESM1_ESM.xls`, is not committed. It is fetched from the publisher into `external/reche2025/` and checked against the size and SHA-256 in [`../inputs.tsv`](../inputs.tsv).

| File | What it holds | Made by |
| --- | --- | --- |
| `edta-readings.csv` | every reading of the sheet `Exp. EDTA`: concentration of the binder, vial, column of its block, row of its block, size in nanometres | `python analysis/extract_lake.py` |
| `edta-columns.csv` | every column of that sheet: how many readings it holds, their mean, and the mean the sheet itself holds under the column | the same |
| `edta-final.csv` | the block `Experimento EDTA` of the sheet `Final Data` as it stands: for each concentration and vial five column means, their mean, and for each concentration the mean of the two vials and its standard error | the same |
| `phase1-final.csv` | the block `Experimento Inicial- Control` of the same sheet as it stands: the same columns for the first phase, before the binder, at 0, 23, 47, 79, 94 and 119 hours | the same |
| `water.csv` | dissolved organic carbon, pH, calcium and iron of the two lake waters, each value with the fragment of the article's sentence that gives it | typed by hand from the article; `python analysis/extract_lake.py --quotes` looks every fragment up in the article's text |

The article's text is not committed either. It is the extraction the parent project keeps in its public repository, fetched into `external/reche2025/article.txt` by an address pinned to one commit.

The values are the source's; nothing is rounded or corrected. The sheet is headed `40º ángulo`, and the article gives the scattering angle as 45°: this is noted and not resolved.
