"""Torchvision labels start at one. The saved list excludes background."""

import torch
from torchvision.models.detection import fasterrcnn_resnet50_fpn_v2
from torchvision.transforms.functional import to_tensor

CLASSES = (
    "person",
    "car",
    "motorcycle",
    "bicycle",
    "bus",
    "truck",
    "traffic_light",
    "pedestrian_crossing",
    "chair",
    "bottle",
    "cup",
    "cell_phone",
    "laptop",
    "book",
    "backpack",
    "dining_table",
    "keyboard",
    "tv",
)


def validate(checkpoint):
    for key, expected in {"num_classes": 19, "min_size": 640, "max_size": 800}.items():
        if checkpoint.get(key) != expected:
            raise ValueError(f"Expected {key}={expected}")
    if tuple(checkpoint.get("class_names", ())) != CLASSES:
        raise ValueError("Faster R-CNN foreground class order mismatch")
    if not isinstance(checkpoint.get("model_state_dict"), dict):
        raise ValueError("Missing model_state_dict")


def load(path, device):
    checkpoint = torch.load(path, map_location="cpu", weights_only=True)
    validate(checkpoint)
    model = fasterrcnn_resnet50_fpn_v2(
        weights=None,
        weights_backbone=None,
        num_classes=checkpoint["num_classes"],
        min_size=checkpoint["min_size"],
        max_size=checkpoint["max_size"],
    )
    model.load_state_dict(checkpoint["model_state_dict"], strict=True)
    labels = ["__background__", *checkpoint["class_names"]]
    return model.to(device).eval(), labels


def predict(model, image, device, threshold):
    return model([to_tensor(image).to(device)])[0]
