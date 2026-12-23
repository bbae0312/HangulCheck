import unittest
from unittest.mock import Mock

from hangulcheck.normalizers.hybrid_v2 import (
    HybridV2Normalizer,
)


class HybridV2Tests(unittest.TestCase):

    def setUp(self):
        self.wfst = Mock()
        self.llm = Mock()

        self.model = HybridV2Normalizer(
            wfst=self.wfst,
            llm=self.llm,
        )

    def test_passthrough(self):
        self.assertEqual(
            self.model.normalize("안녕하세요"),
            "안녕하세요",
        )

        self.wfst.normalize.assert_not_called()
        self.llm.normalize.assert_not_called()

    def test_correction_only(self):
        self.assertEqual(
            self.model.normalize("학생 4명"),
            "학생 네 명",
        )

        self.wfst.normalize.assert_not_called()
        self.llm.normalize.assert_not_called()

        stats = self.model.get_stats()

        self.assertEqual(stats["corrected"], 1)
        self.assertEqual(stats["correction_only"], 1)
        self.assertEqual(stats["total"], 1)

    def test_correction_then_wfst(self):
        self.wfst.normalize.return_value = "이십 킬로그램"

        result = self.model.normalize("20kg")

        self.assertEqual(result, "이십 킬로그램")

        self.wfst.normalize.assert_called_once_with(
            "20 킬로그램"
        )

        self.llm.normalize.assert_not_called()

    def test_llm_fallback(self):
        self.wfst.normalize.side_effect = RuntimeError(
            "WFST failure"
        )

        self.llm.normalize.return_value = "이십 킬로그램"

        result = self.model.normalize("20kg")

        self.assertEqual(result, "이십 킬로그램")
        self.llm.normalize.assert_called_once_with(
            "20 킬로그램"
        )

    def test_routing_totals(self):
        self.wfst.normalize.return_value = "삼천 원"

        self.model.normalize("안녕하세요")
        self.model.normalize("학생 4명")
        self.model.normalize("3000원")

        stats = self.model.get_stats()

        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["passthrough"], 1)
        self.assertEqual(stats["correction_only"], 1)
        self.assertEqual(stats["wfst"], 1)


if __name__ == "__main__":
    unittest.main()