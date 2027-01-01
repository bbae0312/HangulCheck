"""Semantic coverage for digit grouping and Korean scale markers."""

import csv
from pathlib import Path
import unittest
from unittest.mock import Mock

from hangulcheck.normalizers.hybrid_v3 import HybridV3Normalizer
from hangulcheck.semantic.parser import extract_tokens, parse_integer
from hangulcheck.semantic.types import SemanticToken, Status
from hangulcheck.semantic.validator import validate


class GroupedNumberTests(unittest.TestCase):
    def test_scale_groups_and_remainder(self):
        for text, value in (
            ("35,000", 35000),
            ("85만", 850000),
            ("1,000만", 10000000),
            ("1억 2,500만 150", 125000150),
            ("1조2억3만4", 1000200030004),
            ("999,999,999,999,999,999", 10**18 - 1),
        ):
            with self.subTest(text=text):
                self.assertEqual(parse_integer(text), value)
                self.assertEqual(extract_tokens(text + "원"), [SemanticToken(value, "KRW")])

    def test_unsupported_forms_do_not_match_a_trailing_fragment(self):
        for text in ("12,34", "1,,000", "1,00,000", "1.25만", "-85만",
                     "2만3억", "2억3억", "10000만", "1,000,000,000,000,000,000"):
            with self.subTest(text=text):
                self.assertIsNone(parse_integer(text))
                self.assertEqual(extract_tokens(text + "원"), [])

    def test_all_money_references_preserve_value_and_unit(self):
        root = Path(__file__).resolve().parents[1] / "benchmarks"
        for name in ("ko_tn_v1.csv", "ko_tn_holdout_v1.csv"):
            with (root / name).open(encoding="utf-8", newline="") as stream:
                rows = [row for row in csv.DictReader(stream) if row["category"] == "MONEY"]
            self.assertTrue(rows)
            for row in rows:
                for expected in row["expected"].split("|"):
                    with self.subTest(case=row["id"], expected=expected):
                        self.assertEqual(validate(row["input"], expected).status, Status.PASS)

    def test_wrong_scale_or_unit_fails(self):
        for source, candidate in (("1,000만원", "천 원"), ("85만원", "팔십오억 원"),
                                  ("35,000원", "삼만 오천 개"), ("2,000g", "이천 킬로그램")):
            with self.subTest(source=source):
                self.assertEqual(validate(source, candidate).status, Status.FAIL)

    def test_wrong_grouped_amount_triggers_fallback(self):
        primary, fallback = Mock(), Mock()
        primary.normalize.return_value = "삼천오백 원"
        fallback.normalize.return_value = "삼만 오천 원"
        model = HybridV3Normalizer(wfst=primary, llm=fallback)
        self.assertEqual(model.normalize("35,000원"), "삼만 오천 원")
        self.assertEqual(model.get_stats()["semantic_fallback"], 1)
        fallback.normalize.assert_called_once()
