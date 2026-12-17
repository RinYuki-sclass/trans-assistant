# AGENTS.md — Ông Xã Tổng Tài Của Dụ Công Mất Trí Nhớ Rồi (钓系攻的霸总丈夫失忆了)

## 1. Thông tin chung
- **Tên tiếng Việt:** Ông Xã Tổng Tài Của Dụ Công Mất Trí Nhớ Rồi
- **Tên gốc:** 钓系攻的霸总丈夫失忆了
- **Tác giả:** Khương Nhẫn Đông (姜忍冬)
- **Thể loại:** Đam mỹ, Hiện đại, Hào môn thế gia, Chủ công, Cưới trước yêu sau, Mất trí nhớ, Livestream, Dụ công, Hỏa táng tràng, 1v1, HE.
- **Tổng số chương:** 81 chương (Chính văn: Chương 1–66; Phiên ngoại: Chương 67–81).
- **Nguồn raw:** `52shuku.net` (đã nạp đầy đủ vào `chapters/ch_001`..`ch_081`).

---

## 2. Nhân vật & Tên chuẩn hóa
| Tên gốc | Tên chuẩn tiếng Việt | Vai trò | Ghi chú |
| :--- | :--- | :--- | :--- |
| 宋矜郁 | **Tống Căng Úc** | **Công chính (Chủ công)** | ~30 tuổi, họa sĩ / giảng viên thỉnh giảng Học viện Mỹ thuật Giang Thành (Giang Mỹ), tóc dài màu nâu lạnh, vẻ ngoài thanh tú ôn hòa nhưng bản chất dụ (câu hệ), điềm tĩnh. |
| 程凛洲 | **Trình Lẫm Châu** | **Thụ chính** | ~21–22 tuổi (kém công 9 tuổi), tổng tài Tập đoàn Trình thị, niên hạ bá đạo, mất trí nhớ sau tai nạn xe ở nước R, tính tình kiêu ngạo nhưng thực chất cực kỳ sủng công. |
| 宋成章 | **Tống Thành Chương** | Cha của Tống Căng Úc | Quản lý cấp cao của Tập đoàn Trình thị, người năm xưa cùng cha Trình định ước hôn nhân. |
| 宋嘉皓 | **Tống Gia Hạo** | Nhân vật phụ | Người nhà họ Tống. |
| Free | **Free** | Thú cưng | Chú chó Alaska lông đỏ to lớn do Tống Căng Úc nuôi, trung thành nhưng hơi ngốc. |

---

## 3. Quy chuẩn Đại từ (Pronoun Binding)

### A. Ngôi kể thứ 3 (Narration)
- **Tống Căng Úc (Công):** Dùng cố định **`anh`**.
- **Trình Lẫm Châu (Thụ):** Dùng cố định **`hắn`**.
- **Nhân vật phụ nam trẻ (tay chơi Porsche, đàn em...):** Dùng **`gã`** / **`cậu ta`** / **`anh ta`** tùy vai vế, tuyệt đối không nhầm với `anh` (công) hoặc `hắn` (thụ) khi đứng chung cảnh.
- **Chủ nhiệm khoa / trưởng bối:** Dùng **`ông ấy`** / **`thầy`** / **`chủ nhiệm`**.

### B. Ma trận Xưng hô Đối thoại (Đơn Tôn - Đơn Nghĩa)
- **Giai đoạn 1 (Chương 1 – khi chưa hòa giải / mất trí nhớ):**
  - **Tống Căng Úc (30 tuổi, Công) → Trình Lẫm Châu (20–21 tuổi, Thụ):** Tự xưng **`tôi`**, gọi đối phương là **`cậu`** (hoặc **`Trình tổng`** / **`Trình Nhị`** khi trêu chọc, nhắc thân phận). Tuyệt đối không gọi người nhỏ hơn mình 9–10 tuổi là `anh`.
  - **Trình Lẫm Châu (20–21 tuổi, Thụ) → Tống Căng Úc (30 tuổi, Công):** Tự xưng **`tôi`**, gọi đối phương là **`anh`** (hoặc **`phu nhân`** khi cố tình giữ khoảng cách/mỉa mai).
- **Tống Căng Úc ↔ Chủ nhiệm khoa / đồng nghiệp:** Xưng **`tôi`** – gọi **`chủ nhiệm`** / **`thầy`**.
- **Cảnh báo:** Áp dụng quy tắc *Đơn Tôn - Đơn Nghĩa*, tuyệt đối không nhảy ngôi giữa `tôi` và `em`/`anh` trong cùng một giai đoạn. Nếu có sự kiện đổi xưng hô thân mật ở giai đoạn sau, phải cập nhật mốc chương vào `memory/relationships.json`.

---

## 4. Thuật ngữ & Lưu ý Định dạng
1. **Địa danh & Tổ chức:**
   - 江城美术学院 (江美): **Học viện Mỹ thuật Giang Thành (Giang Mỹ)**.
   - 程氏集团: **Tập đoàn Trình thị**.
   - R国: **nước R**.
2. **Định dạng văn bản:**
   - Giữ đúng 1 dòng trống (`\n\n`) giữa mọi đoạn văn và lời thoại.
   - Khớp 1:1 số đoạn văn với `source.md` (không gộp, không chẻ đoạn).
   - Lời thoại dùng ngoặc kép cong `“...”`; tin nhắn điện thoại/bình luận livestream dùng ngoặc vuông `【...】` hoặc trích dẫn rõ ràng theo nguyên tác.
   - Ký tự ngăn cảnh `.` đứng riêng một dòng giữ nguyên `.` để khớp 1:1 số đoạn.
3. **Văn phong & QC:**
   - Tuân thủ **Mục 13** (cấm spam trợ từ đuôi *“mà thôi.”*, *“rồi.”*, *“thôi.”*, *“mất rồi.”* trong tự sự).
   - Giữ đúng sắc thái điềm tĩnh, hơi lười biếng nhưng sắc sảo của Tống Căng Úc và vẻ ngạo kiều, quyết đoán nhưng hay tự vả mặt của Trình Lẫm Châu.
