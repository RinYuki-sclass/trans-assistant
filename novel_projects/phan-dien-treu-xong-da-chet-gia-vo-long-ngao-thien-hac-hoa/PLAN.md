# PLAN: Phản Diện Trêu Xong Đã Chết Giả? Vợ Long Ngạo Thiên Hắc Hóa Rồi

## 1. Tổng Quan
- **Tên truyện:** Phản Diện Trêu Xong Đã Chết Giả? Vợ Long Ngạo Thiên Hắc Hóa Rồi (`反派撩完就死遁？龙傲天老婆黑化`)
- **Tác giả:** Hoang Thực Mậu Dã (`荒实谬也`)
- **Nguồn raw:** `52shuku` (`https://www.52shuku.net/jiakong/09_b/bkfx8.html`)
- **Tổng số chương raw:** **139 chương FULL** (`ch_001`–`ch_139`, ~381,593 chữ).

---

## 2. Phân Chia Giai Đoạn & Mốc Xưng Hô (Dự Kiến)

| Giai đoạn | Chương | Nội dung chính | Xưng hô Công ↔ Thụ |
|---|---|---|---|
| **Giai đoạn 1: Thanh Hư Phong** | `ch_001`–`ch_035` | Ân Vân Thương nhận hệ thống, kéo Lâm Huyền Độ về làm đầu bếp/thị đồng, vừa làm khó vụng về vừa cày điểm phản diện & độ hảo cảm. | `ta - ngươi` / `đệ tử - đại sư huynh` |
| **Giai đoạn 2: Bí cảnh & Gắn bó** | `ch_036`–`ch_080` | Khảo hạch, bí cảnh, phát triển tình cảm và các mốc cao trào trước tử độn. | Cập nhật mốc khi tình cảm chuyển biến rõ. |
| **Giai đoạn 3: Tử độn & Hắc hóa tái ngộ** | `ch_081`–`ch_139` | Đẩy cao trào hiểu lầm/tử độn, Lâm Huyền Độ hắc hóa âm thấp bệnh kiều, tái ngộ & gương vỡ lại lành HE. | Cập nhật `relationships.json` đúng mốc từng cảnh. |

---

## 3. Lộ Trình Thực Thi Mini-Batch

Chạy theo chuẩn `novel_continuous_pipeline.md` (3–5 chương/worker, chạy song song 2–3 worker):

- **Đợt 1 (Định hình văn phong):** `ch_001`–`ch_004` (`inherit` / `pro`) — chốt mượt giọng hài kiêu ngạo của Ân Vân Thương & nét bụng đen nhẫn nhịn của Lâm Huyền Độ.
- **Các đợt tiếp theo:** Gom **4–5 chương / worker**, song song 2–3 worker (`flash` cho chương thường, `pro`/`inherit` cho các chương cao trào tử độn/tái ngộ).
- Sau mỗi đợt: chạy 1 script Python kiểm tra **khớp đoạn 1:1**, quét lỗi trợ từ đuôi tự sự (**Mục 13**), sinh `meta.json` và đồng bộ `timeline.json`, `chapters_index.json`, `TOC.md`.
