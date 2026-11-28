# 🗺️ KẾ HOẠCH TRIỂN KHAI DỊCH THUẬT (PLAN)
## XUYÊN SÁCH ĐÈ LUÔN NAM CHÍNH CÔNG THÌ PHẢI LÀM SAO? (《穿书攻了主角攻怎么办》)

> **Tác giả:** Hồng Quán Ô Tô (红罐乌苏)  
> **Nền tảng gốc:** Tấn Giang (晋江文学城 - JJWXC)  
> **Trạng thái hiện tại:** `chapters_count: 0` — Dự án mới khởi tạo, **chưa có `raw_links` trong `config.json` và chưa có chương raw trong `chapters/`**.  
> **Chủ đề chính:** Đam mỹ hiện đại, giới giải trí, hào môn thế gia, xuyên thư, cường cường, gương vỡ lại lành, hài hước ngọt sủng, 1v1, HE.  
> **Cặp đôi chính:** Cố Vũ (Công — `anh`) × Phó Hoa Dục (Thụ — `hắn`).

---

## 🎯 1. MỤC TIÊU CỐT LÕI & NGUYÊN TẮC VẬN HÀNH

1. **Universal Zero Google API Key Mandate:**
   - Toàn bộ quá trình Pre-scan, dịch thuật, kiểm định QC và cập nhật Memory đều do AI Code Agent tự thân thực hiện trực tiếp trên workspace. Tuyệt đối cấm gọi bất kỳ script/tool nào sử dụng `GOOGLE_API_KEY` hoặc `GEMINI_API_KEY`.
2. **Zero Conversational Pause:**
   - Khi đã khởi động một batch dịch thuật, Agent chạy liên hoàn không dừng giữa các chương để chờ lệnh xác nhận thủ công, chỉ dừng khi hoàn tất batch hoặc gặp lỗi kỹ thuật / thiếu dữ liệu raw (Circuit Breaker).
