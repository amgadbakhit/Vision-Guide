import sys
import streamlit as st
from interface.controls import options, preference, t
from interface.widgets import heading, panel, table, title, failure
from interface.runtime import Session, hardware
from config import ROOT, FILES, DEPTH, DETECTORS, inventory


def model_files():
    heading(t("Local model files", "ملفات النماذج المحلية"))
    files = inventory()
    table(
        [t("Model", "النموذج"), t("File status", "حالة الملف")],
        [
            (name, t("Present", "موجود") if files[key] else t("Missing", "مفقود"))
            for key, name in (DETECTORS | DEPTH).items()
        ],
    )
    st.caption(
        t(
            "File presence is checked here. Run a model check to verify processing.",
            "يعرض الجدول حالة الملفات. اختبر النماذج للتأكد من إمكانية التشغيل.",
        )
    )
    st.write(t("Detected hardware", "الأجهزة المكتشفة") + " · " + hardware())
    with st.expander(t("File locations", "مواقع الملفات")):
        st.code(
            "\n".join(str(path.relative_to(ROOT)) for path in FILES.values()),
            language=None,
            wrap_lines=True,
        )


def configuration():
    title(
        t(
            "Choose the defaults for this session. Changes apply to the next analysis.",
            "اختر الإعدادات الافتراضية لهذه الجلسة. تسري التغييرات على التحليل التالي.",
        )
    )
    left, right = st.columns(2)
    with left, panel("defaults"):
        heading(t("Analysis defaults", "إعدادات التحليل"))
        opts = options(configure=True)
        with st.expander(t("Developer testing", "اختبارات المطورين")):
            # Keep stored values stable and bind labels to this render's language.
            mode_labels = {
                "Real Models Mode": t("Real Models Mode", "نماذج فعلية"),
                "Demo / Mock Mode": t("Demo / Mock Mode", "محاكاة للاختبار"),
            }
            preference(
                "vg_provider_mode",
                st.radio,
                t("Data source", "مصدر البيانات"),
                list(mode_labels),
                format_func=mode_labels.__getitem__,
            )
            st.caption(
                t(
                    "Simulation is only for testing the interface.",
                    "المحاكاة لاختبار الواجهة فقط.",
                )
            )
        if st.button(
            t("Check selected models", "اختبار النماذج المحددة"),
            type="primary",
            width="stretch",
            icon=":material/check_circle:",
            disabled=opts.mock,
        ):
            try:
                import numpy as np

                with st.spinner(t("Running a test frame…", "جارٍ تحليل إطار اختباري…")):
                    session = Session(opts)
                    session.run(np.zeros((320, 480, 3), dtype=np.uint8))
                st.success(
                    t("Test frame processed", "تم تحليل الإطار الاختباري")
                    + " · "
                    + session.device.upper()
                )
            except Exception as exc:
                failure(exc)
    with right, panel("files"):
        model_files()


def settings():
    title(
        t(
            "Personalize guidance and review how Vision Guide works.",
            "خصّص الإرشادات وتعرّف على طريقة عمل دليل الرؤية.",
        )
    )
    left, right = st.columns(2)
    with left, panel("prefs"):
        heading(t("Language & voice", "اللغة والصوت"))
        st.button(
            t("Switch to Arabic · العربية", "التبديل إلى الإنجليزية · English"),
            width="stretch",
            on_click=st.session_state.update,
            args=({"vg_language_label": t("العربية", "English")},),
            icon=":material/language:",
        )
        preference("voice", st.toggle, t("Spoken camera guidance", "الإرشادات الصوتية للكاميرا"))
        st.caption(
            t(
                "Arabic Scene Guidance requires internet. English uses a local voice.",
                "تتطلب قراءة إرشادات المشهد بالعربية اتصالًا بالإنترنت. تستخدم الإنجليزية صوتًا محليًا.",
            )
        )
        heading(t("About Vision Guide", "عن دليل الرؤية"))
        st.write(
            t(
                "This graduation project combines object detection, relative depth and motion tracking. Analysis runs on the computer hosting this app.",
                "يجمع مشروع التخرج بين التعرّف على الأجسام وتقدير العمق النسبي وتتبّع الحركة. يعمل التحليل على الجهاز المستضيف للتطبيق.",
            )
        )
        st.info(
            t(
                "Results may miss objects. Depth compares parts of the scene and cannot establish distance in metres or a clear path.",
                "قد لا يكتشف التحليل جميع الأجسام. العمق نسبي ولا يحدّد المسافة بالأمتار أو سلامة الطريق.",
            )
        )
        st.caption(f"Streamlit {st.__version__}  ·  Python {sys.version.split()[0]}")
    with right, panel("about"):
        model_files()
