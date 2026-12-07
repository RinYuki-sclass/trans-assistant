# QC Report — Chương 32 (`ch_032`)

**Dự án:** Pháo Hôi Sống Sót Thế Nào Trong Truyện Long Ngạo Thiên  
**Arc:** Arc 2 — Thế giới 2: Võng du (*Quân Hành* / Phó Sơn Hà)  
**Trạng thái:** **PASS (100% Đạt chuẩn)**

---

## 1. Kết quả kiểm tra tự động bằng Python
- **Số đoạn văn bản gốc (`source.md`):** 79 đoạn không rỗng.
- **Số đoạn bản dịch (`translation.md`):** 79 đoạn không rỗng.
- **Đối chiếu 1:1 (`1:1 Paragraph Alignment`):** Khớp chính xác **79/79** (100%).
- **Khoảng cách đoạn (`\n\n`):** Đạt chuẩn 100%, không có hai đoạn liền nhau thiếu dòng trống.
- **Dấu ngoặc lời thoại:** Toàn bộ thoại trực tiếp sử dụng ngoặc kép cong `“...”`, không lẫn ngoặc thẳng `"..."`.

## 2. Rà soát Đại từ, Xưng hô & Nhất quán
- **Ngôi 3 trần thuật:**
  - Lê Diểu (Sơ Quang): `anh` — nhất quán 100%.
  - Giang Túc Ngung (Hủ Ngọc): `hắn` — nhất quán 100%.
  - Vân Gian Kinh Hồng: `cậu ta` — nhất quán 100%.
  - Lý Thạnh (Tiểu Thạnh): `cậu` / `Lý Thạnh` — nhất quán 100%.
  - Hệ thống 001: `nó` (đã khóa trong `qa_clarifications.md`).
- **Đối thoại & Kênh chat:**
  - Lê Diểu ↔ Hủ Ngọc: `tôi` — `cậu` (`Tiểu Quang` / `Hủ Ngọc`).
  - Lý Thạnh ↔ Lê Diểu: `em` — `anh Tiểu Lê` / `anh`, và `anh` — `Tiểu Thạnh` / `em`.
  - Vân Gian Kinh Hồng → acc Sơ Quang (do Hủ Ngọc cầm): `em` — `anh`, gọi sư phụ.
  - Kênh chat giữ nguyên định dạng `[Chat riêng] 【...】:` và `[Bang hội] 【...】:` đồng bộ với các chương trước.
  - Không xuất hiện hiện tượng đá ngôi hay `mày / tao` trong câu trần thuật (chỉ có danh từ *nhíu mày*, *mày mắt*).

## 3. Kiểm tra Hư từ & Văn phong
- **Chống đệm đuôi cảm thán thừa (Rule 13):** Đã quét toàn bộ câu trần thuật ngoài ngoặc kép, **0 lỗi** kết đuôi bằng `... mà thôi.`, `... mất rồi.`, `... rồi.`, `... thôi.`, `... mất.`.
- **Sắc thái:** Giữ đúng nhịp hài hước của màn đấu khẩu kênh bang hội và nét xót xa khi miêu tả tình trạng bệnh tật tái phát của Lê Diểu.
