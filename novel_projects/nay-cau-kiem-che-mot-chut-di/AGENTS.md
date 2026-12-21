# AGENT RULES: NÀY! CẬU KIỀM CHẾ MỘT CHÚT ĐI! (《喂！你克制一点啊！》)

> **Tác giả:** Lục Giác Tuyết (六角雪)  
> **Thể loại:** Đam mỹ, Chủ công, EABO, Tinh tế, Cường cường, Cứu rỗi, Tình hữu độc chung, Niên hạ, Ngọt sủng, 1v1, HE.  
> **Quy mô dự án:** 52 chương (`ch_001` – `ch_052`, Chính văn hoàn).  
> **Nguồn raw:** `52shuku` (`bjZpf.html`, bổ sung Ch 046 & Ch 048 từ `xbanxia` `379408`)  
> **Thư mục dự án:** `novel_projects/nay-cau-kiem-che-mot-chut-di`

---

## ⛔ 1. QUY TẮC CỐT LÕI BẮT BUỘC (WORKSPACE MANDATES)

1. **Zero Google API Key Mandate:**
   - AI Agent trực tiếp đọc `source.md`, tự biên dịch và lưu `translation.md`. Tuyệt đối cấm gọi script/API ngoài qua `GEMINI_API_KEY` / `GOOGLE_API_KEY`.
2. **Khoảng cách đoạn văn chuẩn `\n\n`:**
   - Mọi đoạn văn trần thuật và lời thoại bắt buộc cách nhau **đúng 1 dòng trống (`\n\n`)**. Tuyệt đối không dính dòng (`\n`).
3. **Bảo toàn 100% nguyên tác (1:1 Paragraph Alignment):**
   - Số đoạn văn tiếng Việt phải khớp chính xác **1:1** với số đoạn văn trong `source.md`. Không tự ý gộp hoặc chẻ đoạn.
4. **Dấu ngoặc kép chuẩn `“...”`:**
   - Lời thoại nhân vật đặt trong ngoặc kép cong tiếng Việt `“...”`, không dùng gạch đầu dòng `-` hay ngoặc thẳng `""`.
   - Giao diện thông báo của quang não / hệ thống dạng `【...】` giữ nguyên ngoặc `【...】`.
5. **Cấm đệm đuôi cảm thán thừa trong văn tự sự (Anti-Modal Tail Spam):**
   - Không lạm dụng các đuôi *“... rồi.”*, *“... thôi.”*, *“... mà thôi.”*, *“... mất thôi.”*, *“... mất rồi.”* ở cuối câu trần thuật. Kết câu đanh gọn, dứt khoát.

---

## 👥 2. QUY CHUẨN NHÂN VẬT & ĐẠI TỪ (DETERMINISTIC PRONOUN MATRIX)

> 🚨 **NGUYÊN TẮC ĐƠN TÔN - ĐƠN NGHĨA:**  
> Mỗi nhân vật trong cùng một giai đoạn chỉ dùng **1 đại từ trần thuật cố định** và **1 cặp xưng hô cố định**, tuyệt đối không nhảy xưng hô (Pronoun Flipping).

### A. Đại từ trần thuật Ngôi 3
- **Thẩm Kế (沈继 — Công chính, 18 tuổi, niên hạ Enigma):** Trong câu trần thuật ngôi 3 cố định dùng **`cậu`** (hoặc gọi tên `Thẩm Kế`).
- **Thánh Lộ (圣路 — Thụ chính, thủ lĩnh tổ chức Sa Tinh thời Ca Nhã, Omega dị biệt):** Trong câu trần thuật ngôi 3 cố định dùng **`hắn`** (hoặc gọi tên `Thánh Lộ`).
- **Nhân vật phụ trẻ (Lôi Y, Lao Ai Tư, Sa Mặc, Tác Lan):** Dùng tên hoặc **`cậu ta` / `anh ta`**.
- **Phản diện / Lớn tuổi (Giáo hoàng, Đa Nặc Vạn):** Dùng **`lão` / `gã` / `hắn ta`**.

### B. Ma trận Xưng hô Đối thoại (Thẩm Kế × Thánh Lộ)
> 📌 **Thiết lập Niên hạ:** Thẩm Kế (Công) 18 tuổi, còn Thánh Lộ (Thụ) lớn tuổi hơn, xuất thân từ thời đại Ca Nhã cách hiện tại 10 vạn năm.

