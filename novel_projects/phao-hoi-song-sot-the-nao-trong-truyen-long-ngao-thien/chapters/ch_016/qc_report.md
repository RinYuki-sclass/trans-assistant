# QC Report — Chương 16 (`ch_016`)

**Trạng thái:** `PASSED` (`qc_approved: true`)

---

## 1. Kiểm tra cấu trúc & định dạng (`1:1 Paragraph Alignment`)
- **Số đoạn không rỗng trong `source.md`:** `74` đoạn (1 tiêu đề + 70 đoạn nội dung + 3 đoạn mục Lời tác giả).
- **Số đoạn không rỗng trong `translation.md`:** `74` đoạn (1 tiêu đề + 70 đoạn nội dung + 3 đoạn mục Lời tác giả).
- **Khoảng cách đoạn:** Chuẩn `\n\n` giữa mọi đoạn (`Adjacent non-empty lines: 0`).
- **Dấu ngoặc lời thoại:** Dùng 100% ngoặc kép cong `“...”` (26 cặp đóng mở cân bằng, `0` ngoặc thẳng `"`).
- **Sót ký tự gốc tiếng Trung:** `0` ký tự.

---

## 2. Kiểm tra đại từ, xưng hô & sắc thái
- **Trần thuật ngôi 3:**
  - Từ Nhứ Ảnh: thống nhất **`anh`**.
  - Phó Ngôn Triệt: thống nhất **`hắn`**.
  - Hệ thống 001: thống nhất **`nó`** / **`hệ thống`**.
  - Hứa Hữu: thống nhất **`anh ta`**.
  - Lý Phàm (nhân vật mới): thống nhất **`Lý Phàm`** / **`anh ta`**.
- **Xưng hô đối thoại:**
  - Hứa Hữu ↔ Từ Nhứ Ảnh: Hứa Hữu xưng `tôi` — gọi `Đại thiếu` / `ngài`; Từ Nhứ Ảnh xưng `tôi` — gọi `cậu`.
  - Hứa Hữu ↔ Phó Ngôn Triệt: Hứa Hữu xưng `tôi` — gọi `Phó tổng` / `ngài`; Phó Ngôn Triệt gọi `cậu`.
  - Từ Nhứ Ảnh ↔ Hệ thống 001: Từ Nhứ Ảnh xưng `tôi` — gọi `cậu`; Hệ thống 001 xưng `tôi` / `hệ thống` — gọi `ký chủ` / `anh`.
- **Phân định ngôi trần thuật vs đối thoại:** Không xuất hiện đại từ `tao` / `mày` trong văn trần thuật (`mày` chỉ xuất hiện 2 lần ở danh từ *hàng mày*, *lông mày*).

---

## 3. Kiểm tra chống lạm dụng đuôi cảm thán tự sự
- Kết quả quét Python trên toàn bộ văn trần thuật ngoài ngoặc kép `“...”`: `0` câu kết thúc bằng các đuôi cảm thán thừa (`mà thôi`, `rồi`, `thôi`, `mất rồi`, `mất`).

---

## 4. Kết luận
Bản dịch chương 16 đạt chuẩn 100% về đối chiếu 1:1, đại từ, xưng hô, sắc thái hài hước và quy chuẩn trình bày. Sẵn sàng phê duyệt.
