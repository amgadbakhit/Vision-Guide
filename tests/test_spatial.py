import unittest
import numpy as np

from records import Detection, DepthResult
from reasoning.spatial import SpatialReasoner, get_zone


class Regression(unittest.TestCase):
    def test_left_center_right_zones(self):
        assert get_zone(10, 100) == "left"
        assert get_zone(50, 100) == "center"
        assert get_zone(90, 100) == "right"

    def test_missing_depth_returns_unknown(self):
        detection = Detection(1, "person", 0.9, (5, 5, 25, 35))
        events = SpatialReasoner().analyze(
            [detection],
            None,
            image_width=100,
            image_height=50,
            frame_id=1,
            timestamp=0.1,
        )
        assert events
        assert events[0].relative_depth == "unknown"

    def test_relative_depth_respects_direction(self):
        depth = np.tile(np.linspace(0, 1, 100, dtype=np.float32), (50, 1))
        detection = Detection(1, "person", 0.9, (75, 5, 95, 45))
        result = DepthResult(depth, image_width=100, image_height=50, near_is_high=True)
        events = SpatialReasoner(minimum_depth_delta=0.01).analyze(
            [detection], result, 100, 50, 2, 0.2
        )
        assert events[0].relative_depth == "nearer"
