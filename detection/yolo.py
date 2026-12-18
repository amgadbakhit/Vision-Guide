def load(path, device):
    from ultralytics import YOLO

    model = YOLO(str(path))
    model.to(device)
    model.model.eval()
    return model, model.names


def predict(model, image, device, threshold):
    result = model.predict(image, conf=threshold, max_det=300, device=device, verbose=False)[0]
    return [
        (result.names[int(index)], score, box)
        for *box, score, index in result.boxes.data.tolist()
    ]
