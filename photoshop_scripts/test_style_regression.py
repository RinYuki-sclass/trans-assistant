# -*- coding: utf-8 -*-
"""
test_style_regression.py - Bộ kiểm thử hồi quy (Regression Suite) & Lưu trữ Bug cho Photoshop AI Style.

Cách dùng:
  1. Chạy toàn bộ test hồi quy:
       python test_style_regression.py
  2. Lưu một case lỗi mới từ debug_previews/ vào kho học hỏi:
       python test_style_regression.py --capture 0 --id ten_bug_moi --note "Mô tả lỗi"
     hoặc từ đường dẫn ảnh bất kỳ:
       python test_style_regression.py --image path/to/crop.png --id ten_bug_moi --note "Mô tả lỗi"
"""

import argparse
import datetime
import json
import os
import shutil
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CASES_DIR = os.path.join(SCRIPT_DIR, "regression_cases")
IMAGES_DIR = os.path.join(CASES_DIR, "images")
CASES_FILE = os.path.join(CASES_DIR, "cases.json")

sys.path.insert(0, SCRIPT_DIR)
from style_analyzer import analyze_with_local_cv


def hex_luminance(hex_str):
    """Tính độ sáng (0-255) từ mã màu #RRGGBB."""
    h = hex_str.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return 0.299 * r + 0.587 * g + 0.114 * b


def check_case(case):
    """Kiểm tra một case hồi quy, trả về (passed: bool, errors: list[str], actual: dict)."""
    img_path = os.path.join(CASES_DIR, case["image"])
    if not os.path.exists(img_path):
        return False, [f"Không tìm thấy ảnh fixture: {img_path}"], {}

    actual = analyze_with_local_cv(img_path)
    exp = case.get("expected", {})
    errors = []

    if "fill" in exp:
        ef = exp["fill"]
        af = actual.get("fill", {})
        if "is_gradient" in ef and af.get("is_gradient") != ef["is_gradient"]:
            errors.append(f"fill.is_gradient: kỳ vọng {ef['is_gradient']}, thực tế {af.get('is_gradient')}")
        if "solid_hex" in ef and af.get("solid_hex", "").upper() != ef["solid_hex"].upper():
            errors.append(f"fill.solid_hex: kỳ vọng {ef['solid_hex']}, thực tế {af.get('solid_hex')}")
        if "max_luminance" in ef:
            lum = hex_luminance(af.get("solid_hex", "#FFFFFF"))
            if lum > ef["max_luminance"]:
                errors.append(f"fill.luminance: kỳ vọng <= {ef['max_luminance']}, thực tế {lum:.1f} ({af.get('solid_hex')})")
        if "min_luminance" in ef:
            lum = hex_luminance(af.get("solid_hex", "#000000"))
            if lum < ef["min_luminance"]:
                errors.append(f"fill.luminance: kỳ vọng >= {ef['min_luminance']}, thực tế {lum:.1f} ({af.get('solid_hex')})")

    if "stroke" in exp:
        es = exp["stroke"]
        actual_s = actual.get("stroke", {})
        if "enabled" in es and actual_s.get("enabled") != es["enabled"]:
            errors.append(f"stroke.enabled: kỳ vọng {es['enabled']}, thực tế {actual_s.get('enabled')}")
        if es.get("enabled", True):
            if "color_hex" in es and actual_s.get("color_hex", "").upper() != es["color_hex"].upper():
                errors.append(f"stroke.color_hex: kỳ vọng {es['color_hex']}, thực tế {actual_s.get('color_hex')}")
            sz = float(actual_s.get("size_px") or 0)
            if "min_size_px" in es and sz < es["min_size_px"]:
                errors.append(f"stroke.size_px: kỳ vọng >= {es['min_size_px']}, thực tế {sz}")
            if "max_size_px" in es and sz > es["max_size_px"]:
                errors.append(f"stroke.size_px: kỳ vọng <= {es['max_size_px']}, thực tế {sz}")

    for eff_key in ("outer_glow", "inner_glow", "drop_shadow"):
        if eff_key in exp:
            ee = exp[eff_key]
            ae = actual.get(eff_key, {})
            if "enabled" in ee and ae.get("enabled") != ee["enabled"]:
                errors.append(f"{eff_key}.enabled: kỳ vọng {ee['enabled']}, thực tế {ae.get('enabled')}")
            if ee.get("enabled") and "color_hex" in ee:
                if ae.get("color_hex", "").upper() != ee["color_hex"].upper():
                    errors.append(f"{eff_key}.color_hex: kỳ vọng {ee['color_hex']}, thực tế {ae.get('color_hex')}")

    return len(errors) == 0, errors, actual


