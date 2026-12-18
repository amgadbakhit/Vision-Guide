import unittest
from records import Track
from reasoning.traffic import TrackMotionAnalyzer


def make_track(x, track_id=7, class_name="person", width=10, height=20):
    return Track(
        track_id=track_id,
        class_id=1,
        class_name=class_name,
        confidence=0.9,
        bbox_xyxy=(x, 10, x + width, 10 + height),
    )


class Regression(unittest.TestCase):
    def test_moving_right_is_detected_over_multiple_frames(self):
        analyzer = TrackMotionAnalyzer(min_history=3, movement_threshold=0.04)
        events = []
        for frame_id, x in enumerate([10, 20, 30]):
            events.extend(
                analyzer.update([make_track(x)], frame_id, frame_id / 10, image_width=100)
            )
        assert any(event.event_type == "moving_right" for event in events)

    def test_track_lost_is_emitted_once(self):
        analyzer = TrackMotionAnalyzer(max_missing_frames=3)
        analyzer.update([make_track(10)], 0, 0.0, image_width=100)
        events = []
        for frame_id in range(1, 8):
            events.extend(analyzer.update([], frame_id, frame_id / 10, image_width=100))
        lost = [event for event in events if event.event_type == "track_lost"]
        assert len(lost) == 1
