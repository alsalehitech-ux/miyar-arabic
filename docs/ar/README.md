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

تنبيه: تحويل التاء المربوطة إلى هاء أو الألف المقصورة إلى ياء قد يغيّر الكتابة؛ استخدمه فقط إذا كان مناسبًا لغرضك، مثل إعداد مفاتيح بحث غير معروضة للمستخدم.

إزالة التشكيل تحافظ على الهمزة والمدّة بوصفهما جزءًا من بنية الحرف؛ إذا أردت توحيد الألف المهموزة إلى ألف مجردة، فعّل `normalize_alef=True` صراحةً.

## الأرقام

تدعم \`to_western_digits\` مجموعتين: الأرقام العربية الهندية (٠–٩) والأرقام العربية الهندية الممتدة المستخدمة في الفارسية (۰–۹)، وتحولهما إلى الأرقام الغربية (0–9). أما \`to_eastern_arabic_digits\` فتحول الأرقام الغربية إلى المجموعة العربية الهندية (٠–٩) فقط.

```python
from miyar import to_western_digits, to_eastern_arabic_digits

to_western_digits("رقم ١٢٣")       # رقم 123
to_eastern_arabic_digits("رقم 123") # رقم ١٢٣
```

## التحقق من المدخلات

```python
from miyar import validate_text

result = validate_text("مرحبا", required=True, min_length=2, max_length=40)
if not result.is_valid:
    print(result.errors)
```

طول النص محسوب بوحدات Unicode code points، وليس بعدد المحارف المرئية المركبة.

## الاختبارات محليًا

```bash
python -m pip install -e ".[dev]"
python -m pytest
```
