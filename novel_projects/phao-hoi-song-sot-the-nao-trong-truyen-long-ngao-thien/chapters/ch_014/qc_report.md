# Báo cáo Kiểm tra Chất lượng (QC Report) — Chương 14 (`ch_014`)

**Trạng thái:** ✅ **ĐẠT CHUẨN (PASSED)**

---

## 1. Kiểm tra Kỹ thuật & Căn dòng (Python Verification)
- **Khớp đoạn 1:1 (`1:1 Paragraph Alignment`):** `source.md` (73 đoạn không rỗng: 1 tiêu đề + 72 đoạn văn) == `translation.md` (73 đoạn không rỗng: 1 tiêu đề + 72 đoạn văn) → **Khớp 100%**.
- **Khoảng cách đoạn (`\n\n`):** Tách theo `\n\n` thu được đúng 73 khối, không dính dòng, không thừa dòng trống.
- **Dấu ngoặc lời thoại:** Sử dụng 100% ngoặc kép cong `“...”` (và `【...】` đối với thoại hệ thống ở đoạn cuối khớp nguyên tác); không tồn tại dấu ngoặc thẳng `"`.

---

## 2. Rà soát Đại từ & Nhất quán Nhân vật
- **Từ Nhứ Ảnh (`徐絮影`):** Ngôi 3 `anh`; với Quan Đại nhất quán `tôi` — `anh` (không lẫn `mày/cậu`); với Phó Ngôn Triệt xưng `anh` — gọi `em` hoặc gọi thẳng tên `Phó Ngôn Triệt` khi nghiêm túc; với Hệ thống 001 xưng `tôi` — gọi `mày`.
- **Phó Ngôn Triệt (`傅言澈`):** Ngôi 3 `hắn`; với Từ Nhứ Ảnh giữ đúng vỏ bọc `em` — `anh` (kể cả câu gọi `“Anh!”` ở đoạn 22).
- **Quan Đại (`关岱`):** Ngôi 3 `gã`; tự xưng `tôi` khi đối thoại.
- **Hệ thống 001:** Ngôi 3 `nó` / `hệ thống`; tự xưng `tôi` / `bổn hệ thống`, gọi `ký chủ` / `anh`.
- **Hứa Hữu (`许佑` / `许特助`):** Ngôi 3 `anh ta`, chức danh thống nhất `Trợ lý Hứa`.
- **Doanh nghiệp:** `Từ thị`, `Quan thị` đồng bộ quy cách viết với `ch_004`, `ch_005`.

---

## 3. Rà soát Văn phong & Lỗi Tự sự
- **Chống đệm đuôi cảm thán (`Anti-Modal Tail Spam`):** Kiểm tra tự động toàn bộ câu trần thuật tự sự bên ngoài ngoặc thoại ghi nhận **0 vi phạm** các đuôi thừa (*mà thôi*, *mất rồi*, *rồi*, *thôi*, *mất*).
- **Xử lý logic nguyên tác:** Khắc phục hợp lý lỗi gõ nhầm của tác giả ở đoạn 33 (`帮你们一把` → `giúp họ một tay` cho khớp mạch Quan thị bị thu mua).
- **Độ mượt & sắc thái:** Nhịp văn trôi chảy, giữ được độ căng ở cảnh Quan Đại nhảy biển và sắc thái châm biếm, dở khóc dở cười khi Hệ thống 001 dự báo trúng phóc chuyện Quan thị bất ngờ thoát nạn thu mua.
