# Unicode format-control inspection

MIYAR can optionally report a narrowly defined set of invisible Unicode format characters in text fields.

```python
from miyar import FieldRule, validate_field

result = validate_field(
    "رقم\u202e123",
    FieldRule(data_type="text", warn_on_invisible_controls=True),
)
for warning in result.warnings:
    print(warning.code, warning.start, warning.end)
```

The opt-in check reports `invisible_format_character` warnings with zero-based, end-exclusive offsets. It does not remove, rewrite, reject, or normalize the input. The default is disabled to preserve existing behavior.

The initial set includes selected bidi embedding/override/isolate controls, Arabic Letter Mark, zero-width space, word joiner, soft hyphen, and BOM. It intentionally does not flag ZWJ or ZWNJ, which can be meaningful in Arabic and other scripts.

Applications should treat a warning as a review signal, not proof of malicious input. The correct policy depends on the field, user interface, storage, and downstream rendering context.
