# PLAN DỊCH THUẬT — Tra Công Trọng Sinh Xong Vợ Hắc Hóa Rồi (渣攻重生后老婆黑化了)

## 1. Tổng quan dự án
- **Slug:** `tra-cong-trong-sinh-xong-vo-hac-hoa-roi`
- **Tác giả:** Tây Phong Dạ Phần (西风夜燔)
- **Ngôn ngữ gốc:** Trung Quốc (JJWXC `9237305`)
- **Tổng số chương raw đã lấy:** **103 file** (`ch_001`–`ch_103`, bao gồm `第1章` đến `第104章 后记`).
  - *Lưu ý kỹ thuật:* Nguồn raw 52shuku gộp `第14章` + `第15章` thành 1 file tại `ch_014` (223 đoạn, 7.146 ký tự — gấp đôi trung bình). Toàn bộ nội dung 119/119 trang đã lấy đủ, 0 trang lỗi.
- **Độ dài trung bình:** ~3.400 ký tự/chương (riêng `ch_014` ~7.146 ký tự).
- **Phong cách dịch:** Tinh tế ABO sắc sảo, hiện đại, gọn gàng; giữ trọn sự điềm tĩnh hơi cà khịa của Phương Bạch Tuần và nét lạnh lùng âm trầm nhưng kiềm chế đầy lực căng của Tu Ân.

## 2. Phân chia Arc & Mốc Xưng Hô Dự Kiến
| Giai đoạn | Phạm vi ước tính | Diễn biến chính | Quy tắc xưng hô |
|---|---|---|---|
| **Arc 1: Trọng sinh & Giam giữ trên chiến hạm** | `ch_001` – `ch_025` | Phương Bạch Tuần trọng sinh về năm 8230, rơi vào tay Tu Ân, gặp lại thuộc hạ cũ Ai Tư Lam Nhân, dần nhận ra sự bất thường trong thái độ của Tu Ân. | Cả hai: `tôi – cậu` (công trêu gọi `bảo bối`/`vợ`, `trưởng quan Tu Ân`). |
| **Arc 2: Giằng co & Thử thách biên cảnh** | `ch_026` – `ch_055` | Sự kiện biên cảnh, ân oán Ai Tư Lam Nhân – Hoàng thất Đế quốc, nghi vấn ký ức song trọng sinh. | Giữ `tôi – cậu` cho đến khi có mốc chuyển tình cảm/thân mật rõ ràng, cập nhật `memory/relationships.json`. |
| **Arc 3: Lộ bài song trọng sinh & Hắc hóa toàn diện** | `ch_056` – `ch_085` | Chân tướng kiếp trước dần sáng tỏ, đối đầu – giam cầm – trốn chạy – giữ lại giữa hai Alpha mạnh nhất. | Cập nhật chính thức khi xác nhận chuyển giai đoạn. |
| **Arc 4: Sự thật, Cứu rỗi & Kết thúc** | `ch_086` – `ch_103` | Giải quyết ân oán, `真相大白` (`ch_099`), chính văn hoàn kết (`ch_102`) và hậu ký (`ch_103`). | Ổn định giai đoạn yêu đương/hỗ sủng HE. |

## 3. Lộ trình Thực thi Mini-Batch (Theo Kiến trúc Tiết kiệm Token)
- **Batch 1 (Định hình văn phong — ưu tiên `inherit`/`pro`):** `ch_001`–`ch_005` (1–2 worker). Kiểm tra kỹ thuật ngữ ABO, giọng văn công/thụ và Mục 13.
- **Batch 2+ (Chạy liên hoàn — 3–5 chương/worker, song song 2–3 worker, model `flash` cho chương chuẩn):**
  - `ch_006`–`ch_020` (lưu ý `ch_014` dài gấp đôi, có thể giao riêng hoặc kèm 1–2 chương ngắn).
  - `ch_021`–`ch_040`
  - `ch_041`–`ch_060`
  - `ch_061`–`ch_080`
  - `ch_081`–`ch_103`
- **Sau mỗi đợt batch:** Main Orchestrator chạy 1 script Python tổng hợp kiểm tra:
  - Tỷ lệ đoạn 1:1 (`source.md` vs `translation.md`).
  - Định dạng `\n\n`, ngoặc kép `“...”`.
  - Quét lỗi trợ từ đuôi tự sự Mục 13 và lỗi lai tạp đại từ Mục 6–7.
  - Sinh `meta.json` và đồng bộ `chapters_index.json`, `TOC.md`, `memory/timeline.json`.

## 4. Điểm lưu ý trước khi dịch
- Không tự set `"is_completed": true` trong `config.json`.
- Giữ nguyên nguyên tắc Zero Google API Key — AI Agent trực tiếp biên dịch.
- Khi người dùng ra lệnh `dịch` / `chạy đi`, bắt đầu từ **Batch 1 (`ch_001`–`ch_005`)**.
