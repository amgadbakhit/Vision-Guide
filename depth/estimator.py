"""Both models produce a relative inverse-depth map. Higher values mean closer."""

import cv2
import numpy as np
from PIL import Image
import torch
from torch.nn.functional import interpolate

from config import DEPTH, FILES, select_device, inventory
from records import DepthResult


class DepthEstimator:
    def __init__(self, name, device="auto"):
        if name not in DEPTH:
            raise ValueError(f"Unknown depth model {name}")
        self.name = name
        self.device = select_device(device)
        path = FILES[name]
        if not inventory()[name]:
            raise FileNotFoundError(path)
        if name == "midas_small":
            from .midas import Small

            self.model = Small()
            self.model.load_state_dict(
                torch.load(path, map_location="cpu", weights_only=True), strict=True
            )
        else:
            from transformers import AutoImageProcessor, AutoModelForDepthEstimation

            self.processor = AutoImageProcessor.from_pretrained(path, local_files_only=True)
            self.model = AutoModelForDepthEstimation.from_pretrained(path, local_files_only=True)
        self.model.to(self.device).eval()

    @torch.inference_mode()
    def predict(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        height, width = rgb.shape[:2]
        if self.name == "midas_small":
            from .midas import transform

            prediction = self.model(transform(rgb).unsqueeze(0).to(self.device))
        else:
            inputs = self.processor(images=Image.fromarray(rgb), return_tensors="pt").to(
                self.device
            )
            prediction = self.model(**inputs).predicted_depth
        # Each detection box uses original frame coordinates.
        resized = interpolate(
            prediction[:, None].float(), (height, width), mode="bicubic", align_corners=False
        )
        values = resized[0, 0].cpu().numpy()
        if not np.isfinite(values).all():
            raise ValueError("Non-finite depth prediction")
        return DepthResult(
            values,
            image_width=width,
            image_height=height,
            near_is_high=True,
            metadata={"model_name": self.name, "device": self.device},
        )
