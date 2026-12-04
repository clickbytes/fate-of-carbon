# Analysis guide

How a reader reproduces each number. Every calculation the records or the manuscript quote has a row here: the claim, the script, its inputs, the command and what a run verifies. For a new or revised calculation, update its row in the same change.

## Rules for a calculation

- **Every random computation takes an explicit seed**, written in the script and in the iteration's method.
- **A table is written by its script and never typed.** A test regenerates it and compares it with the saved file; where a second implementation can check the result, it checks the newly generated table, not the saved one.
- **A figure that displays data is generated from the data**, not drawn.
- **An input records where it came from**: its source, its version or access date, and a checksum. Inputs that are not committed are listed in [`data/inputs.tsv`](../data/inputs.tsv).
- **A number is quoted with its denominator, its unit and its date.** A number with a time in it names what the time was.
- **Examples and self-tests are labelled as such**, and a missing input is named, not worked around.

## Before anything else: the inputs

No file of anybody else's is committed. The seven inputs of the first iteration and the subsequently retrieved primary papers, abstracts and supplements are listed in [`data/inputs.tsv`](../data/inputs.tsv) with their source, the date they were fetched, their size and their SHA-256.

```
python analysis/fetch_inputs.py            fetch what is absent into external/, refusing a file that differs
python analysis/fetch_inputs.py --check    say which are here and unchanged
```

For T-0018, a PubMed abstract can be the locator of an earlier quotation while a separately listed article or supplement supplies the later methods audit. The individual source records name both. Two publisher article pages were obtained as HTML. Such a page can change bytes on refetch. The fetcher reports that difference and checksums identify the version actually used.

Three of the original inputs are PDFs. Their working tables are read from the text that **Poppler's** `pdftotext -layout` gives. Xpdf ships a program of the same name that lays the pages out otherwise, and it is refused. If Poppler's is not the `pdftotext` on the path, name it in the environment variable `PDFTOTEXT`. The working tables were made with Poppler 26.09.0 (`python analysis/pdf_text.py --tool` says what a machine has). A test that needs an input that is absent, or Poppler where there is none, is skipped and says so.

### The readers of files

Every script that reads a source reads it through these, so that an input is checked before it is read and is read one way everywhere.

| Script | What it does |
| --- | --- |
| `inputs.py` | gives the place of an input that is not committed, after comparing its size and its SHA-256 with `data/inputs.tsv`; an input that is absent is named and never worked around |
| `fetch_inputs.py` | fetches into `external/` each input of `data/inputs.tsv` that is absent, and keeps only what matches |
| `texts.py` | the text of an input by the kind of file, in pieces that each keep their place, for every search and every check of a quotation |
| `pdf_text.py` | the text of a PDF as Poppler's `pdftotext -layout` lays it out, with the tool and its version named |
| `doc_text.py` | the text of an old binary Word file, the supplement of Wu and others 2016; it decodes bytes and executes nothing |
| `xls_cells.py` | the cells of an old binary Excel file, the data of Reche and others 2025, read with the standard library |

## Guide

One table row per calculation, with these columns: the claim, the script, its inputs, the command, and what a run verifies.

### Reading the sources

