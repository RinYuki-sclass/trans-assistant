# 📜 QUY CHUẨN DỊCH THUẬT & XƯNG HÔ (RULES)
## XUYÊN SÁCH ĐÈ LUÔN NAM CHÍNH CÔNG THÌ PHẢI LÀM SAO? (《穿书攻了主角攻怎么办》)

> **Tác giả:** Hồng Quán Ô Tô (红罐乌苏)  
> **Nền tảng gốc:** Tấn Giang (晋江文学城 - JJWXC)  
> **Cặp đôi chính:** Cố Vũ (Công chính / Nam phụ pháo hôi xuyên thư) × Phó Hoa Dục (Thụ chính / Đại lão tổng tài / Nhân vật chính công nguyên tác)  
> **Thể loại:** Đam mỹ, Hiện đại, Đô thị, Giới giải trí, Hào môn thế gia, Xuyên thư, Cường cường, Gương vỡ lại lành, Hài hước ngọt sủng, 1v1, HE  
> **Slug dự án:** `xuyên-thư-công-luôn-nhân-vật-chính-công-phải-làm-sao`

---

## ⛔ 1. NGUYÊN TẮC TỐI THƯỢNG (CORE MANDATES)

1. **Universal Zero Google API Key Mandate (Tuyệt đối không dùng API ngoài):**
   - AI Code Agent bắt buộc **tự thân thực hiện trực tiếp**: đọc raw `source.md`, phân tích ngữ cảnh, đối chiếu bảng nhân vật / thuật ngữ trong `RULES.md`, `AGENTS.md` và `memory/`, tự biên dịch sang tiếng Việt mượt mà và lưu trực tiếp vào `translation.md`.
   - **Tuyệt đối cấm:** Không chạy bất kỳ script Python, batch file hay công cụ nào gọi API ngoài qua `GEMINI_API_KEY`, `GOOGLE_API_KEY` (như `google.genai`, `google-generativeai`, Google Cloud Vertex/Translate).
2. **Zero Conversational Pause (Tự hành liên hoàn, cấm dừng hội thoại):**
   - Khi chạy batch tự hành, Agent tuyệt đối không tự tạo điểm dừng giữa các chương bằng các câu hỏi xác nhận kiểu *"Bạn hãy nhắn 'tiếp tục'..."*. Phải chủ động nạp chương kế tiếp và xử lý liên tục cho đến khi hoàn tất batch được giao hoặc gặp Circuit Breaker.
3. **1:1 Paragraph Alignment (Bảo toàn 100% cấu trúc đoạn văn):**
   - Số đoạn văn tiếng Việt trong `translation.md` phải khớp chính xác **1:1** với số đoạn văn gốc trong `source.md`.
   - Tuyệt đối không tự ý gộp đoạn, chẻ đoạn, thêm thắt hoặc lược bỏ nội dung nguyên tác.
4. **Khoảng cách đoạn văn chuẩn `\n\n`:**
   - Mọi đoạn văn trần thuật hoặc lời thoại bắt buộc phải có **đúng 1 dòng trống (`\n\n`)** ngăn cách. Tuyệt đối không để dính liền dòng (`\n`).
5. **Dấu ngoặc kép chuẩn `“...”` & Suy nghĩ nội tâm:**
   - Toàn bộ lời thoại đối thoại trực tiếp phải đặt trong dấu ngoặc kép cong tiếng Việt `“...”`. Tuyệt đối không dùng gạch đầu dòng `-` hoặc ngoặc kép thẳng `"..."`.
   - Suy nghĩ nội tâm không đặt trong ngoặc kép, trình bày tự nhiên theo ngôi kể thứ 3.

---

## 🎭 2. BẢNG NHÂN VẬT & MA TRẬN ĐẠI TỪ XƯNG HÔ (ĐƠN TÔN - ĐƠN NGHĨA)

### 2.1. Bảng Nhân Vật & Đại Từ Ngôi Thứ 3 (Trần Thuật)

