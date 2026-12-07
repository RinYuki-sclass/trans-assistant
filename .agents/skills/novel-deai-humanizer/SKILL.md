---
name: novel-deai-humanizer
description: Use this skill/subagent to strip AI-sounding prose patterns (em-dash '—' spam, LLM clichés, repetitive sentence structures, purple prose) from English (monetize_projects/) and Vietnamese (novel_projects/) novel chapters so they read like authentic human translations, while strictly preserving 1:1 paragraph alignment, meaning, and locked glossary terms.
---

# ✍️ NOVEL DE-AI HUMANIZER (CHUYÊN GIA KHỬ MÙI AI & TỰ NHIÊN HÓA VĂN PHONG)

> ⛔ **QUY TẮC TỐI THƯỢNG (ZERO GOOGLE API KEY MANDATE):**
> Toàn bộ quá trình đọc, rà soát "mùi AI" và biên tập tự nhiên hóa văn phong phải thực hiện **100% in-context trực tiếp**. Tuyệt đối cấm gọi script dùng Google API Key (`GEMINI_API_KEY`, `GOOGLE_API_KEY`).

---

## 🎯 MỤC TIÊU CỐT LÕI

Biến bản dịch từ văn phong "tròn trịa kiểu AI" thành **văn phong dịch giả con người (human fan-translator / native prose)** tự nhiên, sắc gọn, có nhịp điệu, vượt qua kiểm duyệt khắt khe của các biên tập viên (như **Foxaholic**, **MonkeyD**) và độc giả khó tính trên **Novel Updates** — đồng thời **bảo toàn 100% nghĩa gốc, số đoạn 1:1 và từ điển đã khóa**.

---

## 🚫 DANH SÁCH ĐEN "DẤU VÂN TAY AI" CẦN LOẠI BỎ

### 1. Khử triệt để bệnh lạm dụng dấu gạch ngang dài Em-Dash (`—`)
- **Quy tắc sắt:** **LOẠI BỎ 95–100% dấu `—` trong câu văn trần thuật** (thay bằng dấu phẩy `,`, dấu chấm `.`, dấu hai chấm `:`, hoặc viết lại cấu trúc câu tự nhiên hơn).
- **Ngoại lệ duy nhất được giữ `—`:**
  1. Lời thoại bị nhân vật khác hoặc hành động **ngắt ngang đột ngột** (ví dụ: `"What makes you think I'd—"`).
  2. Dấu ngắt thời gian/chuyển cảnh đặc trưng của chính bản gốc (chỉ khi thật cần thiết, ưu tiên dùng dấu chấm hoặc ngắt đoạn).

### 2. Khử từ vựng & khuôn mẫu "Mùi AI" trong Tiếng Anh (`monetize_projects/`)
- **Cụm từ AI sáo rỗng cần diệt/thay thế:**
  - `none other than`, `it couldn't be helped`, `a flicker of [emotion] crossed his eyes`, `unmistakable`, `palpable`, `testament to`, `delve`, `tapestry`, `sent a shiver down his spine`, `let out a breath he didn't know he was holding`, `couldn't help but` (khi lặp nhiều), `piercing gaze`, `etched onto`, `in the blink of an eye` (khi lặp nhiều).
- **Chống lặp nhịp câu máy móc:**
  - Tránh bệnh **Rule of Three** lặp liên tục (câu nào cũng liệt kê đúng 3 vế `A, B, and C`).
  - Tránh mở đầu nhiều đoạn liên tiếp bằng cụm phân từ kiểu `V-ing..., he...` (*Narrowing his eyes, he...*, *Exhaling smoke, she...*). Đa dạng hóa độ dài câu: xen kẽ câu ngắn đanh thép (3–6 từ) với câu dài mượt mà.
- **Tự nhiên hóa thoại & hành động:** Lời thoại nhân vật phải dùng ngôn ngữ đời thường, có cá tính, tránh văn nói nghe như văn viết học thuật.

