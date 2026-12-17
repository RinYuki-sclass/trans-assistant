# AGENTS.md - WORKSPACE CODING & TRANSLATION AGENT GUIDELINES

Tài liệu này xác định các quy tắc cốt lõi áp dụng cho AI Code Agent (Antigravity IDE) khi làm việc trong **TOÀN BỘ SOURCE** của workspace `trans-assistant`.

---

## ⛔ QUY TẮC TỐI THƯỢNG: TOÀN BỘ SOURCE KHÔNG DÙNG GOOGLE API KEY (UNIVERSAL ZERO GOOGLE API KEY MANDATE)

> 🚨 **QUY TẮC BẮT BUỘC ÁP DỤNG CHO TOÀN BỘ SOURCE:**  
> Mọi mệnh lệnh từ người dùng gửi tới Coding Agent (ví dụ: *"dịch"*, *"dịch tiếp"*, *"chạy đi"*, *"tiếp tục"*, *"liên hoàn"*, *"chạy batch"*, *"OCR manhwa"*, *"soát lỗi QC"*, *"pre-scan"*, v.v.):
> 
> 1. **AI Code Agent BẮT BUỘC PHẢI TỰ THÂN THỰC HIỆN TRỰC TIẾP:**
>    - Agent tự đọc nội dung thô (`source.md`, raw text, ảnh manhwa trong `slices/`, tài liệu dự án) bằng các công cụ đọc file (`view_file`).
>    - Agent tự phân tích ngữ cảnh, đối chiếu quy chuẩn nhân vật / xưng hô trong `AGENTS.md` của từng dự án hoặc `memory/`.
>    - Agent trực tiếp biên dịch, OCR, phân tích, sinh văn bản tiếng Việt chuẩn xác, mượt mà, văn phong sắc bén, bảo toàn 1:1 số đoạn và đúng khoảng cách `\n\n`.
>    - Agent trực tiếp lưu file kết quả (`translation.md`, `qc_report.md`, `meta.json`, `timeline.json`) bằng `write_to_file`.
> 
> 2. **TUYỆT ĐỐI CẤM GỌI TOOL / SCRIPT BÊN NGOÀI THÔNG QUA GOOGLE API KEY TRÊN TOÀN SOURCE:**
>    - ❌ **CẤM:** Tuyệt đối không chạy bất kỳ script Python, batch file hay công cụ nào gọi API ngoài qua `GEMINI_API_KEY`, `GOOGLE_API_KEY` (như thư viện `google.genai`, `google-generativeai`, Google Cloud vertex/translate).
>    - ❌ **LÝ DO:** Tránh triệt để phát sinh lỗi **429 Resource Exhausted** (hạn mức RPM/TPM), tránh lỗi **503 High Demand** làm gián đoạn công việc, và bảo toàn 100% quota/credit của người dùng.
>    - AI Agent sở hữu năng lực thấu hiểu ngữ cảnh lớn và văn phong tốt nhất, do đó Agent tự thực thi đem lại chất lượng tối ưu và ổn định tuyệt đối.

---

## 📖 CÁC QUY CHUẨN ĐỊNH DẠNG & VĂN PHONG TIỂU THUYẾT & MANHWA

1. **Khoảng cách đoạn văn chuẩn `\n\n`:**
   - Mọi đoạn văn trần thuật hoặc lời thoại bắt buộc phải có đúng 1 dòng trống (`\n\n`) ngăn cách.
   - Tuyệt đối không để dính dòng (`\n`).

2. **Dấu ngoặc kép chuẩn `“...”`:**
   - Lời thoại tiểu thuyết sử dụng ngoặc kép cong tiếng Việt `“...”`, không dùng gạch đầu dòng `-`.

3. **Bảo toàn 100% nguyên tác (1:1 Paragraph Alignment):**
   - Số đoạn văn tiếng Việt phải khớp chính xác 1:1 với số đoạn văn gốc. Không tự gộp hoặc chẻ đoạn.

