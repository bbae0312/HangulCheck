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
    """Exact Levenshtein distance with two rows on the shorter axis."""
    if len(source) < len(target):
        source, target = target, source

    # Shared ends require no edits. Keep indices so a long common prefix
    # does not require copying the input strings.
    start = 0
    end, right = len(source), len(target)
    while start < right and source[start] == target[start]:
        start += 1
    while right > start and source[end - 1] == target[right - 1]:
        end -= 1
        right -= 1
    if right == start:
        return end - start

    previous = list(range(right - start + 1))
    for i in range(start, end):
        current = [i - start + 1]
        for j in range(start, right):
            col = j - start
            current.append(min(
                current[col] + 1,
                previous[col + 1] + 1,
                previous[col] + (source[i] != target[j]),
            ))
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