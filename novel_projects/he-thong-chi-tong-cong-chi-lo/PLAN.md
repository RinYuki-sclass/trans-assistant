# 🗺️ KẾ HOẠCH TRIỂN KHAI DỊCH THUẬT (PLAN)
## HỆ THỐNG CHI TỔNG CÔNG CHI LỘ (《系统之总攻之路》)

> **Tác giả:** Vi Thùy Thường (为谁裳)  
> **Quy mô dự án:** 70 phần đã nạp sẵn trong `chapters/ch_001` – `chapters/ch_070` (nguồn Hải Đường)  
> **Chủ đề chính:** Chủ công, Tổng công, Xuyên nhanh, Hệ thống, Điều giáo, Cao H, NP (Đa thụ).

---

## 🎯 1. MỤC TIÊU CỐT LÕI

1. **Chất Lượng Văn Phong:**
   - Làm nổi bật tính cách đặc trưng của **Lâm Tiêu**: bề ngoài giả vờ bình thường, thâm trầm nhưng thực chất là "bệnh xà tinh" sẵn sàng bạo tẩu, bá đạo trước mọi thụ và cả hệ thống.
   - Giữ đúng màu sắc hài hước – châm biếm giữa Lâm Tiêu và **Hệ thống quân** (hay động kinh, thích phun tào), đan xen nhịp điệu điều giáo nặng đô ở từng thế giới.
2. **Xử Lý Đặc Thù Nguồn Raw Hải Đường:**
   - Bản raw từ `haitangsoshu.org` có một số từ bị che/lược ký tự hoặc chèn pinyin (ví dụ: `tiao教`, `ai昧`, `chao`, `xi着`). Khi dịch, Agent phải **khôi phục đúng nghĩa tiếng Việt mượt mà theo ngữ cảnh**, đồng thời giữ nguyên 100% số đoạn văn 1:1 với `source.md`.
3. **Kỷ Luật Định Dạng & Kỹ Thuật (Zero Tolerance):**
   - **Zero Google API Key Mandate:** AI Code Agent tự thân đọc `source.md` và dịch trực tiếp sang `translation.md`.
   - **1:1 Paragraph Alignment & `\n\n` & `“...”`:** Tuân thủ tuyệt đối như mọi dự án trong workspace.

---

## 📅 2. PHÂN KỲ TRIỂN KHAI THEO THẾ GIỚI (ARCS)

Dự án gồm 70 phần (`ch_001` – `ch_070`), chia theo 4 nhiệm vụ / thế giới xuyên nhanh chính:

| Giai đoạn | Trọng tâm nội dung | Lưu ý chuyển đổi |
| :--- | :--- | :--- |
| **Arc 1: Thế giới 1 – Hiện Đại Điều Giáo** | Bắt đầu từ `ch_001`: Lâm Tiêu nhận nhiệm vụ giúp nam chính **Ninh Tây** bị áp trong bối cảnh câu lạc bộ/điều giáo hiện đại. | Xưng hô hiện đại (`tôi` – `cậu`/`em`), giữ sắc thái áp đảo, trêu đùa. |
| **Arc 2: Thế giới 2 – Thú Nhân Đại Lục** | Nhiệm vụ cưới sáu người vợ cam tâm tình nguyện; đối phó với các giống cái/thú nhân có kỹ xảo cao trong khi công mắc bệnh sạch sẽ. | Chuyển sang xưng hô phù hợp thế giới dị giới/thú nhân (`ta` – `ngươi`/`nàng`/`em`). |
| **Arc 3: Thế giới 3 – Hải Đích Nhi Tử (Biển Cả / Nhân Ngư)** | Nhiệm vụ liên quan đến người con của biển cả / thế giới đại dương. | Cập nhật hồ sơ thụ mới vào `memory/characters.json` ngay khi bước vào thế giới. |
| **Arc 4: Thế giới 4 – Cổ Đại Vương Gia Cường Thụ** | Công xuyên thành nhược công đối đầu với Vương gia cường thụ; phản công và thu phục. | Chuyển hoàn toàn sang văn phong & xưng hô cổ đại (`ta` – `ngươi` / `bổn vương` / `điện hạ`). |

---

## 🚀 3. KẾ HOẠCH BATCH DỊCH TỰ HÀNH

| Đợt chạy (Batch) | Phạm vi | Trọng tâm thực hiện |
| :--- | :--- | :--- |
| **Batch 1** | `ch_001` – `ch_005` | Khởi động Thế giới 1, kiểm tra xử lý từ che/pinyin của nguồn Hải Đường và chốt chuẩn 1:1. |
| **Batch 2 – 3** | `ch_006` – `ch_020` | Tiếp tục Thế giới 1 & chuyển giao sang Thế giới 2, cập nhật `memory/`. |
| **Batch 4 – 6** | `ch_021` – `ch_045` | Hoàn thành Thế giới 2 & Thế giới 3, đồng bộ `characters.json` theo từng thế giới. |
| **Batch 7 – 9** | `ch_046` – `ch_070` | Hoàn thành Thế giới 4, kiểm tra QC toàn bộ 70 phần và đồng bộ `TOC.md`. |

---

## 🔍 4. QUY TRÌNH KIỂM SOÁT CHẤT LƯỢNG (QC CHECKLIST)

1. `[ ]` **Paragraph Count Check:** Số đoạn `translation.md` = Số đoạn `source.md` (kể cả khi raw có dòng tiêu đề phân quyển).
2. `[ ]` **Censored Text Recovery:** Không để sót chữ Hán, pinyin lửng (`tiao`, `ai`, `chao`, `xi`) hay ký tự rác trong bản dịch tiếng Việt.
3. `[ ]` **Pronoun Audit:** Tách bạch ngôi 3 trần thuật (`hắn` cho Lâm Tiêu, `nó` cho Hệ thống, `y`/`cậu` cho các thụ); đổi xưng hô đồng bộ khi sang thế giới mới.
4. `[ ]` **Quote & Spacing:** Đúng `\n\n` và ngoặc kép cong `“...”`.
5. `[ ]` **Sync Memory:** Ghi nhận từng thụ của mỗi thế giới vào `memory/characters.json` và mốc chuyển thế giới vào `memory/timeline.json`.
