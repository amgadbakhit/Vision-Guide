from html import escape
from urllib.parse import quote
import streamlit as st

from interface.controls import go, t, ar, TITLES
from interface.widgets import heading, panel, table
from interface.runtime import hardware
from config import inventory, DETECTORS, DEPTH
from interface.theme import icon


def illustration():
    """A schematic streetscape. No model predictions or numerical claims."""
    windows = "".join(
        f'<path d="M{x} {y}h6"/>'
        for x in range(43, 406, 16)
        for y in range(82, 151, 17)
        if x < 116 or x > 328
    )
    svg = f"""<svg viewBox="0 0 440 220" aria-hidden="true" fill="none" xmlns="http://www.w3.org/2000/svg">
    <defs><pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse">
    <circle cx="4" cy="4" r=".9" fill="#70cfef" opacity=".37"/></pattern></defs>
    <rect width="440" height="220" fill="url(#dots)"/>
    <g stroke="#4082a9" opacity=".62"><path fill="#194565" d="M20 164V70h55V33h48v131h17V91h46v73h47V65h47V48h37v116h8V66h43V43h39v121Z"/>
    <g stroke-width="4">{windows}</g>
    <path d="M0 165h440M22 181h380M110 220l73-55m169 55-73-55M60 200h317"/>
    <path stroke-width="7" d="M167 192h23m14 0h23m14 0h23m14 0h23"/></g>
    <g stroke="#9ae1ff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
    <path fill="#20567d" d="M187 146l7-19 21-5 22-24h46l24 24 27 7 6 18v10H187Z"/>
    <path fill="#122e4a" d="M226 122l16-18h37l18 18Z"/><path d="M259 104v18m66 16h10m-140 1h7"/>
    <circle fill="#16334e" cx="216" cy="156" r="13"/><circle fill="#16334e" cx="310" cy="156" r="13"/></g>
    <g fill="#74efe1" stroke="#74efe1" stroke-linecap="round" stroke-linejoin="round">
    <circle cx="122" cy="79" r="10"/><path fill="none" stroke-width="10" d="M120 99l-8 35-15 31m24-37 16 14 9 23M119 98l18 20 14-2M116 98l-17 9-5 18"/>
    <path stroke-width="9" d="M117 97l-5 27h12l2-22Z"/></g>
    <path stroke="#3debd0" stroke-width="1.6" d="M80 57h84v120H80z"/><path stroke="#66caff" stroke-width="1.6" d="M177 89h174v88H177z"/>
    <path stroke="#a3f9ee" stroke-width="3" d="M57 50V29h23m280 0h23v21M57 175v20h23m280 0h23v-20"/>
    <path stroke="#3ce6d7" stroke-width="1.2" d="M34 114h376"/></svg>"""
    return f'<img alt="" src="data:image/svg+xml,{quote(svg)}">'


def dashboard():
    st.html(
        f"""<div class="vg hero"><div><span class="overline">{t("Vision Guide  /  Overview","دليل الرؤية  /  نظرة عامة")}</span>
        <h1>{t("Explore your surroundings","اكتشف ما حولك")}</h1>
        <p>{t("Identify objects, see what’s closer and follow movement in a photo, video or live camera feed.",
             "تعرّف على الأجسام وحدّد الأقرب إليك وتابع الحركة في الصور والفيديو والبث المباشر.")}</p>
        </div>{illustration()}</div>"""
    )
    heading(t("Start an analysis", "ابدأ التحليل"))
    actions = [
        (
            "image",
            "",
            t("Image", "صورة"),
            t(
                "Locate objects and compare their relative depth.",
                "حدّد مواقع الأجسام وقارن العمق النسبي بينها.",
            ),
            t("Analyze image", "تحليل صورة"),
        ),
        (
            "video",
            "blue",
            t("Video", "فيديو"),
            t(
                "Follow objects and save a video with tracking labels.",
                "تتبّع الأجسام واحفظ الفيديو مع علامات التتبّع.",
            ),
            t("Analyze video", "تحليل فيديو"),
        ),
        (
            "camera",
            "indigo",
            t("Live camera", "كاميرا مباشرة"),
            t(
                "Get scene descriptions as your camera moves.",
                "احصل على وصف للمشهد أثناء تحريك الكاميرا.",
            ),
            t("Open live camera", "فتح الكاميرا"),
        ),
    ]
    for i, (col, (symbol, color, title, desc, label)) in enumerate(
        zip(st.columns(3), actions), 1
    ):
        with col, st.container(key=f"action{i}", border=True):
            st.html(
                f'<div class="vg"><div class="row"><span class="tile {color}">{icon(symbol)}</span><h3>{title}</h3></div><p class="desc">{desc}</p></div>'
            )
            st.button(
                label,
                type="primary" if i == 1 else "secondary",
                width="stretch",
                icon=":material/arrow_back:" if ar() else ":material/arrow_forward:",
                icon_position="right",
                on_click=go,
                args=(i,),
            )
    left, right = st.columns([1, 1.15])
    with left, panel("status"):
        files = inventory()
        rows = [
            (
                "layers",
                t("Detection files", "ملفات التعرّف"),
                f"{sum(files[m] for m in DETECTORS)} / {len(DETECTORS)}",
            ),
            ("layers", t("Depth files", "ملفات العمق"), f"{sum(files[m] for m in DEPTH)} / 2"),
            ("chip", t("Hardware", "الجهاز"), hardware()),
        ]
        lines = "".join(
            f'<div class="split line"><span class="row">{icon(k)}{label}</span><bdi>{escape(value)}</bdi></div>'
            for k, label, value in rows
        )
        st.html(
            f'<div class="vg"><div class="split"><h2>{t("System status","حالة النظام")}</h2><span class="tag">{t("Local app","تشغيل محلي")}</span></div>{lines}</div>'
        )
        if not all(files.values()):
            st.warning(
                t(
                    "Some model files are missing. Check Model configuration.",
                    "بعض ملفات النماذج مفقودة. راجع إعدادات النماذج.",
                )
            )
    with right, panel("history"):
        heading(t("Recent analyses", "أحدث التحليلات"))
        recent = st.session_state.get("recent", [])
        if recent:
            table(
                [t("Source", "المصدر"), t("File", "الملف"), t("Time", "الوقت")],
                [(t(*TITLES[i]), name, when) for i, name, when in recent],
            )
        else:
            st.html(
                f'<div class="vg row">{icon("clock")}<p>{t("Your completed analyses will appear here during this session.","ستظهر التحليلات المكتملة هنا خلال هذه الجلسة.")}</p></div>'
            )
        st.button(
            t("Compare detection models", "مقارنة نماذج التعرّف"),
            icon=":material/bar_chart:",
            on_click=go,
            args=(4,),
        )
