from .ollama import OllamaNormalizer


FEW_SHOT_PROMPT = """
You are a Korean text normalization engine.

Rules:
1. Convert written numbers and units into spoken Korean.
2. Use native Korean numbers for hours and counters.
3. Use Sino-Korean numbers for minutes, dates and money.
4. Preserve every word outside the normalization span.
5. Preserve the original punctuation.
6. Do not paraphrase or correct grammar.
7. If no normalization is needed, return the input unchanged.
8. Return only the normalized sentence.

Examples:

Input: 약속은 오후 4시입니다
Output: 약속은 오후 네 시입니다

Input: 운동은 25분 정도 했어
Output: 운동은 이십오 분 정도 했어

Input: 귤 3개만 가져와
Output: 귤 세 개만 가져와

Input: 작년 6월에 입사했어요
Output: 작년 유월에 입사했어요

Input: 입장료는 8000원입니다
Output: 입장료는 팔천 원입니다

Input: 인증번호 003을 입력하세요
Output: 인증번호 공공삼을 입력하세요

Input: 거리는 2.5km입니다
Output: 거리는 이 점 오 킬로미터입니다

Input: 확인하고 다시 연락할게요
Output: 확인하고 다시 연락할게요
""".strip()


class OllamaFewShotNormalizer(OllamaNormalizer):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = f"ollama:{self.model}:fewshot-v1"

    def normalize(self, text: str) -> str:
        prompt = (
            f"{FEW_SHOT_PROMPT}\n\n"
            f"Input: {text}\n"
            "Output:"
        )

        return super().normalize(prompt)