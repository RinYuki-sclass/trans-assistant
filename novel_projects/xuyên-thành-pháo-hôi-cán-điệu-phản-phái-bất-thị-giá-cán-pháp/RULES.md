# BỘ QUY CHUẨN DỊCH THUẬT & QUY TẮC BẮT BUỘC (TRANSLATION RULES)
## DỰ ÁN: XUYÊN THÀNH KẺ LÓT ĐƯỜNG TRỪ KHỬ PHẢN DIỆN, KHÔNG PHẢI LÀM KIỂU NÀY ĐÂU! (穿成炮灰干掉反派，不是这干法！)

> **Tác giả:** Lăng Thần Cản Cảo Linh Cảm Hảo (凌晨赶稿灵感好)  
> **Thể loại:** Đam mỹ, Hiện đại, Xuyên thư, Hệ thống, Chủ công, Song cường, Cứu rỗi, Hào môn thế gia, 1v1 Song khiết, Hỗ sủng, HE.  
> **Quy mô:** 173 chương (168 chương Chính văn + 5 chương Phiên ngoại).  
> **Thư mục dự án:** `novel_projects/xuyên-thành-pháo-hôi-cán-điệu-phản-phái-bất-thị-giá-cán-pháp`

---

## ⛔ PHẦN 1: QUY TẮC TỐI THƯỢNG (UNIVERSAL ZERO GOOGLE API KEY & ZERO PAUSE)

1. **Universal Zero Google API Key Mandate (Cấm Tuyệt Đối API Ngoài):**
   - Toàn bộ các công đoạn từ đọc `source.md`, pre-scan, dịch thuật sang tiếng Việt, kiểm định QC 6 lớp đến cập nhật `memory/`, `chapters_index.json` và `TOC.md` đều do AI Code Agent **tự thân thực hiện trực tiếp 100%**.
   - **TUYỆT ĐỐI CẤM** chạy bất kỳ script Python, batch file hay công cụ nào gọi API ngoài qua `GEMINI_API_KEY`, `GOOGLE_API_KEY` (như `google.genai`, `google-generativeai`, Vertex/Translate).
   - Mục tiêu: Triệt tiêu hoàn toàn lỗi 429 Resource Exhausted, 503 High Demand và bảo toàn 100% quota của người dùng.

2. **Zero Conversational Pause (Nguyên Tắc Tự Hành Liên Hoàn):**
   - Khi chạy chế độ tự hành liên hoàn theo batch, Agent **tuyệt đối không tự tạo điểm dừng** giữa các chương bằng các câu hỏi hoặc lời mời chào (như *"Hãy nhắn tiếp tục để tôi dịch tiếp..."*).
   - Agent phải chủ động nạp chương kế tiếp và thực thi xuyên suốt cho đến khi hoàn thành toàn bộ batch được giao hoặc chạm Circuit Breaker thực sự.

---

## 📖 PHẦN 2: BẢO TOÀN NGUYÊN TÁC & QUY CHUẨN ĐỊNH DẠNG (1:1 ALIGNMENT)

1. **Khớp Đoạn Tuyệt Đối 1:1 (1:1 Paragraph Alignment):**
   - Số lượng đoạn văn trong `translation.md` phải khớp chính xác **100%** (chênh lệch = 0) với số lượng đoạn văn trong `source.md`.
   - **Cấm** gộp nhiều đoạn ngắn thành một đoạn dài; **Cấm** chẻ một đoạn gốc thành nhiều đoạn rời rạc.
   - Không thêm thắt tình tiết ngoài nguyên tác, không bỏ sót bất kỳ câu chữ hay dòng văn nào.

2. **Khoảng Cách Đoạn Văn Chuẩn `\n\n`:**
   - Mọi đoạn văn trần thuật và lời thoại bắt buộc phải có đúng **1 dòng trống (`\n\n`)** ngăn cách.
   - Tuyệt đối không để dính dòng (`\n`).

