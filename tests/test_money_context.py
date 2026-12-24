import unittest

from hangulcheck.normalizers.corrections import (
    apply_corrections,
    sino_integer,
)


class MoneyContextTests(unittest.TestCase):

    def test_sino_integer(self):
        cases = {
            0: "영",
            10: "십",
            105: "백오",
            10000: "일만",
            12000: "일만 이천",
            100010000: "일억 일만",
            120000000: "일억 이천만",
            1000000000000: "일조",
        }

        for number, expected in cases.items():
            with self.subTest(number=number):
                self.assertEqual(
                    sino_integer(number), expected
                )

    def test_large_money(self):
        self.assertEqual(
            apply_corrections("총 100010000원입니다"),
            "총 일억 일만 원입니다",
        )

    def test_transfer(self):
        self.assertEqual(
            apply_corrections("버스를 1번 갈아타야 합니다"),
            "버스를 한 번 갈아타야 합니다",
        )

    def test_knocking(self):
        self.assertEqual(
            apply_corrections("문을 2번 두드렸습니다"),
            "문을 두 번 두드렸습니다",
        )

    def test_bus_number(self):
        text = "1번 버스를 타세요"
        self.assertEqual(apply_corrections(text), text)

    def test_exit_number(self):
        text = "2번 출구로 나오세요"
        self.assertEqual(apply_corrections(text), text)

    def test_repetition(self):
        self.assertEqual(
            apply_corrections("3번 반복했습니다"),
            "세 번 반복했습니다",
        )
