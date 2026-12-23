import sys
import unittest

from types import ModuleType
from unittest.mock import Mock, patch

from hangulcheck.normalizers.nemo import NeMoNormalizer


class NeMoTests(unittest.TestCase):

    def setUp(self):
        self.module_name = (
            "nemo_text_processing.text_normalization.normalize"
        )

        self.module = ModuleType(self.module_name)
        self.factory = Mock()
        self.engine = self.factory.return_value
        self.module.Normalizer = self.factory

    def test_initialization(self):
        with patch.dict(
            sys.modules,
            {self.module_name: self.module},
        ):
            normalizer = NeMoNormalizer()

        self.factory.assert_called_once_with(
            input_case="cased",
            lang="ko",
        )

        self.assertEqual(
            normalizer.name, "nemo-wfst-ko"
        )

    def test_normalize(self):
        self.engine.normalize.return_value = "세시"

        with patch.dict(
            sys.modules,
            {self.module_name: self.module},
        ):
            normalizer = NeMoNormalizer()

        result = normalizer.normalize("3시")

        self.assertEqual(result, "세시")
        self.engine.normalize.assert_called_once_with("3시")

    def test_missing_dependency(self):
        with patch.dict(
            sys.modules,
            {self.module_name: None},
        ):
            with self.assertRaisesRegex(
                ImportError,
                "NeMo Text Processing is required",
            ):
                NeMoNormalizer()

    def test_normalization_failure(self):
        self.engine.normalize.side_effect = RuntimeError(
            "Normalization failed"
        )

        with patch.dict(
            sys.modules,
            {self.module_name: self.module},
        ):
            normalizer = NeMoNormalizer()

        with self.assertRaises(RuntimeError):
            normalizer.normalize("3시")


if __name__ == "__main__":
    unittest.main()