"""Vision Guide entry point. Keep model imports lazy until a user starts analysis."""

import streamlit as st
from interface.controls import NAV_PAGES, sidebar, t
from interface.theme import apply_theme
from interface import overview, analysis, system
from interface.live_camera import camera

st.set_page_config(
    page_title="Vision Guide",
    page_icon=":material/visibility:",
    layout="wide",
    initial_sidebar_state="auto",
)
apply_theme()
page = sidebar()
if st.session_state._vg_persisted_cfg["vg_provider_mode"] != "Real Models Mode":
    st.warning(
        t(
            "Test mode is on. Results are simulated. Switch back in Model configuration.",
            "وضع الاختبار مفعّل. النتائج تجريبية. يمكنك تغييره من إعدادات النماذج.",
        )
    )
views = (
    overview.dashboard,
    analysis.image,
    analysis.video,
    camera,
    analysis.comparison,
    system.configuration,
    system.settings,
)
views[NAV_PAGES.index(page)]()