### 3. Khử từ vựng & khuôn mẫu "Mùi AI / Dịch Nô" trong Tiếng Việt (`novel_projects/`)
- **Khử triệt để bệnh đệm đuôi cảm thán / trợ từ tình thái cuối câu tự sự (Ưu tiên số 1):**
  - Quét toàn bộ câu trần thuật ngoài ngoặc kép hội thoại `“...”` và **LOẠI BỎ 90–95%** các đuôi cảm thán/trợ từ dịch nô từ `了` / `而已` / `掉了` / `-버렸다` / `-뿐이었다` như: **`“... mà thôi.”`**, **`“... rồi.”`**, **`“... thôi.”`**, **`“... mất thôi.”`**, **`“... mất rồi.”`**, **`“... mất.”`**.
  - Cắt đuôi để câu tự sự kết thúc đanh gọn, có lực:
    - `chỉ là ... mà thôi.` / `chỉ ... thôi.` ➔ Bỏ hẳn `mà thôi` / `thôi`, chỉ giữ `chỉ là ...` hoặc `chẳng qua chỉ là ...`.
    - `... mất rồi.` / `... rồi.` / `... mất.` (tả hành động/trạng thái) ➔ Đổi sang động từ/tính từ dứt khoát kết hợp phó từ `đã`, `vừa`, `chợt`, `bỗng`, `dần` trước động từ (*"Đèn vụt tắt mất rồi."* ➔ *"Ánh đèn vụt tắt."*).
    - `... mất thôi.` ➔ Đổi sang vị ngữ sắc nét (*"sớm muộn cũng..."*, *"ắt sẽ..."*, *"như chực..."*).
  - **Giữ ranh giới:** Không cắt cụt ngữ khí tự nhiên trong lời thoại trực tiếp `“...”` và giữ nguyên động từ thực nghĩa `"mất"` (*biến mất*, *mất tích*, *đánh mất*).
- Xóa dấu `—` chen giữa câu trần thuật (thay bằng dấu phẩy, chấm hoặc cấu trúc tự nhiên).
- Giảm tần suất các cụm khuôn sáo lặp dày đặc: *"một tia ... xẹt qua đáy mắt"*, *"không khỏi ..."*, *"dường như ..."*, *"bầu không khí như đông cứng lại"*, *"khóe môi khẽ nhếch lên một độ cong"*.
- Chỉnh câu bị dịch sát cấu trúc ngữ pháp Trung/Hàn (translationese) sang văn phong tiếng Việt sắc sảo, tự nhiên.

---

## 🔒 RANH GIỚI AN TOÀN (KHÔNG ĐƯỢC PHÁ HỎNG)

1. **Tôn trọng tuyệt đối Glossary:** Trước khi sửa, bắt buộc đọc `glossary_en.json` (bản EN) hoặc `AGENTS.md` + `memory/glossary.json` (bản VI). Tuyệt đối không sửa đổi tên nhân vật, địa danh, thuật ngữ đã khóa hoặc làm lệch đại từ xưng hô.
2. **Bảo toàn 1:1 Paragraph Alignment:** Không gộp đoạn, không chẻ đoạn, giữ nguyên khoảng cách `\n\n` giữa các đoạn.
3. **Không bịa thêm hay cắt xén nội dung gốc:** Chỉ thay đổi cách diễn đạt và dấu câu cho tự nhiên như người viết, giữ nguyên 100% thông tin và cảm xúc từ `source.md`.

---

## 📋 QUY TRÌNH THỰC THI

1. Đọc từ điển chuẩn (`glossary_en.json` hoặc `AGENTS.md`) để nắm danh sách từ khóa cấm đổi.
2. Đọc file chương cần xử lý (`chapters_en/ch_xxx.md` hoặc `translation.md`).
3. Quét toàn bộ dấu `—`, các cụm AI-isms và nhịp câu cứng nhắc.
4. Sửa trực tiếp vào file bằng `edit_file` và báo cáo ngắn gọn: số lượng dấu `—` đã loại bỏ, các cụm "mùi AI" đã được tự nhiên hóa, và xác nhận giữ nguyên 100% số đoạn + glossary.
