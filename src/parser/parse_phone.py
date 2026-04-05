"""
Deterministic phone number parser for spoken transcripts.

Handles English, Hindi, and Hinglish digit words, double/triple patterns,
and validates against Indian mobile format (10 digits, starts with 6-9).
"""

import re

from .digit_maps import (
    ALL_DIGIT_WORDS,
    ALL_NUMBER_WORDS,
    ENGLISH_DIGITS,
    ENGLISH_NUMBER_WORDS,
    HINDI_ROMANIZED,
    MULTIPLIERS,
    NUMBER_WORD_VALUES,
)

CORRECTION_KEYWORDS = {
    "sorry",
    "wait",
    "no no",
    "nahi",
    "galat",
    "wrong",
    "change",
    "let me",
    "start over",
    "restart",
    "repeat",
    "again",
}

HINDI_ROMANIZED_WORDS = set(HINDI_ROMANIZED.keys())
UNIT_WORDS = {word for word, value in NUMBER_WORD_VALUES.items() if 0 <= value <= 9}
TENS_WORDS = {
    word
    for word, value in NUMBER_WORD_VALUES.items()
    if 20 <= value <= 90 and value % 10 == 0
}


def parse_phone_number(transcript: str) -> dict:
    if not transcript or not transcript.strip():
        return {
            "parsed": "",
            "language": "en",
            "valid": False,
            "correction_detected": False,
        }

    raw = transcript.strip().lower()

    correction_detected = any(kw in raw for kw in CORRECTION_KEYWORDS)

    has_devanagari = bool(re.search(r"[\u0900-\u097F]", raw))
    words = set(_tokenize(raw))
    has_hindi_romanized = bool(words & HINDI_ROMANIZED_WORDS)
    has_english_number_words = bool(words & ENGLISH_NUMBER_WORDS)
    has_non_english_number_words = bool(
        (words & ALL_NUMBER_WORDS) - ENGLISH_NUMBER_WORDS
    )

    if has_devanagari:
        has_ascii_words = any(w.isascii() and w.isalpha() for w in words)
        language = "mixed" if has_ascii_words else "hi"
    elif has_hindi_romanized or has_non_english_number_words:
        language = "mixed" if has_english_number_words else "hi"
    else:
        language = "en"

    raw = _expand_multipliers(raw)

    parsed = _extract_spoken_digits(raw)

    valid = _is_valid_indian_mobile(parsed)

    return {
        "parsed": parsed,
        "language": language,
        "valid": valid,
        "correction_detected": correction_detected,
    }


def _expand_multipliers(text: str) -> str:
    for word, count in MULTIPLIERS.items():
        pattern = rf"\b{word}\s+(\S+)"
        matches = list(re.finditer(pattern, text))
        for match in reversed(matches):
            target = match.group(1).lower()
            if target in ALL_NUMBER_WORDS or target.isdigit():
                if target.isdigit():
                    replacement = target * count
                else:
                    replacement = f"{target} " * count
                text = text[: match.start()] + replacement.strip() + text[match.end() :]
    return text


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z\u0900-\u097F0-9]+", text.lower())


def _extract_spoken_digits(text: str) -> str:
    tokens = _tokenize(text)
    chunks: list[str] = []
    i = 0

    while i < len(tokens):
        token = tokens[i]

        if token.isdigit():
            chunks.append(token)
            i += 1
            continue

        if token in ALL_DIGIT_WORDS:
            chunks.append(ALL_DIGIT_WORDS[token])
            i += 1
            continue

        if token in NUMBER_WORD_VALUES:
            value = NUMBER_WORD_VALUES[token]
            if (
                token in TENS_WORDS
                and i + 1 < len(tokens)
                and tokens[i + 1] in UNIT_WORDS
            ):
                chunks.append(str(value + NUMBER_WORD_VALUES[tokens[i + 1]]))
                i += 2
                continue

            chunks.append(str(value))
            i += 1
            continue

        i += 1

    return "".join(chunks)


def _is_valid_indian_mobile(number: str) -> bool:
    """Validate that the number is exactly 10 digits starting with 6-9."""
    return bool(re.fullmatch(r"[6-9]\d{9}", number))
