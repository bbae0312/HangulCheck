import unittest

from hangulcheck.semantic.parser import extract_tokens
from hangulcheck.semantic.types import SemanticToken


class SemanticTokenTests(unittest.TestCase):

    def test_money(self):
        expected = [SemanticToken(3000, "KRW")]
        self.assertEqual(
            extract_tokens("3000원"), expected
        )
        self.assertEqual(
            extract_tokens("삼천 원"), expected
        )

    def test_count(self):
        self.assertEqual(
            extract_tokens("사과 4개"),
            extract_tokens("사과 네 개"),
        )
        self.assertEqual(
            extract_tokens("사과 네 개"),
            [SemanticToken(4, "개")],
        )

    def test_measurement(self):
        self.assertEqual(
            extract_tokens("23kg"),
            [SemanticToken(23, "kg")],
        )
        self.assertEqual(
            extract_tokens("이십삼 킬로그램"),
            [SemanticToken(23, "kg")],
        )

    def test_multiple_tokens(self):
        self.assertEqual(
            extract_tokens("사과 3개에 6000원"),
            [
                SemanticToken(3, "개"),
                SemanticToken(6000, "KRW"),
            ],
        )

    def test_unsupported(self):
        for text in (
            "안녕하세요",
            "3.14kg",
            "-5kg",
            "3대 대통령",
            "만만원",
        ):
            with self.subTest(text=text):
                self.assertEqual(
                    extract_tokens(text), []
                )


if __name__ == "__main__":
    unittest.main()
