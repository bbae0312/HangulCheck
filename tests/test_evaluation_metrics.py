import unittest

from hangulcheck.core import evaluate


class EvaluationMetricsTests(unittest.TestCase):

    def setUp(self):
        self.cases = {
            "T01": {
                "category": "TIME",
                "input": "3시",
                "accepted": ["세 시"],
            },
            "M01": {
                "category": "MONTH",
                "input": "6월",
                "accepted": ["유월"],
            },
        }

    def test_spacing_only_error(self):
        baseline = {
            "T01": "세 시",
            "M01": "유월",
        }

        candidate = {
            "T01": "세시",
            "M01": "유월",
        }

        result = evaluate(
            self.cases, baseline, candidate
        )

        summary = result["summary"]

        self.assertEqual(summary["baseline_correct"], 2)
        self.assertEqual(summary["candidate_correct"], 1)
        self.assertEqual(summary["candidate_relaxed_correct"], 2)
        self.assertEqual(summary["candidate_spacing_only"], 1)
        self.assertEqual(summary["candidate_cer"], 0.0)
        self.assertEqual(summary["regression"], 1)

    def test_character_errors(self):
        baseline = {
            "T01": "세 시",
            "M01": "유월",
        }

        candidate = {
            "T01": "삼 시",
            "M01": "유월",
        }

        summary = evaluate(
            self.cases, baseline, candidate
        )["summary"]

        self.assertEqual(summary["candidate_character_errors"], 1)
        self.assertEqual(summary["candidate_reference_characters"], 4)
        self.assertAlmostEqual(summary["candidate_cer"], 0.25)
        self.assertEqual(summary["candidate_spacing_only"], 0)

    def test_missing_predictions(self):
        baseline = {
            "T01": "세 시",
            "M01": "유월",
        }

        candidate = {
            "T01": "세시",
        }

        summary = evaluate(
            self.cases, baseline, candidate
        )["summary"]

        self.assertEqual(summary["paired"], 1)
        self.assertEqual(summary["missing"], 1)
        self.assertEqual(summary["candidate_relaxed_correct"], 1)
        self.assertEqual(summary["candidate_reference_characters"], 2)

    def test_zero_pairs(self):
        summary = evaluate(
            self.cases, {}, {}
        )["summary"]

        self.assertEqual(summary["paired"], 0)
        self.assertEqual(summary["missing"], 2)
        self.assertIsNone(summary["baseline_cer"])
        self.assertIsNone(summary["candidate_cer"])

    def test_category_metrics(self):
        baseline = {
            "T01": "세 시",
            "M01": "유월",
        }

        candidate = {
            "T01": "세시",
            "M01": "육월",
        }

        categories = evaluate(
            self.cases, baseline, candidate
        )["categories"]

        self.assertEqual(
            categories["TIME"]["candidate_spacing_only"], 1
        )

        self.assertEqual(
            categories["MONTH"]["candidate_relaxed_correct"], 0
        )

        self.assertAlmostEqual(
            categories["MONTH"]["candidate_cer"], 0.5
        )


if __name__ == "__main__":
    unittest.main()