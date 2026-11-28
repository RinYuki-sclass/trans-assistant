# 📜 QUY CHUẨN DỊCH THUẬT & XƯNG HÔ (RULES)
## SAU KHI TRỌNG SINH, KẺ PHẢN DIỆN THÀNH ĐÔI VỚI NAM CHÍNH LONG NGẠO THIÊN (《反派重生后和龙傲天男主HE了》)

> **Tác giả:** Tuyền Tư Trà (泉思茶)  
> **Cặp đôi chính:** Liễu Ngộ Ngôn (Công chính — Phản diện trọng sinh, bạch thiết hắc, trà xanh tâm cơ, giả thỏ ăn hổ) × Lăng Phi Độ (Thụ chính — Long Ngạo Thiên nguyên tác, chiến lực bùng nổ, sa điêu thẳng nam nhan khống, bị công đè bẹp)  
> **Bối cảnh:** Đam mỹ, Chủ công, Tiên hiệp, Tu chân, Trọng sinh, Cường cường, Hài hước, 1v1, HE  
> **Quy mô dự án:** 102 chương (theo `config.json`)  
> **Nguồn raw:** JJWXC (`novelid=7889341`) & 52shuku (`bjA19.html`)

---

## ⛔ 1. NGUYÊN TẮC CỐT LÕI (CORE MANDATES)

1. **Universal Zero Google API Key Mandate (Tuyệt đối không dùng API ngoài):**
   - AI Code Agent **bắt buộc tự thân thực hiện trực tiếp**: tự đọc `source.md`, tự phân tích ngữ cảnh, đối chiếu `RULES.md` và `memory/`, tự biên dịch sang tiếng Việt và tự ghi kết quả vào `translation.md`, `qc_report.md`.
   - **TUYỆT ĐỐI CẤM:** Chạy bất kỳ script Python, batch file hay công cụ nào gọi API ngoài qua `GEMINI_API_KEY`, `GOOGLE_API_KEY` (như `google.genai`, `google-generativeai`, Google Cloud Vertex/Translate).
2. **Zero Conversational Pause (Tự hành liên hoàn):**
   - Khi chạy batch tự hành, Agent tuyệt đối không tự tạo điểm dừng hỏi người dùng giữa các chương; chủ động nạp chương kế tiếp và thực thi liên tục cho đến khi hoàn thành batch hoặc gặp Circuit Breaker.
3. **1:1 Paragraph Alignment (Bảo toàn 100% nguyên tác):**
   - Số đoạn văn tiếng Việt trong `translation.md` phải khớp chính xác 1:1 với số đoạn văn gốc trong `source.md`.
   - Tuyệt đối không tự ý gộp nhiều đoạn thành một, không chẻ một đoạn thành nhiều đoạn, không thêm thắt hay lược bỏ nội dung nguyên tác.
4. **Khoảng cách dòng chuẩn `\n\n`:**
   - Mọi đoạn văn trần thuật hoặc lời thoại bắt buộc phải có đúng 1 dòng trống (`\n\n`) ngăn cách.
   - Tuyệt đối không để dính dòng (`\n`).
5. **Dấu ngoặc kép cong `“...”` & Suy nghĩ nội tâm:**
   - Tất cả lời thoại đối thoại trực tiếp bắt buộc đặt trong ngoặc kép cong tiếng Việt `“...”`. Tuyệt đối không dùng gạch đầu dòng `-` hoặc ngoặc kép thẳng `"..."`.
   - Suy nghĩ nội tâm không đặt trong ngoặc kép thoại, trình bày trần thuật ngôi 3 tự nhiên (chỉ giữ ngoặc đơn `(...)` nếu nguyên tác có chú thích).

---

## 🎭 2. BẢNG NHÂN VẬT & MA TRẬN ĐẠI TỪ (ĐƠN TÔN - ĐƠN NGHĨA)

### 2.1. Phân Định Trần Thuật Ngôi Thứ 3 (Cố Định Tuyệt Đối)

