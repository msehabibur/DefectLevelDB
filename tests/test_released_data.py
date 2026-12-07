"""The stored prompts, answers and records reproduce the worked example of the README."""
import json
import re
from pathlib import Path

from defectleveldb import collected_rows, count_disagreements, in_database, read_json

ROOT = Path(__file__).resolve().parents[1]
MODELS = ["gpt_sol_6_1", "opus_5_5", "muse_spark_1_3", "fable_5_2"]


def answer(name):
    return read_json((ROOT / "stored_answers" / name).read_text())


def test_collection_returns_three_levels():
    rows = collected_rows(answer("collect_answer.txt"))
    assert [(r["defect_notation"], r["level_ev"], r["charge_transition"]) for r in rows] == [
        ("V_I", 0.38, "+1/0"), ("V_I", 0.32, "0/-1"), ("V_Sn", 0.24, "+2/0")]


def test_review_confirms_two_and_disputes_the_tin_vacancy_charge():
    review = answer("review_answer.txt")
    assert [r["verdict"] for r in review] == ["confirm", "confirm", "dispute"]
    assert review[2]["failed_checks"] == ["charge"]


def test_database_holds_the_two_confirmed_levels():
    records = json.loads((ROOT / "database_records.json").read_text())
    assert [(r["defect_notation"], r["level_ev"], r["reference_edge"], r["charge_transition"]) for r in records] == [
        ("V_I", 0.38, "CBM", "+1/0"), ("V_I", 0.32, "CBM", "0/-1")]
    assert all(r["doi"] == "10.1038/s41467-024-46368-8" for r in records)


def test_four_models_agree_on_both_levels():
    records = json.loads((ROOT / "database_records.json").read_text())
    levels = {m: answer(f"check_answer_{m}.txt")["levels"] for m in MODELS}
    for record in records:
        n = count_disagreements(record, levels)
        assert n == {"energy": 0, "defect": 0, "charge": 0}
        assert in_database(n)


def test_check_prompt_hides_the_stored_values():
    prompt = (ROOT / "prompts" / "check_prompt.txt").read_text()
    assert "level_ev" not in prompt and "database_records" not in prompt


def test_no_keys_or_private_paths_in_the_repository():
    pattern = re.compile(r"sk-ant-|sk-proj-|AKIA[0-9A-Z]{12}|/eagle/|/Users/|kosmos|helios", re.IGNORECASE)
    files = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts and p.suffix in {".txt", ".json", ".md", ".py", ".ipynb", ".toml", ".yml", ".cff"}]
    hits = [str(p.relative_to(ROOT)) for p in files if p.name != "test_released_data.py" and pattern.search(p.read_text(errors="ignore"))]
    assert hits == []
