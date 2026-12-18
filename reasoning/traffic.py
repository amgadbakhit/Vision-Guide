from __future__ import annotations

from collections import defaultdict, deque

from records import Event, Track


class TrackMotionAnalyzer:
    """
    Lightweight temporal event logic over tracker IDs.
    Motion is based on normalized center displacement; approach/recede is a
    preliminary bounding-box-area heuristic, not a metric distance estimate.
    """

    def __init__(
        self,
        history_size: int = 12,
        min_history: int = 3,
        movement_threshold: float = 0.04,
        max_missing_frames: int = 5,
        event_cooldown_frames: int = 8,
        approach_ratio: float = 1.25,
        recede_ratio: float = 0.80,
    ):
        self.history_size = history_size
        self.min_history = min_history
        self.movement_threshold = movement_threshold
        self.max_missing_frames = max_missing_frames
        self.event_cooldown_frames = event_cooldown_frames
        self.approach_ratio = approach_ratio
        self.recede_ratio = recede_ratio
        self.history = defaultdict(lambda: deque(maxlen=self.history_size))
        self.last_seen: dict = {}
        self.last_event_frame: dict = {}
        self.lost_emitted: set = set()
        self.ever_seen: set = set()
        self.track_class_names: dict = {}

    @staticmethod
    def _center_and_area(track: Track, image_width: int):
        x1, y1, x2, y2 = track.bbox_xyxy
        center_x = ((x1 + x2) / 2.0) / max(1, image_width)
        area = max(0.0, float(x2 - x1)) * max(0.0, float(y2 - y1))
        return center_x, area

    def _emit(self, event_type, track, frame_id, timestamp, metadata=None):
        key = (track.track_id, event_type)
        previous = self.last_event_frame.get(key)
        if previous is not None and frame_id - previous < self.event_cooldown_frames:
            return None
        self.last_event_frame[key] = frame_id
        return Event(
            event_type=event_type,
            frame_id=frame_id,
            timestamp=timestamp,
            class_name=track.class_name,
            track_id=track.track_id,
            confidence=track.confidence,
            message_key=event_type,
            metadata=metadata or {},
        )

    def update(
        self,
        tracks: list[Track],
        frame_id: int,
        timestamp: float,
        image_width: int,
    ) -> list[Event]:
        events: list[Event] = []
        active_ids = set()

        for track in tracks:
            track_id = track.track_id
            active_ids.add(track_id)
            self.last_seen[track_id] = frame_id
            self.lost_emitted.discard(track_id)
            self.track_class_names[track_id] = track.class_name

            center_x, area = self._center_and_area(track, image_width)
            self.history[track_id].append((frame_id, timestamp, center_x, area, track.confidence))

            if track_id not in self.ever_seen:
                self.ever_seen.add(track_id)
                class_name = track.class_name.lower()
                if class_name in {"person", "pedestrian"}:
                    presence_type = "person_presence"
                elif class_name in {"car", "vehicle", "motorcycle", "bicycle", "bus", "truck"}:
                    presence_type = "vehicle_presence"
                else:
                    presence_type = None
                if presence_type:
                    events.append(
                        Event(
                            event_type=presence_type,
                            frame_id=frame_id,
                            timestamp=timestamp,
                            class_name=track.class_name,
                            track_id=track_id,
                            confidence=track.confidence,
                            message_key=presence_type,
                        )
                    )

            history = list(self.history[track_id])
            if len(history) < self.min_history:
                continue

            first, last = history[0], history[-1]
            displacement = last[2] - first[2]
            direction = None
            if displacement >= self.movement_threshold:
                direction = "moving_right"
            elif displacement <= -self.movement_threshold:
                direction = "moving_left"

            if direction:
                event = self._emit(
                    direction,
                    track,
                    frame_id,
                    timestamp,
                    {"normalized_displacement": round(displacement, 4)},
                )
                if event:
                    events.append(event)

            initial_area = first[3]
            current_area = last[3]
            if initial_area > 0:
                area_ratio = current_area / initial_area
                approach_type = None
                if area_ratio >= self.approach_ratio:
                    approach_type = "approaching"
                elif area_ratio <= self.recede_ratio:
                    approach_type = "receding"
                if approach_type:
                    event = self._emit(
                        approach_type,
                        track,
                        frame_id,
                        timestamp,
                        {"bbox_area_ratio": round(area_ratio, 3)},
                    )
                    if event:
                        events.append(event)

        for track_id, last_frame in list(self.last_seen.items()):
            if track_id not in active_ids:
                missing = frame_id - last_frame
                if missing >= self.max_missing_frames and track_id not in self.lost_emitted:
                    self.lost_emitted.add(track_id)
                    last_track_data = self.history.get(track_id)
                    if last_track_data:
                        _, _, _, _, confidence = last_track_data[-1]
                    else:
                        confidence = 0.0
                    class_name = self.track_class_names.get(track_id, "object")
                    events.append(
                        Event(
                            event_type="track_lost",
                            frame_id=frame_id,
                            timestamp=timestamp,
                            class_name=class_name,
                            track_id=track_id,
                            confidence=confidence,
                            message_key="track_lost",
                        )
                    )

                if missing > self.max_missing_frames * 4:
                    self.last_seen.pop(track_id, None)
                    self.history.pop(track_id, None)
                    self.lost_emitted.discard(track_id)
                    self.ever_seen.discard(track_id)
                    self.track_class_names.pop(track_id, None)
                    for key in ("moving_left", "moving_right", "approaching", "receding"):
                        self.last_event_frame.pop((track_id, key), None)

        return events