3. **Dấu Thoại Chuẩn Ngoặc Kép Cong `“...”`:**
   - Toàn bộ lời thoại trực tiếp của nhân vật phải đặt trong cặp ngoặc kép cong tiếng Việt `“` và `”`.
   - Tuyệt đối không dùng gạch đầu dòng (`- `), dấu gạch ngang (`— `) hoặc ngoặc kép thẳng lập trình (`"..."`).

4. **Định Dạng Tag Hệ Thống 77 & Trạng Thái Đặc Thù:**
   - Bảng lựa chọn, thông báo hoặc cảnh báo của **Hệ thống 77** đặt trong ngoặc vuông `[...]`:
     - `[A. Cán điệu hắn / Giết chết hắn. (Xác suất thành công: Cực thấp)]`
     - `[B. Cảm hóa hắn. (Xác suất thành công: Cực cao, Lựa chọn mặc định)]`
     - `[C. Yêu hắn. (Lựa chọn ưu tiên của ký chủ, Hệ thống đề cử)]`
     - `[Hình phạt khi nhiệm vụ thất bại: Linh hồn bị xóa sổ hoàn toàn.]`
     - `[Đinh! Trói định thành công!]`
   - Dòng đối thoại trực tiếp dạng kịch bản của Hệ thống 77 giữ nguyên cấu trúc rõ ràng (ví dụ: `77: “...”` hoặc `[77: ...]` tùy theo cách ngắt đoạn gốc để đảm bảo 1:1).

---

## 👥 PHẦN 3: THIẾT LẬP NHÂN VẬT & NGUYÊN TẮC "ĐƠN TÔN - ĐƠN NGHĨA" XƯNG HÔ ĐỐI THOẠI

### 3.1. Bảng Nhân Vật Cốt Lõi & Ngôi 3 Trần Thuật

| Tên Chuẩn Việt | Tên Gốc | Ngôi 3 Trần Thuật | Vai Trò & Thiết Lập Chi Tiết |
| :--- | :--- | :---: | :--- |
| **Tần Mục** | 秦穆 | **hắn** | **Công chính** (Giả hoàn khố chân phong lưu phong phê công). Kiếp trước là đại phản diện từng ép thế giới tái khởi động nhiều lần. Xuyên vào vai pháo hôi si mê Khương Vân Hàn. Tính cách thong dong, sắc bén, ngông nghênh, thâm trầm và chiếm hữu. |
| **Giản Vân Trầm** | 简云沉 | **cậu** | **Thụ chính** (Cố chấp âm uất mỹ cường thảm thụ, đại phản diện nguyên tác). Con riêng không thể lộ diện của Khương gia, mang thù hận sâu sắc, bề ngoài lạnh lùng gai góc như rắn độc nhưng bên trong khát khao hơi ấm. |
| **Khương Vân Hàn** | 姜云寒 | **anh ta** | **Nam chính nguyên tác**. Thiếu gia chính thống của Khương gia, đối tượng nguyên thân Tần Mục từng si mê cuồng dại, đối thủ tranh đoạt của Giản Vân Trầm. Ngạo mạn, giả tạo. |
| **Hệ thống 77 (77)** | 系统77 | **nó / 77** | **Hệ thống nhiệm vụ** trói định với Tần Mục. Máy móc nhưng liên tục bị Tần Mục dắt mũi, sụp đổ vì ký chủ đi ngược kịch bản. |
| **Khương Đằng** | 姜腾 | **ông ta** | **Gia chủ Khương gia**, cha ruột của Giản Vân Trầm và Khương Vân Hàn. Thực dụng, tàn nhẫn, coi trọng lợi ích gia tộc. |
| **Giản Kim Bảo** | 简金宝 | **gã / hắn ta** | Nhân vật liên quan tới quá khứ của Giản Vân Trầm (xuất hiện/bị bắt ở giai đoạn sau, ch.141). |
| **Tần Chiêu** | 秦昭 | **anh ta / hắn ta** | Nhân vật liên quan tới bí mật thân phận của Tần Mục (xuất hiện ở giai đoạn sau, ch.146). |

