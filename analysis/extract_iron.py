"""The tables of three supplements on iron oxyhydroxide with organic matter, read into working tables.

Sources, each a PDF fetched into `external/` and checked against `data/inputs.tsv`, each under CC BY-NC 4.0:

- ThomasArrigo, Byrne, Kappler and Kretzschmar 2018, supporting information (doi 10.1021/acs.est.8b03206.s001)
- ThomasArrigo, Mikutta, Byrne, Kappler and Kretzschmar 2017, supporting information (doi 10.1021/acs.est.7b01495.s001)
- Zhou, Latta, Noor, Thompson, Borch and Scherer 2018, supporting information (doi 10.1021/acs.est.8b03407.s001)

The text is taken with Poppler's `pdftotext -layout` (see `pdf_text.py`) and the tables are read from the
lines of that text. Every value is written as the source prints it, digits and all; a cell the source leaves
empty or marks with a dash is empty here.

What it writes:

    data/thomasarrigo2018/table-s1.csv     carbon, iron and arsenic of the six solids, before and after the reaction
    data/thomasarrigo2018/table-s3.csv     the isotope composition of the solids' iron, of the added iron and of the whole system
    data/thomasarrigo2018/isotopes.csv     Tables S4 to S6: dissolved iron and its isotope fractions over time; the solid at the end
    data/thomasarrigo2018/minerals.csv     Tables S7 to S9: mineral fractions by X-ray diffraction over time
    data/thomasarrigo2018/table-s11.csv    the second method: populations of iron-57 by kind of site
    data/thomasarrigo2017/solids.csv       Table S2, the rows before the reaction: carbon, iron and arsenic of the four solids
    data/thomasarrigo2017/table-s3.csv     the isotope composition at equilibrium, as the authors compute it
    data/thomasarrigo2017/isotopes.csv     Tables S4 to S6, with the authors' own column of iron atoms exchanged
    data/zhou2018/table-s1.csv             the five kinds of organic matter: the carbon of the matter itself
    data/zhou2018/table-s2.csv             the five solids: carbon per iron, carbon of the solid, end mineral
    data/zhou2018/table-s5.csv             the isotope data of the one solid whose exchange the source computes

The row counts are asserted: a table that does not come out whole stops the run.

    python analysis/extract_iron.py

Standard library only, and Poppler's pdftotext on the machine.
"""

import csv
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inputs  # noqa: E402
import pdf_text  # noqa: E402

TA2018 = "external/thomasarrigo2018/es8b03206_si_001.pdf"
TA2017 = "external/thomasarrigo2017/es7b01495_si_001.pdf"
ZHOU2018 = "external/zhou2018/es8b03407_si_001.pdf"

NUM = r"\d+(?:\.\d+)?"
SOLIDS_2018 = ["Fh", "Fh-PGA_0.05", "Fh-PGA_0.7", "Fh-PGA_1.2", "Floc 5S", "Fh-PGA_2.5"]
HOURS_2018 = ["0", "6", "24", "72", "168", "336", "840"]
DOSE_OF_TABLE = {"4": "0.5", "5": "1.0", "6": "5.0", "7": "0.5", "8": "1.0", "9": "5.0"}
SOLIDS_2017 = ["5S", "5L", "Fh", "Fh-PGA"]
ZHOU_KINDS = ["PPHA", "ESHA", "SRFA", "PPFA", "SRNOM"]
ZHOU_QUOTES = ["there was 85 ± 3 % ferrihydrite in the coprecipitate"]


def need(condition, message):
    if not condition:
        raise ValueError(message)


def as_csv(rows):
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="\n").writerows(rows)
    return buffer.getvalue()


def cells_with_spread(text):
    """[(value, spread or '')] of a row whose cells are 'value' or 'value (spread)'; a dash is ('', '')."""
    out = []
    for m in re.finditer(r"(?<![\w.])(-|<?%s)(?:\s*\(\s*(%s)\s*\)?)?" % (NUM, NUM), text):
        out.append(("", "") if m.group(1) == "-" else (m.group(1), m.group(2) or ""))
    return out


