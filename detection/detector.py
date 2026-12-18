"""Each backend predicts (label, confidence, box) on one RGB image."""

from math import isfinite

import cv2
import numpy as np
from PIL import Image
import torch

from config import DEFAULT_MODEL, FILES, CONFIDENCE, select_device
from records import Detection
from . import yolo, rtdetr, ssdlite, fasterrcnn
from .labels import COCO_NAME_TO_ID, COCO_LABEL_ALIASES

BACKENDS = {"yolo11n": yolo, "rtdetr": rtdetr, "ssdlite": ssdlite, "fasterrcnn": fasterrcnn}


def normalize(raw_name, score, box, width, height):
    """Map by name. A custom label never borrows a COCO category number."""
    name = raw_name.strip().lower()
    if name != "pedestrian_crossing":
        name = name.replace("_", " ")
        name = COCO_LABEL_ALIASES.get(name, name)
        if name not in COCO_NAME_TO_ID:
            return None
    if not 0 <= score <= 1 or not all(map(isfinite, box)):
        return None
    x1, y1, x2, y2 = [
        max(0, min(round(x), limit))
        for x, limit in zip(box, (width, height, width, height), strict=True)
    ]
    if x1 >= x2 or y1 >= y2:
        return None
    return Detection(COCO_NAME_TO_ID.get(name), name, float(score), (x1, y1, x2, y2))


def predictions(output, labels, threshold):
    """RT-DETR and Torchvision use the same three output tensors."""
    keep = output["scores"] >= threshold
    boxes, scores, ids = [output[key][keep].tolist() for key in ("boxes", "scores", "labels")]
    return [(labels[i], score, box) for i, score, box in zip(ids, scores, boxes, strict=True)]


class Detector:
    def __init__(self, name=DEFAULT_MODEL, device="auto"):
        if name not in BACKENDS:
            raise ValueError(f"Unknown detector {name}")
        path = FILES[name]
        if not path.is_file():
            raise FileNotFoundError(path)
        self.name = name
        self.device = select_device(device)
        self.backend = BACKENDS[name]
        self.model, self.labels = self.backend.load(path, self.device)

    @torch.inference_mode()
    def predict(self, frame, confidence=CONFIDENCE, frame_id=0):
        if frame.dtype != np.uint8 or frame.ndim != 3 or frame.shape[2] != 3 or not frame.size:
            raise ValueError("Expected a nonempty uint8 BGR frame")
        if not 0 <= confidence <= 1:
            raise ValueError("Confidence must be in [0,1]")
        image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        output = self.backend.predict(self.model, image, self.device, confidence)
        if self.name == "yolo11n":
            rows = output
        else:
            rows = predictions(output, self.labels, confidence)
        detections = []
        for label, score, box in rows:
            item = normalize(label, score, box, *image.size)
            if item and item.confidence >= confidence:
                detections.append(item)
        return detections
