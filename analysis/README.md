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

No file of anybody else's is committed. The seven inputs are listed in [`data/inputs.tsv`](../data/inputs.tsv) with their source, the date they were fetched, their size and their SHA-256.

```
python analysis/fetch_inputs.py            fetch what is absent into external/, refusing a file that differs
python analysis/fetch_inputs.py --check    say which are here and unchanged
```

Three of them are PDFs, and the tables are read from the text that **Poppler's** `pdftotext -layout` gives. Xpdf ships a program of the same name that lays the pages out otherwise, and it is refused. If Poppler's is not the `pdftotext` on the path, name it in the environment variable `PDFTOTEXT`. The working tables were made with Poppler 26.09.0 (`python analysis/pdf_text.py --tool` says what a machine has). A test that needs an input that is absent, or Poppler where there is none, is skipped and says so.

## Guide

One table row per calculation, with these columns: the claim, the script, its inputs, the command, and what a run verifies.

### Reading the sources

| Claim | Script | Inputs | Command | What a run verifies |
| --- | --- | --- | --- | --- |
| the working tables of the lake paper | `extract_lake.py` | the spreadsheet of Reche and others 2025 | `python analysis/extract_lake.py` | the labels of the blocks are where the script reads them; `tests/test_inputs.py` regenerates the three tables of `data/reche2025/` and compares them with the saved ones |
| the working table of the five waters | `extract_wu.py` | the supplement of Wu and others 2016 | `python analysis/extract_wu.py` | the head of the table is as expected and every row has five values; the same test compares `data/wu2016/table-s1.csv` |
| which water formed particles | `extract_wu.py` | `data/wu2016/formation.csv`, typed by hand, and the article of Wu and others 2016 | `python analysis/extract_wu.py --quotes` | every fragment of a sentence in the typed table is in the article's full text |
| the working tables of the three studies of iron | `extract_iron.py` | the three supporting-information PDFs | `python analysis/extract_iron.py` | every table comes out whole, by its count of rows; the same test compares the eleven tables of `data/thomasarrigo2018/`, `data/thomasarrigo2017/` and `data/zhou2018/`, and a second case holds values typed from the pages |
| what was looked for and not found | `absences.py` | the two articles, the Word supplement and the spreadsheet | `python analysis/absences.py` | `tests/test_sources.py` regenerates `results/searches.csv` and `results/search-hits.csv`, and holds the counts the statements of absence quote |
| a quotation is the source's own words | `quotes.py` | the source records and the claims, and the inputs they name | `python analysis/quotes.py` | every block quotation is in the text of its source; one from a source of which no text is held is listed as not held |


## Simulations

A simulation lives in `simulations/<model>/` with a README that states the question it answers, its parameters, the command and the check. Report what the model shows and how sensitive that is to its parameters separately from empirical support: a simulation changes the status of no observation.
