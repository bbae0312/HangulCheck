from typing import Protocol


class Normalizer(Protocol):
    name: str

    def normalize(self, text: str) -> str:
        ...
