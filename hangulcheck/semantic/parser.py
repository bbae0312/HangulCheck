"""Parse supported Korean integer expressions."""

import re

from .types import SemanticToken

DIGITS = dict(zip("영일이삼사오육칠팔구", range(10)))
DIGITS["공"] = 0

SMALL_UNITS = {"십": 10, "백": 100, "천": 1000}

NATIVE_ONES = {
    "한": 1, "하나": 1,
    "두": 2, "둘": 2,
    "세": 3, "셋": 3,
    "네": 4, "넷": 4,
    "다섯": 5, "여섯": 6,
    "일곱": 7, "여덟": 8, "아홉": 9,
}

NATIVE_TENS = {
    "열": 10, "스물": 20, "스무": 20,
    "서른": 30, "마흔": 40, "쉰": 50,
    "예순": 60, "일흔": 70,
    "여든": 80, "아흔": 90,
}

SINO_PATTERN = re.compile(
    r"(?:(?:[일이삼사오육칠팔구]?천)?"
    r"(?:[일이삼사오육칠팔구]?백)?"
    r"(?:[일이삼사오육칠팔구]?십)?"
    r"[일이삼사오육칠팔구]?)"
)


# Bound both the number of digits and the number of four-digit scale groups.
# Keep grouping strict so an invalid comma cannot silently change a value.
ARABIC = r"(?:[0-9]{1,3}(?:,[0-9]{3}){1,5}|[0-9]{1,18})"
COEFFICIENT = r"(?:[0-9],[0-9]{3}|[0-9]{1,4})"
SCALED = rf"(?:{COEFFICIENT}[조억만][ \t]*){{1,3}}(?:{COEFFICIENT})?"


def _parse_small_integer(text: str) -> int | None:
    text = text.strip()

    if not text:
        return None

    if re.fullmatch(ARABIC, text):
        return int(text.replace(",", ""))

    if text in DIGITS:
        return DIGITS[text]

    if text in NATIVE_ONES:
        return NATIVE_ONES[text]

    for word, value in NATIVE_TENS.items():
        if text == word:
            return value

        if word != "스무" and text.startswith(word):
            rest = text[len(word):]
            if rest in NATIVE_ONES:
                return value + NATIVE_ONES[rest]

    if not SINO_PATTERN.fullmatch(text):
        return None

    total = 0
    pending = None

    for char in text:
        if char in DIGITS:
            pending = DIGITS[char]
        else:
            total += (
                pending if pending is not None else 1
            ) * SMALL_UNITS[char]
            pending = None

    return total + (pending or 0)



LARGE_UNITS = {
    "만": 10_000,
    "억": 100_000_000,
    "조": 1_000_000_000_000,
}


def parse_integer(text: str) -> int | None:
    text = text.strip()

    if not any(unit in text for unit in LARGE_UNITS):
        return _parse_small_integer(text)

    numeric = text[0].isascii() and text[0].isdigit()
    if numeric and not re.fullmatch(SCALED, text):
        return None
    text = re.sub(r"\s+", "", text)

    total = 0
    previous_unit = float("inf")
    start = 0

    for index, char in enumerate(text):
        if char not in LARGE_UNITS:
            continue

        unit = LARGE_UNITS[char]

        if unit >= previous_unit:
            return None

        group = text[start:index]

        if not group and start != 0:
            return None

        if group and not numeric and not SINO_PATTERN.fullmatch(group):
            return None

        value = _parse_small_integer(group) if group else 1

        if value is None or not 1 <= value <= 9999:
            return None

        total += value * unit
        previous_unit = unit
        start = index + 1

    remainder = text[start:]

    if remainder:
        if not numeric and not SINO_PATTERN.fullmatch(remainder):
            return None

        value = _parse_small_integer(remainder)

        if value is None:
            return None

        total += value

    return total


UNIT_ALIASES = {
    "원": "KRW",
    "개": "개",
    "명": "명",
    "대": "대",
    "권": "권",
    "잔": "잔",
    "병": "병",
    "살": "살",
    "마리": "마리",
    "박스": "박스",
    "kg": "kg",
    "킬로그램": "kg",
    "g": "g",
    "그램": "g",
    "km": "km",
    "킬로미터": "km",
    "m": "m",
    "미터": "m",
    "cm": "cm",
    "센티미터": "cm",
    "mm": "mm",
    "밀리미터": "mm",
    "ml": "ml",
    "밀리리터": "ml",
    "%": "%",
    "퍼센트": "%",
}

UNIT_PATTERN = "|".join(
    re.escape(unit)
    for unit in sorted(
        UNIT_ALIASES, key=len, reverse=True
    )
)

NUMBER_CHARS = "".join(sorted(set(
    "".join(DIGITS)
    + "".join(SMALL_UNITS)
    + "".join(NATIVE_ONES)
    + "".join(NATIVE_TENS)
    + "만억조"
)))

TOKEN_PATTERN = re.compile(
    rf"(?<![\w.,+\-])"
    rf"({SCALED}|{ARABIC}|"
    rf"(?:[일이삼사오육칠팔구십백천]*[만억조][ \t]*)+"
    rf"[일이삼사오육칠팔구십백천]*|"
    rf"[{NUMBER_CHARS}]+)"
    rf"\s*({UNIT_PATTERN})"
    rf"(?![a-zA-Z0-9])"
)


def extract_tokens(text: str) -> list[SemanticToken]:
    tokens = []

    for match in TOKEN_PATTERN.finditer(text):
        number, unit = match.groups()
        value = parse_integer(number)

        if value is None:
            continue

        if unit == "대" and text[
            match.end():
        ].lstrip().startswith(
            ("대통령", "국회", "회장")
        ):
            continue

        tokens.append(
            SemanticToken(
                value=value,
                unit=UNIT_ALIASES[unit],
            )
        )

    return tokens
