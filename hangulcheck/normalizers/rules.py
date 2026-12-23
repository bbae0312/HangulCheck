import re

DIGITS = "공일이삼사오육칠팔구"

NATIVE = {
    1: "한", 2: "두", 3: "세", 4: "네",
    5: "다섯", 6: "여섯", 7: "일곱",
    8: "여덟", 9: "아홉", 10: "열",
    11: "열한", 12: "열두", 20: "스무",
}


def sino_number(number):
    if not 0 <= number <= 99:
        raise ValueError("Unsupported number")

    if number == 0:
        return "영"

    tens, ones = divmod(number, 10)
    result = ""

    if tens:
        result += (DIGITS[tens] if tens > 1 else "") + "십"

    if ones:
        result += DIGITS[ones]

    return result


class RuleBasedNormalizer:
    name = "rules-v1"

    def normalize(self, text: str) -> str:
        text = re.sub(
            r"([0-9]+)\s*시(?:\s*([0-9]+)\s*분)?",
            self._time,
            text,
        )

        text = re.sub(
            r"([0-9]+)\s*월",
            self._month,
            text,
        )

        text = re.sub(
            r"([0-9]+)\s*개",
            self._count,
            text,
        )

        text = re.sub(
            r"(코드\s+)([0-9]+)",
            lambda m: m[1] + "".join(
                DIGITS[int(d)] for d in m[2]
            ),
            text,
        )

        return text

    def _time(self, match):
        hour = int(match[1])
        minute = int(match[2]) if match[2] else None

        if not 1 <= hour <= 12:
            return match[0]

        if minute is not None and not 0 <= minute <= 59:
            return match[0]

        result = NATIVE[hour] + " 시"

        if minute is not None:
            result += " " + sino_number(minute) + " 분"

        return result

    def _month(self, match):
        month = int(match[1])

        if not 1 <= month <= 12:
            return match[0]

        special = {6: "유", 10: "시"}
        return special.get(month, sino_number(month)) + "월"

    def _count(self, match):
        number = int(match[1])

        if number not in NATIVE:
            return match[0]

        return NATIVE[number] + " 개"
