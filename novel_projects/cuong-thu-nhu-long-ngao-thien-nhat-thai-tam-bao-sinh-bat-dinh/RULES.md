# 📜 QUY CHUẨN DỊCH THUẬT & XƯNG HÔ (RULES)
## CƯỜNG THỤ NHƯ LONG NGẠO THIÊN, MỘT THAI BA CON SINH KHÔNG NGỪNG (《强受如龙傲天，一胎三宝生不停》)

> **Tác giả:** Dương Chi Vị Kim (阳之谓金)  
> **Slug dự án:** `cuong-thu-nhu-long-ngao-thien-nhat-thai-tam-bao-sinh-bat-dinh`  
> **Thể loại:** Đam mỹ, Chủ công, Khoái xuyên, Sinh tử, Vạn nhân mê công, Cường thụ, Sảng văn, HE  
> **Quy mô dự án:** 105 chương  
> **Nguồn raw:** `https://www.52shuku.net/chongsheng/16_b/bjk45.html`

---

## ⛔ 1. NGUYÊN TẮC TỐI THƯỢNG & KỸ THUẬT CỐT LÕI (CORE MANDATES)

1. **Universal Zero Google API Key Mandate (Tuyệt đối không dùng API ngoài):**
   - AI Code Agent bắt buộc phải tự thân đọc raw `source.md`, tự phân tích ngữ cảnh, đối chiếu bảng nhân vật/thuật ngữ, tự biên dịch sang tiếng Việt mượt mà và ghi trực tiếp vào `translation.md`, `qc_report.md`, `memory/*.json`.
   - **TUYỆT ĐỐI CẤM:** Gọi bất kỳ script Python, batch file hay công cụ nào sử dụng `GEMINI_API_KEY`, `GOOGLE_API_KEY` (như `google.genai`, `google-generativeai`, Google Cloud Vertex/Translate).
2. **Zero Conversational Pause (Tự hành liên hoàn, cấm bẫy dừng hội thoại):**
   - Khi chạy batch dịch tự hành, Agent tuyệt đối không tự ý dừng giữa chừng để hỏi *"tiếp tục không?"* hay chờ xác nhận giữa các chương. Tự động nạp chương kế tiếp cho đến khi hoàn tất toàn bộ batch được giao hoặc chạm ngưỡng Circuit Breaker.
3. **Bảo toàn 100% nguyên tác (1:1 Paragraph Alignment):**
   - Số đoạn văn trong `translation.md` phải khớp chính xác **1:1** với số đoạn văn gốc trong `source.md`.
   - Tuyệt đối không gộp đoạn, không chẻ đoạn, không thêm thắt bình luận của người dịch, không lược bỏ chi tiết nguyên tác.
4. **Khoảng cách đoạn văn chuẩn `\n\n`:**
   - Mọi đoạn văn trần thuật, lời thoại và thông báo hệ thống bắt buộc phải ngăn cách nhau bằng đúng **1 dòng trống (`\n\n`)**. Tuyệt đối không để dính dòng (`\n`).
5. **Dấu ngoặc kép chuẩn `“...”` cho lời thoại:**
   - Toàn bộ lời thoại trực tiếp phải đặt trong dấu ngoặc kép cong tiếng Việt `“...”`.
   - Tuyệt đối không dùng gạch đầu dòng `-` hay ngoặc kép thẳng `"..."`.
   - Suy nghĩ nội tâm không đặt trong ngoặc kép (viết trần thuật tự nhiên hoặc đặt trong ngoặc đơn `(...)` nếu nguyên tác dùng ngoặc đơn).
6. **Định dạng thông báo Hệ thống `[...]`:**
   - Toàn bộ lời nhắc, bảng nhiệm vụ, cảnh báo, thông báo tiến độ của Hệ thống bắt buộc đặt trong cặp ngoặc vuông `[...]` và tách thành đoạn độc lập với khoảng cách `\n\n`.
   - *Ví dụ chuẩn:* `[Ting! Chúc mừng ký chủ đã kích hoạt nhiệm vụ: Chinh phục Long Ngạo Thiên.]` hoặc `[Hệ thống: Độ hảo cảm hiện tại đạt 60%.]`.
   - Lời thoại giao tiếp trực tiếp trong đầu giữa Ký chủ công và Hệ thống vẫn có thể dùng ngoặc kép `“...”` nếu là đối thoại tự nhiên, hoặc `[...]` nếu Hệ thống phát thông báo máy móc — đảm bảo nhất quán trong từng chương.

---

## 🎭 2. BẢNG NHÂN VẬT & MA TRẬN ĐẠI TỪ XƯNG HÔ (PRONOUN MATRIX)

### 2.1. Phân định tuyệt đối Trần thuật Ngôi thứ 3 (Cấm đá ngôi)

