from html import escape
import streamlit as st
from interface.controls import t, TITLES, NAV_PAGES


def panel(name):
    return st.container(key="panel_" + name, border=True)


def title(description):
    name = t(*TITLES[NAV_PAGES.index(st.session_state.vg_page)])
    st.html(
        f'<div class="vg"><span class="overline">Vision Guide</span><h1>{name}</h1><p>{description}</p></div>'
    )


def heading(name):
    st.html(f'<div class="vg"><h2>{escape(name)}</h2></div>')


def table(headers, rows):
    def row(items, tag):
        return (
            "<tr>"
            + "".join(f"<{tag}><bdi>{escape(str(v))}</bdi></{tag}>" for v in items)
            + "</tr>"
        )

    st.html(
        '<div class="vg table" tabindex="0"><table><thead>'
        + row(headers, "th")
        + "</thead><tbody>"
        + "".join(row(items, "td") for items in rows)
        + "</tbody></table></div>"
    )


def stats(items):
    cells = "".join(
        f"<div><small>{escape(label)}</small><strong><bdi>{escape(str(value))}</bdi></strong></div>"
        for label, value in items
    )
    st.html(f'<div class="vg"><div class="stats">{cells}</div></div>')


def failure(exc):
    if isinstance(exc, FileNotFoundError):
        message = t(
            "A model file is missing. Check the paths in Model configuration or choose another model.",
            "ملف النموذج مفقود. راجع المسارات في إعدادات النماذج أو اختر نموذجًا آخر.",
        )
    elif isinstance(exc, ValueError):
        message = t(
            "This file could not be processed. Try a smaller file in a supported format.",
            "تعذّرت معالجة الملف. جرّب ملفًا أصغر بصيغة مدعومة.",
        )
    elif isinstance(exc, ImportError) or "import" in str(exc) or "module" in str(exc):
        message = t(
            "A required package is missing. Start with run.bat and check the installation guide.",
            "تنقص إحدى المكتبات. شغّل التطبيق من run.bat وراجع دليل التثبيت.",
        )
    else:
        message = t(
            "Analysis could not finish. Try automatic processing, a smaller input or turn off depth.",
            "تعذّر إكمال التحليل. جرّب المعالج التلقائي أو ملفًا أصغر أو أوقف العمق.",
        )
    st.error(message)
    with st.expander(t("Technical details", "التفاصيل التقنية")):
        st.code(str(exc), language=None, wrap_lines=True)
