class NeMoNormalizer:
    name = "nemo-wfst-ko"

    def __init__(self):
        try:
            from nemo_text_processing.text_normalization.normalize import (
                Normalizer,
            )
        except ImportError as exc:
            raise ImportError(
                "NeMo Text Processing is required. "
                "Use the hangulcheck-wfst environment."
            ) from exc

        self.normalizer = Normalizer(
            input_case="cased",
            lang="ko",
        )

    def normalize(self, text: str) -> str:
        return self.normalizer.normalize(text)