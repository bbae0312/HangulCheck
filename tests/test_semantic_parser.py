import unittest

from hangulcheck.semantic.parser import parse_integer


class SemanticParserTests(unittest.TestCase):

    def test_arabic(self):
        self.assertEqual(parse_integer("3000"), 3000)

    def test_sino(self):
        cases = {
            "삼천": 3000,
            "이십삼": 23,
            "삼백": 300,
            "육천": 6000,
            "천이백삼십사": 1234,
            "십": 10,
            "영": 0,
        }

        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(
                    parse_integer(text), expected
                )

    def test_native(self):
        cases = {
            "네": 4,
            "세": 3,
            "스무": 20,
            "서른": 30,
            "열한": 11,
            "아흔아홉": 99,
        }

        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(
                    parse_integer(text), expected
                )

    def test_invalid(self):
        for text in (
            "", "안녕하세요", "3.14", "십십",
            "삼사", "백천", "스무한",
        ):
            with self.subTest(text=text):
                self.assertIsNone(parse_integer(text))


if __name__ == "__main__":
    unittest.main()
