# QC Report — Chương 13: Sao cứ nhất thiết phải là tình yêu?

## 1. Kiểm tra định dạng & Đối chiếu 1:1 (Python Check)
- **Số đoạn không rỗng `source.md`:** `85`
- **Số đoạn không rỗng `translation.md`:** `85`
- **Tỷ lệ khớp 1:1:** `100%` (`True`)
- **Khoảng cách đoạn `\n\n`:** `85` khối chuẩn, không có lỗi dính dòng (`single-newline leaks: False`).
- **Dấu ngoặc lời thoại:** `0` dấu ngoặc thẳng (`"`); toàn bộ lời thoại sử dụng ngoặc kép cong `“...”`.

## 2. Kiểm tra đại từ & Xưng hô
- **Từ Nhứ Ảnh:** Ngôi 3 trần thuật dùng nhất quán `anh`; đối thoại với Phó Ngôn Triệt dùng `anh` — `em`; đối thoại với Hứa Hữu dùng `tôi` — `cậu` (khớp với `ch_006`, `ch_007`, `ch_009`); đối thoại với Quan Đại dùng `tôi` — `anh` / `Quan thiếu gia`.
- **Phó Ngôn Triệt:** Ngôi 3 trần thuật dùng nhất quán `hắn`; đối thoại với Từ Nhứ Ảnh dùng `anh`.
- **Hứa Hữu (Trợ lý Hứa):** Ngôi 3 trần thuật dùng nhất quán `anh ta`.
- **Quan Đại:** Ngôi 3 trần thuật dùng nhất quán `gã`; trong cảnh cầu xin sử dụng `tôi` — `Từ thiếu` / `ngài`, sau đó chuyển sang gọi thẳng `Từ Nhứ Ảnh` (`tôi` — `cậu`) khi tuyệt vọng.
- **Lỗi đá ngôi (`mày`/`tao` trong trần thuật):** `0` lỗi (`mày` chỉ xuất hiện trong từ ghép `mày mò`).

## 3. Kiểm tra văn phong & Cấm đuôi cảm thán thừa
- **Đuôi cảm thán thừa trong tự sự (`mà thôi`, `rồi`, `thôi`, `mất rồi`, `mất`):** `0` trường hợp vi phạm ngoài ngoặc kép hội thoại.
- **Sắc thái & Nội dung:** Dịch trọn vẹn 100%, giữ nhịp điệu hài hước, tự nhiên, bao gồm cả phần `[Lời tác giả]` và đồng bộ thuật ngữ Arc 3 (`Dẫn đường hệ trị liệu`, `Lính gác`).

**Kết luận:** Đạt chuẩn QC (`qc_approved: true`).
