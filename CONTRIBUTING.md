# Contributing to MIYAR

Thank you for considering a contribution.

## Before opening an issue

- Search existing issues to avoid duplicates.
- Include a minimal reproducible example.
- Include the Python version and operating system when reporting a bug.
- For Arabic text bugs, provide the exact Unicode input where possible.

## Pull requests

1. Keep changes focused and explain the problem they solve.
2. Add or update tests for behavior changes.
3. Update Arabic and English documentation when public behavior changes.
4. Run `python -m pytest` before submitting.
5. Do not add runtime dependencies without discussing the trade-off first.

## Language and compatibility

Public APIs should use clear English identifiers. Documentation may be written in Arabic or English. Avoid destructive normalization as a default.