| Nhân vật | Tên gốc | Vai trò | Đại từ ngôi 3 cố định | Ghi chú & Tính cách |
| :--- | :---: | :--- | :---: | :--- |
| **Liễu Ngộ Ngôn** | 柳晤言 | Công chính | **`y`** | Phản diện trọng sinh, bạch thiết hắc, trà xanh tâm cơ, giả thỏ ăn hổ |
| **Lăng Phi Độ** | 凌飞度 | Thụ chính (Long Ngạo Thiên) | **`hắn`** | Nam chính nguyên tác, chiến lực bùng nổ, sa điêu thẳng nam nhan khống, bị công đè bẹp |
| **Nhân vật phụ / Phản diện** | — | Đồng môn, trưởng lão, kẻ địch | Tên riêng / chức danh / `gã`, `lão`, `nàng` | Dùng đại từ tách bạch, không trùng với `y` và `hắn` khi đứng chung cảnh tay đôi |

> [!IMPORTANT]
> **KỶ LUẬT TRẦN THUẬT (KHÔNG ĐÁ NGÔI - KHÔNG HIỆN ĐẠI HÓA):**
> 1. **Một Dòng Một Vua (POV Anchor):** Trong cùng câu/đoạn văn có cả hai nhân vật chính, Liễu Ngộ Ngôn luôn là **`y`**, Lăng Phi Độ luôn là **`hắn`**. Tuyệt đối không dùng `y/hắn` lẫn lộn cho Liễu Ngộ Ngôn.
> 2. **Cấm từ hiện đại trong trần thuật:** Tuyệt đối **KHÔNG dùng `anh` - `cậu`** trong lời kể trần thuật bối cảnh tiên hiệp tu chân.
> 3. **Cấm rò rỉ đại từ đối thoại:** Không đưa `ta`, `ngươi`, `mày`, `tao` vào câu trần thuật hoặc độc thoại nội tâm không ngoặc kép.

---

### 2.2. Ma Trận Xưng Hô Đối Thoại Trực Tiếp (Deterministic Single-Option)

Tuân thủ tuyệt đối **Nguyên tắc "Đơn Tôn - Đơn Nghĩa"**: mỗi giai đoạn quan hệ chỉ chốt **1 đại từ tự xưng (ngôi 1)** và **1 cách gọi đối phương (ngôi 2)**, không để đa lựa chọn mơ hồ.

| Giai đoạn quan hệ | Mốc kích hoạt | Liễu Ngộ Ngôn $\rightarrow$ Lăng Phi Độ | Lăng Phi Độ $\rightarrow$ Liễu Ngộ Ngôn | Ghi chú ngữ cảnh |
| :--- | :--- | :--- | :--- | :--- |
| **Giai đoạn 1A: Mới gặp / Sơ giao** | Từ Chương 1 cho đến trước khi thân thiết | Tự xưng: **`ta`**<br>Gọi: **`Lăng đạo hữu`** *(hoặc **`Lăng sư huynh`** theo vai vế tông môn)* | Tự xưng: **`ta`**<br>Gọi: **`ngươi`** *(hoặc **`Liễu sư đệ`**)* | Khóa chính xác cặp xưng hô đồng môn ngay sau khi Pre-scan Chương 1 |
| **Giai đoạn 1B: Giả yếu đuối / Đồng hành bảo bọc** | Khi Liễu Ngộ Ngôn chủ động đóng vai thỏ trắng nương tựa Lăng Phi Độ | Tự xưng: **`đệ`** *(nếu vai sư đệ)* / **`ta`** *(nếu ngang hàng)*<br>Gọi: **`sư huynh`** *(hoặc **`Lăng huynh`**)* | Tự xưng: **`ta`**<br>Gọi: **`Ngộ Ngôn`** *(hoặc **`sư đệ`**)* | Liễu Ngộ Ngôn giả ngoan ngoãn, yếu ớt; Lăng Phi Độ sa điêu nhan khống nảy sinh tâm lý che chở |
| **Mốc chuyển đổi (Trigger)** | **Sự kiện lật bài trong bí cảnh / xác lập thế chủ động & quan hệ Đạo lữ** | Ghi mốc chương cụ thể vào `memory/timeline.json` & `memory/relationships.json` | Ghi mốc chương cụ thể vào `memory/timeline.json` & `memory/relationships.json` | Phải có sự kiện rõ ràng trước khi chuyển sang Giai đoạn 2 |
| **Giai đoạn 2: Lật bài / Đạo lữ HE** | Sau mốc lật bài cho đến hết chính văn & phiên ngoại | Tự xưng: **`ta`**<br>Gọi: **`Phi Độ`** *(thân mật/nghiêm túc)* hoặc **`sư huynh`** *(chỉ khi cố ý trêu chọc)* | Tự xưng: **`ta`**<br>Gọi: **`Ngộ Ngôn`** *(bình thường)* hoặc **`Liễu Ngộ Ngôn`** *(khi thẹn quá hóa giận)* | Liễu Ngộ Ngôn nắm thế chủ động tuyệt đối, Lăng Phi Độ cam tâm bị công đè bẹp |

