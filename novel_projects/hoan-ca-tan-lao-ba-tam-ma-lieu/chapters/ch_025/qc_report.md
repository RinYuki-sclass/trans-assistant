# Báo Cáo QC — Chương 25

- **Dự án:** Đổi Vợ Mới Thì Đã Sao? [Trọng Sinh] (`hoan-ca-tan-lao-ba-tam-ma-lieu`)
- **Chương:** `ch_025`
- **Trạng thái:** `qc_approved` ✅

## 1. Kiểm tra định dạng & Căn chỉnh 1:1
- **Số đoạn gốc (`source.md`):** 219 đoạn
- **Số đoạn dịch (`translation.md`):** 219 đoạn
- **Khớp 1:1:** Đạt (`219/219`), bao gồm giữ nguyên 3 đoạn tách dòng ở đoạn 106–108 tương ứng dòng 211–215 của `source.md`.
- **Khoảng cách đoạn:** Đạt 100% chuẩn `\n\n`, không có lỗi dính dòng (`\n` đơn = 0).
- **Dấu ngoặc thoại:** Đạt 100% ngoặc kép cong `“...”`, không còn dấu ngoặc thẳng `"` (`0` lỗi).

## 2. Kiểm tra Đại từ & Xưng hô (Pronoun Binding)
- **Ngôi 3 trần thuật:**
  - Cố Tích = `anh` (duy nhất — đã rà soát toàn bộ 21/21 câu trần thuật có từ `anh`, 100% chỉ Cố Tích).
  - Ngôn Tòng Du = `cậu`.
  - Lâm Thanh Nhiên = `cậu ta`.
  - Hứa Cảnh Nhân, Trình Chước, Tống Kim Trăn = `hắn` (không dùng `anh`).
- **Đối thoại Đơn Tôn - Đơn Nghĩa:**
  - Cố Tích ↔ Ngôn Tòng Du: nhất quán `tôi` - `cậu` (Cố Tích gọi `Tiểu Ngôn`).
  - Bạn cùng phòng ↔ Cố Tích / Ngôn Tòng Du: nhất quán `tôi` / `bọn tôi` - `cậu` / `Tiểu Cố` / `anh Cố` / `bạn học Ngôn`.

## 3. Kiểm tra Quy tắc Chống Đệm Đuôi Tự Sự (Mục 13 AGENTS.md)
- Đã quét toàn bộ câu trần thuật ngoài ngoặc kép `“...”` bằng regex đối với các đuôi `mà thôi`, `mất thôi`, `mất rồi`, `rồi`, `thôi`, `mất`: **0 vi phạm**.
- Câu tự sự kết thúc dứt khoát, văn phong tự nhiên, mạch lạc.

## 4. Kết luận
Bản dịch đạt chuẩn xuất bản, đã phê duyệt QC (`qc_approved`).
