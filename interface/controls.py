"""One persistent preferences record with transient, page-specific widget keys."""

import streamlit as st
from interface.theme import icon
from config import DEFAULTS, DEFAULT_MODEL, Options, DETECTORS, DEPTH, TRACKERS

NAV_PAGES = [
    "Overview Dashboard",
    "Image Analysis",
    "Video Analysis",
    "Live Camera",
    "Model Comparison",
    "Model Configuration",
    "Settings / About",
]
TITLES = [
    ("Overview", "نظرة عامة"),
    ("Image analysis", "تحليل الصور"),
    ("Video analysis", "تحليل الفيديو"),
    ("Live camera", "الكاميرا المباشرة"),
    ("Model comparison", "مقارنة النماذج"),
    ("Model configuration", "إعدادات النماذج"),
    ("Settings & about", "الإعدادات والمعلومات"),
]


def ar():
    return st.session_state.get("vg_language_label", "English") == "العربية"


def t(en, arabic):
    return arabic if ar() else en


def go(index):
    st.session_state.vg_page = NAV_PAGES[index]


def _save(name, key, choices):
    value = st.session_state[key]
    # A pending browser event can still contain a label in the previous language.
    if choices is None or value in choices:
        st.session_state._vg_persisted_cfg[name] = value


def preference(name, widget, label, *args, prefix="", **kw):
    key = prefix + name
    choices = args[0] if "format_func" in kw else None
    refresh = choices is not None and st.session_state.get("_refresh_labels", False)
    if (
        refresh
        or key not in st.session_state
        or (choices is not None and st.session_state[key] not in choices)
    ):
        st.session_state[key] = st.session_state._vg_persisted_cfg[name]
    return widget(label, *args, key=key, on_change=_save, args=(name, key, choices), **kw)


def sidebar():
    cfg = st.session_state.setdefault("_vg_persisted_cfg", DEFAULTS.copy())
    # Streamlit radios and selectboxes exchange formatted strings. Send the
    # current selection again when the browser needs a new translated value.
    rtl = ar()
    st.session_state["_refresh_labels"] = st.session_state.get("_vg_rtl", rtl) != rtl
    st.session_state["_vg_rtl"] = rtl
    if st.session_state["_refresh_labels"]:
        st.session_state["vg_page"] = st.session_state.get("vg_page", NAV_PAGES[0])
    with st.sidebar:
        st.html(f'<div class="brand">{icon("eye")}<b>Vision Guide</b></div>')
        st.html('<div class="rail-label">' + t("Workspace", "مساحة العمل") + "</div>")
        page = st.radio(
            t("Navigation", "التنقل"),
            NAV_PAGES,
            key="vg_page",
            format_func=dict(zip(NAV_PAGES, [t(*pair) for pair in TITLES])).__getitem__,
            label_visibility="collapsed",
        )
        st.html('<div class="rail-label">' + t("Language", "اللغة") + "</div>")
        st.radio(
            "Language / اللغة",
            ["English", "العربية"],
            horizontal=True,
            key="vg_language_label",
            label_visibility="collapsed",
        )
        with st.expander(t("Current setup", "الإعدادات الحالية")):
            if ar():
                st.write(
                    t(
                        "",
                        (
                            "نماذج فعلية"
                            if cfg["vg_provider_mode"] == "Real Models Mode"
                            else "اختبار تجريبي"
                        ),
                    )
                )
                st.write(
                    " · ".join(
                        [
                            DETECTORS[cfg["vg_detection_model"]],
                            DEPTH[cfg["vg_depth_model"]],
                            TRACKERS[cfg["vg_tracker_name"]],
                            cfg["vg_device"].upper(),
                        ]
                    )
                )
            else:
                st.markdown(
                    "**"
                    + cfg["vg_provider_mode"].upper()
                    + "**  \n"
                    + " · ".join(
                        cfg[k]
                        for k in (
                            "vg_detection_model",
                            "vg_depth_model",
                            "vg_tracker_name",
                            "vg_device",
                        )
                    )
                )
    return page


def options(stream=False, compare=False, configure=False):
    cfg = st.session_state._vg_persisted_cfg
    prefix = "" if configure else str(NAV_PAGES.index(st.session_state.vg_page))

    def field(name, widget, label, *args, **kw):
        return preference(name, widget, label, *args, prefix=prefix, **kw)

    if not compare:
        field(
            "vg_detection_model",
            st.selectbox,
            t("Detection model", "نموذج التعرّف"),
            list(DETECTORS),
            format_func={
                m: name + (t(" · Recommended", " · موصى به") if m == DEFAULT_MODEL else "")
                for m, name in DETECTORS.items()
            }.get,
        )
    depth_key = "stream_depth" if stream else "depth"
    if not configure and not compare:
        field(depth_key, st.toggle, t("Show relative depth", "عرض العمق النسبي"))
        st.caption(
            t(
                "Compare what looks closer or farther away.",
                "قارن بين الأجسام الأقرب والأبعد في المشهد.",
            )
        )
    if configure:
        field(
            "stream_depth", st.toggle, t("Depth for video and camera", "العمق للفيديو والكاميرا")
        )
        field("depth", st.toggle, t("Depth for images", "العمق للصور"))
    with st.expander(t("Advanced options", "خيارات متقدمة"), expanded=configure):
        field(
            "confidence",
            st.slider,
            t("Minimum confidence (%)", "أقل نسبة ثقة (%)"),
            5,
            95,
            step=5,
        )
        field(
            "vg_device",
            st.selectbox,
            t("Processor", "المعالج"),
            ["auto", "cpu", "cuda"],
            format_func={
                "auto": t("Automatic", "تلقائي"),
                "cpu": "CPU",
                "cuda": "GPU · CUDA",
            }.get,
        )
        if (cfg[depth_key] and not compare) or configure:
            field(
                "vg_depth_model",
                st.selectbox,
                t("Depth model", "نموذج العمق"),
                list(DEPTH),
                format_func=DEPTH.get,
            )
        if stream or configure:
            field(
                "vg_tracker_name",
                st.selectbox,
                t("Tracking method", "طريقة التتبّع"),
                list(TRACKERS),
                format_func=TRACKERS.get,
            )
    return Options(
        cfg["vg_detection_model"],
        cfg["vg_device"],
        cfg["confidence"] / 100,
        cfg["vg_depth_model"] if (configure or cfg[depth_key]) and not compare else None,
        cfg["vg_tracker_name"] if stream or configure else None,
        cfg["vg_provider_mode"] != "Real Models Mode",
    )
