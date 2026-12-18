from functools import lru_cache
from pathlib import Path
import streamlit as st
from interface.controls import t


@lru_cache
def _speech():
    return st.components.v2.component(
        "vg_speech",
        html='<div><button></button><button></button><button></button><span role="status"></span></div>',
        css="""div{display:flex;align-items:center;flex-wrap:wrap;gap:8px}
        button{font:600 15px Segoe UI,sans-serif;background:#007b79;color:white;padding:10px 14px;border:0;border-radius:8px;cursor:pointer}
        button:disabled{opacity:.5;cursor:default}""",
        js=Path(__file__).with_name("speech.js").read_text("utf8"),
    )


def _audio_request(text, locale, use_mp3):
    import base64
    from audio.voice import arabic_scene_mp3, offline_scene_audio

    request = st.session_state["listen"]["render"]
    audio = arabic_scene_mp3(text) if use_mp3 else offline_scene_audio(text, locale)
    st.session_state["_scene_audio"] = (
        text,
        locale,
        use_mp3,
        request,
        base64.b64encode(audio or b"").decode("ascii"),
    )


def speak(text, *, scene=False):
    if not text or (not scene and not st.session_state._vg_persisted_cfg["voice"]):
        return
    locale = t("en-US", "ar-EG")
    use_mp3 = scene and locale == "ar-EG"
    saved = st.session_state.get("_scene_audio")
    request, audio = saved[3:] if saved and saved[:3] == (text, locale, use_mp3) else (None, None)
    _speech()(
        key="listen",
        on_render_change=lambda: _audio_request(text, locale, use_mp3),
        data=dict(
            text=text,
            lang=locale,
            request=request,
            audio=audio,
            mp3=use_mp3,
            loading="جارٍ تجهيز الصوت عبر الإنترنت…" if use_mp3 else t("Preparing offline speech…", "جارٍ تجهيز الصوت دون اتصال…"),
            missing="تعذّر إنشاء الصوت. تحقّق من اتصال الإنترنت ثم اضغط على القراءة للمحاولة مجددًا." if use_mp3 else t(
                "No offline English voice available. Check your system speech settings.",
                "لا يتوفر صوت عربي محلي. تحقّق من إعدادات النطق في جهازك.",
            ),
            read=(
                t("Read Scene Guidance", "قراءة إرشادات المشهد")
                if scene
                else t("Listen", "استمع")
            ),
            stop=t("Stop", "إيقاف"),
            replay=t("Replay", "إعادة التشغيل"),
            error=t(
                "Could not play the description. Check your English voice and audio output.",
                "تعذّر تشغيل الوصف. اضغط على إعادة التشغيل وتحقّق من مخرج الصوت.",
            ),
        ),
    )
