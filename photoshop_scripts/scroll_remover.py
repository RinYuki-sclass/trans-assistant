# -*- coding: utf-8 -*-
"""
scroll_remover.py - Mobile Screenshot Scrollbar Detector & Reverse Alpha-Blending Remover.

Tự động phát hiện và xóa sạch thanh cuộn bán trong suốt (scrollbar pill) sát mép phải ảnh chụp màn hình điện thoại:
  1. Phát hiện thanh dọc sáng bán trong suốt (width 3..12px, sát mép phải) bằng ước lượng alpha 3 kênh RGB.
  2. Hỗ trợ cả thanh scroll đang mờ dần (fade-out) và nền có đường chéo cắt ngang.
  3. Hoàn nguyên màu nền gốc bằng Reverse Alpha Blending:
       I_clean = (I_obs - 255 * alpha) / (1 - alpha)
     giúp giữ nguyên 100% chi tiết nét vẽ/tia sáng bên dưới thanh scroll mà không làm nhòe tranh.
  4. Tự động xuất ảnh đối chiếu Before | Mask | After vào thư mục debug_previews/.
"""

import os
import sys
import json
import cv2
import numpy as np


def _smooth_1d(arr, ksize=5):
    """Làm mượt mảng 1D bằng bộ lọc trung vị + trung bình nhẹ, giữ nguyên độ dài."""
    n = len(arr)
    if n < 3:
        return arr.copy()
    k = min(ksize, n if n % 2 == 1 else n - 1)
    if k >= 3:
        med = cv2.medianBlur(arr.astype(np.float32).reshape(-1, 1), k).flatten()
    else:
        med = arr.astype(np.float32).copy()
    kernel = np.array([0.25, 0.5, 0.25], dtype=np.float32)
    padded = np.pad(med, 1, mode="edge")
    return np.convolve(padded, kernel, mode="valid")


def _build_capsule_cap_mask(bar_h, bar_w, round_top=True, round_bottom=True):
    """Tạo mặt nạ bo tròn hình viên thuốc (anti-aliased SDF) cho 2 đầu thanh scroll."""
    mask = np.ones((bar_h, bar_w), dtype=np.float32)
    r = (bar_w - 1.0) / 2.0
    if r < 1.0 or bar_h < bar_w:
        return mask

    cx = (bar_w - 1.0) / 2.0
    xs = np.arange(bar_w, dtype=np.float32)
    cap_h = int(np.ceil(r)) + 1

    if round_top:
        cy = r
        for y in range(min(cap_h, bar_h)):
            dist = np.sqrt((xs - cx) ** 2 + (y - cy) ** 2)
            # Chuyển mềm 1px quanh bán kính r để khớp anti-aliasing của OS
            cov = np.clip(r + 0.5 - dist, 0.0, 1.0)
            mask[y] = np.minimum(mask[y], cov)

    if round_bottom:
        cy = (bar_h - 1.0) - r
        for y in range(max(0, bar_h - cap_h), bar_h):
            dist = np.sqrt((xs - cx) ** 2 + (y - cy) ** 2)
            cov = np.clip(r + 0.5 - dist, 0.0, 1.0)
            mask[y] = np.minimum(mask[y], cov)

    return mask


