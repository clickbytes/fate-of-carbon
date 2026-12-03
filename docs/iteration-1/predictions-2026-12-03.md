# Predictions written before the data were opened, 3 December 2026

Written after reading the main texts (Wu et al. 2016, Reche et al. 2025, both already read by the repository at version 5.204) and
before opening (a) the supplementary document of Wu et al. 2016 and (b) the sheet of the binder at five concentrations in the
second experiment of Reche et al. 2025, which the repository's reanalysis (`analysis/lake_particles.py`) does not read.

## W1. Table S1 of Wu et al. 2016: the chemistry of the five waters

- Measure: for each water (seawater; hot springs Jiaoxi, Wulai, YMS; soil water) the dissolved organic carbon, calcium, magnesium
  and conductivity of Table S1; outcome, known from the main text: whether the water filtered through 0.22 um showed a size
  increase the authors mark as significant (Figs 1, 3, 4).
- Prediction: dissolved organic carbon does not order the waters by formation. Soil water, which formed no particles without
  added salt, holds more of it than seawater (0.547 ppm), which did; calcium or conductivity is lowest in the soil water.
- Competing explanation: organic matter is the scaffold, and waters richer in it form particles more readily.
- Rejected if: soil water holds less dissolved organic carbon than seawater, or every water that formed particles holds more
  than every water that did not.
- Limits: five waters, one laboratory; carbon cannot be separated from ions or pH; a description and not a test.

## W2. Carbon in the particles

- Prediction: neither Table S1 nor Table S2 nor any supplementary figure gives carbon in the particles with a denominator of
  mass (no elemental analysis, total organic carbon or thermogravimetry of the pellets). The carbon peak of the EDX spectra is
  not usable: the grids carry a Formvar-carbon film (main text, Methods).
- Rejected if: such a value is there.

## L1. Reche et al. 2025, second experiment: the binder at five concentrations

- Measure: mean size by light scattering at each concentration of the binder; a reading is not an independent sample
  (repository, version 5.130).
- Prediction: (a) each of the five doses exceeds the molar sum of calcium and iron in either lake water (under 0.05 mmol/L);
  (b) so the size after the binder shows no dose-response: rank correlation of dose and size between -0.7 and +0.7, and the
  sizes at the lowest and the highest dose within a factor of two; (c) at no dose does the size return to that of the water
  before assembly (0.14 to 0.65 um): a remainder of at least 1 um resists the binder.
- Competing explanations: the particle is held only by bridges the binder reaches, so it collapses fully; or the binder acts by
  its bulk (ionic strength, pH), so size falls with dose.
- Rejected if: (b) the rank correlation is 0.9 or more in size with a twofold change; (c) a mean size of 0.65 um or less at any dose.
- Not known when this was written: the doses, which lake, how many vials. The program is written after the first look.

## F1. Iron particles with organic matter, the exchange of iron traced by an isotope (added 3 December 2026, later the same day)

Written after W1, W2 and L1 were read off, from the titles of three papers and from memory of one abstract (Zhou and others 2018:
ferrihydrite precipitated together with fulvic acid or river organic matter kept its mineral form while most of its iron mixed
with dissolved iron). Not yet read: the abstracts or texts of ThomasArrigo and others 2017 (natural flocs) and 2018 (made
coprecipitates), any table of any of the three. What is known from memory is the direction in one study, and is marked so.

- Measure, per sample (one natural floc or one coprecipitate at a stated ratio of carbon to iron): the share of the solid's iron
  atoms exchanged with dissolved iron(II), from the tracer; the share of the starting mineral that remains; the carbon of the
  solid with its denominator.
- Prediction: (1) every natural floc shows exchange of more than a quarter of its iron within the experiment; (2) within a
  study, the more carbon per iron, the more of the starting mineral remains; (3) exchange does not fall in step: at the highest
  carbon per iron it is at least half of what it is at the lowest; (4) the carbon of the made coprecipitates is under 20 percent
  of dry mass wherever it can be computed from reported numbers, and that of natural flocs between 10 and 40 percent: neither
  group is selected by standing near 48 percent.
- Competing explanation: the organic matter covers the surface, so the mineral is kept because little is exchanged; exchange
  falls as preservation rises.
- Rejected if: exchange at the highest carbon per iron is under half of that at the lowest; or preservation does not rise with
  carbon per iron; or a natural floc shows under 10 percent exchange.

## F2. The kind of organic matter against its amount (added 3 December 2026, after F1 was read off the two supplements of
ThomasArrigo and others, before the supplement of Zhou and others 2018 is opened)

Known from the abstract of Zhou and others: ferrihydrite precipitated with humic acid turned to goethite; with fulvic acid and
with river organic matter it did not, while about 85 percent of its iron mixed with the dissolved iron. Not known: the carbon
per iron of any of those solids.

- Prediction: the solids overlap in carbon per iron. At least one humic-acid solid that transformed holds as much carbon per
  iron as (or more than) a fulvic or river-matter solid that did not. So the amount of carbon does not order the outcome
  across kinds of organic matter; the kind does.
- Competing explanation: the humic solids simply held less carbon per iron than the others, and amount explains it as in the
  series of ThomasArrigo and others.
- Rejected if: every humic solid that transformed has less carbon per iron than every fulvic or river-matter solid that did not.