| Nhân vật / Nhóm nhân vật | Tên gốc | Vai trò | Đại từ ngôi 3 CỐ ĐỊNH | Quy tắc & Giới hạn |
| :--- | :--- | :--- | :---: | :--- |
| **Ký chủ công** | 宿主攻 | Công chính vạn nhân mê (Thiếu niên bệnh nhược, khí chất mị hoặc, trí tuệ đỉnh cao) | **`cậu`** | **POV Anchor cố định 100%** xuyên suốt mọi thế giới (dù xuyên vào thân xác nào, linh hồn vẫn là `cậu`). Tuyệt đối không nhảy sang `anh`, `hắn` hay `y`. |
| **Dàn Long Ngạo Thiên thụ** | 各世界龙傲天受 | Thụ chính từng thế giới (Chiến thần, Ma tôn, Trùng vương, Đại lão...) | **`hắn`** | Cố định **`hắn`** để tôn nét cường thế, ngang tàng, kiêu ngạo và tạo tương phản rõ rệt với **`cậu`**. Tuyệt đối không dùng `anh` hay `cậu` cho Thụ. |
| **Hệ thống** | 系统 | Hệ thống sinh tử / công lược | **`nó`** / **`Hệ thống`** | Dùng `Hệ thống` hoặc `nó` khi miêu tả hành động/giọng máy móc. |
| **Phản diện phụ / Pháo hôi** | 反派 / 炮灰 | Kẻ địch, tình địch, pháo hôi các thế giới | **`gã`** / **`tên đó`** / **`kẻ đó`** | Ưu tiên dùng **`gã`**, **`tên đó`**, **`kẻ đó`** để tách bạch hoàn toàn với Thụ (`hắn`) khi đứng chung cảnh. |

> [!IMPORTANT]
> **QUY TẮC "MỘT DÒNG MỘT VUA" & CẤM RÒ RỈ NGÔI:**
> - Trong cùng một câu hoặc một đoạn văn có nhiều nhân vật nam tương tác, **TUYỆT ĐỐI KHÔNG** dùng trùng đại từ (cấm `cậu - cậu` hoặc `hắn - hắn`). Phải giữ rạch ròi **`cậu` (Công) — `hắn` (Thụ) — `gã/tên đó` (Pháo hôi)** hoặc gọi thẳng tên riêng.
> - **Cấm rò rỉ đại từ đối thoại vào trần thuật:** Tuyệt đối không đem `mày`, `tao`, `ngươi` vào câu trần thuật hoặc độc thoại nội tâm không ngoặc kép.

---

### 2.2. Ma trận Xưng hô Đối thoại theo Nguyên tắc "Đơn Tôn - Đơn Nghĩa"

> **Nguyên tắc "Đơn Tôn - Đơn Nghĩa":** Trong cùng một giai đoạn quan hệ của một cặp nhân vật, mỗi người **CHỈ ĐƯỢC CHỐT DUY NHẤT 1 ĐẠI TỪ TỰ XƯNG** và **1 ĐẠI TỪ GỌI ĐỐI PHƯƠNG** cố định. Tuyệt đối cấm nhảy tự xưng (`tôi / em`, `ta / đệ`) tùy tiện trong cùng một cảnh hoặc giữa các cảnh chưa có mốc chuyển đổi.

#### A. Bối cảnh Hiện đại / Tinh tế / Trùng tộc / Đô thị
*(Áp dụng mặc định cho các thế giới hiện đại, tinh tế, mạt thế, hào môn)*

| Cặp giao tiếp | Giai đoạn 1: Sơ ngộ / Chưa công lược | Mốc sự kiện chuyển đổi | Giai đoạn 2: Mập mờ / Gạo nấu thành cơm | Mốc sự kiện chuyển đổi | Giai đoạn 3: Xác lập tình cảm / Mang thai - Sinh tử |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Ký chủ công $\rightarrow$ Long Ngạo Thiên thụ** | Tự xưng: **`tôi`**<br>Gọi Thụ: **`anh`** *(hoặc chức danh: Ngài / Tướng quân / Tổng tài)* | Thụ bị công lược / động tâm, bắt đầu thân mật vượt giới hạn | Tự xưng: **`tôi`** *(giữ thế chủ công điềm tĩnh)* hoặc **`em`** *(nếu công đóng vai thiếu niên làm nũng)* — **chọn 1 và giữ cứng theo thiết lập từng thế giới**<br>Gọi Thụ: **`anh`** | Xác nhận yêu đương sâu đậm / Thụ mang thai hoặc sinh con | Tự xưng: **`tôi`** *(hoặc **`anh`** nếu Công chủ động sủng)* / **`em`** *(nếu đã chốt vai thiếu niên từ GĐ 2)*<br>Gọi Thụ: **`anh`** / **`tên Thụ`** |
| **Long Ngạo Thiên thụ $\rightarrow$ Ký chủ công** | Tự xưng: **`tôi`**<br>Gọi Công: **`cậu`** *(hoặc tên riêng)* | Sau khi bị Ký chủ công áp đảo, nảy sinh chiếm hữu / quyến luyến | Tự xưng: **`tôi`**<br>Gọi Công: **`cậu`** / **`tên Công`** | Chính thức nhận định Công là bạn đời / Mang thai, sinh con cho Công | Tự xưng: **`tôi`** *(hoặc **`anh`** khi Thụ lớn tuổi hơn, sủng Công)*<br>Gọi Công: **`cậu`** / **`em`** *(chỉ dùng `em` khi Thụ lớn tuổi hơn và Công xưng `em`)* / **`tên Công`** |
| **Ký chủ công $\leftrightarrow$ Hệ thống** | Công tự xưng: **`tôi`** — Gọi: **`Hệ thống`** / **`cậu`**<br>Hệ thống tự xưng: **`tôi`** / **`Hệ thống`** — Gọi: **`Ký chủ`** | — | Giữ nguyên xuyên suốt | — | Giữ nguyên xuyên suốt |

