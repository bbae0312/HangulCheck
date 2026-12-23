import unittest
from unicodedata import normalize
from hangulcheck.core import classify, evaluate


class ScoringTests(unittest.TestCase):
    def test_transitions(self):
        for before, after, expected in [
            ("세 시", "삼 시", "regression"),
            ("삼 시", "세 시", "fixed"),
            ("삼 시", "두 시", "persistent"),
            ("세 시", "세 시", "passed"),
            (None, "세 시", "missing"),
            ("세 시", None, "missing"),
            (None, None, "missing"),
        ]:
            with self.subTest(before=before, after=after):
                self.assertEqual(classify(["세 시"], before, after), expected)

    def test_alternate_reading_is_a_pass(self):
        self.assertEqual(classify(["공칠", "영칠"], "공칠", "영칠"), "passed")

    def test_unicode_and_repeated_spaces(self):
        self.assertEqual(classify(["세 시"], normalize("NFD", "세 시"), " 세   시 "), "passed")

    def test_strict_word_boundaries_and_punctuation(self):
        self.assertEqual(classify(["세 시"], "세 시", "세시"), "regression")
        self.assertEqual(classify(["세 시"], "세 시", "세 시!"), "regression")

    def setUp(self):
        self.cases = {"a": {"input": "3시", "category": "TIME", "accepted": ["세 시"]},
                      "b": {"input": "6월", "category": "MONTH", "accepted": ["유월"]}}

    def test_identical_scores_can_hide_regressions_and_fixes(self):
        data = evaluate(self.cases, {"b": "육월", "a": "세 시"}, {"a": "삼 시", "b": "유월"})
        summary = data["summary"]
        self.assertEqual(summary["baseline_correct"], summary["candidate_correct"])
        self.assertEqual(summary["regression"], 1)
        self.assertEqual(summary["fixed"], 1)
        self.assertEqual(data["categories"]["TIME"]["regression"], 1)
        self.assertEqual(data["categories"]["MONTH"]["fixed"], 1)

    def test_only_comparable_pairs_are_scored(self):
        s = evaluate(self.cases, {"a": "세 시", "b": "육월"}, {"b": "유월"})["summary"]
        self.assertEqual((s["total"], s["paired"], s["missing"]), (2, 1, 1))
        self.assertEqual((s["baseline_correct"], s["candidate_correct"]), (0, 1))

    def test_unknown_id(self):
        with self.assertRaisesRegex(ValueError, "unknown IDs"):
            evaluate(self.cases, {}, {"z": "유월"})
