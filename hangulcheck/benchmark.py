import argparse
import csv
import json
from dataclasses import asdict
from pathlib import Path
from statistics import mean
from time import perf_counter

from .files import load_cases
from .runner import run_normalizer
from .normalizers.rules import RuleBasedNormalizer
from .normalizers.ollama import OllamaNormalizer
from .normalizers.ollama_fewshot import OllamaFewShotNormalizer
from .normalizers.nemo import NeMoNormalizer
from .normalizers.hybrid import HybridNormalizer
from .normalizers.hybrid_v2 import HybridV2Normalizer
from .normalizers.hybrid_v3 import HybridV3Normalizer


MODELS = {
    "rules-v1": RuleBasedNormalizer,
    "ollama": OllamaNormalizer,
    "ollama-fewshot": OllamaFewShotNormalizer,
    "nemo": NeMoNormalizer,
    "hybrid": HybridNormalizer,
    "hybrid-v2": HybridV2Normalizer,
    "hybrid-v3": HybridV3Normalizer,
}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Run a Korean text normalization benchmark."
    )
    parser.add_argument("cases", type=Path)
    parser.add_argument(
        "--model", choices=MODELS, default="rules-v1"
    )
    parser.add_argument(
        "--out", type=Path, default=Path("out/benchmark")
    )
    args = parser.parse_args(argv)

    cases = load_cases(args.cases)
    model = MODELS[args.model]()

    start = perf_counter()
    results = run_normalizer(model, cases)
    elapsed = perf_counter() - start

    args.out.mkdir(parents=True, exist_ok=True)

    with (args.out / "predictions.csv").open(
        "w", encoding="utf-8", newline=""
    ) as f:
        writer = csv.writer(f)
        writer.writerow(["id", "output"])
        for result in results:
            writer.writerow([
                result.case_id,
                result.output or "",
            ])

    latencies = sorted(r.latency_ms for r in results)
    p95_index = (95 * len(latencies) + 99) // 100 - 1

    metadata = {
        "model": model.name,
        "dataset": str(args.cases),
        "total": len(results),
        "successful": sum(r.error is None for r in results),
        "failed": sum(r.error is not None for r in results),
        "elapsed_seconds": elapsed,
        "mean_latency_ms": mean(latencies),
        "p95_latency_ms": latencies[p95_index],
        "throughput": len(results) / elapsed if elapsed else 0,
        "predictions": [asdict(r) for r in results],
    }
    
    if hasattr(model, "get_stats"):
        metadata["routing"] = model.get_stats()

    (args.out / "run.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Model: {model.name}")
    print(f"Cases: {len(results)}")
    print(f"Successful: {metadata['successful']}")
    print(f"Failed: {metadata['failed']}")
    print(f"Mean latency: {metadata['mean_latency_ms']:.4f} ms")
    print(f"P95 latency: {metadata['p95_latency_ms']:.4f} ms")
    print(f"Throughput: {metadata['throughput']:.2f} cases/s")
    print(f"Output: {args.out}")

    return 1 if metadata["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
