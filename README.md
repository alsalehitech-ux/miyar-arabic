# مِعيار | MIYAR

[![Tests](https://github.com/alsalehitech-ux/miyar-arabic/actions/workflows/tests.yml/badge.svg)](https://github.com/alsalehitech-ux/miyar-arabic/actions/workflows/tests.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Practical Arabic text normalization and structured field validation for Python applications.

MIYAR is an open-source, dependency-free Python toolkit for predictable Arabic text handling and explicit validation of common structured fields. It preserves submitted values, reports machine-readable findings, and leaves correction decisions to the calling application.

## Features

- Normalize common Arabic letter variants with explicit options.
- Remove Arabic diacritics and tatweel when requested, while preserving hamza, madda, and meaningful Arabic signs.
- Convert Arabic-Indic digits (٠–٩) and Extended Arabic-Indic/Persian digits (۰–۹) to Western digits.
- Normalize whitespace without damaging punctuation.
- Validate text, integer, decimal, and ISO date fields using declarative rules.
- Validate complete flat records against named field rules, collecting errors and warnings in one result.
- Optionally flag selected invisible Unicode formatting and bidirectional controls in text fields, with source offsets and no automatic removal.
- Return stable error codes, warnings, parsed values, and non-destructive suggestions.
- Preserve original input; no automatic rewriting or hidden locale assumptions.
- Ships a PEP 561 typing marker; no runtime dependencies; Python 3.9+.

## Install

The first PyPI release is not published yet. Install directly from GitHub:

```bash
python -m pip install git+https://github.com/alsalehitech-ux/miyar-arabic.git
```

For local development:

```bash
python -m pip install -e ".[dev]"
```

## Quick start

```python
from miyar import FieldRule, validate_record

payload = {
    "name": "أحمد",
    "quantity": "١٢٣",
    "issue_date": "٢٠٢٦-١٢-١٤",
}
rules = {
    "name": FieldRule(data_type="text", required=True, min_length=2),
    "quantity": FieldRule(data_type="integer", required=True, min_value=1, max_value=500),
    "issue_date": FieldRule(data_type="date", required=True),
}
result = validate_record(payload, rules)

print(result.is_valid)                  # True
print(result.value["quantity"])         # "١٢٣" (original preserved)
print(result.parsed_values["quantity"]) # 123
print(result.warnings[0].code)         # localized_digits
```

## Optional invisible Unicode format-control warnings

Enable the opt-in check for text fields:

```python
from miyar import FieldRule, validate_field

result = validate_field(
    "reference\u202e123",
    FieldRule(data_type="text", warn_on_invisible_controls=True),
)
```

The check reports selected invisible formatting and bidirectional controls as `invisible_format_character` warnings with zero-based, end-exclusive offsets. It never removes or rejects the input. It is disabled by default and intentionally does not flag ZWJ or ZWNJ, which can be meaningful in Arabic and other scripts. A warning is a review signal, not proof of malicious input.

## Structured field validation

`FieldRule` supports:

| Type | Supported checks | Parsed value |
|---|---|---|
| `text` | required, minimum/maximum length, allowed characters, optional invisible-control inspection | Original string |
| `integer` | required, minimum/maximum numeric value | `int` |
| `decimal` | required, minimum/maximum numeric value | `Decimal` |
| `date` | required, strict ISO `YYYY-MM-DD` calendar date | `datetime.date` |

Use `validate_field` for one field and `validate_record` for a flat mapping. Record validation reports missing required values, aggregates field errors, and flags unknown keys as warnings by default. Set `reject_unknown_fields=True` to reject unknown keys. Nested records are not currently supported.

Validation findings include stable codes such as `required`, `invalid_integer`, `invalid_date`, `min_value`, `disallowed_character`, and `invisible_format_character`. Character-level findings include zero-based, end-exclusive offsets.

Arabic-Indic and Persian digits are accepted in numeric and ISO-date strings by default. Decimal strings use a period separator. MIYAR deliberately does not guess thousands separators, local date formats, phone-number plans, or country-specific identity rules.

Warnings may include a suggested value, but MIYAR never applies it. The original value is always available as `result.value`.

## Synthetic Arabic test corpus

The repository includes reusable synthetic regression cases for Arabic text, digits, dates, and edge cases, with no real personal data. [Read about the corpus](docs/en/arabic-corpus.md).

## Documentation

- [Arabic guide](docs/ar/README.md)
- [Arabic API reference](docs/ar/api-reference.md)
- [Synthetic Arabic corpus](docs/en/arabic-corpus.md)
- [English guide](docs/en/README.md)
- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Changelog](CHANGELOG.md)
- [Release guide](docs/releasing.md)

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

## Project status

Version 0.2.0, early development. Public APIs may evolve before 1.0.0. Focused bug reports and contributions are welcome.

## License

MIT. See [LICENSE](LICENSE).
