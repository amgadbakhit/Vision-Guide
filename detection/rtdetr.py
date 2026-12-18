import torch


def load(path, device):
    from transformers import RTDetrConfig, RTDetrForObjectDetection, RTDetrImageProcessor

    checkpoint = torch.load(path, map_location="cpu", weights_only=True)
    config = RTDetrConfig(**checkpoint["config"])
    model = RTDetrForObjectDetection(config)
    model.load_state_dict(checkpoint["state_dict"], strict=True)
    processor = RTDetrImageProcessor(**checkpoint["processor_config"])
    return (model.to(device).eval(), processor), config.id2label


def predict(bundle, image, device, threshold):
    model, processor = bundle
    inputs = processor(images=image, return_tensors="pt").to(device)
    outputs = model(**inputs)
    sizes = torch.tensor([[image.height, image.width]], device=device)
    return processor.post_process_object_detection(
        outputs, threshold=threshold, target_sizes=sizes
    )[0]
