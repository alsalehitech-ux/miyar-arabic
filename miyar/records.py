"""Non-destructive validation for flat structured records."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any

from .fields import FieldRule, FieldValidationResult, ValidationIssue, validate_field


@dataclass(frozen=True)
class RecordValidationResult:
    """Validation results for a record, with original and parsed values separate."""

    value: Mapping[str, Any]
    parsed_values: Mapping[str, Any]
    field_results: Mapping[str, FieldValidationResult]
    is_valid: bool
    errors: tuple[ValidationIssue, ...] = ()
    warnings: tuple[ValidationIssue, ...] = ()


def validate_record(
    value: Mapping[str, Any],
    rules: Mapping[str, FieldRule],
    *,
    reject_unknown_fields: bool = False,
) -> RecordValidationResult:
    """Validate a flat mapping against named field rules without changing it.

    Every rule is evaluated, including rules for missing optional fields.
    Unknown input keys are warnings by default, or errors when
    reject_unknown_fields=True. Nested records are intentionally out of scope.
    """
    if not isinstance(value, Mapping):
        raise TypeError("value must be a mapping")
    if not isinstance(rules, Mapping):
        raise TypeError("rules must be a mapping")
    if not isinstance(reject_unknown_fields, bool):
        raise TypeError("reject_unknown_fields must be a bool")

    for key in value:
        if not isinstance(key, str):
            raise TypeError("record keys must be strings")
        if not key.strip():
            raise ValueError("record keys must not be empty")
    for key, rule in rules.items():
        if not isinstance(key, str):
            raise TypeError("rule names must be strings")
        if not key.strip():
            raise ValueError("rule names must not be empty")
        if not isinstance(rule, FieldRule):
            raise TypeError(f"rule for {key!r} must be a FieldRule")

    results: dict[str, FieldValidationResult] = {}
    parsed: dict[str, Any] = {}
    errors: list[ValidationIssue] = []
    warnings: list[ValidationIssue] = []

    for name, rule in rules.items():
        result = validate_field(value.get(name), rule, field_name=name)
        results[name] = result
        parsed[name] = result.parsed_value
        errors.extend(result.errors)
        warnings.extend(result.warnings)

    for name in value:
        if name not in rules:
            issue = ValidationIssue(
                code="unknown_field",
                message="No validation rule is defined for this field.",
                severity="error" if reject_unknown_fields else "warning",
                field_name=name,
            )
            if reject_unknown_fields:
                errors.append(issue)
            else:
                warnings.append(issue)

    return RecordValidationResult(
        value=value,
        parsed_values=MappingProxyType(parsed),
        field_results=MappingProxyType(results),
        is_valid=not errors,
        errors=tuple(errors),
        warnings=tuple(warnings),
    )
