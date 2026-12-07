# QC Report — Chương 33 (`ch_033`)

- **Trạng thái:** **PASSED (`qc_approved: true`)**
- **Dự án:** Pháo Hôi Sống Sót Thế Nào Trong Truyện Long Ngạo Thiên (Arc 2 — Võng du)

## 1. Kiểm tra định dạng & đối chiếu 1:1 (Python Verification)
- **Số đoạn không rỗng `source.md`:** `88`
- **Số đoạn không rỗng `translation.md`:** `88`
- **Khớp tỷ lệ 1:1:** **100% (`True`)**, toàn bộ các đoạn phân cách chuẩn bằng `\n\n`.
- **Định dạng kênh chat & dấu câu:** Chuẩn `[Bang hội] 【...】:` và `[Chat riêng] 【...】:` đồng bộ với `ch_029`–`ch_032`; các câu hỏi kết thúc chuẩn bằng dấu `?`.

## 2. Kiểm tra đại từ & quy chuẩn văn phong
- **Trần thuật ngôi 3:** Lê Diểu / Sơ Quang = `anh`; Giang Túc Ngung / Hủ Ngọc = `hắn`. Không phát hiện nhầm ngôi hoặc đảo ngôi.
- **Đối thoại cặp hiệp lữ (Sơ Quang ↔ Hủ Ngọc):** Cố định `tôi - cậu`.
- **Lẫn `tao / mày` trong văn tự sự:** `0` lỗi (`Tao/May hits: 0`).
- **Đuôi cảm thán thừa cuối câu tự sự (`mà thôi`, `rồi`, `thôi`, `mất rồi`, `mất`):** `0` lỗi (`Tail spam hits: 0`).
- **Thuật ngữ Arc 2:** Giữ nhất quán *Quân Hành*, máy chủ Phó Sơn Hà, hiệp lữ, hệ phái Vận Khanh / Mặc Khách / Cung Thủ, bang hội `[Cả Bang Lười Biếng]`.