def run_suite():
    if not os.path.exists(CASES_FILE):
        print(f"[ERROR] Không tìm thấy {CASES_FILE}")
        return 1

    with open(CASES_FILE, "r", encoding="utf-8") as f:
        cases = json.load(f)

    passed_count = 0
    failed_count = 0

    for case in cases:
        ok, errors, actual = check_case(case)
        if ok:
            passed_count += 1
            f_hex = actual["fill"]["solid_hex"]
            s = actual["stroke"]
            s_desc = f"{s['color_hex']} {float(s['size_px']):.1f}px" if s["enabled"] else "off"
            print(f"[PASS] {case['id']} (fill={f_hex}, stroke={s_desc})")
        else:
            failed_count += 1
            print(f"[FAIL] {case['id']} - {case.get('bug_note', '')}")
            for err in errors:
                print(f"       -> {err}")

    print(f"\nTổng kết: {passed_count}/{len(cases)} PASS, {failed_count} FAIL.")
    return 0 if failed_count == 0 else 1


def capture_case(src_image, case_id, note):
    if not os.path.exists(src_image):
        print(f"[ERROR] Không tìm thấy ảnh nguồn: {src_image}")
        return 1

    os.makedirs(IMAGES_DIR, exist_ok=True)
    ext = os.path.splitext(src_image)[1] or ".png"
    dest_rel = f"images/{case_id}{ext}"
    dest_abs = os.path.join(CASES_DIR, dest_rel)
    shutil.copy2(src_image, dest_abs)

    actual = analyze_with_local_cv(dest_abs)
    cases = []
    if os.path.exists(CASES_FILE):
        with open(CASES_FILE, "r", encoding="utf-8") as f:
            cases = json.load(f)

    cases = [c for c in cases if c["id"] != case_id]
    new_entry = {
        "id": case_id,
        "image": dest_rel,
        "date_added": datetime.date.today().isoformat(),
        "bug_note": note,
        "expected": {
            "fill": {
                "is_gradient": actual["fill"]["is_gradient"],
                "solid_hex": actual["fill"]["solid_hex"]
            },
            "stroke": {
                "enabled": actual["stroke"]["enabled"],
                "color_hex": actual["stroke"]["color_hex"]
            }
        }
    }
    cases.append(new_entry)
    with open(CASES_FILE, "w", encoding="utf-8") as f:
        json.dump(cases, f, indent=2, ensure_ascii=False)

    print(f"[CAPTURED] Đã lưu {dest_abs}")
    print(f"[INFO] Vui lòng chỉnh lại phần 'expected' trong {CASES_FILE} theo đúng kết quả mong muốn cho case '{case_id}'.")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Regression Suite & Bug Capture cho style_analyzer.py")
    parser.add_argument("--capture", type=int, help="Index của tight_crop_<idx>.png trong debug_previews/ cần lưu thành regression case")
    parser.add_argument("--image", type=str, help="Đường dẫn ảnh crop bất kỳ để lưu thành regression case")
    parser.add_argument("--id", type=str, help="Tên ID cho regression case mới")
    parser.add_argument("--note", type=str, default="", help="Mô tả ngắn về bug đã gặp")
    args = parser.parse_args()

    if args.capture is not None or args.image:
        if not args.id:
            print("[ERROR] Cần truyền --id <case_id> khi capture case mới.")
            return 1
        src = args.image if args.image else os.path.join(SCRIPT_DIR, "debug_previews", f"tight_crop_{args.capture}.png")
        return capture_case(src, args.id, args.note)

    return run_suite()


if __name__ == "__main__":
    sys.exit(main())
