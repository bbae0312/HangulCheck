import unittest

from hangulcheck.semantic.validator import validate
from hangulcheck.semantic.types import Status


class SemanticBoundaryTests(unittest.TestCase):

    def test_water_measurement(self):
        result = validate(
            "물 500ml를 넣고 끓여 주세요",
            "물 오백 밀리리터를 넣고 끓여 주세요",
        )
        self.assertEqual(result.status, Status.PASS)

    def test_mixed_measurement_and_counter(self):
        result = validate(
            "500ml짜리 물 2병 주세요",
            "오백 밀리리터짜리 물 두 병 주세요",
        )
        self.assertEqual(result.status, Status.PASS)

    def test_wrong_measurement(self):
        result = validate(
            "물 500ml를 넣어 주세요",
            "물 육백 밀리리터를 넣어 주세요",
        )
        self.assertEqual(result.status, Status.FAIL)

    def test_wrong_counter(self):
        result = validate(
            "500ml짜리 물 2병 주세요",
            "오백 밀리리터짜리 물 세 병 주세요",
        )
        self.assertEqual(result.status, Status.FAIL)


if __name__ == "__main__":
    unittest.main()
