# The incubated waters: chemistry of the five waters, and which formed particles

From Wu, Martel, Wong, Young, Liu, Lin and Young, *Formation and characteristics of biomimetic mineralo-organic particles in natural surface water*, Scientific Reports 6:28817 (2016), doi 10.1038/srep28817, under a Creative Commons Attribution 4.0 International licence (<https://creativecommons.org/licenses/by/4.0/>).

Neither the supplement (`41598_2016_BFsrep28817_MOESM60_ESM.doc`) nor the full text (`PMC4923871.xml`, from Europe PMC) is committed. Both are fetched into `external/wu2016/` and checked against [`../inputs.tsv`](../inputs.tsv).

| File | What it holds | Made by |
| --- | --- | --- |
| `table-s1.csv` | Supplementary Table S1: place and date of sampling and twenty-one measured quantities for the five waters, **as printed**, with the thousands commas and the mark `ND` (not detected) | `python analysis/extract_wu.py` |
| `formation.csv` | for each water filtered through 0.22 µm and kept one week: whether the authors mark the size increase as statistically significant, the figure, and a fragment of the article's sentence | **typed by hand** from the article; `python analysis/extract_wu.py --quotes` looks for every fragment in the full text and stops if one is missing |

`formation.csv` has a sixth row, the soil water with 0.9 percent sodium chloride added. The supplement gives no chemistry for that preparation.

Two things in the source are noted and not resolved. The article's text gives the dissolved organic carbon of the YMS spring as "14,415 ppm"; its own Table S1 has 14.415. Table S1 gives the longitude of three of the five sites as west and of two as east, all near 121.5.
