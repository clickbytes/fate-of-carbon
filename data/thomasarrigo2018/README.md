# Iron oxyhydroxide with organic matter, 2018: six solids, three doses, five weeks

Working tables read out of the supporting information of ThomasArrigo, Byrne, Kappler and Kretzschmar, *Impact of Organic Matter on Iron(II)-Catalyzed Mineral Transformations in Ferrihydrite–Organic Matter Coprecipitates*, Environmental Science & Technology 52(21):12316–12326 (2018), doi 10.1021/acs.est.8b03206. The supporting information is doi 10.1021/acs.est.8b03206.s001, distributed by the publisher under CC BY-NC 4.0 (<https://creativecommons.org/licenses/by-nc/4.0/>).

The PDF is not committed. It is fetched into `external/thomasarrigo2018/` and checked against [`../inputs.tsv`](../inputs.tsv). Its text is taken with Poppler's `pdftotext -layout` (version 26.09.0 made the tables here) and the tables are read from that text by `python analysis/extract_iron.py`, which stops if a table does not come out whole.

| File | Table of the source | What it holds |
| --- | --- | --- |
| `table-s1.csv` | S1 | carbon, iron and arsenic of the six solids in mg per g of the freeze-dried solid, the molar ratio of carbon to iron as synthesised and as found, and carbon, iron and arsenic of the residue after five weeks at each dose, with the spread the source prints |
| `table-s3.csv` | S3 | the isotope composition of the natural iron the solids are taken to hold, of the added iron, and of the whole system at each dose |
| `isotopes.csv` | S4 to S6 | dissolved iron(II) and its fraction of iron-57 at 0, 6, 24, 72, 168, 336 and 840 hours; at 840 hours also the iron of the solid, its fraction of iron-57 and the iron recovered |
| `minerals.csv` | S7 to S9 | mineral fractions by Rietveld analysis of X-ray diffraction at the same hours |
| `table-s11.csv` | S11 | populations of iron-57 by kind of site, from Mössbauer spectra at 5 K; `not measured` where the source prints `(-)` |

Every value is written as the source prints it. A cell the source leaves empty or marks with a dash is empty.

Three cells are kept as printed although they look like slips of the source. Two are in one row of Table S5, `Fh` at 1.0 mmol/L and 840 hours. The iron of the solid is printed as 180 (110), the same as the dissolved iron beside it, with 98 percent of the iron recovered. The ratio in the same row is printed as 0.19 (0.30); the fractions of iron-56 and iron-57 printed in that row and in Table S3 give 1.19, as the footnote of the table defines the ratio. No calculation here uses either cell. The third is in Table S1: the arsenic of the floc after the lowest dose is printed as 0.7 (1).

**The licence of these tables is not settled.** The values are the source's, taken from a file under a non-commercial licence, and the text of this repository is offered under CC BY 4.0. How these tables are described and licensed before the repository is made public is the author's decision and is recorded as a task, T-0010. Until then the repository is private.
