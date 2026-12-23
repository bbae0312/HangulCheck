"""WFST-first normalization with LLM fallback."""

import re

from .nemo import NeMoNormalizer
from .ollama_fewshot import OllamaFewShotNormalizer


class HybridNormalizer:
    name = "hybrid-v1"

    def __init__(self, wfst=None, llm=None):
        self.wfst = wfst if wfst is not None else NeMoNormalizer()
        self.llm = llm if llm is not None else OllamaFewShotNormalizer()

        self.stats = {
            "total": 0,
            "passthrough": 0,
            "wfst": 0,
            "llm": 0,
            "wfst_errors": 0,
            "llm_errors": 0,
        }

    @staticmethod
    def needs_normalization(text: str) -> bool:
        return bool(re.search(r"\d", text))

    @staticmethod
    def valid_output(output) -> bool:
        return isinstance(output, str) and bool(output.strip())

    def normalize(self, text: str) -> str:
        self.stats["total"] += 1

        if not self.needs_normalization(text):
            self.stats["passthrough"] += 1
            return text

        try:
            output = self.wfst.normalize(text)

            if not self.valid_output(output):
                raise ValueError("Invalid WFST output")

            if not self.needs_normalization(output):
                self.stats["wfst"] += 1
                return output

        except Exception:
            self.stats["wfst_errors"] += 1

        self.stats["llm"] += 1

        try:
            output = self.llm.normalize(text)

            if not self.valid_output(output):
                raise ValueError("Invalid LLM output")

            return output

        except Exception:
            self.stats["llm_errors"] += 1
            raise

    def get_stats(self):
        return dict(self.stats)