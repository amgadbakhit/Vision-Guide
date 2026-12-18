"""Focused CUDA checks for both depth paths and trackers, video export and speech."""

from io import BytesIO
import json
import numpy as np
import torch

from config import ROOT, RESULTS, Options
from audio.voice import offline_scene_audio
from interface.runtime import Session
from interface.media import read_image, process_video
from interface.display import draw_detections
from reasoning.message_engine import MessageEngine


def main():
    samples = ROOT / "samples"
    with (samples / "photo_2026-12-17_21-06-34.jpg").open("rb") as photo:
        frame = read_image(photo)
    report = {"gpu": torch.cuda.get_device_name(), "pipelines": []}
    for model, depth, tracker in [
        ("fasterrcnn", "midas_small", "sort"),
        ("yolo11n", "depth_anything_v2_small", "bytetrack"),
    ]:
        session = Session(Options(model, device="cuda", depth=depth, tracker=tracker))
        for i in range(2):
            result = session.run(frame, i, i / 10)
        values = result.depth.depth_map
        assert (
            values.shape == frame.shape[:2] and np.isfinite(values).all() and np.ptp(values) > 0
        )
        assert result.detections and result.tracks and result.events
        assert draw_detections(frame, result.detections, result.tracks, "ar").shape == frame.shape
        report["pipelines"].append(
            dict(
                model=model,
                depth=depth,
                tracker=tracker,
                depth_shape=values.shape,
                tracks=len(result.tracks),
                events=len(result.events),
            )
        )
        print(report["pipelines"][-1], flush=True)
    report["windows_sapi_wav_bytes"] = {}
    for language, locale in [("en", "en-US"), ("ar", "ar-EG")]:
        text = MessageEngine().build_messages(result.events, language)[0].text
        wav = offline_scene_audio(text, locale)
        report["windows_sapi_wav_bytes"][locale] = len(wav or b"")
    clip = process_video(
        BytesIO((samples / "demo.mp4").read_bytes()),
        Options(device="cuda", tracker="bytetrack"),
        lambda *_: None,
        "ar",
        limit=4,
    )
    assert clip.frames == 4 and b"ftyp" in clip.data[:32]
    report["video"] = dict(frames=clip.frames, tracks=clip.tracks, mp4_bytes=len(clip.data))
    print(report)
    (RESULTS / "smoke.json").write_text(json.dumps(report, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
