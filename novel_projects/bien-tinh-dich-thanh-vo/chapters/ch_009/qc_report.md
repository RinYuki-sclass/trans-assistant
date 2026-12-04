# QC Report - Chương 9 (ch_009): Chương 8: Cắn nhẹ thôi

## 1. Kiểm tra định dạng & Đối chiếu nguyên tác
- **Số đoạn văn (Paragraph Alignment):** `source.md` = 85 đoạn | `translation.md` = 85 đoạn -> **ĐẠT (1:1)**.
- **Khoảng cách đoạn (`\n\n`):** Không có đoạn nào dính dòng đơn (`single_nl_paragraphs: []`) -> **ĐẠT**.
- **Dấu ngoặc thoại (`“...”`):** Toàn bộ lời thoại sử dụng ngoặc kép cong tiếng Việt `“...”`, không dùng gạch đầu dòng `-` -> **ĐẠT**.

## 2. Kiểm tra Xưng hô & Nhất quán (Pronoun & Entity Consistency)
- **Trần thuật ngôi 3:** Nhậm Nhĩ dùng nhất quán `cậu` / `Nhậm Nhĩ`; Tống Vãn Đình dùng nhất quán `anh` / `Tống Vãn Đình` -> **ĐẠT**.
- **Đối thoại Giai đoạn 1:**
  - Tống Vãn Đình -> Nhậm Nhĩ: khóa cứng cặp `tôi` - `cậu` xuyên suốt cả cảnh bị cưỡng hôn lẫn lúc mắng mỏ, không xảy ra hiện tượng nhảy ngôi -> **ĐẠT**.
  - Tống Vãn Đình <-> Khương Miên: `anh` - `em` / `anh Đình` - `Miên Miên` -> **ĐẠT**.
  - Tống Vãn Đình <-> Cao Tụng Văn: `cháu` - `dì Cao` -> **ĐẠT**.
  - Gã tóc vàng & đồng bọn: `tao` - `mày` chỉ nằm trong ngoặc thoại trực tiếp, không lọt vào câu trần thuật -> **ĐẠT**.

## 3. Kết luận
- **Trạng thái:** `PASS` (Đạt chuẩn QC).
