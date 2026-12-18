# Vision Guide — Person 2 Detection Comparison Report (kaggle_t4_reference)

- **Hardware Measured:** Tesla T4 (`kaggle_t4_reference`)
- **Subset Consistency:** `same_subset_sha256=True`, `batch_size=1`, `FP32`
- **Decision Status:** `PENDING_NO_FINAL_WINNER` — Person 1 corrected Full COCO (5,000 imgs) metrics are still PENDING | Current timings come from Tesla T4 (kaggle_t4_reference), NOT local Windows Quadro P4000

> **Important:** Do not treat Kaggle Tesla T4 numbers as local Windows Quadro P4000 numbers. Do not lock the final detector winner until Person 1 delivers corrected Full COCO val2017 metrics and local P4000 timings are logged.

## 1. Accuracy & Footprint
| Model | Input | Params_M | Disk_MB | Prev_Smoke50_mAP | P1_Full_mAP50_95 | P1_Full_mAP50 |
| --- | --- | --- | --- | --- | --- | --- |
| YOLO11n | 640x640 | 2.62 | 5.35 | 0.3584 | PENDING | PENDING |
| RT-DETR R18VD | 640x640 | 20.17 | 77.16 | 0.435 | PENDING | PENDING |
| SSDLite MobileNetV3-Large | 320x320 | 3.44 | 13.42 | 0.2093 | PENDING | PENDING |

## 2. Speed (batch_size=1, ms)
| Model | Load_s | Pre_ms_mean | Inf_ms_mean | Post_ms_mean | E2E_ms_mean | E2E_ms_median | E2E_ms_p95 | Inf_FPS | E2E_FPS |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| YOLO11n | 0.066 | 1.76 | 11.273 | 2.029 | 15.183 | 14.356 | 16.681 | 88.71 | 65.86 |
| RT-DETR R18VD | 0.43 | 4.81 | 38.628 | 1.352 | 44.931 | 44.446 | 48.373 | 25.89 | 22.26 |
| SSDLite MobileNetV3-Large | 0.211 | 0.918 | 36.93 | 0.326 | 38.303 | 37.594 | 47.451 | 27.08 | 26.11 |

*Note: TorchVision SSDLite performs internal resize(320) and NMS inside `model()`, so compare End-to-End latency/FPS (`E2E_ms_mean`, `E2E_FPS`) as the fair cross-model speed metric.*

## 3. Memory, Stability & Interface Compatibility
| Model | Peak_VRAM_Alloc_MB | Peak_VRAM_Res_MB | Ref_Pct_8GB_VRAM | RAM_Growth_MB | Valid_Outputs | Errors | Class_ID_Scheme | Person_ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| YOLO11n | 86.01 | 128.0 | 1.56 | 36.02 | 50/50 | 0 | coco80_0_indexed | [0] |
| RT-DETR R18VD | 215.38 | 302.0 | 3.69 | 6.38 | 50/50 | 0 | hf_id2label_coco80_0_indexed | [0] |
| SSDLite MobileNetV3-Large | 67.79 | 144.0 | 1.76 | 2.31 | 50/50 | 0 | torchvision_coco91_1_indexed | [1] |

**Class ID Alignment Note:** ALIGN NEEDED: Models use different class_id indexing (YOLO11n & RT-DETR R18VD = 0-indexed COCO-80 where person=0; TorchVision SSDLite = 1-indexed COCO-91 where person=1). Confirm canonical mapping with Person 1 & Person 3 before final integration.

## 4. Five-Dimension Selection Matrix
- **Accuracy** (`PENDING_PERSON_1`): Which model achieves the best corrected Full COCO mAP? — Awaiting Person 1 Full COCO val2017 (5,000 imgs). Preliminary 50-img smoke mAP50-95 only: YOLO11n=0.3584, RT-DETR=0.4350, SSDLite=0.2093.
- **Speed** (`REFERENCE_ONLY (kaggle_t4_reference)`): Which model gives suitable FPS and low latency on P4000? — Fastest E2E on current GPU: YOLO11n (65.86 FPS, mean=15.18 ms, p95=16.68 ms). Must be re-measured on Windows Quadro P4000.
- **Memory** (`REFERENCE_ONLY (kaggle_t4_reference)`): Does VRAM stay within 8 GB alongside Depth + Tracking + UI? — Lowest peak reserved VRAM on current GPU: YOLO11n (128.0 MB). Final headroom check requires running Detection + Depth + Tracker together on Quadro P4000.
- **Stability** (`PASS`): Does inference run across varied images with zero crashes/errors? — {'YOLO11n': '50/50 valid, 0 errors', 'RT-DETR R18VD': '50/50 valid, 0 errors', 'SSDLite MobileNetV3-Large': '50/50 valid, 0 errors'}
- **Integration** (`CONTRACT_VERIFIED_ALIGN_CLASS_ID`): Are outputs compatible with Tracking, Depth, and UI contracts? — All 3 match modules/detector.py JSON schema. ALIGN NEEDED: Models use different class_id indexing (YOLO11n & RT-DETR R18VD = 0-indexed COCO-80 where person=0; TorchVision SSDLite = 1-indexed COCO-91 where person=1). Confirm canonical mapping with Person 1 & Person 3 before final integration.