| Tên Hán tự | Tên chuẩn bản dịch | Vai trò / Thiết lập | Ngôi 3 trần thuật | Ghi chú phân tách POV |
| :--- | :--- | :--- | :---: | :--- |
| **顾宇** | **Cố Vũ** | **Công chính** — Người xuyên thư (20 năm mới phát hiện mình là nam phụ pháo hôi độc ác), tính cách linh hoạt, dí dỏm, đào hoa lãng tử. | **`anh`** | POV Anchor (điểm neo chủ công). Luôn dùng **`anh`** trong trần thuật ngôi 3. |
| **傅桦煜** | **Phó Hoa Dục** | **Thụ chính** — Đại lão hào môn mặt lạnh, quyền thế ngút trời; vốn là nhân vật chính công nguyên tác nhưng không đến với thụ chính; bạn trai cũ bị Cố Vũ đá hồi cấp 3. | **`hắn`** | Luôn dùng **`hắn`** trong trần thuật ngôi 3 để tách bạch hoàn toàn với Cố Vũ (`anh`) và toát lên khí chất lạnh lùng, cường thế. |
| **主角受** *(chờ cập nhật tên thật từ raw)* | **Nhân vật chính thụ nguyên tác** | Nghệ sĩ trẻ bị kịch bản ép ký hợp đồng, mục tiêu Cố Vũ cần tránh xa để không dính kết cục pháo hôi. | **`cậu`** | Dùng **`cậu`** trong trần thuật ngôi 3. |
| **Phản diện / Tra nam / Tình địch** | *(Cập nhật từ raw)* | Kẻ gây rối, đối thủ thương trường hoặc giới giải trí. | **`hắn` / `gã`** | Nếu đứng cùng cảnh với Phó Hoa Dục, ưu tiên gọi **tên riêng / chức danh** hoặc **`gã`** để tránh hai chữ `hắn` va chạm trong cùng một câu. |

> [!CAUTION]
> **Quy tắc "Một Dòng Một Vua" & Cấm Đá Ngôi Trần Thuật:**
> - Tuyệt đối **KHÔNG** dùng `anh - anh` cho cả Cố Vũ và Phó Hoa Dục trong cùng đoạn văn. Cố Vũ cố định là **`anh`**, Phó Hoa Dục cố định là **`hắn`**.
> - **Tuyệt đối cấm rò rỉ đại từ đối thoại (`tao`, `mày`, `ngươi`) vào câu trần thuật hoặc độc thoại nội tâm** không ngoặc kép. Ví dụ sai: *"Mày dựa vào cái gì mà dám..."* -> Phải sửa thành: *"Hắn dựa vào cái gì mà dám..."*.

---

### 2.2. Ma Trận Xưng Hô Đối Thoại Trực Tiếp (Nguyên Tắc "Đơn Tôn - Đơn Nghĩa")

Tuân thủ tuyệt đối nguyên tắc **Đơn Tôn - Đơn Nghĩa**: trong cùng một giai đoạn quan hệ, mỗi nhân vật chỉ sử dụng **DUY NHẤT 1 đại từ tự xưng cố định**, tuyệt đối cấm nhảy xưng hô qua lại (`tôi` ↔ `em`) giữa các câu hoặc các cảnh cùng giai đoạn. Mọi sự thay đổi xưng hô chỉ được phép diễn ra khi vượt qua **mốc sự kiện chuyển đổi** đã được ghi nhận rõ trong `memory/relationships.json` và `AGENTS.md`.

| Chiều giao tiếp | Giai đoạn 1: Mới gặp lại / Giữ khoảng cách / Lấy lòng né kịch bản | Mốc sự kiện chuyển đổi | Giai đoạn 2: Gương vỡ lại lành / Xác nhận tình cảm / Yêu nhau |
| :--- | :--- | :--- | :--- |
| **Cố Vũ $\rightarrow$ Phó Hoa Dục** | • Tự xưng: **`tôi`** *(cố định)*<br>• Gọi đối phương: **`Tổng giám đốc Phó`** (trong bối cảnh công việc, xã giao trang trọng) hoặc **`anh`** (khi đối thoại riêng tư). | **Mốc tái hợp:** Sau khi hai người giải quyết triệt để hiểu lầm chia tay thời cấp 3 và chính thức quay lại bên nhau *(cập nhật số chương cụ thể vào `memory/relationships.json`)*. | • Tự xưng: **`em`** *(cố định khi đã tái hợp, ngọt sủng)* — hoặc **`tôi`** nếu cảnh đó cần giữ sắc thái trêu chọc bình đẳng nhưng **không đổi qua lại trong cùng một phân cảnh**.<br>• Gọi đối phương: **`anh`** / **`anh Phó`**. |
| **Phó Hoa Dục $\rightarrow$ Cố Vũ** | • Tự xưng: **`tôi`** *(cố định)*<br>• Gọi đối phương: **`cậu`** (hoặc gọi thẳng **`Cố Vũ`** khi lạnh mặt cảnh cáo). | **Mốc tái hợp:** *(Cùng mốc chương tái hợp đã chốt ở trên)*. | • Tự xưng: **`anh`** *(cố định)*<br>• Gọi đối phương: **`em`** / **`Cố Vũ`**. |
| **Cố Vũ / Phó Hoa Dục $\rightarrow$ Người ngoài / Cấp dưới / Thụ nguyên tác** | • Cố Vũ: Tự xưng **`tôi`**, gọi đối phương **`cậu`** / **`cô`** / **`ông`** / chức danh.<br>• Phó Hoa Dục: Tự xưng **`tôi`**, gọi cấp dưới **`cậu`** / **`cô`** / tên chức vụ. | *(Không đổi)* | Giữ nguyên chuẩn giao tiếp hiện đại lịch sự, đúng vai vế xã hội. |

