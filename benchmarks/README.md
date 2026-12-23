# Korean TN benchmark

`ko_tn_v1.csv` contains 94 synthetic Korean sentences
across 12 categories.

The dataset covers common normalization cases such as
dates, time, counters, currency, measurements, phone
numbers, and context-dependent number readings.

Plain text cases are included to check for unwanted changes.

Alternative readings are separated by `|`.

The initial cases were drafted with AI assistance and
require manual review. No proprietary datasets are used.

## Initial baseline

- Model: rules-v1
- Correct: 21/94
- Exact-match accuracy: 22.34%

The baseline is intentionally limited and serves as a
starting point for model comparison.
