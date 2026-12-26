# -*- coding: utf-8 -*-
"""
test_scroll_regression.py - Bộ kiểm thử hồi quy & Capture Bug cho scroll_remover.py.

Cách dùng:
  1. Chạy toàn bộ test hồi quy (và xuất ảnh đối chiếu Before | Mask | After vào debug_previews/):
       python test_scroll_regression.py
  2. Lưu một case lỗi mới từ debug_previews/scroll_crop_<idx>.png:
       python test_scroll_regression.py --capture 0 --id ten_bug_moi --note "Mô tả lỗi"
     hoặc từ đường dẫn ảnh bất kỳ:
       python test_scroll_regression.py --image path/to/crop.png --id ten_bug_moi --note "Mô tả lỗi"
"""

import argparse
import datetime
import json
import os
import shutil
import sys
import cv2
import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CASES_DIR = os.path.join(SCRIPT_DIR, "regression_cases")
IMAGES_DIR = os.path.join(CASES_DIR, "images_scroll")
CASES_FILE = os.path.join(CASES_DIR, "scroll_cases.json")
PREVIEW_DIR = os.path.join(SCRIPT_DIR, "debug_previews_scroll")

sys.path.insert(0, SCRIPT_DIR)
from scroll_remover import remove_scrollbars_from_image, make_debug_preview


def measure_residual_diff(img_bgr, det):
    """Đo độ chênh lệch độ sáng trung bình giữa lõi vùng thanh scroll với 2 cột nền sát cạnh."""
    h, w = img_bgr.shape[:2]
    x1, y1, x2, y2 = det["x1"], det["y1"], det["x2"], det["y2"]
    lx = max(0, x1 - 1)
    rx = min(w - 1, x2)
    f = img_bgr.astype(np.float32)
    bg_mid = 0.5 * (f[y1:y2, lx] + f[y1:y2, rx])
    core_l = min(x2 - 1, x1 + 1)
    core_r = max(core_l + 1, x2 - 1)
    core = f[y1:y2, core_l:core_r].mean(axis=1)
    return float(np.median(np.abs(np.mean(core - bg_mid, axis=1))))


def check_case(case, save_preview=True):
    img_path = os.path.join(CASES_DIR, case["image"])
    if not os.path.exists(img_path):
        return False, [f"Không tìm thấy ảnh fixture: {img_path}"], ""

    orig_bgr = cv2.imread(img_path)
    if orig_bgr is None:
        return False, [f"Không đọc được ảnh: {img_path}"], ""

    cleaned_bgr, detections, mask_u8 = remove_scrollbars_from_image(
        orig_bgr, search_right_px=min(60, orig_bgr.shape[1])
    )
    exp = case.get("expected", {})
    errors = []

    should_detect = exp.get("should_detect", True)
    min_dets = exp.get("min_detections", 1 if should_detect else 0)
    max_dets = exp.get("max_detections", 99 if should_detect else 0)
    detected_cnt = len(detections)

    if detected_cnt < min_dets or detected_cnt > max_dets:
        errors.append(f"detections: kỳ vọng [{min_dets}..{max_dets}], thực tế {detected_cnt} ({detections})")

    summary = f"detected={detected_cnt}"
    if detected_cnt > 0 and should_detect:
        max_res = exp.get("max_residual_diff", 10.0)
        diffs_str = []
        for idx_d, det in enumerate(detections):
            before_diff = measure_residual_diff(orig_bgr, det)
            after_diff = measure_residual_diff(cleaned_bgr, det)
            diffs_str.append(f"y={det['y1']}..{det['y2']} ({before_diff:.1f}->{after_diff:.1f})")
            if after_diff > max_res:
                errors.append(f"bar[{idx_d}] residual_diff: kỳ vọng <= {max_res}, thực tế {after_diff:.1f} (before={before_diff:.1f})")
            if after_diff >= before_diff * 0.5:
                errors.append(f"bar[{idx_d}] chưa giảm đủ tương phản: before={before_diff:.1f}, after={after_diff:.1f}")
        summary += ", " + "; ".join(diffs_str)

    if save_preview:
        os.makedirs(PREVIEW_DIR, exist_ok=True)
        if orig_bgr.shape[0] > 300 and detections:
            for idx_d, det in enumerate(detections):
                py1 = max(0, det["y1"] - 24)
                py2 = min(orig_bgr.shape[0], det["y2"] + 24)
                preview = make_debug_preview(orig_bgr[py1:py2], mask_u8[py1:py2], cleaned_bgr[py1:py2], scale=2)
                cv2.imwrite(os.path.join(PREVIEW_DIR, f"scroll_test_{case['id']}_bar{idx_d}.png"), preview)
        else:
            preview = make_debug_preview(orig_bgr, mask_u8, cleaned_bgr, scale=4)
            cv2.imwrite(os.path.join(PREVIEW_DIR, f"scroll_test_{case['id']}.png"), preview)

    return len(errors) == 0, errors, summary


