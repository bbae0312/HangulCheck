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
    "g": "그램",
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
        r"([0-9])\s*(kg|km|cm|mm|ml|g|m|%)"
        r"(?![a-zA-Z0-9])"
    )

    return re.sub(
        pattern,
        lambda m: m[1] + " " + UNITS[m[2]],
        text,
    )



def normalize_durations(text: str) -> str:
    def replace(match):
        number = int(match.group(1))
        if not 1 <= number <= 99:
            return match.group(0)
        return native_number(number) + " 시간"

    return re.sub(
        r"(?<![0-9.,+\-])([0-9]+)\s*시간",
        replace,
        text,
    )



def sino_integer(number: int) -> str:
    if not 0 <= number < 10**16:
        raise ValueError("Unsupported integer")

    if number == 0:
        return "영"

    digits = "영일이삼사오육칠팔구"
    small_units = ("", "십", "백", "천")
    large_units = ("", "만", "억", "조")

    def read_group(value):
        parts = []

        for position in range(3, -1, -1):
            digit = value // (10**position) % 10

            if digit == 0:
                continue

            if digit != 1 or position == 0:
                parts.append(digits[digit])

            parts.append(small_units[position])

        return "".join(parts)

    groups = []
    index = 0

    while number:
        number, group = divmod(number, 10000)

        if group:
            groups.append(
                read_group(group) + large_units[index]
            )

        index += 1

    return " ".join(reversed(groups))


def normalize_large_money(text: str) -> str:
    def replace(match):
        number = int(match.group(1))

        if not 100000000 <= number < 10**16:
            return match.group(0)

        return sino_integer(number) + " 원"

    return re.sub(
        r"(?<![0-9.,+\-])([0-9]+)\s*원",
        replace,
        text,
    )


def normalize_repetitions(text: str) -> str:
    def replace(match):
        number = int(match.group(1))

        if not 1 <= number <= 99:
            return match.group(0)

        return native_number(number) + " 번"

    return re.sub(
        r"(?<![0-9.,+\-])([0-9]+)\s*번"
        r"(?=\s*(?:갈아타|두드리|두드렸|반복|시도|방문|실행|확인|읽|눌렀|누르))",
        replace,
        text,
    )


def apply_corrections(text: str) -> str:
    text = normalize_phones(text)
    text = normalize_identifiers(text)
    text = normalize_large_money(text)
    text = normalize_repetitions(text)
    text = normalize_durations(text)
    text = normalize_hours(text)
    text = normalize_months(text)
    text = normalize_counters(text)
    text = normalize_units(text)

    return text