import unittest
from unittest.mock import Mock

from hangulcheck.normalizers.hybrid import HybridNormalizer


class HybridTests(unittest.TestCase):

    def setUp(self):
        self.wfst = Mock()
        self.llm = Mock()

        self.model = HybridNormalizer(
            wfst=self.wfst,
            llm=self.llm,
        )

    def test_passthrough(self):
        result = self.model.normalize("안녕하세요")

        self.assertEqual(result, "안녕하세요")
        self.wfst.normalize.assert_not_called()
        self.llm.normalize.assert_not_called()
        self.assertEqual(self.model.get_stats()["passthrough"], 1)

    def test_wfst_success(self):
        self.wfst.normalize.return_value = "세 시"

        result = self.model.normalize("3시")

        self.assertEqual(result, "세 시")
        self.llm.normalize.assert_not_called()
        self.assertEqual(self.model.get_stats()["wfst"], 1)

    def test_remaining_digits(self):
        self.wfst.normalize.return_value = "3시"
        self.llm.normalize.return_value = "세 시"

        result = self.model.normalize("3시")

        self.assertEqual(result, "세 시")
        self.llm.normalize.assert_called_once_with("3시")
        self.assertEqual(self.model.get_stats()["llm"], 1)

    def test_wfst_failure(self):
        self.wfst.normalize.side_effect = RuntimeError("WFST failed")
        self.llm.normalize.return_value = "세 시"

        result = self.model.normalize("3시")

        self.assertEqual(result, "세 시")
        self.assertEqual(self.model.get_stats()["wfst_errors"], 1)
        self.assertEqual(self.model.get_stats()["llm"], 1)

    def test_invalid_wfst_output(self):
        self.wfst.normalize.return_value = ""
        self.llm.normalize.return_value = "세 시"

        self.assertEqual(
            self.model.normalize("3시"), "세 시"
        )

        self.assertEqual(self.model.get_stats()["wfst_errors"], 1)

    def test_llm_failure(self):
        self.wfst.normalize.return_value = "3시"
        self.llm.normalize.side_effect = RuntimeError("LLM failed")

        with self.assertRaises(RuntimeError):
            self.model.normalize("3시")

        self.assertEqual(self.model.get_stats()["llm_errors"], 1)

    def test_invalid_llm_output(self):
        self.wfst.normalize.return_value = "3시"
        self.llm.normalize.return_value = ""

        with self.assertRaises(ValueError):
            self.model.normalize("3시")

        self.assertEqual(self.model.get_stats()["llm_errors"], 1)

    def test_stats_copy(self):
        stats = self.model.get_stats()
        stats["total"] = 100

        self.assertEqual(self.model.get_stats()["total"], 0)


if __name__ == "__main__":
    unittest.main()