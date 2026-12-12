# DefectLevelDB

[![tests](https://github.com/msehabibur/DefectLevelDB/actions/workflows/tests.yml/badge.svg)](https://github.com/msehabibur/DefectLevelDB/actions/workflows/tests.yml)

An open database of defect levels in semiconductors: 32,118 levels in 446 semiconductors, read from 1,256 papers, including 1,712 experimental levels.

<p align="center">
<a href="https://defectleveldb.defect-informatics.org/defectleveldb/"><b>Explore the database</b></a> &nbsp;|&nbsp;
<a href="https://github.com/msehabibur/DefectLevelDB/releases/tag/data-v1.0"><b>Download the data</b></a> &nbsp;|&nbsp;
<a href="https://arxiv.org/abs/2612.14243"><b>Read the paper</b></a>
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

The same search in three panels; click a tab to open one panel on its own.

<p align="center">
<a href="docs/search_parts/a_search.gif"><b>a Search</b></a> &nbsp;|&nbsp;
<a href="docs/search_parts/b_levels.gif"><b>b Levels in GaN</b></a> &nbsp;|&nbsp;
<a href="docs/search_parts/c_matches.gif"><b>c Matches</b></a>
</p>

<p align="center"><img src="docs/search.gif" width="900" alt="A search for a trap 0.60 eV below the CBM of GaN"></p>

## How the levels were mined

This repository also follows one open-access paper through the steps used to build the database. It holds the prompts as they were sent, the answers that came back, the two stored records and the code of the check.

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
   v  check prompt: excerpts only, no stored values
GPT Sol 6.1, Opus 5.5, Muse Spark 1.3, Fable 5.2
   |
   v  match by energy (0.01 eV), compare defect and charge pair
a level is removed when 3 or more of the 4 models disagree on one field
   |
   v
DefectLevelDB
```

The example paper in six panels. The animation fills them in order; click a tab to open one panel on its own.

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
|-- mining_example.ipynb            the worked example, committed with outputs
|-- colab_pipeline.ipynb            paste any paper, the models run live
|-- defectleveldb/                  answers.py (reading answers), compare.py (the four-model check)
|-- tests/                          unit tests of the code and of the stored files
|-- prompts/                        collect, review and check prompts as sent
|-- stored_answers/                 the answers that came back
|-- database_records.json           the two records of this paper in the database
`-- docs/                           defectleveldb.gif, parts/ (one file per panel), make_animation.py
                                    search.gif, search_parts/, make_search_animation.py
```

<details>
<summary><h2>Full dataset</h2></summary>

The release [data-v1.0](https://github.com/msehabibur/DefectLevelDB/releases/tag/data-v1.0) holds every level collected from 1,331 papers and 11 published datasets.

| File | Contents |
|---|---|
| `defectleveldb_collected_levels.jsonl.gz` | 32,731 records: semiconductor, defect, charge transition, energy, reference edge, quantity, method, evidence passage, paper or dataset, `in_database`, `removed_on`, `copy_of`, `source_check` |
| `defectleveldb_collected_levels.csv` | The main columns of the same records |
| `defectleveldb_model_checks.jsonl.gz` | For each level, the stored value and what GPT Sol 6.1, Opus 5.5, Muse Spark 1.3 and Fable 5.2 read (energy, defect, charge pair, edge, quote), with a verdict per field |
| `defectleveldb_model_checks.csv` | The same readings, one row per level |

32,118 levels have `in_database` true. The other 613 are kept in the files: for 603, `removed_on` names the field on which at least three of the four models disagreed, and the other 10 are preprint copies of levels collected from the journal version of the same paper (`copy_of` names the journal record). The 45 levels with a `source_check` note were flagged by the models and kept after a check of the source.

```python
import pandas as pd
checks = pd.read_csv("defectleveldb_model_checks.csv", low_memory=False)
checks[~checks.in_database].head()      # the removed levels and what each model read
```

</details>

<details>
<summary><h2>Installation and tests</h2></summary>

```bash
git clone https://github.com/msehabibur/DefectLevelDB && cd DefectLevelDB
pip install -e ".[test]"
pytest                      # under a second, no keys and no network
```

The tests cover reading the answers, the charge-pair and defect-name keys, the 0.01 eV match, the three-of-four rule, and the stored files: three collected levels, two confirmed and one disputed by the review, two records in the database, all four models agreeing on both. A last test checks that no key or private path is in the repository. GitHub Actions runs them with Python 3.11, 3.12 and 3.13.

</details>

<details>
<summary><h2>Notebooks</h2></summary>

| Notebook | What it does |
|---|---|
| `mining_example` | The example paper through collection, review and check. Asks for `ANTHROPIC_API_KEY` (Opus 5, Opus 5.5, Fable 5.2), `OPENAI_API_KEY` (GPT Sol 6.1) and `META_API_KEY` (Muse Spark 1.3); press Enter to skip a key and that model uses its stored answer, so it runs with no keys. |
| `colab_pipeline` | Self-contained: paste the text of any paper, Opus 5 collects and the four models check, all live. With no text it downloads the example paper from Europe PMC. Open it at https://colab.research.google.com/github/msehabibur/DefectLevelDB/blob/main/colab_pipeline.ipynb (allow Colab to read private repos) and put the keys in Colab Secrets under the same names. |

```bash
pip install -r requirements.txt
jupyter notebook mining_example.ipynb
```

</details>

<details>
<summary><h2>Prompts and answers</h2></summary>

- `prompts/collect_prompt.txt`: shared rules, extraction task (record schema, quantity names, field rules) and the full paper text.
- `prompts/review_prompt.txt`: the same rules and text plus the collected records, asking for a verdict per record.
- `prompts/check_prompt.txt`: title, DOI and excerpts around each stored quote (2,500 characters before, 1,000 after); it never shows the stored values.
- `stored_answers/`: the collection, review and four check answers.

In the two collection prompts, rule 6 (two private databases of the authors) is left out and the project's earlier working names are written as DefectLevelDB; the rest is unchanged.

</details>

<details>
<summary><h2>Example paper</h2></summary>

J. Xu, A. Maxwell *et al.*, "The dynamic adsorption affinity of ligands is a surrogate for the passivation of surface defects", *Nature Communications* (2024), https://doi.org/10.1038/s41467-024-46368-8. Open access under CC BY 4.0; the paper text in the prompts comes from its Europe PMC full text.

</details>

<details>
<summary><h2>Citation</h2></summary>

`CITATION.cff` gives the citation of this repository and of the paper "A Large Language Model Mined Database of Defect Levels in Semiconductors".

</details>

<details>
<summary><h2>Licence</h2></summary>

The code is released under the Apache License 2.0 (`LICENSE`). The records, answers and the paper text in the prompts are released under CC BY 4.0, the licence of the example paper (https://creativecommons.org/licenses/by/4.0/). In the data release, levels from papers are under CC BY 4.0 and levels from published datasets keep the licence of their source (`dataset.license`; the QPOD rows are CC BY-NC 4.0).

</details>
