# Vision Guide — Person 2 Object Tracking Comparison (kaggle_t4_reference)

- **Status:** `PROPOSED_NEW_DECISION` (Tracking was NOT in the original Handover; finalize after real video tests.)
- **Evaluation Type:** Operational / qualitative only — **no MOTA / IDF1 claimed**.

## Test 1: Controlled Operational Stress Test (Equal Buffer = 15 Frames)
| Tracker | Valid Contract | Visible Match % | ID Switches | Fragmentations | False Tracks | Tracker Mean (ms) | Tracker FPS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SORT | 200/200 | 89.04 | 2 | 3 | 0 | 0.446 | 2241.0 |
| ByteTrack | 200/200 | 93.08 | 1 | 2 | 0 | 0.377 | 2651.7 |

## Test 2: End-to-End Pipeline Smoke (`YOLO11n` -> Tracker)
- Video origin: `synthetic_composed_coco_actors_smoke_only` (90 frames)
- Detector mean: `13.84 ms` | ByteTrack E2E: `70.87 FPS` | SORT E2E: `71.02 FPS`

## Next Required Validation
Run `modules/tracker.py` on real recorded street/camera video sequences locally on **Windows / Quadro P4000** before locking the final tracking choice (or escalating to DeepSORT if long occlusions dominate).
