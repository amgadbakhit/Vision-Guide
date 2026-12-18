# Local NVIDIA Quadro P4000 Benchmark Report

**Hardware:** `NVIDIA Quadro P4000` (`8192 MiB` VRAM, Compute Capability `6.1` / `sm_61`, Driver `572.76`, CUDA Runtime `12.6`)  
**Environment:** `D:\Vision-Guide\.venv-p4000` (`Python 3.12.9`, `torch 2.14.1+cu126`, `torchvision 0.29.1+cu126`, `ultralytics 8.4.245`, `transformers 5.27.1`)  
**Test Images:** 4 local images in `D:\Vision-Guide\test_images\` (primary sample: `photo_2026-12-17_21-06-34.jpg`, `740x492`), `confidence_threshold=0.35`, 3 warmup runs + 12 timed runs (`time.perf_counter()` + `torch.cuda.synchronize()`).

> **Important:** These are **actual local Quadro P4000 measurements** and must **not** be confused with the Kaggle **NVIDIA Tesla T4** measurements (`82.08` FPS for YOLO11n on T4 vs `23.77` FPS on Quadro P4000).

---

## Measured Local Quadro P4000 Results (`conf=0.35`, `device="cuda"`)

| Model | Actual Class | Checkpoint Used | Primary Detections (`740x492`) | Mean Latency (ms) | FPS | Peak VRAM (MB) | Load Time (s) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **YOLO11n** | `YoloDetector` | `Person1_Detection_Delivery\yolo11n.pt` | `19` | **`42.07`** | **`23.77`** | `199.73` | **`0.374`** |
| **RT-DETR R18VD** | `RtDetrDetector` | `PekingU/rtdetr_r18vd` (HF cache) | `48` | `115.54` | `8.66` | `206.84` | `3.558` |
| **SSDLite MobileNetV3-Large** | `SsdLiteDetector` | `SSDLite320_MobileNet_V3_Large_Weights.DEFAULT` | `4` | `148.98` | `6.71` | **`92.25`** | `6.173` |

*(SSDLite's `6.173s` load time included its first-time Torch Hub `.pth` download.)*

---

## Local Deployment Takeaway

- **YOLO11n** is **2.75× faster** than RT-DETR R18VD (`23.77` vs `8.66` FPS) on the Quadro P4000 and is the clear default for real-time webcam/video inference.
- **RT-DETR R18VD** (`8.66` FPS) is viable for still-image inspection or lower-FPS high-accuracy mode.
- **Peak VRAM** for all three models is under `210 MB` on the 8 GB Quadro P4000, leaving >7.5 GB VRAM headroom for depth estimation and tracking.
