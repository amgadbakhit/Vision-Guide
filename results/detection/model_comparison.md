# Model Comparison — Accuracy vs Speed & Vision Guide Selection

## Side-by-Side Comparison (5,000 COCO `val2017` Images, Tesla T4)

| Criterion | YOLO11n | RT-DETR R18VD | SSDLite MobileNetV3-Large |
| :--- | :---: | :---: | :---: |
| **Role in Vision Guide** | **Default (Real-Time)** | **High-Accuracy Alternative** | **Comparison Baseline** |
| **mAP@0.5:0.95** | `0.3830` | **`0.4642`** | `0.2127` |
| **mAP@0.5** | `0.5502` | **`0.6372`** | `0.3430` |
| **AP Small / Medium / Large** | `0.1910 / 0.4195 / 0.5564` | **`0.2839 / 0.4968 / 0.6295`** | `0.0108 / 0.2016 / 0.4436` |
| **E2E FPS (Tesla T4, conf=0.35)** | **`82.08`** | `21.93` | `22.72` |
| **E2E Mean / P95 Latency** | **`12.18 ms / 14.13 ms`** | `45.59 ms / 47.55 ms` | `44.01 ms / 54.99 ms` |
| **Peak VRAM** | **`76.00 MB`** | `207.84 MB` | `108.98 MB` |
| **Parameters / Weight Size** | **`2.62M / 5.35 MB`** | `20.17M / 77.09 MB` | `3.44M / 13.25 MB` |
| **License** | `AGPL-3.0` | `Apache-2.0` | `BSD-3-Clause` |

## Key Vision Guide Navigation Categories (`AP@0.5:0.95`)

| Category | YOLO11n | RT-DETR R18VD | SSDLite MobileNetV3-Large |
| :--- | :---: | :---: | :---: |
| `person` | `0.5217` | `0.5821` | `0.2801` |
| `car` | `0.3667` | `0.4554` | `0.1028` |
| `bicycle` | `0.2687` | `0.3316` | `0.1351` |
| `motorcycle` | `0.4188` | `0.5130` | `0.2695` |
| `bus` | `0.6234` | `0.7126` | `0.4633` |
| `traffic light` | `0.2128` | `0.2820` | `0.0332` |
| `stop sign` | `0.6003` | `0.6781` | `0.4091` |
| `chair` | `0.2526` | `0.3250` | `0.1034` |

## Selection Rationale
- **YOLO11n** is the default because it runs **3.74× faster** (`82.08` vs `21.93` FPS) with **2.73× less VRAM** (`76.00` vs `207.84` MB), leaving GPU headroom for depth estimation, tracking, and speech.
- **RT-DETR R18VD** is retained as the high-accuracy alternative (`+0.0812` mAP@0.5:0.95) for scenarios where small-object detection (`traffic light`, `person` at distance) outweighs FPS.
- **SSDLite MobileNetV3-Large** is retained for baseline comparison.
