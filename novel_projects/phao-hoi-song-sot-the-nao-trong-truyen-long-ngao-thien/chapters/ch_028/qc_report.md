# QC Report — Chương 28 (`ch_028`)

**Trạng thái:** `PASSED` (`qc_approved: true`)

---

## 1. Kiểm tra cấu trúc & định dạng (`1:1 Paragraph Alignment`)
- **Số đoạn không rỗng trong `source.md`:** `97` đoạn (1 tiêu đề + 93 đoạn nội dung + 4 đoạn lời tác giả).
- **Số đoạn không rỗng trong `translation.md`:** `97` đoạn (1 tiêu đề + 93 đoạn nội dung + 4 đoạn lời tác giả).
- **Khoảng cách đoạn:** Chuẩn `\n\n` giữa mọi đoạn (`Adjacent non-empty lines: []`).
- **Dấu ngoặc lời thoại:** Dùng 100% ngoặc kép cong `“...”` (31 cặp đóng mở cân bằng, 0 ngoặc thẳng `"`).
- **Sót ký tự gốc tiếng Trung:** `0` ký tự.

---

## 2. Kiểm tra đại từ, xưng hô & thuật ngữ Arc 2
- **Trần thuật ngôi 3:**
  - Lê Diểu: thống nhất **`anh`**.
  - Giang Túc Ngung / Hủ Ngọc: thống nhất **`hắn`**.
  - Hệ thống 001: thống nhất **`nó`** / **`hệ thống`**.
  - Bác Lý (hàng xóm): **`ông`** / **`bác Lý`**; Bà cụ: **`bà`** / **`bà cụ`**.
- **Xưng hô đối thoại:**
  - Hệ thống 001 → Lê Diểu: xưng `tôi` — gọi `ký chủ`.
  - Lê Diểu → Hệ thống 001: xưng `tôi` (giữ nhất quán, không nhảy xưng hô).
  - Sơ Quang ↔ Hủ Ngọc (chat riêng trong game): xưng `tôi` — gọi `cậu`.
  - Nhân viên quầy vé số → Lê Diểu: gọi `anh` (theo giới tính nam trên CCCD).
  - Bà cụ → Lê Diểu: xưng `bà lão` — gọi `cô gái` / `đứa trẻ ngoan` (đúng tình huống hiểu nhầm giới tính hài hước).
  - Bác Lý ↔ Lê Diểu: `chú` – `Tiểu Lê` / `cháu` – `bác Lý`.
- **Thuật ngữ Arc 2:** Chuẩn xác `Quân Hành` (`君行`), `Phó Sơn Hà` (`赴山河`), `hiệp lữ` (`侠侣`), `chủ nhà trọ` (`包租公`), `Sơ Quang` (`疏光`), `Hủ Ngọc` (`朽玉`), `Vận Khanh` (`韵卿`), `gia viên` (`家园`), `quả thăng hoa` (`升华果实`).
- **Phân định ngôi trần thuật vs đối thoại:** Không xuất hiện đại từ `tao` / `mày` trong văn trần thuật (`mày` chỉ xuất hiện ở danh từ *nhíu mày* tại đoạn 49 và 59).

---

## 3. Kiểm tra chống lạm dụng đuôi cảm thán tự sự
- Kết quả quét Python trên toàn bộ câu văn trần thuật ngoài ngoặc kép `“...”`: `0` câu kết thúc bằng các đuôi cảm thán thừa (`mà thôi`, `rồi`, `thôi`, `mất rồi`, `mất`).

---

## 4. Kết luận
Bản dịch mở đầu Arc 2 đạt chuẩn 100% về đối chiếu 1:1, đại từ, thuật ngữ võng du, sắc thái hài hước và quy chuẩn trình bày. Sẵn sàng phê duyệt.
