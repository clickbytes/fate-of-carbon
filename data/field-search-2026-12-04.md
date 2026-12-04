# Field literature search, 4 December 2026

T-0017 asks whether peptide or nucleotide chains and bounded organic bodies were reported in field material from meteorites, returned samples and terrestrial hydrothermal systems. Q-0010 also needs evidence for formation today and for loss at the same site. Q-0011 asks where a first product went next. A returned object, formation during workup, an imposed field exposure and observation of native formation each receive a separate reading.

## Index runs

Search date 2026-12-04. Europe PMC REST search, all indexed years, no organism or document-type restriction. Run the exact expression shown with the wrapper `TITLE_ABS:(expression)`. Counts are the returned `hitCount` on that date. Searching the index again can change them. The count includes matching preprints and reviews. The table after this one places the distinct records.

```sh
curl -G "https://www.ebi.ac.uk/europepmc/webservices/rest/search" --data-urlencode "query=TITLE_ABS:(Yamato-791198 AND dipeptides)" --data "format=json" --data "pageSize=100"
```

The first 32 runs returned 37 distinct identifiers. For the abstract screen request `resultType=core` using `EXT_ID:(id1 OR id2 …)`, or the original query. For runs 33 and 36 page through the core results from `cursorMark=*`, passing back each response’s `nextCursorMark`. The unquoted term `Wild-2` generated many unrelated matches. Each title and abstract was tested for a literal setting using the case-insensitive regular expression below. All surviving records appear in the screen. Runs 39–41 replace the ambiguous token and add meteorite or comet terminology. Named-source lookup and citation tracing below supplement the database checks.

```text
(?i)\b(?:Murchison|Tagish(?: Lake)?|chondrites?|chondritic|Ryugu|Bennu|Stardust|Wild[ -]2|(?:comet\s+)?67P(?:/Churyumov.Gerasimenko)?)\b
```

| Run | Expression inside TITLE_ABS | Hits |
| ---: | --- | ---: |
| 1 | `meteorite AND peptide AND intact` | 0 |
| 2 | `meteorite AND nucleotide AND strand` | 0 |
| 3 | `asteroid AND peptide AND return` | 0 |
| 4 | `meteorite AND vesicle AND membrane` | 0 |
| 5 | `asteroid AND vesicle` | 2 |
| 6 | `micrometeorite AND protocell` | 2 |
| 7 | `hydrothermal AND peptide AND abiotic` | 6 |
| 8 | `hydrothermal AND protocell` | 18 |
| 9 | `terrestrial AND hydrothermal AND nucleotide AND polymer` | 0 |
| 10 | `glycylglycine AND comet` | 0 |
| 11 | `meteorite AND dipeptide` | 3 |
| 12 | `meteorite AND peptide polymer` | 0 |
| 13 | `meteoritic AND nanoglobule` | 0 |
| 14 | `meteorite AND nanoglobule` | 0 |
| 15 | `Ryugu AND peptide` | 0 |
| 16 | `Bennu AND peptide` | 0 |
| 17 | `Ryugu AND vesicle` | 0 |
| 18 | `Bennu AND vesicle` | 0 |
| 19 | `Ryugu AND strand` | 0 |
| 20 | `Bennu AND strand` | 0 |
| 21 | `Ryugu AND nucleotide polymer` | 0 |
| 22 | `Bennu AND nucleotide polymer` | 0 |
| 23 | `Yamato-791198 AND dipeptides` | 1 |
| 24 | `Tagish AND globules` | 1 |
| 25 | `Murchison AND boundary structures` | 1 |
| 26 | `"Bison Pool" AND vesicles AND (turnover OR removal OR lifetime)` | 0 |
| 27 | `"Midway Geyser Basin" AND vesicles AND (turnover OR removal OR lifetime)` | 0 |
| 28 | `"Tagish Lake" AND globules AND (permeability OR regeneration OR repair)` | 0 |
| 29 | `"Kidd Creek" AND acetate AND turnover` | 2 |
| 30 | `"membrane assembly driven by a biomimetic coupling reaction"` | 1 |
| 31 | `"Murchison" AND "dipeptides"` | 1 |
| 32 | `(Ryugu OR Bennu) AND (nanoglobules OR nanoglobule OR globules)` | 1 |
| 33 | `(Murchison OR chondrite* OR Ryugu OR Bennu OR Stardust OR Wild-2 OR 67P) AND (oligonucleotide* OR oligoribonucleotide* OR polynucleotide*)` | 959 |
| 34 | `(hydrothermal OR "hot spring") AND (oligonucleotide* OR oligoribonucleotide* OR polynucleotide*) AND (abiotic OR prebiotic)` | 3 |
| 35 | `(hydrothermal OR "hot spring") AND (dipeptide* OR oligopeptide*) AND (abiotic OR prebiotic)` | 13 |
| 36 | `(Murchison OR Tagish OR Ryugu OR Bennu OR Stardust OR Wild-2 OR 67P) AND (vesicles OR "hollow organic" OR "organic nanoglobules")` | 1107 |
| 37 | `(Murchison OR "Yamato-791198" OR Ryugu OR Bennu OR 67P OR Stardust) AND (dipeptide* OR glycylglycine OR oligopeptide*)` | 1 |
| 38 | `"Kidd Creek" AND formate AND (removal OR consumption OR turnover)` | 0 |
| 39 | `(Murchison OR chondrite* OR meteorite* OR Ryugu OR Bennu OR cometary OR "comet 67P") AND (oligonucleotide* OR oligoribonucleotide* OR polynucleotide*)` | 2 |
| 40 | `(Murchison OR "Tagish Lake" OR Ryugu OR Bennu OR "comet 67P") AND (vesicles OR "hollow organic" OR "organic nanoglobules")` | 5 |
| 41 | `(Murchison OR "Tagish Lake" OR Ryugu OR Bennu OR cometary) AND (vesicles OR "organic globules" OR "organic nanoglobules")` | 8 |

