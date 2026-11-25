# DefectLevelDB: how the defect levels were mined

`mining_example.ipynb` follows one open-access paper through the steps used to build the DefectLevelDB database of defect levels in semiconductors (https://defectleveldb.defect-informatics.org/defectleveldb/).

1. Collection: Opus 5 reads the full paper text and returns each defect level as a JSON record. A review prompt then checks each collected record against the paper.
2. Check: GPT Sol 6.1, Opus 5.5, Muse Spark 1.3 and Fable 5.2 read excerpts of the paper without seeing the stored records. A level is outside the database when at least three of the four models return a different value for the same field.

## Files

- `prompts/collect_prompt.txt`, `prompts/review_prompt.txt`, `prompts/check_prompt.txt`: the prompts that were sent. In the two collection prompts, rule 6 (two private databases of the authors) is left out and the project's earlier working names are written as DefectLevelDB.
- `stored_answers/`: the answers that came back for each prompt.
- `database_records.json`: the two records of this paper in the database.

## Run

```
pip install -r requirements.txt
jupyter notebook mining_example.ipynb
```

The notebook asks for three API keys: `ANTHROPIC_API_KEY` (Opus 5, Opus 5.5, Fable 5.2), `OPENAI_API_KEY` (GPT Sol 6.1) and `META_API_KEY` (Muse Spark 1.3). Press Enter to skip a key; that model then uses its stored answer, so the notebook runs with no keys. Keys set as environment variables are used without asking.

## Example paper

J. Xu, A. Maxwell *et al.*, "The dynamic adsorption affinity of ligands is a surrogate for the passivation of surface defects", *Nature Communications* (2024), https://doi.org/10.1038/s41467-024-46368-8. Open access under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); the paper text in the prompts comes from its Europe PMC full text.

## Run on Colab

`colab_pipeline.ipynb` needs no other file from this repo. Paste the text of a paper, then Opus 5 collects the defect levels and the four models check them. With no text pasted, it downloads the example paper from Europe PMC. It calls the models live and has no stored answers.

Open https://colab.research.google.com/github/msehabibur/DefectLevelDB/blob/main/colab_pipeline.ipynb (the repo is private, so allow Colab to read private GitHub repos when it asks), or download the file and use File → Upload notebook in Colab. Put the keys in Colab Secrets under the same three names.
