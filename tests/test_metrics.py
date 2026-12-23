import unittest
from unicodedata import normalize

from hangulcheck.metrics import (
    compact,
    relaxed_match,
    edit_distance,
    character_errors,
    character_error_rate,
)


class MetricsTests(unittest.TestCase):

    def test_compact(self):
        self.assertEqual(compact("세 시"), "세시")

    def test_unicode(self):
        text = normalize("NFD", "세 시")
        self.assertEqual(compact(text), "세시")

    def test_relaxed_match(self):
        self.assertTrue(
            relaxed_match(["세 시"], "세시")
        )

    def test_incorrect_reading(self):
        self.assertFalse(
            relaxed_match(["세 시"], "삼시")
        )

    def test_punctuation_preserved(self):
        self.assertFalse(
            relaxed_match(["세 시"], "세시!")
        )

    def test_alternate_reference(self):
        self.assertTrue(
            relaxed_match(["공 칠", "영 칠"], "영칠")
        )

    def test_edit_distance(self):
        self.assertEqual(edit_distance("세시", "삼시"), 1)
        self.assertEqual(edit_distance("세시", "세시"), 0)
        self.assertEqual(edit_distance("", "세시"), 2)
        self.assertEqual(edit_distance("세시", ""), 2)

    def test_character_error_rate(self):
        self.assertEqual(
            character_error_rate(["세 시"], "삼시"),
            0.5,
        )

    def test_spacing_only_cer(self):
        self.assertEqual(
            character_error_rate(["세 시"], "세시"),
            0.0,
        )

    def test_best_reference(self):
        self.assertEqual(
            character_errors(["공칠", "영칠"], "영칠"),
            (0, 2),
        )

    def test_missing_prediction(self):
        self.assertIsNone(
            character_error_rate(["세 시"], None)
        )
        self.assertFalse(
            relaxed_match(["세 시"], None)
        )


if __name__ == "__main__":
    unittest.main()