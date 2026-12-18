"""Scoped theme, line icons and language direction for native widgets."""

from pathlib import Path
from urllib.parse import quote
import streamlit as st

ICONS = {
    "eye": "M3 8V4h4m10 0h4v4M3 16v4h4m10 0h4v-4M2 12q10-13 20 0Q12 25 2 12ZM15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0",
    "grid": "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
    "image": "M3 4h18v16H3zM3 17l5-5 4 4 5-6 4 5M10 9a1.5 1.5 0 1 1-3 0 1.5 1.5 0 1 1 3 0",
    "video": "M3 4h18v16H3zM10 9l5 3-5 3zM3 7h18M3 17h18",
    "camera": "M2 6h14v12H2zM16 10l6-4v12l-6-4",
    "chart": "M4 20V10h4v10zm6 0V4h4v16zm6 0V7h4v13z",
    "tune": "M3 6h4m4 0h10M3 12h11m4 0h3M3 18h5m4 0h9M7 4h4v4H7zM14 10h4v4h-4zM8 16h4v4H8z",
    "settings": "M12 2l3 2 4 1 1 4 2 3-2 3-1 4-4 1-3 2-3-2-4-1-1-4-2-3 2-3 1-4 4-1zM16 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0",
    "chip": "M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3M19 9h3m-3 6h3",
    "layers": "M2 8l10-5 10 5-10 5zM2 12l10 5 10-5M2 16l10 5 10-5",
    "sound": "M3 9h4l5-4v14l-5-4H3zM16 8q4 4 0 8M19 5q6 7 0 14",
    "clock": "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 6v6l4 2",
}


def icon(name):
    return f'<span class="vg-icon vg-icon-{name}" aria-hidden="true"></span>'


def apply_theme():
    rtl = st.session_state.get("vg_language_label") == "العربية"
    css = Path(__file__).with_name("styles").joinpath("global.css").read_text("utf8")
    # Streamlit strips inline SVG from st.html. Use the same paths as CSS masks.
    for name, path in ICONS.items():
        svg = quote(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
            f'fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round" '
            f'stroke-linejoin="round"><path d="{path}"/></svg>'
        )
        css += f':root{{--vg-{name}:url("data:image/svg+xml,{svg}")}}.vg-icon-{name}{{mask-image:var(--vg-{name})}}'
    for i, name in enumerate(("grid", "image", "video", "camera", "chart", "tune", "settings")):
        css += f'.st-key-vg_page label:has(input[value="{i}"])::before{{mask:var(--vg-{name}) center/contain no-repeat}}'
    if rtl:
        css += """[data-testid=stAppViewContainer],.stMainBlockContainer,[data-testid=stSidebarContent],
        [data-baseweb=popover] {direction:rtl;text-align:right}
        .stApp *:is(p,h1,h2,h3,label,button,.vg,.brand,.rail-label,table,td,th,li){font-family:"Segoe UI",Tahoma,sans-serif;letter-spacing:normal}
        .st-key-vg_page label p, .stMarkdown p{text-align:start}
        [data-testid=stFileUploaderDropzoneInstructions] span,[data-testid=stFileUploaderDropzone] button{font-size:0}
        [data-testid=stFileUploaderDropzoneInstructions] span:after{content:"اسحب الملف وأفلته هنا";font-size:15px}
        [data-testid=stFileUploaderDropzone] button:after{content:"اختر ملفًا";font-size:15px}
        [data-testid=stFileUploaderDropzoneInstructions] small{display:none}
        [data-testid=stSlider] [data-baseweb=slider], video, audio, .brand{direction:ltr}
        .hero img{transform:scaleX(-1)}
        [data-testid=stSidebar][data-collapsed=true]{visibility:hidden}
        [data-testid=stCheckbox] label:has([role=switch])>div:first-of-type{direction:ltr}"""
    st.html("<style>" + css + "</style>")
