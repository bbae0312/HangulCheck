import csv
import json
import tempfile
import unittest
from pathlib import Path

from hangulcheck.benchmark import main


class BenchmarkTests(unittest.TestCase):

    def test_benchmark_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cases = root / "cases.csv"
            out = root / "results"

            cases.write_text(
                "id,category,input,expected\n"
                "T01,TIME,3시,세 시\n"
                "M01,MONTH,6월,유월\n",
                encoding="utf-8",
            )

            status = main([
                str(cases),
                "--model", "rules-v1",
                "--out", str(out),
            ])

            self.assertEqual(status, 0)

            with (out / "predictions.csv").open(
                encoding="utf-8"
            ) as f:
                rows = list(csv.DictReader(f))

            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["output"], "세 시")
            self.assertEqual(rows[1]["output"], "유월")

            metadata = json.loads(
                (out / "run.json").read_text(
                    encoding="utf-8"
                )
            )

            self.assertEqual(metadata["total"], 2)
            self.assertEqual(metadata["successful"], 2)
            self.assertEqual(metadata["failed"], 0)
            self.assertGreaterEqual(
                metadata["mean_latency_ms"], 0
            )
            self.assertGreaterEqual(
                metadata["p95_latency_ms"], 0
            )


if __name__ == "__main__":
    unittest.main()
