import unittest

from hangulcheck.runner import run_normalizer


class EchoNormalizer:
    name = "echo"

    def normalize(self, text):
        return text


class BrokenNormalizer:
    name = "broken"

    def normalize(self, text):
        raise RuntimeError("Model failed")


class RunnerTests(unittest.TestCase):

    def setUp(self):
        self.cases = {
            "T01": {"input": "3시입니다."},
            "T02": {"input": "6월입니다."},
        }

    def test_successful_predictions(self):
        results = run_normalizer(
            EchoNormalizer(), self.cases
        )

        self.assertEqual(len(results), 2)
        self.assertEqual(results[0].case_id, "T01")
        self.assertEqual(results[0].output, "3시입니다.")
        self.assertIsNone(results[0].error)
        self.assertGreaterEqual(results[0].latency_ms, 0)

    def test_model_failure(self):
        results = run_normalizer(
            BrokenNormalizer(), self.cases
        )

        self.assertEqual(len(results), 2)

        for result in results:
            self.assertIsNone(result.output)
            self.assertIn("RuntimeError", result.error)


if __name__ == "__main__":
    unittest.main()
