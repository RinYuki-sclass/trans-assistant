# Kế Hoạch Dịch Thuật: Trầm Chu (沉舟)

## 1. Tổng Quan Dự Án
- **Tên truyện:** Trầm Chu (`沉舟`)
- **Tác giả:** Sở Hàn Y Thanh (`楚寒衣青`)
- **Ngôn ngữ gốc:** Tiếng Trung (`Chinese`) → Tiếng Việt (`Vietnamese`)
- **Tổng số chương raw:** **167 chương** (`ch_001`–`ch_162` chính văn + `5` phiên ngoại tại `ch_163`–`ch_167`; *nguồn 52shuku thiếu `番外三`*).
- **Trạng thái thư viện:** `"is_completed": false`, `"is_dropped": false` (theo Mục 12 `AGENTS.md`).
- **Thể loại & Tone:** Chủ công, chính kịch, hiện đại quan trường – thương trường, trọng sinh, cường cường, slow-burn, 1v1 HE.

---

## 2. Phân Chia Arc & Mốc Xưng Hô

| Arc | Phạm vi | Nội dung chính | Mốc xưng hô / Lưu ý |
| :--- | :--- | :--- | :--- |
| **Arc 1: Về nước & Lập cục** | `ch_001` – `ch_036` | Cố Trầm Chu hồi hương, đối phó Tôn Bái Minh, bắt đầu chạm trán Hạ Hải Lâu, điều tra đường dây năm xưa | GĐ1: Cố ↔ Hạ **`tôi - anh`**; Cố ↔ Vệ **`tôi - cậu`** |
| **Arc 2: Phong ba quan trường** | `ch_037` – `ch_070` | Thử thách địa phương, Tết & tranh chấp phe phái, cao trào `你杀我` / `我杀他` | Giữ giọng đấu trí sắc, kiểm soát nhân vật phụ dày đặc |
| **Arc 3: Đỉnh cao đối quyết** | `ch_071` – `ch_105` | Tranh chấp phe Úc – Uông, đối quyết lớn, lật bàn thế cục (`ch_096`–`ch_101`) | Rà kỹ glossary chức vụ/tên tỉnh, tránh lẫn phe phái |
| **Arc 4: Chuyển hóa & Trung khuyển** | `ch_106` – `ch_141` | Động đất, đồng hành, giai đoạn `忠犬进行时`, ngửa bài (`ch_136`) & thừa nhận (`ch_141`) | **Mốc chốt đổi xưng hô GĐ2** (nếu cần) tại `ch_136`–`ch_141` |
| **Arc 5: Áp lực gia tộc & Kết viên mãn** | `ch_142` – `ch_162` | Đối diện áp lực hai nhà Cố – Hạ, thị trưởng, kết thúc hạnh phúc | Giữ nhất quán GĐ2, chú ý đoạn tình cảm/ngọt |
| **Phiên ngoại** | `ch_163` – `ch_167` | 5 phiên ngoại (`番外一, 二, 四, 五, 六`) | Dịch trọn vẹn, cập nhật `timeline.json` & `glossary.json` |

---

## 3. Kế Hoạch Thực Thi Mini-Batch

- **Giai đoạn khởi động (định hình giọng văn):**
  - Batch 0 (`ch_001` – `ch_003`): dùng model `inherit`/`pro` để chốt giọng văn chính kịch sắc sảo, chức danh quan trường và quy tắc xử lý ngắt đoạn `|`.
- **Giai đoạn tự hành song song:**
  - Gom **3–5 chương liên tiếp / 1 Worker Subagent**, chạy song song 2–3 worker (`flash` cho chương chuẩn, `inherit`/`pro` cho chương đối đầu/cao trào dài như `ch_096`, `ch_099`, `ch_164`, `ch_166`).
  - Worker chỉ đọc `source.md` và ghi `translation.md` (không sửa file dùng chung).
  - Sau mỗi đợt (10–15 chương), Orchestrator chạy **1 script Python tổng hợp** kiểm tra 1:1 đoạn văn, quét Mục 13, sinh `meta.json` và đồng bộ `chapters_index.json`, `TOC.md`, `memory/`.
- **Số đợt dự kiến:** ~12 đợt × ~14 chương/đợt để hoàn thành toàn bộ 167 chương.
