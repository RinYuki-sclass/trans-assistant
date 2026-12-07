# QC Report - Chương 44 (`ch_044`)

## 1. Kiểm tra cấu trúc & định dạng
- **Khớp đoạn 1:1:** `136/136` đoạn (`match: True`).
- **Khoảng cách đoạn:** Chuẩn `\n\n` giữa tất cả các đoạn.
- **Dấu ngoặc thoại:** Chuẩn ngoặc kép cong `“...”`.

## 2. Kiểm tra đại từ & nhân vật
- **Ngôi 3 trần thuật:**
  - Cố Tích (Công chính, POV): `anh` (nhất quán 100%).
  - Ngôn Tòng Du (Thụ chính): `cậu` (nhất quán 100%).
  - Trình Chước, Hứa Cảnh Nhân, Lâm Thanh Nhiên: `cậu ta` (không dùng `anh`).
- **Đối thoại (Đơn Tôn - Đơn Nghĩa):**
  - Cố Tích & Ngôn Tòng Du: `tôi` - `cậu` (khớp tiến độ quan hệ hiện tại).
  - Trình Chước & Cố Tích: `em` - `anh Cố`.
  - Hứa Cảnh Nhân & Cố Tích: gọi `Cố Tiểu Tích` - `cậu`.

## 3. Kiểm tra Quy tắc Mục 13 (Anti-Modal Tail Spam)
- Quét toàn bộ văn bản tự sự ngoài ngoặc kép `“...”`: `0` câu kết thúc bằng `mà thôi`, `rồi`, `thôi`, `mất thôi`, `mất rồi`, `mất`.

## 4. Kết luận
- **Trạng thái:** `qc_approved`
