# 🗺️ KẾ HOẠCH TRIỂN KHAI DỊCH THUẬT (PLAN)
## CƯỜNG THỤ NHƯ LONG NGẠO THIÊN, MỘT THAI BA CON SINH KHÔNG NGỪNG (《强受如龙傲天，一胎三宝生不停》)

> **Tác giả:** Dương Chi Vị Kim (阳之谓金)  
> **Slug dự án:** `cuong-thu-nhu-long-ngao-thien-nhat-thai-tam-bao-sinh-bat-dinh`  
> **Quy mô dự kiến:** 105 chương  
> **Nguồn raw:** `https://www.52shuku.net/chongsheng/16_b/bjk45.html`  
> **Trạng thái hiện tại:** Khởi tạo khung dự án (`chapters/` hiện chưa có dữ liệu raw, cần thực hiện Bước 0 trước khi chạy Batch 1).

---

## 🎯 1. MỤC TIÊU CỐT LÕI

1. **Chuẩn hóa từ gốc theo `RULES.md`:**
   - Tuân thủ tuyệt đối **Universal Zero Google API Key Mandate** (AI Agent tự đọc raw, tự dịch, tự QC) và **Zero Conversational Pause** (chạy liên hoàn theo batch, không tự tạo điểm dừng hội thoại).
   - Giữ vững ngôi kể Chủ công: Ký chủ công cố định **`cậu`**, dàn Long Ngạo Thiên thụ cố định **`hắn`**, lời thoại `“...”`, thông báo Hệ thống `[...]`, khoảng cách đoạn `\n\n` và khớp đoạn **1:1**.
2. **Bảo toàn sắc thái Khoái xuyên × Sinh tử văn × Vạn nhân mê:**
   - Làm nổi bật nét tương phản giữa khí chất thiếu niên bệnh nhược nhưng mị hoặc, trí tuệ đỉnh cao của Ký chủ công với sự kiêu ngạo, bá đạo của các đại lão Long Ngạo Thiên (Chiến thần, Ma tôn, Trùng vương...) khi bị chinh phục và tình nguyện sinh một thai ba con.

---

## 🛠️ 2. BƯỚC 0: CHUẨN BỊ & NẠP DỮ LIỆU RAW (BẮT BUỘC TRƯỚC BATCH 1)

Vì thư mục `chapters/` hiện đang trống, cần hoàn tất các đầu việc sau trước khi bắt đầu dịch:

1. `[ ]` **Crawl / Nạp raw từ nguồn 52shuku:** Lấy toàn bộ nội dung 105 chương từ `https://www.52shuku.net/chongsheng/16_b/bjk45.html` (hoặc nạp từ file raw tổng nếu người dùng cung cấp).
2. `[ ]` **Tách chương chuẩn cấu trúc:** Tạo đầy đủ thư mục `chapters/ch_001/` đến `chapters/ch_105/`, mỗi thư mục chứa file `source.md` mã hóa UTF-8 sạch (loại bỏ rác HTML, quảng cáo trang nguồn, giữ nguyên cấu trúc đoạn văn gốc).
3. `[ ]` **Cập nhật Mục lục (`TOC.md`) & Xác định ranh giới Arc:** Trích xuất tiêu đề từng chương tiếng Trung + dịch thuần Việt vào `TOC.md`, đồng thời ghi nhận chính xác phạm vi chương của từng thế giới (Arc) khoái xuyên vào `PLAN.md` và `memory/timeline.json`.

---

## 📅 3. LỘ TRÌNH CÁC BATCH DỊCH THUẬT (105 CHƯƠNG)

*(Phạm vi Arc chi tiết sẽ được tinh chỉnh khớp với từng thế giới ngay sau khi hoàn tất Bước 0 nạp raw)*

