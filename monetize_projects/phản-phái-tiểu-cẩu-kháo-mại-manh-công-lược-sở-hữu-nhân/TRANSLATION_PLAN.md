# Translation Plan (EN) — The Villain's Puppy Conquers Everyone by Acting Cute

- **Project:** `phản-phái-tiểu-cẩu-kháo-mại-manh-công-lược-sở-hữu-nhân`
- **Raw & VN Source:** `../../novel_projects/phản-phái-tiểu-cẩu-kháo-mại-manh-công-lược-sở-hữu-nhân/chapters/` (`ch_001` – `ch_046`, đủ 46/46 `source.md` và `translation.md`)
- **Output Path:** `chapters_en/ch_001.md` – `chapters_en/ch_046.md`
- **Method:** **Song chiếu (`source.md` + `translation.md`)**

---

## 1. Quy trình dịch Song chiếu (áp dụng cho mọi chương)
1. **Đọc song song:**
   - `source.md` (CN): Làm chuẩn gốc về ngữ nghĩa, cấu trúc đoạn **1:1**, số lượng đoạn văn, tên riêng Pinyin.
   - `translation.md` (VN): Làm bản tham chiếu ngữ cảnh, người nói (speaker attribution), nhịp hài, meme/slang và quan hệ nhân vật.
2. **Biên dịch EN & Khóa Glossary:**
   - Tuân thủ tuyệt đối [glossary_en.json](./glossary_en.json) (`Ruan Yuanbai`, `Xi Ningyu`, `Xi Yanting`, `Chen Yu`, `Old-School Character Reform System`, v.v.).
   - Định dạng: Ngăn cách các đoạn bằng đúng `\n\n`, lời thoại dùng `"..."`.
3. **Hậu kiểm (De-AI & Consistency):**
   - Áp dụng `novel-deai-humanizer`: Không lạm dụng em-dash (`—`), loại bỏ từ sáo rỗng AI, giữ giọng văn mạng tiếng Anh tự nhiên, hài hước.
   - Áp dụng `novel-consistency-guardian`: Kiểm tra tên nhân vật, thuật ngữ, tính nhất quán giữa bản dịch và `glossary_en.json`.

---

## 2. Lộ trình 4 Đợt

### Đợt 1 — Test mẫu & Khóa Glossary (`ch_001` $\rightarrow$ `ch_005`, 5 chương)
- Dịch song chiếu 5 chương đầu tiên (đủ gói nộp test Foxaholic Discord).
- Trích xuất toàn bộ tên nhân vật/thuật ngữ mới phát sinh ở 5 chương đầu để bổ sung vào `glossary_en.json`.
- Chạy `novel-consistency-guardian` + `novel-deai-humanizer` để chốt chuẩn giọng văn.

### Đợt 2 — Cụm mở đầu miễn phí (`ch_006` $\rightarrow$ `ch_015`, 10 chương)
- Dịch song chiếu song song theo từng cụm nhỏ (`ch_006–ch_010`, `ch_011–ch_015`).
- Hoàn thiện đủ 10 chương free mở đầu + 5 chương gối đầu.
- Cập nhật bổ sung `glossary_en.json` nếu có nhân vật mới.

### Đợt 3 — Cao trào cày điểm & hòa giải (`ch_016` $\rightarrow$ `ch_030`, 15 chương)
- Dịch song chiếu theo lô (3 cụm × 5 chương), kiểm tra chéo nhất quán xưng hô giữa cún con, hệ thống và dàn nhân vật nguyên tác.

### Đợt 4 — Hóa hình & Kết thúc (`ch_031` $\rightarrow$ `ch_046`, 16 chương)
- Dịch song chiếu giai đoạn Ruan Yuanbai hóa hình thành người đến hết `ch_046` (chuyển tông đối thoại Công–Thụ mượt mà).
- Tổng duyệt `novel-consistency-guardian` + `novel-deai-humanizer` cho toàn bộ 46 chương.
- Cập nhật tiến độ hoàn thành vào [config.json](./config.json).
