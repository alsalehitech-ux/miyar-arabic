# Changelog

All notable changes to MIYAR will be documented in this file.

## Unreleased

- Add an opt-in warning for selected invisible Unicode format and bidirectional controls in text fields, with source offsets and no automatic rewriting.
- Add a reusable synthetic Arabic regression corpus covering names, Arabic and Persian digits, numeric separators, ISO dates, empty values, and Arabic-script join controls.
- Expand Arabic and English documentation for Unicode control inspection and corpus coverage.

## 0.2.0

- Add declarative validation for text, integer, decimal, and ISO date fields.
- Add record-level validation for flat mappings, including aggregated findings and configurable unknown-field handling.
- Add structured validation issues with stable codes, severity, field names, optional character spans, and non-destructive suggestions.
- Preserve original field values and expose parsed values separately.
- Accept Arabic-Indic and Extended Arabic-Indic digits in numeric and ISO-date strings by default.
- Reject ambiguous numeric grouping and non-ISO date formats instead of guessing.
- Handle finite decimal float objects and integral Decimal inputs explicitly; keep exponent notation out of decimal strings.
- Add the PEP 561 typing marker and verify it is included in the built package.
- Validate distribution metadata with twine and smoke-test both wheel and source distributions.
- Expand Arabic and English documentation and runnable examples.

## 0.1.0

- Add explicit Arabic text normalization options.
- Add Arabic digit conversion helpers.
- Add whitespace normalization.
- Add lightweight text validation.
- Preserve hamza, madda, Quranic annotation signs, and Arabic small-letter characters during configured diacritic removal.
- Add Arabic and English documentation, automated tests, and GitHub Actions coverage for Python 3.9–3.14.
- Harden validation argument checks, package builds, and installed-wheel smoke tests.
