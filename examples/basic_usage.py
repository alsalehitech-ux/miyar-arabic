"""A runnable tour of MIYAR's public API."""

from miyar import (
    FieldRule,
    normalize_arabic,
    normalize_whitespace,
    to_eastern_arabic_digits,
    to_western_digits,
    validate_field,
    validate_text,
)


def main() -> None:
    # Keep spelling choices unless a search-specific key needs folding.
    display_text = normalize_arabic("إِنَّ العَرَبِيَّةَ جميلةٌ")
    search_key = normalize_arabic(
        display_text,
        normalize_alef=True,
        remove_diacritics=True,
    )
    print("Display:", display_text)
    print("Search key:", search_key)

    print("Western digits:", to_western_digits("رقم ١٢٣"))
    print("Arabic-Indic digits:", to_eastern_arabic_digits("رقم 123"))
    print("Whitespace:", normalize_whitespace("  مرحبًا\n\tبكم  "))

    basic = validate_text("مرحبا", required=True, min_length=2, max_length=40)
    print("Basic text valid:", basic.is_valid)

    quantity = validate_field(
        "١٢٣",
        FieldRule(data_type="integer", required=True, min_value=1, max_value=500),
        field_name="quantity",
    )
    print("Structured field valid:", quantity.is_valid)
    print("Original value:", quantity.value)
    print("Parsed value:", quantity.parsed_value)
    print("Warnings:", [issue.code for issue in quantity.warnings])


if __name__ == "__main__":
    main()
