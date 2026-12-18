"""A pipeline belongs to one image, video or camera stream."""

from time import perf_counter
from config import CONFIDENCE
from records import FrameResult
from reasoning.spatial import SpatialReasoner
from reasoning.traffic import TrackMotionAnalyzer


class VisionPipeline:
    def __init__(
        self, detector, depth=None, tracker=None, confidence=CONFIDENCE, source="REAL MODELS"
    ):
        self.detector = detector
        self.depth = depth
        self.tracker = tracker
        self.confidence = confidence
        self.source = source
        self.spatial = SpatialReasoner()
        self.motion = TrackMotionAnalyzer()

    def process_frame(self, frame, frame_id=0, timestamp=0.0) -> FrameResult:
        """Process a BGR frame. Language and speech are chosen when rendering."""
        height, width = frame.shape[:2]
        start = perf_counter()
        detections = self.detector.predict(frame, self.confidence, frame_id)
        detection_ms = (perf_counter() - start) * 1000

        # Depth uses the original image. Tracking uses the detected boxes.
        depth = self.depth.predict(frame) if self.depth else None
        tracks = self.tracker.update(detections) if self.tracker else []

        events = self.spatial.analyze(detections, depth, width, height, frame_id, timestamp)
        if self.tracker:
            events.extend(self.motion.update(tracks, frame_id, timestamp, width))

        return FrameResult(
            frame_id=frame_id,
            detections=detections,
            depth=depth,
            tracks=tracks,
            events=events,
            latency_ms=(perf_counter() - start) * 1000,
            data_source=self.source,
            detection_ms=detection_ms,
        )

    def reset(self):
        if self.tracker:
            self.tracker.reset()
        self.motion = TrackMotionAnalyzer()


def build_mock_pipeline(depth=True, tracking=True):
    from interface.simulation import MockDetector, MockDepthEstimator, MockTracker

    return VisionPipeline(
        MockDetector(),
        MockDepthEstimator() if depth else None,
        MockTracker() if tracking else None,
        source="MOCK / DEMO",
    )