def run_suite(save_preview=True):
    if not os.path.exists(CASES_FILE):
        print(f"[ERROR] Không tìm thấy {CASES_FILE}")
        return 1

    with open(CASES_FILE, "r", encoding="utf-8") as f:
        cases = json.load(f)

    passed = 0
    failed = 0
    for case in cases:
        ok, errors, summary = check_case(case, save_preview=save_preview)
        if ok:
            passed += 1
            print(f"[PASS] {case['id']} ({summary})")
        else:
            failed += 1
            print(f"[FAIL] {case['id']} - {case.get('bug_note', '')}")
            for e in errors:
                print(f"       -> {e}")

    print(f"\nTổng kết Scroll Regression: {passed}/{len(cases)} PASS, {failed} FAIL.")
    return 0 if failed == 0 else 1


def capture_case(src_image, case_id, note, should_detect=True):
    if not os.path.exists(src_image):
        print(f"[ERROR] Không tìm thấy ảnh nguồn: {src_image}")
        return 1

    os.makedirs(IMAGES_DIR, exist_ok=True)
    ext = os.path.splitext(src_image)[1] or ".png"
    dest_rel = f"images_scroll/{case_id}{ext}"
    dest_abs = os.path.join(CASES_DIR, dest_rel)
    shutil.copy2(src_image, dest_abs)

    cases = []
    if os.path.exists(CASES_FILE):
        with open(CASES_FILE, "r", encoding="utf-8") as f:
            cases = json.load(f)

    cases = [c for c in cases if c["id"] != case_id]
    cases.append({
        "id": case_id,
        "image": dest_rel,
        "date_added": datetime.date.today().isoformat(),
        "bug_note": note,
        "expected": {
            "should_detect": should_detect,
            "max_residual_diff": 10.0
        }
    })
    with open(CASES_FILE, "w", encoding="utf-8") as f:
        json.dump(cases, f, indent=2, ensure_ascii=False)

    print(f"[CAPTURED] Đã lưu {dest_abs} vào {CASES_FILE}")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Regression Suite & Bug Capture cho scroll_remover.py")
    parser.add_argument("--capture", type=int, help="Index của scroll_crop_<idx>.png trong debug_previews/")
    parser.add_argument("--image", type=str, help="Đường dẫn ảnh crop bất kỳ để lưu thành regression case")
    parser.add_argument("--id", type=str, help="ID cho regression case mới")
    parser.add_argument("--note", type=str, default="", help="Mô tả ngắn về bug đã gặp")
    parser.add_argument("--negative", action="store_true", help="Đánh dấu case âm tính (không có thanh scroll)")
    parser.add_argument("--no-preview", action="store_true", help="Không xuất ảnh preview vào debug_previews/")
    args = parser.parse_args()

    if args.capture is not None or args.image:
        if not args.id:
            print("[ERROR] Cần truyền --id <case_id> khi capture case mới.")
            return 1
        src = args.image if args.image else os.path.join(PREVIEW_DIR, f"scroll_crop_{args.capture}.png")
        return capture_case(src, args.id, args.note, should_detect=not args.negative)

    return run_suite(save_preview=not args.no_preview)


if __name__ == "__main__":
    sys.exit(main())
