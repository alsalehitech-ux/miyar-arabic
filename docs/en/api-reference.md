# MIYAR API reference

This page documents the public validation API and the opt-in Unicode format-control inspection option.

## FieldRule

```python
from miyar import FieldRule

name_rule = FieldRule(data_type="text", required=True, min_length=2, max_length=80)
quantity_rule = FieldRule(data_type="integer", required=True, min_value=1, max_value=500)
```

| Argument | Meaning |
|---|---|
| `data_type` | `text`, `integer`, `decimal`, or `date`; default `text`. |
| `required` | Whether a missing or blank value is an error. |
| `min_length`, `max_length` | Text length limits measured after trimming surrounding whitespace. |
| `min_value`, `max_value` | Numeric bounds for integer/decimal fields. |
| `allowed_characters` | Characters permitted in a text value. |
| `allow_arabic_digits` | Accept Arabic-Indic and Persian digits in numeric/date strings; default `True`. |
| `warn_on_invisible_controls` | Report selected invisible formatting controls in text fields; default `False`. |

Length and allowed-character constraints apply only to text. Numeric bounds apply only to integer and decimal fields. Invalid rule combinations raise `TypeError` or `ValueError`.

## Invisible format-control inspection

```python
from miyar import FieldRule, validate_field

result = validate_field(
    "reference\u202e123",
    FieldRule(data_type="text", warn_on_invisible_controls=True),
    field_name="reference",
)
for warning in result.warnings:
    print(warning.code, warning.start, warning.end)
```

When enabled, the check reports each selected character as an `invisible_format_character` warning with zero-based, end-exclusive offsets. The initial set includes selected bidirectional formatting controls, Arabic Letter Mark, zero-width space, word joiner, soft hyphen, and BOM. It never removes or rejects input and is disabled by default. ZWJ and ZWNJ are deliberately excluded because they can be meaningful in Arabic and other scripts. A warning is a review signal, not proof of malicious input.

## validate_field

`FieldValidationResult` exposes the original `value`, separately parsed `parsed_value`, `is_valid`, and tuples of `errors` and `warnings`. A warning does not invalidate a result. Suggestions are informational and never applied automatically.

| Type | Accepted input | Parsed value |
|---|---|---|
| `text` | `str` | Original string |
| `integer` | `int` or whole-number string with optional sign | `int` |
| `decimal` | `int`, finite `float`, `Decimal`, or decimal string using a period | `Decimal` |
| `date` | `datetime.date` or strict `YYYY-MM-DD` string | `datetime.date` |

Arabic-Indic and Persian digits are accepted by default in numeric and ISO-date strings. Grouping separators, decimal commas, exponent notation in strings, and local date formats are not inferred.

## Issue codes

| Code | Severity | Meaning |
|---|---|---|
| `required` | error | Required value missing or blank. |
| `invalid_type` | error | Unsupported Python input type. |
| `invalid_integer` | error | Not a whole-number representation. |
| `invalid_decimal` | error | Not in the supported decimal format. |
| `invalid_number` | error | Numeric value is not finite. |
| `invalid_date` | error | Not a valid ISO calendar date. |
| `min_length`, `max_length` | error | Text outside configured length limits. |
| `min_value`, `max_value` | error | Parsed number outside configured bounds. |
| `disallowed_character` | error | Text character not in the allowed set. |
| `localized_digits` | warning, or error when disabled | Arabic-Indic or Persian digits found. |
| `surrounding_whitespace` | warning | Leading/trailing whitespace or whitespace-only numeric/date value. |
| `invisible_format_character` | optional warning | A selected invisible format-control character was found. |
| `unknown_field` | warning, or error in strict record mode | Record key has no corresponding rule. |

Every issue has `code`, `message`, `severity`, and `field_name`. Character-level findings also have zero-based Python string offsets `start` and `end`; `end` is exclusive.

## validate_record

```python
from miyar import FieldRule, validate_record

payload = {"name": "أحمد", "quantity": "١٢٣"}
rules = {
    "name": FieldRule(data_type="text", required=True, min_length=2),
    "quantity": FieldRule(data_type="integer", required=True, min_value=1),
}
result = validate_record(payload, rules)
```

`RecordValidationResult` exposes the original mapping as `value`, read-only `parsed_values` and `field_results` mappings, plus aggregate `is_valid`, `errors`, and `warnings`. Missing fields are checked as `None`. Unknown keys are warnings by default; pass `reject_unknown_fields=True` to make them errors. Nested mappings are not recursively validated.

## Non-destructive behavior and scope

MIYAR never trims, normalizes, or overwrites submitted values during validation. Parsed values and suggestions are returned separately for the calling application to consider. The library does not guess country-specific identity, phone, address, government-form, grouping, or local date rules; regional rules require authoritative specifications.