> [!WARNING]
> **QUY TẮC BỔ SUNG KHI ĐỐI THOẠI VỚI NGƯỜI NGOÀI / KẺ ĐỊCH:**
> - Trong bối cảnh tiên hiệp tu chân, đối thoại với kẻ địch hoặc người ngoài luôn dùng **`ta - ngươi`** hoặc xưng danh/chức vị (`tại hạ`, `tiền bối`, `trưởng lão`, `đạo hữu`).
> - **TUYỆT ĐỐI CẤM** dùng cặp `tao - mày` trong bối cảnh tu chân cổ phong.

---

## 🏛️ 3. BẢNG THUẬT NGỮ TIÊN HIỆP TU CHÂN (GLOSSARY)

### 3.1. Thuật ngữ Cốt lõi & Hệ thống (Đồng bộ `memory/glossary.json`)

| Thuật ngữ gốc | Dịch nghĩa chuẩn | Ghi chú ngữ cảnh |
| :--- | :--- | :--- |
| 龙傲天 | Long Ngạo Thiên | Hình mẫu nam chính nguyên tác bá đạo, thiên tài chiến lực |
| 主攻 | Chủ công | Tuyến truyện lấy góc nhìn/trung tâm là Công |
| 重生 | Trọng sinh | Sống lại từ kiếp trước |
| 穿书 | Xuyên thư | Xuyên vào thế giới tiểu thuyết |
| 反派 | Phản diện | Nhân vật phản diện (Liễu Ngộ Ngôn kiếp trước) |
| 系统 | Hệ thống | Thực thể/giao diện hệ thống (nếu xuất hiện) |
| 生子 | Sinh tử / sinh con | Thuật ngữ thể loại (nếu có chi tiết liên quan) |

### 3.2. Thuật ngữ Tu Chân & Cảnh Giới Chuẩn

| Thuật ngữ gốc | Dịch nghĩa chuẩn | Ghi chú ngữ cảnh |
| :--- | :--- | :--- |
| 炼气 / 筑基 / 金丹 / 元婴 | Luyện Khí / Trúc Cơ / Kim Đan / Nguyên Anh | Các cảnh giới tu luyện sơ – trung cấp |
| 化神 / 炼虚 / 合体 / 大乘 / 渡劫 | Hóa Thần / Luyện Hư / Hợp Thể / Đại Thừa / Độ Kiếp | Các cảnh giới tu luyện cao cấp |
| 秘境 | Bí cảnh | Không gian độc lập chứa cơ duyên, linh bảo và hiểm nguy |
| 机缘 | Cơ duyên | Vận may, truyền thừa, bảo vật định sẵn cho thiên tài/nam chính |
| 灵力 / 灵气 | Linh lực / Linh khí | Năng lượng tu luyện trong cơ thể / trong trời đất |
| 道侣 | Đạo lữ | Bạn đời kết khế tu hành của tu sĩ |
| 双修 | Song tu | Phương thức hai người hòa hợp linh lực để cùng tu luyện |
| 法宝 / 灵器 / 仙器 | Pháp bảo / Linh khí / Tiên khí | Vũ khí, bảo vật tu chân theo cấp bậc |
| 储物戒 / 储物袋 | Nhẫn trữ vật / Túi trữ vật | Pháp bảo không gian chứa đồ |
| 丹药 / 灵草 | Đan dược / Linh thảo | Thuốc luyện đan / thảo dược quý |
| 神识 | Thần thức | Năng lực cảm nhận tinh thần của tu sĩ |
| 心魔 | Tâm ma | Chướng ngại tinh thần khi tu luyện hoặc độ kiếp |
| 天劫 / 雷劫 | Thiên kiếp / Lôi kiếp | Thử thách thiên đạo khi đột phá cảnh giới |
| 宗门 / 长老 / 师尊 | Tông môn / Trưởng lão / Sư tôn | Hệ thống cấp bậc môn phái tu chân |
| 洞府 | Động phủ | Nơi cư trú, bế quan tu luyện của tu sĩ |
| 炉鼎 / 夺舍 | Lô đỉnh / Đoạt xá | Người bị dùng để thải bổ / Cướp đoạt thân xác |

