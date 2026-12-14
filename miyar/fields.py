"""Validation for common structured data fields without rewriting input values."""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any, Optional

from .text import to_western_digits

_SUPPORTED_TYPES = {"text", "integer", "decimal", "date"}
_INTEGER = re.compile(r"[+-]?\d+\Z")
_DECIMAL = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)\Z")
_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}\Z")

# Deliberately excludes ZWJ (U+200D) and ZWNJ (U+200C): both can be
# linguistically meaningful in Arabic and other scripts.
_SUSPICIOUS_FORMAT_CHARACTERS = {
    "\u00ad": "SOFT HYPHEN",
    "\u061c": "ARABIC LETTER MARK",
    "\u200b": "ZERO WIDTH SPACE",
    "\u202a": "LEFT-TO-RIGHT EMBEDDING",
    "\u202b": "RIGHT-TO-LEFT EMBEDDING",
    "\u202c": "POP DIRECTIONAL FORMATTING",
    "\u202d": "LEFT-TO-RIGHT OVERRIDE",
    "\u202e": "RIGHT-TO-LEFT OVERRIDE",
    "\u2060": "WORD JOINER",
    "\u2066": "LEFT-TO-RIGHT ISOLATE",
    "\u2067": "RIGHT-TO-LEFT ISOLATE",
    "\u2068": "FIRST STRONG ISOLATE",
    "\u2069": "POP DIRECTIONAL ISOLATE",
    "\ufeff": "ZERO WIDTH NO-BREAK SPACE / BOM",
}


def _bound(name: str, value: Any) -> Optional[Decimal]:
    if value is None:
        return None
    if isinstance(value, (bool, float)) or not isinstance(value, (int, Decimal, str)):
        raise TypeError(f"{name} must be an int, Decimal, string, or None")
    try:
        result = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError(f"{name} must be a finite decimal value") from exc
    if not result.is_finite():
        raise ValueError(f"{name} must be a finite decimal value")
    return result


@dataclass(frozen=True)
class FieldRule:
    """Constraints for text, integer, decimal, or ISO date fields."""
    data_type: str = "text"
    required: bool = False
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    min_value: Any = None
    max_value: Any = None
    allowed_characters: Optional[str] = None
    allow_arabic_digits: bool = True
    warn_on_invisible_controls: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.data_type, str):
            raise TypeError("data_type must be a string")
        if self.data_type not in _SUPPORTED_TYPES:
            raise ValueError("data_type must be text, integer, decimal, or date")
        if not isinstance(self.required, bool) or not isinstance(self.allow_arabic_digits, bool):
            raise TypeError("required and allow_arabic_digits must be bool values")
        if not isinstance(self.warn_on_invisible_controls, bool):
            raise TypeError("warn_on_invisible_controls must be a bool")
        if self.warn_on_invisible_controls and self.data_type != "text":
            raise ValueError("warn_on_invisible_controls applies only to text fields")
        for name, bound in (("min_length", self.min_length), ("max_length", self.max_length)):
            if bound is not None:
                if isinstance(bound, bool) or not isinstance(bound, int):
                    raise TypeError(f"{name} must be an integer or None")
                if bound < 0:
                    raise ValueError(f"{name} must be >= 0")
        if self.min_length is not None and self.max_length is not None and self.min_length > self.max_length:
            raise ValueError("min_length cannot exceed max_length")
        if self.allowed_characters is not None and not isinstance(self.allowed_characters, str):
            raise TypeError("allowed_characters must be a string or None")
        if self.data_type != "text" and any(x is not None for x in (self.min_length, self.max_length, self.allowed_characters)):
            raise ValueError("length and allowed-character constraints apply only to text fields")
        if self.data_type not in {"integer", "decimal"} and any(x is not None for x in (self.min_value, self.max_value)):
            raise ValueError("numeric bounds apply only to integer and decimal fields")
        low, high = _bound("min_value", self.min_value), _bound("max_value", self.max_value)
        if low is not None and high is not None and low > high:
            raise ValueError("min_value cannot exceed max_value")


@dataclass(frozen=True)
class ValidationIssue:
    """Machine-readable issue; offsets are zero-based and end-exclusive."""
    code: str
    message: str
    severity: str = "error"
    field_name: str = "value"
    start: Optional[int] = None
    end: Optional[int] = None
    suggestion: Optional[str] = None


@dataclass(frozen=True)
class FieldValidationResult:
    """Original input, optional parsed value, and structured findings."""
    value: Any
    parsed_value: Any
    is_valid: bool
    errors: tuple[ValidationIssue, ...] = ()
    warnings: tuple[ValidationIssue, ...] = ()