4. **Nguyên tắc Tự Hành Liên Hoàn - Cấm Bẫy Dừng Hội Thoại (Zero Conversational Pause):**
   - Khi chạy chế độ tự hành (auto pilot / continuous batch), Agent tuyệt đối **không tự tạo điểm dừng** giữa các chương bằng các câu chat như *"Bạn chỉ cần nhắn 'tiếp tục' hoặc 'dịch tiếp'..."* hay *"Kế hoạch batch tiếp theo... hãy nhắn để tiếp tục"*.
   - Agent phải chủ động gọi tool nạp chương kế tiếp và thực thi tiếp tục không gián đoạn cho đến khi hoàn thành toàn bộ batch được giao hoặc gặp Circuit Breaker.

5. **Quản lý Đại từ & Nhân vật (Pronoun Binding):**
   - Tuân thủ nghiêm ngặt ma trận đại từ của từng dự án trong `novel_projects/<slug>/AGENTS.md` và `.agents/rules/novel_pronoun_conventions.md`.

6. **Nguyên tắc "Đơn Tôn - Đơn Nghĩa" Xưng Hô Đối Thoại (Deterministic Single-Option Pronoun Mandate):**
   - **TUYỆT ĐỐI CẤM** để đại từ tự xưng (ngôi 1) hoặc danh xưng gọi đối phương (ngôi 2) ở dạng đa lựa chọn tùy ý (như `tôi / em`, `tôi / ta`, `anh / ta`) trong cùng một giai đoạn quan hệ.
   - Bắt buộc chốt duy nhất **1 ĐẠI TỪ TỰ XƯNG CỐ ĐỊNH** cho mỗi nhân vật trong mỗi giai đoạn (ví dụ: giai đoạn đầu mới quen chốt cứng `tôi`, khi yêu đương chốt cứng `em`).
   - Cấm triệt để hiện tượng nhảy xưng hô tự xưng (Pronoun Flipping): Cảnh trước vừa xưng `em`, cảnh sau lại xưng `tôi` với cùng một người nghe, hoặc câu trước xưng `tôi`, câu sau tự xưng `em`.
   - Nếu có sự thay đổi xưng hô theo biến chuyển tình cảm hoặc rớt áo giáp, bắt buộc phải có mốc chương / sự kiện cụ thể được ghi nhận rõ trong `AGENTS.md`, `RULES.md` và `memory/relationships.json`.

7. **Phân định tuyệt đối giữa Lời thoại trực tiếp vs Trần thuật / Độc thoại nội tâm & Cặp xưng hô hiện đại:**
   - **Lời thoại trực tiếp trong ngoặc kép `“...”`:** Tuân thủ ngữ cảnh cảm xúc của nhân vật (khi phẫn nộ, chửi bới có thể dùng `“mày - tao”`, `“ngươi - ta”` theo quy chuẩn từng dự án).
   - **Quy tắc cặp xưng hô "tao - mày" trong bối cảnh hiện đại:**
     - Trong bối cảnh hiện đại (đô thị, showbiz, vườn trường, hào môn...), khi nhân vật trong lời thoại đối thoại trực tiếp (`“...”`) tự xưng là **"tao"** (ngôi 1), thì **BẮT BUỘC CHỈ ĐƯỢC GỌI NGƯỜI NGHE LÀ "mày"** (ngôi 2: cặp xưng hô đồng bộ `tao - mày`).
     - **TUYỆT ĐỐI CẤM** hiện tượng lai tạp, đá ngôi: Xưng `tao` nhưng lại gọi người nghe là `anh`, `cậu`, `hắn`, `ngươi`, `ông`, `chú`, `cô`, v.v.
     - *Ví dụ sai:* `“Tao cảnh cáo anh/cậu...”`, `“Tao nói cho các người biết...”`, `“Tao tha cho anh lần này...”`.
     - *Ví dụ đúng:* `“Tao cảnh cáo mày...”`, `“Tao nói cho tụi mày biết...”`, `“Tao tha cho mày lần này...”`.
   - **Trần thuật / Độc thoại nội tâm không ngoặc kép:** **TUYỆT ĐỐI CẤM** đem đại từ đối thoại ngôi 2/ngôi 1 (`mày`, `tao`) vào câu trần thuật hoặc suy nghĩ nội tâm ngôi 3, tránh gây hiện tượng "đá ngôi" phi logic.
   - *Ví dụ sai:* `Mày dựa vào cái thớ gì mà dám ghét cậu chứ!` (lẫn lộn `mày` ngôi 2 và `cậu` ngôi 3).
   - *Ví dụ đúng chuẩn ngôi 3:* `Hắn dựa vào cái thớ gì mà dám ghét cậu chứ!`

