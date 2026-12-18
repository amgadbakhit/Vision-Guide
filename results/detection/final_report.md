# Person 1 Final COCO Evaluation Report (5,000 Images)

**Notebook:** `vision_guide_detection_full_coco.ipynb` (`amgadbakheet/vision-guide-06-full-coco-evaluation`)  
**Dataset:** Full COCO `val2017` (`5,000` unique images, `80` categories)  
**Evaluation Hardware:** Kaggle `NvidiaTeslaT4`  
**Intended Local Deployment Hardware:** Windows PC with `NVIDIA Quadro P4000` (8 GB VRAM, Driver `572.76`)

> **Hardware Disclaimer:** All latency, FPS, and VRAM numbers below were measured on Kaggle **NVIDIA Tesla T4**. They are **not** equivalent to local **NVIDIA Quadro P4000** performance and must be re-benchmarked locally once PyTorch/CUDA is installed on the target PC.

---

## 1. Full COCO Accuracy Metrics (`conf >= 0.001`, `IoU=0.50:0.95`, `maxDets=[1, 10, 100]`)

| Model | AP@0.5:0.95 | AP@0.5 | AP@0.75 | AP Small | AP Medium | AP Large | AR@100 | Detections Submitted |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **YOLO11n** | `0.3830` | `0.5502` | `0.4077` | `0.1910` | `0.4195` | `0.5564` | `0.5296` | `466,872` |
| **RT-DETR R18VD** | **`0.4642`** | **`0.6372`** | **`0.5028`** | **`0.2839`** | **`0.4968`** | **`0.6295`** | **`0.6872`** | `1,500,000` |
| **SSDLite MobileNetV3-Large** | `0.2127` | `0.3430` | `0.2208` | `0.0108` | `0.2016` | `0.4436` | `0.3338` | `1,498,338` |

Per-class AP for all 80 COCO categories (240 rows) is saved in `../results/per_class_ap.csv`.

---

## 2. Deployment Benchmark (`conf >= 0.35`, Tesla T4)

| Model | E2E Mean (ms) | Median (ms) | P95 (ms) | E2E FPS | Peak VRAM (MB) | Load Time (s) | Params | Weight Size (MB) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **YOLO11n** | **`12.18`** | **`12.06`** | **`14.13`** | **`82.08`** | **`76.00`** | `1.033` | `2,624,080` | `5.35` |
| **RT-DETR R18VD** | `45.59` | `45.41` | `47.55` | `21.93` | `207.84` | `3.469` | `20,174,608` | `77.09` |
| **SSDLite MobileNetV3-Large** | `44.01` | `42.97` | `54.99` | `22.72` | `108.98` | **`0.879`** | `3,440,060` | `13.25` |

---

## 3. Audit & Validation Summary

- **Unique Images Evaluated:** `5,000 / 5,000` (`unique_images_verified = true` for all 3 models).
- **Label Mapping Audit:** `unknown_predictions = 0`, `unmapped_labels = []` for all 3 models (all 6 RT-DETR aliases including `motorbike -> motorcycle` [ID 4] verified).
- **Bounding Box Audit:**
  - `YOLO11n`: `0` OOB in `evaluation_0.001` (`65` zero-area boxes removed out of `466,937`); `0` OOB in `deployment_0.35` (`20,122` valid). Final OOB = `0`.
  - `RT-DETR R18VD`: `192,106` OOB boxes clipped in `evaluation_0.001` (`1,500,000` valid); `3,909` OOB boxes clipped in `deployment_0.35` (`40,649` valid). Final OOB = `0`.
  - `SSDLite MobileNetV3-Large`: `0` OOB in both passes (`1,498,338` eval, `13,660` deploy). Final OOB = `0`.

---

## 4. Recommended Deployment Configuration

- **Default Real-Time Model:** `yolo11n` (`confidence_threshold=0.35`, `device="cuda"` with `"cpu"` fallback).
- **High-Accuracy Alternative:** `rtdetr` (`confidence_threshold=0.35`) when small-object recall (`AP_small = 0.2839`) or maximum accuracy (`AP = 0.4642`) is prioritized over frame rate.
- **Comparison Baseline:** `ssdlite` retained for ablation and lightweight comparison.
- **Known Limitations:** COCO 80 classes do not include specialized assistive classes such as stairs, curbs, or tactile paving; `YOLO11n` uses `AGPL-3.0`; local Quadro P4000 (`sm_61`) requires a compatible PyTorch CUDA wheel.