#### B. Bối cảnh Cổ đại / Tiên hiệp / Tu chân / Huyền huyễn
*(Áp dụng nếu thế giới khoái xuyên mang màu sắc cổ trang, ma giới, tu tiên)*

| Cặp giao tiếp | Giai đoạn 1: Sơ ngộ / Đối đầu | Mốc sự kiện chuyển đổi | Giai đoạn 2: Thân mật / Song tu / Mang thai |
| :--- | :--- | :--- | :--- |
| **Ký chủ công $\rightarrow$ Long Ngạo Thiên thụ** | Tự xưng: **`ta`** *(nếu ngang hàng/kiêu ngạo)* hoặc **`tại hạ`** / **`đệ`** *(tùy thân phận)* — **chốt cứng 1 từ theo thân phận thế giới**<br>Gọi Thụ: **`ngươi`** / **`tên hoặc tôn hiệu`** *(Ma tôn, Sư huynh, Bệ hạ...)* | Thụ khuất phục / xác lập quan hệ đạo lữ / có thai | Tự xưng: **`ta`**<br>Gọi Thụ: **`ngươi`** / **`tên riêng`** / **`tôn hiệu`** |
| **Long Ngạo Thiên thụ $\rightarrow$ Ký chủ công** | Tự xưng: **`ta`** *(hoặc **`bổn tôn`** / **`trẫm`** đúng thân phận)*<br>Gọi Công: **`ngươi`** / **`tên Công`** | Bị Công chinh phục, nảy sinh tình cảm / mang thai | Tự xưng: **`ta`** *(khi yếu lòng, thân mật)* hoặc **`bổn tôn`** *(khi giữ uy)*<br>Gọi Công: **`ngươi`** / **`tên Công`** |

#### C. Quy tắc cặp xưng hô "tao - mày" (Bối cảnh hiện đại)
- Chỉ dùng trong lời thoại trực tiếp `“...”` khi nhân vật (thường là pháo hôi, kẻ thù hoặc lúc mất bình tĩnh chửi bới) giao tiếp ở bối cảnh hiện đại.
- **ĐỒNG BỘ TUYỆT ĐỐI:** Khi người nói tự xưng **`tao`** thì **BẮT BUỘC** chỉ được gọi người nghe là **`mày`**. Tuyệt đối cấm lai tạp (`tao - anh`, `tao - cậu`, `tao - hắn`, `tao - ngươi`).
- **CẤM** dùng `tao - mày` trong bối cảnh quý tộc tinh tế cao cấp, cung đình hoặc tiên hiệp (dùng `ta - ngươi`).

> [!NOTE]
> Khi bắt đầu mỗi thế giới mới trong các chương sau, Pre-scan & Lorekeeper phải **chốt cụ thể tên riêng và cặp đại từ cố định của thế giới đó** vào `memory/characters.json` và `memory/relationships.json` trước khi dịch Batch.

---

## 📚 3. BẢNG THUẬT NGỮ ĐẶC THÙ (GLOSSARY)

