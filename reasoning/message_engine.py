from reasoning.labels import label
from records import Event, GuidanceMessage

MESSAGES = {
    "object_left": {
        "ar": "يوجد {class_name} في الجهة اليسرى.",
        "en": "A {class_name} is on the left.",
    },
    "object_center": {
        "ar": "يوجد {class_name} في المنتصف.",
        "en": "A {class_name} is in the center.",
    },
    "object_right": {
        "ar": "يوجد {class_name} في الجهة اليمنى.",
        "en": "A {class_name} is on the right.",
    },
    "relative_near": {
        "ar": "يوجد {class_name} يبدو أقرب نسبيًا.",
        "en": "A {class_name} appears relatively closer.",
    },
    "relative_far": {
        "ar": "يوجد {class_name} يبدو أبعد نسبيًا.",
        "en": "A {class_name} appears relatively farther away.",
    },
    "moving_left": {
        "ar": "{class_name} يتحرك إلى اليسار.",
        "en": "The {class_name} is moving left.",
    },
    "moving_right": {
        "ar": "{class_name} يتحرك إلى اليمين.",
        "en": "The {class_name} is moving right.",
    },
    "approaching": {
        "ar": "{class_name} يبدو أنه يقترب.",
        "en": "The {class_name} appears to be approaching.",
    },
    "receding": {
        "ar": "{class_name} يبدو أنه يبتعد.",
        "en": "The {class_name} appears to be moving away.",
    },
    "track_lost": {
        "ar": "فقد النظام تتبع {class_name}.",
        "en": "The system lost track of the {class_name}.",
    },
    "person_presence": {
        "ar": "يوجد شخص في المشهد.",
        "en": "A person is present in the scene.",
    },
    "vehicle_presence": {
        "ar": "توجد مركبة في المشهد.",
        "en": "A vehicle is present in the scene.",
    },
    "unknown": {
        "ar": "لم أتمكن من تحديد الوضع بثقة.",
        "en": "The scene could not be determined confidently.",
    },
}

PRIORITIES = {
    "approaching": 1,
    "relative_near": 2,
    "moving_left": 3,
    "moving_right": 3,
    "object_left": 4,
    "object_right": 4,
    "object_center": 5,
    "person_presence": 6,
    "vehicle_presence": 6,
    "receding": 7,
    "relative_far": 8,
    "track_lost": 8,
}


class MessageEngine:
    def build_messages(self, events: list[Event], language: str = "ar") -> list[GuidanceMessage]:
        language = "ar" if language not in {"ar", "en"} else language
        ordered = sorted(
            events,
            key=lambda event: PRIORITIES.get(event.message_key or event.event_type, 9),
        )
        messages = []
        seen = set()

        for event in ordered:
            key = event.message_key or event.event_type
            template = MESSAGES.get(key, MESSAGES["unknown"])[language]
            identity = (key, event.track_id, event.class_name)
            if identity in seen:
                continue
            seen.add(identity)
            text = template.format(class_name=label(event.class_name, language))
            messages.append(
                GuidanceMessage(
                    message_key=key,
                    text=text,
                    language=language,
                    priority=PRIORITIES.get(key, 9),
                    track_id=event.track_id,
                )
            )
        return messages