# ---------------------------------------------------------------- ThomasArrigo and others 2018

def solid_2018(line):
    t = re.sub(r"\s+", " ", line).strip()
    t = re.sub(r"^Floc 5S[a-z]$", "Floc 5S", t)
    return t if t in SOLIDS_2018 else None


def ta2018_table_s1(lines):
    head = ["sample", "carbon_mg_per_g", "iron_mg_per_g", "arsenic_mg_per_g", "c_to_fe_synthesis_mol_per_mol",
            "c_to_fe_final_mol_per_mol"]
    for dose in ("0_5", "1_0", "5_0"):
        for what in ("carbon", "iron", "arsenic"):
            head += ["%s_after_%s_mg_per_g" % (what, dose), "%s_after_%s_spread" % (what, dose)]
    rows, inside = [head], False
    for line in lines:
        if line.strip().startswith("Table S1."):
            inside = True
            continue
        if inside and line.strip().startswith("Table S2."):
            break
        m = re.match(r"^\s*(Fh-PGA_%s|Floc 5S|Fh)\s+(\S.*)$" % NUM, line) if inside else None
        if not m:
            continue
        cells = cells_with_spread(m.group(2))
        need(len(cells) == 14, "Table S1 of 2018, %s: %d cells and 14 were expected" % (m.group(1), len(cells)))
        row = [m.group(1)] + [v for v, _ in cells[:5]]
        for value, spread in cells[5:]:
            row += [value, spread]
        rows.append(row)
    need([r[0] for r in rows[1:]] == SOLIDS_2018, "Table S1 of 2018 does not hold the six solids in order")
    return rows


def ta2018_table_s3(lines):
    rows, inside = [["iron", "dose_mmol_per_l", "f54_pct", "f56_pct", "f57_pct", "f58_pct"]], False
    four = r"\s+(%s)\s+(%s)\s+(%s)\s+(%s)\s+%s\s*$" % (NUM, NUM, NUM, NUM, NUM)
    for line in lines:
        if line.strip().startswith("Table S3."):
            inside = True
            continue
        if inside and re.match(r"^\s*Table S4", line):
            break
        if not inside:
            continue
        for label, start in (("natural iron of the solids", r"^\s*Natural abundance Fe\b.*?"),
                             ("added iron", r"^\s*Fe\(II\) solution\b.*?")):
            m = re.match(start + four, line)
            if m:
                rows.append([label, ""] + list(m.groups()))
        m = re.match(r"^\s*(0\.5|1\.0|5\.0)" + four, line)
        if m:
            rows.append(["whole system", m.group(1)] + list(m.groups()[1:]))
    need([r[0] for r in rows[1:]] == ["natural iron of the solids", "added iron"] + ["whole system"] * 3,
         "Table S3 of 2018 reads %r" % [r[0] for r in rows[1:]])
    return rows


