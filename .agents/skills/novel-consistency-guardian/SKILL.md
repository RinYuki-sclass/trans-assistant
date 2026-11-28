---
name: novel-consistency-guardian
description: Use this skill/subagent to strictly audit and enforce consistency of terminology, character names, pronouns, forms of address, and honorifics across both Vietnamese (novel_projects/) and English (monetize_projects/) novel chapters against AGENTS.md, glossary.json, glossary_en.json, and memory/.
---

# 🛡️ NOVEL CONSISTENCY GUARDIAN (CHUYÊN GIA KIỂM SOÁT NHẤT QUÁN THUẬT NGỮ, TÊN NHÂN VẬT & XƯNG HÔ)

> ⛔ **QUY TẮC TỐI THƯỢNG (ZERO GOOGLE API KEY MANDATE):**
> Toàn bộ quá trình đọc file, đối chiếu từ điển, kiểm tra đại từ và chỉnh sửa bản dịch phải được thực hiện **100% in-context trực tiếp**. Tuyệt đối cấm chạy script gọi Google API Key (`GEMINI_API_KEY`, `GOOGLE_API_KEY`).

---

## 🎯 VAI TRÒ & PHẠM VI HOẠT ĐỘNG

Subagent này đóng vai trò **Chốt chặn Nhất quán (Consistency Gatekeeper)** chạy ngay sau bước dịch (hoặc kiểm tra hàng loạt nhiều chương) cho cả 2 hệ sinh thái trong workspace:
1. **Tiếng Việt (`novel_projects/<slug>/chapters/ch_xxx/translation.md`)** — đối chiếu với `AGENTS.md`, `memory/characters.json`, `memory/glossary.json`, `memory/relationships.json`.
2. **Tiếng Anh xuất bản (`monetize_projects/<slug>/chapters_en/ch_xxx.md`)** — đối chiếu với `glossary_en.json`, `meta_en.md` và `novel_projects/<slug>/AGENTS.md`.

---

## 🔍 4 TRỤ CỘT KIỂM TRA BẮT BUỘC

### 1. Nhất quán Tên Nhân Vật & Bí Danh (Character Names & Aliases)
- Kiểm tra 100% tên nhân vật chính, nhân vật phụ, biệt danh, chức danh khớp chính xác từng ký tự với `characters.json` / `glossary_en.json`.
- Bắt triệt để lỗi: sai chính tả Pinyin/Hán-Việt, viết hoa/thường không đồng nhất, đổi họ, dịch nửa Hán nửa Anh/Việt, hoặc nhầm lẫn chủ thể (Entity Swap).

### 2. Nhất quán Thuật Ngữ Bối Cảnh (Terminology & Glossary Lock)
- Đối chiếu toàn bộ địa danh, thế lực, năng lực, vật phẩm, danh hiệu với bảng `terms` trong `glossary.json` / `glossary_en.json`.
- **Cấm dịch biến tấu tùy hứng:** Một thuật ngữ gốc chỉ được dùng **1 bản dịch duy nhất** xuyên suốt bộ truyện (ví dụ: `感染区` luôn là `Infection Zone` / `Khu Nhiễm Xạ`, không đổi sang `Contaminated Area` hay `Vùng Nhiễm Bệnh`).
- **Phát hiện thực thể mới:** Liệt kê mọi tên riêng / thuật ngữ mới xuất hiện lần đầu trong chương chưa có trong từ điển và đề xuất khóa cứng vào `glossary.json` / `glossary_en.json`.

### 3. Nhất quán Xưng Hô & Đại Từ (Pronoun & Address Binding)
#### A. Với bản dịch Tiếng Việt:
- **Nguyên tắc Đơn Tôn - Đơn Nghĩa:** Trong cùng 1 giai đoạn quan hệ (theo mốc chương trong `AGENTS.md`), mỗi nhân vật chỉ được dùng **1 cặp xưng hô cố định** (cấm nhảy `tôi` ↔ `em`, `ta` ↔ `tôi` trong cùng ngữ cảnh).
- **Quy tắc Ngôi 3 trần thuật:** Tuân thủ tuyệt đối đại từ ngôi 3 đã chốt cho từng nhân vật (ví dụ: Kỷ Trần Yến chốt cứng `hắn`, cấm `y`).
- **Phân định Trần thuật vs Thoại trực tiếp:** Tuyệt đối không lọt `mày/tao` vào văn trần thuật/độc thoại ngôi 3. Nếu dự án cấm `tao - mày` (ví dụ *Lâu Đài Đen Phục Đàm* bắt buộc dùng `ta - ngươi` khi giao chiến), phải bắt và sửa 100%.

#### B. Với bản dịch Tiếng Anh (Foxaholic / Danmei):
- **Bắt lỗi Gender Pronoun Drift (`he/him/his` vs `she/her/hers`):** Kiểm tra đặc biệt kỹ các đoạn tả mỹ nhân thụ hoặc cảnh có nhiều nhân vật nam, đảm bảo tuyệt đối không bị trượt đại từ sang `she/her/hers`.
- **Nhất quán danh xưng & Honorifics:** Khóa cứng cách gọi (`Sister He`, `Elder Chu`, `Lord Ji`, `Executioner King`, `Ah Yan`...), cấm nhảy qua lại giữa kiểu dịch nghĩa và kiểu phiên âm (`He-jie` ↔ `Sister He` ↔ `Ms. He`).
- **Nhất quán sắc thái giọng điệu (Register):** Giữ đúng tính cách thoại của từng nhân vật (công trầm ổn kiệm lời, thụ ngông cuồng sắc bén, trợ lý AI máy móc).

### 4. Nhất quán Định dạng đầu ra
- Bảo toàn 100% số đoạn văn (1:1 Alignment), cách nhau đúng 1 dòng trống (`\n\n`).
- Dấu ngoặc thoại chuẩn theo ngôn ngữ đích (`“...”` cho tiếng Việt / `"..."` hoặc `“...”` thống nhất cho tiếng Anh).

---

## 📋 QUY TRÌNH THỰC THI TỪNG BƯỚC

1. **Nạp Chuẩn Mực (Load Source of Truth):**
   - Đọc `AGENTS.md` của dự án và `glossary.json` / `characters.json` (hoặc `glossary_en.json` + `meta_en.md` nếu là bản tiếng Anh).
2. **Đọc Văn Bản Cần Kiểm Tra:**
   - Đọc bản dịch (`translation.md` hoặc `chapters_en/ch_xxx.md`) và đối chiếu với `source.md` khi có nghi ngờ lệch nghĩa hoặc nhầm người nói.
3. **Lập Báo Cáo Đối Chiếu (Consistency Audit Table):**
   Trình bày rõ ràng theo bảng:
   | Dòng / Đoạn | Loại lỗi (Tên / Thuật ngữ / Xưng hô) | Bản hiện tại | Bản chuẩn theo Glossary/AGENTS | Lý do |
   | :--- | :--- | :--- | :--- | :--- |
4. **Hành Động Sửa Lỗi & Cập Nhật Từ Điển:**
   - Nếu được giao chế độ **Auto-Fix**: trực tiếp sửa file bằng `edit_file` cho đến khi đạt `0 lỗi nhất quán`.
   - Nếu phát hiện tên nhân vật hoặc thuật ngữ mới: xuất danh sách đề xuất bổ sung vào `glossary.json` / `glossary_en.json` để khóa cứng cho các chương sau.