---

### 3.2. Ma Trận Xưng Hô Đối Thoại "Đơn Tôn - Đơn Nghĩa" (Deterministic Single-Option)

> ⚠️ **NGUYÊN TẮC BẮT BUỘC:** Tuyệt đối **KHÔNG** để dạng đa lựa chọn tùy ý (`tôi / anh`, `tôi / em`) trong cùng một giai đoạn quan hệ. Mỗi nhân vật trong mỗi giai đoạn chỉ được dùng **DUY NHẤT 1 đại từ tự xưng (ngôi 1) + 1 đại từ gọi đối phương (ngôi 2)** đã chốt cứng dưới đây. Cấm triệt để hiện tượng nhảy xưng hô (Pronoun Flipping) giữa các câu hoặc các cảnh trong cùng giai đoạn.

| Cặp Giao Tiếp | Giai Đoạn & Mốc Chuyển Đổi | Người Nói | Tự Xưng (Ngôi 1) | Gọi Đối Phương (Ngôi 2) | Ghi Chú Ngữ Cảnh & Ngoại Lệ Duy Nhất |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **Tần Mục ↔ Giản Vân Trầm** | **Giai đoạn 1 (Ch. 001 – Ch. 065):**<br>Chạm trán, thăm dò, hợp tác ngầm & hiểu lầm thế thân | **Tần Mục** | **`tôi`** | **`cậu`** | Khi nghiêm túc/cảnh báo gọi thẳng tên **`Giản Vân Trầm`**. Khi trêu chọc có thể dùng danh xưng **`nhóc con`**, nhưng ngôi 1 **chốt cứng `tôi`**. |
| | | **Giản Vân Trầm** | **`tôi`** | **`anh`** | Khi giữ khoảng cách xã giao/mỉa mai gọi **`Tần thiếu`**. Khi giận dữ chất vấn gọi thẳng **`Tần Mục`**. Ngôi 1 **chốt cứng `tôi`**. |
| | **Mốc chuyển đổi (Ch. 066):**<br>Xác nhận tình cảm & Tỏ tình (*"Tôi thích anh / Anh thích em"*) | — | — | — | Sau màn bóc trần hiểu lầm thế thân (Ch. 051–052) và chính thức xác lập tình cảm tại Ch. 066, cả hai đồng loạt chuyển sang Giai đoạn 2. |
| | **Giai đoạn 2 (Ch. 066 – Ch. 173):**<br>Yêu đương, hỗ sủng, đối kháng thiên mệnh & Hôn nhân | **Tần Mục** | **`anh`** | **`em`** | Có thể gọi thân mật là **`Vân Trầm` / `bé con`**, nhưng ngôi 1 **chốt cứng `anh`**. |
| | | **Giản Vân Trầm** | **`em`** | **`anh`** | Khi làm nũng/sau kết hôn (từ Ch. 114–115) có thể gọi **`chồng`** theo nguyên tác, nhưng ngôi 1 **chốt cứng `em`**. |
| **Tần Mục ↔ Khương Vân Hàn** | **Xuyên suốt (Ch. 001 – Ch. 173):** | **Tần Mục** | **`tôi`** | **`cậu Khương`** | Lạnh nhạt, dứt khoát vạch ranh giới. Khi gằn giọng có thể gọi thẳng **`Khương Vân Hàn`**. |
| | | **Khương Vân Hàn** | **`tôi`** | **`Tần Mục`** | Ngỡ ngàng, khó chịu khi bị bơ đẹp. Ngôi 1 **chốt cứng `tôi`**. |
| **Tần Mục ↔ Hệ Thống 77** | **Xuyên suốt (Ch. 001 – Ch. 173):** | **Tần Mục** | **`ta`** | **`mi`** | Tư thế đại phản diện bề trên, thong dong chế giễu. Có thể gọi tên **`77`**, ngôi 1 **chốt cứng `ta`**. |
| | | **Hệ thống 77** | **`tôi`** | **`ký chủ`** | Máy móc, hoảng loạn khi kịch bản sụp đổ. Ngôi 1 **chốt cứng `tôi`**. |
| **Giản Vân Trầm ↔ Khương Vân Hàn** | **Xuyên suốt (Ch. 001 – Ch. 173):** | **Giản Vân Trầm** | **`tôi`** | **`Khương thiếu gia`** | Thù hận, mỉa mai, không nhượng bộ. (Nếu giả vờ hòa nhã trước mặt Khương Đằng mới gọi `anh`, nhưng ngôi 1 luôn là **`tôi`**). |

