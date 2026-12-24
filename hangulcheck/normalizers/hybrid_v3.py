"""Hybrid normalization with numeric semantic validation."""

from .hybrid_v2 import HybridV2Normalizer
from .corrections import apply_corrections
from ..semantic.types import Status
from ..semantic.validator import validate


class HybridV3Normalizer(HybridV2Normalizer):
    name = "hybrid-v3"

    def __init__(self, wfst=None, llm=None):
        super().__init__(wfst=wfst, llm=llm)

        self.stats.update({
            "semantic_pass": 0,
            "semantic_fail": 0,
            "semantic_unknown": 0,
            "semantic_fallback": 0,
            "rejected": 0,
        })

    def accepts(self, source, output):
        if not self.valid_output(output):
            return False

        if self.needs_normalization(output):
            return False

        result = validate(source, output)

        self.stats[
            "semantic_" + result.status.value
        ] += 1

        return result.status != Status.FAIL

    def normalize(self, text: str) -> str:
        self.stats["total"] += 1

        corrected = apply_corrections(text)

        if corrected != text:
            self.stats["corrected"] += 1

        if not self.needs_normalization(text):
            self.stats["passthrough"] += 1
            return text

        if self.accepts(text, corrected):
            self.stats["correction_only"] += 1
            return corrected

        try:
            output = self.wfst.normalize(corrected)

            if self.accepts(text, output):
                self.stats["wfst"] += 1
                return output

            self.stats["semantic_fallback"] += 1

        except Exception:
            self.stats["wfst_errors"] += 1

        self.stats["llm"] += 1

        try:
            output = self.llm.normalize(corrected)

            if self.accepts(text, output):
                return output

        except Exception:
            self.stats["llm_errors"] += 1

        self.stats["rejected"] += 1
        return text
