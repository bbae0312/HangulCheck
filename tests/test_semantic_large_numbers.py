import unittest

from hangulcheck.semantic.parser import parse_integer
from hangulcheck.semantic.validator import validate
from hangulcheck.semantic.types import Status


class LargeNumberTests(unittest.TestCase):

    def test_large_numbers(self):
        cases = {
            "만": 10000,
            "삼만": 30000,
            "만이천": 12000,
            "만 이천": 12000,
            "일만 이천": 12000,
            "십만": 100000,
            "백만": 1000000,
            "일억": 100000000,
            "일억 이천만": 120000000,
            "일조": 1000000000000,
        }

        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(
                    parse_integer(text), expected
                )

    def test_invalid_numbers(self):
        for text in (
            "만만", "만억", "억억",
            "삼사만", "십십만",
        ):
            with self.subTest(text=text):
                self.assertIsNone(parse_integer(text))

    def test_m005_regression(self):
        source = "배송비 포함해서 12000원입니다"

        for output in (
            "배송비 포함해서 만이천 원입니다",
            "배송비 포함해서 만 이천 원입니다",
            "배송비 포함해서 일만 이천 원입니다",
        ):
            with self.subTest(output=output):
                self.assertEqual(
                    validate(source, output).status,
                    Status.PASS,
                )

    def test_wrong_amount(self):
        self.assertEqual(
            validate(
                "12000원",
                "만 삼천 원",
            ).status,
            Status.FAIL,
        )


if __name__ == "__main__":
    unittest.main()
