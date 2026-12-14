"""Small, explicit utilities for Arabic text."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Optional


_ARABIC_DIACRITICS = re.compile(r"[\u0610-\u061A\u064B-\u0652\u0656-\u065E\u0670\u06D6-\u06DC\u06DF-\u06E4\u06E7-\u06E8\u06EA-\u06ED\u0898-\u089F\u08D0-\u08E1\u08E3-\u08FF]")
_WHITESPACE = re.compile(r"\s+")

_ALEF_VARIANTS = str.maketrans({
    "\u0622": "\u0627",  # آ -> ا
    "\u0623": "\u0627",  # أ -> ا
    "\u0625": "\u0627",  # إ -> ا
    "\u0671": "\u0627",  # ٱ -> ا
})

_ARABIC_INDIC_TO_WESTERN = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
_EXTENDED_ARABIC_INDIC_TO_WESTERN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
_WESTERN_TO_EASTERN = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


@dataclass(frozen=True)
class ValidationResult:
    """Result returned by :func:`validate_text`."""

    is_valid: bool
    errors: tuple[str, ...] = ()


def normalize_whitespace(value: str) -> str:
    """Collapse consecutive whitespace and trim both ends."""
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    return _WHITESPACE.sub(" ", value).strip()


def normalize_arabic(
    value: str,
    *,
    normalize_alef: bool = False,
    normalize_yaa: bool = False,
    normalize_taa_marbuta: bool = False,
    remove_diacritics: bool = False,
    remove_tatweel: bool = False,
    normalize_spaces: bool = True,
) -> str:
    """Normalize selected Arabic variants without changing text by default.

    Options are explicit because alef/yaa/taa-marbuta folding can affect
    spelling, search behavior, and linguistic meaning.
    """
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    for name, option in (
        ("normalize_alef", normalize_alef),
        ("normalize_yaa", normalize_yaa),
        ("normalize_taa_marbuta", normalize_taa_marbuta),
        ("remove_diacritics", remove_diacritics),
        ("remove_tatweel", remove_tatweel),
        ("normalize_spaces", normalize_spaces),
    ):
        if not isinstance(option, bool):
            raise TypeError(f"{name} must be a bool")

    # NFC composes canonical letter-plus-hamza sequences before mark removal.
    # Hamza and madda are orthographic parts of letters, not optional vowels.
    result = unicodedata.normalize("NFC", value)

    if remove_diacritics:
        result = _ARABIC_DIACRITICS.sub("", result)
    if remove_tatweel:
        result = result.replace("\u0640", "")
    if normalize_alef:
        result = result.translate(_ALEF_VARIANTS)
    if normalize_yaa:
        result = result.replace("\u0649", "\u064A")  # ى -> ي
    if normalize_taa_marbuta:
        result = result.replace("\u0629", "\u0647")  # ة -> ه
    if normalize_spaces:
        result = normalize_whitespace(result)

    return result


def to_western_digits(value: str) -> str:
    """Convert Arabic-Indic (٠-٩) and Extended Arabic-Indic (۰-۹) digits to 0-9."""
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    return value.translate(_ARABIC_INDIC_TO_WESTERN).translate(_EXTENDED_ARABIC_INDIC_TO_WESTERN)


def to_eastern_arabic_digits(value: str) -> str:
    """Convert Western digits 0-9 to Arabic-Indic digits (٠-٩), commonly called Eastern Arabic numerals."""
    if not isinstance(value, str):
        raise TypeError("value must be a string")
    return value.translate(_WESTERN_TO_EASTERN)


def validate_text(
    value: Optional[str],
    *,
    required: bool = False,
    min_length: Optional[int] = None,
    max_length: Optional[int] = None,
    allowed_characters: Optional[str] = None,
) -> ValidationResult:
    """Validate basic text constraints and return all detected errors.

    Length is measured in Python Unicode code points, not grapheme clusters.
    ``None`` is treated as an absent optional value. For supplied strings,
    including empty or whitespace-only strings, length limits apply after trimming.
    """
    if value is not None and not isinstance(value, str):
        raise TypeError("value must be a string or None")
    if not isinstance(required, bool):
        raise TypeError("required must be a bool")
    for name, bound in (("min_length", min_length), ("max_length", max_length)):
        if bound is not None:
            if isinstance(bound, bool) or not isinstance(bound, int):
                raise TypeError(f"{name} must be an integer or None")
            if bound < 0:
                raise ValueError(f"{name} must be >= 0")

    if allowed_characters is not None and not isinstance(allowed_characters, str):
        raise TypeError("allowed_characters must be a string or None")

    if min_length is not None and max_length is not None and min_length > max_length:
        raise ValueError("min_length cannot exceed max_length")

    candidate = value or ""
    measured = candidate.strip()
    errors: list[str] = []

    if required and not measured:
        errors.append("required")
    # None means "not supplied" when the field is optional; an explicitly
    # supplied empty/whitespace-only string still has length zero.
    if value is not None and min_length is not None and len(measured) < min_length:
        errors.append("min_length")
    if max_length is not None and len(measured) > max_length:
        errors.append("max_length")
    if allowed_characters is not None:
        allowed = set(allowed_characters)
        if any(char not in allowed for char in candidate):
            errors.append("disallowed_character")

    return ValidationResult(is_valid=not errors, errors=tuple(errors))