3. **Kỷ Luật Chất Lượng Tuyệt Đối:**
   - Tuân thủ 100% [RULES.md](file:///d:/Nhung/trans-tool/novel_projects/xuyên-thư-công-luôn-nhân-vật-chính-công-phải-làm-sao/RULES.md): `1:1 Paragraph Alignment`, `\n\n`, ngoặc kép cong `“...”`, đại từ ngôi 3 tách bạch (`anh` vs `hắn`), xưng hô đối thoại **Đơn Tôn - Đơn Nghĩa** theo mốc sự kiện và bộ kiểm định **QC 6 lớp**.

---

## 🚦 2. BƯỚC 0 — BỔ SUNG NGUỒN RAW & KHỞI TẠO DỮ LIỆU CHƯƠNG (BẮT BUỘC TRƯỚC KHI DỊCH)

Vì dự án đang ở trạng thái `chapters_count: 0` (chưa có `raw_links` và thư mục `chapters/`), cần hoàn thành Bước 0 trước khi chạy Batch 1:

1. `[ ]` **Thu thập nguồn raw:** Xác định URL truyện gốc trên Tấn Giang (JJWXC) hoặc nạp file raw `.txt` / `.md` hợp lệ của tác phẩm *《穿书攻了主角攻怎么办》*.
2. `[ ]` **Nạp cấu hình nguồn & Ảnh bìa (`config.json`):**
   - Cập nhật `raw_links` (nếu crawl từ web) và `cover_url` (hoặc đặt ảnh `cover.jpg` / `cover.png` tại thư mục gốc dự án).
   - Giữ nguyên `"is_completed": false`, `"is_dropped": false`, `"source_lang": "Chinese"`.
3. `[ ]` **Phân tách chương vào `chapters/ch_xxx/source.md`:**
   - Tách chuẩn từng chương thành `chapters/ch_001/source.md`, `chapters/ch_002/source.md`, ...
   - Cập nhật `chapters_count` trong `config.json`, lập danh mục ban đầu trong `chapters_index.json` và `TOC.md`.

---

## 📅 3. LỘ TRÌNH CÁC ARC & PHÂN BỔ BATCH DỰ KIẾN

Sau khi hoàn tất Bước 0 và có tổng số chương thực tế, toàn bộ tác phẩm sẽ được điều phối theo lộ trình 4 giai đoạn cốt truyện (Arc) và chia thành các batch tự hành:

```mermaid
flowchart TD
    Step0["Bước 0: Bổ sung nguồn raw<br/>Crawl / Tách chapters/ch_xxx/source.md"] --> Batch1["Batch 1 (Ch. 1 - 5)<br/>Khởi động & Chốt chuẩn văn phong"]
    Batch1 --> Arc1["Batch 2 - 3 (Ch. 6 - 25)<br/>Arc 1: Phát hiện thân phận & Né kịch bản pháo hôi"]
    Arc1 --> Arc2["Batch 4 - 6 (Ch. 26 - 55)<br/>Arc 2: Tái ngộ đại lão & Lấy lòng bạn trai cũ"]
    Arc2 --> Arc3["Batch 7 - 9 (Ch. 56 - 85)<br/>Arc 3: Gỡ bỏ hiểu lầm cấp 3 & Gương vỡ lại lành"]
    Arc3 --> Arc4["Batch 10+ (Ch. 86 - Hết + Phiên ngoại)<br/>Arc 4: Ngọt sủng giới giải trí / Hào môn & Kết HE"]
```

### Chi tiết các đợt chạy (Batches)
*(Phạm vi chương các batch sau Batch 1 sẽ được hiệu chỉnh khớp với tổng số chương thực tế ngay sau Bước 0.)*

| Đợt chạy | Phạm vi dự kiến | Trọng tâm triển khai | Trạng thái |
| :--- | :--- | :--- | :---: |
| **Bước 0** | Chuẩn bị dữ liệu | Nạp `raw_links` / crawl raw, tạo `chapters/ch_xxx/source.md`, cập nhật `config.json`, `chapters_index.json`, `TOC.md`. | `Chờ thực hiện` |
| **Batch 1** | Chương 1 - 5 | **Khởi động & Khóa chuẩn:** Pre-scan nhân vật phụ đầu truyện, chốt tên thụ nguyên tác, kiểm thử chặt QC 6 lớp và văn phong hài hước. | `Chờ Bước 0` |
| **Batch 2 - 3** | Chương 6 - 25 | **Arc 1:** Cố Vũ nhận ra kịch bản xuyên thư, né tránh thụ chính và bắt đầu tiếp cận Phó Hoa Dục (Giai đoạn xưng hô 1: `tôi` - `Tổng giám đốc Phó` / `anh`). | `Chờ` |
| **Batch 4 - 6** | Chương 26 - 55 | **Arc 2:** Tương tác giới giải trí & hào môn, lộ dần quá khứ yêu đương thời cấp 3, phản diện xuất hiện. | `Chờ` |
| **Batch 7 - 9** | Chương 56 - 85 | **Arc 3:** Hóa giải hiểu lầm năm xưa, **xác lập Mốc tái hợp** trong `memory/relationships.json` để chuyển sang Giai đoạn xưng hô 2 (Gương vỡ lại lành). | `Chờ` |
| **Batch 10+** | Chương 86 - Hết & Phiên ngoại | **Arc 4:** Cao trào vả mặt kịch bản, ngọt sủng cường cường và hoàn thiện toàn bộ phiên ngoại. | `Chờ` |

---

## ⚙️ 4. QUY TRÌNH 4 PHA TỰ HÀNH CHO MỖI BATCH (4-PHASE PIPELINE)

Mỗi đợt chạy (Batch) đều tuân thủ khép kín quy trình 4 pha:

1. **Pha 1 — Pre-scan & Chuẩn bị Memory (`novel-prescan-extractor`):**
   - Quét toàn bộ `source.md` trong batch để trích xuất nhân vật mới, tên phim/show/công ty giải trí, thuật ngữ mới và kiểm tra xem có sự kiện chuyển giai đoạn xưng hô hay không.
   - Đối chiếu với `RULES.md` và `memory/`.
2. **Pha 2 — Dịch thuật Song song (`novel-chunk-translator`):**
   - Khi chạy batch nhiều chương, có thể phân luồng Worker Subagent (`self`) xử lý độc lập từng chương trong thư mục riêng `chapters/ch_xxx/`.
   - **Quy tắc chống Race Condition:** Worker chỉ đọc `memory/` và chỉ ghi vào thư mục `chapters/ch_xxx/` của chương mình phụ trách; tuyệt đối không tự sửa file dùng chung.
3. **Pha 3 — Kiểm định QC 6 Lớp & Hậu kỳ (`novel-qc-auditor`):**
   - Kiểm tra đủ 6 lớp trong `RULES.md` (`1:1 Alignment`, `\n\n`, `“...”`, đại từ ngôi 3 `anh` / `hắn` / `cậu`, xưng hô Đơn Tôn - Đơn Nghĩa & `tao - mày`, Glossary, Zero Omission/Addition).
   - Lưu báo cáo `chapters/ch_xxx/qc_report.md`. Chương nào chưa đạt `PASS` phải sửa dứt điểm ngay trước khi sang Pha 4.
4. **Pha 4 — Đồng bộ Lorekeeper & Mục lục (`novel-lorekeeper`):**
   - Main Orchestrator tổng hợp kết quả từ các chương đã `PASS`, cập nhật tập trung vào `memory/characters.json`, `memory/glossary.json`, `memory/relationships.json` (đặc biệt là mốc chương tái hợp nếu có), `memory/timeline.json`, `chapters_index.json` và `TOC.md`.
   - Tự động nạp batch kế tiếp không dừng giữa chừng.
