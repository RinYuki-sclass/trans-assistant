# 📜 ENGLISH TRANSLATION RULES — *I Thought I Regressed!* (`toi-tuong-minh-da-hoi-quy`)

> **Mục tiêu:** Quy chuẩn hóa văn phong, đại từ, thuật ngữ Tây phương huyễn huyễn, xử lý nguồn đa ngôn ngữ (VI / KR / EN thô) và quy trình QC cho bản dịch tiếng Anh xuất bản trên **Foxaholic + Ko-fi** (Novel Updates).
> Tuân thủ tuyệt đối **[monetize_projects/AGENTS.md](file:///d:/Nhung/RIDI/trans-assistant/monetize_projects/AGENTS.md)** (Zero Google API Key Mandate — 100% in-context translation + `novel-deai-humanizer` + `novel-consistency-guardian`).

---

## 1. 🔒 TỪ ĐIỂN & TÊN NHÂN VẬT KHÓA CỨNG (LOCKED GLOSSARY)

Nguồn chân lý duy nhất cho tên riêng và thuật ngữ là **[glossary_en.json](file:///d:/Nhung/RIDI/trans-assistant/monetize_projects/toi-tuong-minh-da-hoi-quy/glossary_en.json)**. Tuyệt đối không tự ý đổi cách viết:

| Raw (KR) | English (Locked) | CẤM dùng | Vai trò / Ghi chú |
| :--- | :--- | :--- | :--- |
| `리암 카터` | **Liam Carter** | `Riam` | Công chính (20t) — Pháp sư Ma Tháp tóc đen mắt xanh, xuyên thư, hồi quy 42 lần. |
| `케이든 아미르` | **Kayden Amir** | `Cayden`, `Caden`, `Kaiden` | Thụ chính (32t) — Đại Công tước tóc vàng mắt đỏ, điềm tĩnh, cưng chiều Liam. |
| `라비 플레어` | **Ravi Flair** | `Rabi`, `Labi` | Thụ chính nguyên tác (26t) — Điều tra viên chính trực. |
| `빅터 밀쉘` | **Victor Michel** | — | Quý tộc gửi thư xanh hẹn gặp Liam (Ch. 6). |
| `아비가일 공주` | **Princess Abigail** | — | Công chúa đế quốc (Ch. 6). |
| `스투라티아 평야` | **Sturatia Plains** | — | Vùng đồng bằng trung lập (Ch. 7–8). |
| `트리뷸라` | **Tribula** | — | Tổ chức tội phạm mà Kayden truy quét. |
| `마탑` | **Magic Tower** | — | Tháp Ma Pháp. |

---

## 2. 🎭 VĂN PHONG & SẮC THÁI (TONE, VOICE & REGISTER)

Bộ truyện là **Western Fantasy BL Romantic Comedy** (hài hước, duyên dáng, có yếu tố hồi quy & quý tộc ma pháp):

1. **Giọng kể ngôi 1 của Liam (Comedic & Expressive First-Person POV):**
   - Dùng giọng văn **lively, witty, slightly chaotic, conversational English** (dùng contractions tự nhiên như *I'm, wasn't, didn't, what on earth*).
   - Khi Liam hoảng loạn hoặc tự thoại (các đoạn trong dấu nháy đơn `'...'` ở bản gốc), chuyển thành *italics* hoặc internal thought tự nhiên trong tiếng Anh, giữ nhịp hài hước sắc bén.
   - **Xử lý kính ngữ Hàn (`공작님` / `-님`):** KHÔNG giữ `-nim` kiểu `Duke-nim` trong bản tiếng Anh! Chuyển tự nhiên sang **`Your Grace`** hoặc **`Duke` / `Duke Amir`** (trong lúc hoảng loạn đầu Ch. 1 có thể là `"Y-Your Grace?!"` hoặc `"D-Duke?!"`).
2. **Thoại của Kayden (Dialogue Register):**
   - **Kayden Amir:** Trầm ổn, uy nghi, hơi trêu chọc và đầy tính chiếm hữu dịu dàng (*composed, regal, teasingly indulgent*). Xưng hô tự nhiên với Liam là `you` / `Liam` (và khi thân mật có thể dùng `dear`, `little troublemaker`, hoặc gọi thẳng tên đầy cưng chiều, **không** dùng kiểu cổ trang cứng nhắc như `thee/thou`).
3. **Xử lý nguồn đặc biệt của bộ này:**
   - **Ch. 1 & Ch. 2 (`source.md` đang là tiếng Việt):** Dịch từ bản VI đối chiếu chặt với ngữ cảnh Hàn/quý tộc phương Tây; giữ chính xác số đoạn (`254` và `294` đoạn).
   - **Ch. 3, 4, 6, 7, 8 (`source.md` là raw tiếng Hàn):** Dịch trực tiếp in-context từ KR sang EN, chuẩn hóa đại từ và tên phương Tây.
   - **Ch. 5 (`source.md` đã là tiếng Anh thô — 488 đoạn):** Không dịch lại từ đầu nếu đã bám sát cốt truyện; tiến hành **biên tập nâng cấp văn phong**, chạy **`novel-deai-humanizer`** (gỡ sạch `—` trần thuật, sửa câu dịch cứng) và **`novel-consistency-guardian`** (đồng bộ tên nhân vật, thuật ngữ, số đoạn 1:1).

---

## 3. 🚫 QUY TẮC CHỐNG LỖI ĐẠI TỪ, DẤU CÂU & DE-AI

1. **Zero Gender Pronoun Drift:**
   - Liam, Kayden, Ravi đều là nam (**he / him / his**). Tuyệt đối không để trượt sang `she / her`.
2. **Zero Narrative Em-Dashes (`—`):**
   - **Cấm tuyệt đối dấu `—` trong câu trần thuật** (thay bằng `,`, `.`, `:`, hoặc viết lại câu).
   - Chỉ giữ `—` khi lời thoại bị ngắt ngang đột ngột (ví dụ: `"Wait, Your Grace—"`).
3. **Zero AI-isms:**
   - Diệt sạch: `none other than`, `it couldn't be helped`, `a flicker of ... crossed his eyes`, `unmistakable`, `palpable`, `testament to`, `delve`, `sent a shiver down his spine`, `let out a breath he didn't know he was holding`, `couldn't help but` (lặp).
4. **Định dạng đầu ra chuẩn 1:1:**
   - Khớp **1:1 số đoạn văn** với `source.md` trong `chapters_en/ch_00x.md`.
   - Ngăn cách các đoạn bằng đúng **1 dòng trống (`\n\n`)**.
   - *(Khi xuất bản lên Foxaholic có thể tách file `ch_001.md` thành 2–3 phần `Part 1 / Part 2` theo `PLAN.md`, nhưng file gốc trong `chapters_en/` vẫn giữ nguyên `ch_001.md` $\rightarrow$ `ch_008.md` để đối chiếu 1:1).*

---

## 4. ⚙️ QUY TRÌNH DỊCH MỖI CHƯƠNG (3 BƯỚC BẮT BUỘC)

1. **Bước 1 — Dịch / Biên tập In-Context:** Đọc `../../novel_projects/toi-tuong-minh-da-hoi-quy/chapters/ch_xxx/source.md` + `glossary_en.json` $\rightarrow$ lưu vào `chapters_en/ch_xxx.md`.
2. **Bước 2 — `novel-deai-humanizer`:** Rà soát và sửa trực tiếp `chapters_en/ch_xxx.md` để xóa sạch `—` trần thuật và cụm từ mùi AI.
3. **Bước 3 — `novel-consistency-guardian`:** Đối chiếu `glossary_en.json`, kiểm tra `he/him`, kiểm tra 1:1 số đoạn, khóa thêm thực thể mới vào `glossary_en.json`, và cập nhật `../PUBLISH_TRACKER.md`.
