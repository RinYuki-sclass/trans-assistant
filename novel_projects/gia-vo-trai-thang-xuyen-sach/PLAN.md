# PLAN.md — Kế Hoạch Dịch Thuật: Giả Vờ Trai Thẳng [Xuyên Sách]

## 1. Tổng Quan Dự Án

- **Tên truyện:** Giả Vờ Trai Thẳng [Xuyên Sách] (*《伪装直男[穿书]》*)
- **Tác giả:** Thường Niệm Quân (常念君)
- **Ngôn ngữ gốc:** Tiếng Trung (Chinese)
- **Tổng số chương raw:** **101 chương** (93 chương chính văn + 8 phiên ngoại `ch_094` → `ch_101`)
- **Tổng dung lượng:** ~371.294 ký tự gốc (~3.676 ký tự/chương, ~118 đoạn/chương)
- **Nguồn raw:** 52shuku (đã tải đủ & dọn 199 block phân trang rác) + metadata/ảnh bìa JJWXC (`novelid=3987871`)
- **Trạng thái hiện tại:** Đã hoàn tất `init` (0/101 chương đã dịch).

---

## 2. Phân Chia Arc & Mốc Xưng Hô Dự Kiến

| Arc | Phạm vi (ước tính) | Nội dung chính | Xưng hô Lý Tấu Tinh ↔ Cố Vấn Thành |
|---|---|---|---|
| **Arc 1** | `ch_001` – `ch_020` | Tuyển sinh Bắc Đẩu Tinh, lập tiểu đội (Tế Du, Hi Nam, Lăng Niên), khảo nghiệm nhập học Thừa Dương | `tôi - cậu` (gọi tên `Tấu Tinh`) |
| **Arc 2** | `ch_021` – `ch_050` | Sinh hoạt & huấn luyện tại Học viện Quân sự Thừa Dương, thả thính ngầm, Cố Vấn Thành bắt đầu ghen tuông & nghi ngờ xu hướng | `tôi - cậu` (cập nhật nếu chuyển giai đoạn) |
| **Arc 3** | `ch_051` – `ch_078` | Nhiệm vụ thực chiến liên tinh, phá vỡ lớp vỏ trai thẳng, Cố Vấn Thành bộc lộ chiếm hữu | Chốt lại mốc chuyển đổi xưng hô khi dịch đến |
| **Arc 4** | `ch_079` – `ch_093` | Cao trào, đối đầu phản diện & hoàn thành chính văn | Theo trạng thái tình cảm sau khi xác lập |
| **Phiên ngoại** | `ch_094` – `ch_101` | 8 chương phiên ngoại ngọt sủng hậu chính văn | Theo trạng thái tình cảm đã khóa |

---

## 3. Kế Hoạch Thực Thi Mini-Batch

- **Giai đoạn mở đầu định hình văn phong (`ch_001` – `ch_005`):**
  - 1 worker chạy model `inherit`/`pro` để khóa chuẩn giọng văn, nhịp câu hài hước thả thính, và cập nhật `memory/characters.json`, `memory/glossary.json`.
- **Giai đoạn tăng tốc (Batch 2 trở đi: `ch_006` – `ch_101`):**
  - Chia **4 chương / 1 worker subagent**, chạy song song **2–3 worker / đợt** (tổng ~8–12 chương/đợt).
  - Ưu tiên `flash` cho chương sinh hoạt/hội thoại chuẩn; `inherit`/`pro` cho chương cao trào chuyển đổi xưng hô hoặc cảnh chiến đấu/tình cảm quan trọng.
  - Sau mỗi đợt, Main Orchestrator chạy script kiểm tra 1:1, quét lỗi trợ từ đuôi tự sự (Mục 13), sinh `meta.json` và đồng bộ `chapters_index.json`, `TOC.md`, `timeline.json`.

---

## 4. Lưu Ý Kỹ Thuật Khi Dịch Raw 52shuku

- Raw từ 52shuku có một vài từ khóa bị tách dòng lẻ do thẻ link (ví dụ `系统`, `空间`, `搞笑`, `逆袭`, `轻松` nằm riêng một dòng). Worker cần đọc mạch ngữ cảnh để nối lại câu tự nhiên trong `translation.md` và không làm lệch nghĩa.
