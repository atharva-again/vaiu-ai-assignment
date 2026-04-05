ENGLISH_DIGITS: dict[str, str] = {
    "zero": "0",
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9",
    "oh": "0",
}

ENGLISH_TEENS: dict[str, int] = {
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
    "thirteen": 13,
    "fourteen": 14,
    "fifteen": 15,
    "sixteen": 16,
    "seventeen": 17,
    "eighteen": 18,
    "nineteen": 19,
}

ENGLISH_TENS: dict[str, int] = {
    "twenty": 20,
    "thirty": 30,
    "forty": 40,
    "fourty": 40,
    "fifty": 50,
    "sixty": 60,
    "seventy": 70,
    "eighty": 80,
    "eightty": 80,
    "ninety": 90,
    "ninty": 90,
    "nighty": 90,
}

# Hindi digit words — Devanagari script
HINDI_DEVANAGARI: dict[str, str] = {
    "शून्य": "0",
    "सिफर": "0",
    "एक": "1",
    "दो": "2",
    "तीन": "3",
    "चार": "4",
    "पांच": "5",
    "पाँच": "5",
    "छह": "6",
    "छः": "6",
    "सात": "7",
    "आठ": "8",
    "नौ": "9",
}

HINDI_ROMANIZED: dict[str, str] = {
    "shunya": "0",
    "sifar": "0",
    "seefar": "0",
    "siffar": "0",
    "ek": "1",
    "do": "2",
    "teen": "3",
    "tin": "3",
    "chaar": "4",
    "char": "4",
    "paanch": "5",
    "panch": "5",
    "chhe": "6",
    "che": "6",
    "saat": "7",
    "sat": "7",
    "aath": "8",
    "ath": "8",
    "nau": "9",
    "naa": "9",
}

HINDI_ROMANIZED_TENS: dict[str, int] = {
    "das": 10,
    "gyaarah": 11,
    "gyarah": 11,
    "baarah": 12,
    "barah": 12,
    "terah": 13,
    "chaudah": 14,
    "pandrah": 15,
    "solah": 16,
    "satrah": 17,
    "atharah": 18,
    "unnees": 19,
    "bees": 20,
    "beess": 20,
    "tees": 30,
    "chalis": 40,
    "chaalis": 40,
    "chalees": 40,
    "chaalees": 40,
    "pachaas": 50,
    "pachas": 50,
    "panchas": 50,
    "pachass": 50,
    "saath": 60,
    "sath": 60,
    "sattar": 70,
    "satar": 70,
    "assi": 80,
    "assee": 80,
    "ashi": 80,
    "nabbe": 90,
    "nabbi": 90,
    "nabbey": 90,
}

HINDI_DEVANAGARI_TENS: dict[str, int] = {
    "दस": 10,
    "ग्यारह": 11,
    "बारह": 12,
    "तेरह": 13,
    "चौदह": 14,
    "पंद्रह": 15,
    "सोलह": 16,
    "सत्रह": 17,
    "अठारह": 18,
    "उन्नीस": 19,
    "बीस": 20,
    "तीस": 30,
    "चालीस": 40,
    "पचास": 50,
    "साठ": 60,
    "सत्तर": 70,
    "अस्सी": 80,
    "नब्बे": 90,
}

ALL_DIGIT_WORDS: dict[str, str] = {
    **ENGLISH_DIGITS,
    **HINDI_DEVANAGARI,
    **HINDI_ROMANIZED,
}

NUMBER_WORD_VALUES: dict[str, int] = {
    **{word: int(digit) for word, digit in ENGLISH_DIGITS.items()},
    **{word: int(digit) for word, digit in HINDI_DEVANAGARI.items()},
    **{word: int(digit) for word, digit in HINDI_ROMANIZED.items()},
    **ENGLISH_TEENS,
    **ENGLISH_TENS,
    **HINDI_ROMANIZED_TENS,
    **HINDI_DEVANAGARI_TENS,
}

ENGLISH_NUMBER_WORDS: set[str] = (
    set(ENGLISH_DIGITS) | set(ENGLISH_TEENS) | set(ENGLISH_TENS)
)

ALL_NUMBER_WORDS: set[str] = set(NUMBER_WORD_VALUES.keys())

MULTIPLIERS: dict[str, int] = {
    "double": 2,
    "dobble": 2,
    "triple": 3,
    "tripple": 3,
}
