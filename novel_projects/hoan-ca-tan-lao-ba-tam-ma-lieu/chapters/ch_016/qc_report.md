# QC Report — Chương 16 (`ch_016`)

## 1. Kết quả Kiểm tra Tự động
- **Khớp đoạn 1:1 (`source.md` vs `translation.md`):** `141 / 141` (`PASS`)
- **Khoảng cách đoạn chuẩn `\n\n`:** Không có đoạn dính dòng (`PASS`)
- **Dấu ngoặc thoại chuẩn `“...”`:** 100% đúng chuẩn, tin nhắn WeChat giữ đúng ngoặc `【...】` (`PASS`)
- **Kiểm tra đuôi cảm thán / trợ từ tình thái thừa trong văn tự sự (Mục 13 AGENTS.md):** `0 hits` (`PASS`)

## 2. Kiểm tra Đại từ & Nhất quán Nhân vật
- **Ngôi 3 trần thuật:**
  - Cố Tích (POV): nhất quán duy nhất `anh`.
  - Ngôn Tòng Du: nhất quán `cậu`.
  - Lâm Thanh Nhiên: nhất quán `cậu ta`.
  - Trình Chước: nhất quán `hắn` (chỉ nhắc tên trong đoạn tự sự).
  - Nam sinh lạ mặt cuối chương: `nam sinh` (không dùng `anh`).
- **Đối thoại Đơn Tôn - Đơn Nghĩa:**
  - Cố Tích ↔ Ngôn Tòng Du: `tôi` ↔ `cậu` (đồng nhất toàn bộ chương, khớp giai đoạn mới quen).
  - Cố Tích ↔ Lâm Thanh Nhiên: `tôi` ↔ `cậu` (lạnh nhạt, dứt khoát).
  - Trình Chước ↔ Cố Tích (WeChat): Trình Chước xưng `em` gọi `anh Cố`, Cố Tích xưng `tôi` gọi `cậu`.
  - Nam sinh lạ mặt ↔ Cố Tích: Nam sinh xưng `em` gọi `đàn anh` / `đàn anh Cố Tích`, Cố Tích gọi `cậu`.
- **Địa danh & Thuật ngữ:** `荣城` -> `Vinh Thành`, `关东煮` -> `lẩu oden`, `小言` -> `Tiểu Ngôn`, `言同学` -> `bạn học Ngôn`.

## 3. Kết luận
- **Trạng thái:** `qc_approved` (`true`). Đạt chuẩn phát hành.
