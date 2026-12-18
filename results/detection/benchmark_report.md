# Benchmark Report — Latency, FPS, VRAM & Hardware Notes

**Measurement Methodology (Version 6.1 / Full COCO):**
- Wall-clock end-to-end latency measured per image (`batch_size=1`, `warmup_runs=3`) using `time.perf_counter()` bracketed by `torch.cuda.synchronize()` on **Kaggle NVIDIA Tesla T4** at `confidence_threshold=0.35`.
- Includes image preprocessing, model forward pass, postprocessing, and box extraction.
- Peak VRAM measured via `torch.cuda.max_memory_allocated()`.

## Tesla T4 Measured Benchmarks (5,000 Images)

| Model | E2E Mean (ms) | E2E Median (ms) | E2E P95 (ms) | GPU Event Mean (ms) | E2E FPS | Peak VRAM (MB) | Model Load (s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **YOLO11n** | `12.18` | `12.06` | `14.13` | `12.13` | `82.08` | `76.00` | `1.033` |
| **RT-DETR R18VD** | `45.59` | `45.41` | `47.55` | `45.54` | `21.93` | `207.84` | `3.469` |
| **SSDLite MobileNetV3-Large** | `44.01` | `42.97` | `54.99` | `43.96` | `22.72` | `108.98` | `0.879` |

## Local Deployment Target: NVIDIA Quadro P4000 (8 GB VRAM)

- **Important:** Tesla T4 (Turing, `sm_75`, Tensor Cores) measurements are **not** equivalent to the local **Quadro P4000** (Pascal, `sm_61`, Driver `572.76`).
- Local `torch` / `torchvision` are not yet installed in the Windows Python `3.12.9` environment; therefore, Quadro P4000 FPS/latency remain **unverified** until local dependencies are installed and `tests/` are run on hardware.
- Ensure sequential unloading (`unload_detector` / `switch_detector`) is used in Streamlit so only one model occupies VRAM alongside depth/tracking modules.