def ta2018_series(lines):
    iso = [["sample", "dose_mmol_per_l", "hours", "fe2_dissolved_umol_per_l", "fe2_dissolved_spread",
            "f57_dissolved_pct", "f57_dissolved_spread", "iron_of_solid_umol_per_l", "iron_of_solid_spread",
            "f57_solid_pct", "f57_solid_spread", "r_solution_over_r_system", "iron_recovered_pct"]]
    mineral = [["sample", "dose_mmol_per_l", "hours", "preferred_orientation", "rwp", "gof", "ferrihydrite_pct",
                "magnetite_pct", "siderite_pct", "goethite_pct", "lepidocrocite_pct", "quartz_pct"]]
    mode = dose = sample = None
    for line in lines:
        m = re.match(r"\s*Table S([4-9])(?: cont(?:inued)?)?\.", line)
        if m:
            mode, dose, sample = ("iso" if int(m.group(1)) <= 6 else "mineral"), DOSE_OF_TABLE[m.group(1)], None
            continue
        if re.match(r"\s*(Table S1[01]|Figure S\d+)", line):
            mode = None
            continue
        if mode is None:
            continue
        name = solid_2018(line)
        if name:
            sample = name
            continue
        first = re.match(r"\s*(\d+)\s", line)
        if sample is None or not first or first.group(1) not in HOURS_2018:
            continue
        if mode == "iso":
            c = cells_with_spread(line)
            hours = c[0][0]
            if hours == "0":
                need(len(c) == 12, "isotope table, %s %s mM, hour 0: %d cells" % (sample, dose, len(c)))
                iso.append([sample, dose, hours, c[1][0], "", c[4][0], "", c[6][0], "", c[9][0], "", c[11][0], ""])
            elif len(c) == 7:
                iso.append([sample, dose, hours, c[1][0], c[1][1], c[4][0], c[4][1], "", "", "", "", c[6][0], ""])
            else:
                need(len(c) == 13 and hours == "840", "isotope table, %s %s mM, hour %s: %d cells" % (sample, dose, hours, len(c)))
                iso.append([sample, dose, hours, c[1][0], c[1][1], c[4][0], c[4][1], c[6][0], c[6][1], c[9][0], c[9][1],
                            c[11][0], c[12][0]])
        else:
            rest = line[first.end():]
            po = re.match(r"\s*(Lp|Gt)\s", rest)
            c = re.findall(r"(?<![\w.])(?:%s|-)(?![\w.])" % NUM, rest[po.end():] if po else rest)
            need(len(c) == 8, "mineral table, %s %s mM, hour %s: %d cells" % (sample, dose, first.group(1), len(c)))
            mineral.append([sample, dose, first.group(1), po.group(1) if po else ""] + ["" if x == "-" else x for x in c])
    want = len(SOLIDS_2018) * 3 * len(HOURS_2018)
    need(len(iso) - 1 == want, "isotope tables of 2018: %d rows and %d were expected" % (len(iso) - 1, want))
    need(len(mineral) - 1 == want, "mineral tables of 2018: %d rows and %d were expected" % (len(mineral) - 1, want))
    return iso, mineral


def ta2018_table_s11(lines):
    rows = [["sample", "treatment", "species", "population_pct", "fit_error"]]
    inside, sample, treatment = False, None, None
    species = r"(Fh/Gt|Fe\(II\)-D|Fe\(III\)-S3|Fh|Gt|Lp|\(-\))"
    for line in lines:
        if re.match(r"\s*Table S11", line):
            inside = True
            continue
        if inside and re.match(r"^\s*a\s*$", line):
            inside = False
            continue
        if not inside:
            continue
        m = re.match(r"^\s*(Fh-PGA_%s|Floc 5S|Fh)?\s*(initial|%s mM Fe\(II\))?[a-z]?\s+%s\s+(.*)$" % (NUM, NUM, species), line)
        if not m:
            continue
        sample = m.group(1) or sample
        treatment = (m.group(2) or treatment)
        if m.group(3) == "(-)":
            rows.append([sample, treatment, "not measured", "", ""])
            continue
        last = re.search(r"(%s)(?:\s*±\s*(%s))?\s*$" % (NUM, NUM), m.group(4))
        need(last is not None, "Table S11 of 2018: no population on the line of %s, %s, %s" % (sample, treatment, m.group(3)))
        rows.append([sample, treatment, m.group(3), last.group(1), last.group(2) or ""])
    need(len(rows) - 1 == 42, "Table S11 of 2018: %d rows and 42 were expected" % (len(rows) - 1))
    return rows


# ---------------------------------------------------------------- ThomasArrigo and others 2017

