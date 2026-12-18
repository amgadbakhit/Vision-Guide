"""All file locations are relative to this project, even after moving it."""

from dataclasses import dataclass
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
WEIGHTS = ROOT / "weights"
os.environ.update(HF_HUB_OFFLINE="1", YOLO_OFFLINE="true", YOLO_AUTOINSTALL="false")

DETECTORS = {
    "yolo11n": "YOLO11n",
    "rtdetr": "RT-DETR R18VD",
    "ssdlite": "SSDLite MobileNetV3-Large",
    "fasterrcnn": "Faster R-CNN ResNet50-FPN V2",
}
DEPTH = {"depth_anything_v2_small": "Depth Anything V2 Small", "midas_small": "MiDaS Small"}
TRACKERS = {"bytetrack": "ByteTrack", "sort": "SORT"}
FILES = {
    "yolo11n": WEIGHTS / "yolo11n_vision_guide.pt",
    "rtdetr": WEIGHTS / "rtdetr_r18vd_vision_guide.pt",
    "ssdlite": WEIGHTS / "ssdlite_mobilenetv3_vision_guide.pt",
    "fasterrcnn": WEIGHTS / "fasterrcnn_best.pt",
    "depth_anything_v2_small": WEIGHTS / "depth_anything",
    "midas_small": WEIGHTS / "midas_small_state.pt",
}
DEFAULT_MODEL = "yolo11n"
CONFIDENCE = 0.35
DEFAULTS = dict(
    vg_provider_mode="Real Models Mode",
    vg_detection_model=DEFAULT_MODEL,
    vg_depth_model="depth_anything_v2_small",
    vg_tracker_name="bytetrack",
    vg_device="auto",
    confidence=round(CONFIDENCE * 100),
    voice=False,
    depth=True,
    stream_depth=False,
)


@dataclass(frozen=True)
class Options:
    model: str = DEFAULT_MODEL
    device: str = "auto"
    confidence: float = CONFIDENCE
    depth: str | None = None
    tracker: str | None = None
    mock: bool = False


def inventory():
    status = {}
    for key, path in FILES.items():
        required = [path]
        if key == "depth_anything_v2_small":
            required = [
                path / file
                for file in ("config.json", "model.safetensors", "preprocessor_config.json")
            ]
        status[key] = all(file.is_file() and file.stat().st_size for file in required)
    return status


def select_device(request):
    import torch

    if request == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    if request == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA is unavailable. Select CPU or Automatic.")
    if request not in {"cpu", "cuda"}:
        raise ValueError(f"Unsupported device {request}")
    return request
