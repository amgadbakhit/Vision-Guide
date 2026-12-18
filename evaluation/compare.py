"""Run from the project root with python -m evaluation.compare."""

from hashlib import sha256
import json
from time import perf_counter

import cv2
import torch

from config import ROOT, RESULTS, DETECTORS, FILES, CONFIDENCE
from detection.detector import Detector
from detection.fasterrcnn import validate


def checkpoint_results():
    path = FILES["fasterrcnn"]
    saved = torch.load(path, map_location="meta", weights_only=True)
    validate(saved)
    report = {key: value for key, value in saved.items() if key != "model_state_dict"}
    report.update(
        source=path.name,
        sha256=sha256(path.read_bytes()).hexdigest(),
        dataset=None,
        validation_images=None,
        evaluation_threshold=None,
        hardware=None,
        note="Validation metadata only. Dataset identity and evaluation protocol unavailable. Keep separate from COCO.",
    )
    (RESULTS / "fasterrcnn.json").write_text(json.dumps(report, indent=2), encoding="utf8")


def main():
    path = ROOT / "samples/photo_2026-12-17_21-06-34.jpg"
    frame = cv2.imread(str(path))
    if frame is None:
        raise ValueError(path)
    checkpoint_results()
    report = dict(
        image=path.name,
        sha256=sha256(path.read_bytes()).hexdigest(),
        width=frame.shape[1],
        height=frame.shape[0],
        confidence=CONFIDENCE,
        gpu=torch.cuda.get_device_name(),
        torch=torch.__version__,
        protocol="One warm-up and one synchronized wall-clock predict call per detector. Includes preprocessing and output conversion. No accuracy measurement.",
        models={},
    )
    for key, name in DETECTORS.items():
        detector = Detector(key, "cuda")
        detector.predict(frame)
        torch.cuda.synchronize()
        start = perf_counter()
        detections = detector.predict(frame)
        torch.cuda.synchronize()
        elapsed = 1000 * (perf_counter() - start)
        print(name, len(detections), round(elapsed, 2), flush=True)
        report["models"][key] = dict(
            count=len(detections),
            milliseconds=round(elapsed, 2),
            detections=[d.to_dict() for d in detections],
        )
        del detector
    (RESULTS / "same_image.json").write_text(json.dumps(report, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
