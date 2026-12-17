# PLAN.md — Kế hoạch Dịch Thuật: Ông Xã Tổng Tài Của Dụ Công Mất Trí Nhớ Rồi

## 1. Tổng quan Dự án
- **Tên truyện:** Ông Xã Tổng Tài Của Dụ Công Mất Trí Nhớ Rồi (*钓系攻的霸总丈夫失忆了*)
- **Tác giả:** Khương Nhẫn Đông (*姜忍冬*)
- **Ngôn ngữ gốc:** Tiếng Trung (`Chinese`) → Tiếng Việt (`Vietnamese`)
- **Tổng số chương:** 81 chương (~10.939 đoạn, trung bình ~135 đoạn/chương)
  - **Chính văn:** Chương 1 – Chương 66
  - **Phiên ngoại:** Chương 67 – Chương 81 (Học đường paro, Dân quốc paro, Vấn đáp 100 câu cặp đôi)

## 2. Phân chia Arc & Mốc Xưng Hô Dự Kiến
- **Arc 1 (Chương 1 – 15): Tai nạn mất trí nhớ & Ly hôn**
  - Trình Lẫm Châu tỉnh dậy sau tai nạn, đòi ly hôn; Tống Căng Úc ký ngay. Trình Lẫm Châu làm "chủ nhà", ghen tuông với "trai trẻ" và trở thành đại ca top 1 phòng livestream.
  - *Xưng hô:* `tôi - anh` (giữ khoảng cách, đôi lúc gọi `phu nhân` / `Trình Nhị`).
- **Arc 2 (Chương 16 – 40): Vả mặt, Bóc mã giáp & Truy thê hỏa táng tràng**
  - Hé lộ các "tình địch" và bí mật quá khứ; Trình Lẫm Châu tự vả liên hoàn, từng bước nhận ra tình cảm thực sự của mình dành cho Tống Căng Úc.
- **Arc 3 (Chương 41 – 66): Khôi phục ký ức & Chính văn HE**
  - Giải quyết hiểu lầm về anh trai quá cố và hôn ước năm xưa, khôi phục ký ức, ngọt sủng viên mãn.
- **Arc 4 (Chương 67 – 81): Phiên ngoại (Paro & Vấn đáp)**
  - Chương 67–73: Phiên ngoại Học đường paro.
  - Chương 74–80: Phiên ngoại Dân quốc giả tưởng paro.
  - Chương 81: Phiên ngoại Vấn đáp tương tính cặp đôi.

## 3. Kế hoạch Thực thi Mini-Batch
- **Batch 1 (Mở đầu định hình văn phong):** `ch_001` – `ch_005` (5 chương)
  - *Model:* `inherit` / `pro` (hoặc Orchestrator trực tiếp kiểm soát chặt văn phong, thuật ngữ, xưng hô).
- **Batch 2 – 16 (Chính văn & Phiên ngoại):** Chia mỗi đợt 2–3 Worker Subagent chạy song song, mỗi Worker phụ trách **3–5 chương liên tiếp** (`ch_006`..`ch_010`, `ch_011`..`ch_015`, ...).
  - *Model:* `flash` cho các chương đối thoại/sinh hoạt chuẩn; nâng lên `inherit`/`pro` cho các chương cao trào bóc trần chân tướng hoặc hồi phục ký ức.
- **Hậu kiểm tổng hợp (Mỗi đợt):** Chạy 1 script Python kiểm tra 1:1 số đoạn, quét lỗi Mục 13, sinh `meta.json` và cập nhật `chapters_index.json`, `TOC.md`, `timeline.json`.
