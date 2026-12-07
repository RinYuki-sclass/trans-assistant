# KẾ HOẠCH DỊCH THUẬT (TRANSLATION PLAN)
**Dự án:** Pháo Hôi Sống Sót Thế Nào Trong Truyện Long Ngạo Thiên (*《炮灰要如何在龙傲天文里苟活》*)  
**Tác giả:** Sơn Yêu Vân Khứ (山邀云去)  
**Quy mô:** 86 chương (3 Thế giới — Đơn nguyên văn, Chủ công)  
**Thư mục:** `novel_projects/phao-hoi-song-sot-the-nao-trong-truyen-long-ngao-thien`

---

## 1. Cấu Trúc Arc / Thế Giới
| Arc | Phạm vi chương | Bối cảnh & Cặp đôi | Số chương | Trạng thái |
| :--- | :--- | :--- | :---: | :--- |
| **Arc 1** | `ch_001` → `ch_027` | **Thế giới 1 (Hiện đại - Thương giới):** Anh trai pháo hôi Từ Nhứ Ảnh (Công) × Em trai Long Ngạo Thiên Phó Ngôn Triệt (Thụ) | 27 | Chưa dịch |
| **Arc 2** | `ch_028` → `ch_055` | **Thế giới 2 (Võng du):** Mỹ công tự luyến mê nhan sắc × Anh chàng ngầu ít nói thụ (+ `ch_055` ghi chú ngoại truyện) | 28 | Chưa dịch |
| **Arc 3** | `ch_056` → `ch_086` | **Thế giới 3 (Hướng đạo / Lính gác):** Dẫn đường thánh phụ dịu dàng chán đời công × Đại lính gác phóng khoáng thụ | 31 | Chưa dịch |

---

## 2. Lộ Trình Dịch Theo Batch
1. **Batch 1 (`ch_001` – `ch_010`):** Pre-scan toàn bộ nhân vật Arc 1 (Từ Nhứ Ảnh, Phó Ngôn Triệt, Hệ thống 001, Quan Đại, trợ lý Hứa...), chốt bảng thuật ngữ thương giới & dịch 10 chương đầu.
2. **Batch 2 (`ch_011` – `ch_027`):** Hoàn tất Arc 1, QC đồng bộ xưng hô anh–em, cập nhật `memory/` và đóng gói Arc 1.
3. **Batch 3 (`ch_028` – `ch_041`):** Pre-scan `ch_028` chốt tên nhân vật, ID game & xưng hô Arc 2; dịch nửa đầu Arc 2.
4. **Batch 4 (`ch_042` – `ch_055`):** Hoàn tất Arc 2, QC và cập nhật `memory/`.
5. **Batch 5 (`ch_056` – `ch_070`):** Pre-scan `ch_056` chốt thuật ngữ Lính gác / Hướng đạo & nhân vật Arc 3; dịch nửa đầu Arc 3.
6. **Batch 6 (`ch_071` – `ch_086`):** Hoàn tất Arc 3 đến chương kết chính văn (`ch_086`), tổng kiểm tra `TOC.md` và xuất EPUB.

---

## 3. Quy Trình Chuẩn Cho Mỗi Batch
1. **Pre-scan (`novel-prescan-extractor`):** Đọc `source.md` chương mở đầu batch/arc, trích xuất nhân vật mới và cặp xưng hô vào `memory/`.
2. **Dịch 1:1 (`novel-chunk-translator`):** Dịch trực tiếp (không dùng Google API Key), khớp đúng 1:1 số đoạn với `source.md`, giữ khoảng cách `\n\n`.
3. **QC Audit (`novel-qc-auditor`):** Kiểm tra trôi đại từ, ngôi trần thuật vs lời thoại, lỗi đệm đuôi cảm thán thừa.
4. **Cập nhật Memory & TOC (`novel-lorekeeper`):** Cập nhật `characters.json`, `glossary.json`, `relationships.json`, `timeline.json` và `TOC.md` (giữ nguyên `is_completed: false`).
