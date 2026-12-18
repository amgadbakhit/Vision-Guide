"""Shared motion prediction and box overlap for both tracking methods."""

import numpy as np
from records import Detection


def _bbox_to_z(bbox: tuple[int, int, int, int]) -> np.ndarray:
    """Converts [x1, y1, x2, y2] to [cx, cy, area, aspect_ratio]."""
    w = max(1.0, float(bbox[2] - bbox[0]))
    h = max(1.0, float(bbox[3] - bbox[1]))
    cx = float(bbox[0]) + w * 0.5
    cy = float(bbox[1]) + h * 0.5
    s = w * h
    r = w / h
    return np.array([[cx], [cy], [s], [r]], dtype=np.float64)


def _x_to_bbox(x: np.ndarray) -> list[float]:
    """Converts Kalman state [cx, cy, s, r, ...] back to [x1, y1, x2, y2]."""
    cx = float(x[0, 0])
    cy = float(x[1, 0])
    s = max(1.0, float(x[2, 0]))
    r = max(1e-4, float(x[3, 0]))
    if not np.all(np.isfinite([cx, cy, s, r])):
        return [0.0, 0.0, 1.0, 1.0]
    w = float(np.sqrt(s * r))
    h = s / max(w, 1e-6)
    x1, y1, x2, y2 = cx - w * 0.5, cy - h * 0.5, cx + w * 0.5, cy + h * 0.5
    return [x1, y1, x2, y2]


def iou_matrix(boxes_a: list[list[float]], boxes_b: list[list[float]]) -> np.ndarray:
    if not boxes_a or not boxes_b:
        return np.zeros((len(boxes_a), len(boxes_b)), dtype=np.float64)
    a = np.asarray(boxes_a, dtype=np.float64)
    b = np.asarray(boxes_b, dtype=np.float64)
    xx1 = np.maximum(a[:, None, 0], b[None, :, 0])
    yy1 = np.maximum(a[:, None, 1], b[None, :, 1])
    xx2 = np.minimum(a[:, None, 2], b[None, :, 2])
    yy2 = np.minimum(a[:, None, 3], b[None, :, 3])
    inter = np.maximum(0.0, xx2 - xx1) * np.maximum(0.0, yy2 - yy1)
    area_a = np.maximum(1e-6, (a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1]))
    area_b = np.maximum(1e-6, (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1]))
    return inter / np.maximum(1e-6, area_a[:, None] + area_b[None, :] - inter)


class KalmanTrack:
    """Constant-velocity 7D Kalman Filter track state for SORT & ByteTrack."""

    _F = np.array(
        [
            [1, 0, 0, 0, 1, 0, 0],
            [0, 1, 0, 0, 0, 1, 0],
            [0, 0, 1, 0, 0, 0, 1],
            [0, 0, 0, 1, 0, 0, 0],
            [0, 0, 0, 0, 1, 0, 0],
            [0, 0, 0, 0, 0, 1, 0],
            [0, 0, 0, 0, 0, 0, 1],
        ],
        dtype=np.float64,
    )
    _H = np.array(
        [
            [1, 0, 0, 0, 0, 0, 0],
            [0, 1, 0, 0, 0, 0, 0],
            [0, 0, 1, 0, 0, 0, 0],
            [0, 0, 0, 1, 0, 0, 0],
        ],
        dtype=np.float64,
    )
    _I7 = np.eye(7, dtype=np.float64)
    _I4 = np.eye(4, dtype=np.float64)

    def __init__(self, track_id: int, det: Detection, activated: bool = False):
        self.track_id = int(track_id)
        self.class_name = str(det.class_name)
        self.class_id = det.class_id
        self.confidence = float(det.confidence)
        self.last_bbox = det.bbox_xyxy

        self.x = np.zeros((7, 1), dtype=np.float64)
        self.x[:4] = _bbox_to_z(self.last_bbox)

        self.P = np.diag([10.0, 10.0, 10.0, 10.0, 1000.0, 1000.0, 1000.0]).astype(np.float64)
        self.Q = np.diag([1.0, 1.0, 1.0, 1.0, 0.05, 0.05, 0.001]).astype(np.float64)
        self.R = np.diag([1.0, 1.0, 10.0, 10.0]).astype(np.float64)

        self.hits = 1
        self.time_since_update = 0
        self.activated = bool(activated)

    def predict(self) -> list[float]:
        if self.x[2, 0] + self.x[6, 0] <= 1.0:
            self.x[6, 0] = 0.0
        self.x = self._F @ self.x
        self.P = self._F @ self.P @ self._F.T + self.Q
        self.time_since_update += 1
        return _x_to_bbox(self.x)

    def update(self, det: Detection, min_hits: int = 1) -> None:
        bbox = det.bbox_xyxy
        z = _bbox_to_z(bbox)
        y = z - (self._H @ self.x)
        S = self._H @ self.P @ self._H.T + self.R
        K = self.P @ self._H.T @ np.linalg.inv(S + 1e-6 * self._I4)
        self.x = self.x + (K @ y)
        self.P = (self._I7 - (K @ self._H)) @ self.P

        self.last_bbox = bbox
        self.confidence = float(det.confidence)
        self.class_name = str(det.class_name)
        self.class_id = det.class_id
        self.hits += 1
        self.time_since_update = 0
        if self.hits >= min_hits:
            self.activated = True
