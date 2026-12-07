# DefectLevelDB: how the defect levels were mined

[![tests](https://github.com/msehabibur/DefectLevelDB/actions/workflows/tests.yml/badge.svg)](https://github.com/msehabibur/DefectLevelDB/actions/workflows/tests.yml)

This repository follows one open-access paper through the steps used to build DefectLevelDB, a database of 32,083 defect levels in semiconductors from 1,264 papers (https://defectleveldb.defect-informatics.org/defectleveldb/). It holds the prompts as they were sent, the answers that came back, the two stored records and the code of the check.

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

The example paper in five parts; click a part to open it.

<details open>
<summary><b>1. Paper and prompts</b></summary>
<br>
<img src="docs/1_paper.png" width="840" alt="Paper and prompts">
</details>

<details>
<summary><b>2. Opus 5 writes each level as a JSON record</b></summary>
<br>
<img src="docs/2_collect.gif" width="840" alt="Collection answer written record by record">
</details>

<details>
<summary><b>3. Review against the paper</b></summary>
<br>
<img src="docs/3_review.gif" width="840" alt="Review verdicts of the three records">
</details>

<details>
<summary><b>4. Check by four models</b></summary>
<br>
<img src="docs/4_check.gif" width="840" alt="Four models read the excerpts without the stored values">
</details>

<details>
<summary><b>5. The whole database</b></summary>
<br>
<img src="docs/5_database.png" width="840" alt="Counts across the whole database">
</details>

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
`-- docs/                           the five parts of the animation and make_animation.py
```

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

`CITATION.cff` gives the citation of this repository and of the paper "DefectLevelDB: A Literature-Mined Database of Calculated and Experimental Defect Levels in Semiconductors".

</details>

<details>
<summary><h2>Licence</h2></summary>

The code is released under the Apache License 2.0 (`LICENSE`). The records, answers and the paper text in the prompts are released under CC BY 4.0, the licence of the example paper (https://creativecommons.org/licenses/by/4.0/).

</details>
