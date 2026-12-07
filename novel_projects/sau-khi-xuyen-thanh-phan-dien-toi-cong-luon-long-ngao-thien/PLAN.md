# KẾ HOẠCH DỊCH THUẬT (TRANSLATION PLAN)
**Dự án:** Sau Khi Xuyên Thành Phản Diện Tôi Công Luôn Long Ngạo Thiên [Xuyên Nhanh] (*《我穿反派后攻了龙傲天！[快穿]》*)  
**Tác giả:** Ngã Hòa Độc Giả Bỉ Mệnh Trường (我和读者比命长)  
**Quy mô:** 250 chương (`ch_001` – `ch_226` Chính văn qua 7 Thế giới, `ch_227` – `ch_250` Ngoại truyện)  
**Thư mục:** `novel_projects/sau-khi-xuyen-thanh-phan-dien-toi-cong-luon-long-ngao-thien`

---

## 1. Danh Sách Các Arc / Thế Giới Chi Tiết
| Arc | Phạm vi chương | Tên Arc & Thiết lập cụ thể | Số chương | Trạng thái |
| :--- | :--- | :--- | :---: | :--- |
| **Arc 1 (TG1)** | `ch_001` → `ch_030` | **Hiện Đại Thương Giới:** Tổng tài phản diện × Nam chính Long Ngạo Thiên (phá đám vị hôn thê Tống Ngọc Xu, bẻ cong Tạ Quân) | 30 | Chưa dịch |
| **Arc 2 (TG2)** | `ch_031` → `ch_051` | **Cổ Đại Cung Đình (1):** Quyền thần / Thái giám × Hoàng đế Long Ngạo Thiên (canh không cho nạp hậu cung; `ch_051` ngoại truyện nhỏ) | 21 | Chưa dịch |
| **Arc 3 (TG3)** | `ch_052` → `ch_082` | **Hiện Đại Showbiz:** Kim chủ phản diện × Diễn viên Long Ngạo Thiên (cứu rỗi tuổi thơ thiếu thốn tình thương) | 31 | Chưa dịch |
| **Arc 4 (TG4)** | `ch_083` → `ch_115` | **Cổ Đại Điền Văn – Triều Chính:** Nhân vật phản diện × Thái tử Long Ngạo Thiên (triều đình & làm ruộng) | 33 | Chưa dịch |
| **Arc 5 (TG5)** | `ch_116` → `ch_143` | **Tu Chân Tiên Hiệp:** Sư tôn Nguyên Anh phản diện × Đồ đệ Long Ngạo Thiên (200 năm tu luyện đến lúc phi thăng) | 28 | Chưa dịch |
| **Arc 6 (TG6)** | `ch_144` → `ch_185` | **Vườn Trường – Mạt Thế Trọng Sinh:** Đại ca học đường × Học bá Long Ngạo Thiên (dị năng, linh tuyền, trường sinh 120 tuổi) | 42 | Chưa dịch |
| **Arc 7 (TG7)** | `ch_186` → `ch_226` | **Cổ Đại Cung Đình (2):** Hoàng đế “hôn quân” × Tiểu thái giám giả dạng Long Ngạo Thiên (hậu cung độc sủng, kết chính văn) | 41 | Chưa dịch |
| **Ngoại truyện** | `ch_227` → `ch_250` | **Tinh Tế – Quân Bộ & Học Đường:** Nguyên soái đế quốc × Chủ Thần giấu mặt (vạch trần thân phận thật của Tạ Quân, Trùng tộc, học viện) | 24 | Chưa dịch |

---

## 2. Lộ Trình Triển Khai Theo Mini-Batch (3–5 chương / Subagent)
- **Đợt 1 — Arc 1 (Hiện Đại Thương Giới, `ch_001` → `ch_030`):** Chia 6 mini-batch (`5` chương/subagent), khóa xưng hô `Giang Tuân (anh) ↔ Tạ Quân (hắn) ↔ Tiểu Ái (nó)`.
- **Đợt 2 — Arc 2 (Cổ Đại Cung Đình 1, `ch_031` → `ch_051`):** Chia 4–5 mini-batch, khóa xưng hô cung đình (`trẫm`, `bệ hạ`, `ta – ngươi`).
- **Đợt 3 — Arc 3 (Hiện Đại Showbiz, `ch_052` → `ch_082`):** Chia 6 mini-batch, khóa thuật ngữ giới giải trí.
- **Đợt 4 — Arc 4 (Cổ Đại Điền Văn – Triều Chính, `ch_083` → `ch_115`):** Chia 7 mini-batch.
- **Đợt 5 — Arc 5 (Tu Chân Tiên Hiệp, `ch_116` → `ch_143`):** Chia 6 mini-batch, khóa cảnh giới tu tiên (*Luyện Khí, Trúc Cơ, Kim Đan, Nguyên Anh, Phi Thăng*) và xưng hô `sư tôn – đồ nhi`.
- **Đợt 6 — Arc 6 (Vườn Trường – Mạt Thế, `ch_144` → `ch_185`):** Chia 8–9 mini-batch, khóa thuật ngữ dị năng, tang thi, linh tuyền.
- **Đợt 7 — Arc 7 (Cổ Đại Cung Đình 2, `ch_186` → `ch_226`):** Chia 8 mini-batch, khóa xưng hô Hoàng đế – Thái giám/Phi tần.
- **Đợt 8 — Ngoại truyện (Tinh Tế, `ch_227` → `ch_250`):** Chia 5 mini-batch, khóa thuật ngữ tinh tế (*Tinh Não, Trùng Tộc, Nguyên Soái, Chủ Thần*).

---

## 3. Quy Trình Chuẩn Cho Mỗi Đợt
1. **Pre-scan nhanh đầu Arc:** Đọc chương đầu mỗi Arc để khóa tên nhân vật phụ và cặp xưng hô vào `RULES.md` / `memory/`.
2. **Dịch Mini-Batch Song Song:** Mỗi Worker đọc `RULES.md` 1 lần, đọc `source.md` (Phồn thể) và ghi thẳng `translation.md` khớp 1:1 số đoạn và `\n\n`.
3. **Batch QC tập trung tại Orchestrator:** Chạy 1 script Python duy nhất kiểm tra 1:1 toàn đợt, sinh `meta.json` (`qc_approved: true`), đồng bộ `TOC.md` (giữ `is_completed: false`).
