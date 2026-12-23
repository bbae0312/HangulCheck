"""Run with python3 -m hangulcheck CASES BASELINE CANDIDATE."""
import argparse
import csv
from pathlib import Path
import sys

from .core import evaluate
from .files import load_cases, load_predictions
from .report import write_report, console_summary


def main(argv=None):
    parser = argparse.ArgumentParser(description="Compare two runs of a Korean text normalizer.")
    parser.add_argument("cases", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--out", type=Path, default=Path("out"))
    parser.add_argument("--fail-on-regression", action="store_true",
                        help="Exit 1 when a previously correct case breaks.")
    parser.add_argument("--demo", action="store_true", help="Label results as synthetic examples.")
    args = parser.parse_args(argv)
    try:
        data = evaluate(load_cases(args.cases), load_predictions(args.baseline),
                        load_predictions(args.candidate))
        data["demo"] = args.demo
        write_report(data, args.out)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"HangulCheck: {exc}", file=sys.stderr)
        return 2
    print(console_summary(data))
    print(f"Report: {args.out / 'report.html'}")
    if data["summary"]["missing"]:
        return 2
    return int(args.fail_on_regression and data["summary"]["regression"] > 0)


if __name__ == "__main__":
    raise SystemExit(main())
