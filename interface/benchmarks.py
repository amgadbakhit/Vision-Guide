"""Show historical experiments with their own protocols and units."""

import csv
import json
import streamlit as st
from config import RESULTS, DETECTORS
from interface.controls import t
from interface.widgets import heading, table


def local_rows():
    path = RESULTS / "detection/local_quadro_p4000_benchmark.md"
    if path.exists():
        for line in path.read_text(encoding="utf8").splitlines():
            if line.startswith("| **"):
                cells = [s.strip(" *`") for s in line.strip("|").split("|")]
                yield [cells[0], *cells[4:8]]


def benchmarks():
    heading(t("Dataset evaluation", "تقييم مجموعة البيانات") + " · COCO val2017")
    st.caption(
        t(
            "5,000 images · Tesla T4 · AP and AR at confidence 0.001. Speed measured at 0.35.",
            "٥٠٠٠ صورة · Tesla T4 · حد الثقة ٠٫٠٠١ لتقييم الدقة والاسترجاع و٠٫٣٥ لقياس السرعة.",
        )
    )
    path = RESULTS / "coco/final_model_comparison.csv"
    if path.exists():
        fields = (
            "model",
            "AP_50_95",
            "AP_50",
            "AP_75",
            "AR_maxDets_100",
            "e2e_mean_latency_ms",
            "e2e_fps",
            "inference_peak_vram_mb",
        )
        with path.open(encoding="utf-8-sig", newline="") as handle:
            rows = [[row[key] for key in fields] for row in csv.DictReader(handle)]
        table(
            [
                t("Model", "النموذج"),
                "AP 50–95",
                "AP 50",
                "AP 75",
                "AR 100",
                "ms",
                "FPS",
                "GPU MB",
            ],
            rows,
        )
        st.caption(
            t(
                "Precision, recall and F1 at 35% confidence were unavailable in the delivery.",
                "الدقة والاسترجاع ودرجة F1 عند ثقة ٣٥٪ غير متاحة في نتائج الفريق.",
            )
        )
    else:
        st.warning(t("Dataset report missing.", "تقرير مجموعة البيانات مفقود."))

    heading("Faster R-CNN · " + t("Checkpoint validation", "نتائج التحقق المحفوظة"))
    path = RESULTS / "fasterrcnn.json"
    if path.exists():
        saved = json.loads(path.read_text(encoding="utf8"))
        table(
            ["Epoch", "mAP 50", "mAP 50–95"],
            [[saved["epoch"], f'{saved["val_mAP50_pct"]}%', f'{saved["val_mAP50_95_pct"]}%']],
        )
        st.caption(
            t(
                "18 foreground classes · Resize limits 640 and 800 px. The checkpoint omits dataset identity, split size and evaluation settings. These scores cannot be ranked against COCO.",
                "١٨ فئة بخلاف الخلفية · حدّا تغيير الحجم ٦٤٠ و٨٠٠ بكسل. اسم البيانات وحجم عينة التحقق وتفاصيل التقييم غير مسجلة. لا تصح المقارنة المباشرة مع COCO.",
            )
        )
    else:
        st.warning(t("Checkpoint report missing.", "تقرير التحقق غير موجود."))
    with st.expander(t("Local benchmark · Quadro P4000", "اختبار محلي · Quadro P4000")):
        st.caption(
            t(
                "Original benchmark · Four local photos · 35% confidence",
                "الاختبار الأصلي · أربع صور محلية · ثقة ٣٥٪",
            )
        )
        table(
            [t("Model", "النموذج"), "ms", "FPS", "GPU MB", t("Load (s)", "التحميل (ث)")],
            local_rows(),
        )
        path = RESULTS / "same_image.json"
        if path.exists():
            data = json.loads(path.read_text(encoding="utf8"))
            st.caption(
                t(
                    "Separate single-image test · One timed prediction after warm-up · 35% confidence",
                    "تجربة مستقلة على صورة واحدة · قياس واحد بعد الإحماء · ثقة ٣٥٪",
                )
                + " · "
                + data["image"]
            )
            table(
                [t("Model", "النموذج"), t("Objects", "الأجسام"), "ms"],
                [
                    [DETECTORS[key], row["count"], row["milliseconds"]]
                    for key, row in data["models"].items()
                ],
            )
