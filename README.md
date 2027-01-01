# HangulCheck

A Korean text normalization and regression evaluation toolkit. Compare rule-based, WFST and local LLM approaches and identify case-level regressions that aggregate accuracy can hide.

[한국어로 시작하기](START_HERE_KO.md) includes a short debugging exercise and expected results.

## Try the example

Run from this directory with Python 3.10 or newer. The evaluator and demo use only the standard library. They make no network requests.

```bash
python3 demo.py
python3 -m unittest discover -s tests -v
```

Open `out/demo/report.html` in a browser. The demo writes both prediction files and a machine-readable `report.json` into the same directory. It replaces them on each run.

The suite contains 24 original examples. Two deliberately small sets of rules in `demo.py` read only the category and input. They each score 21/24. A change fixes the readings of June and October but breaks two previously correct times. One counter error persists. These numbers describe a teaching fixture, not a model benchmark.

## Normalization benchmark

The benchmark runner supports `rules-v1`, `nemo`, `ollama`, `ollama-fewshot`, `hybrid` and `hybrid-v2`. Hybrid v2 adds context-aware preprocessing.

```bash
python3 -m hangulcheck.benchmark benchmarks/ko_tn_v1.csv --model rules-v1 --out out/rules
```

The runner saves predictions, latency, throughput and error counts. Compare prediction files with the evaluator below. NeMo and Ollama backends require their respective dependencies and local setup.

The [benchmark dataset](benchmarks/README.md) contains 94 synthetic cases across 12 categories. Its initial rules baseline is 21/94 (22.34% exact match). The dataset requires manual review; this is not a production accuracy claim.

## Compare your own runs

Create three UTF-8 CSV files using the headers below. Both systems must process the same source sentences. Keep IDs stable and use a new ID when the input changes.

```csv
id,category,input,expected
T01,TIME,3시 3분에 만나요.,세 시 삼 분에 만나요.
D01,CODE,코드 007,코드 공공칠|코드 영영칠
```

```csv
id,output
T01,세 시 삼 분에 만나요.
D01,코드 공공칠
```

The second schema applies to both prediction files. CSV row order does not matter. Use `|` only to separate accepted readings. IDs must be unique in each file. Quote fields with commas using standard CSV rules.

```bash
python3 -m hangulcheck cases.csv baseline.csv candidate.csv --out out/experiment --fail-on-regression
```

| Baseline | Candidate | Status |
|---|---|---|
| Correct | Incorrect | regression |
| Incorrect | Correct | fixed |
| Incorrect | Incorrect | persistent |
| Correct | Correct | passed |
| Either prediction absent or blank | — | missing |

- Text matching applies NFC, trims whitespace and collapses whitespace runs. It preserves word boundaries, punctuation and digits. Every accepted alternative has equal weight. An unexpected reading still needs human review.
- Accuracy uses only rows that have both predictions. Coverage appears separately. A report with no comparable rows shows a dash. The HTML filters change the visible rows only. JSON contains global counts, per-category counts and case-level results.
- Exit code 0 means a completed comparison. With `--fail-on-regression`, any regression returns 1 even if aggregate accuracy improves. Missing predictions produce a report and return 2. Invalid or unreadable files, unknown IDs and duplicate IDs return 2 without a fresh comparison. Use separate output folders for independent runs.
- Reports contain the original text and both predictions. Keep sensitive data out of public repositories and reports.

## Reproduce the scoring checks

Run `python3 -m unittest discover -s tests -p test_scoring_work.py -v`.
The evaluator scores each paired output once in its category and adds
the integer totals for the overall report. Dividing total edits by total
reference characters keeps long and short categories correctly weighted.

The tests compare raw inputs with rule-based predictions across 194 CSV
rows, check the number of calls to `character_errors` and compare the
aggregated result with a separate pass over every row. An independent
full matrix checks 3,969 short string pairs. The production distance
function trims common ends and keeps two rows on the shorter axis.
Worst-case time remains O(mn) with O(min(m, n)) auxiliary space.

## Repository guide

| Path | Purpose |
|---|---|
| `hangulcheck/core.py` | Classification and paired metrics |
| `hangulcheck/files.py` | CSV validation and ID alignment inputs |
| `hangulcheck/__main__.py` | CLI flags and exit codes |
| `hangulcheck/report.py`, `hangulcheck/report.html` | Local HTML and JSON reports |
| `examples/cases.csv`, `demo.py` | Handwritten suite and deliberately limited rules |
| `tests/` | Unit and integration coverage |
| `.github/workflows/check.yml` | Tests and a demo summary on push and pull requests |

The example workflow keeps the intentionally imperfect demo separate from the test gate. To gate a real normalization change, first generate comparable outputs from the base and proposed versions and run the CLI with `--fail-on-regression`. The evaluator consumes CSV predictions; the separate benchmark runner generates them using the selected backend. The project is experimental and has no persistent job queue.

## Hybrid v3: Semantic Validation

Hybrid v3 combines context-aware rules, WFST
normalization, and an optional LLM fallback.

A numeric semantic validator compares extracted
values and units between the source and candidate
output before accepting the normalization.

### Architecture

Input -> Context-aware corrections
      -> WFST normalization when needed
      -> Semantic validation
      -> LLM fallback if necessary
      -> Original input if all candidates fail

### Benchmark Results

| Dataset | Cases | Exact | Relaxed | Mean latency | P95 latency |
|---|---:|---:|---:|---:|---:|
| Development v1 | 94 | 74.47% | 100% | 1.27 ms | 2.69 ms |
| Additional regression set | 100 | 74.00% | 100% | 1.24 ms | 2.74 ms |

Relaxed matching ignores whitespace differences.

On the additional synthetic dataset, relaxed
accuracy improved from 92% to 100%.

### Testing

- The MONEY reference check covers both CSVs, including comma grouping
  and Korean scales such as `35,000원`, `85만원` and `1,000만원`. Run it
  offline with `python -m unittest discover -s tests -p test_grouped_numbers.py`.
  A value change from `35,000원` to `삼천오백 원` now triggers fallback.
  Digit coefficients before 조, 억 and 만 are limited to four digits each.
- 50 valid numeric-value validation cases.
- 50 intentionally corrupted numeric-value cases.
- 50 intentionally corrupted measurement-unit cases.
- Regression tests for Korean large numbers,
  counters, durations, and context-dependent readings.
- Mock-based tests for fallback and provider failures.

### Reproduce

    python -m unittest discover -s tests -v

    python -m hangulcheck.benchmark \
      benchmarks/ko_tn_v1.csv \
      --model hybrid-v3 \
      --out out/hybrid-v3

    python -m hangulcheck.benchmark \
      benchmarks/ko_tn_holdout_v1.csv \
      --model hybrid-v3 \
      --out out/holdout-v3

The benchmark requires a working NeMo/Pynini
environment. Ollama is required when LLM fallback
is exercised.

### Limitations

- Both datasets are synthetic and were used during
  development. Results do not establish real-world
  generalization.
- Semantic validation covers selected integer and
  unit expressions, not complete sentence meaning.
- Unsupported expressions may be accepted as UNKNOWN.
- In the two original runs before grouped-number support, 80 candidate
  validations passed and 104 were UNKNOWN.
- No LLM fallback was required in the final runs.
- Latency measurements are local, single-run results.