*(Mọi tên riêng tông môn, chiêu thức, bí cảnh mới phát hiện trong quá trình dịch phải được bổ sung ngay vào `memory/glossary.json` ở Phase 4).*

---

## ✍️ 4. PHONG CÁCH VĂN HỌC & SẮC THÁI CÂU TỪ

1. **Tương phản Trà xanh × Sa điêu Nhan khống:**
   - **Liễu Ngộ Ngôn:** Lời thoại bên ngoài dịu dàng, lễ phép, hơi yếu đuối đáng thương; suy nghĩ bên trong sắc lạnh, tính toán, mỉa mai thâm sâu.
   - **Lăng Phi Độ:** Khí thế Long Ngạo Thiên ngạo nghễ, nói năng dứt khoát nhưng gặp mặt đẹp thì đầu óc nhảy số sa điêu, dễ mềm lòng và tự luyến kiểu đáng yêu.
2. **Chiến đấu & Tu luyện:** Dùng từ Hán-Việt gãy gọn, giàu nhịp điệu, toát lên khí thế kiếm tu/tu sĩ.
3. **Thuần Việt mượt mà:** Tránh lạm dụng cấu trúc dịch thô từ tiếng Trung ("bị... làm", "cùng với", "một cách...", "tiến hành...").

---

## 🔍 5. BỘ TIÊU CHUẨN KIỂM ĐỊNH QC 6 LỚP (6-LAYER QC AUDIT)

Mỗi chương sau khi dịch xong phải đạt **PASS 100%** cả 6 lớp sau trước khi sang chương kế tiếp:

1. **Lớp 1 — Cấu trúc & Căn lề (Structure & Alignment):**
   - Số đoạn văn trong `translation.md` bằng chính xác số đoạn trong `source.md` (1:1).
   - Giữa mọi đoạn đều có đúng 1 dòng trống (`\n\n`), không dính dòng, không sót ký tự/thẻ rác raw.
2. **Lớp 2 — Dấu câu & Định dạng thoại (Punctuation & Dialogue Format):**
   - 100% lời thoại trực tiếp nằm trong `“...”`, không dùng gạch đầu dòng `-`.
   - Suy nghĩ nội tâm không kẹp ngoặc kép thoại; câu hỏi bắt buộc kết thúc bằng `?` hoặc `?!`.
3. **Lớp 3 — Kiểm định Đại từ & Chống Đá Ngôi (Pronoun & POV Audit):**
   - Trần thuật ngôi 3: Liễu Ngộ Ngôn = **`y`**, Lăng Phi Độ = **`hắn`**, không đá ngôi.
   - Đối thoại đúng 1 cặp xưng hô cố định theo Giai đoạn trong Bảng 2.2; không dùng `anh/cậu` trong trần thuật, không dùng `tao/mày` trong đối thoại, không rò rỉ `ta/ngươi` ra trần thuật.
4. **Lớp 4 — Nhất quán Thuật ngữ & Danh xưng (Glossary & Lore Consistency):**
   - Khớp 100% tên nhân vật, cảnh giới, bí cảnh, pháp bảo, tông môn với `RULES.md` và `memory/`.
5. **Lớp 5 — Trung thực Nguyên tác (Fidelity — Zero Omission/Addition):**
   - Không dịch sót câu/đoạn, không tự thêm thắt tình tiết ngoài nguyên tác, không bỏ sót chú thích tác giả (nếu có).
6. **Lớp 6 — Văn phong & Độ mượt (Prose & De-AI Naturalness):**
   - Câu văn tự nhiên, sắc bén, đúng chất hài hước chủ công tiên hiệp; không lặp từ máy móc, không lạm dụng dấu gạch ngang dài `—`.
