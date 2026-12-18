from collections import Counter
from html import escape
from audio.playback import speak
import cv2
import streamlit as st
from interface.controls import t
from interface.display import draw_detections, render_depth_map
from interface.widgets import heading, stats, table, panel
from reasoning.message_engine import MessageEngine
from reasoning.labels import label


def language():
    return t("en", "ar")


def guidance(result, motion=None):
    heading(t("Scene guidance", "وصف المشهد"))
    events = result.events
    messages = MessageEngine().build_messages(events, language())
    lines = list(dict.fromkeys(m.text for m in messages))[:6]
    central = next(
        (e for e in events if e.event_type == "object_center" and e.relative_depth == "nearer"),
        None,
    )
    if central:
        obj = label(central.class_name, language())
        lines.insert(
            0,
            t(
                f"Possible obstacle in the center. The {obj} looks closer than the scene median.",
                f"عائق محتمل في المنتصف. يظهر {obj} أقرب من العمق الوسيط للمشهد.",
            ),
        )
    if lines:
        st.html(
            '<div class="vg"><ul>'
            + "".join(f"<li>{escape(line)}</li>" for line in lines)
            + "</ul></div>"
        )
    else:
        st.info(
            t(
                "No confident detections. Try a clearer view or lower the confidence setting.",
                "لا توجد نتائج كافية. جرّب صورة أوضح أو خفّض الحد الأدنى للثقة.",
            )
        )
    if result.data_source.startswith("REAL"):
        speak("\n".join(lines), scene=True)
    if motion is not None:
        heading(t("Movement timeline", "سجل الحركة"))
        if motion:
            table(
                [t("Seconds", "الثواني"), t("Track", "المسار"), t("Latest movement", "آخر حركة")],
                [
                    (
                        f"{e.timestamp:.2f}",
                        f"#{e.track_id}",
                        MessageEngine().build_messages([e], language())[0].text,
                    )
                    for e in reversed(motion)
                ],
            )
        else:
            st.caption(t("No sustained movement measured.", "لم تُرصد حركة مستمرة."))
        st.caption(
            t(
                "Up to 100 recent events. Changes in box size suggest approach or recession. Camera motion can also cause them.",
                "آخر ١٠٠ حدث كحد أقصى. قد يشير تغيّر حجم الإطار إلى اقتراب الجسم أو ابتعاده، وقد ينجم عن حركة الكاميرا.",
            )
        )
    if events:
        with st.expander(t("Event data", "بيانات الأحداث")):
            st.json([e.to_dict() for e in events[-30:]], expanded=False)


def details(result, motion=None):
    left, right = st.columns(2)
    with left, panel("objects"):
        heading(t("Detected objects", "الأجسام المكتشفة"))
        counts = Counter(label(d.class_name, language()) for d in result.detections)
        if counts:
            st.write("  ·  ".join(f"{k} × {v}" for k, v in counts.items()))
            positions = [e for e in result.events if e.event_type.startswith("object_")]
            zones = {
                "left": t("Left", "يسار"),
                "center": t("Center", "المنتصف"),
                "right": t("Right", "يمين"),
            }
            depths = {"nearer": t("Closer", "أقرب"), "farther": t("Farther", "أبعد")}
            table(
                [
                    t("Class", "الفئة"),
                    t("Confidence", "الثقة"),
                    t("Location", "الموقع"),
                    t("Depth", "العمق"),
                    t("Class ID", "رقم الفئة"),
                ],
                [
                    (
                        label(d.class_name, language()),
                        f"{d.confidence:.1%}",
                        zones.get(e.zone, "—"),
                        depths.get(e.relative_depth, "—"),
                        d.class_id if d.class_id is not None else t("Custom", "مخصصة"),
                    )
                    for d, e in zip(result.detections, positions)
                ],
            )
        else:
            st.caption(t("No objects detected.", "لم يتم العثور على أجسام."))
        if result.tracks:
            table(
                [t("Track", "المسار"), t("Object", "الجسم"), t("Confidence", "الثقة")],
                [
                    (f"#{tr.track_id}", label(tr.class_name, language()), f"{tr.confidence:.1%}")
                    for tr in result.tracks
                ],
            )
        if result.depth is not None:
            heading(t("Relative depth", "العمق النسبي"))
            colors = render_depth_map(result.depth.depth_map)
            if colors is not None:
                st.image(colors, width="stretch")
                st.caption(
                    t(
                        "Warm colors appear closer, cool colors farther. Positions are relative to the scene, in no fixed units.",
                        "الألوان الدافئة أقرب والباردة أبعد. العمق نسبي داخل المشهد ولا يُقاس بالأمتار.",
                    )
                )
        st.caption(
            t(
                "A dash means there is insufficient depth information.",
                "تعني الشرطة أن بيانات العمق غير كافية.",
            )
        )
    with right, panel("guide"):
        guidance(result, motion)


def photo_result(frame, result):
    with panel("result"):
        heading(t("Analysis results", "نتائج التحليل"))
        stats(
            [
                (t("Objects", "الأجسام"), len(result.detections)),
                (t("Classes", "الفئات"), len(set(d.class_id for d in result.detections))),
                (t("Detection", "التعرّف"), f"{result.detection_ms:.1f} ms"),
                (t("Total processing", "إجمالي المعالجة"), f"{result.latency_ms:.1f} ms"),
            ]
        )
        annotated = draw_detections(frame, result.detections, language=language())
        a, b = st.columns(2)
        a.image(frame, channels="BGR", caption=t("Original", "الأصل"), width="stretch")
        b.image(
            annotated,
            channels="BGR",
            caption=t("Detected objects", "نتيجة التعرّف"),
            width="stretch",
        )
        st.download_button(
            t("Download annotated image", "تنزيل الصورة بالعلامات"),
            cv2.imencode(".png", annotated)[1].tobytes(),
            "vision-guide.png",
            "image/png",
            icon=":material/download:",
            on_click="ignore",
        )
    details(result)
