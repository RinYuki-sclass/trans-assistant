# PLAN: Chết Giả Xong Lại Quay Về (死遁后回来了)

## 1. Tổng Quan
- **Tên truyện:** Chết Giả Xong Lại Quay Về (`死遁后回来了`)
- **Tác giả:** Thiếu Nữ Xuân Tiêu (`少女春宵`)
- **Nguồn gốc:** JJWXC `novelid=6360285` (tổng 73 chương hoàn, ~387,000 chữ)
- **Tình trạng raw hiện có:** **20 chương miễn phí (`ch_001`–`ch_020`)**, trung bình ~3,380 chữ / ~113 đoạn văn mỗi chương (~67,500 chữ tổng cộng).
- **Phần còn thiếu:** `ch_021`–`ch_073` (53 chương khóa VIP trên JJWXC — cần nguồn bổ sung hoặc tài khoản chính chủ khi dịch tới).

---

## 2. Phân Chia Arc & Mốc Xưng Hô (Phần Free `ch_001`–`ch_020`)

| Giai đoạn | Chương | Nội dung chính | Xưng hô Công ↔ Thụ |
|---|---|---|---|
| **Mở màn Thế giới 1** | `ch_001`–`ch_005` | Văn Chiêu Lâu, Tiêu Hoài làm thế thân, Kỷ Bạch nhập thân Khương Trầm, gặp lại Triệu Liên (Thái tử), xử lý hàng giả. | `tại hạ` / `thảo dân` ↔ `bản cung` / `ta` (người ngoài: `đại nhân` / `điện hạ` ↔ `ngươi`). |
| **Gần gũi & Dò xét** | `ch_006`–`ch_013` | Diễn sâu với Triệu Liên ("ta quỳ chính ta"), điều tra Khương Trầm, mặc áo đỏ, vào từ đường, gặp người cũ. | Giữ lễ nghi bề mặt cổ đại nhưng nội tâm Kỷ Bạch chủ động gọi thầm và trêu ngầm. |
| **Tiến vào Hàn Lâm & Triều chính** | `ch_014`–`ch_020` | Vào Hàn Lâm viện, biến cố Hàn Lâm, tham gia chính vụ, Triệu Liên ngầm bảo vệ, kích thích bên ngoài và hận ý dâng cao. | Khương Trầm có chức quan → **`thần`** - **`điện hạ`** khi đối đáp công vụ; theo sát mốc đổi xưng hô nếu thân mật hơn ở các chương sau. |

---

## 3. Lộ Trình Mini-Batch Đề Xuất

Chạy song song theo `novel_continuous_pipeline.md`:

- **Batch 1 (Định hình giọng văn):** `ch_001`–`ch_004` (4 chương) — model `inherit` / `pro` để chốt mượt văn phong cổ đại + giọng nội tâm tỉnh táo của Kỷ Bạch.
- **Batch 2:** `ch_005`–`ch_008` (4 chương) — song song worker (`flash`).
- **Batch 3:** `ch_009`–`ch_012` (4 chương) — song song worker (`flash`).
- **Batch 4:** `ch_013`–`ch_016` (4 chương) — song song worker (`flash`).
- **Batch 5:** `ch_017`–`ch_020` (4 chương) — song song worker (`flash`).

Sau mỗi đợt batch: chạy 1 script Python kiểm tra **khớp đoạn 1:1**, quét lỗi trợ từ đuôi tự sự (**Mục 13**), sinh `meta.json` và đồng bộ `timeline.json`, `chapters_index.json`, `TOC.md`.
