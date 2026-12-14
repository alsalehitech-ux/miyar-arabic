import pytest

from miyar import (
    normalize_arabic,
    normalize_whitespace,
    to_eastern_arabic_digits,
    to_western_digits,
    validate_text,
)


def test_default_normalization_preserves_letter_choices():
    assert normalize_arabic("أإآىة") == "أإآىة"


def test_optional_alef_normalization():
    assert normalize_arabic("أإآٱ", normalize_alef=True) == "اااا"


def test_remove_diacritics_and_tatweel():
    assert normalize_arabic("مُـحَمَّد", remove_diacritics=True, remove_tatweel=True) == "محمد"


def test_optional_yaa_and_taa_marbuta():
    assert normalize_arabic("على مدرسة", normalize_yaa=True, normalize_taa_marbuta=True) == "علي مدرسه"


def test_whitespace():
    assert normalize_whitespace("  مرحبا\n\tبكم  ") == "مرحبا بكم"


def test_digit_conversion_both_arabic_sets():
    assert to_western_digits("١٢٣ ۴۵۶") == "123 456"
    assert to_eastern_arabic_digits("Order 204") == "Order ٢٠٤"

def test_digit_conversion_uses_arabic_indic_output_set_only():
    assert to_western_digits("٠١٢٣٤٥٦٧٨٩ ۰۱۲۳۴۵۶۷۸۹") == "0123456789 0123456789"
    assert to_eastern_arabic_digits("0123456789") == "٠١٢٣٤٥٦٧٨٩"


def test_validation_success():
    assert validate_text("مرحبا", required=True, min_length=2, max_length=10).is_valid


def test_validation_reports_constraints():
    assert validate_text("x", min_length=2).errors == ("min_length",)
    assert validate_text("abcdef", max_length=3).errors == ("max_length",)
    assert validate_text("abc!", allowed_characters="abc").errors == ("disallowed_character",)


def test_empty_optional_value_is_valid():
    assert validate_text("   ").is_valid
    assert validate_text(None).is_valid
    assert validate_text("", required=True).errors == ("required",)


@pytest.mark.parametrize("function", [
    normalize_whitespace,
    to_western_digits,
    to_eastern_arabic_digits,
    normalize_arabic,
])
def test_string_functions_reject_non_strings(function):
    with pytest.raises(TypeError):
        function(None)


@pytest.mark.parametrize(
    "option",
    [
        "normalize_alef",
        "normalize_yaa",
        "normalize_taa_marbuta",
        "remove_diacritics",
        "remove_tatweel",
        "normalize_spaces",
    ],
)
def test_normalization_rejects_non_boolean_options(option):
    with pytest.raises(TypeError):
        normalize_arabic("مرحبا", **{option: 1})


def test_validation_rejects_non_boolean_required():
    with pytest.raises(TypeError):
        validate_text("مرحبا", required=1)


def test_validation_rejects_invalid_bounds():
    with pytest.raises(ValueError):
        validate_text("abc", min_length=5, max_length=2)

def test_validation_uses_trimmed_text_for_length():
    result = validate_text("  مرحبا  ", min_length=5, max_length=5)
    assert result.is_valid


def test_validation_checks_allowed_characters_on_original_value():
    result = validate_text(" a ", allowed_characters="a")
    assert result.errors == ("disallowed_character",)


def test_validation_with_empty_allowed_characters_rejects_nonempty_text():
    result = validate_text("مرحبا", allowed_characters="")
    assert result.errors == ("disallowed_character",)


@pytest.mark.parametrize("kwargs", [
    {"min_length": -1},
    {"max_length": -1},
    {"min_length": 4, "max_length": 2},
])
def test_validation_rejects_invalid_length_limits(kwargs):
    with pytest.raises(ValueError):
        validate_text("مرحبا", **kwargs)


def test_validation_rejects_non_string_values():
    with pytest.raises(TypeError):
        validate_text(123)  # type: ignore[arg-type]


def test_normalization_applies_unicode_nfc():
    assert normalize_arabic("ا\u0654") == "أ"

def test_remove_diacritics_preserves_precomposed_hamza_letters():
    assert normalize_arabic("أإآؤئ", remove_diacritics=True) == "أإآؤئ"


def test_remove_diacritics_preserves_decomposed_hamza():
    assert normalize_arabic("ا\u0654", remove_diacritics=True) == "أ"

@pytest.mark.parametrize(
    "sequence, expected",
    [("ا\u0653", "آ"), ("ا\u0655", "إ"), ("و\u0654", "ؤ"), ("ي\u0654", "ئ")],
)
def test_remove_diacritics_preserves_decomposed_hamza_and_madda(sequence, expected):
    assert normalize_arabic(sequence, remove_diacritics=True) == expected


def test_normalize_alef_folds_hamza_only_when_requested():
    assert normalize_arabic("أإآ", remove_diacritics=True, normalize_alef=True) == "ااا"

@pytest.mark.parametrize("mark", ["\u0898", "\u08D0", "\u08E3", "\u08FF"])
def test_remove_diacritics_handles_arabic_extended_marks(mark):
    assert normalize_arabic("ب" + mark, remove_diacritics=True) == "ب"

@pytest.mark.parametrize("character", ["\u06DD", "\u06DE", "\u06E5", "\u06E6", "\u06E9"])
def test_remove_diacritics_preserves_arabic_signs_and_small_letters(character):
    assert normalize_arabic("ب" + character, remove_diacritics=True) == "ب" + character


def test_normalization_does_not_remove_arabic_punctuation():
    assert normalize_arabic("مرحبا، كيف حالك؟", remove_diacritics=True) == "مرحبا، كيف حالك؟"

@pytest.mark.parametrize("kwargs", [
    {"min_length": 1.5},
    {"max_length": 2.5},
    {"min_length": True},
    {"max_length": False},
])
def test_validation_rejects_non_integer_length_limits(kwargs):
    with pytest.raises(TypeError):
        validate_text("مرحبا", **kwargs)


def test_validation_rejects_non_string_allowed_characters():
    with pytest.raises(TypeError):
        validate_text("مرحبا", allowed_characters=["م", "ر"])  # type: ignore[arg-type]


@pytest.mark.parametrize("value", ["", "   ", "\t\n"])
def test_min_length_rejects_supplied_blank_strings(value):
    result = validate_text(value, min_length=1)
    assert result.errors == ("min_length",)


def test_min_length_does_not_reject_absent_optional_value():
    assert validate_text(None, min_length=1).is_valid


def test_min_length_accepts_none_when_required_is_true_only_as_required_error():
    result = validate_text(None, required=True, min_length=1)
    assert result.errors == ("required",)
