# PLAN.md — Kế hoạch Dịch Thuật: Hôm Nay Cũng Đang Giả Vờ Yếu Đuối [Mạt Thế]

## 1. Tổng quan Dự án
- **Tên truyện:** Hôm Nay Cũng Đang Giả Vờ Yếu Đuối [Mạt Thế] (*今天也在伪装柔弱[末世]*)
- **Tác giả:** Dưỡng Sinh Đại Sư (*养生大师*)
- **Ngôn ngữ gốc:** Tiếng Trung (`Chinese`) → Tiếng Việt (`Vietnamese`)
- **Tổng số chương:** 227 mục chương (`ch_001`..`ch_227`, tổng ~37.382 đoạn, trung bình ~164 đoạn/chương)

## 2. Phân chia Arc & Mốc Xưng Hô Dự Kiến
- **Arc 1 (Chương 1 – 14): Tỉnh dậy ở Núi Đoạn Linh & Gia nhập Căn cứ Vu Thành**
  - Độ Uẩn mất trí nhớ tỉnh dậy với dây leo Tơ hồng, đóng giả người thức tỉnh cấp E yếu đuối, gặp Lao Sơ Ngũ và tới Căn cứ Vu Thành.
  - Chương 14: Ứng Trường Hành chính thức xuất hiện (chốt bổ sung xưng hô Công–Thụ vào `AGENTS.md` và `memory/relationships.json` khi dịch tới mốc này).
- **Arc 2 (Chương 15 – 80): Lập đội, Thăm dò căn cứ & Khám phá thân thế**
  - Độ Uẩn và Ứng Trường Hành lập đội, vừa che giấu thực lực vừa quét sạch dị thú/kẻ thù, hé lộ manh mối ký ức và mạng lưới 8 đại căn cứ.
- **Arc 3 (Chương 81 – 160): Đại chiến các căn cứ & Bóc trần chân tướng mạt thế**
  - Phát triển tuyến đồng đội (vi quần tượng), giải mã nguồn gốc vụ nổ và ký ức bị mất.
- **Arc 4 (Chương 161 – 227): Trận chiến cuối cùng (Biển sâu) & Đại kết cục HE**
  - Đánh bại phản diện (Dương Học Dịch, Hồng Liêm...), đại chiến biển sâu và mừng sinh nhật viên mãn.

## 3. Kế hoạch Thực thi Mini-Batch
- **Batch 1 (Mở đầu định hình văn phong):** `ch_001` – `ch_005` (5 chương)
  - *Model:* `inherit` / `pro` để chuẩn hóa giọng văn châm biếm nhẹ nhàng, sắc bén của Độ Uẩn và hệ thống thuật ngữ mạt thế.
- **Batch 2 – 45 (Chạy liên hoàn Mini-Batch):**
  - Mỗi đợt chạy song song **2–3 Worker Subagent**, mỗi Worker phụ trách **3–5 chương liên tiếp**.
  - *Model:* `flash` cho các chương sinh hoạt/hành động chuẩn; `inherit`/`pro` cho các mốc quan trọng (Chương 14 gặp mặt thụ, chương hồi phục ký ức, đại chiến cuối).
- **Hậu kiểm tổng hợp (Mỗi đợt):** Chạy script Python kiểm tra 1:1 số đoạn, quét lỗi Mục 13, sinh `meta.json`, cập nhật `chapters_index.json`, `TOC.md`, `timeline.json`.
