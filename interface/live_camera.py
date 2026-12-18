"""Browser camera fallback without PyAV. One in-flight frame per client."""

import base64
from functools import lru_cache
from importlib.util import find_spec
from pathlib import Path
import time
import cv2
import numpy as np
import streamlit as st
from interface.controls import options, t
from interface.display import draw_detections, render_depth_map
from interface.results import language
from interface.widgets import heading, panel, title, failure
from interface.runtime import Session
from reasoning.message_engine import MessageEngine


@lru_cache
def _capture():
    return st.components.v2.component(
        "vg_capture",
        html="""<section><div class="media"><video autoplay muted playsinline></video>
        <img hidden alt=""><img hidden alt=""></div>
        <div class="actions"><button id="start"></button><button id="stop" disabled></button>
        <span role="status"></span></div><p></p></section>""",
        css="""section{font:16px/1.55 Segoe UI,sans-serif;color:#10263e}
        .media{display:flex;flex-wrap:wrap;gap:8px}
        video,img{background:#10263e;flex:1 1 225px;min-width:0;width:100%;max-height:52vh;border-radius:10px;object-fit:contain}
        video{aspect-ratio:4/3}button{background:#007b79;border:0;border-radius:8px;padding:11px 19px;color:white;font:bold 15px Segoe UI;cursor:pointer}
        button:disabled{opacity:.5;cursor:default}#stop{background:#173957}
        .actions{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin-top:16px}p{margin-bottom:0}""",
        js=Path(__file__).with_name("camera.js").read_text("utf8"),
    )


def _jpeg(frame):
    return base64.b64encode(
        cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 84])[1]
    ).decode("ascii")


def _receive(opts):
    state = st.session_state
    event = state.vg_camera["frame"]
    if not event or event.get("stop"):
        state.pop("_live", None)
        state.pop("_reply", None)
        return
    try:
        stream = event["stream"]
        if not state.get("_live") or state._live[:2] != (stream, opts):
            state._live = (stream, opts, Session(opts), time.monotonic())
        _, _, session, started = state._live
        raw = event["jpeg"]
        if len(raw) > 1500000:
            raise ValueError("Frame too large")
        frame = cv2.imdecode(np.frombuffer(base64.b64decode(raw), np.uint8), cv2.IMREAD_COLOR)
        if frame is None or max(frame.shape) > 960:
            raise ValueError("Invalid camera frame")
        result = session.run(frame, event["id"], time.monotonic() - started)
        annotated = draw_detections(frame, result.detections, result.tracks, language())
        messages = MessageEngine().build_messages(result.events, language())
        text = " ".join(m.text for m in messages[:2]) or t(
            "No confident detections.", "لا توجد نتائج كافية."
        )
        depth = None
        if result.depth:
            depth = _jpeg(
                cv2.cvtColor(render_depth_map(result.depth.depth_map), cv2.COLOR_RGB2BGR)
            )
        state._reply = dict(
            stream=stream,
            id=event["id"],
            image=_jpeg(annotated),
            depth=depth,
            text=text,
            status=f"{len(result.detections)} "
            + t("objects", "أجسام")
            + f" · {len(result.tracks)} "
            + t("tracks", "مسارات")
            + f" · {result.latency_ms:.0f} ms",
        )
    except Exception as exc:
        state._reply = dict(stream=event.get("stream"), error=str(exc))


@st.fragment
def _stream(opts):
    reply = st.session_state.get("_reply", {})
    data = dict(
        start=t("Start camera", "تشغيل الكاميرا"),
        stop=t("Stop", "إيقاف"),
        waiting=t("Camera off", "الكاميرا متوقفة"),
        loading=t("Preparing analysis…", "جارٍ تجهيز التحليل…"),
        error=t(
            "Camera unavailable. Allow camera access on localhost and close other camera apps.",
            "تعذّر تشغيل الكاميرا. اسمح باستخدامها محليًا وأغلق التطبيقات الأخرى.",
        ),
        failed=t("Analysis stopped", "توقف التحليل"),
        dir=t("ltr", "rtl"),
        reply=reply,
        voice=st.session_state._vg_persisted_cfg["voice"] and not opts.mock,
        missing=t("Local voice unavailable.", "الصوت المحلي غير متاح."),
        lang=t("en-US", "ar-EG"),
    )
    _capture()(key="vg_camera", data=data, on_frame_change=lambda: _receive(opts))
    if reply.get("error"):
        failure(RuntimeError(reply["error"]))


def camera():
    title(
        t(
            "Start the camera and allow access to see a live preview and a labeled view. Audio is never recorded.",
            "شغّل الكاميرا واسمح بالوصول لعرض البث والنتائج المباشرة. لا يتم تسجيل الصوت.",
        )
    )
    left, right = st.columns([1.7, 1])
    with right, panel("options"):
        heading(t("Live analysis", "تحليل مباشر"))
        opts = options(stream=True)
        st.caption(
            t(
                "For smoother playback, leave depth off. Camera motion can affect direction estimates.",
                "لأداء أسرع أوقف العمق. قد تؤثر حركة الكاميرا على تقدير الاتجاه.",
            )
        )
        webrtc = (
            find_spec("streamlit_webrtc")
            and find_spec("av")
            and st.toggle(t("Use WebRTC", "استخدام WebRTC"))
        )
    with left, panel("camera"):
        if webrtc:
            from interface.webrtc_camera import render_live_camera
            from audio.playback import speak

            def guide(events, lang, enable):
                messages = MessageEngine().build_messages(events, lang)
                if messages:
                    st.write(messages[0].text)
                    if enable and not opts.mock:
                        speak(messages[0].text)

            render_live_camera(
                st,
                language(),
                st.session_state._vg_persisted_cfg["voice"],
                guide,
                lambda: Session(opts),
                not opts.mock,
                bool(opts.depth),
            )
        else:
            _stream(opts)
