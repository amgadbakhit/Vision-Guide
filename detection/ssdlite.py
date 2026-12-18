import torch
from torchvision.models.detection import ssdlite320_mobilenet_v3_large
from torchvision.transforms.functional import to_tensor


def load(path, device):
    checkpoint = torch.load(path, map_location="cpu", weights_only=True)
    model = ssdlite320_mobilenet_v3_large(weights=None, weights_backbone=None)
    model.load_state_dict(checkpoint["state_dict"], strict=True)
    return model.to(device).eval(), checkpoint["categories"]


def predict(model, image, device, threshold):
    return model([to_tensor(image).to(device)])[0]