| Đợt chạy (Batch) | Phạm vi chương | Mục tiêu & Trọng tâm triển khai | Trạng thái |
| :--- | :---: | :--- | :---: |
| **Bước 0** | Raw Ch.1 – 105 | Crawl/nạp raw, tách `chapters/ch_001` – `ch_105/source.md`, cập nhật `TOC.md` | Chờ thực hiện |
| **Batch 1** | Chương 1 – 5 | **Khởi động & Hiệu chỉnh:** Giới thiệu Ký chủ công bệnh nhược, liên kết Hệ thống, mở màn Thế giới 1; test chặt chẽ QC 6 lớp & chốt đại từ thế giới 1 | Chờ raw |
| **Batch 2** | Chương 6 – 15 | Đẩy nhanh tiến độ Thế giới 1: Quá trình công lược Long Ngạo Thiên thụ, mở khóa tình tiết sinh tử đầu tiên | Chờ raw |
| **Batch 3** | Chương 16 – 30 | Cao trào & Kết thúc Thế giới 1 (sinh một thai ba con, thu hoạch điểm/mạng sống), chuyển tiếp Thế giới 2 | Chờ raw |
| **Batch 4** | Chương 31 – 45 | Thế giới 2 (Nửa đầu): Pre-scan nhân vật mới, chốt cặp xưng hô "Đơn Tôn - Đơn Nghĩa" cho thế giới 2 | Chờ raw |
| **Batch 5** | Chương 46 – 60 | Thế giới 2 (Nửa sau) & Chuyển tiếp Thế giới 3 | Chờ raw |
| **Batch 6** | Chương 61 – 75 | Thế giới 3: Chinh phục đại lão Long Ngạo Thiên mới, đồng bộ lore & bảng thuật ngữ đặc thù | Chờ raw |
| **Batch 7** | Chương 76 – 90 | Thế giới 4 / Cao trào tuyến chính: Bí mật hệ thống & các màn tương phản sủng công | Chờ raw |
| **Batch 8** | Chương 91 – 105 | Đại kết cục chính văn & Phiên ngoại (nếu có): Tổng duyệt QC toàn bộ 105 chương, hoàn tất `memory/*.json` và `TOC.md` | Chờ raw |

---

## ⚙️ 4. QUY TRÌNH 4 PHA TỰ HÀNH (4-PHASE AUTONOMOUS PIPELINE)

Mỗi batch dịch (có thể phân luồng nhiều Worker Subagent chạy song song độc lập từng chương cho Pha 1–3) vận hành khép kín theo 4 pha:

```mermaid
flowchart LR
    P1["Pha 1: Pre-scan<br/>(Đọc source.md & chốt Lore/Xưng hô)"] --> P2["Pha 2: Dịch thuật<br/>(Sinh translation.md chuẩn 1:1 & \n\n)"]
    P2 --> P3["Pha 3: QC 6 Lớp<br/>(Audit & xuất qc_report.md)"]
    P3 -- "FAIL" --> P2
    P3 -- "PASS" --> P4["Pha 4: Đồng bộ Memory<br/>(Cập nhật memory/*.json & TOC.md)"]
```

1. **Pha 1 — Pre-scan & Chuẩn hóa đầu vào:**
   - Đọc `chapters/ch_xxx/source.md`, đối chiếu `RULES.md` và `memory/`.
   - Nếu bước sang thế giới khoái xuyên mới: trích xuất tên Thụ Long Ngạo Thiên mới, nhân vật phụ, thuật ngữ đặc thù và chốt cứng cặp xưng hô "Đơn Tôn - Đơn Nghĩa" trước khi dịch.
2. **Pha 2 — Dịch thuật trực tiếp (Zero API Key):**
   - Dịch trực tiếp toàn văn vào `chapters/ch_xxx/translation.md`.
   - Đảm bảo khớp **1:1 số đoạn**, ngăn cách `\n\n`, thoại `“...”`, thông báo Hệ thống `[...]`, ngôi 3 Công = **`cậu`**, Thụ = **`hắn`**.
3. **Pha 3 — Kiểm định QC 6 lớp:**
   - Đối soát bản dịch theo đủ 6 lớp trong `RULES.md` (Định dạng, Ngôi 3 trần thuật, Xưng hô đối thoại, Thuật ngữ, Độ trung thực, Văn phong).
   - Ghi kết quả vào `chapters/ch_xxx/qc_report.md`. Nếu có bất kỳ lỗi nào ở Lớp 1–5, sửa trực tiếp `translation.md` trước khi kết luận `PASS`.
4. **Pha 4 — Đồng bộ Memory & Mục lục (Main Orchestrator):**
   - Sau khi các chương trong batch đạt `PASS`, cập nhật tập trung vào `memory/characters.json`, `memory/glossary.json`, `memory/relationships.json`, `memory/timeline.json` và `TOC.md` (tránh ghi đè song song gây xung đột).
   - Tự động chuyển sang batch kế tiếp theo đúng nguyên tắc **Zero Conversational Pause**.
