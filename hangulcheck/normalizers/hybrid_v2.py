"""Hybrid normalization with context-aware preprocessing."""

from .hybrid import HybridNormalizer
from .corrections import apply_corrections


class HybridV2Normalizer(HybridNormalizer):
    name = "hybrid-v2"

    def __init__(self, wfst=None, llm=None):
        super().__init__(wfst=wfst, llm=llm)

        self.stats.update({
            "corrected": 0,
            "correction_only": 0,
        })

    def normalize(self, text: str) -> str:
        corrected = apply_corrections(text)

        if corrected != text:
            self.stats["corrected"] += 1

        if not self.needs_normalization(corrected):
            self.stats["total"] += 1

            if corrected != text:
                self.stats["correction_only"] += 1
            else:
                self.stats["passthrough"] += 1

            return corrected

        return super().normalize(corrected)