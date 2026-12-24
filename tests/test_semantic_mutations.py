import unittest

from hangulcheck.semantic.validator import validate
from hangulcheck.semantic.types import Status
from hangulcheck.normalizers.corrections import (
    sino_integer,
)


class SemanticMutationTests(unittest.TestCase):

    def test_valid_values(self):
        for i in range(1, 51):
            with self.subTest(value=i):
                result = validate(
                    f"무게는 {i}kg입니다",
                    f"무게는 {sino_integer(i)} 킬로그램입니다",
                )
                self.assertEqual(result.status, Status.PASS)

    def test_wrong_values(self):
        for i in range(1, 51):
            with self.subTest(value=i):
                result = validate(
                    f"무게는 {i}kg입니다",
                    f"무게는 {sino_integer(i+1)} 킬로그램입니다",
                )
                self.assertEqual(result.status, Status.FAIL)

    def test_wrong_units(self):
        for i in range(1, 51):
            with self.subTest(value=i):
                result = validate(
                    f"무게는 {i}kg입니다",
                    f"무게는 {sino_integer(i)} 그램입니다",
                )
                self.assertEqual(result.status, Status.FAIL)
