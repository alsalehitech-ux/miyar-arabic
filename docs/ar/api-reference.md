# مرجع واجهة مِعيار البرمجية

يوضح هذا المرجع واجهات التحقق العامة في الإصدار 0.2.0، بما فيها خيار فحص محارف التنسيق غير المرئية المضاف في فرع التطوير.

## FieldRule — تعريف قاعدة الحقل

```python
from miyar import FieldRule

name_rule = FieldRule(data_type="text", required=True, min_length=2, max_length=80)
quantity_rule = FieldRule(data_type="integer", required=True, min_value=1, max_value=500)
```

| الخاصية | معناها |
|---|---|
| `data_type` | `text` أو `integer` أو `decimal` أو `date`؛ الافتراضي `text`. |
| `required` | هل يعد غياب القيمة أو كونها فارغة خطأ؟ |
| `min_length` و`max_length` | حدود طول النص بعد إزالة المسافات المحيطة لأغراض القياس فقط. |
| `min_value` و`max_value` | حدود رقمية لحقلي العدد الصحيح والعشري. |
| `allowed_characters` | الأحرف المسموح بها في النص. |
| `allow_arabic_digits` | قبول الأرقام العربية الهندية والفارسية في النصوص الرقمية والتواريخ؛ الافتراضي `True`. |
| `warn_on_invisible_controls` | رصد مجموعة محددة من محارف التنسيق غير المرئية في حقول النص وإرجاع تحذيرات؛ الافتراضي `False`. |

تطبق حدود الطول والأحرف على النصوص فقط، وتطبق الحدود الرقمية على العدد الصحيح والعشري فقط. تؤدي تركيبة القواعد غير الصحيحة إلى TypeError أو ValueError.

## فحص محارف التنسيق غير المرئية

```python
from miyar import FieldRule, validate_field

result = validate_field(
    "رقم\u202e123",
    FieldRule(data_type="text", warn_on_invisible_controls=True),
    field_name="reference",
)
for warning in result.warnings:
    print(warning.code, warning.start, warning.end)
```

يعيد الفحص تحذير `invisible_format_character` لكل محرف مستهدف، مع موضع بداية ونهاية يبدأ من الصفر ونهاية غير مشمولة. تشمل المجموعة الأولية بعض محارف اتجاه النص وعلامات التنسيق والمسافة صفرية العرض وBOM. لا يحذف الفحص المحرف ولا يرفض القيمة، وهو معطل افتراضيًا. كما يستثني ZWJ وZWNJ لأنهما قد يكونان مهمين في الكتابة العربية والفارسية. التحذير مؤشر للمراجعة وليس دليلًا على نية ضارة.

## validate_field — التحقق من حقل واحد

تحتوي نتيجة `FieldValidationResult` على القيمة الأصلية `value`، والقيمة المحللة بصورة منفصلة `parsed_value`، وحالة `is_valid`، وقائمتي `errors` و`warnings`. التحذير لا يجعل النتيجة غير صالحة، واقتراح التصحيح معلومة فقط ولا يُطبق تلقائيًا.

| النوع | الإدخال المقبول | القيمة المحللة |
|---|---|---|
| `text` | نص str | النص الأصلي |
| `integer` | عدد int أو نص يمثل عددًا صحيحًا مع إشارة اختيارية | int |
| `decimal` | int أو float محدود أو Decimal أو نص عشري يستخدم النقطة | Decimal |
| `date` | كائن datetime.date أو نص صارم بصيغة `YYYY-MM-DD` | datetime.date |

تُقبل الأرقام العربية الهندية والفارسية افتراضيًا في النصوص الرقمية والتاريخية. لا تُخمّن المكتبة فواصل الآلاف أو الفاصلة العشرية المحلية أو الصيغ الأسية في النصوص أو صيغ التاريخ المحلية.

## رموز الأخطاء والتحذيرات

| الرمز | المستوى | المعنى |
|---|---|---|
| `required` | خطأ | قيمة مطلوبة مفقودة أو فارغة. |
| `invalid_type` | خطأ | نوع Python غير مدعوم. |
| `invalid_integer` | خطأ | القيمة لا تمثل عددًا صحيحًا. |
| `invalid_decimal` | خطأ | القيمة لا تطابق صيغة العدد العشري المدعومة. |
| `invalid_number` | خطأ | القيمة الرقمية غير محدودة. |
| `invalid_date` | خطأ | التاريخ ليس تاريخًا تقويميًا صحيحًا بصيغة ISO. |
| `min_length` و`max_length` | خطأ | طول النص خارج الحدود المحددة. |
| `min_value` و`max_value` | خطأ | العدد المحلل خارج الحدود الرقمية. |
| `disallowed_character` | خطأ | حرف النص غير موجود ضمن الأحرف المسموحة. |
| `localized_digits` | تحذير، أو خطأ عند تعطيل القبول | وجود أرقام عربية هندية أو فارسية. |
| `surrounding_whitespace` | تحذير | مسافات في بداية/نهاية النص أو قيمة رقمية/تاريخية مكونة من مسافات فقط. |
| `invisible_format_character` | تحذير اختياري | وجود محرف تنسيق غير مرئي ضمن المجموعة المفحوصة. |
| `unknown_field` | تحذير، أو خطأ في وضع السجل الصارم | مفتاح في السجل دون قاعدة تحقق مقابلة. |

## validate_record — التحقق من سجل كامل

```python
from miyar import FieldRule, validate_record

payload = {"name": "أحمد", "quantity": "١٢٣"}
rules = {
    "name": FieldRule(data_type="text", required=True, min_length=2),
    "quantity": FieldRule(data_type="integer", required=True, min_value=1),
}
result = validate_record(payload, rules)
```

تحتوي نتيجة `RecordValidationResult` على السجل الأصلي `value`، وقاموسي القراءة فقط `parsed_values` و`field_results`، إضافة إلى الحالة والأخطاء والتحذيرات المجمعة. المفاتيح غير المعروفة تحذيرات افتراضيًا؛ استخدم `reject_unknown_fields=True` لتحويلها إلى أخطاء. لا يجري هذا الإصدار تحققًا تكراريًا للسجلات المتداخلة.

## السلوك غير الإتلافي وحدود النطاق

لا يقص مِعيار القيم المدخلة ولا يطبعها ولا يستبدلها أثناء التحقق. تعاد القيم المحللة والاقتراحات بصورة منفصلة ليقرر التطبيق ما يناسبه. ولا تخمّن المكتبة قواعد هويات الدول أو أرقام الهواتف أو العناوين أو النماذج الحكومية؛ فالقواعد الإقليمية تحتاج إلى مواصفات رسمية موثوقة.
