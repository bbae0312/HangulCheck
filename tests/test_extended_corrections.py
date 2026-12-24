import unittest

from hangulcheck.normalizers.corrections import (
    apply_corrections,
)


class ExtendedCorrectionTests(unittest.TestCase):

    def test_grams(self):
        self.assertEqual(
            apply_corrections("200g"),
            "200 그램",
        )

    def test_kilograms(self):
        self.assertEqual(
            apply_corrections("15kg"),
            "15 킬로그램",
        )

    def test_duration_two(self):
        self.assertEqual(
            apply_corrections("2시간"),
            "두 시간",
        )

    def test_duration_twelve(self):
        self.assertEqual(
            apply_corrections("12시간"),
            "열두 시간",
        )

    def test_duration_twenty(self):
        self.assertEqual(
            apply_corrections("20시간"),
            "스무 시간",
        )

    def test_clock_time(self):
        self.assertEqual(
            apply_corrections("3시"),
            "세 시",
        )

    def test_large_duration(self):
        self.assertEqual(
            apply_corrections("100시간"),
            "100시간",
        )