For run 33 all 959 records went through the setting filter and zero passed. For run 36 all 1,107 went through and seven passed, including two biomedical uses of “stardust”. These are counts of a mechanical text screen. The follow-up runs include terms the setting filter does not contain. The search makes no inference from the excluded records about what a different terminology could retrieve.

## Disposition by record

The identifier is the Europe PMC identifier. Numeric identifiers are PubMed IDs. The scope of each disposition is the indexed title and abstract unless a source record gives a deeper reading. Repeated identifiers across queries occupy one row. A separate preprint identifier keeps its own row and points to the overlap.

| Identifier | Run(s) | Publication | Disposition |
| --- | --- | --- | --- |
| 18305245 | 5 | Vesicular glutamate transporter 3 is required for synaptic transmission in zebrafish hair cells | Biological vesicles in animals. “Asteroid” identifies a mutant or an echinoderm. |
| 37281132 | 5 | Pigmented Follicle Cells and the Maturation of Oocytes in the Sand Dollar, Dendraster excentricus: (echinoid/follicle cells/oogenesis/maturation) | Biological vesicles in animals. “Asteroid” identifies a mutant or an echinoderm. |
| 42436236 | 6 | Protocell formation on micrometeorites | Micrometeorite surfaces contacted supplied lipids. Same experiment, preprint and article. No native vesicle documented. |
| PPR998784 | 6 | Protocell formation on micrometeorites | Micrometeorite surfaces contacted supplied lipids. Same experiment, preprint and article. No native vesicle documented. |
| 19037745 | 7, 35 | An evaluation of the critical parameters for abiotic peptide synthesis in submarine hydrothermal systems | Simulated vent conditions. At 0.1 M starting glycine and 250 °C for under 20 min, oligomers up to tetramers were detected. Below 150 °C the longest detected products were the dimer and its cyclic counterpart. The abstract gives no numerical assay limit. |
| 24652580 | 7 | Thermodynamic prediction of glycine polymerization as a function of temperature and pH consistent with experimentally obtained results | Thermodynamic estimates for glycine polymerization. These leave field concentrations and in-place formation open. |
| 33788055 | 7 | Histidine Self-assembly and Stability on Mineral Surfaces as a Model of Prebiotic Chemical Evolution: An Experimental and Computational Approach | Experiments on supplied histidine and mineral surfaces. A chain isolated in the field is outside the measurement. |
| 34591607 | 7 | Testing Abiotic Reduction of NAD+ Directly Mediated by Iron/Sulfur Minerals | Mineral-mediated reduction of a supplied cofactor. No native chain or compartment identified. |
| 40313818 | 7 | Bivalent Surface Attachment via Cysteine Thiol Results in Efficient and Stereoselective Abiotic Peptide Synthesis | Peptide formation from supplied amino acids on a silicate surface in an experiment. |
| 42285405 | 7, 8 | Thermodynamic ontogeny: From hydrothermal thioesters to a protein world | Proposed framework or evolutionary scenario. No candidate natural sample measured for this question. |
| 19601679 | 8 | Formation of protocell-like vesicles in a thermal diffusion column | Supplied oleic acid concentrated and formed vesicles in a thermal diffusion apparatus. |
| 23260134 | 8 | The origin of membrane bioenergetics | Proposed framework or evolutionary scenario. No candidate natural sample measured for this question. |
| 25780958 | 8 | Coupled phases and combinatorial selection in fluctuating hydrothermal pools: a scenario to guide experimental approaches to the origin of cellular life | Review, perspective or scenario. Primary field observation of the target would need a separate source. |
| 27486248 | 8 | Wavy membranes and the growth rate of a planar chemical garden: Enhanced diffusion and bioenergetics | Inorganic manganese hydroxide membrane grown in a laboratory microchannel. |
| 31686020 | 8 | Promotion of protocell self-assembly from mixed amphiphiles at the origin of life | Prepared mixed amphiphiles assemble under alkaline saline conditions. |
| 33085498 | 8 | Greenalite Nanoparticles in Alkaline Vent Plumes as Templates for the Origin of Life | Natural mineral templates and a proposed role for them in membrane growth. No native organic membrane identified. |
| 33198206 | 8 | Macrobiont: Cradle for the Origin of Life and Creation of a Biosphere | Proposed framework or evolutionary scenario. No candidate natural sample measured for this question. |
| 38336225 | 8 | The tri-flow adaptiveness of codes in major evolutionary transitions | Proposed framework or evolutionary scenario. No candidate natural sample measured for this question. |
| 39230713 | 8 | Perspective: Protocells and the Path to Minimal Life | Review, perspective or scenario. Primary field observation of the target would need a separate source. |
| 39353593 | 8 | The Potential of Artificial Cells Functioning under <i>In Situ</i> Deep-Sea Conditions | Preformed artificial vesicles were taken to sea and deployed at depth. The field observation concerns survival of supplied vesicles. |
| 39573916 | 8 | Thermophilic Behavior of Heat-Dissociative Coacervate Droplets | Prepared coacervate droplets in imposed gradients. |
| 41654076 | 8 | Thermodynamic ontogeny: The emergence of persistence and complexity in pre-genetic chemical systems | Proposed framework or evolutionary scenario. No candidate natural sample measured for this question. |
| 42664031 | 8 | Rethinking the origin of life at seafloor hydrothermal vents | Review, perspective or scenario. Primary field observation of the target would need a separate source. |
| 42805301 | 8 | Emergence, cavity reorganization, and open-water persistence of membrane-rich organization under coupled field dynamics | Simulation of membrane organization, including persistence after release. |
| 42846978 | 8 | The role of minerals in prebiotic evolution: Implications for identifying worlds with the potential for life's origin | Review, perspective or scenario. Primary field observation of the target would need a separate source. |
| PPR1186031 | 8 | Painlevé Dynamics and the Origin of Life: A Universal Chemical Pathway | Proposed framework or evolutionary scenario. No candidate natural sample measured for this question. |
| PPR1333328 | 8 | Protocells reproduce morphological and chemical signatures of early microfossils | Laboratory protocells reproduce signatures used for assigning microfossils. This is a specificity control. |
| 12458738 | 11 | The Perseus Exobiology mission on MIR: behaviour of amino acids and peptides in Earth orbit | Space exposure of supplied samples. The experiment measures survival of material taken into orbit. |
| 22680689 | 11 | The PROCESS experiment: exposure of amino acids in the EXPOSE-E experiment on the international space station and in laboratory simulations | Space exposure of supplied samples. The experiment measures survival of material taken into orbit. |
| 27757771 | 11 | The Influence of Mineral Matrices on the Thermal Behavior of Glycine | A glycine feed was heated with mineral matrices. The peptides were recovered after treatment. |
| 12185674 | 23, 31, 37 | Dipeptides and diketopiperazines in the Yamato-791198 and Murchison carbonaceous chondrites | Glycylglycine and cyclic dimer in processed meteorite extracts. Indigenous assignment by the authors. S-0051 and the independent targeted search S-0052. |
| 17138898 | 24, 41 | Organic globules in the Tagish Lake meteorite: remnants of the protosolar disk | Isotope measurements of globules in Tagish Lake sections. S-0054, read alongside S-0053 and S-0059. Origin evidence and assembly mechanism are separate. |
| 3796965 | 25 | Role of amphiphilic compounds in the evolution of membrane structure on the early earth | Material extracted from Murchison forms boundaries under laboratory conditions. Compare the same author’s earlier original S-0040. |
| 39443486 | 29 | Isotopic evidence of acetate turnover in Precambrian continental fracture fluids | Isotope clock applied to fracture-water acetate. Same study, article and preprint. The steady-state condition is in C-0072. |
| PPR837873 | 29 | Isotopic evidence of acetate turnover in the Precambrian continental crust | Isotope clock applied to fracture-water acetate. Same study, article and preprint. The steady-state condition is in C-0072. |
| 22239722 | 30 | Membrane assembly driven by a biomimetic coupling reaction | Directly coupled laboratory synthesis and assembly in the same emulsion. S-0057, C-0077 and C-0074. |
| 36821663 | 32 | Macromolecular organic matter in samples of the asteroid (162173) Ryugu | Ryugu returned material contains organic nanoglobules, with evidence of extraterrestrial provenance. The abstract does not establish a hollow compartment or the assembly of its boundary. Distinct sample from Tagish Lake. |
| 17443882 | 34 | From interstellar amino acids to prebiotic catalytic peptides: a review | Review, perspective or scenario. Primary field observation of the target would need a separate source. |
| 43062334 | 34 | A kinetic error filtering mechanism for enzyme-free copying of nucleic acid sequences | Kinetic model for copying under cycling conditions. Preprint and article report the same study. |
| PPR380338 | 34 | A kinetic error filtering mechanism for enzyme-free copying of nucleic acid sequences | Kinetic model for copying under cycling conditions. Preprint and article report the same study. |
| 11196573 | 35 | Hydrothermal circulation of seawater through hot vents and contribution of interface chemistry to prebiotic synthesis | Laboratory oligomerization from supplied starting compounds under simulated hydrothermal conditions. |
| 11536826 | 35 | Modelling of the prebiotic synthesis of oligopeptides: silicate catalysts help to overcome the critical stage | Laboratory oligomerization from supplied starting compounds under simulated hydrothermal conditions. |
| 11889914 | 35 | Prebiotic oligomerization on or inside lipid vesicles in hydrothermal environments | Laboratory oligomerization from supplied starting compounds under simulated hydrothermal conditions. |
| 18253712 | 35 | One-step formation of oligopeptide-like molecules from Glu and Asp in hydrothermal environments | Laboratory oligomerization from supplied starting compounds under simulated hydrothermal conditions. |
| 33537892 | 35 | D-Amino acid substituted peptides as potential alternatives of homochiral L-configurations | Computational analysis of amino-acid substitutions in peptides. Two versions of one study. |
| 35687146 | 35 | Nano-pulsed discharge plasma-induced abiotic oligopeptide formation from diketopiperazine | Oligopeptides measured after plasma treatment of a supplied cyclic dipeptide. |
| 36308060 | 35 | Prebiotic Formation of Catalytically Active Dipeptides via Trimetaphosphate Activation | Laboratory preparation of peptides using phosphate reagents. |
| 37947915 | 35 | The First Nucleic Acid Strands May Have Grown on Peptides via Primeval Reverse Translation | Proposed mechanism of nucleic-acid formation on peptides. Same study in two versions. |
| 39174757 | 35 | Phosphoric acid salts of amino acids as a source of oligopeptides on the early Earth | Laboratory preparation of peptides using phosphate reagents. |
| 9933163 | 35 | Elongation of oligopeptides in a simulated submarine hydrothermal system | Laboratory oligomerization from supplied starting compounds under simulated hydrothermal conditions. |
| PPR115344 | 35 | Homochirality May Not Be a Prerequisite for Protein Structure and Function: A Computational Model Investigation of Prebiotic Peptides | Computational analysis of amino-acid substitutions in peptides. Two versions of one study. |
| PPR594030 | 35 | The First Nucleic Acids Strands may Have Grown on Peptides via Primeval Reverse Translation | Proposed mechanism of nucleic-acid formation on peptides. Same study in two versions. |
| 11538427 | 36, 40, 41 | Meteorite organics in planetary environments:  hydrothermal release, surface activity, and microbial utilization | Hydrothermal release of organics from meteorite samples and tests of the recovered material. |
| 17136431 | 36, 40, 41 | Hydrothermal reactions of pyruvic acid: synthesis, selection, and self-assembly of amphiphilic molecules | Pyruvic acid subjected to hydrothermal reactions. Some prepared products assemble. The abstract does not trace a vesicle growing in its natural setting. |
| 21464292 | 36, 40, 41 | Establishing a molecular relationship between chondritic and cometary organic solids | Insoluble organics in chondrite and comet samples compared with laboratory formaldehyde polymers. No natural hollow boundary demonstrated. |
| 2748144 | 36, 40, 41 | Amphiphilic components of the Murchison carbonaceous chondrite: surface properties and membrane formation | Membrane-forming components in separated Murchison extract fractions. Follow-up to Deamer’s work, not a native vesicle measurement. |
| 29520561 | 36 | Liquid Biopsy in Primary Brain Tumors: Looking for Stardust! | Literal “stardust” in biomedical usage, unrelated to the Stardust mission. |
| 8365569 | 36 | Crumbs and stardust act in a genetic pathway that controls the organization of epithelia in Drosophila melanogaster | Literal “stardust” in biomedical usage, unrelated to the Stardust mission. |
| 9949874 | 36, 40, 41 | Homochirality and life | Homochirality scenario citing meteoritic amino acids. No native vesicle identified. |
| 18985708 | 39 | Solid phase synthesis and RNA-binding studies of a serum-resistant nucleo-epsilon-peptide | Laboratory synthesis and binding assay of a designed nucleopeptide. |
| 26428515 | 39 | On the Plausibility of Pseudosugar Formation in Cometary Ices and Oxygen-rich Tholins | Laboratory analogue of cometary chemistry. Pseudosugars are outside the nucleotide-strand endpoint. |
| 11538137 | 41 | Polycyclic aromatic hydrocarbons:  primitive pigment systems in the prebiotic environment | Laboratory model with pigments incorporated into prepared bilayers. |
| PPR1371014 | 41 | Evidence Supporting Extraterrestrial Airburst Formation of Late-Pleistocene Atacama Desert Meltglass Deposits | Atacama meltglass study. Vesicular material is not identified as a membrane-bound organic compartment. |

