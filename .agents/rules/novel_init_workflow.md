---
description: "QUY TRÌNH KHỞI TẠO DỰ ÁN TIỂU THUYẾT (INIT WORKFLOW) - Tự động thực hiện 3 bước khi người dùng gõ 'init <tên truyện>'"
globs: "**/*"
alwaysApply: true
---

# 🌱 QUY TRÌNH KHỞI TẠO TRUYỆN MỚI (`init <tên truyện>`)

Khi người dùng nhắn lệnh theo cú pháp **`init <tên truyện>`** (hoặc `init + <tên truyện>`, có thể kèm link nguồn hoặc không), Agent **BẮT BUỘC** thực hiện tuần tự và đầy đủ **3 bước** sau đây trước khi kết thúc lượt:

---

## BƯỚC 1: THÊM TRUYỆN VÀO `novel_projects/`

1. **Chuẩn hóa Tên & Slug:**
   - Tuân thủ **Mục 10 (`AGENTS.md`)**: Dịch tên truyện sang tiếng Việt thuần thục, tự nhiên, mượt mà (cấm giữ nguyên convert Hán-Việt thô); giữ nguyên tên gốc ở trường `"chinese_title"` / `"original_title"` trong `config.json`.
   - Tạo `<slug>` dạng kebab-case không dấu (ví dụ: `ban-trai-tang-thi-cua-toi`).
2. **Khởi tạo Cấu trúc Thư mục Chuẩn:**
   - `novel_projects/<slug>/config.json`
   - `novel_projects/<slug>/AGENTS.md`
   - `novel_projects/<slug>/TOC.md`
   - `novel_projects/<slug>/chapters_index.json`
   - `novel_projects/<slug>/chapters/`
   - `novel_projects/<slug>/memory/` (`characters.json`, `glossary.json`, `relationships.json`, `timeline.json`)
3. **Metadata, Ảnh Bìa & Trạng thái Mặc định:**
   - Thu thập văn án/giới thiệu đầy đủ (tuân thủ **Mục 11** & `ridi_novel_synopsis_rules.md` nếu là truyện Hàn/RIDI) lưu vào `"description"` trong `config.json`.
   - Lưu ảnh bìa (`"cover_url"` hoặc file `cover.jpg`/`cover.png`/`cover.webp` tại thư mục gốc project) và chuẩn hóa `"source_lang"` theo **Mục 12**.
   - Bắt buộc giữ `"is_completed": false` và `"is_dropped": false`.

---

## BƯỚC 2: LẤY HẾT RAW (`chapters/ch_xxx/source.md`)

1. **Tìm & Thu thập Toàn bộ Chương Raw:**
   - Sử dụng link do người dùng cung cấp (nếu có) hoặc chủ động tìm kiếm nguồn raw đầy đủ của bộ truyện (ưu tiên nguồn sạch, đủ chương như `52shuku`, `jjwxc`, `ridi`, v.v.).
   - Cào / tải **toàn bộ các chương hiện có** (chính văn + phiên ngoại nếu có), làm sạch rác HTML/quảng cáo/watermark và lưu chuẩn định dạng đoạn văn vào từng file `novel_projects/<slug>/chapters/ch_xxx/source.md` (đánh số `ch_001`, `ch_002`, ...).
2. **Đồng bộ Chỉ mục:**
   - Cập nhật chính xác `"chapters_count"` trong `config.json`.
   - Sinh / cập nhật `chapters_index.json` và `TOC.md` với danh sách đầy đủ các chương raw vừa lấy.
   - Nếu gặp nguồn bị khóa VIP hoặc không thể lấy hết 100%, phải báo rõ số chương đã lấy được và phần còn thiếu.

---

## BƯỚC 3: LẬP PLAN VÀ RULES CHO DỰ ÁN

1. **Khảo sát Nhanh Đầu Truyện & Văn Án:**
   - Đọc văn án và tối thiểu 3–5 chương đầu (`ch_001`..`ch_005`) để nắm chắc thiết lập Công/Thụ, dàn nhân vật phụ, bối cảnh (hiện đại/cổ đại/mạt thế/xuyên nhanh...), mối quan hệ và giọng văn.
2. **Lập Rules Riêng Cho Truyện:**
   - Ghi đầy đủ quy chuẩn vào `novel_projects/<slug>/AGENTS.md` và tạo file rule chuyên biệt `.agents/rules/<slug>.md` (với frontmatter `globs: novel_projects/<slug>/**`, `alwaysApply: false`), gồm các mục bắt buộc:
     - **Danh sách nhân vật & tên chuẩn hóa** (Công, Thụ, nhân vật phụ, biệt danh).
     - **Ngôi kể thứ 3 (Narration Pronouns)** cố định cho từng nhân vật (tránh trùng lặp/nhảy ngôi).
     - **Ma trận Xưng hô Đối thoại** tuân thủ **Mục 6** (*Đơn Tôn - Đơn Nghĩa*, chốt cứng 1 đại từ tự xưng cho mỗi giai đoạn) và **Mục 7** (đồng bộ `tao - mày` trong bối cảnh hiện đại, tách bạch thoại vs trần thuật).
     - **Thuật ngữ đặc thù & Lưu ý định dạng** (Author's Note, hệ thống, dị năng, v.v.).
     - **Checklist QC bắt buộc** cho từng chương.
   - Khởi tạo dữ liệu ban đầu vào `memory/characters.json`, `memory/glossary.json`, `memory/relationships.json`.
3. **Lập Plan Dịch Thuật (`novel_projects/<slug>/PLAN.md`):**
   - Tạo file `novel_projects/<slug>/PLAN.md` nêu rõ:
     - **Tổng quan:** Tên truyện, tổng số chương raw đã lấy, độ dài trung bình, ngôn ngữ gốc.
     - **Phân chia Arc / Giai đoạn & Mốc Xưng Hô:** Các mốc chuyển biến tình cảm hoặc thay đổi xưng hô dự kiến.
     - **Kế hoạch Thực thi Mini-Batch:** Lộ trình chia batch (3–5 chương/worker, song song 2–3 worker theo `novel_continuous_pipeline.md`), phân tầng model phù hợp (`inherit`/`pro` cho các chương mở đầu định hình văn phong, `flash` cho các chương chuẩn).

---

## ⛔ NGUYÊN TẮC HOÀN TẤT LỆNH `init`

- Sau khi hoàn thành đủ **3 bước** (Project đã tạo + Raw đã lấy hết + Plan & Rules đã lập), **dừng lại báo cáo tóm tắt gọn gàng** cho người dùng (gồm đường dẫn project, số chương raw, link tới `AGENTS.md`, `.agents/rules/<slug>.md`, `PLAN.md`) để người dùng kiểm tra hoặc ra lệnh dịch tiếp (`dịch tiếp` / `chạy đi`).
- Không tự ý chạy dịch hàng loạt toàn bộ truyện trong lệnh `init` trừ khi người dùng yêu cầu rõ ràng.
