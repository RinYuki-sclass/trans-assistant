# QC Report — Chương 25 (`ch_025`)

**Trạng thái:** `PASSED` (`qc_approved: true`)

---

## 1. Kiểm tra cấu trúc & định dạng (`1:1 Paragraph Alignment`)
- **Số đoạn không rỗng trong `source.md`:** `260` đoạn (1 tiêu đề + 256 đoạn nội dung chính + 3 đoạn mục `【Lời tác giả】`).
- **Số đoạn không rỗng trong `translation.md`:** `260` đoạn (1 tiêu đề + 256 đoạn nội dung chính + 3 đoạn mục `【Lời tác giả】`).
- **Khoảng cách đoạn:** Chuẩn `\n\n` giữa mọi đoạn (`adjacent_non_empty: 0`, `multi_blank: 0`).
- **Dấu ngoặc lời thoại:** Dùng 100% ngoặc kép cong `“...”` (67 cặp đóng mở cân bằng, `0` ngoặc thẳng `"`), độc thoại nội tâm và từ nhấn mạnh dùng `‘...’`.
- **Sót ký tự gốc tiếng Trung:** `0` ký tự.

---

## 2. Kiểm tra đại từ, xưng hô & sắc thái
- **Trần thuật ngôi 3:**
  - Từ Nhứ Ảnh: thống nhất **`anh`**.
  - Phó Ngôn Triệt: thống nhất **`hắn`**.
  - Hệ thống 001: thống nhất **`nó`** / **`hệ thống`**.
  - Hứa Hữu / Trợ lý Hứa: thống nhất **`anh ta`**.
  - Lý Phàm / Trợ lý Lý: thống nhất **`anh ta`**.
  - Bác họ (anh họ của cha Từ Nhứ Ảnh): thống nhất **`ông ta`**.
- **Xưng hô đối thoại:**
  - Phó Ngôn Triệt ↔ Hứa Hữu: Phó Ngôn Triệt xưng `tôi` — gọi `anh` / `trợ lý Hứa`; Hứa Hữu xưng `tôi` — gọi `Phó tổng`.
  - Từ Nhứ Ảnh ↔ Hệ thống 001: Từ Nhứ Ảnh xưng `tôi` — gọi `mày`; Hệ thống 001 xưng `tôi` — gọi `ký chủ`.
  - Phó Ngôn Triệt → Từ Nhứ Ảnh: giữ vững `em` — `anh` xuyên suốt (kể cả khi tỏ tình).
  - Từ Nhứ Ảnh → Phó Ngôn Triệt: thống nhất `tôi` — `cậu` sau biến cố cuối chương 24.
  - Bác sĩ → Phó Ngôn Triệt: gọi `Phó tiên sinh` / `ngài`.
- **Phân định ngôi trần thuật vs đối thoại:** `0` đại từ `tao` / `mày` trong văn trần thuật (`3` kết quả khớp regex `mày` đều là danh từ *cau mày*, *chân mày*, *hàng mày*).
- **Sắc thái:** Giữ đúng nhịp đối lập giữa sự tàn nhẫn tính toán của Phó Ngôn Triệt khi ép Hứa Hữu rút lui, màn leo cửa sổ mặt dày tỏ tình đầy hài hước và cao trào khủng hoảng dư luận cuối chương.

---

## 3. Kiểm tra chống lạm dụng đuôi cảm thán tự sự
- Kết quả quét Python trên toàn bộ văn trần thuật ngoài ngoặc kép `“...”`: `0` câu dùng trợ từ cảm thán thừa ở cuối câu (chỉ có 1 kết quả khớp là thành ngữ cố định *“muốn nói lại thôi”* dịch sát từ *欲言又止* ở đoạn Lý Phàm ngập ngừng, hoàn toàn hợp lệ).

---

## 4. Kết luận
Bản dịch chương 25 đạt chuẩn 100% về đối chiếu 1:1, đại từ, xưng hô, định dạng và văn phong. Đã chốt `meta.json` với `qc_approved: true`.
