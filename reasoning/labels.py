"""COCO display vocabulary. Keep canonical English labels inside model contracts."""

ARABIC = dict(
    zip(
        (
            "person|bicycle|car|motorcycle|airplane|bus|train|truck|boat|traffic light|fire hydrant|stop sign|parking meter|bench|"
            "bird|cat|dog|horse|sheep|cow|elephant|bear|zebra|giraffe|backpack|umbrella|handbag|tie|suitcase|frisbee|skis|"
            "snowboard|sports ball|kite|baseball bat|baseball glove|skateboard|surfboard|tennis racket|bottle|wine glass|cup|"
            "fork|knife|spoon|bowl|banana|apple|sandwich|orange|broccoli|carrot|hot dog|pizza|donut|cake|chair|couch|"
            "potted plant|bed|dining table|toilet|tv|laptop|mouse|remote|keyboard|cell phone|microwave|oven|toaster|sink|"
            "refrigerator|book|clock|vase|scissors|teddy bear|hair drier|toothbrush"
        ).split("|"),
        (
            "شخص|دراجة هوائية|سيارة|دراجة نارية|طائرة|حافلة|قطار|شاحنة|قارب|إشارة مرور|صنبور إطفاء|علامة توقف|عداد انتظار|مقعد|"
            "طائر|قطة|كلب|حصان|خروف|بقرة|فيل|دب|حمار وحشي|زرافة|حقيبة ظهر|مظلة|حقيبة يد|ربطة عنق|حقيبة سفر|قرص طائر|زلاجات|"
            "لوح تزلج على الثلج|كرة|طائرة ورقية|مضرب بيسبول|قفاز بيسبول|لوح تزلج|لوح ركوب الأمواج|مضرب تنس|زجاجة|كأس|كوب|"
            "شوكة|سكين|ملعقة|وعاء|موزة|تفاحة|شطيرة|برتقالة|بروكلي|جزرة|شطيرة نقانق|بيتزا|دونات|كعكة|كرسي|أريكة|"
            "نبات في أصيص|سرير|طاولة طعام|مرحاض|تلفاز|حاسوب محمول|فأرة حاسوب|جهاز تحكم|لوحة مفاتيح|هاتف محمول|ميكروويف|فرن|محمصة|حوض|"
            "ثلاجة|كتاب|ساعة|مزهرية|مقص|دب محشو|مجفف شعر|فرشاة أسنان"
        ).split("|"),
        strict=True,
    )
)

ARABIC["pedestrian crossing"] = "ممر مشاة"


def label(name, language):
    name = name.replace("_", " ")
    return ARABIC.get(name, "جسم") if language == "ar" else name
