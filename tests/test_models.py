import json
from pathlib import Path
import unittest
from unittest.mock import patch
import numpy as np

from config import FILES, RESULTS, DETECTORS, inventory
from detection.detector import Detector, normalize
from detection.fasterrcnn import CLASSES, validate
from reasoning.labels import label
from records import Detection
from tracking.tracker import Tracker


class Models(unittest.TestCase):
    def test_checkpoints(self):
        self.assertTrue(all(inventory().values()))
        with patch.dict(FILES, {"yolo11n": Path("missing.pt")}):
            with self.assertRaises(FileNotFoundError):
                Detector()

    def test_checkpoint_order(self):
        data = json.loads((RESULTS / "fasterrcnn.json").read_text())
        data["model_state_dict"] = {}
        validate(data)
        data["class_names"].reverse()
        with self.assertRaises(ValueError):
            validate(data)

    def test_mapping_and_clipping(self):
        for index, name in enumerate(CLASSES, 1):
            det = normalize(name, 0.8, (-1, 2, 42, 55), 40, 50)
            self.assertEqual(det.bbox_xyxy, (0, 2, 40, 50))
            if index == 8:
                self.assertEqual(det.class_name, "pedestrian_crossing")
                self.assertIsNone(det.class_id)
                self.assertEqual(label(det.class_name, "ar"), "ممر مشاة")
            else:
                self.assertEqual(det.class_name, name.replace("_", " "))
                self.assertIsInstance(det.class_id, int)
        self.assertEqual(normalize("traffic_light", 0.9, (1, 2, 3, 4), 5, 5).class_id, 10)
        self.assertEqual(normalize("cell_phone", 0.9, (1, 2, 3, 4), 5, 5).class_id, 77)
        self.assertIsNone(normalize("person", 0.8, (np.nan, 0, 10, 10), 10, 10))
        self.assertIsNone(normalize("person", 0.8, (7, 1, 2, 6), 10, 10))

    def test_custom_track_and_reset(self):
        for method in ["sort", "bytetrack"]:
            tracker = Tracker(method)
            crossing = Detection(None, "pedestrian_crossing", 0.9, (0, 0, 50, 60))
            self.assertFalse(tracker.update([crossing]))
            track = tracker.update([crossing])[0]
            self.assertEqual(track.track_id, 1)
            self.assertIsNone(track.class_id)
            tracker.reset()
            self.assertFalse(tracker.update([crossing]))
            self.assertEqual(tracker.update([crossing])[0].track_id, 1)

    def test_weak_recovery(self):
        for method in ["sort", "bytetrack"]:
            tracker = Tracker(method)
            strong = Detection(3, "car", 0.95, (1, 2, 40, 50))
            weak = Detection(3, "car", 0.22, (2, 2, 41, 50))
            tracker.update([strong])
            tracker.update([strong])
            self.assertEqual(bool(tracker.update([weak])), method == "bytetrack")

    def test_same_image_record(self):
        data = json.loads((RESULTS / "same_image.json").read_text())
        self.assertEqual(set(data["models"]), set(DETECTORS))
        for output in data["models"].values():
            self.assertEqual(output["count"], len(output["detections"]))
            for detection in output["detections"]:
                self.assertGreaterEqual(detection["confidence"], data["confidence"])
                x, y, r, b = detection["bbox_xyxy"]
                self.assertTrue(0 <= x < r <= data["width"] and 0 <= y < b <= data["height"])
