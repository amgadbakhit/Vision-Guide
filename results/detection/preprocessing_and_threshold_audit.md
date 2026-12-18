# Preprocessing & Threshold Audit

## 1. Per-Model Preprocessing & Postprocessing Pipeline

| Stage | YOLO11n (`ultralytics`) | RT-DETR R18VD (`transformers`) | SSDLite MobileNetV3-Large (`torchvision`) |
| :--- | :--- | :--- | :--- |
| **Input Format** | RGB `PIL.Image` (converted from Path/PIL/BGR NumPy in `preprocessing.py`) | RGB `PIL.Image` | RGB `PIL.Image` |
| **Resizing Method** | Letterbox resize (preserves aspect ratio with stride-32 padding) | `RTDetrImageProcessor` resize to `640x640` | `SSDLite320_MobileNet_V3_Large_Weights.DEFAULT.transforms()` (`320x320` internal resize) |
| **Input Tensor Shape** | `(1, 3, H_pad, W_pad)` (`640` longest side) | `(1, 3, 640, 640)` | `(1, 3, 320, 320)` (via GeneralizedRCNNTransform) |
| **Normalization** | `[0, 255]` -> `[0.0, 1.0]` (`x / 255.0`) | Rescale `1/255` (`RTDetrImageProcessor` defaults) | `transforms()` converts to `[0.0, 1.0]` + internal `image_mean=[0.485,0.456,0.406]`, `image_std=[0.229,0.224,0.225]` |
| **Color Channel Order** | RGB (Ultralytics handles PIL RGB directly) | RGB | RGB |
| **NMS** | Built-in Ultralytics NMS (`max_det=300`) | None (DETR end-to-end set prediction) | Built-in Torchvision NMS |
| **Box Coordinate Restoration** | `res.boxes.xyxy` in original image pixels | `post_process_object_detection(..., target_sizes=[(H, W)])` in original image pixels | `pred["boxes"]` in original image pixels |
| **Shared Final Validation** | `validate_and_clip_boxes()` clips to `[0, W] x [0, H]`, rejects NaN/degenerate boxes, maps COCO ID | Same | Same |

> **Why preprocessing differs:** Each pretrained model was trained with its own resizing and normalization contract. Forcing identical tensor transforms would degrade pretrained accuracy. All models receive the **same unmodified original RGB image** and restore boxes back to **original image pixel coordinates**.

---

## 2. Threshold Separation

- **A. Evaluation Confidence Threshold (`0.001`):** Used for `COCOeval` (`IoU=0.50:0.95`, `maxDets=[1, 10, 100]`) so the full precision-recall curve is integrated without truncating recall.
- **B. Deployment Confidence Threshold (`0.35`):** Default runtime threshold for Streamlit, local Quadro P4000 latency/FPS benchmarking, and user-facing obstacle alerts (`confidence_threshold` is configurable per `predict()` call).
