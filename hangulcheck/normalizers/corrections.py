"""Context-specific normalization for Korean numeric expressions."""

import re


DIGITS = "공일이삼사오육칠팔구"

ONES = (
    "", "한", "두", "세", "네",
    "다섯", "여섯", "일곱", "여덟", "아홉",
)

TENS = (
    "", "열", "스물", "서른", "마흔",
    "쉰", "예순", "일흔", "여든", "아흔",
)

UNITS = {
    "kg": "킬로그램",
    "km": "킬로미터",
    "cm": "센티미터",
    "mm": "밀리미터",
    "ml": "밀리리터",
    "m": "미터",
    "%": "퍼센트",
}


def native_number(number: int) -> str:
    if not 1 <= number <= 99:
        raise ValueError("Unsupported native number")

    if number == 20:
        return "스무"

    tens, ones = divmod(number, 10)
    return TENS[tens] + ONES[ones]


def read_digits(text: str) -> str:
    return "".join(DIGITS[int(d)] for d in text)


def normalize_phones(text: str) -> str:
    pattern = (
        r"(?<![0-9-])"
        r"(0[0-9]{1,2})-([0-9]{3,4})-([0-9]{4})"
        r"(?![0-9-])"
    )

    return re.sub(
        pattern,
        lambda m: " ".join(
            read_digits(group) for group in m.groups()
        ),
        text,
    )


def normalize_identifiers(text: str) -> str:
    pattern = (
        r"((?:인증번호|접수번호|주문번호|비밀번호)"
        r"(?:는|가)?\s*)"
        r"([0-9]+)(?![0-9])"
    )

    text = re.sub(
        pattern,
        lambda m: m[1] + read_digits(m[2]),
        text,
    )

    return re.sub(
        r"(코드\s+)(0[0-9]+)(?![0-9])",
        lambda m: m[1] + read_digits(m[2]),
        text,
    )


def normalize_counters(text: str) -> str:
    pattern = (
        r"(?<![0-9.,+-])([0-9]+)\s*"
        r"(박스|개|명|대|권|잔|병|살|마리)"
    )

    def replace(match):
        number = int(match[1])

        if not 1 <= number <= 99:
            return match[0]

        remaining = text[match.end():]

        if match[2] == "대" and remaining.lstrip().startswith(
            ("대통령", "국회", "회장")
        ):
            return match[0]

        return native_number(number) + " " + match[2]

    return re.sub(pattern, replace, text)


def normalize_hours(text: str) -> str:
    def replace(match):
        hour = int(match[1])

        if not 1 <= hour <= 12:
            return match[0]

        return native_number(hour) + " 시"

    return re.sub(
        r"(?<![0-9.])([0-9]+)\s*시(?!간|대)",
        replace,
        text,
    )


def normalize_months(text: str) -> str:
    text = re.sub(r"(?<![0-9])6\s*월", "유월", text)
    return re.sub(r"(?<![0-9])10\s*월", "시월", text)


def normalize_units(text: str) -> str:
    pattern = (
        r"([0-9])\s*(kg|km|cm|mm|ml|m|%)"
        r"(?![a-zA-Z0-9])"
    )

    return re.sub(
        pattern,
        lambda m: m[1] + " " + UNITS[m[2]],
        text,
    )


def apply_corrections(text: str) -> str:
    text = normalize_phones(text)
    text = normalize_identifiers(text)
    text = normalize_hours(text)
    text = normalize_months(text)
    text = normalize_counters(text)
    text = normalize_units(text)

    return text