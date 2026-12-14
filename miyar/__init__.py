from .fields import FieldRule, FieldValidationResult, ValidationIssue, validate_field
from .records import RecordValidationResult, validate_record
from .text import (
    ValidationResult,
    normalize_arabic,
    normalize_whitespace,
    to_eastern_arabic_digits,
    to_western_digits,
    validate_text,
)

__all__ = [
    "FieldRule",
    "FieldValidationResult",
    "RecordValidationResult",
    "ValidationIssue",
    "ValidationResult",
    "normalize_arabic",
    "normalize_whitespace",
    "to_eastern_arabic_digits",
    "to_western_digits",
    "validate_field",
    "validate_record",
    "validate_text",
]

__version__ = "0.2.0"
