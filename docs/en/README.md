# MIYAR documentation

## Installation

The first PyPI release is not published yet. Install the current version directly from GitHub:

```bash
python -m pip install git+https://github.com/alsalehitech-ux/miyar-arabic.git
```

For local development:

```bash
python -m pip install -e ".[dev]"
```

## Arabic text normalization

Letter folding is opt-in to avoid silently changing spelling:

```python
from miyar import normalize_arabic

key = normalize_arabic(
    "إدارةُ الأنظمة",
    normalize_alef=True,
    remove_diacritics=True,
)
```

Diacritic removal preserves hamza and madda as parts of Arabic letters. Enable `normalize_alef=True` explicitly when hamza-bearing alefs should be folded for a search key.

## Structured field validation

Use `FieldRule` to declare constraints and `validate_field` to inspect one value:

```python
from miyar import FieldRule, validate_field

result = validate_field(
    "١٢٣",
    FieldRule(data_type="integer", required=True, min_value=1, max_value=500),
    field_name="quantity",
)

assert result.is_valid
assert result.value == "١٢٣"       # original input is retained
assert result.parsed_value == 123  # parsed separately
assert result.warnings[0].code == "localized_digits"
assert result.warnings[0].suggestion == "123"
```

## Validate a complete record

Use `validate_record` to apply a named rule to each field in a flat mapping:

```python
from miyar import FieldRule, validate_record

payload = {"name": "Example User", "quantity": "١٢٣"}
rules = {
    "name": FieldRule(data_type="text", required=True, min_length=2),
    "quantity": FieldRule(data_type="integer", required=True, min_value=1, max_value=500),
}
result = validate_record(payload, rules)

if result.is_valid:
    parsed_payload = result.parsed_values
else:
    for issue in result.errors:
        print(issue.field_name, issue.code)
```

Unknown input keys are warnings by default; set `reject_unknown_fields=True` to reject them. Nested records are not currently supported.

Supported types are `text`, `integer`, `decimal`, and `date`. Dates use strict ISO `YYYY-MM-DD`; decimal strings use a period separator. Arabic-Indic and Persian digits are accepted by default in numeric and ISO date strings.

Validation returns stable issue codes, severity, field names, and optional character spans and suggestions. Suggestions are informational: MIYAR never changes the submitted value.

The library intentionally does not guess grouping separators, local date formats, phone-number plans, or country-specific identity rules. Such rules require explicit, authoritative regional specifications.

## Legacy basic text validation

The original `validate_text` function remains available for simple required, length, and allowed-character checks.

See the [API reference](api-reference.md) for field rules, result objects, and issue codes.

## Releasing

See the [release guide](../releasing.md) for the PyPI Trusted Publishing setup and release checklist.

## Tests

```bash
python -m pip install -e ".[dev]"
python -m pytest
```
