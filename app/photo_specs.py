"""Ground simple photo count and ordered width/height statements in policy text."""
import re
import unicodedata
from decimal import Decimal

NUMBERS = {"한": 1, "두": 2, "세": 3, "네": 4, "다섯": 5}
COUNT = re.compile(r"(?P<count>\d+|한|두|세|네|다섯)\s*장")
UNIT = r"cm|mm|센티미터|밀리미터"
SIZE = re.compile(
    rf"(?:가로\s*)?(?P<w>\d+(?:\.\d+)?)\s*(?P<wu>{UNIT})?\s*"
    rf"(?:[×x*]|곱하기|[, ]+세로)\s*(?:세로\s*)?(?P<h>\d+(?:\.\d+)?)\s*(?P<hu>{UNIT})?"
)
# Only interpret explicit affirmative requirements. Questions, ranges, other
# objects and ambiguous negations fall back to review.
PREFIX = r"(?:(?:재발급용|제출용|제출|필요한|재발급)\s*)?(?:사진\s*)?(?:(?:수량|크기|규격|사이즈)\s*)?(?:은|는|이|가)?\s*"
ENDING = r"\s*(?:(?:이요|이죠|이에요|이예요|예요|입니다|이 필요합니다|필요합니다|필요해요|씩 준비해 주세요|준비해 주세요|으로 준비해 주세요|로 준비해 주세요))?[.!]?"
COUNT_CLAIM = re.compile(PREFIX + COUNT.pattern + ENDING)
SIZE_CLAIM = re.compile(PREFIX + SIZE.pattern + ENDING)
CORRECTION = re.compile(r"[,，]\s*(?:아(?:니요)?[, ]+|정정합니다[., ]+)(?=(?:사진|수량|규격|가로|\d|한\s*장|두\s*장|세\s*장))")


def normalized(text):
    return unicodedata.normalize("NFKC", text).lower().strip()


def value(match):
    if "count" in match.groupdict():
        count = match["count"]
        return int(count) if count.isdigit() else NUMBERS[count]
    units = match["wu"], match["hu"]
    if not any(units):
        return None
    return tuple(Decimal(match[key]) * (1 if unit in ("mm", "밀리미터") else 10)
                 for key, unit in zip(("w", "h"), (units[0] or units[1], units[1] or units[0])))


def verify(text, context, hits):
    said = normalized(text)
    if "사진" not in context + said:
        return None
    for claim_pattern, field in ((COUNT_CLAIM, COUNT), (SIZE_CLAIM, SIZE)):
        match = claim_pattern.fullmatch(said)
        if not match:
            continue
        actual = value(match)
        found = {}
        for hit in hits:
            if hit.get("status") != "current" or hit.get("kind") not in ("body", "form"):
                continue
            for line in hit["text"].splitlines():
                if "사진" not in line or not re.search(r"촬영|상반신|규격|제출", line):
                    continue
                for item in field.finditer(normalized(line)):
                    found[value(item)] = (hit, line)
        if actual is None or len(found) != 1 or None in found:
            return ("unverifiable", "NEEDS_REVIEW", None, "")
        expected, (source, quote) = next(iter(found.items()))
        if actual == expected:
            return ("supported", "OK", source, quote)
        return ("contradicted", "VALUE_MISMATCH", source, quote)
    return None
