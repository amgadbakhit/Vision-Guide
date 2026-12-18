"""Synthetic provider used only for development and UI demonstration."""

import numpy as np

from records import Detection, DepthResult, Track


class MockDetector:
    def predict(self, frame, confidence, frame_id):
        height, width = frame.shape[:2]
        person_center = int(width * (0.18 + min(frame_id * 0.006, 0.42)))
        person_w = max(12, int(width * 0.15))
        person_h = max(20, int(height * 0.68))
        px1 = max(0, person_center - person_w // 2)
        px2 = min(width - 1, person_center + person_w // 2)
        py1 = max(0, int(height * 0.20))
        py2 = min(height - 1, int(height * 0.90))

        car_x1 = int(width * 0.58)
        car_x2 = min(width - 1, int(width * 0.91))
        car_y1 = int(height * 0.57)
        car_y2 = min(height - 1, int(height * 0.88))

        return [
            Detection(1, "person", 0.93, (px1, py1, px2, py2)),
            Detection(3, "car", 0.89, (car_x1, car_y1, car_x2, car_y2)),
        ]


class MockDepthEstimator:
    def predict(self, frame):
        height, width = frame.shape[:2]
        vertical = np.linspace(0.10, 0.90, height, dtype=np.float32)[:, None]
        horizontal = np.linspace(0.00, 0.03, width, dtype=np.float32)[None, :]
        depth_map = np.clip(vertical + horizontal, 0.0, 1.0)
        return DepthResult(
            depth_map=depth_map,
            depth_type="mock_relative",
            image_width=width,
            image_height=height,
            near_is_high=True,
            metadata={"source": "MOCK DEMO ONLY"},
        )


class MockTracker:
    def __init__(self):
        self.class_ids = {}

    def update(self, detections):
        tracks = []
        for detection in detections:
            if detection.class_name not in self.class_ids:
                self.class_ids[detection.class_name] = len(self.class_ids) + 1
            tracks.append(
                Track(
                    track_id=self.class_ids[detection.class_name],
                    class_id=detection.class_id,
                    class_name=detection.class_name,
                    confidence=detection.confidence,
                    bbox_xyxy=detection.bbox_xyxy,
                )
            )
        return tracks

    def reset(self):
        self.class_ids.clear()
