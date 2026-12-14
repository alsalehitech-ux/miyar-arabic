from datetime import date
from decimal import Decimal

import pytest

from miyar import FieldRule, validate_field


def test_text_preserves_original_and_suggests_trimmed_value():
    result = validate_field("  مرحبا  ", FieldRule(min_length=2, max_length=5), field_name="name")
    assert result.is_valid and result.value == "  مرحبا  "
    assert result.parsed_value == "  مرحبا  "
    assert result.warnings[0].code == "surrounding_whitespace"
    assert result.warnings[0].suggestion == "مرحبا"
    assert result.warnings[0].field_name == "name"


def test_text_reports_character_spans():
    issue = validate_field("أب!", FieldRule(allowed_characters="أب")).errors[0]
    assert issue.code == "disallowed_character"
    assert (issue.start, issue.end) == (2, 3)


def test_text_length_uses_trimmed_value():
    assert validate_field("  علي  ", FieldRule(min_length=3, max_length=3)).is_valid
    assert validate_field("علي", FieldRule(min_length=4)).errors[0].code == "min_length"
    assert validate_field("علي", FieldRule(max_length=2)).errors[0].code == "max_length"
    assert validate_field("", FieldRule(min_length=1)).errors[0].code == "min_length"


def test_required_and_optional_values():
    assert validate_field(None, FieldRule()).is_valid
    assert validate_field(None, FieldRule(required=True)).errors[0].code == "required"
    assert validate_field("   ", FieldRule(required=True)).errors[0].code == "required"
    assert validate_field("", FieldRule(data_type="integer")).is_valid
    assert validate_field("  ", FieldRule(data_type="decimal")).is_valid
    assert validate_field("", FieldRule(data_type="date", required=True)).errors[0].code == "required"


def test_integer_accepts_arabic_and_persian_digits_without_rewriting():
    for source in ("١٢٣", "۱۲۳"):
        result = validate_field(source, FieldRule(data_type="integer", min_value=100, max_value=200))
        assert result.is_valid and result.value == source and result.parsed_value == 123
        assert result.warnings[0].code == "localized_digits"
        assert result.warnings[0].suggestion == "123"


def test_integer_rejects_grouping_and_decimal_notation():
    assert validate_field("1,000", FieldRule(data_type="integer")).errors[0].code == "invalid_integer"
    assert validate_field("10.0", FieldRule(data_type="integer")).errors[0].code == "invalid_integer"


def test_integer_range_checks():
    assert validate_field("9", FieldRule(data_type="integer", min_value=10)).errors[0].code == "min_value"
    assert validate_field("21", FieldRule(data_type="integer", max_value=20)).errors[0].code == "max_value"


def test_decimal_is_exact_and_uses_period_separator():
    assert validate_field("١٢٫٥", FieldRule(data_type="decimal")).errors[0].code == "invalid_decimal"
    valid = validate_field("۱۲.50", FieldRule(data_type="decimal", min_value="12.5"))
    assert valid.is_valid and valid.parsed_value == Decimal("12.50")


def test_bad_numeric_values_and_types():
    assert validate_field("NaN", FieldRule(data_type="decimal")).errors[0].code == "invalid_decimal"
    assert validate_field(True, FieldRule(data_type="integer")).errors[0].code == "invalid_type"


def test_iso_date_and_localized_digits():
    result = validate_field("٢٠٢٦-١٢-١٤", FieldRule(data_type="date"))
    assert result.is_valid and result.value == "٢٠٢٦-١٢-١٤"
    assert result.parsed_value == date(2026, 12, 14)
    assert result.warnings[0].suggestion == "2026-12-14"


def test_date_rejects_non_iso_and_impossible_dates():
    assert validate_field("14/12/2026", FieldRule(data_type="date")).errors[0].code == "invalid_date"
    assert validate_field("2026-02-30", FieldRule(data_type="date")).errors[0].code == "invalid_date"


def test_localized_digits_can_be_disabled():
    result = validate_field("١٢", FieldRule(data_type="integer", allow_arabic_digits=False))
    assert result.errors[0].code == "localized_digits"


def test_invalid_rule_combinations():
    with pytest.raises(ValueError):
        FieldRule(data_type="phone")
    with pytest.raises(ValueError):
        FieldRule(data_type="integer", min_length=1)
    with pytest.raises(ValueError):
        FieldRule(data_type="text", min_value=1)
    with pytest.raises(ValueError):
        FieldRule(min_value=10, max_value=1)
    with pytest.raises(TypeError):
        FieldRule(required=1)
    with pytest.raises(TypeError):
        FieldRule(data_type=[])  # type: ignore[arg-type]


def test_validate_field_rejects_bad_arguments():
    with pytest.raises(TypeError):
        validate_field("x", "text")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        validate_field("x", FieldRule(), field_name=" ")


def test_decimal_accepts_finite_float_values_with_exponent_notation():
    result = validate_field(1e20, FieldRule(data_type="decimal"))
    assert result.is_valid
    assert result.parsed_value == Decimal("1e20")
    assert validate_field("1e20", FieldRule(data_type="decimal")).errors[0].code == "invalid_decimal"


def test_integer_accepts_integral_decimal_objects_but_not_floats():
    assert validate_field(Decimal("3.0"), FieldRule(data_type="integer")).parsed_value == 3
    assert validate_field(Decimal("3.5"), FieldRule(data_type="integer")).errors[0].code == "invalid_integer"
    assert validate_field(3.0, FieldRule(data_type="integer")).errors[0].code == "invalid_type"
