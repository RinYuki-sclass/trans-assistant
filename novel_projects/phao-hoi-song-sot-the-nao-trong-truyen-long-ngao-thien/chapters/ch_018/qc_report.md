# Báo Cáo Kiểm Tra Chất Lượng (QC Report) — `ch_018`

**Chương:** Chương 18: Hôn mê (`ch_018`)  
**Trạng thái:** ✅ **ĐẠT CHUẨN (QC APPROVED)**

---

## 1. Kiểm Tra Tự Động Bằng Python
- **Đối khớp số đoạn không rỗng (1:1 Paragraph Alignment):**
  - `source.md`: **82** đoạn
  - `translation.md`: **82** đoạn
  - Kết quả: **Khớp 100% (82/82)**.
- **Khoảng cách đoạn (`\n\n`):** Không có dòng dính nhau (`SINGLE_NEWLINE_ADJ: False`), không có dòng trống dư thừa (`TRIPLE_NEWLINE: False`).
- **Dấu ngoặc lời thoại:** Không tồn tại ngoặc thẳng ASCII (`STRAIGHT_QUOTES: False`); 28 cặp ngoặc kép cong `“...”` cân đối 100% (`OPEN_Q: 28`, `CLOSE_Q: 28`).
- **Tồn dư ký tự Hán tự:** Không còn ký tự Trung Quốc (`CJK_LEFT: []`).

## 2. Kiểm Tra Đại Từ, Xưng Hô & Văn Phong
- **Đại từ ngôi 3 nhất quán:**
  - Từ Nhứ Ảnh (`anh`), Phó Ngôn Triệt (`hắn`), Hệ thống 001 (`nó` / `hệ thống`), Tiểu Trang (`cậu ta`), Hứa Hữu (`anh ta`), Lý Phàm (`người nọ` / `anh ta`).
- **Xưng hô đối thoại "Đơn Tôn – Đơn Nghĩa":**
  - Từ Nhứ Ảnh – Phó Ngôn Triệt: giữ cố định `anh` – `em` xuyên suốt màn cãi vã căng thẳng ở tòa nhà bỏ hoang.
  - Từ Nhứ Ảnh – Tiểu Trang: `tôi` – `anh Từ` / `em`.
  - Hai anh em – Kẻ ở đầu dây bên kia: `bọn tôi` – `các người`; kẻ bắt cóc gọi `Từ thiếu`, `Phó tổng` / `ngài`, `hai vị`.
  - Không có `mày`/`tao` lẫn vào trần thuật ngôi 3 (`MAY_TAO_IN_NARRATION: []`).
- **Kiểm tra đuôi cảm thán thừa trong văn tự sự:** Đã rà soát toàn văn bằng Python và thủ công — không có đuôi thừa (`mà thôi`, `rồi.`, `thôi.`, `mất rồi`, `mất.`) ở cuối câu trần thuật tự sự.
- **Chất lượng dịch thuật:** Đầy đủ ý, giữ đúng nhịp căng thẳng của cảnh bắt cóc nhảy lầu lẫn nét hài hước tự nhiên ở đoạn phân tích của Hệ thống 001 và suy nghĩ của Từ Nhứ Ảnh.