---

## 🎭 PHẦN 4: PHÂN ĐỊNH TUYỆT ĐỐI GIỮA TRẦN THUẬT VÀ LỜI THOẠI

1. **Ngôi 3 Trần Thuật (Tự sự của người kể chuyện):**
   - **Tần Mục:** Bắt buộc dùng **`hắn`**.
   - **Giản Vân Trầm:** Bắt buộc dùng **`cậu`**.
   - **Khương Vân Hàn:** Dùng **`anh ta`**.
   - **Khương Đằng:** Dùng **`ông ta`**.
   - **Hệ thống 77:** Dùng **`77`** hoặc **`nó`**.
   - Khi hai nhân vật nam (Tần Mục và Giản Vân Trầm) xuất hiện chung trong một đoạn miêu tả, luôn phân biệt rạch ròi **`hắn`** (Tần Mục) và **`cậu`** (Giản Vân Trầm) để tránh nhầm lẫn chủ thể hành động.

2. **Quy Tắc Cặp Xưng Hô `"tao - mày"` Trong Bối Cảnh Hiện Đại (Lời Thoại Trực Tiếp):**
   - Trong lời thoại trực tiếp (`“...”`), khi nhân vật phụ (côn đồ, kẻ thù, người nhà họ Khương/Giản) hoặc nhân vật chính trong cơn phẫn nộ tột độ tự xưng **`tao`** (ngôi 1), thì **BẮT BUỘC CHỈ ĐƯỢC GỌI NGƯỜI NGHE LÀ `mày`** (ngôi 2).
   - **TUYỆT ĐỐI CẤM** lai tạp, đá ngôi kiểu: `“Tao cảnh cáo anh/cậu...”`, `“Tao tha cho anh lần này...”`.
   - *Chuẩn xác:* `“Tao cảnh cáo mày...”`, `“Tao tha cho mày lần này...”`.

3. **CẤM ĐÁ NGÔI TRONG TRẦN THUẬT & ĐỘC THOẠI NỘI TÂM:**
   - **TUYỆT ĐỐI CẤM** đem đại từ đối thoại ngôi 1 / ngôi 2 (`mày`, `tao`, `ngươi`, `ta`) vào câu văn trần thuật ngôi 3 hoặc suy nghĩ nội tâm không đặt trong ngoặc kép.
   - *Sai phạm:* `Mày dựa vào cái thớ gì mà dám nhìn cậu như thế!`
   - *Chuẩn xác:* `Hắn dựa vào cái thớ gì mà dám nhìn cậu như thế!` hoặc `Gã dựa vào cái thớ gì mà dám nhìn cậu như thế!`

---

## 📚 PHẦN 5: BẢNG THUẬT NGỮ CHUẨN HÓA (GLOSSARY)

