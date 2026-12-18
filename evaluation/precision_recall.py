"""Optional fixed-threshold precision/recall for the three COCO detectors."""

import argparse
import json
from pathlib import Path
import cv2
from detection.detector import Detector


def compute_iou_xyxy(box_a, box_b) -> float:
    ax1, ay1, ax2, ay2 = box_a
    bx1, by1, bx2, by2 = box_b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    area_a = max(0.0, ax2 - ax1) * max(0.0, ay2 - ay1)
    area_b = max(0.0, bx2 - bx1) * max(0.0, by2 - by1)
    union = area_a + area_b - inter
    return inter / union if union > 0.0 else 0.0


def evaluate_precision_recall(
    val2017_dir: Path,
    annotations_json: Path,
    model_name: str,
    conf_th: float = 0.35,
    iou_th: float = 0.50,
    device: str = "auto",
    max_images: int = 50,
):
    """Run one-to-one GT matching at fixed confidence and IoU thresholds."""
    with open(annotations_json, "r", encoding="utf-8") as f:
        coco_data = json.load(f)

    images = sorted(coco_data["images"], key=lambda x: x["file_name"])[:max_images]
    gt_by_img = {}
    for ann in coco_data["annotations"]:
        if ann.get("iscrowd", 0):
            continue
        x, y, w, h = ann["bbox"]
        gt_by_img.setdefault(ann["image_id"], []).append(
            {"category_id": ann["category_id"], "bbox_xyxy": [x, y, x + w, y + h]}
        )

    detector = Detector(model_name, device)
    tp = fp = fn = 0
    for meta in images:
        img_path = val2017_dir / meta["file_name"]
        frame = cv2.imread(str(img_path))
        if frame is None:
            raise ValueError(f"Cannot read {img_path}")
        preds = detector.predict(frame, conf_th)
        gts = gt_by_img.get(meta["id"], [])
        matched_gt = set()
        for pred in sorted(preds, key=lambda d: d.confidence, reverse=True):
            best_iou = 0.0
            best_idx = -1
            for idx, gt in enumerate(gts):
                if idx in matched_gt or gt["category_id"] != pred.class_id:
                    continue
                iou = compute_iou_xyxy(pred.bbox_xyxy, gt["bbox_xyxy"])
                if iou > best_iou:
                    best_iou = iou
                    best_idx = idx
            if best_idx >= 0 and best_iou >= iou_th:
                matched_gt.add(best_idx)
                tp += 1
            else:
                fp += 1
        fn += len(gts) - len(matched_gt)
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    return {
        "model": model_name,
        "images_evaluated": len(images),
        "conf_threshold": conf_th,
        "iou_threshold": iou_th,
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "Precision": round(precision, 4),
        "Recall": round(recall, 4),
        "F1_score": round(f1, 4),
    }


def main():
    parser = argparse.ArgumentParser(
        description="Targeted COCO val2017 Precision/Recall evaluation"
    )
    parser.add_argument("--val2017-dir", type=Path, required=True)
    parser.add_argument("--annotations", type=Path, required=True)
    parser.add_argument("--device", type=str, default="auto")
    parser.add_argument("--max-images", type=int, default=50)
    args = parser.parse_args()

    for m in ("yolo11n", "rtdetr", "ssdlite"):
        print(
            json.dumps(
                evaluate_precision_recall(
                    args.val2017_dir,
                    args.annotations,
                    m,
                    device=args.device,
                    max_images=args.max_images,
                ),
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
