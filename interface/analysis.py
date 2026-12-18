"""File workflows with explicit execution and results tied to input and options."""

from datetime import datetime
from statistics import mean
import streamlit as st
from interface.controls import t, options
from interface.display import draw_detections
from interface.results import details, language, photo_result
from interface.widgets import title, heading, stats, panel, table, failure
from config import DETECTORS
from interface.runtime import Session, compare
from interface.media import process_video, read_image
from interface.benchmarks import benchmarks


def remember(index, name):
    recent = st.session_state.get("recent", [])
    st.session_state.recent = [(index, name, datetime.now().strftime("%H:%M"))] + recent[:4]


def _input(kind):
    is_video = kind == "video"
    heading(t("Choose a video", "اختر فيديو") if is_video else t("Choose an image", "اختر صورة"))
    formats = ["mp4", "mov", "avi", "mkv", "webm"] if is_video else ["png", "jpg", "jpeg", "webp"]
    size = 200 if is_video else 20
    st.caption(
        t("Drag a file here or browse your device.", "اسحب الملف هنا أو اختره من جهازك.")
        + "  ·  "
        + ", ".join(formats).upper()
        + f"  ·  {size} MB"
    )
    file = st.file_uploader(
        t("Upload file", "رفع ملف"),
        type=formats,
        key=kind + "_upload",
        max_upload_size=size,
        label_visibility="collapsed",
    )
    if file is None:
        return None, None
    if is_video:
        st.video(file, format="video/webm" if file.name.lower().endswith("webm") else "video/mp4")
        st.caption(
            t(
                "For browser preview, use H.264 MP4. Other formats may only play after processing.",
                "للمعاينة في المتصفح استخدم فيديو MP4 بترميز H.264. قد تعمل الصيغ الأخرى بعد التحليل فقط.",
            )
        )
        return file, None
    try:
        frame = read_image(file)
    except Exception as exc:
        failure(ValueError(str(exc)))
        return None, None
    st.image(frame, channels="BGR", width="stretch")
    st.caption(t("Analysis size", "حجم التحليل") + f"  ·  {frame.shape[1]} × {frame.shape[0]} px")
    return file, frame


def _saved(kind, file, opts, *extra):
    key = (getattr(file, "file_id", None), opts, *extra)
    state = st.session_state
    if state.get(kind + "_key") != key:
        state.pop(kind + "_result", None)
        state[kind + "_key"] = key
    return state.get(kind + "_result")


def _start(file, caption=None):
    return st.button(
        caption or t("Analyze", "تحليل"),
        type="primary",
        width="stretch",
        disabled=file is None,
        icon=":material/center_focus_strong:",
    )


def image():
    title(
        t(
            "Upload a photo to locate objects and compare their depth.",
            "ارفع صورة لتحديد مواقع الأجسام ومقارنة عمقها.",
        )
    )
    left, right = st.columns([1.4, 1])
    with left, panel("source"):
        file, frame = _input("image")
    with right, panel("options"):
        heading(t("Analysis options", "خيارات التحليل"))
        opts = options()
        result = _saved("image", file, opts)
        if _start(file):
            try:
                with st.spinner(
                    t(
                        "Finding objects and analyzing the scene…",
                        "جارٍ اكتشاف الأجسام وتحليل المشهد…",
                    )
                ):
                    result = Session(opts).run(frame)
                st.session_state.image_result = result
                if not opts.mock:
                    remember(1, file.name)
            except Exception as exc:
                failure(exc)
    if result is not None:
        photo_result(frame, result)


