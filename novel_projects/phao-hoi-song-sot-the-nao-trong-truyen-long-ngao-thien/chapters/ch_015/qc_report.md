# Báo Cáo Kiểm Định QC — Chương 15 (`ch_015`)

**Tiêu đề:** Chương 15: Anh thật sự sẽ chết sau hai năm nữa sao?  
**Trạng thái:** ✅ **Đạt chuẩn QC (`qc_approved: true`)**

---

## 1. Kiểm tra Cấu trúc & Định dạng (Python Automated Check)

| Hạng mục | Kết quả | Chi tiết |
| :--- | :---: | :--- |
| Khớp đoạn 1:1 (`source.md` vs `translation.md`) | ✅ | `93 / 93` đoạn không rỗng (100% khớp). |
| Khoảng cách đoạn (`\n\n`) | ✅ | `93` block phân tách chuẩn bằng `\n\n`, không có xuống dòng đơn bên trong đoạn. |
| Dấu ngoặc thoại (`“...”`) | ✅ | `40` ngoặc mở = `40` ngoặc đóng, cân bằng trên từng dòng; `0` ngoặc kép thẳng `"` hay gạch đầu dòng `-`. |
| Sót ký tự Hán tự (CJK) | ✅ | `0` ký tự tiếng Trung sót lại. |
| Đuôi cảm thán thừa trong tự sự (`mà thôi`, `rồi`, `thôi`, `mất rồi`, `mất`) | ✅ | `0` vi phạm ở cuối câu trần thuật tự sự. |

---

## 2. Rà soát Ngữ nghĩa, Đại từ & Văn phong

1. **Nhất quán đại từ ngôi 3:**
   - Từ Nhứ Ảnh: thống nhất `anh`.
   - Phó Ngôn Triệt: thống nhất `hắn`.
   - Hệ thống 001: thống nhất `nó` / `hệ thống`.
   - Hứa Hữu: thống nhất `anh ta`.
2. **Đơn Tôn – Đơn Nghĩa trong đối thoại:**
   - Từ Nhứ Ảnh ↔ Hệ thống 001: cố định `tôi` — `cậu` (từ phía Từ Nhứ Ảnh) và `tôi` — `ký chủ` (từ phía Hệ thống 001).
   - Từ Nhứ Ảnh ↔ Hứa Hữu: `tôi` — `Trợ lý Hứa` và `tôi` — `Đại thiếu` / `anh`.
   - Phó Ngôn Triệt ↔ Hứa Hữu: `tôi` — `cậu` và `tôi` — `Phó tổng`.
   - Phó Ngôn Triệt → Từ Nhứ Ảnh: gọi `Anh`.
3. **Sắc thái & Truyền tải nội dung:**
   - Giữ trọn nhịp điệu hài hước pha chút bất an của Từ Nhứ Ảnh khi vừa thử lòng hệ thống bằng vé số vừa lo lắng về cái chết sau 2 năm, đối lập với sự bực bội ngầm của Phó Ngôn Triệt khi thấy văn phòng trống vắng chủ nhân và bị dập máy ngang.
   - Bảo toàn đầy đủ 100% nội dung gốc, bao gồm cả mục `【Lời tác giả】` ở cuối chương.
