# 🗺️ KẾ HOẠCH TRIỂN KHAI DỊCH THUẬT (PLAN)
## SAU KHI TRỌNG SINH, KẺ PHẢN DIỆN THÀNH ĐÔI VỚI NAM CHÍNH LONG NGẠO THIÊN (《反派重生后和龙傲天男主HE了》)

> **Tác giả:** Tuyền Tư Trà (泉思茶)  
> **Slug dự án:** `phan-phai-trong-sinh-hau-hoa-long-ngao-thien-nam-chu-he-lieu`  
> **Quy mô dự án:** 102 chương (theo `config.json`)  
> **Trạng thái hiện tại:** Đã khởi tạo `config.json`, `AGENTS.md`, `RULES.md`, `PLAN.md`, `TOC.md`, `memory/` — **Chưa nạp raw** (thư mục `chapters/` hiện đang trống).  
> **Nguồn raw:** JJWXC (`https://www.jjwxc.net/onebook.php?novelid=7889341`) & 52shuku (`https://www.52shuku.net/chongsheng/07_b/bjA19.html`)

---

## 🎯 1. MỤC TIÊU CỐT LÕI

1. **Chất lượng văn phong:**
   - Lột tả trọn vẹn màn đối đầu ngầm hài hước giữa công trà xanh tâm cơ giả thỏ ăn hổ (**Liễu Ngộ Ngôn**) và thụ Long Ngạo Thiên chiến lực đỉnh cao nhưng sa điêu nhan khống (**Lăng Phi Độ**).
   - Giữ vững nhịp điệu tiên hiệp tu chân sảng văn: dứt khoát, uy lực trong các màn đoạt cơ duyên, chiến đấu bí cảnh và duyên dáng, ngọt ngào khi lật bài thành đôi.
2. **Kỷ luật kỹ thuật & quy trình:**
   - Tuân thủ tuyệt đối **Universal Zero Google API Key Mandate** (không dùng API ngoài) và **Zero Conversational Pause** (tự hành liên hoàn hết batch).
   - Tuân thủ 100% `RULES.md`: 1:1 Paragraph Alignment, `\n\n`, ngoặc kép cong `“...”`, trần thuật tách bạch **`y` (Liễu Ngộ Ngôn)** – **`hắn` (Lăng Phi Độ)**, và kiểm định đủ **6 lớp QC**.

---

## 📥 2. BƯỚC 0: CHUẨN BỊ & NẠP DỮ LIỆU RAW (PRE-FLIGHT RAW INGESTION)

Vì thư mục `chapters/` hiện chưa có dữ liệu thô, **Bắt buộc hoàn thành Bước 0 trước khi chạy Batch 1**:

1. **Thu thập & Làm sạch Raw:**
   - Tải/nạp toàn bộ 102 chương raw tiếng Trung từ nguồn hợp lệ (`52shuku` hoặc `jjwxc`).
   - Loại bỏ thẻ HTML thừa, dòng quảng cáo trang web, watermark chuyển đổi ký tự, chuẩn hóa ngắt đoạn.
2. **Phân tách Thư mục Chương:**
   - Tạo cấu trúc `chapters/ch_001/source.md` đến `chapters/ch_102/source.md`.
   - Đảm bảo mỗi `source.md` có dòng tiêu đề chương rõ ràng và các đoạn văn sạch để khớp 1:1 khi dịch.
3. **Đồng bộ `TOC.md` & Pre-scan Khởi động:**
   - Cập nhật tên đầy đủ 102 chương vào `TOC.md`.
   - Chạy `novel-prescan-extractor` trên 3–5 chương đầu để chốt chính xác tên tông môn, vai vế sư huynh–sư đệ hay đồng môn ngang hàng của Giai đoạn 1 trong `RULES.md` và `memory/`.

---

## 🔄 3. QUY TRÌNH 4 PHA TỰ HÀNH (4-PHASE AUTONOMOUS PIPELINE)

Mỗi chương (hoặc mỗi đợt Worker Subagent chạy song song) thực hiện khép kín theo 4 pha:

```mermaid
flowchart LR
    P1["Phase 1: Pre-scan<br/>(novel-prescan-extractor)"] --> P2["Phase 2: Dịch 1:1<br/>(novel-chunk-translator)"]
    P2 --> P3["Phase 3: QC 6 Lớp<br/>(novel-qc-auditor)"]
    P3 --> P4["Phase 4: Đồng bộ & Xuất bản<br/>(lorekeeper + publisher)"]
```

