import unittest
import numpy as np

from pipeline import build_mock_pipeline


class Regression(unittest.TestCase):
    def test_mock_pipeline_processes_one_frame(self):
        frame = np.zeros((120, 200, 3), dtype=np.uint8)
        pipeline = build_mock_pipeline()
        result = pipeline.process_frame(frame, frame_id=0, timestamp=0.0)

        assert result.data_source.startswith("MOCK")
        assert len(result.detections) == 2
        assert len(result.tracks) == 2
        assert result.depth.depth_map.shape == (120, 200)
        assert any(event.event_type.startswith("object_") for event in result.events)
