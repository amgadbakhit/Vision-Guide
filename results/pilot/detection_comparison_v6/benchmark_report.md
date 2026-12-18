# Detection Comparison Benchmark Report (Version 6)

- **Images Evaluated:** 50 COCO `val2017` images (controlled smoke test)
- **Evaluation Confidence Threshold (`COCOeval`):** `0.001`
- **Deployment Confidence Threshold (Latency/FPS/Visuals):** `0.35`
- **Note:** Version 6 `e2e_fps` uses `time.perf_counter()` + `torch.cuda.synchronize()` and is not directly comparable to Version 5 CUDA-Event FPS.

## Version 6 vs Version 5 Preliminary Comparison

| Model | V5 mAP@0.5:0.95 (conf=0.35) | V6 mAP@0.5:0.95 (conf=0.001) | V6 E2E Mean ms | V6 E2E FPS | V6 Peak VRAM (MB) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| YOLO11n | 0.3584 | 0.4518 | 12.14 | 82.36 | 75.97 |
| RT-DETR R18VD | 0.435 | 0.563 | 45.39 | 22.03 | 207.84 |
| SSDLite MobileNetV3-Large | 0.2093 | 0.2826 | 44.89 | 22.28 | 83.66 |
