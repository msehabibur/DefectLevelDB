# DefectLevelDB: a database of defect levels in semiconductors

[![tests](https://github.com/msehabibur/DefectLevelDB/actions/workflows/tests.yml/badge.svg)](https://github.com/msehabibur/DefectLevelDB/actions/workflows/tests.yml)

DefectLevelDB is an open database of 32,118 defect levels in 446 semiconductors, collected from 1,256 papers using large language models. It includes calculated charge transition levels and 1,712 experimental levels from deep-level transient spectroscopy (DLTS), Hall measurements, photoluminescence and other methods.

<p align="center">
<a href="https://defectleveldb.defect-informatics.org/defectleveldb/"><b>Explore the database</b></a> &nbsp;|&nbsp;
<a href="https://github.com/msehabibur/DefectLevelDB/releases/tag/data-v1.0"><b>Download the data</b></a> &nbsp;|&nbsp;
<a href="https://arxiv.org/abs/2612.14243"><b>Read the paper</b></a> &nbsp;|&nbsp;
<a href="https://msehabibur.github.io/DefectLevelDB/"><b>Project page</b></a>
</p>

Each level is stored with its reference band edge, band gap, method, charge states and the passage of the paper it was read from. The database can be used to

- find candidate defects for an experimental trap signal,
- compare calculated and experimental levels of the same defect,
- select dopants.

## Search the levels

```python
import pandas as pd

url = "https://github.com/msehabibur/DefectLevelDB/releases/download/data-v1.0/defectleveldb_collected_levels.csv"
levels = pd.read_csv(url, low_memory=False)
levels = levels[levels.in_database]

# experimental levels in GaN within 0.05 eV of a trap 0.60 eV below the CBM
gan = levels[(levels.formula == "GaN") & (levels.method == "experiment") & (levels.reference_edge == "CBM")]
hits = gan[(gan.level_ev - 0.60).abs() <= 0.05].sort_values("level_ev")
hits[["defect", "charge_transition", "level_ev", "technique", "doi"]]
```

| defect | charge_transition | level_ev | technique | doi |
|---|---|---|---|---|
| Fe | unspecified | 0.55 | DLTS | 10.1002/pssa.202200841 |
| N_Ga | unspecified | 0.56 |  | 10.1063/1.5109237 |
| Fe_Ga | unspecified | 0.56 | DLTS | 10.1063/5.0035235 |
| N_Ga | unspecified | 0.60 | DLTS | 10.12693/aphyspola.112.331 |
| Fe_Ga | 0/-1 | 0.60 | DLTS | 10.1002/pssb.202200545 |
| N_Ga | unspecified | 0.60 | DLTS | 10.1002/pssa.200460438 |

Set `formula` to `"Si"` or `"CdTe"`, or `method` to `"calculation"`, for other searches. The website runs the same search under Reverse level lookup.

<p align="center">
<a href="docs/search_parts/a_search.gif"><b>a Search</b></a> &nbsp;|&nbsp;
<a href="docs/search_parts/b_levels.gif"><b>b Levels in GaN</b></a> &nbsp;|&nbsp;
<a href="docs/search_parts/c_matches.gif"><b>c Matches</b></a>
</p>

<p align="center"><img src="docs/search.gif" width="900" alt="A search for a trap 0.60 eV below the CBM of GaN"></p>

## Semiconductors covered

The twelve semiconductors with the most papers in the release file:

| Semiconductor | Papers | Levels | Experimental levels |
|---|---|---|---|
| Si | 160 | 811 | 326 |
| GaN | 80 | 908 | 51 |
| SiC | 79 | 1,398 | 182 |
| GaAs | 77 | 1,152 | 101 |
| ZnO | 73 | 518 | 64 |
| Ga<sub>2</sub>O<sub>3</sub> | 63 | 348 | 56 |
| CdTe | 52 | 2,104 | 81 |
| C | 48 | 560 | 44 |
| BN | 37 | 1,570 | 19 |
| Ge | 35 | 319 | 76 |
| AlN | 28 | 1,225 | 10 |
| TiO<sub>2</sub> | 22 | 102 | 11 |

## How the levels were mined

One open-access paper serves as an example of how the levels were mined. The prompts and model answers are provided. The two stored records and the check code are included.

## Framework

```
paper text (Europe PMC full text)
   |
   v  collection prompt
Opus 5 -> one JSON record per defect, charge transition and method
   |
   v  review prompt: confirm, dispute or reject each record
confirmed records
   |
   v  check prompt: passages around each quote, no stored values
GPT Sol 6.1, Opus 5.5, Muse Spark 1.3, Fable 5.2
   |
   v  match by energy (0.01 eV), compare defect and charge pair
a level is removed when 3 or more of the 4 models disagree on one field
   |
   v
DefectLevelDB
```

<p align="center">
<a href="docs/parts/a_paper.gif"><b>a Paper</b></a> &nbsp;|&nbsp;
<a href="docs/parts/b_collect.gif"><b>b Opus 5 collects</b></a> &nbsp;|&nbsp;
<a href="docs/parts/c_review.gif"><b>c Opus 5 reviews</b></a> &nbsp;|&nbsp;
<a href="docs/parts/d_check.gif"><b>d Four models check</b></a> &nbsp;|&nbsp;
<a href="docs/parts/e_levels.gif"><b>e Stored levels</b></a> &nbsp;|&nbsp;
<a href="docs/parts/f_database.gif"><b>f Database</b></a>
</p>

<p align="center"><img src="docs/defectleveldb.gif" width="900" alt="The example paper through collection, review and check"></p>

## Repository layout

```
DefectLevelDB/
|-- README.md
|-- LICENSE
|-- CITATION.cff                    citation of the repository and the paper
|-- pyproject.toml                  the defectleveldb package and the test settings
|-- requirements.txt                notebook dependencies
|-- .github/workflows/tests.yml     runs the tests on every push
|-- mining_example.ipynb            worked example with committed outputs
|-- colab_pipeline.ipynb            live model runs on pasted paper text
|-- defectleveldb/                  answers.py (reading answers), compare.py (the four-model check)
|-- tests/                          unit tests of the code and of the stored files
|-- prompts/                        collection and review prompts plus the check prompt
|-- stored_answers/                 saved model answers
|-- database_records.json           two database records from the example paper
`-- docs/                           defectleveldb.gif, parts/ (one file per panel), make_animation.py
                                    search.gif, search_parts/, make_search_animation.py
                                    index.html (project page)
```

<details>
<summary>Full dataset</summary>

The release [data-v1.0](https://github.com/msehabibur/DefectLevelDB/releases/tag/data-v1.0) holds every level collected from 1,331 papers and 11 published datasets.

| File | Contents |
|---|---|
| `defectleveldb_collected_levels.jsonl.gz` | 32,731 records: semiconductor, defect, charge transition, energy, reference edge, quantity, method, evidence passage, paper or dataset, `in_database`, `removed_on`, `copy_of`, `source_check` |
| `defectleveldb_collected_levels.csv` | The main columns of the same records |
| `defectleveldb_model_checks.jsonl.gz` | For each level, the stored value and what GPT Sol 6.1, Opus 5.5, Muse Spark 1.3 and Fable 5.2 read (energy, defect, charge pair, edge, quote), with a verdict per field |
| `defectleveldb_model_checks.csv` | The same readings, one row per level |

32,118 levels have `in_database` true. The files retain the other 613. For 603, `removed_on` marks a field disputed by at least three of the four models. For 10 preprint copies, `copy_of` identifies the journal record. The 45 retained MoS<sub>2</sub> levels with `source_check` come from DOI 10.1021/acsnano.4c08366. At least three of the four models read +/0 from the table header. The caption and text define the stored pair 0/-1 (q = -1 and q = 0).

```python
import pandas as pd
checks = pd.read_csv("defectleveldb_model_checks.csv", low_memory=False)
checks[~checks.in_database].head()      # the removed levels and what each model read
```

</details>

<details>
<summary>Installation and tests</summary>

```bash
git clone https://github.com/msehabibur/DefectLevelDB && cd DefectLevelDB
pip install -e ".[test]"
pytest                      # under a second, no keys and no network
```

Tests cover answer parsing and the charge-pair and defect-name keys. They also check the 0.01 eV match and the three-of-four rule. The stored files contain three collected levels. Review confirmed two and disputed one. All four models agree on both database records. A test checks for keys and private paths. GitHub Actions runs the tests with Python 3.11, 3.12 and 3.13.

</details>

<details>
<summary>Notebooks</summary>

| Notebook | What it does |
|---|---|
| `mining_example` | Collection and review of the example paper followed by a check. Opus 5, Opus 5.5 and Fable 5.2 use `ANTHROPIC_API_KEY`. GPT Sol 6.1 uses `OPENAI_API_KEY`. Muse Spark 1.3 uses `META_API_KEY`. Press Enter at any key prompt to use the corresponding stored answers. All keys are optional. |
| `colab_pipeline` | Opus 5 collects levels live from pasted paper text. Four models check the levels live. With no text, the example paper is downloaded from Europe PMC. Use the same key names in Colab Secrets. https://colab.research.google.com/github/msehabibur/DefectLevelDB/blob/main/colab_pipeline.ipynb |

```bash
pip install -r requirements.txt
jupyter notebook mining_example.ipynb
```

</details>

<details>
<summary>Prompts and answers</summary>

- `prompts/collect_prompt.txt` includes the shared rules and full paper text. The extraction task defines the record schema and gives the quantity names and field rules.
- `prompts/review_prompt.txt` adds the collected records to the same rules and text. It requests a verdict per record.
- `prompts/check_prompt.txt` includes the title and DOI. It gives the paper text from 2,500 characters before to 1,000 after each stored quote. Stored values are omitted.
- `stored_answers/` contains the collection and review answers and the four check answers.

The only edits to the two collection prompts were to omit rule 6 (two private databases of the authors) and replace the earlier working names with DefectLevelDB.

</details>

<details>
<summary>Example paper</summary>

J. Xu, A. Maxwell *et al.*, "The dynamic adsorption affinity of ligands is a surrogate for the passivation of surface defects", *Nature Communications* (2024), https://doi.org/10.1038/s41467-024-46368-8. Open access under CC BY 4.0; the paper text in the prompts comes from its Europe PMC full text.

</details>

<details>
<summary>Citation</summary>

`CITATION.cff` gives the citation of this repository and of the paper "A Large Language Model Mined Database of Defect Levels in Semiconductors".

</details>

<details>
<summary>Licence</summary>

The code is released under the Apache License 2.0 (`LICENSE`). The records, answers and the paper text in the prompts are released under CC BY 4.0, the licence of the example paper (https://creativecommons.org/licenses/by/4.0/). In the data release, levels from papers are under CC BY 4.0 and levels from published datasets keep the licence of their source (`dataset.license`; the QPOD rows are CC BY-NC 4.0).

</details>
