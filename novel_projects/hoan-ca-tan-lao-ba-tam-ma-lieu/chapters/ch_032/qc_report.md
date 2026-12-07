# Báo Cáo QC - Chương 32

## 1. Kết quả kiểm tra định dạng & số đoạn
- **Số đoạn gốc (`source.md`):** 102
- **Số đoạn dịch (`translation.md`):** 102
- **Khớp 1:1:** Đạt (102/102), ngăn cách đúng chuẩn `\n\n`.
- **Ngoặc thoại:** 100% sử dụng ngoặc kép cong `“...”`, không có dấu `"` thẳng (`straight_quotes: 0`).

## 2. Kiểm tra đại từ & nhân vật
- **Ngôi 3 trần thuật:**
  - Cố Tích: `anh` (duy nhất, không dùng cho nam phụ khác).
  - Ngôn Tòng Du: `cậu`.
  - Lâm Thanh Nhiên: `cậu ta`.
  - Trình Chước, Hứa Cảnh Nhân: gọi tên / `hắn` (không dùng `anh`).
- **Xưng hô đối thoại (Đơn Tôn - Đơn Nghĩa):**
  - Cố Tích <-> Ngôn Tòng Du: nhất quán `tôi` - `cậu` (Cố Tích gọi đùa `Du Thần` trước mặt Lâm Thanh Nhiên).
  - Cố Tích <-> Lâm Thanh Nhiên: nhất quán `tôi` - `cậu`.
  - Lâm Thanh Nhiên -> Ngôn Tòng Du: nhất quán `tôi` - `cậu` / `Du Thần`.
  - Trình Chước <-> Hứa Cảnh Nhân: nhắc Cố Tích là `anh Cố` / `Tiểu Cố`, Lâm Thanh Nhiên là `kẻ họ Lâm kia`.

## 3. Kiểm tra quy tắc Mục 13 (Chống đuôi tình thái tự sự)
- Quét toàn bộ văn tự sự (ngoài ngoặc kép `“...”`) bằng regex: **0** lỗi đuôi `mà thôi`, `rồi`, `thôi`, `mất thôi`, `mất rồi`, `mất` ở cả cuối đoạn lẫn giữa đoạn.

## 4. Kết luận
- **Trạng thái:** `qc_approved` (Đạt toàn bộ tiêu chuẩn dịch thuật và trình bày).