def ta2017_solids(lines):
    rows, inside = [["sample", "arsenic_as_printed_mg_per_kg", "carbon_as_printed_mg_per_kg", "iron_as_printed_mg_per_kg",
                     "carbon_mg_per_g", "iron_mg_per_g"]], False

    def grams(printed):
        m = re.match(r"^(%s)(?:×10(\d))?$" % NUM, printed)
        return "" if not m else ("%g" % (float(m.group(1)) * 10 ** int(m.group(2) or 0) / 1000.0))

    for line in lines:
        if line.strip().startswith("Table S2."):
            inside = True
            continue
        if inside and line.strip().startswith("Determined in duplicates"):
            break
        m = re.match(r"^\s*(5S|5L|Fh-PGA|Fh)\s+initial\s+(\S.*)$", line) if inside else None
        if not m:
            continue
        c = re.findall(r"<?%s(?:×10\d)?" % NUM, m.group(2))
        need(len(c) == 13, "Table S2 of 2017, %s: %d cells and 13 were expected" % (m.group(1), len(c)))
        rows.append([m.group(1), c[1], c[2], c[4], grams(c[2]), grams(c[4])])
    need([r[0] for r in rows[1:]] == SOLIDS_2017, "Table S2 of 2017 does not hold the four solids in order")
    return rows


def ta2017_table_s3(lines):
    rows = [["sample", "fe2_added_mmol_per_l", "ph", "f54_at_equilibrium_pct", "f56_at_equilibrium_pct",
             "f57_at_equilibrium_pct", "f58_at_equilibrium_pct"]]
    inside, sample = False, None
    for line in lines:
        if line.strip().startswith("Table S3."):
            inside = True
            continue
        if inside and line.strip().startswith("Abbreviations"):
            break
        m = re.match(r"^\s*(5S|5L|Fh-PGA|Fh)?\s*(%s) mM Fe\(II\) pH (%s)\s+(%s)\s+(%s)\s+(%s)\s+(%s)\s*$"
                     % (NUM, NUM, NUM, NUM, NUM, NUM), line) if inside else None
        if m:
            sample = m.group(1) or sample
            rows.append([sample] + list(m.groups()[1:]))
    need(len(rows) - 1 == 8, "Table S3 of 2017: %d rows and 8 were expected" % (len(rows) - 1))
    return rows


def ta2017_isotopes(lines):
    rows = [["table", "fe2_added_mmol_per_l", "ph", "sample", "hours", "fe2_dissolved_umol", "fe2_dissolved_spread",
             "f57_dissolved_pct", "f57_dissolved_spread", "iron_atoms_exchanged_pct", "iron_atoms_exchanged_spread",
             "iron_of_solid_umol", "f57_solid_pct", "iron_recovered_pct"]]
    table = treatment = sample = None
    data = False
    top = pending = None
    plain = re.compile(r"^(?:\s*%s)+\s*$" % NUM)
    for line in lines:
        m = re.match(r"\s*Table S([456])\.\s*(.*)$", line)
        if m:
            table, data, top, pending = "S" + m.group(1), False, None, None
            t = re.search(r"treatment (%s) mM 57Fe\(II\) at pH (%s)" % (NUM, NUM), m.group(2))
            treatment = (t.group(1), t.group(2)) if t else treatment
            continue
        if table and "(hours)" in line:
            data = True
            continue
        if data and (line.strip() == "a" or "Errors in parenthesis" in line):
            data = False
            continue
        if not data or not line.strip():
            continue
        named = re.match(r"^\s*(5S|5L|Fh-PGA|Fh)\s+(\S.*)$", line)
        if named:
            c = re.findall(NUM, named.group(2))
            need(len(c) == 8 and c[0] == "0" and top is not None, "%s: the row of hour 0 of %s reads %r" % (table, named.group(1), c))
            sample = named.group(1)
            rows.append([table, treatment[0], treatment[1], sample, "0", c[1], "", c[4], "", "", "", c[6], top[2], ""])
            top = None
            continue
        if line.strip().startswith("("):
            if pending and "hours" in pending:
                s = re.findall(r"\((%s)\)" % NUM, line)
                v = pending["values"]
                need(len(s) == len(v), "%s, %s, hour %s: %d spreads for %d values" % (table, sample, pending["hours"], len(s), len(v)))
                solid = [pending.get("solid", ""), v[7] if len(v) == 11 else "", pending.get("recovery", "")]
                rows.append([table, treatment[0], treatment[1], sample, pending["hours"], v[0], s[0], v[3], s[3],
                             v[-2], s[-2]] + solid)
                pending = None
            continue
        if not plain.match(line):
            continue
        c = re.findall(NUM, line)
        if len(c) == 4 and pending is None:
            top = c
        elif len(c) in (7, 11):
            pending = {"values": c}
        elif len(c) in (1, 3) and pending is not None:
            pending["hours"] = c[0]
            if len(c) == 3:
                pending["solid"], pending["recovery"] = c[1], c[2]
    need(len(rows) - 1 == 64, "isotope tables of 2017: %d rows and 64 were expected" % (len(rows) - 1))
    return rows


