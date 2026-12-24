import unittest
from unittest.mock import Mock

from hangulcheck.normalizers.hybrid_v3 import (
    HybridV3Normalizer,
)


class HybridV3Tests(unittest.TestCase):

    def setUp(self):
        self.wfst = Mock()
        self.llm = Mock()

        self.model = HybridV3Normalizer(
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

    def test_valid_wfst(self):
        self.wfst.normalize.return_value = "삼천 원"

        self.assertEqual(
            self.model.normalize("3000원"),
            "삼천 원",
        )
        self.llm.normalize.assert_not_called()

    def test_semantic_fallback(self):
        self.wfst.normalize.return_value = "오천 원"
        self.llm.normalize.return_value = "삼천 원"

        self.assertEqual(
            self.model.normalize("3000원"),
            "삼천 원",
        )

        self.assertEqual(
            self.model.get_stats()["semantic_fallback"],
            1,
        )

    def test_wrong_unit(self):
        self.wfst.normalize.return_value = "이십 그램"
        self.llm.normalize.return_value = "이십 킬로그램"

        self.assertEqual(
            self.model.normalize("20kg"),
            "이십 킬로그램",
        )

    def test_both_models_wrong(self):
        self.wfst.normalize.return_value = "오천 원"
        self.llm.normalize.return_value = "육천 원"

        self.assertEqual(
            self.model.normalize("3000원"),
            "3000원",
        )

        self.assertEqual(
            self.model.get_stats()["rejected"],
            1,
        )

    def test_provider_errors(self):
        self.wfst.normalize.side_effect = RuntimeError()
        self.llm.normalize.side_effect = RuntimeError()

        self.assertEqual(
            self.model.normalize("3000원"),
            "3000원",
        )

    def test_unknown_expression(self):
        self.wfst.normalize.return_value = "유월"

        self.assertEqual(
            self.model.normalize("6월"),
            "유월",
        )

        self.assertEqual(
            self.model.get_stats()["semantic_unknown"],
            1,
        )


if __name__ == "__main__":
    unittest.main()
