# MIYAR documentation

## Installation

```bash
pip install miyar-arabic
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

## Digits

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
