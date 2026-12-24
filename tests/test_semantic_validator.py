import unittest

from hangulcheck.semantic.types import Status
from hangulcheck.semantic.validator import validate


class SemanticValidatorTests(unittest.TestCase):

    def test_valid_money(self):
        self.assertEqual(
            validate("3000원", "삼천 원").status,
            Status.PASS,
        )

    def test_wrong_value(self):
        self.assertEqual(
            validate("3000원", "오천 원").status,
            Status.FAIL,
        )

    def test_wrong_unit(self):
        self.assertEqual(
            validate("23kg", "이십삼 그램").status,
            Status.FAIL,
        )

    def test_valid_counter(self):
        self.assertEqual(
            validate("사과 4개", "사과 네 개").status,
            Status.PASS,
        )

    def test_missing_token(self):
        self.assertEqual(
            validate("3000원", "금액").status,
            Status.FAIL,
        )

    def test_extra_token(self):
        self.assertEqual(
            validate(
                "사과 3개",
                "사과 세 개와 배 두 개",
            ).status,
            Status.FAIL,
        )

    def test_multiple_tokens(self):
        self.assertEqual(
            validate(
                "사과 3개에 6000원",
                "사과 세 개에 육천 원",
            ).status,
            Status.PASS,
        )

    def test_reordered_tokens(self):
        self.assertEqual(
            validate(
                "사과 3개 배 4개",
                "사과 네 개 배 세 개",
            ).status,
            Status.FAIL,
        )

    def test_unknown(self):
        self.assertEqual(
            validate(
                "3.14kg",
                "삼 점 일 사 킬로그램",
            ).status,
            Status.UNKNOWN,
        )


if __name__ == "__main__":
    unittest.main()
