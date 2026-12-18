import unittest
from records import Event
from reasoning.message_engine import MessageEngine


class Regression(unittest.TestCase):
    def test_arabic_and_english_messages(self):
        event = Event(
            event_type="object_left",
            class_name="person",
            message_key="object_left",
            confidence=0.9,
        )
        engine = MessageEngine()
        arabic = engine.build_messages([event], "ar")
        english = engine.build_messages([event], "en")
        assert "اليسرى" in arabic[0].text
        assert "left" in english[0].text.lower()

    def test_duplicate_events_are_deduplicated(self):
        event = Event(
            event_type="object_left",
            class_name="person",
            track_id=1,
            message_key="object_left",
        )
        messages = MessageEngine().build_messages([event, event], "en")
        assert len(messages) == 1