def _issue(code: str, message: str, field: str, *, severity: str = "error",
           start: Optional[int] = None, end: Optional[int] = None,
           suggestion: Optional[str] = None) -> ValidationIssue:
    return ValidationIssue(code, message, severity, field, start, end, suggestion)


def _has_local_digits(value: str) -> bool:
    return any("٠" <= c <= "٩" or "۰" <= c <= "۹" for c in value)


def _invisible_control_issues(value: str, field_name: str) -> list[ValidationIssue]:
    findings = []
    for index, char in enumerate(value):
        label = _SUSPICIOUS_FORMAT_CHARACTERS.get(char)
        if label is not None:
            findings.append(_issue(
                "invisible_format_character",
                f"Potentially misleading invisible format character: {label} (U+{ord(char):04X}).",
                field_name,
                severity="warning",
                start=index,
                end=index + 1,
            ))
    return findings


def validate_field(value: Any, rule: FieldRule, *, field_name: str = "value") -> FieldValidationResult:
    """Validate text, integer, decimal, or ISO date data without mutating input.

    Arabic-Indic and Persian digits are accepted in numeric strings by default.
    Decimal strings use a period separator. Grouping separators and localized
    date formats are not guessed. For text fields, suspicious invisible format
    characters can optionally be reported as warnings without removing them.
    """
    if not isinstance(rule, FieldRule):
        raise TypeError("rule must be a FieldRule")
    if not isinstance(field_name, str) or not field_name.strip():
        raise TypeError("field_name must be a non-empty string")
    errors: list[ValidationIssue] = []
    warnings: list[ValidationIssue] = []

    if value is None:
        if rule.required:
            errors.append(_issue("required", "A value is required.", field_name))
        return FieldValidationResult(value, None, not errors, tuple(errors), tuple(warnings))

    if rule.data_type == "text":
        if not isinstance(value, str):
            errors.append(_issue("invalid_type", "Expected a string.", field_name))
            return FieldValidationResult(value, None, False, tuple(errors), tuple(warnings))
        trimmed = value.strip()
        if not trimmed and rule.required:
            errors.append(_issue("required", "A non-empty value is required.", field_name))
        if value != trimmed:
            warnings.append(_issue("surrounding_whitespace", "Leading or trailing whitespace was found.",
                                   field_name, severity="warning", suggestion=trimmed))
        if trimmed:
            if rule.min_length is not None and len(trimmed) < rule.min_length:
                errors.append(_issue("min_length", f"Must contain at least {rule.min_length} characters.", field_name))
            if rule.max_length is not None and len(trimmed) > rule.max_length:
                errors.append(_issue("max_length", f"Must contain at most {rule.max_length} characters.", field_name))
        elif not rule.required and rule.min_length is not None and rule.min_length > 0:
            errors.append(_issue("min_length", f"Must contain at least {rule.min_length} characters.", field_name))
        if rule.allowed_characters is not None:
            allowed = set(rule.allowed_characters)
            for index, char in enumerate(value):
                if char not in allowed:
                    errors.append(_issue("disallowed_character", f"Character {char!r} is not allowed.",
                                         field_name, start=index, end=index + 1))
        if rule.warn_on_invisible_controls:
            warnings.extend(_invisible_control_issues(value, field_name))
        return FieldValidationResult(value, value, not errors, tuple(errors), tuple(warnings))

    if isinstance(value, str) and not value.strip():
        if value:
            warnings.append(_issue("surrounding_whitespace", "The value contains only whitespace.",
                                   field_name, severity="warning", suggestion=""))
        if rule.required:
            errors.append(_issue("required", "A non-empty value is required.", field_name))
        return FieldValidationResult(value, None, not errors, tuple(errors), tuple(warnings))

    if rule.data_type == "date":
        if isinstance(value, datetime) or not isinstance(value, (str, date)):
            errors.append(_issue("invalid_type", "Expected YYYY-MM-DD text or a date object.", field_name))
            return FieldValidationResult(value, None, False, tuple(errors), tuple(warnings))
        if isinstance(value, date):
            parsed = value
        else:
            candidate = value.strip()
            if candidate != value:
                warnings.append(_issue("surrounding_whitespace", "Surrounding whitespace was found.",
                                       field_name, severity="warning", suggestion=candidate))
            if _has_local_digits(candidate):
                if not rule.allow_arabic_digits:
                    errors.append(_issue("invalid_date", "Localized digits are not allowed.", field_name))
                    return FieldValidationResult(value, None, False, tuple(errors), tuple(warnings))
                candidate_western = to_western_digits(candidate)
                warnings.append(_issue("localized_digits", "Arabic-Indic digits were found.",
                                       field_name, severity="warning", suggestion=candidate_western))
                candidate = candidate_western
            if not _ISO_DATE.fullmatch(candidate):
                errors.append(_issue("invalid_date", "Expected a date in YYYY-MM-DD format.", field_name))
                return FieldValidationResult(value, None, False, tuple(errors), tuple(warnings))
            try:
                parsed = date.fromisoformat(candidate)
            except ValueError:
                errors.append(_issue("invalid_date", "The value is not a valid calendar date.", field_name))
                return FieldValidationResult(value, None, False, tuple(errors), tuple(warnings))
        return FieldValidationResult(value, parsed, True, tuple(errors), tuple(warnings))

    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        errors.append(_issue("invalid_type", f"Expected a {rule.data_type} value or numeric string.", field_name))
        return FieldValidationResult(value, None, False, tuple(errors), tuple(warnings))
    if isinstance(value, float) and not math.isfinite(value):
        errors.append(_issue("invalid_number", "The number must be finite.", field_name))
        return FieldValidationResult(value, None, False, tuple(errors), tuple(warnings))

    candidate = value.strip() if isinstance(value, str) else str(value)
    if isinstance(value, str) and candidate != value:
        warnings.append(_issue("surrounding_whitespace", "Surrounding whitespace was found.",
                               field_name, severity="warning", suggestion=candidate))
    if isinstance(value, str) and _has_local_digits(candidate):
        if not rule.allow_arabic_digits:
            errors.append(_issue("localized_digits", "Arabic-Indic digits are not allowed.", field_name))
            return FieldValidationResult(value, None, False, tuple(errors), tuple(warnings))
        western = to_western_digits(candidate)
        warnings.append(_issue("localized_digits", "Arabic-Indic digits were found.",
                               field_name, severity="warning", suggestion=western))
        candidate = western

    if rule.data_type == "integer":
        if isinstance(value, int):
            parsed_number = Decimal(value)
        elif isinstance(value, Decimal):
            if not value.is_finite():
                errors.append(_issue("invalid_number", "The number must be finite.", field_name))
                return FieldValidationResult(value, None, False, tuple(errors), tuple(warnings))
            if value != value.to_integral_value():
                errors.append(_issue("invalid_integer", "Expected a whole-number value.", field_name))
                return FieldValidationResult(value, None, False, tuple(errors), tuple(warnings))
            parsed_number = value
        elif isinstance(value, str) and _INTEGER.fullmatch(candidate):
            parsed_number = Decimal(candidate)
        else:
            errors.append(_issue("invalid_type" if not isinstance(value, str) else "invalid_integer",
                                 "Expected an integer, an integral Decimal, or a whole-number string.",
                                 field_name))
            return FieldValidationResult(value, None, False, tuple(errors), tuple(warnings))
        parsed_value: Any = int(parsed_number)
    else:
        if isinstance(value, float):
            parsed_number = Decimal(str(value))
        elif isinstance(value, (int, Decimal)):
            parsed_number = Decimal(str(value))
        elif isinstance(value, str):
            if not _DECIMAL.fullmatch(candidate):
                errors.append(_issue("invalid_decimal", "Expected a decimal using a period separator.", field_name))
                return FieldValidationResult(value, None, False, tuple(errors), tuple(warnings))
            try:
                parsed_number = Decimal(candidate)
            except InvalidOperation:
                errors.append(_issue("invalid_decimal", "The value is not a valid decimal number.", field_name))
                return FieldValidationResult(value, None, False, tuple(errors), tuple(warnings))
        else:
            errors.append(_issue("invalid_type", "Expected a numeric value or decimal string.", field_name))
            return FieldValidationResult(value, None, False, tuple(errors), tuple(warnings))
        if not parsed_number.is_finite():
            errors.append(_issue("invalid_number", "The number must be finite.", field_name))
            return FieldValidationResult(value, None, False, tuple(errors), tuple(warnings))
        parsed_value = parsed_number

    low, high = _bound("min_value", rule.min_value), _bound("max_value", rule.max_value)
    if low is not None and parsed_number < low:
        errors.append(_issue("min_value", f"Must be greater than or equal to {low}.", field_name))
    if high is not None and parsed_number > high:
        errors.append(_issue("max_value", f"Must be less than or equal to {high}.", field_name))
    return FieldValidationResult(value, parsed_value, not errors, tuple(errors), tuple(warnings))
