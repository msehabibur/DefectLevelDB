"""Unit tests of defectleveldb.answers."""
import pytest

from defectleveldb import collected_rows, read_json


def test_read_json_plain():
    assert read_json('{"levels": []}') == {"levels": []}


@pytest.mark.parametrize("text", ['```json\n{"a": 1}\n```', '```\n{"a": 1}\n```', '  {"a": 1}  \n'])
def test_read_json_accepts_fenced_blocks_and_whitespace(text):
    assert read_json(text) == {"a": 1}


def test_read_json_rejects_prose():
    with pytest.raises(ValueError):
        read_json("The paper reports no levels.")


def test_collected_rows_flattens_papers():
    papers = [{"rows": [{"id": 1}, {"id": 2}]}, {"rows": []}, {"rows": [{"id": 3}]}]
    assert [r["id"] for r in collected_rows(papers)] == [1, 2, 3]
