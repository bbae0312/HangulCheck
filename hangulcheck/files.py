"""Read the small, explicit CSV interchange format."""
import csv
from pathlib import Path


def read_table(path, fields):
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        if sorted(reader.fieldnames or []) != sorted(fields):
            raise ValueError(f"{path}: expected columns {', '.join(fields)}")
        seen = set()
        for row in reader:
            where = f"{path}:{reader.line_num}"
            if None in row or None in row.values():
                raise ValueError(f"{where}: wrong column count")
            key = row["id"].strip()
            if not key or key in seen:
                raise ValueError(f"{where}: empty or duplicate ID {key!r}")
            seen.add(key)
            yield where, key, row


def load_cases(path):
    cases = {}
    for where, key, row in read_table(path, ["id", "category", "input", "expected"]):
        category, text = row["category"].strip(), row["input"].strip()
        answers = [s.strip() for s in row["expected"].split("|")]
        if not category or not text or not all(answers):
            raise ValueError(f"{where}: empty category, input or accepted reading")
        cases[key] = {"category": category, "input": text, "accepted": answers}
    if not cases:
        raise ValueError(f"{path}: at least one case is required")
    return cases


def load_predictions(path):
    return {key: row["output"] if row["output"].strip() else None
            for _, key, row in read_table(path, ["id", "output"])}
