# QC REPORT — CHƯƠNG 3 (`ch_003`)

## 1. Kết quả kiểm tra định dạng & đối chiếu 1:1 (Python Verification)

- **Số đoạn văn không rỗng (`source.md` vs `translation.md`):** `76 / 76` (Khớp **100%**).
- **Khoảng cách đoạn văn (`\n\n`):** Đạt chuẩn (0 dòng dính `\n` trong nội bộ đoạn).
- **Dấu ngoặc kép lời thoại (`“...”`):** `20` cặp mở/đóng cân đối; `0` dấu ngoặc thẳng `"` sót lại.
- **Dấu câu nghi vấn (`？` vs `?`):** `18 / 18` khớp hoàn toàn.

---

## 2. Rà soát đại từ, xưng hô & thuật ngữ

- **Ngôi 3 trần thuật:**
  - Từ Nhứ Ảnh: thống nhất **`anh`**.
  - Phó Ngôn Triệt: thống nhất **`hắn`**.
  - Hệ thống 001: thống nhất **`nó`** / **`hệ thống`**.
  - Hứa Hữu: thống nhất **`cậu ta`** (tránh trùng với đại từ `anh` của Từ Nhứ Ảnh).
- **Xưng hô đối thoại:**
  - Từ Nhứ Ảnh ↔ Phó Ngôn Triệt: **`anh` – `em`** (hai chiều chuẩn xác theo `RULES.md`).
  - Từ Nhứ Ảnh ↔ Hứa Hữu: **`tôi` – `trợ lý Hứa`** / **`tôi` – `đại thiếu gia`**.
  - Từ Nhứ Ảnh ↔ Hệ thống 001: **`tôi` – `cậu`** (`bọn cậu`) / **`tôi` – `ký chủ`** (`ký chủ đại nhân`).
- **Thuật ngữ:** Đã chuyển hóa `许特助` / `特助` → **`trợ lý Hứa`** / **`trợ lý`** (không dùng Hán-Việt "đặc trợ"); giữ đúng sắc thái hài hước ở các đoạn tấu hài cùng Hệ thống 001 và bình luận livestream.

---

## 3. Rà soát đuôi cảm thán thừa trong văn tự sự

- Đã quét toàn bộ văn bản tự sự ngoài ngoặc kép: **`0` trường hợp** lạm dụng đuôi `mà thôi`, `rồi`, `thôi`, `mất rồi`, `mất` ở cuối câu trần thuật.
- Không có đại từ đối thoại `mày` / `tao` / `ngươi` lọt vào lời dẫn truyện ngôi 3.

---

## 4. Kết luận

- **Trạng thái QC:** **PASS (`qc_approved: true`)**
