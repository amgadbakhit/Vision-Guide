"""SORT and ByteTrack share Kalman prediction and class-aware assignment."""

import numpy as np
from records import Detection, Track
from .kalman import KalmanTrack, iou_matrix

try:
    from scipy.optimize import linear_sum_assignment
except ImportError:
    # Standalone SciPy assignment solver supplied for Windows Python 3.12.
    from ._lsap import linear_sum_assignment


def match(tracks, detections, min_overlap):
    """Update matched tracks, then return the unused rows and columns."""
    if not tracks or not detections:
        return tracks, detections
    overlap = iou_matrix([t.predicted_box for t in tracks], [d.bbox_xyxy for d in detections])
    same_class = np.array([[t.class_name == d.class_name for d in detections] for t in tracks])
    allowed = same_class & (overlap >= min_overlap)
    cost = np.where(allowed, 1 - overlap, 1e6)
    rows, columns = linear_sum_assignment(cost)
    matched_tracks, matched_boxes = set(), set()
    for row, col in zip(rows, columns):
        if allowed[row, col]:
            tracks[row].update(detections[col], min_hits=2)
            matched_tracks.add(row)
            matched_boxes.add(col)
    return (
        [t for i, t in enumerate(tracks) if i not in matched_tracks],
        [d for i, d in enumerate(detections) if i not in matched_boxes],
    )


def sort(tracks, strong):
    _, unused = match(tracks, strong, 0.25)
    return [t for t in tracks if t.time_since_update <= 15], unused


def bytetrack(tracks, strong, weak):
    active = [t for t in tracks if t.activated]
    pending = [t for t in tracks if not t.activated]
    # Weak boxes can recover a known object but never create a new identity.
    unmatched, remaining = match(active, strong, 0.25)
    match(unmatched, weak, 0.15)
    _, unused = match(pending, remaining, 0.25)
    retained = [t for t in active if t.time_since_update <= 15]
    retained.extend(t for t in pending if t.time_since_update == 0)
    return retained, [d for d in unused if d.confidence >= 0.40]


class Tracker:
    def __init__(self, method):
        if method not in {"sort", "bytetrack"}:
            raise ValueError(f"Unknown tracker {method}")
        self.method = method
        self.reset()

    def reset(self):
        self.tracks = []
        self.next_id = 1

    def update(self, detections: list[Detection]) -> list[Track]:
        for track in self.tracks:
            track.predicted_box = track.predict()
        strong = [d for d in detections if d.confidence >= 0.35]
        if self.method == "sort":
            self.tracks, new = sort(self.tracks, strong)
        else:
            weak = [d for d in detections if 0.10 <= d.confidence < 0.35]
            self.tracks, new = bytetrack(self.tracks, strong, weak)
        for detection in new:
            self.tracks.append(KalmanTrack(self.next_id, detection))
            self.next_id += 1
        return [
            Track(t.track_id, t.class_id, t.class_name, t.confidence, t.last_bbox)
            for t in self.tracks
            if t.activated and t.time_since_update == 0
        ]
