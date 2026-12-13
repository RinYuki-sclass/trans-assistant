# 🗺️ KẾ HOẠCH TRIỂN KHAI DỊCH THUẬT (PLAN)
## VÌ BẠN ĐỜI, PHẢN DIỆN NÀY CŨNG CÓ THỂ KHÔNG LÀM (《为了伴侣，这个反派也可以不当》)

> **Tác giả:** Chiếu Dạ Hỉ (照夜喜)  
> **Quy mô dự án:** 244 chương (`ch_001` – `ch_244`), đầy đủ 5 đơn nguyên và 5 phiên ngoại (đồng bộ 1:1 với JJWXC)  
> **Trạng thái:** Đã nạp 100% raw (`source.md`), sẵn sàng triển khai dịch thuật theo từng Đơn nguyên.

---

## 🎯 1. MỤC TIÊU & CHIẾN LƯỢC DỊCH

1. **Giữ Vững Sắc Thái Riêng Của Từng Anh Em Nhà Họ Vu:**
   - **Đơn nguyên 1 (Vu Yếm):** Lười biếng, điềm nhiên, hơi tưng tửng kiểu bác sĩ thích nghỉ hưu sớm.
   - **Đơn nguyên 2 (Vu Thực):** Chân chất, thật thà, ấm áp, chăm chút việc nhà.
   - **Đơn nguyên 3 (Vu Nhạc):** Tinh quái, thích xem náo nhiệt, văn phong tiên hiệp linh hoạt.
   - **Đơn nguyên 4 (Vu Mạc):** Điềm tĩnh, sắc sảo, không khí Tây huyễn – giáo hội.
   - **Đơn nguyên 5 (Vu Quang):** Chính trực, rực rỡ như mặt trời, sảng khoái.
2. **Kiến Trúc Mini-Batch Tiết Kiệm Token:**
   - Gom **3–5 chương liên tiếp / 1 Worker Subagent** (`flash` cho chương thường, `inherit` cho chương cao trào/phiên ngoại).
   - Worker chỉ đọc `RULES.md` + `source.md` và ghi `translation.md`, sau đó Main Orchestrator chạy script kiểm tra 1:1, lọc lỗi Mục 13 và đồng bộ `TOC.md`.

---

## 📅 2. LỘ TRÌNH DỊCH THEO 5 ĐƠN NGUYÊN (ARCS)

| Đơn nguyên | Phạm vi chương | Nhân vật chính | Trọng tâm văn phong & Xưng hô |
| :--- | :--- | :--- | :--- |
| **Đơn nguyên 1** | `ch_001` – `ch_053` + `ch_054` (PN) | Vu Yếm × Vật thí nghiệm | Khoa học viễn tưởng / Dị biến tương lai (`tôi` – `cậu` / `anh` – `em`). |
| **Đơn nguyên 2** | `ch_055` – `ch_105` + `ch_106` (PN) | Vu Thực × Phong Tuyết Hương | Dị năng / Hộ công gia tộc (`tôi` – `cậu` / `anh` – `em`). |
| **Đơn nguyên 3** | `ch_107` – `ch_148` + `ch_149` (PN) | Vu Nhạc × Mạc Tồn Tri | Tiên hiệp cổ trang (`ta`/`đệ` – `huynh`/`sư huynh`). |
| **Đơn nguyên 4** | `ch_150` – `ch_192` + `ch_193` (PN) | Vu Mạc × Phách Lộ Đặc | Tây huyễn / Giáo hội (`tôi` – `ngài`/`anh`). |
| **Đơn nguyên 5** | `ch_194` – `ch_243` + `ch_244` (PN) | Vu Quang × Vu Âm | Dị biến / Chính đạo (`anh` – `em`). |

---

## 🔍 3. QUY TRÌNH KIỂM SOÁT CHẤT LƯỢNG (QC CHECKLIST)

1. `[ ]` **1:1 Paragraph Alignment:** Số đoạn `translation.md` = Số đoạn `source.md`.
2. `[ ]` **Pronoun Consistency:** Không nhảy xưng hô giữa các chương trong cùng đơn nguyên; cập nhật tên thật các phản diện của Đơn nguyên 1 & 2 vào `memory/characters.json` khi dịch tới.
3. `[ ]` **Anti-Modal Tail Spam (Mục 13):** Quét và loại bỏ đuôi `... mà thôi.`, `... mất rồi.`, `... rồi.` dư thừa trong văn tự sự.
4. `[ ]` **Formatting & Sync:** Chuẩn `\n\n`, ngoặc kép `“...”`, sinh `meta.json` và cập nhật `TOC.md` sau mỗi batch.
