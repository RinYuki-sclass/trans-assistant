# Báo Cáo Kiểm Định QC — Chương 22 (`ch_022`)

**Tiêu đề:** Chương 22: Tin đồn  
**Trạng thái:** ✅ **Đạt chuẩn QC (`qc_approved: true`)**

---

## 1. Kiểm tra Cấu trúc & Định dạng (Python Automated Check)

| Hạng mục | Kết quả | Chi tiết |
| :--- | :---: | :--- |
| Khớp đoạn 1:1 (`source.md` vs `translation.md`) | ✅ | `80 / 80` đoạn không rỗng (100% khớp). |
| Khoảng cách đoạn (`\n\n`) | ✅ | `80` block phân tách chuẩn bằng `\n\n`, `0` block có xuống dòng đơn bên trong. |
| Dấu ngoặc thoại (`“...”`) | ✅ | `23` ngoặc mở = `23` ngoặc đóng, cân bằng trên từng đoạn; `0` ngoặc kép thẳng `"` hay gạch đầu dòng `-`. |
| Sót ký tự Hán tự (CJK) | ✅ | `0` ký tự tiếng Trung sót lại. |
| Đuôi cảm thán thừa trong tự sự (`mà thôi`, `rồi`, `thôi`, `mất rồi`, `mất`) | ✅ | `0` vi phạm ở cuối câu trần thuật tự sự. |

---

## 2. Rà soát Ngữ nghĩa, Đại từ & Văn phong

1. **Nhất quán đại từ ngôi 3:**
   - Từ Nhứ Ảnh: thống nhất `anh`.
   - Phó Ngôn Triệt: thống nhất `hắn`.
   - Quan Đại: thống nhất `gã`.
   - Lý Phàm: nhắc tên trực tiếp 1 lần khi đối chiếu báo cáo điều tra.
2. **Đơn Tôn – Đơn Nghĩa trong đối thoại:**
   - Từ Nhứ Ảnh ↔ Phó Ngôn Triệt: cố định `anh` — `em` và `em` — `anh`.
   - Bình luận mạng `[...]`: xưng hô tự nhiên theo văn phong diễn đàn (`tôi` — `lầu trên` / `bạn`), giữ nguyên sắc thái hóng biến và màn phản pháo tức giận của Từ Nhứ Ảnh.
3. **Sắc thái & Truyền tải nội dung:**
   - Giữ trọn nhịp tấu hài trong cảnh tập phục hồi chức năng (làm nũng, công cụ hình người, chiêu khích tướng khiến Phó Ngôn Triệt tập hăng như bơm máu gà) và sự bùng nổ cảm xúc hài hước ở đoạn cuối khi Từ Nhứ Ảnh đích thân gõ phím cãi nhau trên mạng để bảo vệ tình anh em nhà họ Từ.
   - Chuyển nghĩa chính xác `股票一路飘绿` thành `cổ phiếu lao dốc không phanh` (phù hợp quy ước sàn chứng khoán Trung Quốc màu xanh lá là giảm giá) và chuyển `fyc` thành `PNT` đồng bộ với tên tiếng Việt Phó Ngôn Triệt.
   - Bảo toàn 100% nội dung gốc và phần `【Lời tác giả】` ở cuối chương.