| Thuật Ngữ Gốc (CN) | Nghĩa Chuẩn / Hán Việt | Bản Dịch Tiếng Việt Chuẩn Xác | Ghi Chú Ngữ Cảnh |
| :--- | :--- | :--- | :--- |
| **穿书** | Xuyên thư | **xuyên thư / xuyên vào sách** | Dùng `xuyên thư` cho thuật ngữ hệ thống/meta, `xuyên vào sách` cho diễn giải tự nhiên. |
| **炮灰** | Pháo hôi | **kẻ lót đường / pháo hôi** | Dùng `kẻ lót đường` trong văn phong mượt mà, `pháo hôi` khi nhấn mạnh kịch bản hệ thống. |
| **反派** | Phản phái | **phản diện / đại phản diện** | Giữ nhất quán là `phản diện` (không lúc dùng phản phái, lúc dùng phản diện). |
| **干掉反派** | Cán điệu phản phái | **trừ khử phản diện / xử đẹp phản diện** | Tùy ngữ cảnh chơi chữ kép giữa "giết chết" và "làm tình" (chương 2: *Không phải làm kiểu này đâu!*). |
| **白月光** | Bạch nguyệt quang | **ánh trăng sáng** | Hạn chế dùng Hán-Việt thô "bạch nguyệt quang", ưu tiên `ánh trăng sáng`. |
| **替身** | Thế thân | **kẻ thế thân / người đóng thế** | Giản Vân Trầm từng hiểu lầm mình bị coi là kẻ thế thân của Khương Vân Hàn. |
| **私生子** | Tư sinh tử | **con riêng** | Thân phận của Giản Vân Trầm tại Khương gia. |
| **疯批** | Phong phê | **kẻ điên / điên cuồng** | Đặc trưng tính cách của Tần Mục; tránh dùng từ Hán-Việt thô "phong phê" trong chính văn. |
| **纨绔** | Hoàn khố | **công tử ăn chơi** | Vỏ bọc bề ngoài của nguyên thân Tần Mục. |
| **梦幻** | Mộng Huyễn | **quán bar Mộng Huyễn** | Địa điểm chạm trán đầu tiên ở Chương 1. |
| **主攻 / 强强** | Chủ công / Song cường | **chủ công / song cường** | Thuật ngữ thiết lập cốt truyện. |

---

## 🔍 PHẦN 6: BỘ TIÊU CHUẨN KIỂM ĐỊNH CHẤT LƯỢNG (QC 6 LỚP)

Mọi chương sau khi dịch xong, trước khi được đánh dấu `qc_approved` trong `meta.json`, bắt buộc phải vượt qua đủ **6 lớp kiểm định**:

1. **Lớp 1 - Paragraph Count Integrity (Khớp đoạn 1:1):** Số đoạn văn trong `translation.md` khớp chính xác 100% với `source.md` (chênh lệch = 0).
2. **Lớp 2 - Spacing Consistency (Khoảng cách chuẩn):** 100% các đoạn văn và lời thoại cách nhau đúng 1 dòng trống (`\n\n`), không tồn tại bất kỳ cặp đoạn nào dính liền (`\n`).
3. **Lớp 3 - Dialogue Punctuation (Chuẩn dấu thoại):** 100% lời thoại trực tiếp dùng ngoặc kép cong `“...”`, không dùng gạch đầu dòng hay ngoặc kép thẳng `"..."`.
4. **Lớp 4 - Pronoun & Perspective Consistency (Đơn Tôn - Đơn Nghĩa & Cấm đá ngôi):**
   - Ngôi 3 trần thuật chuẩn xác: Tần Mục = `hắn`, Giản Vân Trầm = `cậu`, Khương Vân Hàn = `anh ta`, Hệ thống 77 = `77 / nó`.
   - Xưng hô đối thoại tuân thủ tuyệt đối bảng Đơn Tôn - Đơn Nghĩa theo đúng giai đoạn (Ch. 001–065: `tôi - cậu` / `tôi - anh`; Ch. 066+: `anh - em`).
   - Cặp `tao - mày` đồng bộ 100%, không đem đại từ đối thoại vào trần thuật ngôi 3.
5. **Lớp 5 - Translation Completeness & De-AI Polish (Đủ ý & Văn phong thuần Việt):** Không bỏ sót câu, không bịa/thêm thắt tình tiết, loại bỏ văn phong convert thô và cụm từ máy móc AI, giữ đúng thần thái sắc bén của Tần Mục và nét quật cường của Giản Vân Trầm.
6. **Lớp 6 - Zero External API Compliance:** Xác nhận 100% công việc do AI Code Agent tự thân thực thi, không sử dụng bất kỳ API key bên ngoài nào.
