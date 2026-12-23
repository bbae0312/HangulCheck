import json
import unittest
from unittest.mock import patch, MagicMock

from hangulcheck.normalizers.ollama import OllamaNormalizer
from hangulcheck.normalizers.ollama_fewshot import (
    OllamaFewShotNormalizer,
)


class OllamaTests(unittest.TestCase):

    @patch("hangulcheck.normalizers.ollama.urlopen")
    def test_normalize(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = json.dumps({
            "response": "사과 두 개 주세요"
        }).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = response

        model = OllamaNormalizer()

        self.assertEqual(
            model.normalize("사과 2개 주세요"),
            "사과 두 개 주세요",
        )

        request = mock_urlopen.call_args.args[0]
        payload = json.loads(request.data)

        self.assertEqual(payload["model"], "qwen3:8b")
        self.assertEqual(payload["prompt"], "사과 2개 주세요")
        self.assertFalse(payload["stream"])

    @patch("hangulcheck.normalizers.ollama.urlopen")
    def test_connection_failure(self, mock_urlopen):
        mock_urlopen.side_effect = ConnectionError(
            "Ollama unavailable"
        )

        with self.assertRaises(ConnectionError):
            OllamaNormalizer().normalize("사과 2개")

    @patch.object(OllamaNormalizer, "normalize")
    def test_fewshot_prompt(self, mock_normalize):
        mock_normalize.return_value = "사과 두 개 주세요"

        model = OllamaFewShotNormalizer()
        result = model.normalize("사과 2개 주세요")

        prompt = mock_normalize.call_args.args[0]

        self.assertIn("Examples:", prompt)
        self.assertIn("Input: 사과 2개 주세요", prompt)
        self.assertTrue(prompt.endswith("Output:"))
        self.assertEqual(result, "사과 두 개 주세요")

    def test_model_names(self):
        self.assertEqual(
            OllamaNormalizer().name,
            "ollama:qwen3:8b",
        )

        self.assertEqual(
            OllamaFewShotNormalizer().name,
            "ollama:qwen3:8b:fewshot-v1",
        )


if __name__ == "__main__":
    unittest.main()