## Search outside the index

- Exact DOI filters in Crossref REST (`/works?filter=doi:DOI&rows=1`, 2026-12-04) returned one item each for 10.1017/S1473550402001167 (Tagish Lake), 10.1038/317792a0 (Deamer) and 10.1016/j.gca.2020.11.026 (Kidd Creek). Two further exact DOI requests, for 10.1023/A:1016015319112 and 10.1039/D4RA06881E, returned HTTP 429. These are service failures. The records were read through the publisher routes.
- S-0051 was recovered with the stone name and plural “dipeptides” after the generic meteorite searches missed it. The LPSC 2023 report 2820 (S-0052) and the related ORIGINS 2023 abstract, p. 143, cover the Murchison follow-up. The second account does not independently confirm the first. [LPSC report](https://www.hou.usra.edu/meetings/lpsc2023/pdf/2820.pdf), [ORIGINS report](https://www.usfq.edu.ec/sites/default/files/2023-07/programs-origins-comp.pdf#page=143).
- The longer-chain assignment called hemoglycin concerns a different material. An optical study compared crystals from two meteorite extracts with a proposed molecular structure. A later study of two Rhode Island beaches examined spectra and structures obtained at a solvent interface after extracting sea foam. The papers share investigators. They do not measure native vesicle formation or follow replication. Independent evidence for the structural assignment and separation from extraction artifacts remains to be audited. [Optical study](https://doi.org/10.1038/s41598-022-21043-4), [sea-foam study](https://doi.org/10.1039/D4RA06881E).
- Citation tracing also located the Tagish Lake microscopy report (S-0053), its sample-preparation control (S-0059), Yellowstone water assays (S-0055), and the Lost City amino-acid measurements (S-0058). The last two distinguish prepared vesicles or hydrolyzable amino acids from native compartments and intact chains. S-0029 and S-0056 concern the same Canadian mine with some overlap of sampling dates. They answer different measurement questions.

## What the searches support

The dated search identified a reported indigenous dimer in two processed meteorite samples and an independent search with one technique giving a measured negative and another a tentative result. It also found a preserved hollow structure in Tagish Lake, with isotopic support for extraterrestrial provenance. The road’s definition of bodies requires assembly by attraction. The images establish the shape and leave that mechanism open. No screened primary report measured the present-day rate of native abiotic chain or vesicle formation and removal at a terrestrial site. Runs 26–28 and 38 are narrower, site-specific absences. They are not measurements. See Q-0010 and Q-0011 for the remaining coverage.
