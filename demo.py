"""Generate real output CSVs with two intentionally limited, offline teaching rules."""
import csv
from pathlib import Path
import re
import sys

from hangulcheck.__main__ import main
from hangulcheck.files import load_cases

DIGIT = "공일이삼사오육칠팔구"
SINO = {i: DIGIT[i] for i in range(1, 10)}
SINO.update({10: "십", 11: "십일", 12: "십이"})
NATIVE = {1: "한", 2: "두", 3: "세", 4: "네", 5: "다섯", 6: "여섯", 7: "일곱",
          8: "여덟", 9: "아홉", 10: "열", 11: "열한", 12: "열두", 20: "스물"}


def read_time(hour, minute, candidate):
    # Learning task: this candidate reads the hour incorrectly when minutes are present.
    hours = SINO if candidate and minute is not None else NATIVE
    result = hours[hour] + " 시"
    if minute is not None:
        result += " " + SINO[minute] + " 분"
    return result


def predict(category, text, candidate):
    """Only the four patterns in examples/cases.csv are supported. Never reads references."""
    if category == "TIME":
        def clock(match):
            h, m = match.groups()
            return read_time(int(h), int(m) if m else None, candidate)
        return re.sub(r"(\d+)시(?: (\d+)분)?", clock, text)
    if category == "MONTH":
        months = dict(SINO)
        if candidate:
            months.update({6: "유", 10: "시"})
        return re.sub(r"(\d+)월", lambda m: months[int(m[1])] + "월", text)
    if category == "COUNT":
        return re.sub(r"(\d+)개", lambda m: NATIVE[int(m[1])] + " 개", text)
    if category == "CODE":
        return re.sub(r"\d+", lambda m: "".join(DIGIT[int(d)] for d in m[0]), text)
    raise ValueError(category)


def run(out=Path("out/demo")):
    suite = Path(__file__).resolve().parent / "examples" / "cases.csv"
    cases = load_cases(suite)
    out.mkdir(parents=True, exist_ok=True)
    for name in ("baseline", "candidate"):
        with (out / (name + ".csv")).open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "output"])
            for key, case in cases.items():
                output = predict(case["category"], case["input"], name == "candidate")
                writer.writerow([key, output])
    return main([str(suite), str(out / "baseline.csv"), str(out / "candidate.csv"),
                 "--out", str(out), "--demo"])


if __name__ == "__main__":
    sys.exit(run())
