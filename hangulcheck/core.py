"""Pure comparison logic. No files, models, network calls or third-party dependencies."""

from unicodedata import normalize
from .metrics import relaxed_match, character_errors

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

    paired = len(rows) - counts["missing"]
    metrics = {}

    for side in ("baseline", "candidate"):
        relaxed_correct = 0
        spacing_only = 0
        total_errors = 0
        total_characters = 0

        for row in rows:
            if row["status"] == "missing":
                continue

            accepted = row["accepted"]
            output = row[side]

            strict_ok = canonical(output) in {
                canonical(answer) for answer in accepted
            }

            relaxed_ok = relaxed_match(accepted, output)

            if relaxed_ok:
                relaxed_correct += 1

                if not strict_ok:
                    spacing_only += 1

            errors, length = character_errors(
                accepted, output
            )

            total_errors += errors
            total_characters += length

        metrics[f"{side}_relaxed_correct"] = relaxed_correct
        metrics[f"{side}_spacing_only"] = spacing_only
        metrics[f"{side}_character_errors"] = total_errors
        metrics[f"{side}_reference_characters"] = total_characters


    return _with_rates({
        "total": len(rows),
        "paired": paired,
        "baseline_correct": counts["passed"] + counts["regression"],
        "candidate_correct": counts["passed"] + counts["fixed"],
        **counts,
        **metrics,
    })


def _with_rates(counts):
    for side in ("baseline", "candidate"):
        length = counts[f"{side}_reference_characters"]
        errors = counts[f"{side}_character_errors"]
        counts[f"{side}_cer"] = errors / length if length else None
    return counts


def _combine(categories):
    # Categories partition the rows. Only counts are additive, rates are not.
    counts = {}
    for summary in categories.values():
        for key, value in summary.items():
            if not key.endswith("_cer"):
                counts[key] = counts.get(key, 0) + value
    return _with_rates(counts)


def evaluate(cases, baseline, candidate):
    """Join on stable IDs. Preserve case order and reject predictions from another suite."""
    if not cases:
        raise ValueError("empty case suite")

    for name, outputs in (
        ("baseline", baseline),
        ("candidate", candidate),
    ):
        unknown = outputs.keys() - cases.keys()

        if unknown:
            raise ValueError(
                f"{name}: unknown IDs: {', '.join(sorted(unknown)[:5])}"
            )

    rows, groups = [], {}

    for key, case in cases.items():
        before = baseline.get(key)
        after = candidate.get(key)

        row = dict(
            case,
            id=key,
            baseline=before,
            candidate=after,
            status=classify(case["accepted"], before, after),
        )

        rows.append(row)
        groups.setdefault(case["category"], []).append(row)

    categories = {name: summarize(group) for name, group in groups.items()}
    return {
        "summary": _combine(categories),
        "categories": categories,
        "rows": rows,
    }