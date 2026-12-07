# QC Report — Chương 39 (`ch_039`)

**Dự án:** Pháo Hôi Sống Sót Thế Nào Trong Truyện Long Ngạo Thiên  
**Arc:** Arc 2 — Võng du  
**Trạng thái:** ✅ ĐẠT (`qc_approved: true`)

---

## 1. Kiểm Tra Định Dạng & Căn Chỉnh (Format & Alignment)
- **Số đoạn không rỗng `source.md`:** `79` đoạn (1 tiêu đề + 78 đoạn nội dung).
- **Số đoạn không rỗng `translation.md`:** `79` đoạn (khớp 1:1 — `100%`).
- **Khoảng cách đoạn (`\n\n`):** `79` khối đơn dòng tách nhau đúng 1 dòng trống (`\n\n`), không dính dòng.
- **Dấu ngoặc lời thoại:** Tất cả lời thoại trực tiếp trên các kênh `[Chat riêng]` và `[Tổ đội]` đều dùng ngoặc kép cong `“...”` (trừ tag đính kèm `[Ảnh.jpg]`).

---

## 2. Kiểm Tra Đại Từ & Nhất Quán Nhân Vật (Pronoun & Consistency Audit)
- **Lê Diểu (Sơ Quang / Nguyệt Lạc Ô Đề):** Trần thuật ngôi 3 dùng thống nhất **`anh`**.
- **Giang Túc Ngung (Hủ Ngọc):** Trần thuật ngôi 3 dùng thống nhất **`hắn`**.
- **Hệ thống 001:** Nhắc thoáng qua bằng danh xưng **`hệ thống`**.
- **Thần Hôn & Nguyệt Lạc Ô Đề:** Đối thoại dùng cố định cặp **`tôi - cậu`** (gọi thân mật `Ô Đề`).
- **Mộ Sắc Giang Vãn & Nguyệt Lạc Ô Đề:** Đối thoại dùng cố định cặp **`tôi - cậu`** (gọi thân mật `Tiểu Ô`), trần thuật ngôi 3 cho Mộ Sắc Giang Vãn dùng **`cô nàng`**.
- **Đá ngôi (`mày` / `tao` trong tự sự):** Không có lỗi đá ngôi (regex kiểm tra chỉ khớp từ ghép `chau mày`).

---

## 3. Kiểm Tra Chống Spam Đuôi Cảm Thán & Thuật Ngữ
- **Đuôi cảm thán thừa (`mà thôi`, `rồi`, `thôi`, `mất rồi`, `mất`) trong văn tự sự:** `0` lỗi (đã kiểm tra tự động bằng Python trên toàn bộ 79 đoạn ngoài ngoặc kép).
- **Thuật ngữ game Arc 2:** Bảo toàn thống nhất *Quân Hành*, máy chủ *Phó Sơn Hà*, hệ phái *Vận Khanh*, *dân mê ngoại trang*, *đoàn ghép ngẫu nhiên*, *đi phó bản*, *đồ ung nhọt*, *bài bóc phốt*, *trâm cài tóc trang trí*, *giá sàn*, *đấu giá*.
