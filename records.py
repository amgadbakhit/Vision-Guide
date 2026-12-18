from dataclasses import dataclass, field
from typing import Any, Optional

BBox = tuple[int, int, int, int]


@dataclass
class Detection:
    class_id: int | None
    class_name: str
    confidence: float
    bbox_xyxy: BBox

    def to_dict(self) -> dict:
        return {
            "class_id": self.class_id,
            "class_name": self.class_name,
            "confidence": self.confidence,
            "bbox_xyxy": list(self.bbox_xyxy),
        }


@dataclass
class Track:
    track_id: int | str
    class_id: int | None
    class_name: str
    confidence: float
    bbox_xyxy: BBox

    def to_dict(self) -> dict:
        return {
            "track_id": self.track_id,
            "class_id": self.class_id,
            "class_name": self.class_name,
            "confidence": self.confidence,
            "bbox_xyxy": list(self.bbox_xyxy),
        }


@dataclass
class DepthResult:
    depth_map: Any
    depth_type: str = "relative"
    image_width: Optional[int] = None
    image_height: Optional[int] = None
    near_is_high: Optional[bool] = None
    metadata: dict = field(default_factory=dict)


@dataclass
class Event:
    event_type: str
    class_name: str = "object"
    track_id: Optional[int | str] = None
    zone: str = "unknown"
    relative_depth: str = "unknown"
    confidence: float = 0.0
    message_key: str = "unknown"
    frame_id: int = 0
    timestamp: float = 0.0
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "event_type": self.event_type,
            "class_name": self.class_name,
            "track_id": self.track_id,
            "zone": self.zone,
            "relative_depth": self.relative_depth,
            "confidence": round(float(self.confidence), 3),
            "message_key": self.message_key,
            "frame_id": self.frame_id,
            "timestamp": round(float(self.timestamp), 3),
            "metadata": self.metadata,
        }


@dataclass
class GuidanceMessage:
    message_key: str
    text: str
    language: str
    priority: int
    track_id: Optional[int | str] = None


@dataclass
class FrameResult:
    frame_id: int
    detections: list[Detection]
    tracks: list[Track]
    depth: Optional[DepthResult]
    events: list[Event]
    latency_ms: float
    data_source: str
    detection_ms: float = 0.0
