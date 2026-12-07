# QUY TẮC DỊCH THUẬT (TRANSLATION RULES)
**Dự án:** Pháo Hôi Sống Sót Thế Nào Trong Truyện Long Ngạo Thiên (*《炮灰要如何在龙傲天文里苟活》*)

---

## 1. Quy Tắc Định Dạng & Văn Phong Bắt Buộc
1. **Không dùng Google API Key:** Agent tự đọc `source.md`, dịch trực tiếp và ghi `translation.md`.
2. **Bảo toàn 1:1 số đoạn (`1:1 Paragraph Alignment`):** Số đoạn tiếng Việt phải khớp chính xác 1:1 với `source.md`, cách nhau đúng 1 dòng trống (`\n\n`).
3. **Dấu ngoặc lời thoại:** Dùng ngoặc kép cong tiếng Việt `“...”`; độc thoại nội tâm dùng ngoặc đơn `‘...’` hoặc đặt tự nhiên trong câu dẫn.
4. **Cấm đệm đuôi cảm thán thừa trong văn tự sự:** Không lạm dụng các đuôi *“... mà thôi.”*, *“... rồi.”*, *“... mất rồi.”*, *“... thôi.”* ở cuối câu trần thuật.
5. **Giữ sắc thái hài hước – tấu hài:** Nhịp văn tự nhiên, hiện đại, giữ đúng chất thoại dí dỏm giữa ký chủ và Hệ thống 001.

---

## 2. Quy Tắc Đại Từ & Xưng Hô Theo Arc

### Arc 1: Thế giới 1 — Hiện đại / Thương giới (`ch_001` – `ch_027`)
- **Từ Nhứ Ảnh (`徐絮影` — Công chính):**
  - Trần thuật ngôi 3: **`anh`**.
  - Đối thoại với Phó Ngôn Triệt: xưng **`anh`** — gọi **`em`** (hoặc **`Phó Ngôn Triệt`** khi nghiêm túc/tức giận).
  - Đối thoại với Hệ thống 001: xưng **`tôi`** — gọi **`mày`** / **`ngươi`** / **`cậu`** (tùy mức độ cãi nhau, cố định theo giai đoạn).
- **Phó Ngôn Triệt (`傅言澈` — Thụ chính, Long Ngạo Thiên):**
  - Trần thuật ngôi 3: **`hắn`** (hoặc **`cậu`** khi ở góc nhìn em trai trẻ tuổi — chọn cố định **`hắn`** để phân biệt rõ với công `anh`).
  - Đối thoại với Từ Nhứ Ảnh: xưng **`em`** — gọi **`anh`** (giữ vỏ bọc em trai ngoan trước mặt Từ Nhứ Ảnh).
- **Hệ thống 001 (`炮灰拯救系统001`):**
  - Trần thuật ngôi 3: **`nó`** / **`hệ thống`**.
  - Đối thoại: xưng **`tôi`** — gọi **`ký chủ`**.

### Arc 2: Thế giới 2 — Võng du (`ch_028` – `ch_055`)
- Trước khi dịch `ch_028`, bắt buộc chạy Pre-scan để khóa tên nhân vật, tên nhân vật trong game (ID) và cặp xưng hô cố định trong `memory/characters.json`.
- **Thuật ngữ game:** Giữ thống nhất tên bang hội, kỹ năng, phó bản trong `memory/glossary.json`.

### Arc 3: Thế giới 3 — Hướng đạo / Lính gác (`ch_056` – `ch_086`)
- Trước khi dịch `ch_056`, bắt buộc chạy Pre-scan để khóa tên nhân vật và bảng thuật ngữ thế giới Hướng đạo – Lính gác:
  - `向导` → **Dẫn đường** (hoặc **Hướng đạo**, dùng thống nhất 1 từ xuyên suốt Arc 3).
  - `哨兵` → **Lính gác** (hoặc **Tiêu binh**, dùng thống nhất 1 từ).
  - `精神体` → **Tinh thần thể** | `精神图景` → **Đồ cảnh tinh thần** | `污染` → **Ô nhiễm**.

---

## 3. Nguyên Tắc Đơn Tôn & Phân Định Ngôi
- **Đơn Tôn – Đơn Nghĩa:** Trong cùng một giai đoạn quan hệ, mỗi cặp nhân vật chỉ dùng **1 đại từ tự xưng cố định** (không nhảy qua lại `tôi / anh`).
- **Cặp `tao - mày`:** Trong thoại khẩu chiến hiện đại, nếu tự xưng `tao` thì chỉ được gọi đối phương là `mày`. Tuyệt đối không đưa `mày / tao` vào văn trần thuật ngôi 3.
