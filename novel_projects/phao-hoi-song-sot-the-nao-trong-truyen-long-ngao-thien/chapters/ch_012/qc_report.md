# QC Report — Chương 12 (`ch_012`)

**Trạng thái:** `PASSED` (`qc_approved: true`)

---

## 1. Kiểm tra cấu trúc & định dạng (`1:1 Paragraph Alignment`)
- **Số đoạn không rỗng trong `source.md`:** `83` đoạn (1 tiêu đề + 80 đoạn nội dung + 2 đoạn mục `【Lời tác giả】`).
- **Số đoạn không rỗng trong `translation.md`:** `83` đoạn (1 tiêu đề + 80 đoạn nội dung + 2 đoạn mục `【Lời tác giả】`).
- **Khoảng cách đoạn:** Chuẩn `\n\n` giữa mọi đoạn (`Adjacent non-empty lines: 0`).
- **Dấu ngoặc lời thoại:** Dùng 100% ngoặc kép cong `“...”` (30 cặp đóng mở cân bằng, `0` ngoặc thẳng `"`).
- **Sót ký tự gốc tiếng Trung:** `0` ký tự.

---

## 2. Kiểm tra đại từ, xưng hô & sắc thái
- **Trần thuật ngôi 3:**
  - Từ Nhứ Ảnh: thống nhất **`anh`**.
  - Phó Ngôn Triệt: thống nhất **`hắn`**.
  - Hệ thống 001: thống nhất **`nó`** / **`hệ thống`**.
  - Hứa Hữu / Trợ lý Hứa: thống nhất **`anh ta`**.
  - Chị Liễu: **`chị Liễu`**; vị thư ký đồng nghiệp: **`vị thư ký`** / **`đối phương`** (giữ trung tính giới đúng nguyên tác).
- **Xưng hô đối thoại:**
  - Hứa Hữu ↔ Phó Ngôn Triệt: Hứa Hữu gọi `Phó tổng`; Phó Ngôn Triệt xưng `tôi` — gọi `cậu`.
  - Từ Nhứ Ảnh ↔ Hệ thống 001: Từ Nhứ Ảnh xưng `tôi` — gọi `cậu`; Hệ thống 001 xưng `bổn hệ thống` — gọi `ký chủ`.
  - Từ Nhứ Ảnh ↔ Phó Ngôn Triệt: Từ Nhứ Ảnh gọi `em` (`“Ly kia mới là của em.”`); Phó Ngôn Triệt khen ngắn `“Cũng được.”`.
  - Vị thư ký ↔ Từ Nhứ Ảnh: Vị thư ký xưng `tôi` — gọi `Thư ký Từ`; Từ Nhứ Ảnh xưng `tôi` / `chúng ta`.
  - Hứa Hữu ↔ Từ Nhứ Ảnh: Hứa Hữu gọi `Thư ký Từ`.
- **Phân định ngôi trần thuật vs đối thoại:** Không xuất hiện đại từ `tao` / `mày` trong văn trần thuật (`mày` chỉ xuất hiện ở động từ/danh từ *nhíu mày*).

---

## 3. Kiểm tra chống lạm dụng đuôi cảm thán tự sự
- Kết quả quét Python trên toàn bộ văn trần thuật ngoài ngoặc kép `“...”`: `0` câu kết thúc bằng các đuôi cảm thán thừa (`mà thôi`, `rồi`, `thôi`, `mất rồi`, `mất`).

---

## 4. Kết luận
Bản dịch chương 12 đạt chuẩn 100% về đối chiếu 1:1, đại từ, xưng hô, sắc thái hài hước và quy chuẩn trình bày. Sẵn sàng phê duyệt.