# ---------------------------------------------------------------- Zhou and others 2018

def zhou_table_s2(lines):
    rows = [["organic_matter", "c_to_fe_nominal_mol_per_mol", "c_to_fe_measured_mol_per_mol",
             "carbon_of_solid_pct_as_the_source_computes_it", "end_minerals"]]
    inside, kind, found = False, None, {}
    for line in lines:
        if "Table S2." in line:
            inside = True
            continue
        if inside and "C/Fe ratio calculated" in line:
            break
        if not inside:
            continue
        m = re.match(r"^\s*(?:(%s)\s+)?(\S.*?)\s+(G|Fh)\s*$" % "|".join(ZHOU_KINDS), line)
        if not m:
            continue
        kind = m.group(1) or kind
        entry = found.setdefault(kind, {"composition": None, "minerals": []})
        entry["minerals"].append(m.group(3))
        numbers = re.findall(r"(?<![\w./])%s(?![\w./])" % NUM, m.group(2))
        if len(numbers) == 5:
            need(entry["composition"] is None, "Table S2 of Zhou: two rows of composition for %s" % kind)
            entry["composition"] = numbers[:3]
    need(list(found) == ZHOU_KINDS, "Table S2 of Zhou: the kinds read are %r" % list(found))
    for kind in ZHOU_KINDS:
        need(found[kind]["composition"] is not None, "Table S2 of Zhou: no composition for %s" % kind)
        rows.append([kind] + found[kind]["composition"] + ["+".join(sorted(set(found[kind]["minerals"])))])
    return rows


ZHOU_MATTERS = ["Suwannee River Fulvic Acid", "Suwannee River NOM", "Elliot Soil Humic Acid", "Pahokee Peat Humic Acid",
                "Pahokee Peat Fulvic Acid"]


def zhou_table_s1(lines):
    """The five kinds of organic matter as the source compiles them: carbon of the matter itself, and four properties."""
    rows = [["organic_matter", "carbon_of_the_matter_pct", "carboxyl", "phenolic", "aromatic_pct", "aliphatic_pct"]]
    inside = False
    for line in lines:
        if "Table S1." in line:
            inside = True
            continue
        if inside and "humic acid and fulvic acid are operationally defined" in line:
            break
        m = re.match(r"^\s*(%s)[a-d]?\s+(%s)\s+(%s)\s+(%s)\s+(%s)\s+(%s)\s*$"
                     % ("|".join(ZHOU_MATTERS), NUM, NUM, NUM, NUM, NUM), line) if inside else None
        if m:
            rows.append(list(m.groups()))
    need([r[0] for r in rows[1:]] == ZHOU_MATTERS, "Table S1 of Zhou holds %r" % [r[0] for r in rows[1:]])
    return rows


