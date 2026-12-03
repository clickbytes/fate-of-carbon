# Iron oxyhydroxide with organic matter, 2017: two natural flocs, ferrihydrite and one coprecipitate, one week

Working tables read out of the supporting information of ThomasArrigo, Mikutta, Byrne, Kappler and Kretzschmar, *Iron(II)-Catalyzed Iron Atom Exchange and Mineralogical Changes in Iron-rich Organic Freshwater Flocs: An Iron Isotope Tracer Study*, Environmental Science & Technology 51(12):6897–6907 (2017), doi 10.1021/acs.est.7b01495. The supporting information is doi 10.1021/acs.est.7b01495.s001, distributed by the publisher under CC BY-NC 4.0 (<https://creativecommons.org/licenses/by-nc/4.0/>).

The PDF is not committed. It is fetched into `external/thomasarrigo2017/` and checked against [`../inputs.tsv`](../inputs.tsv). Its text is taken with Poppler's `pdftotext -layout` (version 26.09.0 made the tables here) and the tables are read by `python analysis/extract_iron.py`.

| File | Table of the source | What it holds |
| --- | --- | --- |
| `solids.csv` | S2, the rows before the reaction | arsenic, carbon and iron of the four solids as printed (in mg per kg, with the power of ten the source writes), and carbon and iron again in mg per g |
| `table-s3.csv` | S3 | the isotope composition at equilibrium that the authors compute for each solid and treatment |
| `isotopes.csv` | S4 to S6 | for each treatment, solid and hour: dissolved iron(II), its fraction of iron-57, and **the authors' own column of iron atoms exchanged**; at hour 0 the iron of the solid and its fraction of iron-57; at 168 hours the iron of the solid, its fraction of iron-57 and the iron recovered |

Every value is written as the source prints it. The source prints the iron of the coprecipitate as 314×10³ mg/kg in its Table S1 and as 315×10³ in its Table S2; `solids.csv` holds the second.

**The licence of these tables is not settled**, for the reason given in [`../thomasarrigo2018/README.md`](../thomasarrigo2018/README.md).