| Claim | Script | Inputs | Command | What a run verifies |
| --- | --- | --- | --- | --- |
| the working tables of the lake paper | `extract_lake.py` | the spreadsheet of Reche and others 2025 | `python analysis/extract_lake.py` | the labels of the blocks are where the script reads them; `tests/test_inputs.py` regenerates the four tables it reads into `data/reche2025/` and compares them with the saved ones |
| the calcium, iron, carbon and acidity of the two lake waters | `extract_lake.py` | `data/reche2025/water.csv`, typed by hand, and the text of the article of Reche and others 2025 | `python analysis/extract_lake.py --quotes` | every fragment in the typed table is in the article's text and holds its own value and the name of its lake |
| the working table of the five waters | `extract_wu.py` | the supplement of Wu and others 2016 | `python analysis/extract_wu.py` | the head of the table is as expected and every row has five values; the same test compares `data/wu2016/table-s1.csv` |
| which water formed particles | `extract_wu.py` | `data/wu2016/formation.csv`, typed by hand, and the article of Wu and others 2016 | `python analysis/extract_wu.py --quotes` | every fragment of a sentence in the typed table is in the article's full text |
| the working tables of the three studies of iron | `extract_iron.py` | the three supporting-information PDFs | `python analysis/extract_iron.py` | every table comes out whole, by its count of rows; the same test compares the eleven tables of `data/thomasarrigo2018/`, `data/thomasarrigo2017/` and `data/zhou2018/`, and a second case holds values typed from the pages |
| what was looked for and not found | `absences.py` | the two articles, the Word supplement and the spreadsheet | `python analysis/absences.py` | `tests/test_sources.py` regenerates `results/searches.csv` and `results/search-hits.csv`, and holds the counts the statements of absence quote |
| a quotation is the source's own words | `quotes.py` | the source records and the claims, and the inputs they name | `python analysis/quotes.py` | every block quotation is in the text of its source; one from a source of which no text is held is listed as not held |

### The calculations of the first iteration

Each reads committed working tables under `data/` and nothing else, so it runs on a clone with no input fetched. Each writes its tables under `analysis/results/`, and `tests/test_calculations.py` regenerates all eighteen and compares them with the saved files. The same file holds, for each claim, the numbers its statement quotes, typed by hand, and small cases built in the test whose answer is known beforehand. `python research.py check C-NNNN` runs what one claim names as its evidence.

| Claim | Script | Inputs | Command | What a run verifies |
| --- | --- | --- | --- | --- |
| C-0003, the carbon of the five waters against whether particles formed | `water_chemistry.py` | `data/wu2016/table-s1.csv` and `formation.csv` | `python analysis/water_chemistry.py` | `results/water-chemistry.csv`, one row per measured quantity with where the water that formed no particles stands, and `results/water-extremes.csv`, one row per water |
| C-0004 and C-0005, the size after the binder at five concentrations; the article's one size in C-0006 | `lake_dose.py`, with `rank_statistics.py` and the atomic masses of `formula_carbon.py` | the five tables of `data/reche2025/` | `python analysis/lake_dose.py` | five tables `results/lake-*.csv`: per vial, per concentration, the single readings by size, the size before the binder, and the binder against the cations. The share is exact, over all 113,400 distinct assignments; no random number is drawn. The source's own vial means are found again as five of the seven column means, or the script stops |
| C-0007 to C-0013 and C-0020, the exchange of iron | `iron_exchange.py`, with `rank_statistics.py` | the tables of `data/thomasarrigo2018/` and `data/thomasarrigo2017/`, and `data/zhou2018/table-s5.csv` | `python analysis/iron_exchange.py` | eight tables `results/iron-*.csv`. Every amount and fraction is read from the working tables, the zero-hour rows included. The measure gives back the 56 values of exchange and the eleven compositions at even mixing that the sources print (C-0008) |
| C-0014 to C-0017 and C-0023, carbon as a share with its denominator | `formula_carbon.py` | `data/thomasarrigo2018/table-s1.csv`, `data/zhou2018/table-s1.csv` and `table-s2.csv` | `python analysis/formula_carbon.py` | three tables `results/carbon-*.csv`. The atomic masses are typed in the script from general knowledge, and so are the formulas of the eight small compounds of C-0023 |
| the measures themselves | `rank_statistics.py` | none | `python -m unittest tests.test_calculations` | ranks with ties, the rank correlation, and the exact share on a case small enough to count by hand |

C-0001, C-0002 and C-0006 are statements of absence and rest on the searches of `absences.py` above. C-0018 and C-0019 have no calculation. C-0021 and C-0022 are predictions of the first iteration that failed: the tests they name are those of C-0004, and of C-0012 and C-0013.