def zhou_table_s5(lines):
    """The isotope data of the one solid whose exchange the source computes: one row per day sampled."""
    rows = [["days", "fe2_dissolved_umol", "fe2_dissolved_spread", "f57_dissolved", "f57_dissolved_spread",
             "fe2_extracted_umol", "fe2_extracted_spread", "f57_extracted", "f57_extracted_spread",
             "iron_of_solid_umol", "iron_of_solid_spread", "f57_solid", "f57_solid_spread"]]
    inside = False
    cell = r"(NA|%s)\s*(?:\(\s*(%s)\s*\))?" % (NUM, NUM)
    for line in lines:
        if "Table S5." in line:
            inside = True
            continue
        if inside and "Around 80% of sorbed Fe(II)" in line:
            break
        m = re.match(r"^\s*(0\.083|0|1|7|14)\s+(\S.*)$", line) if inside else None
        if not m:
            continue
        c = re.findall(cell, m.group(2))
        need(len(c) == 12, "Table S5 of Zhou, day %s: %d cells and 12 were expected" % (m.group(1), len(c)))
        blank = lambda pair: ["" if pair[0] == "NA" else pair[0], pair[1]]  # noqa: E731
        rows.append([m.group(1)] + blank(c[0]) + blank(c[1]) + blank(c[4]) + blank(c[5]) + blank(c[8]) + blank(c[9]))
    need([r[0] for r in rows[1:]] == ["0", "0.083", "1", "7", "14"], "Table S5 of Zhou holds the days %r" % [r[0] for r in rows[1:]])
    return rows


def missing_quotes(text):
    flat = re.sub(r"\s+", " ", text)
    return [q for q in ZHOU_QUOTES if q not in flat]


# ---------------------------------------------------------------- everything

def lines_of(rel, fetch_text=None):
    inputs.read(rel)
    return (fetch_text or pdf_text.text)(os.path.join(inputs.ROOT, rel)).split("\n")


def texts(only=None):
    """{relative path: text} of the working tables, from the fetched inputs. `only` names one source folder."""
    out = {}
    if only in (None, "thomasarrigo2018"):
        lines = lines_of(TA2018)
        iso, mineral = ta2018_series(lines)
        out["data/thomasarrigo2018/table-s1.csv"] = as_csv(ta2018_table_s1(lines))
        out["data/thomasarrigo2018/table-s3.csv"] = as_csv(ta2018_table_s3(lines))
        out["data/thomasarrigo2018/isotopes.csv"] = as_csv(iso)
        out["data/thomasarrigo2018/minerals.csv"] = as_csv(mineral)
        out["data/thomasarrigo2018/table-s11.csv"] = as_csv(ta2018_table_s11(lines))
    if only in (None, "thomasarrigo2017"):
        lines = lines_of(TA2017)
        out["data/thomasarrigo2017/solids.csv"] = as_csv(ta2017_solids(lines))
        out["data/thomasarrigo2017/table-s3.csv"] = as_csv(ta2017_table_s3(lines))
        out["data/thomasarrigo2017/isotopes.csv"] = as_csv(ta2017_isotopes(lines))
    if only in (None, "zhou2018"):
        lines = lines_of(ZHOU2018)
        gone = missing_quotes("\n".join(lines))
        need(not gone, "not in the supplement of Zhou and others: %r" % gone)
        out["data/zhou2018/table-s1.csv"] = as_csv(zhou_table_s1(lines))
        out["data/zhou2018/table-s2.csv"] = as_csv(zhou_table_s2(lines))
        out["data/zhou2018/table-s5.csv"] = as_csv(zhou_table_s5(lines))
    return out


def main():
    print("Poppler pdftotext %s; the working tables were made with %s" % (pdf_text.tool()[1], pdf_text.MADE_WITH))
    for rel, text in texts().items():
        target = os.path.join(inputs.ROOT, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with io.open(target, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote %s (%d rows)" % (rel, text.count("\n") - 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
