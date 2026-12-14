# دليل مِعيار العربي

## التثبيت

لم يُنشر الإصدار الأول على PyPI بعد. ثبّت النسخة الحالية مباشرة من GitHub:

```bash
python -m pip install git+https://github.com/alsalehitech-ux/miyar-arabic.git
```

للتطوير محليًا:

```bash
python -m pip install -e ".[dev]"
```

## توحيد النص

لا تغيّر `normalize_arabic` الحروف افتراضيًا. فعّل كل تحويل تحتاجه صراحةً:

```python
from miyar import normalize_arabic

search_key = normalize_arabic(
    "إدارةُ الأنظمة",
    normalize_alef=True,
    remove_diacritics=True,
)
```

تحويل التاء المربوطة إلى هاء أو الألف المقصورة إلى ياء قد يغيّر الكتابة؛ استخدمه فقط عندما يناسب الغرض، مثل إعداد مفاتيح بحث داخلية.

إزالة التشكيل تحافظ على الهمزة والمدّة بوصفهما جزءًا من بنية الحرف. لتوحيد الألف المهموزة إلى ألف مجردة، فعّل `normalize_alef=True` صراحةً.

## الأرقام

تدعم `to_western_digits` مجموعتين: الأرقام العربية الهندية (٠–٩) والممتدة المستخدمة في الفارسية (۰–۹)، وتحولهما إلى الأرقام الغربية (0–9). أما `to_eastern_arabic_digits` فتحول الأرقام الغربية إلى المجموعة العربية الهندية (٠–٩).

```python
from miyar import to_western_digits, to_eastern_arabic_digits

to_western_digits("رقم ١٢٣")        # رقم 123
to_eastern_arabic_digits("رقم 123") # رقم ١٢٣
```

## التحقق من النصوص والحقول المنظمة

تُبقي `validate_text` متاحة للتحقق الأساسي من النص. وللحقول المنظمة استخدم `FieldRule` و`validate_field`:

```python
from miyar import FieldRule, validate_field

rule = FieldRule(data_type="integer", required=True, min_value=1, max_value=500)
result = validate_field("١٢٣", rule, field_name="quantity")

print(result.is_valid)       # True
print(result.value)          # "١٢٣" — القيمة الأصلية
print(result.parsed_value)   # 123
print(result.warnings[0].code)       # localized_digits
print(result.warnings[0].suggestion) # 123
```

### التحقق من سجل كامل

```python
from miyar import FieldRule, validate_record

payload = {"name": "أحمد", "quantity": "١٢٣"}
rules = {
    "name": FieldRule(data_type="text", required=True, min_length=2),
    "quantity": FieldRule(data_type="integer", required=True, min_value=1, max_value=500),
}
result = validate_record(payload, rules)

if result.is_valid:
    parsed_payload = result.parsed_values
else:
    for issue in result.errors:
        print(issue.field_name, issue.code)
```

المفاتيح غير المعرفة في القواعد تظهر كتحذيرات افتراضيًا. استخدم `reject_unknown_fields=True` لرفضها. التحقق من السجلات المتداخلة غير مدعوم حاليًا.

الأنواع المدعومة: `text` و`integer` و`decimal` و`date`. التاريخ يقبل صيغة ISO الصارمة `YYYY-MM-DD` فقط. العدد العشري يستخدم النقطة فاصلًا عشريًا. لا تخمّن المكتبة فواصل الآلاف أو صيغ التواريخ المحلية أو قواعد أرقام الهواتف والهويات الخاصة بدولة معينة.

تحتوي كل نتيجة على القيمة الأصلية `value`، والقيمة المحللة `parsed_value`، وحالة `is_valid`، وقائمتي `errors` و`warnings`. لا تطبق المكتبة الاقتراحات تلقائيًا.

## إصدار الحزمة ونشرها

راجع [دليل الإصدار والنشر](../releasing.md) لإعداد النشر الآمن إلى PyPI باستخدام Trusted Publishing.

راجع [مرجع الواجهة البرمجية](api-reference.md) لتفاصيل القواعد والنتائج ورموز الأخطاء.

## الاختبارات محليًا

```bash
python -m pip install -e ".[dev]"
python -m pytest
```
