# Vision Guide — Person 2 Depth Estimation Comparison (kaggle_t4_reference)

- **Hardware Measured:** Tesla T4 (`kaggle_t4_reference`)
- **Subset Consistency:** `same_subset_sha256=True`, `batch_size=1`, `FP32`
- **Depth Type:** `relative` (inverse depth / disparity — brighter = closer; **NOT meters**)
- **Ground-Truth Caveat:** COCO val2017 provides no ground-truth depth in this project; **no RMSE / AbsRel metrics are claimed**.

## Performance & Footprint Table
| Model | Params_M | Disk_MB | Load_s | Pre_ms_mean | Inf_ms_mean | Post_ms_mean | E2E_ms_mean | E2E_ms_p95 | E2E_FPS | Peak_VRAM_Alloc_MB | Peak_VRAM_Res_MB | Valid_Outputs | Mean_Norm_Std | Errors |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MiDaS Small (v2.1) | 21.32 | 81.78 | 0.682 | 3.964 | 15.36 | 0.926 | 20.363 | 23.036 | 49.11 | 231.24 | 258.0 | 50/50 | 0.268 | 0 |
| Depth Anything V2 Small | 24.79 | 94.58 | 0.256 | 5.598 | 46.81 | 0.966 | 53.499 | 79.004 | 18.69 | 369.35 | 706.0 | 50/50 | 0.256 | 0 |

## Inter-Model Relative Ordering Agreement (Not GT Accuracy)
- Images compared: `50`
- Mean Pearson `r`: `0.8786`
- Mean Spearman `rho`: `0.864` (median `0.9014`)

## Visual Inspection Checklist (Fill After Viewing Side-by-Side Grid & Local P4000 Run)
- Do foreground objects (people/cars/chairs) separate clearly from the background?
- How sharp are thin objects (poles, chair legs, bicycle frames) and object boundaries?
- Are there artifacts on sky, glass/reflective surfaces, dark corners, or flat walls?
