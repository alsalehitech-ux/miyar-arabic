# Synthetic Arabic validation corpus

The file `tests/data/arabic_validation_cases.json` contains reusable synthetic test cases. It contains no real people or production records.

## Coverage

- Arabic names and text with hamza, diacritics, taa marbuta, and punctuation.
- Arabic-Indic, Persian, and Western digits, including signed integers.
- Decimal separators and deliberate rejection of guessed grouping separators.
- ISO dates, localized digits, and impossible calendar dates.
- Empty and whitespace-only values and combining marks.
- Preservation of join controls that can be meaningful in Arabic and Persian writing.

## Run

```bash
python -m pytest tests/test_arabic_corpus.py
```

This is a small, transparent regression corpus, not a comprehensive linguistic benchmark or training dataset. Each case has a stable identifier for reproducible reports and future additions.