def _robust_linear_alpha(y_vals, a_vals, bar_h):
    """
    Khớp tuyến tính bền vững alpha(y) = slope * y + intercept (chống nhiễu tia sáng chéo):
    - Loại bỏ nhiễu đột biến > 0.62 (do vệt sáng chéo trên nền sáng làm headroom nhỏ).
    - Chỉ kích hoạt mô hình nghiêng (fade-out) khi một đầu thực sự mờ dần về gần 0 (min < 0.25)
      và có xu hướng đơn điệu rõ rệt (|a_bot - a_top| >= 0.12).
    - Các thanh scroll thông thường luôn dùng hằng số median ổn định toàn thân.
    """
    if len(y_vals) == 0:
        return np.zeros(bar_h, dtype=np.float32)

    valid = a_vals <= 0.62
    if valid.sum() >= 4:
        y_vals = y_vals[valid]
        a_vals = a_vals[valid]

    n = len(y_vals)
    if n < 4:
        val = float(np.median(a_vals)) if n > 0 else 0.0
        return np.full(bar_h, np.clip(val, 0.0, 0.60), dtype=np.float32)

    # Chia 4 phần tư dọc thân để kiểm tra tính đơn điệu của fade-out thực sự
    q = max(2, n // 4)
    y_top = float(np.median(y_vals[:q]))
    y_bot = float(np.median(y_vals[-q:]))
    a_q1 = float(np.median(a_vals[:q]))
    a_q2 = float(np.median(a_vals[q:2*q])) if 2*q <= n else a_q1
    a_q3 = float(np.median(a_vals[max(0, n-2*q):n-q])) if n-2*q >= 0 else a_q2
    a_q4 = float(np.median(a_vals[-q:]))

    is_monotonic = (a_q1 <= a_q2 + 0.03 <= a_q3 + 0.06 <= a_q4 + 0.09) or (a_q1 >= a_q2 - 0.03 >= a_q3 - 0.06 >= a_q4 - 0.09)
    is_true_fade = (
        abs(a_q4 - a_q1) >= 0.12 and
        min(a_q1, a_q4) < 0.25 and
        is_monotonic and
        (y_bot - y_top) >= 6.0
    )

    if is_true_fade:
        slope = (a_q4 - a_q1) / (y_bot - y_top)
        intercept = a_q1 - slope * y_top
        ys = np.arange(bar_h, dtype=np.float32)
        return np.clip(slope * ys + intercept, 0.0, 0.60)

    # Thanh scroll đồng nhất: lấy median toàn thân (miễn nhiễm 100% với vệt sáng chéo)
    med_val = float(np.median(a_vals))
    return np.full(bar_h, np.clip(med_val, 0.0, 0.60), dtype=np.float32)


def _estimate_alpha_map(img_bgr, x1, x2, y1, y2):
    """
    Ước lượng bản đồ alpha 2D (shape [y2-y1, x2-x1]) của thanh scroll trắng phủ trên nền.
    Trả về (alpha_2d, confidence_score).
    """
    h, w = img_bgr.shape[:2]
    bar_w = x2 - x1
    bar_h = y2 - y1
    if bar_w < 2 or bar_h < 8:
        return np.zeros((bar_h, bar_w), dtype=np.float32), 0.0

    lx = max(0, x1 - 2)
    rx = min(w - 1, x2 + 1)
    if rx <= x2 - 1:
        rx = w - 1

    patch = img_bgr[y1:y2, x1:x2].astype(np.float32)
    left_col = img_bgr[y1:y2, lx].astype(np.float32)
    right_col = img_bgr[y1:y2, rx].astype(np.float32)

    denom_x = max(1.0, float(rx - lx))
    xs = np.arange(x1, x2, dtype=np.float32)
    t = ((xs - lx) / denom_x)[None, :, None]
    bg_est = left_col[:, None, :] * (1.0 - t) + right_col[:, None, :] * t

    headroom = np.maximum(0.0, 255.0 - bg_est)
    weights = headroom ** 2
    w_sum = np.sum(weights, axis=2) + 1e-6
    alpha_raw = np.sum((patch - bg_est) * headroom, axis=2) / w_sum
    alpha_raw = np.clip(alpha_raw, 0.0, 0.85)

    # Xác định các hàng sạch (nền trái và nền phải gần màu nhau & không bị bão hòa trắng)
    lr_diff = np.mean(np.abs(left_col - right_col), axis=1)
    clean_rows = (lr_diff < max(15.0, float(np.percentile(lr_diff, 55)))) & (np.mean(headroom, axis=(1, 2)) > 20.0)
    if clean_rows.sum() < max(4, bar_h // 5):
        clean_rows = np.mean(headroom, axis=(1, 2)) > 10.0

    # 1. Ước lượng alpha_row(y) bền vững trên lõi giữa thanh (loại trừ 2 đầu bo tròn khi fit)
    mid_l = max(0, bar_w // 4)
    mid_r = max(mid_l + 1, bar_w - bar_w // 4)
    core_alpha_y = np.median(alpha_raw[:, mid_l:mid_r], axis=1)

    cap_pad = min(int(np.ceil(bar_w / 2.0)), bar_h // 4)
    body_mask = np.zeros(bar_h, dtype=bool)
    body_mask[cap_pad:max(cap_pad + 1, bar_h - cap_pad)] = True
    fit_rows = clean_rows & body_mask & (core_alpha_y > 0.04)
    if fit_rows.sum() < 4:
        fit_rows = clean_rows & (core_alpha_y > 0.04)

    y_indices = np.arange(bar_h, dtype=np.float32)
    alpha_row = _robust_linear_alpha(y_indices[fit_rows], core_alpha_y[fit_rows], bar_h)

    # 2. Ước lượng profile ngang P_x(x) chuẩn hóa [0, 1] trên các hàng thân sạch
    strong_clean = fit_rows & (alpha_row > max(0.06, float(np.max(alpha_row)) * 0.35))
    if strong_clean.sum() >= 3:
        norm_rows = alpha_raw[strong_clean] / np.maximum(0.05, alpha_row[strong_clean, None])
        px_profile = np.median(norm_rows, axis=0)
    else:
        px_profile = np.median(alpha_raw / np.maximum(0.05, alpha_row[:, None]), axis=0)

    px_max = float(np.max(px_profile))
    if px_max > 1e-3:
        px_profile = np.clip(px_profile / px_max, 0.0, 1.0)
    else:
        px_profile = np.zeros(bar_w, dtype=np.float32)

    # 3. Kiểm tra 2 đầu có bo tròn không (nếu góc đầu có alpha_raw < 55% tâm -> đầu bo tròn; nếu không -> bị cắt ngang bởi viền khung)
    core_mid = bar_w // 2
    round_top = (y1 > 0) and (float(alpha_raw[0, 0] + alpha_raw[0, -1]) * 0.5 < max(0.05, float(alpha_row[0]) * 0.6))
    round_bot = (y2 < h) and (float(alpha_raw[-1, 0] + alpha_raw[-1, -1]) * 0.5 < max(0.05, float(alpha_row[-1]) * 0.6))

    # Tính bề rộng lõi thực (bỏ qua cột biên anti-aliasing < 0.25) để vẽ bán kính bo tròn chính xác
    active_cols = np.where(px_profile >= 0.25)[0]
    if len(active_cols) >= 3:
        c0, c1 = int(active_cols[0]), int(active_cols[-1]) + 1
        cap_mask = np.zeros((bar_h, bar_w), dtype=np.float32)
        cap_mask[:, c0:c1] = _build_capsule_cap_mask(bar_h, c1 - c0, round_top=round_top, round_bottom=round_bot)
        # Giữ phần thân cho cột biên anti-aliasing
        if c0 > 0:
            cap_mask[cap_pad:max(cap_pad + 1, bar_h - cap_pad), :c0] = 1.0
        if c1 < bar_w:
            cap_mask[cap_pad:max(cap_pad + 1, bar_h - cap_pad), c1:] = 1.0
    else:
        cap_mask = _build_capsule_cap_mask(bar_h, bar_w, round_top=round_top, round_bottom=round_bot)

    alpha_2d = np.clip(alpha_row[:, None] * px_profile[None, :] * cap_mask, 0.0, 0.80)

    # Tại vành cong 2 đầu bo tròn (cap_mask < 0.99), dùng trực tiếp alpha_raw bị chặn trần bởi alpha_row
    # để khớp 100% độ khử răng cưa sub-pixel của OS, xóa sạch viền mảnh 1px ở đỉnh/đáy pill.
    cap_zone = np.zeros((bar_h, bar_w), dtype=bool)
    cap_rows = min(int(np.ceil(bar_w / 2.0)) + 1, bar_h // 3)
    if round_top:
        cap_zone[:cap_rows, :] = True
    if round_bot:
        cap_zone[bar_h - cap_rows:, :] = True
    cap_rim = cap_zone & (cap_mask < 0.99)
    if cap_rim.any():
        raw_capped = np.clip(alpha_raw, 0.0, alpha_row[:, None])
        alpha_2d[cap_rim] = raw_capped[cap_rim]

    conf = float(np.median(alpha_row[strong_clean])) if strong_clean.sum() >= 2 else float(np.median(alpha_row))
    return alpha_2d, conf


def detect_scrollbars(img_bgr, search_right_px=48, min_bar_w=3, max_bar_w=14, min_bar_h=14):
    """
    Phát hiện TẤT CẢ các thanh scroll dọc bán trong suốt ở dải sát mép phải ảnh (hỗ trợ nhiều thanh trong 1 chunk dài).
    Trả về list dict sắp xếp theo y1 tăng dần: [{"x1": int, "y1": int, "x2": int, "y2": int, "alpha_med": float}]
    """
    if img_bgr is None or img_bgr.size == 0:
        return []

    h, w = img_bgr.shape[:2]
    if h < min_bar_h or w < min_bar_w + 3:
        return []

    # Chỉ quét dải mép phải (tối đa search_right_px)
    x_start = max(1, w - search_right_px)
    img_f = img_bgr.astype(np.float32)

    candidates = []

    # Thử các ứng viên cột thanh scroll (x1, x2) nằm trong dải mép phải
    for bar_w in range(min_bar_w, min(max_bar_w, w - 2) + 1):
        for x1 in range(max(2, x_start), w - bar_w):
            x2 = x1 + bar_w
            right_margin = w - x2
            if w > 60 and right_margin > 28:
                continue

            lx = max(0, x1 - 2)
            rx = min(w - 1, x2 + 1)
            left_col = img_f[:, lx]
            right_col = img_f[:, rx]
            bg_mid = 0.5 * (left_col + right_col)
            core = img_f[:, x1:x2].mean(axis=1)

            headroom = np.maximum(0.0, 255.0 - bg_mid)
            w_sum = np.sum(headroom ** 2, axis=1) + 1e-6
            alpha_y = np.sum((core - bg_mid) * headroom, axis=1) / w_sum

            diff_lum = np.mean(core - bg_mid, axis=1)
            lr_diff = np.mean(np.abs(left_col - right_col), axis=1)

            step_l = np.mean(img_f[:, x1] - img_f[:, x1 - 1], axis=1)
            step_r = np.mean(img_f[:, x2 - 1] - img_f[:, min(w - 1, x2)], axis=1)

            # Đánh dấu các hàng thuộc lõi thanh scroll
            valid_row = (
                (alpha_y > 0.08) & (alpha_y < 0.78) &
                (diff_lum > 6.5) &
                (step_l > 2.0) & (step_r > 2.0)
            )

            if valid_row.sum() < min_bar_h // 2:
                continue
            closed = cv2.morphologyEx(
                valid_row.astype(np.uint8).reshape(-1, 1),
                cv2.MORPH_CLOSE,
                np.ones((7, 1), np.uint8)
            ).flatten() > 0

            # Tìm các đoạn liên tục theo Y
            num_labels, labels = cv2.connectedComponents(closed.astype(np.uint8).reshape(-1, 1))
            labels_1d = labels.flatten()
            for lbl in range(1, num_labels):
                ys = np.where(labels_1d == lbl)[0]
                if len(ys) < min_bar_h:
                    continue
                y1, y2 = int(ys[0]), int(ys[-1]) + 1
                seg_alpha = alpha_y[y1:y2]
                seg_clean = lr_diff[y1:y2] < 25.0
                if seg_clean.sum() < max(4, len(ys) // 4):
                    continue

                # Kiểm tra tính nhất quán 3 kênh trên các hàng sạch
                c_diff = core[y1:y2][seg_clean] - bg_mid[y1:y2][seg_clean]
                c_head = np.maximum(15.0, 255.0 - bg_mid[y1:y2][seg_clean])
                c_alphas = c_diff / c_head
                ch_std_list = []
                for row_i in range(c_alphas.shape[0]):
                    valid_ch = (255.0 - bg_mid[y1:y2][seg_clean][row_i]) >= 25.0
                    if valid_ch.sum() >= 2:
                        ch_std_list.append(float(np.std(c_alphas[row_i, valid_ch])))
                mean_ch_std = float(np.median(ch_std_list)) if ch_std_list else 0.0
                if mean_ch_std > 0.14:
                    continue

                # Kiểm tra tính đối xứng và sắc nét bước nhảy trái & phải (loại nhiễu tranh vẽ mờ)
                med_diff = float(np.median(diff_lum[y1:y2][seg_clean]))
                med_step_l = float(np.median(step_l[y1:y2][seg_clean]))
                med_step_r = float(np.median(step_r[y1:y2][seg_clean]))
                if med_step_l < 2.0 or med_step_r < 2.0:
                    continue
                if min(med_step_l, med_step_r) < med_diff * 0.35:
                    continue

                med_alpha = float(np.median(seg_alpha[seg_clean]))
                width_bonus = 1.15 if 4 <= bar_w <= 10 else 0.9
                score = (min(med_step_l, med_step_r) * (len(ys) ** 0.5) * width_bonus) / (1.0 + mean_ch_std * 5.0)

                # Mở rộng nhẹ y1, y2 vào vùng fade-out mờ dần ở đầu/đuôi (bắt buộc cả 2 biên trái/phải vẫn có bậc nhảy dương để không tràn ra nền)
                ey1, ey2 = y1, y2
                while ey1 > 0 and alpha_y[ey1 - 1] > 0.03 and diff_lum[ey1 - 1] > 2.5 and step_l[ey1 - 1] > 0.8 and step_r[ey1 - 1] > 0.8:
                    ey1 -= 1
                while ey2 < h and alpha_y[ey2] > 0.03 and diff_lum[ey2] > 2.5 and step_l[ey2] > 0.8 and step_r[ey2] > 0.8:
                    ey2 += 1

                # Mở rộng thêm tối đa bar_w//2 pixel theo lõi giữa (center 3 cols) để ôm trọn đỉnh bo tròn bán nguyệt của pill
                c_mid_l = x1 + bar_w // 3
                c_mid_r = max(c_mid_l + 1, x2 - bar_w // 3)
                center_core = img_f[:, c_mid_l:c_mid_r].mean(axis=1)
                center_diff = np.mean(center_core - bg_mid, axis=1)
                center_alpha = np.sum((center_core - bg_mid) * headroom, axis=1) / w_sum
                max_cap_ext = max(2, bar_w // 2)
                for _ in range(max_cap_ext):
                    if ey1 > 0 and center_alpha[ey1 - 1] > 0.08 and center_diff[ey1 - 1] > 5.0:
                        ey1 -= 1
                    else:
                        break
                for _ in range(max_cap_ext):
                    if ey2 < h and center_alpha[ey2] > 0.08 and center_diff[ey2] > 5.0:
                        ey2 += 1
                    else:
                        break

                ex1 = max(1, x1 - 1)
                ex2 = min(w - 1, x2 + 1)
                candidates.append({
                    "x1": ex1,
                    "y1": ey1,
                    "x2": ex2,
                    "y2": ey2,
                    "alpha_med": round(med_alpha, 3),
                    "score": round(score, 2)
                })

    if not candidates:
        return []

    # 1D Vertical NMS: giữ tất cả các thanh scroll không chồng lấn theo trục Y
    candidates.sort(key=lambda c: c["score"], reverse=True)
    # Trong cùng 1 chunk dài (cùng thiết bị chụp màn hình), các thanh scroll luôn trùng khớp vị trí X và bề rộng
    anchor = candidates[0]
    anchor_cx = 0.5 * (anchor["x1"] + anchor["x2"])
    anchor_w = anchor["x2"] - anchor["x1"]
    selected = []
    for cand in candidates:
        cand_cx = 0.5 * (cand["x1"] + cand["x2"])
        cand_w = cand["x2"] - cand["x1"]
        if h > 200 and (abs(cand_cx - anchor_cx) > 1.5 or abs(cand_w - anchor_w) > 2):
            continue
        overlap = False
        for s in selected:
            inter = min(cand["y2"], s["y2"]) - max(cand["y1"], s["y1"])
            if inter > -10:  # Tránh chọn trùng 2 box sát/chồng nhau theo Y
                overlap = True
                break
        if not overlap:
            selected.append(cand)

    selected.sort(key=lambda c: c["y1"])
    return selected


def remove_scrollbars_from_image(img_bgr, search_right_px=48):
    """
    Phát hiện và xóa thanh scroll trên ảnh BGR.
    Trả về: (cleaned_bgr, detections, mask_u8)
    """
    detections = detect_scrollbars(img_bgr, search_right_px=search_right_px)
    cleaned = img_bgr.copy()
    mask = np.zeros(img_bgr.shape[:2], dtype=np.uint8)

    if not detections:
        return cleaned, [], mask

    for det in detections:
        x1, y1, x2, y2 = det["x1"], det["y1"], det["x2"], det["y2"]
        alpha_2d, conf = _estimate_alpha_map(cleaned, x1, x2, y1, y2)
        if conf < 0.03:
            continue

        patch = cleaned[y1:y2, x1:x2].astype(np.float32)
        denom = np.maximum(0.18, 1.0 - alpha_2d[:, :, None])
        unblended = (patch - 255.0 * alpha_2d[:, :, None]) / denom
        unblended = np.clip(np.round(unblended), 0, 255).astype(np.uint8)

        cleaned[y1:y2, x1:x2] = unblended
        mask[y1:y2, x1:x2] = np.clip(np.round(alpha_2d * 255.0), 0, 255).astype(np.uint8)
        det["applied_alpha_max"] = round(float(np.max(alpha_2d)), 3)

    return cleaned, detections, mask


def make_debug_preview(orig_bgr, mask_u8, cleaned_bgr, scale=4):
    """Tạo ảnh ghép Before | Mask | After phóng to để mắt thường dễ kiểm tra."""
    h, w = orig_bgr.shape[:2]
    mask_bgr = cv2.cvtColor(mask_u8, cv2.COLOR_GRAY2BGR)
    sep = np.full((h, 2, 3), (40, 40, 40), dtype=np.uint8)
    combo = np.hstack([orig_bgr, sep, mask_bgr, sep, cleaned_bgr])
    if scale > 1 and max(h, w) < 250:
        combo = cv2.resize(combo, (combo.shape[1] * scale, combo.shape[0] * scale), interpolation=cv2.INTER_NEAREST)
    return combo


def run_batch(working_dir):
    """Chế độ batch gọi từ RemoveScrollBar.jsx qua scroll_inputs.json -> scroll_results.json."""
    in_file = os.path.join(working_dir, "scroll_inputs.json")
    out_file = os.path.join(working_dir, "scroll_results.json")
    preview_dir = os.path.join(working_dir, "debug_previews_scroll")
    os.makedirs(preview_dir, exist_ok=True)

    if not os.path.exists(in_file):
        return

    with open(in_file, "r", encoding="utf-8") as f:
        items = json.load(f)

    results = []
    for item in items:
        idx = item.get("index", 0)
        crop_file = item.get("crop_file")
        crop_path = os.path.join(working_dir, crop_file)
        if not os.path.exists(crop_path):
            results.append({"index": idx, "found": False, "error": "crop_not_found"})
            continue

        img_bgr = cv2.imread(crop_path)
        if img_bgr is None:
            results.append({"index": idx, "found": False, "error": "cannot_read_image"})
            continue

        search_px = int(item.get("search_right_px", min(60, img_bgr.shape[1])))
        cleaned_bgr, detections, mask_u8 = remove_scrollbars_from_image(img_bgr, search_right_px=search_px)

        if detections:
            out_name = f"scroll_cleaned_{idx}.png"
            out_path = os.path.join(working_dir, out_name)
            cv2.imwrite(out_path, cleaned_bgr)

            # Xuất ảnh debug_previews_scroll (raw crop + ảnh zoom Before | Mask | After từng thanh scroll)
            cv2.imwrite(os.path.join(preview_dir, f"scroll_crop_{idx}.png"), img_bgr)
            h_img = img_bgr.shape[0]
            if h_img > 300:
                for b_i, det in enumerate(detections):
                    py1 = max(0, det["y1"] - 24)
                    py2 = min(h_img, det["y2"] + 24)
                    preview = make_debug_preview(
                        img_bgr[py1:py2, :],
                        mask_u8[py1:py2, :],
                        cleaned_bgr[py1:py2, :],
                        scale=2
                    )
                    cv2.imwrite(os.path.join(preview_dir, f"scroll_preview_{idx}_bar{b_i}.png"), preview)
            else:
                preview = make_debug_preview(img_bgr, mask_u8, cleaned_bgr)
                cv2.imwrite(os.path.join(preview_dir, f"scroll_preview_{idx}.png"), preview)

            results.append({
                "index": idx,
                "found": True,
                "cleaned_file": out_name,
                "offset_x": item.get("offset_x", 0),
                "offset_y": item.get("offset_y", 0),
                "detections": detections
            })
        else:
            results.append({
                "index": idx,
                "found": False,
                "detections": []
            })

    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    found_cnt = sum(1 for r in results if r.get("found"))
    print(f"[Scroll Remover] Đã xử lý {len(results)} vùng, phát hiện và xóa thanh scroll ở {found_cnt} vùng.")


if __name__ == "__main__":
    work_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    run_batch(work_dir)