#### Quy tắc Bắt Buộc cho Cặp Xưng Hô "tao - mày" (Bối Cảnh Hiện Đại)
- Trong lời thoại trực tiếp (`“...”`) khi nhân vật nổi giận, cãi vã, chửi bới hoặc nói chuyện suồng sã ở bối cảnh hiện đại: nếu người nói đã tự xưng là **`tao`** (ngôi 1), thì **BẮT BUỘC CHỈ ĐƯỢC GỌI NGƯỜI NGHE LÀ `mày`** (ngôi 2: cặp `tao - mày` đồng bộ tuyệt đối).
- **Tuyệt đối cấm lai tạp / đá ngôi:** Không được xưng `tao` nhưng lại gọi người nghe là `anh`, `cậu`, `hắn`, `ngươi`, `ông`, `chú`, `cô`.
  - *Sai:* `“Tao cảnh cáo anh, đừng có mà quá đáng!”`
  - *Đúng:* `“Tao cảnh cáo mày, đừng có mà quá đáng!”`

---

## 🏛️ 3. BẢNG THUẬT NGỮ CHUẨN (GLOSSARY)

Đồng bộ với `memory/glossary.json` và chuẩn hóa bối cảnh **Hiện đại — Giới giải trí — Hào môn thế gia — Xuyên thư**:

| Thuật ngữ gốc | Dịch nghĩa chuẩn | Nhóm / Ngữ cảnh sử dụng |
| :--- | :--- | :--- |
| **穿书** | xuyên thư | Xuyên vào thế giới tiểu thuyết |
| **主角攻** | nhân vật chính công | Vai diễn nguyên tác của Phó Hoa Dục |
| **主角受** | nhân vật chính thụ | Vai diễn nguyên tác của nghệ sĩ trẻ |
| **炮灰男配** | nam phụ pháo hôi | Vai diễn nguyên tác của Cố Vũ |
| **破镜重圆** | gương vỡ lại lành | Quan hệ cũ tái hợp giữa Cố Vũ và Phó Hoa Dục |
| **前男友** | bạn trai cũ | Mối quan hệ thời cấp 3 của hai nhân vật chính |
| **娱乐圈** | giới giải trí | Bối cảnh showbiz |
| **豪门世家** | hào môn thế gia | Giới thượng lưu, gia tộc tài phiệt |
| **大佬** | đại lão | Nhân vật quyền thế đỉnh cao (Phó Hoa Dục) |
| **总裁 / 傅总** | tổng tài / Tổng giám đốc Phó | Chức danh thương trường của Phó Hoa Dục |
| **经纪人** | người đại diện | Quản lý nghệ sĩ trong giới giải trí |
| **资源** | tài nguyên | Vai diễn, hợp đồng quảng cáo, show truyền hình |
| **热搜** | hot search | Từ khóa tìm kiếm nóng trên mạng xã hội |
| **营销号** | tài khoản marketing / blogger giải trí | Tài khoản tung tin, dẫn dắt dư luận |
| **狗仔** | paparazzi / tay săn ảnh | Phóng viên chuyên săn tin đời tư nghệ sĩ |
| **资本** | tư bản / giới đầu tư | Thế lực đứng sau chi phối dự án giải trí |
| **艺人合同 / 合约** | hợp đồng nghệ sĩ | Hợp đồng ký kết với công ty giải trí |
| **人设** | hình tượng / thiết lập nhân vật | Hình ảnh công chúng hoặc thiết lập trong nguyên tác |

> *(Khi Pre-scan các chương raw phát sinh tên công ty, tên phim, tên show, tên nhân vật phụ mới, Agent bổ sung trực tiếp vào `memory/glossary.json` và `memory/characters.json` theo quy trình Lorekeeper.)*

