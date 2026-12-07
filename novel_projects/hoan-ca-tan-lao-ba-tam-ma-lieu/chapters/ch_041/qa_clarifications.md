# BẢNG LÀM RÕ QA — CHƯƠNG 41

## 1. Nhân vật & Thực thể mới
| Tên gốc | Hán Việt / Dịch | Ngôi 3 trần thuật | Xưng hô đối thoại | Ghi chú |
| :--- | :--- | :--- | :--- | :--- |
| *(Không có nhân vật mới)* | — | — | — | Các nhân vật xuất hiện: Cố Tích (`anh`), Ngôn Tòng Du (`cậu`), Lộ Trì (`cậu nhóc`/`thằng bé`), dì Vưu / Vưu Lan Thục (`bà`), Trình Chước (`hắn`), Lâm Thanh Nhiên (`cậu ta`). |
| `A大` | Đại học A | — | — | Trường đại học ngoài tỉnh được Cố Tích nhắc tới khi nói chuyện với Lộ Trì. |
| `荣大` / `荣城大学` | Vinh Đại / Đại học Vinh Thành | — | — | Trường đại học tại Vinh Thành. |

## 2. Lưu ý kỹ thuật & Xưng hô
- **Xưng hô đối thoại khóa cứng:**
  - Cố Tích ↔ Ngôn Tòng Du: `tôi` – `cậu` (Cố Tích gọi `Tiểu Ngôn` / `cậu`).
  - Cố Tích ↔ Lộ Trì: `anh` – `em`.
- **Lỗi raw anti-crawl tại dòng 103–107:** Chuỗi `言从\n\n喃颩\n\n‌逾` bị chèn ký tự rác `喃颩` giữa tên `言从逾`. Đã loại bỏ ký tự rác và chia mượt phần câu thành 3 đoạn tương ứng để giữ chuẩn 1:1 (111 đoạn).
