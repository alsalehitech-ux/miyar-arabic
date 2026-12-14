# مِعيار | MIYAR

Practical Arabic text utilities for Python applications.

MIYAR is an open-source, dependency-free Python toolkit for predictable Arabic text normalization, digit conversion, whitespace cleanup, and lightweight validation.

> مِعيار مجموعة أدوات صغيرة وعملية للمطورين لبناء تطبيقات عربية أكثر اتساقًا.

## Features

- Normalize common Arabic letter variants with explicit options.
- Remove Arabic diacritics and tatweel when requested.
- Convert Arabic-Indic digits (٠–٩) and Extended Arabic-Indic/Persian digits (۰–۹) to Western digits; convert Western digits to Arabic-Indic digits (٠–٩).
- Normalize whitespace without damaging punctuation.
- Validate required text, length limits, and allowed character sets.
- No runtime dependencies; Python 3.9+.

## Install

Until the first package release is published to PyPI, install directly from GitHub:

```bash
python -m pip install git+https://github.com/alsalehitech-ux/miyar-arabic.git
```

For local development:

```bash
python -m pip install -e ".[dev]"
```

## Quick start

```python
from miyar import normalize_arabic, to_western_digits, validate_text

clean = normalize_arabic(
    "إِنَّ العَرَبِيَّةَ جميلةٌ",
    remove_diacritics=True,
    normalize_alef=True,
)
print(clean)  # "ان العربية جميلة"

print(to_western_digits("رقم ١٢٣"))  # "رقم 123"

result = validate_text("مرحبا", required=True, min_length=2, max_length=20)
print(result.is_valid)  # True
```

## Design principles

1. **Explicit behavior:** transformations are opt-in where they may change meaning.
2. **No hidden dependencies:** the core package uses only the Python standard library.
3. **Tested behavior:** public functions have automated tests.
4. **Arabic-first documentation:** examples and guidance are provided in Arabic and English.

## Documentation

- [Arabic guide](docs/ar/README.md)
- [English guide](docs/en/README.md)
- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Changelog](CHANGELOG.md)

## Runnable example

Run the complete API example from the repository root:

```bash
python examples/basic_usage.py
```

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

## Project status

Early development (0.1.0). APIs may evolve before 1.0.0. Bug reports and focused contributions are welcome.

## License

MIT. See [LICENSE](LICENSE).
