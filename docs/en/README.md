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

## Normalization

Letter folding is opt-in. This avoids silently changing spelling:

```python
from miyar import normalize_arabic

key = normalize_arabic(
    "إدارةُ الأنظمة",
    normalize_alef=True,
    remove_diacritics=True,
)
```

Converting taa marbuta to haa or alef maqsura to yaa can alter spelling. Use those options only when appropriate, for example for internal search keys rather than user-facing text.

Diacritic removal preserves hamza and madda as parts of Arabic letters. To fold hamza-bearing alefs to plain alef, explicitly enable `normalize_alef=True`.

## Digits

`to_western_digits` accepts both Arabic-Indic digits (٠–٩) and Extended Arabic-Indic/Persian digits (۰–۹), converting them to Western digits (0–9). `to_eastern_arabic_digits` converts Western digits to the Arabic-Indic set (٠–٩) only.

```python
from miyar import to_western_digits, to_eastern_arabic_digits

to_western_digits("رقم ١٢٣")        # "رقم 123"
to_eastern_arabic_digits("رقم 123") # "رقم ١٢٣"
```

## Validation

```python
from miyar import validate_text

result = validate_text("hello", required=True, min_length=2, max_length=40)
if not result.is_valid:
    print(result.errors)
```

Length is measured in Unicode code points, not grapheme clusters.

## Tests

```bash
python -m pip install -e ".[dev]"
python -m pytest
```
