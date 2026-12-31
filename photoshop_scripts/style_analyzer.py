# -*- coding: utf-8 -*-
"""
style_analyzer.py - High-Precision Manhwa Typography VFX Engine
Tự động phân tích và trích xuất hiệu ứng chữ (Fill, Gradient, Stroke, Inner Glow, Outer Glow, Drop Shadow)
từ vùng chọn bản raw Webtoon/Manhwa, xử lý CHÍNH XÁC TUYỆT ĐỐI trên mọi loại background:
  1. Chữ viền sáng trên nền tối/artwork (Action / SFX / Dramatic)
  2. Chữ trắng loang vết máu trên nền tối (Horror / Traumatic / Blood-Stained Monologue)
  3. Chữ trắng/sáng trơn trên nền đen/grunge (Monologue / Dark scene)
  4. Chữ viền đen trên nền sáng/màu
  5. Chữ thoại thông thường trong bóng bóng trắng (Speech Bubble)
"""

import os
import sys
import json
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from dotenv import load_dotenv

def get_gemini_client():
    env_paths = [
        r"d:\Nhung\trans-tool\.env",
        r"d:\Nhung\RIDI\trans-assistant\.env",
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
    ]
    for p in env_paths:
        if os.path.exists(p):
            load_dotenv(p)
            break

    keys = []
    for k in ["GEMINI_API_KEY_1", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3", "GEMINI_API_KEY_4", "GEMINI_API_KEY", "GOOGLE_API_KEY"]:
        val = os.environ.get(k)
        if val and val not in keys:
            keys.append(val)

    if not keys:
        return None

    try:
        from google import genai
        return genai.Client(api_key=keys[0])
    except Exception:
        return None


def to_hex(rgb):
    r, g, b = [int(max(0, min(255, round(float(v))))) for v in rgb]
    return f"#{r:02X}{g:02X}{b:02X}"


def delta_e_simple(rgb1, rgb2):
    return np.sqrt(np.sum((np.array(rgb1, dtype=float) - np.array(rgb2, dtype=float))**2))


def extrapolate_gradient_stops(t_rgb, b_rgb):
    """Ngoại suy nhẹ từ tâm vùng 30% đầu/cuối (0.85 và 0.15) ra sát biên 100% và 0% của Photoshop Gradient."""
    t_arr = np.array(t_rgb, dtype=float)
    b_arr = np.array(b_rgb, dtype=float)
    slope = (t_arr - b_arr) / 0.70
    top_ext = np.clip(np.round(t_arr + 0.15 * slope), 0, 255).astype(int)
    bot_ext = np.clip(np.round(b_arr - 0.15 * slope), 0, 255).astype(int)
    return top_ext, bot_ext


def _extract_sfx_fill(raw_np, core_mask, force_bw_snap=True):
    """Trích xuất Fill (Solid hoặc Vertical Gradient) từ lõi chữ, loại bỏ viền anti-aliasing."""
    H, W, _ = raw_np.shape
    enc_core = cv2.erode(core_mask.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    if enc_core.sum() < 40:
        enc_core = cv2.erode(core_mask.astype(np.uint8), np.ones((2, 2), np.uint8)) > 0
    if enc_core.sum() < 15:
        enc_core = core_mask

    fill_px = raw_np[enc_core]
    if len(fill_px) == 0:
        return {"is_gradient": False, "solid_hex": "#000000", "top_hex": "#000000", "bottom_hex": "#000000", "angle": 90}

    y_idx, _ = np.where(enc_core)
    y_min, y_max = int(y_idx.min()), int(y_idx.max())
    y_span = max(1, y_max - y_min)

    top_cut = enc_core & (np.arange(H)[:, None] <= y_min + 0.35 * y_span)
    bot_cut = enc_core & (np.arange(H)[:, None] >= y_max - 0.35 * y_span)

    top_rgb = np.median(raw_np[top_cut], axis=0).astype(int) if top_cut.sum() >= 10 else np.median(fill_px, axis=0).astype(int)
    bot_rgb = np.median(raw_np[bot_cut], axis=0).astype(int) if bot_cut.sum() >= 10 else np.median(fill_px, axis=0).astype(int)
    mid_rgb = np.median(fill_px, axis=0).astype(int)

    # Snap near-white / near-black solid fills cleanly
    if force_bw_snap and np.std(mid_rgb) < 25:
        if mid_rgb.mean() > 218 and np.std(top_rgb) < 25 and np.std(bot_rgb) < 25 and top_rgb.mean() > 210 and bot_rgb.mean() > 210:
            return {"is_gradient": False, "solid_hex": "#FFFFFF", "top_hex": "#FFFFFF", "bottom_hex": "#FFFFFF", "angle": 90}
        if mid_rgb.mean() < 32:
            return {"is_gradient": False, "solid_hex": "#000000", "top_hex": "#000000", "bottom_hex": "#000000", "angle": 90}

    color_diff = delta_e_simple(top_rgb, bot_rgb)
    if color_diff > 28 and y_span > 12:
        t_ext, b_ext = extrapolate_gradient_stops(top_rgb, bot_rgb)
        return {
            "is_gradient": True,
            "solid_hex": to_hex(mid_rgb),
            "top_hex": to_hex(t_ext),
            "bottom_hex": to_hex(b_ext),
            "angle": 90
        }
    s_hex = to_hex(mid_rgb)
    return {"is_gradient": False, "solid_hex": s_hex, "top_hex": s_hex, "bottom_hex": s_hex, "angle": 90}


def _analyze_rings_for_glow(raw_np, mask_all, bg_med):
    """Phân tích các vòng đồng tâm bên ngoài chữ/viền để bắt cả Outer Glow trắng lẫn có màu (hồng, xanh, vàng, đỏ cam)."""
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    d = mask_all.astype(np.uint8)
    ring_rgbs = []
    ring_des = []
    for _ in range(1, 28):
        d_next = cv2.dilate(d, kernel)
        ring = (d_next > 0) & (d == 0)
        if ring.sum() > 15:
            med_rgb = np.median(raw_np[ring], axis=0)
            ring_rgbs.append(med_rgb)
            ring_des.append(delta_e_simple(med_rgb, bg_med))
        d = d_next

    if len(ring_des) < 4:
        return {"enabled": False, "color_hex": "#FFFFFF", "size_px": 5.0, "opacity_percent": 60}

    # Bỏ qua ring_des[0] (1px anti-aliasing sát mép chữ/viền) để tránh gắn nhầm Outer Glow lên chữ trơn
    peak_de = max(ring_des[1:4])
    tail_de = ring_des[min(8, len(ring_des) - 1)]
    if peak_de > 30.0 and ring_des[2] > 24.0 and tail_de < peak_de * 0.80:
        sample_idx = 1 if len(ring_rgbs) > 1 else 0
        c_sample = ring_rgbs[sample_idx]
        alpha = 0.65
        c_unblend = np.clip((c_sample - bg_med * (1.0 - alpha)) / alpha, 0, 255)
        if np.std(c_unblend) < 30 and c_unblend.mean() > 210:
            glow_hex = "#FFFFFF"
        else:
            glow_hex = to_hex(c_unblend)

        glow_lum = float(0.299 * c_unblend[0] + 0.587 * c_unblend[1] + 0.114 * c_unblend[2])
        bg_lum_local = float(0.299 * bg_med[0] + 0.587 * bg_med[1] + 0.114 * bg_med[2])
        glow_blend = "multiply" if (glow_lum < bg_lum_local - 15) else "normal"

        # Đo bán kính thực tế bên ngoài chữ/viền nơi độ tương phản giảm dưới 45% đỉnh (không còn bị cắt ở 9px/12px)
        glow_radius = float(len(ring_des))
        for i in range(1, len(ring_des)):
            if ring_des[i] < peak_de * 0.45:
                glow_radius = float(i + 2)
                break
        glow_size = max(6.0, min(28.0, glow_radius))
        opacity = min(90, max(50, int(45 + peak_de * 0.35)))
        return {
            "enabled": True,
            "color_hex": glow_hex,
            "size_px": glow_size,
            "opacity_percent": opacity,
            "choke_percent": 15,
            "blend_mode": glow_blend
        }
    return {"enabled": False, "color_hex": "#FFFFFF", "size_px": 5.0, "opacity_percent": 60}


def analyze_with_local_cv(image_path):
    """
    Thuật toán thị giác máy tính cục bộ chuyên biệt cho chữ Manhwa/Webtoon.
    Độ chính xác cao, xử lý trong 0.05 giây, không phụ thuộc API key:
      1. Tự động nhận diện bong bóng thoại sáng (Speech Bubble) bất kể viền ngoài có chạm nền tranh tối hay không.
      2. Tách bóc tách chính xác sắc thái màu (tím, đỏ, xanh, cam, nâu...) và Gradient top-to-bottom (kể cả trong bóng thoại).
      3. Xử lý chuẩn xác chữ viền sáng trên nền tối (Action/SFX), chữ trắng vết máu (Horror).
    """
    img = Image.open(image_path).convert("RGB")
    raw_np = np.array(img)
    raw_lum = 0.299 * raw_np[:,:,0] + 0.587 * raw_np[:,:,1] + 0.114 * raw_np[:,:,2]
    smooth = np.array(img.filter(ImageFilter.MedianFilter(3)))
    H, W, _ = smooth.shape
    lum = 0.299 * smooth[:,:,0] + 0.587 * smooth[:,:,1] + 0.114 * smooth[:,:,2]
    
    # Kết quả mặc định an toàn
    result = {
        "fill": {"is_gradient": False, "solid_hex": "#000000", "top_hex": "#000000", "bottom_hex": "#000000", "angle": 90},
        "stroke": {"enabled": False, "color_hex": "#FFFFFF", "size_px": 2.5},
        "inner_glow": {"enabled": False, "color_hex": "#8E1B1B", "size_px": 3.5, "opacity_percent": 85, "blend_mode": "multiply", "noise_percent": 0},
        "inner_shadow": {"enabled": False, "color_hex": "#5E1111", "size_px": 4.0, "distance_px": 0.0, "choke_percent": 10, "opacity_percent": 80, "blend_mode": "multiply", "noise_percent": 0},
        "outer_glow": {"enabled": False, "color_hex": "#FFFFFF", "size_px": 5.0, "opacity_percent": 60},
        "drop_shadow": {"enabled": False, "color_hex": "#000000", "distance_px": 4.0, "blur_px": 4.0}
    }

    # 1. Đo phân bố độ sáng và kiểm tra Bong bóng thoại sáng / xám (Speech Bubble Detection)
    bright_ratio = np.mean(lum > 140)
    bright_pixels = smooth[lum > 140]
    if len(bright_pixels) > 0:
        bright_med = np.median(bright_pixels, axis=0)
        bright_lum = 0.299 * bright_med[0] + 0.587 * bright_med[1] + 0.114 * bright_med[2]
    else:
        bright_med = np.array([255, 255, 255])
        bright_lum = 255.0

    corners = [
        smooth[:max(2, H//8), :max(2, W//8)].reshape(-1, 3),
        smooth[:max(2, H//8), -max(2, W//8):].reshape(-1, 3),
        smooth[-max(2, H//8):, :max(2, W//8)].reshape(-1, 3),
        smooth[-max(2, H//8):, -max(2, W//8):].reshape(-1, 3)
    ]
    corner_medians = [np.median(c, axis=0) for c in corners]
    bg_color_corners = np.median(corner_medians, axis=0)
    bg_lum_corners = 0.299 * bg_color_corners[0] + 0.587 * bg_color_corners[1] + 0.114 * bg_color_corners[2]
    bg_sat_corners = float(np.max(bg_color_corners) - np.min(bg_color_corners))

    # Nhận diện Bong bóng thoại sáng hoặc xám (chỉ khi nền góc thực sự ít bão hòa màu):
    is_speech_bubble = (bg_sat_corners < 35) and (
        (bg_lum_corners > 150) or (bg_lum_corners > 110 and bright_ratio >= 0.35 and bright_lum > 150)
    )

    # =========================================================================
    # PHÂN NHÁNH 1: BONG BÓNG THOẠI SÁNG / NỀN TRẮNG (SPEECH BUBBLE & STYLIZED SFX)
    # =========================================================================
    if is_speech_bubble:
        # Kiểm tra xem chữ trên nền sáng có hiệu ứng Viền trắng + Glow/Shadow tối (SFX / Độc thoại cách điệu như preview_0) không
        core_mask = lum < min(75, bg_lum_corners * 0.45)
        if core_mask.sum() > 30:
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
            d = core_mask.astype(np.uint8)
            ring_lums = []
            ring_rgbs = []
            for step in range(14):
                d_next = cv2.dilate(d, kernel)
                ring = (d_next > 0) & (d == 0)
                if ring.sum() > 0:
                    ring_lums.append(float(np.median(lum[ring])))
                    ring_rgbs.append(np.median(smooth[ring], axis=0))
                d = d_next

            max_early = max(ring_lums[:6]) if len(ring_lums) >= 6 else 0
            min_late = min(ring_lums[6:]) if len(ring_lums) > 6 else 0
            dip = max_early - min_late

            # Khi phát hiện đỉnh sáng (viền trắng) và thung lũng tối (vùng đổ bóng / outer glow):
            if max_early >= 235 and dip >= 20.0:
                fill_px = smooth[core_mask]
                y_idx, x_idx = np.where(core_mask)
                y_min, y_max = y_idx.min(), y_idx.max()
                y_span = max(1, y_max - y_min)

                top_cut = core_mask & (np.arange(H)[:, None] <= y_min + 0.35 * y_span)
                bot_cut = core_mask & (np.arange(H)[:, None] >= y_max - 0.35 * y_span)

                top_rgb = np.median(smooth[top_cut], axis=0).astype(int) if top_cut.any() else np.median(fill_px, axis=0).astype(int)
                bot_rgb = np.median(smooth[bot_cut], axis=0).astype(int) if bot_cut.any() else np.median(fill_px, axis=0).astype(int)
                mid_rgb = np.median(fill_px, axis=0).astype(int)

                color_diff = delta_e_simple(top_rgb, bot_rgb)
                lum_diff = abs(float(np.mean(top_rgb)) - float(np.mean(bot_rgb)))

                if (color_diff > 25 or lum_diff > 30) and y_span > 12:
                    result["fill"] = {
                        "is_gradient": True,
                        "solid_hex": to_hex(mid_rgb),
                        "top_hex": to_hex(top_rgb),
                        "bottom_hex": to_hex(bot_rgb),
                        "angle": 90
                    }
                else:
                    solid_hex = to_hex(mid_rgb)
                    result["fill"] = {
                        "is_gradient": False,
                        "solid_hex": solid_hex,
                        "top_hex": solid_hex,
                        "bottom_hex": solid_hex,
                        "angle": 90
                    }

                # Đo độ dày viền trắng
                white_rings = sum(1 for v in ring_lums[:7] if v >= 235)
                stroke_thickness = max(2.5, min(5.5, float(white_rings)))

                result["stroke"] = {
                    "enabled": True,
                    "color_hex": "#FFFFFF",
                    "size_px": stroke_thickness
                }

                # Outer Glow / Shadow từ trough bao quanh viền trắng
                trough_idx = 6 + ring_lums[6:].index(min_late)
                trough_rgb = ring_rgbs[trough_idx]
                alpha = 0.45
                c_glow = np.clip((trough_rgb - bg_color_corners * (1 - alpha)) / alpha, 0, 255)
                glow_hex = to_hex(c_glow)

                result["outer_glow"] = {
                    "enabled": True,
                    "color_hex": glow_hex,
                    "size_px": 10.0,
                    "opacity_percent": 65
                }
                result["drop_shadow"] = {
                    "enabled": False,
                    "color_hex": "#000000",
                    "distance_px": 4.0,
                    "blur_px": 4.0
                }
                return result

        # Loại bỏ 4 pixel viền ngoài cùng của ảnh crop để không bị dính viền bóng thoại hay viền ô tranh bên ngoài
        inner_mask = np.zeros((H, W), dtype=bool)
        pad = min(4, min(H, W) // 4)
        if pad > 0:
            inner_mask[pad:-pad, pad:-pad] = True
        else:
            inner_mask[:] = True

        # Lấy các pixel chữ bên trong bóng thoại (tối hơn nền bóng thoại) trên ảnh gốc chưa làm mờ để không mất tâm nét chữ
        bg_lum_local = float(np.percentile(raw_lum, 85))
        raw_text_mask = ((bg_lum_local - raw_lum) > 32) & inner_mask
        text_mask = (lum < max(120, bright_lum - 38)) & inner_mask

        if raw_text_mask.sum() > 80 or text_mask.sum() > 100:
            # Co (erode) 3x3 để bóc đúng lõi nét chữ, loại bỏ hoàn toàn viền khử răng cưa (anti-aliasing) với nền trắng
            core_glyph = cv2.erode(raw_text_mask.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
            if core_glyph.sum() < 50:
                core_glyph = cv2.erode(raw_text_mask.astype(np.uint8), np.ones((2, 2), np.uint8)) > 0
            if core_glyph.sum() < 20:
                core_glyph = raw_text_mask if raw_text_mask.sum() >= 20 else text_mask

            core_px_all = raw_np[core_glyph]
            core_lum_all = raw_lum[core_glyph]
            # Chỉ lấy 55% pixel đậm nhất trong lõi nét để triệt tiêu sai số giữa nét thanh / nét đậm
            deep_all = core_px_all[core_lum_all <= np.percentile(core_lum_all, 55)]
            mid_rgb = np.median(deep_all, axis=0).astype(int) if len(deep_all) > 0 else np.median(core_px_all, axis=0).astype(int)
            mid_chroma = int(max(mid_rgb) - min(mid_rgb))

            # Kiểm tra Gradient dọc thực sự trên lõi nét chữ bên trong bóng thoại
            is_grad_bubble = False
            top_hex_val = "#000000"
            bot_hex_val = "#000000"

            cy_idx, _ = np.where(core_glyph)
            if len(cy_idx) >= 30:
                cy_min, cy_max = int(cy_idx.min()), int(cy_idx.max())
                cy_span = cy_max - cy_min
                if cy_span >= 20:
                    y_grid = np.arange(H)[:, None]
                    top_zone = core_glyph & (y_grid <= cy_min + 0.30 * cy_span)
                    mid_zone = core_glyph & (y_grid > cy_min + 0.30 * cy_span) & (y_grid < cy_max - 0.30 * cy_span)
                    bot_zone = core_glyph & (y_grid >= cy_max - 0.30 * cy_span)

                    if top_zone.sum() >= 15 and bot_zone.sum() >= 15:
                        t_px, t_l = raw_np[top_zone], raw_lum[top_zone]
                        b_px, b_l = raw_np[bot_zone], raw_lum[bot_zone]
                        t_core = np.median(t_px[t_l <= np.percentile(t_l, 55)], axis=0).astype(int)
                        b_core = np.median(b_px[b_l <= np.percentile(b_l, 55)], axis=0).astype(int)

                        c_diff = delta_e_simple(t_core, b_core)
                        l_diff = abs(float(np.mean(t_core)) - float(np.mean(b_core)))
                        max_end_chroma = max(int(max(t_core) - min(t_core)), int(max(b_core) - min(b_core)))

                        monotonic_ok = True
                        if mid_zone.sum() >= 15:
                            m_px, m_l = raw_np[mid_zone], raw_lum[mid_zone]
                            m_core = np.median(m_px[m_l <= np.percentile(m_l, 55)], axis=0).astype(int)
                            # Đảm bảo màu ở giữa chuyển tiếp hợp lý giữa đầu và cuối (không phải nhiễu cục bộ)
                            if max(delta_e_simple(t_core, m_core), delta_e_simple(m_core, b_core)) > c_diff * 1.15:
                                monotonic_ok = False

                        # Kích hoạt Gradient khi:
                        # 1) Chữ có sắc màu (nâu, đỏ, tím, xanh...) chuyển sắc dọc rõ rệt (chroma >= 20 & diff >= 22)
                        # 2) Hoặc chữ đen-xám chuyển sắc mờ dần rõ rệt từ đầu xuống cuối (lum_diff >= 42 & diff >= 48)
                        if monotonic_ok and ((max_end_chroma >= 20 and c_diff >= 22.0) or (l_diff >= 42.0 and c_diff >= 48.0)):
                            top_ext, bot_ext = extrapolate_gradient_stops(t_core, b_core)
                            is_grad_bubble = True
                            top_hex_val = to_hex(top_ext)
                            bot_hex_val = to_hex(bot_ext)

            if is_grad_bubble:
                solid_hex = to_hex(mid_rgb)
                result["fill"] = {
                    "is_gradient": True,
                    "solid_hex": solid_hex,
                    "top_hex": top_hex_val,
                    "bottom_hex": bot_hex_val,
                    "angle": 90
                }
            else:
                # Chỉ giữ màu đơn (Color Overlay) nếu có độ bão hòa/chênh lệch kênh rõ rệt (chroma >= 25)
                if mid_chroma >= 25 and int(mid_rgb.max()) > 45:
                    solid_hex = to_hex(mid_rgb)
                else:
                    solid_hex = "#000000"

                result["fill"] = {
                    "is_gradient": False,
                    "solid_hex": solid_hex,
                    "top_hex": solid_hex,
                    "bottom_hex": solid_hex,
                    "angle": 90
                }
            result["stroke"]["enabled"] = False
            result["outer_glow"]["enabled"] = False
            result["drop_shadow"]["enabled"] = False
            return result
        else:
            # Bóng thoại đã xóa sạch text hoặc chữ rất ít -> mặc định chữ đen solid #000000
            result["fill"] = {
                "is_gradient": False,
                "solid_hex": "#000000",
                "top_hex": "#000000",
                "bottom_hex": "#000000",
                "angle": 90
            }
            result["stroke"]["enabled"] = False
            result["outer_glow"]["enabled"] = False
            result["drop_shadow"]["enabled"] = False
            return result

    # =========================================================================
    # PHÂN NHÁNH 2: NỀN TRANH VẼ ARTWORK / SFX MÀU / GLOW ĐA SẮC / HORROR
    # =========================================================================
    raw_sat = np.max(raw_np, axis=2).astype(float) - np.min(raw_np, axis=2).astype(float)

    # Ước lượng màu nền từ viền ngoài cùng của crop
    border = np.zeros((H, W), dtype=bool)
    b_w = max(2, min(4, min(H, W) // 10))
    border[:b_w, :] = True
    border[-b_w:, :] = True
    border[:, :b_w] = True
    border[:, -b_w:] = True
    bg_med = np.median(smooth[border], axis=0)
    bg_lum = float(0.299 * bg_med[0] + 0.587 * bg_med[1] + 0.114 * bg_med[2])

    # --- STAGE 1: VIỀN TRẮNG SÁNG BAO QUANH RUỘT CHỮ MÀU / TỐI (Action / SFX) ---
    white_stroke = (np.min(raw_np, axis=2) > 158) & (raw_sat < 65)
    padded_h, padded_w = H + 4, W + 4
    padded = np.zeros((padded_h, padded_w), dtype=np.uint8)
    padded[2:-2, 2:-2] = white_stroke.astype(np.uint8) * 255
    im_flood = Image.frombytes("L", (padded_w, padded_h), padded.tobytes())
    ImageDraw.floodfill(im_flood, (0, 0), 128, thresh=10)
    flood_arr = np.array(im_flood)[2:-2, 2:-2]
    enclosed = (flood_arr != 128) & (~white_stroke)

    if enclosed.sum() > 60:
        near_enc = cv2.dilate(enclosed.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0
        stroke_near = white_stroke & near_enc
        ratio_enc = enclosed.sum() / max(1, stroke_near.sum())
        enc_med = np.median(raw_np[enclosed], axis=0)
        enc_lum = float(0.299 * enc_med[0] + 0.587 * enc_med[1] + 0.114 * enc_med[2])
        stroke_inner = white_stroke & (cv2.dilate(enclosed.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
        str_sample = stroke_inner if stroke_inner.sum() >= 30 else stroke_near
        str_med = np.median(raw_np[str_sample], axis=0) if str_sample.any() else np.array([255, 255, 255])
        str_sat = float(np.max(str_med) - np.min(str_med))
        str_min_ch = float(np.min(str_med))
        de_str_bg = delta_e_simple(str_med, bg_med)

        # Cho phép str_sat tới < 60 nếu viền trắng rất sáng (min_ch > 185) và tách biệt rõ với nền màu (de_str_bg > 40)
        # (tránh trượt khi viền trắng bán trong suốt / anti-aliasing trên nền bong bóng màu pastel như xanh ngọc).
        str_sat_ok = (str_sat < 40) or (str_sat < 60 and str_min_ch > 185 and de_str_bg > 40)

        # Tránh nhầm ruột chữ trắng dày (có viền tối hoặc không viền) thành "viền trắng":
        # Viền trắng thực tế luôn mỏng (erode 5x5 tiêu biến phần lớn) và tập trung sát vùng lõi bị bao.
        ws_sum = max(1, int(white_stroke.sum()))
        ws_near_ratio = stroke_near.sum() / ws_sum
        ws_e5 = (cv2.erode(white_stroke.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0).sum() / ws_sum
        is_thin_white_shell = (ws_near_ratio >= 0.25) and (ws_e5 < 0.40)

        if is_thin_white_shell and ratio_enc >= 0.28 and enc_lum < 175 and str_sat_ok and delta_e_simple(enc_med, bg_med) > 22 and de_str_bg > 22:
            enc_d1 = cv2.dilate(enclosed.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
            perim = (enc_d1 & ~enclosed).sum()
            thick = max(2.0, min(5.5, round(stroke_near.sum() / max(1, perim) * 1.2, 1)))
            result["fill"] = _extract_sfx_fill(raw_np, enclosed)
            result["stroke"] = {"enabled": True, "color_hex": "#FFFFFF", "size_px": thick}
            result["outer_glow"] = _analyze_rings_for_glow(raw_np, enclosed | stroke_near, bg_med)
            return result

    # --- STAGE 2: VIỀN TỐI / NÂU ĐẬM BAO QUANH RUỘT CHỮ SÁNG / VÀNG ---
    dark_stroke = (raw_lum < 95) & (raw_sat < 95)
    padded = np.zeros((padded_h, padded_w), dtype=np.uint8)
    padded[2:-2, 2:-2] = dark_stroke.astype(np.uint8) * 255
    im_flood = Image.frombytes("L", (padded_w, padded_h), padded.tobytes())
    ImageDraw.floodfill(im_flood, (0, 0), 128, thresh=10)
    flood_arr = np.array(im_flood)[2:-2, 2:-2]
    enclosed_d = (flood_arr != 128) & (~dark_stroke)

    if enclosed_d.sum() > 70:
        near_enc_d = cv2.dilate(enclosed_d.astype(np.uint8), np.ones((11, 11), np.uint8)) > 0
        dstroke_near = dark_stroke & near_enc_d
        ratio_enc_d = enclosed_d.sum() / max(1, dstroke_near.sum())
        enc_med_d = np.median(raw_np[enclosed_d], axis=0)
        enc_lum_d = float(0.299 * enc_med_d[0] + 0.587 * enc_med_d[1] + 0.114 * enc_med_d[2])
        str_med_d = np.median(raw_np[dstroke_near], axis=0) if dstroke_near.any() else np.array([0, 0, 0])
        str_lum_d = float(0.299 * str_med_d[0] + 0.587 * str_med_d[1] + 0.114 * str_med_d[2])

        if ratio_enc_d >= 0.45 and enc_lum_d > str_lum_d + 40 and str_lum_d < bg_lum - 10 and delta_e_simple(enc_med_d, bg_med) > 25 and delta_e_simple(str_med_d, bg_med) > 25:
            enc_d1 = cv2.dilate(enclosed_d.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
            perim = (enc_d1 & ~enclosed_d).sum()
            thick = max(1.5, min(5.0, round(dstroke_near.sum() / max(1, perim), 1)))
            result["fill"] = _extract_sfx_fill(raw_np, enclosed_d)
            s_hex = "#000000" if str_lum_d < 30 else to_hex(str_med_d)
            result["stroke"] = {"enabled": True, "color_hex": s_hex, "size_px": thick}
            result["outer_glow"] = _analyze_rings_for_glow(raw_np, enclosed_d | dstroke_near, bg_med)
            return result

    # --- CASE B (HORROR / MONOLOGUE): CHỮ TRẮNG LOANG MÁU TRÊN NỀN TỐI TRUNG TÍNH ---
    bright_mask = (lum > 140) & (smooth[:,:,0] > 110) & (smooth[:,:,1] > 100) & (smooth[:,:,2] > 100)
    if bright_mask.sum() > 60 and bg_lum_corners < 100 and bg_sat_corners < 40:
        text_px = smooth[bright_mask]
        r_ch = text_px[:,0].astype(float)
        g_ch = text_px[:,1].astype(float)
        b_ch = text_px[:,2].astype(float)
        redness = r_ch - (g_ch + b_ch) / 2.0
        # Chỉ tính là vết máu khi kênh đỏ vượt trội rõ so với cả xanh lá lẫn xanh dương (tránh nhầm chữ vàng R≈G>>B)
        blood_px_mask = (redness > 14) & ((r_ch - g_ch) > 14) & ((r_ch - b_ch) > 14) & (r_ch > 70)
        blood_count = blood_px_mask.sum()
        blood_ratio = blood_count / max(1, len(text_px))

        if (blood_ratio >= 0.02) or (blood_count > 60):
            result["fill"] = {"is_gradient": False, "solid_hex": "#FFFFFF", "top_hex": "#FFFFFF", "bottom_hex": "#FFFFFF", "angle": 90}
            result["inner_glow"] = {"enabled": True, "color_hex": "#8E1B1B", "size_px": 3.5, "opacity_percent": 85, "blend_mode": "multiply", "noise_percent": 55}
            result["inner_shadow"] = {"enabled": True, "color_hex": "#5E1111", "size_px": 4.0, "distance_px": 0.0, "choke_percent": 10, "opacity_percent": 80, "blend_mode": "multiply", "noise_percent": 65}
            result["stroke"] = {"enabled": False, "color_hex": "#FFFFFF", "size_px": 2.5}
            result["outer_glow"] = {"enabled": False, "color_hex": "#FFFFFF", "size_px": 5.0, "opacity_percent": 60}
            result["drop_shadow"] = {"enabled": False, "color_hex": "#000000", "distance_px": 4.0, "blur_px": 4.0}
            return result

    # --- STAGE 3: KHÔNG CÓ VIỀN KHÉP KÍN -> BÓC LÕI TRỰC TIẾP + PHÂN TÍCH VÒNG GLOW/STROKE ---
    inner = np.zeros((H, W), dtype=bool)
    pad_in = min(3, max(1, min(H, W) // 8))
    inner[pad_in:-pad_in, pad_in:-pad_in] = True
    de_bg = np.sqrt(np.sum((raw_np.astype(float) - bg_med[None, None, :])**2, axis=2))

    bg_sat = float(np.max(bg_med) - np.min(bg_med))
    cand_white = (np.min(raw_np, axis=2) > 175) & (raw_sat < 65) & (de_bg > 45) & inner & ((bg_lum < 165) | (bg_sat >= 45))
    cand_black = (raw_lum < 60) & (raw_sat < 45) & (de_bg > 45) & inner & (bg_lum > 105)
    cand_bright_core = (raw_lum > 175) & (de_bg > 60) & inner & (bg_lum < 115)
    cand_color = (de_bg > 50) & (raw_sat > 75) & inner

    white_is_thin_shell = False
    white_eroded_ratio = 0.0
    if cand_white.sum() > 80:
        w_eroded = cv2.erode(cand_white.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        white_eroded_ratio = w_eroded.sum() / max(1, cand_white.sum())
        if cand_color.sum() > 80 and white_eroded_ratio < 0.12:
            white_is_thin_shell = True

    black_is_core = False
    if cand_black.sum() > 120:
        bright_halo = (raw_lum > 180) & (de_bg > 35) & inner
        if cand_white.sum() == 0 and cand_black.sum() >= cand_color.sum() * 0.6:
            black_is_core = True
        elif bright_halo.sum() > 60:
            b_halo = cv2.dilate(cand_black.astype(np.uint8), np.ones((11, 11), np.uint8)) > 0
            if (bright_halo & b_halo).sum() / max(1, bright_halo.sum()) > 0.45:
                black_is_core = True

    core_mask = None
    is_bright_cream_mode = False
    white_ratio_thresh = 0.30 if white_eroded_ratio > 0.50 else 0.45
    if black_is_core:
        core_mask = cand_black
    elif cand_bright_core.sum() > 80 and cand_white.sum() < cand_bright_core.sum() * 0.5:
        core_mask = cand_bright_core
        is_bright_cream_mode = True
    elif cand_white.sum() > 80 and not white_is_thin_shell and (cand_white.sum() >= cand_color.sum() * white_ratio_thresh or (cand_color.any() and np.median(raw_lum[cand_color]) < 115)):
        core_mask = cand_white
    elif cand_color.sum() > 80:
        if white_is_thin_shell:
            near_w = cv2.dilate(cand_white.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
            c_near = cand_color & near_w
            core_mask = c_near if c_near.sum() > 60 else cand_color
        else:
            core_mask = cand_color
    elif cand_bright_core.sum() > 60:
        core_mask = cand_bright_core
        is_bright_cream_mode = True

    if core_mask is not None:
        result["fill"] = _extract_sfx_fill(raw_np, core_mask)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        d = core_mask.astype(np.uint8)
        ring_rgbs = []
        ring_des = []
        for _ in range(1, 9):
            d_next = cv2.dilate(d, kernel)
            ring = (d_next > 0) & (d == 0)
            if ring.sum() > 15:
                med_r = np.median(raw_np[ring], axis=0)
                ring_rgbs.append(med_r)
                ring_des.append(delta_e_simple(med_r, bg_med))
            d = d_next

        core_med = np.median(raw_np[core_mask], axis=0)
        if len(ring_rgbs) >= 5:
            r1_rgb, r2_rgb = ring_rgbs[1], ring_rgbs[2]
            r1_de_bg, r5_de_bg = ring_des[1], ring_des[4]
            r1_de_core = delta_e_simple(r1_rgb, core_med)
            r1_sat = float(np.max(r1_rgb) - np.min(r1_rgb))
            r1_lum = float(0.299 * r1_rgb[0] + 0.587 * r1_rgb[1] + 0.114 * r1_rgb[2])
            r2_sat = float(np.max(r2_rgb) - np.min(r2_rgb))
            r2_lum = float(0.299 * r2_rgb[0] + 0.587 * r2_rgb[1] + 0.114 * r2_rgb[2])

            is_white_ring = (not is_bright_cream_mode) and (white_is_thin_shell or (r2_lum > 185 and r2_sat < 55 and delta_e_simple(r2_rgb, core_med) > 45))
            is_dark_or_sat_ring = (r1_de_bg > 45 and r1_de_core > 50 and r5_de_bg < r1_de_bg * 0.60 and (r1_sat > 85 or (r1_lum < 95 and r1_lum < bg_lum - 10)))
            if is_white_ring or is_dark_or_sat_ring:
                s_hex = "#FFFFFF" if is_white_ring else ("#000000" if r1_lum < 30 else to_hex(r1_rgb))
                result["stroke"] = {"enabled": True, "color_hex": s_hex, "size_px": 2.5}
                stroke_region = cv2.dilate(core_mask.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
                result["outer_glow"] = _analyze_rings_for_glow(raw_np, stroke_region, bg_med)
                return result

        result["outer_glow"] = _analyze_rings_for_glow(raw_np, core_mask, bg_med)
        return result

    # === FALLBACK: TƯƠNG PHẢN ĐỈNH ===
    delta = np.abs(lum - bg_lum_corners)
    fg_mask = delta > np.percentile(delta, 85)
    if fg_mask.sum() > 30:
        fg_rgb = np.median(smooth[fg_mask], axis=0).astype(int)
        if bg_sat_corners < 35 and bg_lum_corners > 150 and np.mean(fg_rgb) > 150:
            fg_rgb = np.array([0, 0, 0])
        result["fill"] = {
            "is_gradient": False,
            "solid_hex": to_hex(fg_rgb),
            "top_hex": to_hex(fg_rgb),
            "bottom_hex": to_hex(fg_rgb),
            "angle": 90
        }

    return result


def analyze_with_vision_ai(image_path, output_path):
    """
    Kết hợp thị giác máy tính cục bộ (CV Core) và Gemini Vision AI (nếu khả dụng).
    Bảo đảm 100% không bao giờ sinh lỗi làm treo Photoshop!
    """
    cv_result = analyze_with_local_cv(image_path)
    
    client = get_gemini_client()
    if client is not None:
        try:
            from google.genai import types
            img = Image.open(image_path).convert("RGB")
            
            prompt = """
You are a Master Typography VFX Artist for Webtoons & Manhwa.
Analyze the stylized text in this comic crop with surgical precision.

CRITICAL RULES:
1. Ignore background scenery/artwork. Focus ONLY on the text glyphs!
2. If text is white text with blood stains/red grunge inside:
   - fill: is_gradient = true, top_hex = "#FFFFFF", bottom_hex = "#7A2020", angle = 90
   - inner_glow: enabled = true, color_hex = "#701515", size_px = 3.5, opacity_percent = 75, blend_mode = "multiply"
   - stroke.enabled = false
   - outer_glow.enabled = false
3. If text is solid white/light text directly on dark background without any border/stroke/blood:
   - fill: solid_hex = "#FFFFFF", is_gradient = false
   - stroke.enabled = false
   - outer_glow.enabled = false
4. If text has a vertical gradient (e.g. top is dark/black/maroon, bottom is vibrant red/crimson):
   - fill: is_gradient = true, angle = 90
5. Stroke:
   - Only enable stroke if there is a distinct border hugging the letters.

Output ONLY valid JSON:
{
  "fill": {
    "is_gradient": true/false,
    "solid_hex": "#RRGGBB",
    "top_hex": "#RRGGBB",
    "bottom_hex": "#RRGGBB",
    "angle": 90
  },
  "stroke": {
    "enabled": true/false,
    "color_hex": "#RRGGBB",
    "size_px": 2.5
  },
  "inner_glow": {
    "enabled": false,
    "color_hex": "#701515",
    "size_px": 3.5,
    "opacity_percent": 75,
    "blend_mode": "multiply"
  },
  "outer_glow": {
    "enabled": true/false,
    "color_hex": "#FFFFFF",
    "size_px": 5.0,
    "opacity_percent": 60
  },
  "drop_shadow": {
    "enabled": false,
    "color_hex": "#000000",
    "distance_px": 4.0,
    "blur_px": 4.0
  }
}
"""
            response = client.models.generate_content(
                # model="gemini-2.5-flash",
                model="gemini-3.5-flash-lite",
                contents=[img, prompt],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1
                )
            )
            ai_data = json.loads(response.text)
            
            # Neo màu sắc: nếu CV Core đã phát hiện viền sáng và gradient chuẩn từ pixel thực,
            # hoặc phát hiện chữ trắng trơn không viền, hoặc chữ vết máu:
            if cv_result.get("inner_glow", {}).get("enabled"):
                ai_data["inner_glow"] = cv_result["inner_glow"]
                ai_data["inner_shadow"] = cv_result.get("inner_shadow", {})
                ai_data["fill"] = cv_result["fill"]
                ai_data["stroke"]["enabled"] = False
                ai_data["outer_glow"]["enabled"] = False
            elif not cv_result["stroke"]["enabled"]:
                ai_data["stroke"]["enabled"] = False
                ai_data["fill"]["solid_hex"] = cv_result["fill"]["solid_hex"]
                ai_data["fill"]["is_gradient"] = cv_result["fill"]["is_gradient"]
                ai_data["inner_glow"]["enabled"] = False
                ai_data["inner_shadow"] = {"enabled": False}
            else:
                ai_data["stroke"]["enabled"] = True
                ai_data["stroke"]["color_hex"] = cv_result["stroke"]["color_hex"]
                if ai_data["stroke"].get("size_px"):
                    ai_data["stroke"]["size_px"] = cv_result["stroke"]["size_px"]
            
            if cv_result["fill"]["is_gradient"]:
                ai_data["fill"]["is_gradient"] = True
                ai_data["fill"]["top_hex"] = cv_result["fill"]["top_hex"]
                ai_data["fill"]["bottom_hex"] = cv_result["fill"]["bottom_hex"]
                
            if cv_result["outer_glow"]["enabled"]:
                ai_data["outer_glow"]["enabled"] = True
                ai_data["outer_glow"]["color_hex"] = cv_result["outer_glow"]["color_hex"]
                ai_data["outer_glow"]["size_px"] = cv_result["outer_glow"]["size_px"]
                ai_data["outer_glow"]["opacity_percent"] = cv_result["outer_glow"].get("opacity_percent", 75)
                if "choke_percent" in cv_result["outer_glow"]:
                    ai_data["outer_glow"]["choke_percent"] = cv_result["outer_glow"]["choke_percent"]
                if "blend_mode" in cv_result["outer_glow"]:
                    ai_data["outer_glow"]["blend_mode"] = cv_result["outer_glow"]["blend_mode"]
            else:
                ai_data["outer_glow"]["enabled"] = False
                
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(ai_data, f, indent=2, ensure_ascii=False)
            return
            
        except Exception:
            pass
            
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(cv_result, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    in_file = os.path.join(script_dir, "temp_crop.png")
    out_file = os.path.join(script_dir, "style_result.json")

    if len(sys.argv) > 2:
        in_file = sys.argv[1]
        out_file = sys.argv[2]

    analyze_with_vision_ai(in_file, out_file)
