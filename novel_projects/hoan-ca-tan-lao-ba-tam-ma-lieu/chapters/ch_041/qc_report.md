# BÁO CÁO QC — CHƯƠNG 41

## 1. Kiểm tra cấu trúc & định dạng
- **Khớp đoạn 1:1:** `source.md` = 111 đoạn, `translation.md` = 111 đoạn (`len(src) == len(trans) == 111`).
- **Khoảng cách đoạn:** Chuẩn `\n\n` xuyên suốt toàn chương.
- **Dấu ngoặc thoại:** Dùng ngoặc kép cong `“...”` cho toàn bộ lời thoại trực tiếp.
- **Xử lý lỗi raw:** Chuỗi anti-crawl `喃颩` xen giữa `言从逾` (dòng 103–107 `source.md`) đã được làm sạch, giữ nguyên 3 đoạn mượt mà.

## 2. Kiểm tra đại từ & nhân vật
- **Trần thuật ngôi 3:**
  - Cố Tích: `anh` (nhất quán 100%).
  - Ngôn Tòng Du: `cậu` (nhất quán 100%).
  - Lộ Trì: `cậu nhóc` / `thằng bé` / `cậu em trai` (không dùng `anh`).
  - Dì Vưu (Vưu Lan Thục), Trình Chước, Lâm Thanh Nhiên: đúng quy chuẩn.
- **Đối thoại Đơn Tôn - Đơn Nghĩa:**
  - Cố Tích ↔ Ngôn Tòng Du: `tôi` – `cậu` (cố định).
  - Cố Tích ↔ Lộ Trì: `anh` – `em` (cố định).

## 3. Kiểm tra quy tắc chống đuôi tình thái (Mục 13 AGENTS.md)
- Đã quét toàn bộ câu tự sự ngoài ngoặc kép `“...”`: **0 câu** kết thúc bằng `mà thôi`, `rồi`, `thôi`, `mất thôi`, `mất rồi`, `mất`.

## 4. Kết luận
- **Trạng thái:** `qc_approved` (Đạt chuẩn 100%).