def video():
    title(
        t(
            "Track movement frame by frame and save a labeled video.",
            "تتبّع الحركة إطارًا بإطار واحفظ الفيديو بعلامات التتبّع.",
        )
    )
    left, right = st.columns([1.4, 1])
    with left, panel("source"):
        file, _ = _input("video")
    with right, panel("options"):
        heading(t("Analysis options", "خيارات التحليل"))
        opts = options(stream=True)
        stride, limit = 1, 0
        with st.expander(t("Clip length & sampling", "طول المقطع وأخذ العينات")):
            stride = st.slider(
                t("Analyze every Nth frame", "تحليل إطار كل عدد من الإطارات"), 1, 5, 1
            )
            limit = st.number_input(
                t("Frames to process (0 for all)", "عدد الإطارات (صفر لتحليل الكل)"), 0, 100000, 0
            )
        st.caption(
            t(
                "All frames by default. Export is a silent MP4 up to 1280 px on its longest side.",
                "تُحلّل جميع الإطارات افتراضيًا. يُحفظ الفيديو بصيغة MP4 دون صوت وبحد أقصى ١٢٨٠ بكسل للضلع الأطول.",
            )
        )
        clip = _saved("video", file, opts, stride, limit)
        if _start(file, t("Start analysis", "بدء التحليل")):
            bar = st.progress(0.0, text=t("Preparing models…", "جارٍ تجهيز النماذج…"))

            def progress(fraction, count):
                bar.progress(
                    fraction, text=f"{count} " + t("frames processed", "إطارًا تمت معالجته")
                )

            try:
                clip = process_video(file, opts, progress, language(), stride, limit)
                st.session_state.video_result = clip
                if not opts.mock:
                    remember(2, file.name)
            except Exception as exc:
                bar.empty()
                failure(exc)
    if clip:
        with panel("export"):
            heading(t("Processed video", "الفيديو بعد المعالجة"))
            stats(
                [
                    (t("Frames", "الإطارات"), clip.frames),
                    (t("Distinct track IDs", "معرّفات التتبّع"), clip.tracks),
                    (t("Mean processing time", "متوسط وقت المعالجة"), f"{clip.mean_ms:.1f} ms"),
                ]
            )
            st.video(clip.data)
            st.download_button(
                t("Download video", "تنزيل الفيديو"),
                clip.data,
                "vision-guide.mp4",
                "video/mp4",
                icon=":material/download:",
                on_click="ignore",
            )
            if clip.language != language():
                st.caption(
                    t(
                        "Run again for English video labels.",
                        "أعد التحليل لتظهر التسميات بالعربية داخل الفيديو.",
                    )
                )
        heading(t("Last analyzed frame", "آخر إطار تم تحليله"))
        details(clip.last, clip.motion)


def comparison():
    title(
        t(
            "Run four detectors on the same image, or review the team’s dataset results below.",
            "قارن أربعة نماذج على صورة واحدة أو راجع نتائج التقييم على مجموعة البيانات أدناه.",
        )
    )
    left, right = st.columns([1.4, 1])
    with left, panel("source"):
        file, frame = _input("compare")
    with right, panel("options"):
        heading(t("Single image", "صورة واحدة"))
        st.write(" · ".join(DETECTORS.values()))
        opts = options(compare=True)
        results = _saved("compare", file, opts)
        if opts.mock:
            st.info(
                t(
                    "Turn off simulation in Model configuration to compare real models.",
                    "أوقف المحاكاة في إعدادات النماذج لمقارنة النماذج الفعلية.",
                )
            )
        elif _start(file, t("Compare models", "مقارنة النماذج")):
            bar = st.progress(0.0)
            results = compare(
                frame, opts, lambda i, key: bar.progress(i / len(DETECTORS), text=DETECTORS[key])
            )
            st.session_state.compare_result = results
            bar.empty()
            if any(not isinstance(v, str) for v in results.values()):
                remember(4, file.name)
    if results:
        with panel("measured"):
            heading(t("This image", "نتائج هذه الصورة"))
            rows = []
            for col, (key, val) in zip(st.columns(len(DETECTORS)), results.items()):
                with col:
                    st.write(DETECTORS[key])
                    if isinstance(val, str):
                        failure(RuntimeError(val))
                        continue
                    result, peak = val
                    ds = result.detections
                    ms = result.detection_ms
                    st.image(
                        draw_detections(frame, ds, language=language()),
                        channels="BGR",
                        width="stretch",
                    )
                    rows.append(
                        [
                            DETECTORS[key],
                            len(ds),
                            f"{mean(d.confidence for d in ds):.1%}" if ds else "—",
                            f"{ms:.1f}",
                            f"{1000/ms:.1f}" if ms else "—",
                            f"{peak:.1f}" if peak is not None else "—",
                        ]
                    )
            table(
                [
                    t("Model", "النموذج"),
                    t("Objects", "الأجسام"),
                    t("Mean confidence", "متوسط الثقة"),
                    "ms",
                    "FPS",
                    "Δ GPU MiB",
                ],
                rows,
            )
            st.caption(
                t(
                    "One timed run after warm-up. FPS is 1,000 / detection time in ms. GPU memory is peak extra allocation during that run. A dash indicates unavailable data.",
                    "قياس واحد بعد الإحماء. معدل الإطارات يساوي ١٠٠٠ مقسومًا على زمن التعرّف بالمللي ثانية. الذاكرة الإضافية للبطاقة هي الذروة أثناء القياس. الشرطة تعني عدم توفر البيانات.",
                )
            )
    with panel("benchmarks"):
        benchmarks()
