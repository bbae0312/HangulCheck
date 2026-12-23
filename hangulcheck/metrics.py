"""Additional metrics for Korean text normalization."""

from unicodedata import normalize


def compact(text: str) -> str:
    """Normalize Unicode and remove whitespace."""
    return "".join(normalize("NFC", text).split())


def relaxed_match(accepted, output):
    if output is None:
        return False

    prediction = compact(output)

    return any(
        prediction == compact(answer)
        for answer in accepted
    )


def edit_distance(source: str, target: str) -> int:
    """Compute Levenshtein distance."""
    previous = list(range(len(target) + 1))

    for i, source_char in enumerate(source, start=1):
        current = [i]

        for j, target_char in enumerate(target, start=1):
            insertion = current[j - 1] + 1
            deletion = previous[j] + 1
            substitution = (
                previous[j - 1]
                + (source_char != target_char)
            )

            current.append(
                min(insertion, deletion, substitution)
            )

        previous = current

    return previous[-1]


def character_errors(accepted, output):
    """Return edit count and length of the closest reference."""
    if output is None:
        return None

    prediction = compact(output)
    candidates = []

    for answer in accepted:
        reference = compact(answer)

        if not reference:
            continue

        errors = edit_distance(reference, prediction)
        candidates.append((errors, len(reference)))

    if not candidates:
        raise ValueError("No non-empty reference")

    return min(
        candidates,
        key=lambda item: (item[0], -item[1]),
    )


def character_error_rate(accepted, output):
    result = character_errors(accepted, output)

    if result is None:
        return None

    errors, length = result
    return errors / length