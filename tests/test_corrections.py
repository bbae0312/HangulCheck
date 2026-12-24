import unittest

from hangulcheck.normalizers.corrections import (
    apply_corrections,
    native_number,
)


class CorrectionTests(unittest.TestCase):

    def test_native_numbers(self):
        cases = {
            1: "한",
            4: "네",
            12: "열두",
            20: "스무",
            21: "스물한",
            30: "서른",
            99: "아흔아홉",
        }

        for number, expected in cases.items():
            with self.subTest(number=number):
                self.assertEqual(
                    native_number(number), expected
                )

    def test_invalid_native_number(self):
        for number in (0, -1, 100):
            with self.assertRaises(ValueError):
                native_number(number)

    def test_counters(self):
        self.assertEqual(
            apply_corrections("학생 24명이 참석했다"),
            "학생 스물네 명이 참석했다",
        )

    def test_hours(self):
        self.assertEqual(
            apply_corrections("오후 9시에 만나자"),
            "오후 아홉 시에 만나자",
        )

    def test_months(self):
        self.assertEqual(
            apply_corrections("6월부터 10월까지"),
            "유월부터 시월까지",
        )

    def test_units(self):
        self.assertEqual(
            apply_corrections("무게는 18kg입니다"),
            "무게는 18 킬로그램입니다",
        )

    def test_identifier(self):
        self.assertEqual(
            apply_corrections("인증번호 01025"),
            "인증번호 공일공이오",
        )

    def test_phone(self):
        self.assertEqual(
            apply_corrections("전화 010-0000-0000"),
            "전화 공일공 공공공공 공공공공",
        )

    def test_plain_text(self):
        text = "오늘은 날씨가 좋네요"
        self.assertEqual(apply_corrections(text), text)

    def test_ordinal_preserved(self):
        text = "3대 대통령"
        self.assertEqual(apply_corrections(text), text)

    def test_duration_normalized(self):
        self.assertEqual(
            apply_corrections("3시간 동안 공부했다"),
            "세 시간 동안 공부했다",
        )


    def test_error_code_preserved(self):
        text = "오류 코드 404"
        self.assertEqual(apply_corrections(text), text)


if __name__ == "__main__":
    unittest.main()