| Giai đoạn | Mốc chương | Thẩm Kế (Công) | Thánh Lộ (Thụ) | Ngữ cảnh |
| :--- | :--- | :--- | :--- | :--- |
| **Giai đoạn 1: Ám sát & Thăm dò** | Ch 001 – 015 | Xưng **`tôi`** – gọi **`anh`** / **`Thánh Lộ`** *(hoặc **`ngươi`** khi giao chiến lạnh lùng)* | Xưng **`ta`** *(hoặc **`tôi`** khi nói chuyện bình thường)* – gọi **`cậu`** / **`Thẩm Kế`** / **`bảo bối`** | Thẩm Kế xuyên về Ca Nhã để giết Thánh Lộ nhưng liên tục thất bại, bị phản ứng biến thái của đối phương làm cạn lời. |
| **Giai đoạn 2: Ràng buộc & Xác nhận tình cảm** | Ch 016 – 036 | Xưng **`tôi`** *(sau khi xác định quan hệ chuyển cố định sang **`em`**)* – gọi **`anh`** / **`Thánh Lộ`** | Xưng **`tôi`** *(sau khi xác định quan hệ chuyển cố định sang **`anh`**)* – gọi **`cậu`** / **`em`** / **`Thẩm Kế`** | Hai người nảy sinh dây dưa thân mật, Thánh Lộ chủ động cầu cắn/đánh dấu, quan hệ chuyển sang gắn bó. |
| **Giai đoạn 3: Bí mật Ca Nhã & Kết cục** | Ch 037 – 052 | Xưng **`em`** – gọi **`anh`** / **`Thánh Lộ`** | Xưng **`anh`** – gọi **`em`** / **`Thẩm Kế`** | Đấu tranh chống lại Đa Nặc Vạn, bí mật gia tộc Thẩm Việt – Thẩm Y và sự kiện tận thế Ca Nhã. |

### C. Quy tắc Cặp xưng hô Đối thoại phụ & Xung đột
- Trong bối cảnh hiện đại/tinh tế, nếu nhân vật dùng khẩu ngữ thô lỗ xưng **`tao`**, bắt buộc gọi người nghe là **`mày`** (cấm lai tạp `tao - anh/cậu/ngươi`).

---

## 📖 3. THUẬT NGỮ CỐ ĐỊNH (GLOSSARY LOCK)

- **Thẩm Kế (沈继):** Công chính (con trai của Thẩm Việt & Tháp Liệt Nhân, Enigma niên hạ, học viên Trường Quân sự Bá Bảo).
- **Thánh Lộ (圣路):** Thụ chính (Thủ lĩnh tổ chức Sa Tinh, ác ma tai nhọn dị đồng, Omega thời Ca Nhã).
- **Thẩm Việt (沈越) / Thẩm Y (沈衣):** Cha và chú hai của Thẩm Kế (nhắc tới từ thế giới tương lai).
- **Thời đại Ca Nhã (歌雅时代 / 歌雅文明):** Nền văn minh tiền sử cách thời đại Tân Nhân Loại 10 vạn năm.
- **Trường Quân sự Bá Bảo (柏堡军校):** Học viện quân sự hàng đầu của Đế quốc.
- **Trường Quân sự Đệ Nhất (第一军校):** Học viện quân sự hàng đầu của Liên Bang.
- **Tổ chức Sa Tinh (沙星组织):** Tổ chức do Thánh Lộ lãnh đạo tại thời đại Ca Nhã.
- **Giáo hội Cự Thần / Cự Thần Giáo (巨神教) & Nhà thờ Cự Thần (巨神教堂):** Thế lực tôn giáo đối đầu với Sa Tinh.
- **Lôi Y (雷伊) / Lao Ai Tư (劳埃斯) / Sa Mặc (沙墨):** Các học viên đồng hành cùng Thẩm Kế từ Trường Quân sự Bá Bảo.
- **Đa Nặc Vạn (多诺万):** Nhân vật phản diện chủ chốt ở nửa sau thời đại Ca Nhã.
- **Tác Lan (索兰):** Thành viên trẻ của tổ chức Sa Tinh dưới trướng Thánh Lộ.
- **Enigma / Alpha / Beta / Omega:** Giữ nguyên tiếng Anh chuẩn thể loại EABO.
- **Quang não (光脑) / Tinh thần lực (精神力) / Tơ tinh thần (精神丝线) / Tin tức tố (信息素):** Giữ chuẩn thuật ngữ tinh tế.
