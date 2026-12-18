from __future__ import annotations

import numpy as np

from records import Detection, DepthResult, Event


def get_zone(center_x: float, image_width: int) -> str:
    """Return left, center, or right using thirds of the original image."""
    if image_width <= 0:
        return "unknown"
    ratio = float(center_x) / float(image_width)
    if ratio < (1.0 / 3.0):
        return "left"
    if ratio < (2.0 / 3.0):
        return "center"
    return "right"


def _clip_bbox(bbox, width, height):
    x1, y1, x2, y2 = (int(v) for v in bbox)
    x1 = max(0, min(x1, width - 1))
    x2 = max(0, min(x2, width))
    y1 = max(0, min(y1, height - 1))
    y2 = max(0, min(y2, height))
    if x2 <= x1 or y2 <= y1:
        return None
    return x1, y1, x2, y2


def sample_box_depth(depth_map, bbox, inner_fraction: float = 0.6):
    """Return median depth from the inner part of a box, ignoring invalid values."""
    depth = np.asarray(depth_map, dtype=np.float32)
    depth = np.squeeze(depth)
    if depth.ndim != 2:
        return None

    height, width = depth.shape
    clipped = _clip_bbox(bbox, width, height)
    if clipped is None:
        return None
    x1, y1, x2, y2 = clipped

    box_w, box_h = x2 - x1, y2 - y1
    inset_x = int(box_w * (1.0 - inner_fraction) / 2.0)
    inset_y = int(box_h * (1.0 - inner_fraction) / 2.0)
    sx1, sx2 = x1 + inset_x, max(x1 + inset_x + 1, x2 - inset_x)
    sy1, sy2 = y1 + inset_y, max(y1 + inset_y + 1, y2 - inset_y)

    values = depth[sy1:sy2, sx1:sx2]
    values = values[np.isfinite(values)]
    if values.size < 4:
        return None
    return float(np.median(values))


class SpatialReasoner:
    def __init__(self, minimum_depth_delta: float = 0.05):
        self.minimum_depth_delta = float(minimum_depth_delta)

    def _reference(self, depth_result: DepthResult | None, image_width: int, image_height: int):
        if depth_result is None or depth_result.depth_map is None:
            return None
        if depth_result.near_is_high is None:
            return None

        depth = np.asarray(depth_result.depth_map, dtype=np.float32)
        depth = np.squeeze(depth)
        if depth.ndim != 2 or depth.shape != (image_height, image_width):
            return None

        valid = depth[np.isfinite(depth)]
        if valid.size < 10:
            return None

        frame_median = float(np.median(valid))
        spread = float(np.percentile(valid, 75) - np.percentile(valid, 25))
        threshold = max(self.minimum_depth_delta, spread * 0.15)

        return depth, frame_median, threshold, depth_result.near_is_high

    @staticmethod
    def _relative_depth(detection, reference):
        if reference is None:
            return "unknown"
        depth, frame_median, threshold, near_is_high = reference
        object_median = sample_box_depth(depth, detection.bbox_xyxy)
        if object_median is None:
            return "unknown"
        signed_delta = (
            object_median - frame_median if near_is_high else frame_median - object_median
        )
        if signed_delta > threshold:
            return "nearer"
        if signed_delta < -threshold:
            return "farther"
        return "unknown"

    def analyze(
        self,
        detections: list[Detection],
        depth_result: DepthResult | None,
        image_width: int,
        image_height: int,
        frame_id: int,
        timestamp: float,
    ) -> list[Event]:
        events: list[Event] = []
        reference = (
            self._reference(depth_result, image_width, image_height) if detections else None
        )
        for detection in detections:
            x1, _, x2, _ = detection.bbox_xyxy
            center_x = (x1 + x2) / 2.0
            zone = get_zone(center_x, image_width)
            relative_depth = self._relative_depth(detection, reference)

            details = dict(
                frame_id=frame_id,
                timestamp=timestamp,
                class_name=detection.class_name,
                zone=zone,
                relative_depth=relative_depth,
                confidence=detection.confidence,
            )
            if zone != "unknown":
                key = f"object_{zone}"
                events.append(Event(event_type=key, message_key=key, **details))
            if relative_depth in {"nearer", "farther"}:
                key = "relative_near" if relative_depth == "nearer" else "relative_far"
                events.append(Event(event_type=key, message_key=key, **details))
        return events
