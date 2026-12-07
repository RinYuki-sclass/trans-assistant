# QC Report — Chương 11 (`ch_011`)

**Trạng thái:** `PASSED` (`qc_approved: true`)

---

## 1. Kiểm tra cấu trúc & định dạng (`1:1 Paragraph Alignment`)
- **Số đoạn không rỗng trong `source.md`:** `71` đoạn (1 tiêu đề + 68 đoạn nội dung + 2 đoạn lời tác giả).
- **Số đoạn không rỗng trong `translation.md`:** `71` đoạn (1 tiêu đề + 68 đoạn nội dung + 2 đoạn lời tác giả).
- **Khoảng cách đoạn:** Chuẩn `\n\n` giữa mọi đoạn (`adjacent_nonempty: []`, `double_blank: []`).
- **Dấu ngoặc lời thoại:** Dùng 100% ngoặc kép cong `“...”` (25 cặp đóng mở cân bằng, 0 ngoặc thẳng `"`).
- **Sót ký tự gốc tiếng Trung:** `0` ký tự.

---

## 2. Kiểm tra đại từ, xưng hô & sắc thái
- **Trần thuật ngôi 3:**
  - Từ Nhứ Ảnh: thống nhất **`anh`**.
  - Phó Ngôn Triệt: thống nhất **`hắn`**.
  - Hệ thống 001 (nhắc đến): thống nhất **`nó`** / **`hệ thống`**.
  - Hứa Hữu / Trợ lý Hứa: thống nhất **`anh ta`** (phân biệt rõ với công `anh` và thụ `hắn`).
- **Xưng hô đối thoại:**
  - Tiểu Trang ↔ Hứa Hữu: Tiểu Trang gọi `anh Hứa` (nhắc Từ Nhứ Ảnh là `anh Từ`); Hứa Hữu xưng `tôi`.
  - Từ Nhứ Ảnh ↔ Phó Ngôn Triệt: Từ Nhứ Ảnh xưng `anh` — gọi `em`; Phó Ngôn Triệt xưng `em` — gọi `anh`.
  - Phó Ngôn Triệt ↔ Hứa Hữu: Phó Ngôn Triệt gọi `Trợ lý Hứa` / `cậu` (nhắc Từ Nhứ Ảnh là `anh ta`); Hứa Hữu xưng `tôi` — gọi `Phó tổng` (nhắc Từ Nhứ Ảnh là `Đại thiếu gia`).
- **Phân định ngôi trần thuật vs đối thoại:** Không xuất hiện đại từ `tao` / `mày` trong văn trần thuật (`mày` chỉ xuất hiện 2 lần ở danh từ *nhíu mày* và *đôi mày*).

---

## 3. Kiểm tra chống lạm dụng đuôi cảm thán tự sự
- Kết quả quét Python trên toàn bộ văn trần thuật ngoài ngoặc kép `“...”`: `0` câu kết thúc bằng các đuôi cảm thán thừa (`mà thôi`, `rồi`, `thôi`, `mất rồi`, `mất`).

---

## 4. Kết luận
Bản dịch đạt chuẩn 100% về đối chiếu 1:1, đại từ, xưng hô, sắc thái hài hước và quy chuẩn trình bày. Sẵn sàng phê duyệt.
