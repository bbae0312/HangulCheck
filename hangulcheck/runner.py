from dataclasses import dataclass
from time import perf_counter

from .normalizers.base import Normalizer


@dataclass
class Prediction:
    case_id: str
    output: str | None
    latency_ms: float
    error: str | None = None


def run_normalizer(
    normalizer: Normalizer,
    cases: dict,
) -> list[Prediction]:
    results = []

    for case_id, case in cases.items():
        start = perf_counter()
        output = None
        error = None

        try:
            output = normalizer.normalize(case["input"])

            if not isinstance(output, str):
                raise TypeError("Expected string output")

            if not output.strip():
                raise ValueError("Empty prediction")

        except Exception as exc:
            output = None
            error = f"{type(exc).__name__}: {exc}"

        latency_ms = (perf_counter() - start) * 1000

        results.append(
            Prediction(
                case_id=case_id,
                output=output,
                latency_ms=latency_ms,
                error=error,
            )
        )

    return results
