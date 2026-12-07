# QC Report — Chương 7 (`ch_007`)

**Trạng thái:** `PASSED` (`qc_approved: true`)

---

## 1. Kiểm tra cấu trúc & định dạng (`1:1 Paragraph Alignment`)
- **Số đoạn không rỗng trong `source.md`:** `75` đoạn (1 tiêu đề + 72 đoạn nội dung + 2 đoạn lời tác giả).
- **Số đoạn không rỗng trong `translation.md`:** `75` đoạn (1 tiêu đề + 72 đoạn nội dung + 2 đoạn lời tác giả).
- **Khoảng cách đoạn:** Chuẩn `\n\n` giữa mọi đoạn (`Adjacent non-empty lines: []`).
- **Dấu ngoặc lời thoại:** Dùng 100% ngoặc kép cong `“...”` (38 cặp đóng mở cân bằng, 0 ngoặc thẳng `"`).
- **Sót ký tự gốc tiếng Trung:** `0` ký tự.

---

## 2. Kiểm tra đại từ, xưng hô & sắc thái
- **Trần thuật ngôi 3:**
  - Từ Nhứ Ảnh: thống nhất **`anh`**.
  - Hứa Hữu / Trợ lý Hứa: thống nhất **`anh ta`** / **`Hứa Hữu`** (phân biệt rõ với công `anh` và thụ `hắn`).
  - Cố Văn Chi: dùng **`Cố Văn Chi`** trực tiếp để tránh trùng lặp đại từ với Hứa Hữu và Từ Nhứ Ảnh.
  - Phó Ngôn Triệt (nhắc tên): **`Phó Ngôn Triệt`** / **`sếp`**.
  - Quan Đại (nhắc tên): **`Quan Đại`**.
- **Xưng hô đối thoại:**
  - Hứa Hữu ↔ Từ Nhứ Ảnh: Hứa Hữu xưng `tôi` — ban đầu gọi `Đại thiếu gia` (`ngài`), sau khi bị Từ Nhứ Ảnh yêu cầu đổi cách xưng hô thì chuyển sang gọi `anh Từ`; Từ Nhứ Ảnh xưng `tôi` — gọi `Trợ lý Hứa` / `Tiểu Hứa` / `cậu`.
  - Thành viên studio ↔ Từ Nhứ Ảnh: nhân viên xưng `em` — gọi `ông chủ` / `anh Từ`; Từ Nhứ Ảnh xưng `tôi` — gọi `mọi người` / `Tiểu Đàm` / `cậu`.
  - Thành viên studio ↔ Hứa Hữu: xưng `em` — gọi `anh Hứa`.
- **Phân định ngôi trần thuật vs đối thoại:** Không xuất hiện đại từ `tao` / `mày` trong văn trần thuật (`mày` chỉ xuất hiện 1 lần ở danh từ *mày mắt thanh tú*).

---

## 3. Kiểm tra chống lạm dụng đuôi cảm thán tự sự
- Kết quả quét Python trên toàn bộ văn trần thuật ngoài ngoặc kép `“...”`: `0` câu kết thúc bằng các đuôi cảm thán thừa (`mà thôi`, `rồi`, `thôi`, `mất rồi`, `mất`).

---

## 4. Kết luận
Bản dịch đạt chuẩn 100% về đối chiếu 1:1, đại từ, xưng hô, sắc thái hài hước và quy chuẩn trình bày. Sẵn sàng phê duyệt.
