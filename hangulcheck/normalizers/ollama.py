import json
from urllib.request import Request, urlopen


SYSTEM_PROMPT = """
Normalize Korean text for spoken language.
Convert numbers, dates, times, currency, and units
into natural Korean readings.

Use native Korean numbers or Sino-Korean numbers
according to context.

Preserve the original meaning and wording.
Do not translate, paraphrase, or explain.
Return only the normalized sentence.
""".strip()


class OllamaNormalizer:
    def __init__(self, model="qwen3:8b",
                 url="http://localhost:11434", timeout=120):
        self.model = model
        self.name = f"ollama:{model}"
        self.url = url.rstrip("/")
        self.timeout = timeout

    def normalize(self, text: str) -> str:
        payload = {
            "model": self.model,
            "system": SYSTEM_PROMPT,
            "prompt": text,
            "stream": False,
            "think": False,
            "options": {
                "temperature": 0,
                "seed": 42,
                "num_predict": 256,
            },
        }

        request = Request(
            f"{self.url}/api/generate",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with urlopen(request, timeout=self.timeout) as response:
            result = json.load(response)

        return result["response"].strip()