- **Phase 1 — Pre-scan:** Trích xuất nhân vật mới, địa danh, bí cảnh, cảnh giới, đối chiếu với `memory/` và kiểm tra mốc chuyển đổi xưng hô theo `RULES.md`.
- **Phase 2 — Dịch thuật trực tiếp (Zero API Key):** Agent tự đọc `source.md`, dịch 1:1 sang `chapters/ch_xxx/translation.md` với khoảng cách `\n\n` và ngoặc kép `“...”`. Khi chạy batch lớn, Main Orchestrator có thể điều phối nhiều Worker Subagent chạy song song độc lập trên từng `chapters/ch_xxx/` (tuyệt đối không ghi đè file dùng chung).
- **Phase 3 — Kiểm định QC 6 lớp:** Chạy rà soát đủ 6 lớp theo `RULES.md` (Cấu trúc 1:1, Dấu câu `“...”`, Đại từ `y`/`hắn` & đối thoại Đơn Tôn - Đơn Nghĩa, Thuật ngữ, Trung thực nguyên tác, Văn phong De-AI). Nếu phát hiện lỗi thì sửa trực tiếp đến khi **PASS 100%**.
- **Phase 4 — Đồng bộ Bộ nhớ & Nối tiếp:** Main Orchestrator gom kết quả, cập nhật `memory/characters.json`, `memory/glossary.json`, `memory/relationships.json`, `memory/timeline.json` và trạng thái trong `TOC.md`, sau đó tự động chuyển sang chương/batch kế tiếp.

---

## 🚀 4. LỘ TRÌNH CHIA BATCH DỊCH (102 CHƯƠNG)

Dựa trên `chunk_size: 20` trong `config.json`, kết hợp chia nhỏ đợt mở màn để khóa chuẩn văn phong và xưng hô:

| Đợt chạy (Batch) | Phạm vi chương | Trọng tâm nội dung & Mục tiêu kỹ thuật | Trạng thái |
| :--- | :--- | :--- | :---: |
| **Batch 0** | Chuẩn bị (Ch. 1 – 102) | Crawl/nạp raw vào `chapters/ch_001` – `ch_102`, cập nhật `TOC.md`, Pre-scan Chương 1–5 khóa xưng hô Giai đoạn 1 | Chờ thực hiện |
| **Batch 1** | Chương 1 – 10 | Khởi động & Khóa văn phong: Liễu Ngộ Ngôn trọng sinh, tiếp cận Lăng Phi Độ, thiết lập tông môn & cặp xưng hô Giai đoạn 1 | Chờ raw |
| **Batch 2** | Chương 11 – 30 | Tuyến đồng môn, khảo nghiệm tu luyện, tranh đoạt cơ duyên đầu; bổ sung đầy đủ thuật ngữ tông môn & cảnh giới vào `memory/glossary.json` | Chờ raw |
| **Batch 3** | Chương 31 – 50 | Cao trào giữa truyện: tiến vào bí cảnh, va chạm thế lực và những màn "giả thỏ ăn hổ" đẩy cao cảm xúc nhan khống của Lăng Phi Độ | Chờ raw |
| **Batch 4** | Chương 51 – 70 | **Mốc chuyển đổi quan trọng:** Lật bài trong bí cảnh, công đè bẹp thụ, xác lập thế chủ động & quan hệ Đạo lữ (cập nhật `relationships.json` & `timeline.json`, chuyển sang xưng hô Giai đoạn 2) | Chờ raw |
| **Batch 5** | Chương 71 – 90 | Tuyến cao trào hậu kỳ: đồng hành giải quyết âm mưu tu chân giới, duy trì nhất quán xưng hô Giai đoạn 2 và hệ thống cảnh giới cao | Chờ raw |
| **Batch 6** | Chương 91 – 102 | Đại kết cục chính văn & phiên ngoại (nếu có); tổng rà soát nhất quán toàn bộ 102 chương và hoàn tất `TOC.md` | Chờ raw |

---

## ✅ 5. CHECKLIST NGHIỆM THU MỖI CHƯƠNG

Trước khi đánh dấu `[Đã dịch - PASS QC]` trong `TOC.md`, mỗi chương bắt buộc hoàn tất 6 bước kiểm tra:
1. `[ ]` **1:1 Alignment & `\n\n`:** Số đoạn `translation.md` = số đoạn `source.md`; không dính dòng, không rác raw.
2. `[ ]` **Định dạng thoại & dấu câu:** 100% lời thoại trong `“...”`, không gạch đầu dòng `-`, câu hỏi có `?` hoặc `?!`.
3. `[ ]` **Đại từ trần thuật:** Liễu Ngộ Ngôn = **`y`**, Lăng Phi Độ = **`hắn`**, không đá ngôi, không dùng `anh`/`cậu`.
4. `[ ]` **Xưng hô đối thoại:** Đúng 1 cặp cố định theo Giai đoạn 1 hoặc Giai đoạn 2 trong `RULES.md`; không dùng `tao`/`mày`.
5. `[ ]` **Thuật ngữ & Trung thực:** Đúng `memory/glossary.json`, không thêm/bớt ý nguyên tác.
6. `[ ]` **Đồng bộ Memory:** Cập nhật nhân vật mới, thuật ngữ mới, sự kiện timeline và tiến độ `TOC.md`.
