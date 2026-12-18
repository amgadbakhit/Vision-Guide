"""Bounded media decoding and H.264 export. No list of full-resolution frames."""

from collections import deque
from dataclasses import dataclass
import math
from pathlib import Path
import tempfile
import cv2
import numpy as np
from PIL import Image, ImageOps

from interface.runtime import Session
from interface.display import draw_detections


def read_image(stream):
    stream.seek(0)
    with Image.open(stream) as image:
        w, h = image.size
        if w * h > 36000000 or min(w, h) < 16 or max(w, h) > 6 * min(w, h):
            raise ValueError("Image outside supported dimensions")
        image.thumbnail((1920, 1920))
        rgb = ImageOps.exif_transpose(image).convert("RGB")
        return cv2.cvtColor(np.asarray(rgb), cv2.COLOR_RGB2BGR)


@dataclass
class Clip:
    data: bytes
    frames: int
    tracks: int
    mean_ms: float
    last: object
    motion: list
    language: str


def process_video(upload, options, progress, language, stride=1, limit=0):
    import imageio_ffmpeg as ffmpeg

    session = Session(options)
    with tempfile.TemporaryDirectory(prefix="vg-") as folder:
        source = Path(folder) / "input.video"
        output = Path(folder) / "result.mp4"
        with source.open("wb") as out:
            out.write(upload.getbuffer())
        cap = cv2.VideoCapture(str(source))
        writer = None
        ids = set()
        motion = deque(maxlen=100)
        index = processed = 0
        elapsed = 0.0
        try:
            if not cap.isOpened():
                raise ValueError("Cannot open video")
            fps = cap.get(cv2.CAP_PROP_FPS)
            if not math.isfinite(fps) or not 0 < fps <= 240:
                raise ValueError("Invalid frame rate")
            total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            target = min(limit * stride, total) if limit and total > 0 else total
            while not limit or processed < limit:
                ok, frame = cap.read()
                if not ok:
                    break
                index += 1
                if (index - 1) % stride:
                    continue
                h, w = frame.shape[:2]
                if min(h, w) < 16 or max(h, w) > min(h, w) * 6 or w * h > 16777216:
                    raise ValueError("Unsupported video dimensions")
                scale = min(1, 1280 / max(w, h))
                size = (2 * int(w * scale / 2), 2 * int(h * scale / 2))
                if size != (w, h):
                    frame = cv2.resize(frame, size, interpolation=cv2.INTER_AREA)
                if writer is None:
                    writer = ffmpeg.write_frames(
                        str(output),
                        size,
                        pix_fmt_in="bgr24",
                        fps=fps / stride,
                        codec="libx264",
                        macro_block_size=1,
                        quality=7,
                        ffmpeg_log_level="error",
                        output_params=["-preset", "veryfast", "-movflags", "+faststart"],
                    )
                    writer.send(None)
                last = session.run(frame, processed, (index - 1) / fps)
                ids.update(t.track_id for t in last.tracks)
                motion.extend(
                    e
                    for e in last.events
                    if e.event_type
                    in {"moving_left", "moving_right", "approaching", "receding", "track_lost"}
                )
                annotated = draw_detections(frame, last.detections, last.tracks, language)
                writer.send(annotated)
                elapsed += last.latency_ms
                processed += 1
                if processed == 1 or processed % 5 == 0:
                    progress(min(0.99, index / target) if target > 0 else 0.0, processed)
                    if output.exists() and output.stat().st_size > 200 * 1024**2:
                        raise ValueError("Output exceeds 200 MB. Use a shorter clip.")
        finally:
            cap.release()
            if writer is not None:
                writer.close()
        if not processed or (total > 0 and not limit and index + 1 < total):
            raise ValueError("Incomplete video decode")
        check = cv2.VideoCapture(str(output))
        try:
            if not check.read()[0] or int(check.get(cv2.CAP_PROP_FRAME_COUNT)) != processed:
                raise ValueError("Incomplete encoding")
        finally:
            check.release()
        progress(1.0, processed)
        return Clip(
            output.read_bytes(),
            processed,
            len(ids),
            elapsed / processed,
            last,
            list(motion),
            language,
        )
