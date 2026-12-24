"""Validate supported numeric invariants."""

from .parser import extract_tokens
from .types import Status, ValidationResult


def validate(
    source: str,
    normalized: str,
) -> ValidationResult:
    expected = extract_tokens(source)
    actual = extract_tokens(normalized)

    if not expected:
        return ValidationResult(
            Status.UNKNOWN,
            "No supported source tokens",
        )

    if len(expected) != len(actual):
        return ValidationResult(
            Status.FAIL,
            f"Token count mismatch: "
            f"{len(expected)} != {len(actual)}",
        )

    for index, (left, right) in enumerate(
        zip(expected, actual)
    ):
        if left.unit != right.unit:
            return ValidationResult(
                Status.FAIL,
                f"Unit mismatch at token {index}: "
                f"{left.unit} != {right.unit}",
            )

        if left.value != right.value:
            return ValidationResult(
                Status.FAIL,
                f"Value mismatch at token {index}: "
                f"{left.value} != {right.value}",
            )

    return ValidationResult(
        Status.PASS,
        "Extracted numeric tokens preserved",
    )
