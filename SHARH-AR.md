# شرح بالعامية المصرية

## المشكلة ببساطة

الدهب في العالم بيتسعّر بالدولار للأونصة، وفي مصر بيتباع بالجنيه للجرام. الرقمين دول عمرهم ما بيقفوا جنب بعض في مكان واحد، فلو حد قالك الجرام بـ 6200 جنيه، إنت مش عارف ده غالي ولا عادل ولا إيه بالظبط.

الأداة دي بتحسب قيمة الدهب نفسه (الـ fair value) من السعر العالمي، ولو إديتلها سعر المحل بتقولك الفرق كام في المية.

## الحسبة (المعادلة قبل الكود)

1. **الأونصة** مش جرام. الأونصة الواحدة فيها `31.1034768` جرام، وده رقم ثابت لازم تحفظه.
2. سعر الجرام الصافي بالدولار = سعر الأونصة ÷ 31.1034768.
3. العيار هو نسبة من الدهب الصافي: 24 عيار = صافي 100%، و21 عيار = 21÷24 = 0.875.
4. نحوّل الجنيه: نضرب في سعر الدولار بالجنيه.

يعني: `سعر الجرام بالجنيه = (سعر الأونصة ÷ 31.1034768) × (العيار ÷ 24) × سعر الدولار`

## `gold.py` سطر بسطر

### الاستيراد والثوابت

```python
import argparse
import json
import urllib.request

OUNCE_IN_GRAMS = 31.1034768
KARATS = (24, 21, 18, 14)
SPOT_URL = "https://api.gold-api.com/price/XAU"
FX_URL = "https://open.er-api.com/v6/latest/USD"
```

- `urllib.request` هي الـ HTTP client بتاعة الـ standard library، يعني مفيش `requests` ولا `pip install`.
- `OUNCE_IN_GRAMS` ثابت فيزيائي، مكتوب بحروف كبيرة لأنه **constant** مش هيتغير.
- `KARATS` هي العيارات اللي بنعرضها. الـ tuple دي كمان بتتستخدم كـ `choices` في الـ CLI، فلو المستخدم كتب 22 الـ argparse يرفضه لوحده.

### دالة التنزيل

```python
def fetch_json(url, timeout=30):
    request = urllib.request.Request(url, headers={"User-Agent": "egypt-gold-gram"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)
```

- دالة واحدة بتخدم المصدرين، وده اللي بيمنع تكرار الكود.
- `headers` فيها `User-Agent`: بعض الـ APIs بترفض الطلبات اللي من غير اسم.
- `timeout` مهم: من غيرها السكربت ممكن يعلّق للأبد لو الشبكة واقفة.
- `json.load(response)` بتحوّل الرد لـ **dict** على طول، من غير ما نقرا نص ونجمّعه.

### قراءة المصدرين

```python
def spot_usd_per_ounce():
    data = fetch_json(SPOT_URL)
    return float(data["price"]), data["updatedAt"]


def usd_to_egp():
    data = fetch_json(FX_URL)
    return float(data["rates"]["EGP"]), data["time_last_update_utc"]
```

- كل دالة بترجع **tuple** فيها الرقم ووقت تحديثه. الوقت مش زينة: سعر من غير تاريخ هو رقم مجهول الصلاحية.
- `float(...)` تحويل صريح لأن بعض الـ APIs بترجّع الرقم كنص، والتحويل هنا بيخلي أي مشكلة تظهر في أول الكود مش في وسط الحسبة.

### الحسبة نفسها

```python
def gram_price_egp(spot_usd_per_oz, usd_egp, karat=24):
    if not 1 <= karat <= 24:
        raise ValueError("karat must be between 1 and 24")
    pure_gram_usd = spot_usd_per_oz / OUNCE_IN_GRAMS
    return pure_gram_usd * (karat / 24) * usd_egp
```

- الدالة **pure**: بتاخد الأرقام كباراميترات وبترجع رقم، مفيش شبكة ولا طباعة. ده اللي بيخليها قابلة للاختبار في سطر واحد.
- `raise ValueError` بدل ما نرجّع رقم غلط: عيار 0 أو 25 مالوش معنى، والأفضل نوقف.
- السطرين اللي بعدها هما المعادلة اللي شرحناها فوق بالحرف.

### الفرق بين سعر المحل والقيمة العادلة

```python
def premium(shop_price_egp, fair_price_egp):
    if fair_price_egp <= 0:
        raise ValueError("fair price must be positive")
    difference = shop_price_egp - fair_price_egp
    return difference, difference / fair_price_egp * 100
```

- بترجع الفرق بالجنيه **و** النسبة المئوية، لأن الاتنين بيفرقوا في القرار: 500 جنيه فرق في جرام بـ 2000 حاجة، وفي جرام بـ 6000 حاجة تانية.
- القسمة على `fair_price_egp` محمية بشرط، علشان ما يحصلش **division by zero**.

### الـ CLI

```python
parser.add_argument("--karat", type=int, choices=KARATS, help="show one karat only")
parser.add_argument("--shop-price", type=float, metavar="EGP", help="a shop's price per gram to compare")
parser.add_argument("--json", action="store_true", help="print the result as JSON")
```

- `choices=KARATS` بتخلي الـ argparse يعرض رسالة واضحة بدل ما الحسبة تطلع غلط.
- `action="store_true"` معناها `--json` **flag**: موجود أو مش موجود، مش بياخد قيمة.
- `result` dict واحد بيتجمع الأول، وبعدين بيتطبع إما JSON أو جدول. نفس الحسبة، شكلين عرض، من غير تكرار.

```python
    print("Fair value of the metal only. Shops add a premium, and making charges")
    print("on jewellery are separate. This is not the price on any counter.")
```

- السطرين دول مقصودين. الأداة بتحسب قيمة المعدن، والمحل بيحط هامشه، والمشغولية على الدهب المشغول حاجة تانية خالص. أمانة الكود إنه يقول حدوده، مش يسيب الناس تفتكره سعر السوق.

## الـ tests

`test_gold.py` بيختبر الحسبة من غير شبكة:

- بيبدأ من حالة نظيفة: لو سعر الأونصة بالدولار = `31.1034768` بالظبط، يبقى الجرام الصافي = 1 دولار، وساعتها سعر الدولار لوحده هو الناتج. كده الاختبار بيتحقق من التحويل نفسه مش من أرقام السوق.
- العيارات: 21 = 0.875 من الصافي، و18 = 0.75.
- عيار غلط لازم يرمي `ValueError`، باستخدام `assertRaises`.
- الـ premium بيتختبر في الاتجاهين: محل أغلى، ومحل أرخص.

## الفقرة اللي تقولها بصوت عالي

> الدهب بيتسعّر في العالم بالدولار للأونصة، وفي مصر بيتباع بالجنيه للجرام، ومحدش بيوريك الرقمين جنب بعض. الأداة دي بتجيب السعر العالمي وسعر الدولار من مصدرين مجانيين، وتحوّلهم لسعر الجرام بالجنيه لكل عيار، ولو إديتها سعر المحل بتقولك الفرق كام في المية. الحسبة كلها معادلة واحدة: الأونصة 31.1034768 جرام، والعيار نسبة من 24، والفرق بين سعر المحل والقيمة العادلة هو هامش التاجر. وفيها اختبارات بتشتغل من غير إنترنت، وبتقولك صريح إن الرقم ده قيمة المعدن مش سعر الكاونتر.
