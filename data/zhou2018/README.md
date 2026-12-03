# Ferrihydrite with five kinds of organic matter, 2018

Working tables read out of the supporting information of Zhou, Latta, Noor, Thompson, Borch and Scherer, *Fe(II)-Catalyzed Transformation of Organic Matter–Ferrihydrite Coprecipitates: A Closer Look Using Fe Isotopes*, Environmental Science & Technology 52(19):11142–11150 (2018), doi 10.1021/acs.est.8b03407. The supporting information is doi 10.1021/acs.est.8b03407.s001, distributed by the publisher under CC BY-NC 4.0 (<https://creativecommons.org/licenses/by-nc/4.0/>).

The PDF is not committed. It is fetched into `external/zhou2018/` and checked against [`../inputs.tsv`](../inputs.tsv). Its text is taken with Poppler's `pdftotext -layout` (version 26.09.0 made the tables here) and the tables are read by `python analysis/extract_iron.py`.

| File | Table of the source | What it holds |
| --- | --- | --- |
| `table-s1.csv` | S1 | the five kinds of organic matter as the source compiles them from their supplier: the carbon of the matter itself in percent, and four of its properties |
| `table-s2.csv` | S2 | for each kind: the molar ratio of carbon to iron as intended and as measured, the carbon of the solid in percent **as the source computes it**, and the end minerals over its experiments (`G` goethite, `Fh` ferrihydrite) |
| `table-s5.csv` | S5 | for the one solid whose exchange the source computes (Suwannee River natural organic matter, ratio 1.2): at 0, 0.083, 1, 7 and 14 days the dissolved iron(II), the iron(II) taken off the solid by an extraction, and the iron of the solid, each with its fraction of iron-57 as the source prints it, a fraction of one and not a percentage |

The carbon of the solid is not measured on the solid: the source's note says it is calculated from the ratio with the mineral taken as FeOOH. `analysis/formula_carbon.py` sets the printed values beside what two ways of doing that give.

In `table-s2.csv` the kinds are named as the source abbreviates them: `PPHA` Pahokee Peat Humic Acid, `ESHA` Elliot Soil Humic Acid (the source's spelling), `SRFA` Suwannee River Fulvic Acid, `PPFA` Pahokee Peat Fulvic Acid, `SRNOM` Suwannee River NOM.

The same script checks that the sentence of the supplement giving the exchange of iron, "there was 85 ± 3 % ferrihydrite in the coprecipitate", is in the text.

**The licence of these tables is not settled**, for the reason given in [`../thomasarrigo2018/README.md`](../thomasarrigo2018/README.md).
