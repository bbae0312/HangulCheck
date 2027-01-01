"""Differential tests for edit distance and category aggregation."""

from itertools import product
from pathlib import Path
import unittest
from unittest.mock import patch

from hangulcheck import core
from hangulcheck.files import load_cases
from hangulcheck.metrics import edit_distance
from hangulcheck.normalizers.rules import RuleBasedNormalizer


def full_matrix(a, b):
    table = [[i + j for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    for i, x in enumerate(a, 1):
        for j, y in enumerate(b, 1):
            table[i][j] = min(table[i - 1][j] + 1, table[i][j - 1] + 1,
                              table[i - 1][j - 1] + (x != y))
    return table[-1][-1]


class ScoringWorkTests(unittest.TestCase):
    def test_all_short_strings(self):
        words = ["".join(chars) for n in range(6) for chars in product("가나", repeat=n)]
        for a, b in product(words, repeat=2):
            self.assertEqual(edit_distance(a, b), full_matrix(a, b), (a, b))

    def test_long_shared_ends(self):
        prefix, suffix = "한" * 5000, "글" * 5000
        self.assertEqual(edit_distance(prefix + "일" + suffix, prefix + suffix), 1)
        self.assertEqual(edit_distance(prefix + "일" + suffix, prefix + "이" + suffix), 1)

    def test_weight_by_reference_characters_and_skip_missing(self):
        cases = {key: dict(input=key, category=key, accepted=[key])
                 for key in ("일", "이삼사", "누락")}
        result = core.evaluate(cases, {"일": "일", "이삼사": "이삼사"},
                               {"일": "이", "이삼사": "이삼사"})
        self.assertEqual(result["summary"]["candidate_cer"], 0.25)
        self.assertIsNone(result["categories"]["누락"]["candidate_cer"])
        self.assertEqual(result["summary"], core.summarize(result["rows"]))

    def test_score_each_prediction_once_on_both_suites(self):
        folder = Path(__file__).resolve().parents[1] / "benchmarks"
        model = RuleBasedNormalizer()
        for name in ("ko_tn_v1.csv", "ko_tn_holdout_v1.csv"):
            cases = load_cases(folder / name)
            raw = {key: case["input"] for key, case in cases.items()}
            predictions = {key: model.normalize(value) for key, value in raw.items()}
            with patch.object(core, "character_errors", wraps=core.character_errors) as spy:
                result = core.evaluate(cases, raw, predictions)
                self.assertEqual(spy.call_count, 2 * len(cases))
            self.assertEqual(result["summary"], core.summarize(result["rows"]))
