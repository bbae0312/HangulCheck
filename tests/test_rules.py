import unittest

from hangulcheck.normalizers.rules import RuleBasedNormalizer


class RuleTests(unittest.TestCase):

    def setUp(self):
        self.model = RuleBasedNormalizer()

    def test_time(self):
        self.assertEqual(
            self.model.normalize("3시 45분에 만나요."),
            "세 시 사십오 분에 만나요.",
        )

    def test_month(self):
        self.assertEqual(
            self.model.normalize("6월과 10월"),
            "유월과 시월",
        )

    def test_count(self):
        self.assertEqual(
            self.model.normalize("연필 20개"),
            "연필 스무 개",
        )

    def test_code(self):
        self.assertEqual(
            self.model.normalize("코드 007"),
            "코드 공공칠",
        )

    def test_mixed(self):
        self.assertEqual(
            self.model.normalize("6월 3시에 사과 2개"),
            "유월 세 시에 사과 두 개",
        )

    def test_unsupported(self):
        self.assertEqual(
            self.model.normalize("25시"),
            "25시",
        )

    def test_plain_text(self):
        self.assertEqual(
            self.model.normalize("안녕하세요."),
            "안녕하세요.",
        )