---

## ✍️ 4. PHONG CÁCH VĂN HỌC & SẮC THÁI BẢN DỊCH

1. **Nhịp điệu hiện đại, dí dỏm, sắc bén:**
   - Cố Vũ là mẫu công xuyên thư linh hoạt, đầu óc nhảy số nhanh, ngoài mặt giả vờ đứng đắn hoặc lươn lẹo lấy lòng đại lão nhưng nội tâm lắm trò, hài hước tự nhiên. Ngôn ngữ dịch cần trôi chảy, bắt nhịp khẩu ngữ hiện đại nhưng không lạm dụng từ lóng rác gây sượng.
2. **Khí chất lạnh lùng, thâm trầm của Cường Thụ:**
   - Phó Hoa Dục mang khí chất đại lão tổng tài cao lãnh, ít nói, áp lực mạnh mẽ nhưng lại âm thầm giữ chấp niệm với bạn trai cũ thời cấp 3. Lời thoại của hắn cần gãy gọn, dứt khoát, mang sức nặng uy quyền.
3. **Tương phản Hài hước — Ngọt sủng:**
   - Giữ vững sự tương phản giữa "nam phụ pháo hôi cố gắng né kịch bản" và "đại lão nhân vật chính công thực chất là bạn trai cũ đang chờ ngày tính sổ / nối lại tình xưa".

---

## 🔍 5. BỘ TIÊU CHUẨN KIỂM ĐỊNH QC 6 LỚP (6-LAYER QC AUDIT)

Mỗi chương dịch xong bắt buộc phải vượt qua đủ **6 lớp kiểm định** trước khi ghi nhận đạt chuẩn (`PASS`) và cập nhật `memory/`:

1. **Lớp 1 — Đối khớp Cấu trúc & Khoảng cách (`1:1 Alignment & \n\n`):**
   - Số đoạn `translation.md` bằng chính xác số đoạn `source.md` (sai lệch = `FAIL`).
   - Toàn bộ file dùng đúng `\n\n` giữa các đoạn, không dính dòng `\n`, không dư khoảng trắng đầu/cuối đoạn.
2. **Lớp 2 — Chuẩn Hóa Ngoặc Kép & Dấu Câu:**
   - 100% lời thoại trực tiếp dùng ngoặc kép cong `“...”`. Không còn sót `- `, `"..."`, `「...」`, `『...』`.
   - Câu hỏi phải kết thúc bằng `?` hoặc `?!`, dấu câu tiếng Việt chuẩn mực.
3. **Lớp 3 — Kiểm Định Đại Từ Ngôi Thứ 3 & Cấm Rò Rỉ Nội Tâm:**
   - Cố Vũ = **`anh`**, Phó Hoa Dục = **`hắn`**, Thụ nguyên tác = **`cậu`**.
   - Không có lỗi `anh - anh` hoặc `hắn - hắn` gây mơ hồ chủ thể trong cùng câu/đoạn.
   - Tuyệt đối không xuất hiện `tao`, `mày`, `ngươi` trong câu trần thuật hoặc độc thoại nội tâm ngoài ngoặc kép.
4. **Lớp 4 — Kiểm Định Xưng Hô Đối Thoại ("Đơn Tôn - Đơn Nghĩa" & Cặp `tao - mày`):**
   - Kiểm tra đúng giai đoạn quan hệ (trước hay sau mốc tái hợp): không có hiện tượng nhảy đại từ tự xưng (`tôi` ↔ `em`) trong cùng phân cảnh/giai đoạn.
   - Nếu có thoại cãi vã dùng `tao`, bắt buộc ngôi 2 phải là `mày`.
5. **Lớp 5 — Nhất Quán Thuật Ngữ (Glossary) & Tên Nhân Vật:**
   - Toàn bộ tên riêng, chức danh, thuật ngữ giới giải trí / hào môn / xuyên thư khớp 100% với `RULES.md`, `memory/characters.json` và `memory/glossary.json`.
   - Không sót chữ Hán thô chưa dịch hoặc từ convert Hán-Việt cứng nhắc.
6. **Lớp 6 — Trung Thành Nguyên Tác & Văn Phong (Zero Omission / Addition):**
   - Không bỏ sót câu, không tự bịa thêm tình tiết, không lặp từ/lỗi diễn đạt AI. Văn phong mượt mà, tự nhiên đúng chất đam mỹ hiện đại hài hước ngọt sủng.