8. **Định dạng thoại Manhwa & Quy tắc Dấu câu:**
   - Tuân thủ cấu trúc `[Người nói/narrator]` kèm KR: và câu dịch VI theo đúng [.agents/rules/manhwa_translation.md](file:///d:/Nhung/trans-tool/.agents/rules/manhwa_translation.md).
   - **Quy tắc Dấu hỏi chấm cho câu hỏi (Question Mark Mandate):** Nếu raw gốc tiếng Hàn không có dấu `?`, nhưng câu dịch tiếng Việt là câu hỏi / câu nghi vấn thì **BẮT BUỘC KẾT THÚC ĐUÔI BẰNG DẤU `?`** (hoặc `?!`). Tuyệt đối không để câu hỏi kết thúc bằng dấu chấm hay câu trần thuật cụt lủn.

9. **Kiến Trúc Subagent Song Song Tiết Kiệm Token (Token-Efficient Mini-Batch Architecture):**
   - Khi chạy batch lớn, Orchestrator gom **3–5 chương liên tiếp / 1 Worker Subagent** (chạy song song 2–3 worker, ưu tiên `flash` cho chương chuẩn và `inherit`/`pro` cho chương phức tạp) để đọc `AGENTS.md` 1 lần, tránh khởi động lại context nhiều lần.
   - Worker chỉ đọc `source.md` và ghi `translation.md` (không tạo `qa_clarifications.md`, `qc_report.md` thừa hay tự chạy script kiểm tra lẻ từng chương); cấm ghi file dùng chung để chống Race Condition.
   - Main Orchestrator chạy **1 script Python tổng hợp** để kiểm tra 1:1, quét lỗi Mục 13, sinh `meta.json` và đồng bộ `timeline.json`, `chapters_index.json`, `TOC.md` cho cả đợt rồi nạp tiếp đợt mới.

10. **Quy tắc Bắt buộc Đổi Tên Truyện Thuần Việt Khi Thêm Mới vào Novel Project (Pure Vietnamese Novel Titling Mandate):**
   - **BẮT BUỘC CHUYỂN ĐỔI TÊN THUẦN VIỆT NGAY KHI KHỞI TẠO:** Mỗi khi thêm mới, cào raw (crawl), hoặc khởi tạo bất kỳ dự án tiểu thuyết nào trong thư mục `novel_projects/` (hay trong danh sách theo dõi, trackers), Agent **BẮT BUỘC PHẢI DỊCH VÀ CHUYỂN ĐỔI TÊN TRUYỆN SANG TIẾNG VIỆT THUẦN THỤC, MƯỢT MÀ, TỰ NHIÊN VÀ DỄ HIỂU**.
   - **TUYỆT ĐỐI CẤM ĐỂ TÊN CONVERT HÁN VIỆT THÔ HOẶC NGỮ PHÁP TIẾNG TRUNG:**
     - ❌ **CẤM:** Tuyệt đối không giữ nguyên tên phiên âm Hán-Việt ngô nghê, giữ từ nối/ngữ pháp tiếng Trung (như: *"Công liễu na cá..."*, *"Hoán cá tân lão bà..."*, *"Cánh thị luyến ái não"*, *"Đích phát tiểu hữu thoại yếu thuyết"*, *"Tằng vi... đản hạ nhất tử"*, *"Oan chủng công tha..."*, *"Nhượng... hoài tử hậu"*, *"Kháo mại manh công lược..."*, *"Cán điệu... bất thị giá cán pháp"*, *"Nhất thai tam bảo sinh bất đình"*, *"Nhật nhật tưởng sát ngã"*, v.v.).
     - ❌ **CẤM:** Không để các từ lóng Hán-Việt gây khó hiểu cho độc giả đại chúng: *"cơ kiến"* (đổi thành **"khai khẩn / lập quốc / xây dựng đế quốc"**), *"khoái xuyên/mau xuyên"* (đổi thành **"[Xuyên Nhanh]"**), *"cá mặn"* (đổi thành **"lười biếng / nằm phơi"**), *"phong phê"* (đổi thành **"điên cuồng / điên rồ"**), *"thoái biến ký"* (đổi thành **"nhật ký lột xác"**), *"thủ sách"* (đổi thành **"cẩm nang"**), *"cường thủ hào đoạt"* (đổi thành **"cưỡng ép chiếm đoạt"**), *"bạch nguyệt quang"* (đổi thành **"ánh trăng sáng"**), *"đặc trợ"* (đổi thành **"trợ lý"**), *"phối giác"* (đổi thành **"nhân vật phụ / kẻ làm nền"**).
     - 💡 **NGOẠI LỆ THUẬT NGỮ THỂ LOẠI (TANG THI):** Thuật ngữ **"tang thi"** (丧尸) trong truyện mạt thế **VẪN ĐƯỢC GIỮ NGUYÊN "TANG THI"** vì đây là thuật ngữ kinh điển, phổ biến và quen thuộc trong cộng đồng đọc truyện (không ép đổi thành "xác sống").
     - *Ví dụ sai:* `Công Liễu Na Cá Trực Nam Long Ngạo Thiên` $\rightarrow$ *Ví dụ chuẩn:* `Bẻ Cong Tên Trai Thẳng Long Ngạo Thiên Kia`.
     - *Ví dụ sai:* `Hoán Cá Tân Lão Bà Tẩm Ma Liễu?` $\rightarrow$ *Ví dụ chuẩn:* `Đổi Vợ Mới Thì Đã Sao? [Trọng Sinh]`.
     - *Ví dụ sai:* `Long Ngạo Thiên Cánh Thị Luyến Ái Não?!` $\rightarrow$ *Ví dụ chuẩn:* `Hóa Ra Long Ngạo Thiên Lại Là Kẻ Lụy Tình?!`.
     - *Ví dụ chuẩn giữ tang thi:* `Bạn Trai Tang Thi Của Tôi` (giữ nguyên *Tang Thi*).
     - *Ví dụ sai:* `Cơ Kiến Vương Tọa` $\rightarrow$ *Ví dụ chuẩn:* `Ngai Vàng Khai Khẩn Lập Quốc`.
   - **BẢO TỒN NGUYÊN TÁC ĐÚNG VỊ TRÍ:**
     - Tên truyện thuần Việt được dùng làm trường `"title"` chính thức trong `config.json`, tiêu đề H1 trong `AGENTS.md` và `TOC.md`.
     - Tên tiếng Trung nguyên bản bắt buộc phải được lưu tại trường `"chinese_title"` trong `config.json`, và ghi chú mở ngoặc `(<Tên tiếng Trung>)` tại `AGENTS.md` và `TOC.md` để phục vụ tra cứu và đối chiếu.

11. **Quy tắc Thu thập & Trình bày Văn án Đầy Đủ Chuẩn RIDI (RIDI Full Synopsis & Metadata Mandate):**
    - Khi thêm hoặc cập nhật các tác phẩm tiểu thuyết Hàn Quốc (RIDI Books) vào `novel_projects/`, Agent **BẮT BUỘC PHẢI THU THẬP VÀ BẢO TOÀN TRỌN VẸN 5 THÀNH PHẦN METADATA** theo đúng [.agents/rules/ridi_novel_synopsis_rules.md](file:///d:/Nhung/RIDI/trans-assistant/.agents/rules/ridi_novel_synopsis_rules.md):
      1. **Từ khóa tác phẩm (키워드):** Thể loại, thiết lập Công, thiết lập Thụ.
      2. **Gợi ý thưởng thức (이럴 때 보세요):** Cảm xúc chủ đạo cho độc giả.
      3. **Giới thiệu nhân vật chính (등장인물):** Hồ sơ Công & Thụ (tên, thân phận, năng lực, tính cách, tình cảm).
      4. **Nội dung tác phẩm (작품 소개 / 줄거리):** Câu hook mở đầu và toàn bộ cốt truyện trần thuật không cắt xén.
      5. **Trích đoạn tâm đắc (공감 글귀):** Đoạn trích dẫn đối thoại đắt giá nhất.
    - Toàn bộ nội dung văn án chuẩn mực này phải được lưu vào trường `"description"` trong `config.json` để phục vụ việc xem nhanh qua Popup Dialog Văn án trên giao diện Web, đồng thời lưu trữ vào `AGENTS.md` và khởi tạo sẵn hồ sơ Công/Thụ trong `memory/characters.json`.

12. **Quy tắc Tự động Thu thập Ảnh Bìa & Trạng thái Khởi tạo Novel Project (Cover Image & Initialization Mandate):**
    - **Tự động lưu ảnh bìa (`cover_url`):**
      - Đối với truyện RIDI: Trích xuất Book ID từ URL và tự động nạp cấu trúc CDN chất lượng cao: `https://img.ridicdn.net/cover/<book_id>/xxlarge` vào trường `"cover_url"` trong `config.json`.
      - Đối với truyện offline hoặc nguồn khác: Cho phép nạp file ảnh local bằng cách đặt tên file là `cover.jpg`, `cover.png` hoặc `cover.webp` ngay tại thư mục gốc của project (`novel_projects/<slug>/cover.<ext>`). Giao diện sẽ tự động quét và hiển thị lên Thẻ Kệ Sách và Popup Văn Án.
    - **Trạng thái Thư viện & Quyền tự đánh dấu (`is_completed`, `is_dropped`):**
      - Trường `"is_completed"` biểu thị **tiến độ đọc thực tế ngoài đời do chính người dùng tự đánh dấu thủ công** (qua giao diện Web), **TUYỆT ĐỐI KHÔNG phải tiến độ dịch thuật** hay trạng thái hoàn thành của bản raw.
      - Khi thêm mới, crawl hoặc sau khi dịch/QC xong 100% một dự án tiểu thuyết, Agent **BẮT BUỘC GIỮ MẶC ĐỊNH**: `"is_completed": false` và `"is_dropped": false` để truyện luôn hiển thị trong tab chính **"📚 Đang Theo Dõi"**.
      - Tuyệt đối không tự ý set `"is_completed": true` (kể cả khi khởi tạo mới hay khi dịch xong toàn bộ chương), trừ khi người dùng chủ động yêu cầu.
    - **Chuẩn hóa ngôn ngữ gốc (`source_lang`):**
      - Mọi project bắt buộc phải có giá trị `"source_lang"` rõ ràng (`"Korean"`, `"Chinese"`, v.v.) để bộ lọc Quick Pills trên web hoạt động chính xác 100%.

13. **Quy tắc Cấm Đệm Đuôi Cảm Thán / Trợ Từ Tình Thái Thừa Trong Văn Tự Sự (Anti-Modal Tail Spam in Narrative Mandate):**
    - **NGHIÊM CẤM LẠM DỤNG TRỢ TỪ CUỐI CÂU TRONG TỰ SỰ:** Trong toàn bộ câu văn trần thuật / dẫn chuyện (ngoài dấu ngoặc kép hội thoại `“...”`), **TUYỆT ĐỐI CẤM** thói quen dịch nô theo trợ từ cuối câu gốc (`了`, `而已`, `罢了`, `掉了` của tiếng Trung; `-버렸다`, `-고 말았다`, `-뿐이었다`, `-었다` của tiếng Hàn) dẫn đến spam dày đặc các đuôi cảm thán / tình thái ở cuối câu như: **`“... mà thôi.”`**, **`“... rồi.”`**, **`“... thôi.”`**, **`“... mất thôi.”`**, **`“... mất rồi.”`**, **`“... mất.”`**.
    - **Quy chuẩn kết câu tự sự đanh gọn (Clean Narrative Ending):**
      - Câu trần thuật mô tả hành động, trạng thái, bối cảnh, tâm lý phải kết thúc dứt khoát bằng động từ, tính từ hoặc vị ngữ thực chất, lược bỏ toàn bộ trợ từ đệm đuôi vô nghĩa.
      - Khi câu đã có từ giới hạn ở đầu/giữa vế như *“chỉ”*, *“chỉ là”*, *“chẳng qua”*, **bắt buộc bỏ hẳn** đuôi *“mà thôi”* / *“thôi”* ở cuối câu.
      - *Ví dụ sai:* `Ánh đèn vụt tắt mất rồi.` / `Cánh cửa đã khóa chặt mất.` $\rightarrow$ *Ví dụ chuẩn:* `Ánh đèn vụt tắt.` / `Cánh cửa đã khóa chặt.`
      - *Ví dụ sai:* `Đó chỉ là cái cớ rẻ tiền mà thôi.` / `Anh chỉ lặng lẽ đứng nhìn thôi.` $\rightarrow$ *Ví dụ chuẩn:* `Đó chẳng qua chỉ là cái cớ rẻ tiền.` / `Anh chỉ lặng lẽ đứng nhìn.`
      - *Ví dụ sai:* `Cứ thế này cậu sẽ gục ngã mất thôi.` / `Hắn đã rời đi từ lâu rồi.` $\rightarrow$ *Ví dụ chuẩn:* `Cứ tiếp tục thế này, cậu ắt sẽ gục ngã.` / `Hắn đã rời đi từ lâu.`
    - **Ranh giới áp dụng & Ngoại lệ hợp lệ:**
      - **Cắt giảm 90–95% trợ từ đuôi trong văn tự sự:** Không bao giờ để 2 câu/đoạn gần nhau cùng kết thúc bằng trợ từ tình thái. Chỉ giữ lại tối đa 1–2 lần/chương ở dòng **độc thoại nội tâm trực tiếp** thật sự cao trào (như suy nghĩ đặt trong ngoặc đơn `‘...’`).
      - **Lời thoại trực tiếp (`“...”`):** Nhân vật đối thoại được phép dùng trợ từ cuối câu tự nhiên theo khẩu ngữ và cá tính (nhưng tránh lặp máy móc câu nào cũng đệm *“rồi”* / *“thôi”*).
      - **Động từ thực nghĩa `“mất”`:** Giữ nguyên khi `“mất”` mang nghĩa thực (thất lạc, qua đời, tiêu biến, tốn kém — ví dụ: *“biến mất”*, *“mất tích”*, *“đánh mất cơ hội”*, *“mất ý thức”*), phân biệt rõ với hư từ cảm thán cuối câu (*“quên mất.”*, *“vỡ tan mất.”*).

14. **Quy trình Khởi tạo Dự án Tiểu thuyết Khi Có Lệnh `init <tên truyện>` (Novel Init Workflow):**
    - Khi người dùng nhắn **`init <tên truyện>`** (hoặc `init + <tên truyện>`), Agent **BẮT BUỘC** thực hiện tuần tự đầy đủ 3 bước theo đúng [.agents/rules/novel_init_workflow.md](file:///d:/Nhung/RIDI/trans-assistant/.agents/rules/novel_init_workflow.md):
      1. **Thêm truyện vào `novel_projects/<slug>/`:** Khởi tạo cấu trúc chuẩn (`config.json`, `AGENTS.md`, `TOC.md`, `chapters_index.json`, `chapters/`, `memory/`), chuẩn hóa tên thuần Việt (Mục 10), thu thập văn án (Mục 11), ảnh bìa & trạng thái mặc định `"is_completed": false`, `"is_dropped": false` (Mục 12).
      2. **Lấy hết Raw:** Thu thập toàn bộ chương raw vào `chapters/ch_xxx/source.md` và đồng bộ `chapters_count`, `chapters_index.json`, `TOC.md`.
      3. **Lập Plan và Rules:** Đọc văn án + các chương đầu để lập quy chuẩn nhân vật/xưng hô/glossary vào `novel_projects/<slug>/AGENTS.md`, `.agents/rules/<slug>.md`, `memory/` và lập kế hoạch dịch thuật tại `novel_projects/<slug>/PLAN.md`. Sau khi hoàn tất 3 bước thì báo cáo gọn để chờ lệnh dịch.

