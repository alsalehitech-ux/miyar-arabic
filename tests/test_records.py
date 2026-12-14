import pytest

from miyar import FieldRule, validate_record


def test_record_validates_fields_and_returns_separate_parsed_values():
    record = {"name": "  أحمد  ", "quantity": "١٢٣", "active": None}
    result = validate_record(
        record,
        {
            "name": FieldRule(data_type="text", required=True, min_length=2),
            "quantity": FieldRule(data_type="integer", required=True, min_value=1),
            "active": FieldRule(data_type="text"),
        },
    )
    assert result.is_valid
    assert result.value is record
    assert result.parsed_values["name"] == "  أحمد  "
    assert result.parsed_values["quantity"] == 123
    assert result.parsed_values["active"] is None
    assert result.field_results["quantity"].value == "١٢٣"
    assert [item.code for item in result.warnings] == ["surrounding_whitespace", "localized_digits"]
    assert record == {"name": "  أحمد  ", "quantity": "١٢٣", "active": None}


def test_record_reports_missing_required_fields():
    result = validate_record({}, {"reference": FieldRule(data_type="text", required=True)})
    assert not result.is_valid
    assert result.errors[0].code == "required"
    assert result.errors[0].field_name == "reference"


def test_unknown_fields_are_warnings_by_default():
    result = validate_record({"name": "علي", "extra": "ignored"}, {"name": FieldRule()})
    assert result.is_valid
    assert result.warnings[0].code == "unknown_field"
    assert result.warnings[0].field_name == "extra"


def test_unknown_fields_can_be_rejected():
    result = validate_record(
        {"name": "علي", "extra": "unexpected"},
        {"name": FieldRule()},
        reject_unknown_fields=True,
    )
    assert not result.is_valid
    assert result.errors[0].code == "unknown_field"


def test_record_aggregates_all_field_errors():
    result = validate_record(
        {"age": "abc", "count": "0"},
        {
            "age": FieldRule(data_type="integer", required=True),
            "count": FieldRule(data_type="integer", min_value=1),
            "name": FieldRule(required=True),
        },
    )
    assert not result.is_valid
    assert [item.code for item in result.errors] == ["invalid_integer", "min_value", "required"]


def test_record_result_mappings_are_read_only():
    result = validate_record({"n": "5"}, {"n": FieldRule(data_type="integer")})
    with pytest.raises(TypeError):
        result.parsed_values["n"] = 10
    with pytest.raises(TypeError):
        result.field_results["n"] = None


def test_validate_record_checks_arguments_and_rule_definitions():
    with pytest.raises(TypeError):
        validate_record([], {})  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        validate_record({}, [],)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        validate_record({}, {"name": "text"})  # type: ignore[dict-item]
    with pytest.raises(TypeError):
        validate_record({}, {}, reject_unknown_fields=1)
    with pytest.raises(ValueError):
        validate_record({"": "x"}, {})
    with pytest.raises(ValueError):
        validate_record({}, {" ": FieldRule()})
