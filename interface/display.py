"""Image annotations shared by photos, video export and live capture."""

from functools import lru_cache
import unicodedata
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, features

from reasoning.labels import label
from records import Track


@lru_cache(maxsize=32)
def _font(size):
    for name in ("tahoma.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


@lru_cache(maxsize=100)
def _arabic(word):
    # Pillow on Windows may lack RAQM. Shape the unvocalized COCO vocabulary.
    if features.check("raqm"):
        return word
    forms = {}
    for i in range(0xFE80, 0xFEF5):
        parts = unicodedata.decomposition(chr(i)).split()
        if len(parts) == 2:
            forms.setdefault(chr(int(parts[1], 16)), {})[parts[0]] = chr(i)
    glyphs = []
    for i, c in enumerate(word):
        chars = forms.get(c, {})
        before = i > 0 and "<initial>" in forms.get(word[i - 1], {}) and "<final>" in chars
        after = (
            i + 1 < len(word) and "<final>" in forms.get(word[i + 1], {}) and "<initial>" in chars
        )
        form = (
            ("<medial>" if before else "<initial>")
            if after
            else ("<final>" if before else "<isolated>")
        )
        glyphs.append(chars.get(form, c))
    return "".join(reversed(glyphs))


def draw_detections(image_bgr, detections, tracks=None, language="en"):
    canvas = Image.fromarray(cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(canvas)
    size = max(12, min(24, round(max(canvas.size) / 54)))
    font = _font(size)
    # Both trackers keep the original detection box for the current frame.
    tracked = {(track.class_name, track.bbox_xyxy): track for track in tracks or []}
    for detection in detections:
        obj = tracked.get((detection.class_name, detection.bbox_xyxy), detection)
        x, y, r, b = obj.bbox_xyxy
        if x >= r or y >= b:
            continue
        text = label(obj.class_name, language)
        if language == "ar":
            text = _arabic(text)
        prefix = f"#{obj.track_id}  " if isinstance(obj, Track) else ""
        text = f"{prefix}{text}  {obj.confidence:.0%}"
        width = int(draw.textlength(text, font=font)) + 12
        left = max(0, min(x, canvas.width - width))
        top = max(0, y - size - 10) if y >= size + 10 else max(0, y)
        draw.rectangle((x, y, r, b), outline="#2debd2", width=max(2, size // 7))
        draw.rounded_rectangle((left, top, left + width, top + size + 10), 3, fill="#092538")
        draw.text((left + 6, top + 3), text, font=font, fill="white")
    return cv2.cvtColor(np.asarray(canvas), cv2.COLOR_RGB2BGR)


def render_depth_map(depth_map):
    depth = np.asarray(depth_map, dtype=np.float32)
    depth = np.squeeze(depth)
    if depth.ndim != 2:
        return None
    finite = np.isfinite(depth)
    if not finite.any():
        return None
    low, high = np.percentile(depth[finite], [2, 98])
    if high <= low:
        high = low + 1e-6
    normalized = np.clip((depth - low) / (high - low), 0.0, 1.0)
    normalized[~finite] = 0.0
    gray = (normalized * 255).astype(np.uint8)
    colored = cv2.applyColorMap(gray, cv2.COLORMAP_TURBO)
    return cv2.cvtColor(colored, cv2.COLOR_BGR2RGB)
