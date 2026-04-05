from src.parser.parse_phone import parse_phone_number


# --- English digit input ---


class TestEnglishDigits:
    def test_single_digits(self):
        result = parse_phone_number("nine eight seven six five four three two one zero")
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True
        assert result["language"] == "en"

    def test_double_digit_pairs(self):
        result = parse_phone_number("98 76 54 32 10")
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True

    def test_triple_digit_groups(self):
        result = parse_phone_number("987 654 321 0")
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True

    def test_large_chunks(self):
        result = parse_phone_number("98765 43210")
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True

    def test_full_number_at_once(self):
        result = parse_phone_number("9876543210")
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True

    def test_oh_as_zero(self):
        result = parse_phone_number("nine oh eight seven six five four three two one")
        assert result["parsed"] == "9087654321"
        assert result["valid"] is True

    def test_double_seven(self):
        result = parse_phone_number(
            "nine eight seven six five four three double one zero"
        )
        assert result["parsed"] == "9876543110"
        assert result["valid"] is True

    def test_triple_nine(self):
        result = parse_phone_number("triple nine eight seven six five four three two")
        assert result["parsed"] == "9998765432"
        assert result["valid"] is True

    def test_double_zero(self):
        result = parse_phone_number(
            "nine eight seven six five four double zero three one"
        )
        assert result["parsed"] == "9876540031"
        assert result["valid"] is True

    def test_double_with_numeric(self):
        result = parse_phone_number(
            "nine eight seven six five four three double 1 zero"
        )
        assert result["parsed"] == "9876543110"
        assert result["valid"] is True

    def test_triple_with_numeric(self):
        result = parse_phone_number("triple 9 eight seven six five four three two")
        assert result["parsed"] == "9998765432"
        assert result["valid"] is True


# --- Hindi digit input (Devanagari) ---


class TestHindiDevanagari:
    def test_hindi_digits(self):
        result = parse_phone_number("नौ आठ सात छह पांच चार तीन दो एक शून्य")
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True
        assert result["language"] == "hi"

    def test_hindi_shunya(self):
        result = parse_phone_number("नौ आठ सात छह पांच चार तीन दो एक शून्य")
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True

    def test_hindi_sifar(self):
        result = parse_phone_number("नौ आठ सात छह पांच चार तीन दो एक सिफर")
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True


# --- Hindi digit input (Romanized / Hinglish) ---


class TestHindiRomanized:
    def test_hinglish_digits(self):
        result = parse_phone_number("nau aath saat chhe paanch chaar teen do ek shunya")
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True
        assert result["language"] == "hi"

    def test_hinglish_sifar(self):
        result = parse_phone_number("nau aath saat chhe paanch chaar teen do ek sifar")
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True

    def test_hinglish_variants(self):
        result = parse_phone_number("nau aath sat chaar paanch che teen do ek shunya")
        assert result["parsed"] == "9874563210"
        assert result["valid"] is True


# --- Mixed Hinglish input ---


class TestMixedHinglish:
    def test_mixed_english_hindi_romanized(self):
        result = parse_phone_number("nine aath saat 6 5 chaar 3 2 1 zero")
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True
        assert result["language"] == "mixed"

    def test_mixed_with_digits_and_words(self):
        result = parse_phone_number("98 seven six 5 four 3 2 1 0")
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True

    def test_mixed_devanagari_and_english(self):
        result = parse_phone_number("nine eight सात six five four three two one zero")
        assert result["parsed"] == "9876543210"
        assert result["language"] == "mixed"


# --- Self-correction detection ---


class TestSelfCorrection:
    def test_sorry_keyword(self):
        result = parse_phone_number("nine eight seven sorry nine eight six seven")
        assert result["correction_detected"] is True

    def test_wait_keyword(self):
        result = parse_phone_number("nine eight seven wait nine eight six")
        assert result["correction_detected"] is True

    def test_nahi_keyword(self):
        result = parse_phone_number("nine eight seven nahi nine eight six")
        assert result["correction_detected"] is True

    def test_galat_keyword(self):
        result = parse_phone_number("nine eight seven galat nine eight six")
        assert result["correction_detected"] is True

    def test_let_me_keyword(self):
        result = parse_phone_number("nine eight seven let me start over")
        assert result["correction_detected"] is True

    def test_start_over_keyword(self):
        result = parse_phone_number("nine eight seven start over nine eight six")
        assert result["correction_detected"] is True

    def test_no_correction(self):
        result = parse_phone_number("nine eight seven six five four three two one zero")
        assert result["correction_detected"] is False


# --- Validation edge cases ---


class TestValidation:
    def test_too_few_digits(self):
        result = parse_phone_number("nine eight seven six five four three two")
        assert result["parsed"] == "98765432"
        assert result["valid"] is False

    def test_too_many_digits(self):
        result = parse_phone_number(
            "nine eight seven six five four three two one zero one"
        )
        assert result["parsed"] == "98765432101"
        assert result["valid"] is False

    def test_starts_with_zero(self):
        result = parse_phone_number("zero nine eight seven six five four three two one")
        assert result["parsed"] == "0987654321"
        assert result["valid"] is False

    def test_starts_with_five(self):
        result = parse_phone_number("five nine eight seven six five four three two one")
        assert result["parsed"] == "5987654321"
        assert result["valid"] is False

    def test_starts_with_six_valid(self):
        result = parse_phone_number("six nine eight seven six five four three two one")
        assert result["parsed"] == "6987654321"
        assert result["valid"] is True

    def test_starts_with_nine_valid(self):
        result = parse_phone_number("nine nine eight seven six five four three two one")
        assert result["parsed"] == "9987654321"
        assert result["valid"] is True

    def test_empty_input(self):
        result = parse_phone_number("")
        assert result["parsed"] == ""
        assert result["valid"] is False

    def test_whitespace_only(self):
        result = parse_phone_number("   ")
        assert result["parsed"] == ""
        assert result["valid"] is False

    def test_gibberish(self):
        result = parse_phone_number("hello world how are you")
        assert result["parsed"] == ""
        assert result["valid"] is False

    def test_comma_separated(self):
        result = parse_phone_number("98, 76, 54, 32, 10")
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True

    def test_dot_separated(self):
        result = parse_phone_number("98.76.54.32.10")
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True


class TestGroupedNumberWords:
    def test_english_tens_phrase(self):
        result = parse_phone_number(
            "seventy ninety eight sixty five forty three two ten"
        )
        assert result["parsed"] == "70986543210"
        assert result["valid"] is False

    def test_english_phone_with_tens_pairs(self):
        result = parse_phone_number(
            "ninety eight seventy six fifty four thirty two ten"
        )
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True

    def test_english_stt_variant_nighty(self):
        result = parse_phone_number(
            "nighty eight seventy six fifty four thirty two ten"
        )
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True

    def test_hindi_romanized_pachaas(self):
        result = parse_phone_number(
            "nau aath sattar chhe pachaas chaalis tees bees das"
        )
        assert result["parsed"] == "98765040302010"
        assert result["valid"] is False
        assert result["language"] == "hi"

    def test_hindi_romanized_phone_pairs(self):
        result = parse_phone_number("nabbe aath sattar chhe pachaas chaar tees do das")
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True
        assert result["language"] == "hi"

    def test_hinglish_grouped_pairs(self):
        result = parse_phone_number(
            "ninety eight sattar six pachaas four thirty do ten"
        )
        assert result["parsed"] == "9876543210"
        assert result["valid"] is True
        assert result["language"] == "mixed"
