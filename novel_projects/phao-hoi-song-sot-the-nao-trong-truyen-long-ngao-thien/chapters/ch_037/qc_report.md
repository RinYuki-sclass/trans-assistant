# QC Report — Chương 37 (`ch_037`)

## 1. Kiểm Tra Cấu Trúc & Định Dạng (1:1 Alignment)
- **Số đoạn không rỗng `source.md`:** `85`
- **Số đoạn không rỗng `translation.md`:** `85`
- **Số khối tách bằng `\n\n`:** `85` (khớp 100%, không dính dòng, không gộp/tách đoạn).
- **Dấu ngoặc lời thoại:** Sử dụng 100% ngoặc kép cong `“...”`, không có ngoặc thẳng `"` hay gạch đầu dòng `-`.

## 2. Kiểm Tra Đại Từ & Xưng Hô
- **Ngôi 3 trần thuật:**
  - Lê Diểu (Sơ Quang): `anh` — nhất quán 100%.
  - Giang Túc Ngung (Hủ Ngọc): `hắn` — nhất quán 100%.
  - Hệ thống 001: `nó` / `hệ thống` — nhất quán 100%.
  - Lý Thạnh: `cậu ta` — nhất quán 100% (không bị lẫn `cậu` đơn lẻ ngoài thoại).
- **Đối thoại:**
  - Lê Diểu ↔ Hủ Ngọc: `tôi` – `cậu` (đồng bộ giai đoạn yêu qua mạng).
  - Lê Diểu ↔ Hệ thống 001: `tôi` – `hệ thống` / `tôi` – `ký chủ`.
  - Lý Thạnh ↔ Lê Diểu: `em` – `anh Tiểu Lê` / `anh` – `em`.

## 3. Kiểm Tra Văn Phong & Lỗi Chữ Việt
- **Cấm đuôi cảm thán thừa trong văn tự sự:** Đã rà soát toàn văn bản bằng script Python và đọc soát trực tiếp; không có câu trần thuật kết thúc bằng `mà thôi`, `rồi`, `thôi`, `mất rồi`, `mất`.
- **Sắc thái & Thuật ngữ:** Giữ nguyên nhịp hài hước, tấu hài nhẹ của Hệ thống 001 và Lê Diểu; thống nhất các thuật ngữ Arc 2 (`Quân Hành`, `Phó Sơn Hà`, `hiệp lữ`, `đại gia nạp tiền`, `tra IP`, `khóa IP`, `thanh tiến độ hai chiều`).

## 4. Kết Luận
- **Trạng thái:** Đạt chuẩn (`QC PASSED`).
