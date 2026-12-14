import json
from pathlib import Path

import pytest

from miyar import FieldRule, validate_field


CORPUS_PATH = Path(__file__).parent / "data" / "arabic_validation_cases.json"


@pytest.mark.parametrize("case", json.loads(CORPUS_PATH.read_text(encoding="utf-8")),
                         ids=lambda case: case["id"])
def test_arabic_validation_corpus(case):
    rule = FieldRule(data_type=case["type"], required=case.get("required", False))
    result = validate_field(case["value"], rule)

    assert result.is_valid is case["valid"]
    if "error" in case:
        assert result.errors[0].code == case["error"]
    if "parsed" in case:
        assert str(result.parsed_value) == case["parsed"]
    assert result.value == case["value"]


def test_invisible_format_controls_are_reported_only_when_enabled():
    value = "رقم\u202e123\u2069"
    plain = validate_field(value, FieldRule(data_type="text"))
    checked = validate_field(
        value,
        FieldRule(data_type="text", warn_on_invisible_controls=True),
        field_name="reference",
    )

    assert plain.warnings == ()
    assert checked.is_valid
    assert checked.value == value
    assert [(item.code, item.start, item.end, item.field_name) for item in checked.warnings] == [
        ("invisible_format_character", 3, 4, "reference"),
        ("invisible_format_character", 7, 8, "reference"),
    ]


def test_invisible_control_scan_preserves_arabic_joiners():
    value = "می\u200dشود و می\u200cشود"
    result = validate_field(
        value,
        FieldRule(data_type="text", warn_on_invisible_controls=True),
    )
    assert result.is_valid
    assert result.value == value
    assert result.warnings == ()


def test_invisible_control_option_requires_bool_and_text_field():
    with pytest.raises(TypeError):
        FieldRule(warn_on_invisible_controls=1)
    with pytest.raises(ValueError):
        FieldRule(data_type="integer", warn_on_invisible_controls=True)
