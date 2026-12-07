# QC Report — Chương 20 (`ch_020`)

**Trạng thái:** `PASSED` (`qc_approved: true`)

---

## 1. Kiểm tra cấu trúc & định dạng (`1:1 Paragraph Alignment`)
- **Số đoạn không rỗng trong `source.md`:** `81` đoạn (1 tiêu đề + 80 đoạn nội dung).
- **Số đoạn không rỗng trong `translation.md`:** `81` đoạn (1 tiêu đề + 80 đoạn nội dung).
- **Khoảng cách đoạn:** Chuẩn `\n\n` giữa mọi đoạn (`adjacent_non_empty: []`).
- **Dấu ngoặc lời thoại:** Dùng 100% ngoặc kép cong `“...”` (19 cặp đóng mở cân bằng, `0` ngoặc thẳng `"`).
- **Sót ký tự gốc tiếng Trung:** `0` ký tự.

---

## 2. Kiểm tra đại từ, xưng hô & sắc thái
- **Trần thuật ngôi 3:**
  - Từ Nhứ Ảnh: thống nhất **`anh`**.
  - Phó Ngôn Triệt: thống nhất **`hắn`**.
  - Hệ thống 001: thống nhất **`nó`** / **`hệ thống`**.
  - Trợ lý Lý: thống nhất **`anh ta`**.
  - Hứa Hữu / Trợ lý Hứa: thống nhất **`anh ta`**.
- **Xưng hô đối thoại:**
  - Trợ lý Lý → Phó Ngôn Triệt: gọi `Phó tổng` / `ngài`, gọi Từ Nhứ Ảnh là `Đại thiếu gia`.
  - Từ Nhứ Ảnh ↔ Hệ thống 001: Từ Nhứ Ảnh xưng `tôi` — gọi `mày`; Hệ thống 001 xưng `001` — gọi `ký chủ`.
  - Từ Nhứ Ảnh ↔ Phó Ngôn Triệt: Từ Nhứ Ảnh xưng `anh` — gọi `em`; Phó Ngôn Triệt xưng `em` — gọi `anh` (lúc cố ý diễn kịch giận dỗi xa cách chuyển sang `tôi` — `Từ thiếu` / `ngài`).
  - Từ Nhứ Ảnh ↔ Hứa Hữu: Từ Nhứ Ảnh gọi `trợ lý Hứa` (nhắc Phó Ngôn Triệt là `cậu ta`), Hứa Hữu gọi `Đại thiếu gia` (nhắc Phó Ngôn Triệt là `Phó tổng`).
- **Phân định ngôi trần thuật vs đối thoại:** Không xuất hiện đại từ `tao` / `mày` trong văn trần thuật (`mày` chỉ xuất hiện 1 lần trong danh từ *khóe mắt đuôi mày*).
- **Sắc thái:** Giữ đúng nhịp hài hước – tấu hài ở đoạn Hệ thống 001 bật chế độ tâng bốc và màn hiểu lầm "anh em thực thụ" ngủ chung giường của Từ Nhứ Ảnh, tương phản với sự lạnh lùng thâm trầm của Phó Ngôn Triệt.

---

## 3. Kiểm tra chống lạm dụng đuôi cảm thán tự sự
- Kết quả quét Python trên toàn bộ văn trần thuật ngoài ngoặc kép `“...”`: `0` câu kết thúc bằng các đuôi cảm thán thừa (`mà thôi`, `rồi`, `thôi`, `mất rồi`, `mất`).

---

## 4. Kết luận
Bản dịch chương 20 đạt chuẩn 100% về đối chiếu 1:1, đại từ, xưng hô, định dạng và văn phong. Sẵn sàng phê duyệt.
