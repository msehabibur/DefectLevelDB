"""Reading the JSON answers of the models."""
import json
import re


def read_json(text):
    """Parse an answer that should be JSON only; a fenced ```json block is also accepted."""
    text = text.strip()
    text = re.sub(r"^```(json)?|```$", "", text).strip()
    return json.loads(text)


def collected_rows(papers):
    """Flatten the collection answer (a list of papers, each with "rows") into one list of records."""
    return [row for paper in papers for row in paper["rows"]]