### The calculation of the second iteration

It reads no input: the formulas of its ten compounds are typed in the script, from general knowledge. `tests/test_calculations.py` regenerates its one table and compares it with the saved file.

| Claim | Script | Inputs | Command | What a run verifies |
| --- | --- | --- | --- | --- |
| C-0067, the balances of formulas | `formula_balance.py` | none | `python analysis/formula_balance.py` | `results/formula-balances.csv`, one row for each balance, with what is left over where one does not hold. The test holds each of the seven balances and the waters given off, compares the reader of formulas with that of `formula_carbon.py`, and builds three balances that have to fail |

### What each script writes

Every table under `analysis/results/`, with the script that writes it and what one row of it is, in the words of the script's own description. The working tables that the scripts read out of the sources are under `data/`, and the README of each folder there names them.

| File | Written by | One row is |
| --- | --- | --- |
| `results/searches.csv` | `absences.py` | one search: the input, its SHA-256, the pattern, how many occurrences |
| `results/search-hits.csv` | `absences.py` | one occurrence: its place in the input and the words around it |
| `results/water-chemistry.csv` | `water_chemistry.py` | one measured quantity: the five values as printed, and where the soil water stands |
| `results/water-extremes.csv` | `water_chemistry.py` | one water: in how many quantities it stands alone at the bottom or at the top |
| `results/lake-dose-vials.csv` | `lake_dose.py` | one vial |
| `results/lake-dose-summary.csv` | `lake_dose.py` | one way of making a vial one number |
| `results/lake-dose-readings.csv` | `lake_dose.py` | one concentration: the single readings under 1000 nm and above 5000 nm |
| `results/lake-size-before-the-binder.csv` | `lake_dose.py` | one hour of the first phase, before the binder |
| `results/lake-binder-over-cations.csv` | `lake_dose.py` | one lake: its calcium and iron against the concentrations of the binder |
| `results/iron-exchange.csv` | `iron_exchange.py` | ThomasArrigo and others 2018: one solid, dose and hour after the start |
| `results/iron-exchange-end.csv` | `iron_exchange.py` | ThomasArrigo and others 2018: one solid and dose at 840 hours, with and without the model |
| `results/iron-exchange-ranks.csv` | `iron_exchange.py` | ThomasArrigo and others 2018: one hour, dose and way of stating the carbon, with the rank correlations over the six solids; six points, a description and not a test |
| `results/iron-exchange-first-and-last.csv` | `iron_exchange.py` | ThomasArrigo and others 2018: one hour, dose and solid, the solid with the most carbon per iron or the floc, against the solid with none |
| `results/iron-exchange-2017.csv` | `iron_exchange.py` | ThomasArrigo and others 2017: one sample, dose and hour, with the exchange the source prints against the measure applied to the same row |
| `results/iron-exchange-2017-end.csv` | `iron_exchange.py` | ThomasArrigo and others 2017: one run at 168 hours |
| `results/iron-even-mixing.csv` | `iron_exchange.py` | both studies of ThomasArrigo and others: one sample and dose, with the fraction of even mixing computed here and as printed |
| `results/iron-exchange-zhou.csv` | `iron_exchange.py` | Zhou and others 2018: one day of the one solid, with the rounding of the printed fractions carried |
| `results/carbon-of-formulas.csv` | `formula_carbon.py` | one formula: the two repeating units and the eight small compounds |
| `results/carbon-per-iron-2018.csv` | `formula_carbon.py` | one of the six solids of ThomasArrigo and others 2018 |
| `results/carbon-share-zhou.csv` | `formula_carbon.py` | one of the five solids of Zhou and others 2018 |
| `results/formula-balances.csv` | `formula_balance.py` | one balance of formulas |


## Simulations

A simulation lives in `simulations/<model>/` with a README that states the question it answers, its parameters, the command and the check. Report what the model shows and how sensitive that is to its parameters separately from empirical support: a simulation changes the status of no observation.
