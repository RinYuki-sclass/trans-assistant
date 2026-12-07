# Báo cáo QC — Chương 4 (`ch_004`)

**Trạng thái:** Đạt chuẩn (`qc_approved: true`)

---

## 1. Kiểm tra Cấu trúc & Căn lề 1:1 (`1:1 Alignment`)
- **Số đoạn không rỗng `source.md`:** `91` đoạn (gồm tiêu đề H1 + 90 đoạn nội dung).
- **Số đoạn không rỗng `translation.md`:** `91` đoạn (gồm tiêu đề H1 + 90 đoạn nội dung).
- **Khoảng cách đoạn (`\n\n`):** Đạt 100%, không có dòng dính (`\n`) hay dư dòng trống (`\n\n\n`).
- **Dấu ngoặc lời thoại:** Toàn bộ lời thoại trực tiếp dùng ngoặc kép cong `“...”` (không tồn tại dấu ngoặc thẳng `"`). Các dòng truyền âm trong đầu và tin nhắn nhóm chat giữ nguyên ngoặc `【...】` khớp nguyên tác.

---

## 2. Kiểm tra Đại từ & Xưng hô
- **Trần thuật ngôi 3:**
  - Từ Nhứ Ảnh: thống nhất **`anh`**.
  - Phó Ngôn Triệt: thống nhất **`hắn`**.
  - Hệ thống 001: thống nhất **`nó`** / **`hệ thống`**.
- **Đối thoại:**
  - Từ Nhứ Ảnh ↔ Hệ thống 001: **`tôi` — `cậu`** và **`tôi` — `ký chủ`** (nhất quán xuyên suốt chương, không nhảy ngôi).
  - Từ Nhứ Ảnh ↔ Phó Ngôn Triệt: **`anh` — `em`** và **`em` — `anh`** (đúng vỏ bọc anh em và quy tắc `RULES.md`).
  - Không có đại từ đối thoại (`mày`, `tao`) lọt vào văn trần thuật ngôi 3.

---

## 3. Kiểm tra Văn phong & Cấm Đệm Đuôi Cảm Thán
- Đã rà soát tự động bằng Python trên toàn bộ câu trần thuật ngoài ngoặc thoại (`“...”`, `【...】`): **0 lỗi** kết câu bằng các trợ từ tình thái thừa (*“mà thôi”*, *“rồi”*, *“thôi”*, *“mất rồi”*, *“mất”*).
- Giữ trọn sắc thái hài hước, tấu hài ở đoạn livestream, khẩu chiến với Hệ thống 001 và nhóm chat hóng chuyện của nhân viên Từ thị.