| Thuật ngữ gốc | Dịch nghĩa chuẩn | Ghi chú ngữ cảnh |
| :--- | :--- | :--- |
| 龙傲天 | **Long Ngạo Thiên** | Hình mẫu nam chính bá đạo, ngạo nghễ, khí vận chi tử trong nguyên tác |
| 主攻 | **Chủ công** | Ngôi kể và trọng tâm cốt truyện xoay quanh nhân vật Công |
| 快穿 | **Khoái xuyên / Xuyên nhanh** | Du hành qua nhiều thế giới để thực hiện nhiệm vụ |
| 穿书 | **Xuyên thư** | Xuyên vào thế giới trong sách / tiểu thuyết |
| 宿主 | **Ký chủ** | Chủ thể liên kết với Hệ thống |
| 系统 | **Hệ thống** | Thực thể/chương trình giao nhiệm vụ cho Ký chủ |
| 生子 / 生子系统 | **Sinh con / Sinh tử / Hệ thống sinh tử** | Cơ chế thụ thai và sinh con ở nam giới (Long Ngạo Thiên thụ sinh con cho Công) |
| 一胎三宝 | **Một thai ba con / Nhất thai tam bảo** | Mang thai ba, sinh ba cùng lúc (ưu tiên dùng "một thai ba con" cho thuần Việt, tự nhiên) |
| 万人迷 | **Vạn nhân mê** | Khí chất thu hút mọi người say mê, không cưỡng lại được |
| 反派 | **Phản diện** | Nhân vật đối lập / trùm cuối |
| 炮灰 | **Pháo hôi** | Nhân vật phụ làm nền, bị tiêu diệt sớm |
| 气运之子 | **Con cưng khí vận / Khí vận chi tử** | Nhân vật được thế giới ưu ái, mang hào quang nam chính |
| 好感度 / 黑化值 | **Độ hảo cảm / Chỉ số hắc hóa** | Thông số đo lường cảm xúc của mục tiêu trên bảng Hệ thống |
| 孕痣 | **Nốt ruồi thai / Ấn ký mang thai** | Dấu hiệu đặc trưng của thể chất sinh tử (tùy mô tả thực tế trong raw để chốt cố định) |
| 战神 / 魔尊 / 虫王 | **Chiến thần / Ma tôn / Trùng vương** | Các thân phận đại lão điển hình của dàn Long Ngạo Thiên thụ |
| 精神力 / 异能 | **Tinh thần lực / Dị năng** | Năng lực đặc thù trong thế giới Tinh tế / Mạt thế |
| 雄虫 / 雌虫 / 虫母 | **Hùng trùng / Thư trùng / Trùng mẫu** | Thuật ngữ phân giới tính đặc thù thế giới Trùng tộc |

---

## 🔍 4. BỘ TIÊU CHUẨN KIỂM ĐỊNH QC 6 LỚP (6-LAYER QC AUDIT)

Mỗi chương sau khi dịch xong vào `translation.md` bắt buộc phải vượt qua đủ **6 lớp kiểm định** (ghi kết quả vào `qc_report.md`):

1. **Lớp 1 — Cấu trúc & Định dạng (Format & Alignment):**
   - Số đoạn `translation.md` khớp chính xác **1:1** với `source.md`.
   - Khoảng cách đoạn chuẩn `\n\n`, không dính dòng.
   - 100% lời thoại dùng ngoặc kép cong `“...”`; thông báo Hệ thống dùng ngoặc vuông `[...]`.
2. **Lớp 2 — Đại từ trần thuật ngôi 3 & Chống đá ngôi (Narrative POV):**
   - Ký chủ công luôn là **`cậu`**; Long Ngạo Thiên thụ luôn là **`hắn`**; Pháo hôi là **`gã`/`tên đó`**.
   - Kiểm tra quy tắc "Một Dòng Một Vua" (không trùng `cậu - cậu` hoặc `hắn - hắn` trong cùng cảnh).
   - Không rò rỉ đại từ đối thoại (`mày`, `tao`, `ngươi`) vào câu trần thuật / độc thoại nội tâm.
3. **Lớp 3 — Ma trận Xưng hô Đối thoại "Đơn Tôn - Đơn Nghĩa" (Dialogue Consistency):**
   - Đúng 1 đại từ tự xưng cố định cho mỗi giai đoạn, không nhảy xưng hô tùy tiện giữa các câu/cảnh.
   - Đúng cặp `tao - mày` đồng bộ nếu có khẩu chiến hiện đại.
4. **Lớp 4 — Thuật ngữ & Tính nhất quán Lore (Glossary & Memory Sync):**
   - Tên nhân vật, địa danh, kỹ năng, thông số Hệ thống khớp 100% với `RULES.md` và `memory/*.json`.
5. **Lớp 5 — Độ trung thực nguyên tác (Fidelity Check):**
   - Không sót đoạn, không lược bỏ chi tiết, không tự ý thêm thắt chú thích ngoài lề, không còn sót chữ Hán thô hay dấu câu Trung Quốc (`「」`, `……`, `。`).
6. **Lớp 6 — Văn phong & Sắc thái thể loại (Tone & Style):**
   - Lột tả trọn vẹn sự tương phản mãnh liệt: Ký chủ công bệnh nhược nhưng tâm cơ, mị hoặc, làm chủ cục diện $\times$ Long Ngạo Thiên thụ bá đạo, kiêu ngạo nhưng cam tâm tình nguyện sủng công và sinh một thai ba con.
