# QC Audit Report — Chương 28

## 1. Tổng quan kiểm định
- **Trạng thái:** `PASS (qc_approved)`
- **Khớp đoạn 1:1:** `102 / 102` đoạn (`source.md` vs `translation.md`), khớp tuyệt đối 100%.
- **Khoảng cách đoạn:** Chuẩn `\n\n`, không có dòng đơn dính liền (`SINGLE_NEWLINE: False`).
- **Dấu ngoặc thoại:** 100% ngoặc kép cong `“...”`, `0` ngoặc thẳng `"`.

## 2. Kiểm định Đại từ & Nhân vật
- **Ngôi 3 trần thuật:**
  - Cố Tích (Công chính, POV) = `anh` (duy nhất).
  - Ngôn Tòng Du (Thụ chính) = `cậu`.
  - Lộ Trì (nhắc tới trong suy nghĩ) = `cậu nhóc`.
  - Trình Chước, Hứa Cảnh Nhân, Tống Kim Trăn = gọi tên trực tiếp / `họ` / `hai người họ` (tuyệt đối không dùng `anh`).
- **Đối thoại Đơn Tôn - Đơn Nghĩa:**
  - Cố Tích $\leftrightarrow$ Ngôn Tòng Du: `tôi` - `Tiểu Ngôn`/`cậu` (đồng bộ với giai đoạn hiện tại từ ch_025, không nhảy xưng hô).
  - Trình Chước gọi Cố Tích là `anh Cố`, tự xưng `tôi`.
- **Địa danh đã khóa:** `荣城` = **Vinh Thành**, `荣城一中` = **Nhất Trung Vinh Thành**, `九桉山` = **núi Cửu Án**.

## 3. Kiểm định Mục 13 AGENTS.md (Anti-Modal Tail Spam)
- Quét tự động toàn bộ phần tự sự (ngoài ngoặc kép `“...”`) bằng regex:
  - `BAD_TAILS` (cuối đoạn): `0` vi phạm.
  - `MID_TAILS` (cuối câu giữa đoạn): `0` vi phạm.
- Câu văn trần thuật gọn gàng, kết thúc dứt khoát bằng động từ/tính từ/vị ngữ.
