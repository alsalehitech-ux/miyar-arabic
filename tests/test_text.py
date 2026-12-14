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


def test_validation_rejects_invalid_bounds():
    with pytest.raises(ValueError):
        validate_text("abc", min_length=5, max_length=2)
