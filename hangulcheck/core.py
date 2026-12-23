"""Pure comparison logic. No files, models, network calls or third-party dependencies."""
from unicodedata import normalize

STATUSES = ("regression", "fixed", "persistent", "passed", "missing")


def canonical(text):
    """Accept equivalent Unicode encodings and whitespace runs, but keep word boundaries."""
    return " ".join(normalize("NFC", text).split())


def classify(accepted, before, after):
    """Classify one case. None means that no prediction was provided."""
    if before is None or after is None:
        return "missing"
    answers = {canonical(answer) for answer in accepted}
    was_ok = canonical(before) in answers
    now_ok = canonical(after) in answers
    if was_ok:
        return "passed" if now_ok else "regression"
    return "fixed" if now_ok else "persistent"


def summarize(rows):
    counts = {key: 0 for key in STATUSES}
    for row in rows:
        counts[row["status"]] += 1
    # Missing outputs neither inflate nor lower the paired accuracy. Coverage is separate.
    paired = len(rows) - counts["missing"]
    return {
        "total": len(rows), "paired": paired,
        "baseline_correct": counts["passed"] + counts["regression"],
        "candidate_correct": counts["passed"] + counts["fixed"],
        **counts,
    }


def evaluate(cases, baseline, candidate):
    """Join on stable IDs. Preserve case order and reject predictions from another suite."""
    if not cases:
        raise ValueError("empty case suite")
    for name, outputs in (("baseline", baseline), ("candidate", candidate)):
        unknown = outputs.keys() - cases.keys()
        if unknown:
            raise ValueError(f"{name}: unknown IDs: {', '.join(sorted(unknown)[:5])}")
    rows, groups = [], {}
    for key, case in cases.items():
        before, after = baseline.get(key), candidate.get(key)
        row = dict(case, id=key, baseline=before, candidate=after,
                   status=classify(case["accepted"], before, after))
        rows.append(row)
        groups.setdefault(case["category"], []).append(row)
    return {"summary": summarize(rows),
            "categories": {name: summarize(group) for name, group in groups.items()},
            "rows": rows}
