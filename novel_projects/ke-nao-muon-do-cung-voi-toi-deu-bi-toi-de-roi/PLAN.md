# PLAN.md — Kế Hoạch Dịch Thuật: Kẻ Nào Muốn Đọ Cứng Với Tôi Đều Bị Tôi Đè Rồi

## 1. Tổng Quan Dự Án

- **Tên truyện:** Kẻ Nào Muốn Đọ Cứng Với Tôi Đều Bị Tôi Đè Rồi (*《想刚我的都被我刚了》*)
- **Tác giả:** Thường Niệm Quân (常念君)
- **Ngôn ngữ gốc:** Tiếng Trung (Chinese)
- **Số chương raw đã lấy:** **103 chương** (`ch_001`..`ch_101` chính văn + `ch_102`–`ch_103` Phiên ngoại 1–2)
- **Tổng dung lượng:** 322.653 ký tự gốc (~3.132 ký tự/chương, ~101 đoạn/chương)
- **Nguồn raw:** 52shuku (`hw96.html`, 0 lỗi, sạch rác phân trang) + metadata/ảnh bìa JJWXC (`novelid=3936641`)
- **Phần còn thiếu cần lưu ý:** JJWXC có tổng 106 chương → còn thiếu 4 phiên ngoại cuối (Phiên ngoại 3–6) chưa có trong nguồn 52shuku.

---

## 2. Phân Chia Arc (5 Thế Giới + Phiên Ngoại)

| Arc | Phạm vi | Thế giới / Nhân vật thụ | Bối cảnh | Xưng hô dự kiến |
|---|---|---|---|---|
| **Arc 1** | `ch_001` – `ch_035` (35 chs) | **草原王** — Thảo Nguyên Vương (Ô Lực Thố) | Cổ đại thảo nguyên | `ta - ngươi / Thiền vu / ngài` |
| **Arc 2** | `ch_036` – `ch_054` (19 chs) | **死神** — Tử Thần | Kỳ ảo / Linh dị | Cập nhật khi vào đầu Arc 2 |
| **Arc 3** | `ch_055` – `ch_070` (16 chs) | **霸总** — Bá Tổng | Đô thị hiện đại | `tôi - cậu / anh` |
| **Arc 4** | `ch_071` – `ch_090` (20 chs) | **帝王家** — Đế Vương Gia | Cổ đại cung đình | `ta / thần - ngươi / bệ hạ` |
| **Arc 5** | `ch_091` – `ch_101` (11 chs) | **危先生** — Nguy Tiên Sinh | Hiện đại / Tổng kết | Cập nhật khi vào đầu Arc 5 |
| **Phiên ngoại** | `ch_102` – `ch_103` (2 chs) | Phiên ngoại 1–2 | Hậu chính văn | Theo từng thế giới |

---

## 3. Kế Hoạch Thực Thi Mini-Batch

- **Đợt mở đầu định hình văn phong (`ch_001` – `ch_005`):**
  - 1 worker (`inherit`/`pro`) khóa giọng văn dịu dàng mà nguy hiểm của Nguy Vân Bạch và chất hoang dã của Ô Lực Thố.
- **Các đợt tiếp theo (`ch_006` – `ch_103`):**
  - Chia **4–5 chương / 1 worker subagent**, chạy song song **2–3 worker / đợt** (tổng ~10–15 chương/đợt).
  - Ưu tiên `flash` cho các chương chuẩn; `inherit`/`pro` cho chương mở đầu mỗi Arc mới để khóa đúng nhân vật phụ & xưng hô.
  - Main Orchestrator kiểm tra 1:1, quét lỗi trợ từ đuôi tự sự (Mục 13), sinh `meta.json` và đồng bộ `TOC.md`, `chapters_index.json`, `timeline.json`.
