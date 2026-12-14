# Changelog

All notable changes to MIYAR will be documented in this file.

## Unreleased

- Reject non-boolean values for normalization switches and the `required` validation option.

- Preserve hamza and madda letter components during diacritic removal; alef folding remains an explicit option.

- Clarify the two Arabic digit sets accepted for Western conversion and the single Arabic-Indic output set.

- Extend optional Arabic diacritic removal to Arabic Extended mark ranges.
- Preserve Quranic annotation signs and Arabic small-letter characters that share nearby Unicode blocks with combining marks.
- Update GitHub Actions to current major releases and declare Python 3.13/3.14 classifiers.

- Fix minimum-length validation for explicitly supplied empty and whitespace-only strings.
- Add a runnable end-to-end usage example and execute it in CI.

- Improve validation argument type checks.
- Expand Unicode, whitespace, and invalid-input regression tests.
- Update CI to test supported Python versions and build distributions.
- Clarify installation instructions before the first PyPI release.

## 0.1.0

Initial development scope:
- Add explicit Arabic text normalization options.
- Add Arabic digit conversion helpers.
- Add whitespace normalization.
- Add lightweight text validation.
- Add Arabic and English documentation and automated tests.
