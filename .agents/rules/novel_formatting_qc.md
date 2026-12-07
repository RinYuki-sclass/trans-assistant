---
description: "Quy chuẩn định dạng văn bản, hậu tố tiếng Hàn và kiểm duyệt (QC) cho toàn bộ novel workflow (novel_projects, input/qc, SVR)"
globs: "**/*"
alwaysApply: true
---

# RULES ĐỊNH DẠNG & QC CHO NOVEL WORKFLOW

Áp dụng cho mọi file dịch thuật và QC thuộc thư mục `novel_projects/**`, `input/qc/**`, `output/qc/**`, cũng như toàn bộ quy trình QC tiểu thuyết.

## 1. QUY TẮC ĐỊNH DẠNG ĐOẠN VĂN (PARAGRAPH FORMATTING) - TỐI THƯỢNG
- **Các đoạn phải cách nhau đúng 1 dòng:** Trong mọi file dịch (`translation.md`, chunks, v.v.), giữa hai đoạn văn trần thuật hoặc lời thoại của nhân vật **bắt buộc phải có đúng 1 dòng trống (`\n\n`)**.
- **Tuyệt đối không để dính dòng:** Không được để các câu/đoạn văn dính sát nhau trên các dòng liên tiếp mà thiếu dòng trống ngăn cách (`\n` thay vì `\n\n`).
- **Không để thừa dòng trống:** Tránh để từ 2 dòng trống liên tiếp trở lên (`\n\n\n`).
- **Bảo toàn số đoạn 1:1:** Khớp chính xác từng đoạn với nguyên tác, không tự ý gộp đoạn và không tự ý chẻ nhỏ đoạn.

## 2. CHECKLIST KIỂM DUYỆT (QC AUDIT CHECKLIST)
Khi thực hiện QC một chương trong bất kỳ dự án nào:
1. [ ] **Format đoạn văn:** Rà soát toàn bộ file xem các đoạn văn và lời thoại đã cách nhau đúng 1 dòng trống (`\n\n`) chưa.
2. [ ] **Frontmatter:** Đảm bảo phần đầu file có `--- title: ... ---` đúng chuẩn nếu có yêu cầu.
3. [ ] **Lời tác giả (Author's Note):** Nếu cuối chương có ghi chú hoặc lời tác giả, phải phân tách bằng đường kẻ ngang `---` và tiêu đề `### Lời tác giả` (hoặc `### Ghi chú`), các đoạn bên dưới cũng cách nhau 1 dòng trống.
4. [ ] **Glossary & Xưng hô:** Đối chiếu danh xưng, đại từ ngôi 3 và xưng hô đối thoại theo đúng file `AGENTS.md` / `characters.md` của dự án tương ứng (riêng với các bộ trong `novel_projects/**`, áp dụng quy chuẩn phân ngôi `anh`, `cậu`, `y`, `hắn` theo [novel_pronoun_conventions.md](file:///d:/Nhung/RIDI/trans-assistant/.agents/rules/novel_pronoun_conventions.md); các file ngoài `novel_projects` như `input/qc` tuân thủ glossary riêng). **Đặc biệt trong bối cảnh hiện đại:** Kiểm tra đồng bộ cặp xưng hô đối thoại: nếu người nói xưng "tao" thì bắt buộc chỉ được gọi người nghe là "mày" (cấm đá ngôi xưng `tao` gọi `anh`/`cậu`/`ngươi`).
5. [ ] **Bảo toàn hậu tố tiếng Hàn:** Tuân thủ tuyệt đối Quy tắc 3 bên dưới, không bắt lỗi lạm dụng hậu tố `-ie`, `-ah`.
6. [ ] **Khử đuôi cảm thán / trợ từ thừa cuối câu tự sự:** Quét toàn bộ câu trần thuật ngoài ngoặc kép `“...”`, bắt và gọt sạch lỗi lặp đuôi **`“mà thôi”`**, **`“rồi”`**, **`“thôi”`**, **`“mất thôi”`**, **`“mất rồi”`**, **`“mất”`** theo đúng Quy tắc 4 bên dưới.

## 3. QUY TẮC HẬU TỐ XƯNG HÔ TIẾNG HÀN KHI QC (-ie, -ah, -yah, ...)
- **TUYỆT ĐỐI KHÔNG BẮT LỖI LẠM DỤNG HẬU TỐ:**
  - Không bắt lỗi, không cảnh báo, không phàn nàn và không trừ điểm khi bản dịch giữ lại các hậu tố thân mật tiếng Hàn sau tên riêng như `-ie`, `-ah`, `-yah` (ví dụ: `Yoohyun-ie`, `Yerim-ie`, `Yoojin-ie`, `Peace-ie`, `Yoohyun-ah`, `Yerim-ah`, `Peace-ah`...).
  - **Hợp lệ ở cả thoại và văn trần thuật:**
    - Trong lời gọi / hội thoại: `Yoohyun-ah`, `Yerim-ah`, `Peace-ah`... là cách xưng hô thân mật tự nhiên theo chuẩn nguyên tác.
    - Trong văn kể / trần thuật ngôi thứ ba / suy nghĩ của nhân vật: `Yoohyun-ie`, `Yerim-ie`, `Peace-ie`... là phong cách dịch hợp lệ để giữ sắc thái gần gũi, gắn kết gia đình / tình cảm của nhân vật (như góc nhìn người anh/người nuôi dưỡng của Han Yoojin).
  - **Nghiêm cấm trong Báo cáo QC:**
    - Tuyệt đối **KHÔNG** gán nhãn việc xuất hiện `-ie`, `-ah`, `-yah` là "lỗi hành văn", "lạm dụng đuôi `-ie`", "thừa đuôi `-ie`", "lặp lại hậu tố", hay "thừa thãi".
    - Tuyệt đối **KHÔNG** đề xuất xóa bỏ các hậu tố này trong cột "Đề xuất sửa tối thiểu (Minimal Patch)" nếu câu dịch không có lỗi nào khác.
  - **Phạm vi kiểm duyệt thực sự:** Chỉ bắt lỗi xưng hô nếu dịch sai lệch so với `characters.md` (ví dụ: tự ý đổi đại từ sai vai vế, Yerim xưng "cháu" thay vì "tôi", gọi cấp trên bằng "cậu ấy" thay vì "Cục trưởng/anh ấy", dịch sai nghĩa gốc, dịch sót hoặc thêm thắt tình tiết).

## 4. QUY TẮC KHỬ ĐUÔI CẢM THÁN & TRỢ TỪ TÌNH THÁI THỪA TRONG TỰ SỰ (ANTI-MODAL TAIL SPAM IN NARRATIVE)
- **Hiện tượng lỗi nghiêm cấm trong `novel_projects/**`:**
  - Do ảnh hưởng ngữ pháp nguyên tác (`了`, `而已`, `罢了`, `掉了` trong tiếng Trung; `-버렸다`, `-고 말았다`, `-뿐이었다`, `-었다` trong tiếng Hàn), bản dịch rất dễ mắc bệnh treo hàng loạt trợ từ cảm thán/tình thái ở cuối câu văn tự sự: **`... mà thôi.`**, **`... rồi.`**, **`... thôi.`**, **`... mất thôi.`**, **`... mất rồi.`**, **`... mất.`** làm nhịp văn lê thê, rườm rà, ủy mị và sặc mùi dịch máy.
- **Quy tắc gọt câu tự sự đanh gọn (áp dụng cho toàn bộ văn trần thuật ngoài `“...”`):**
  1. **Xóa đuôi `rồi` / `mất` / `mất rồi` ở câu tả hành động, trạng thái hoàn thành:** Thay bằng động từ/tính từ dứt khoát hoặc dùng phó từ chỉ thời gian (`đã`, `vừa`, `liền`, `chợt`) ở trước động từ thay vì treo đuôi cuối câu.
     - *Sai:* `Nước mắt trào ra mất rồi.` / `Hắn đi xa rồi.` / `Cửa bị chắn mất.`
     - *Chuẩn:* `Nước mắt trào ra.` / `Hắn đã đi xa.` / `Cánh cửa bị chắn kín.`
  2. **Xóa đuôi `mà thôi` / `thôi` ở cấu trúc giới hạn (`chỉ ... mà thôi`):** Chỉ giữ `chỉ`, `chỉ là`, `chẳng qua` ở đầu mệnh đề, cắt bỏ hoàn toàn đuôi `mà thôi` / `thôi` cuối câu.
     - *Sai:* `Đó chỉ là ảo giác nhất thời mà thôi.` / `Cậu chỉ muốn yên tĩnh một lát thôi.`
     - *Chuẩn:* `Đó chẳng qua chỉ là ảo giác nhất thời.` / `Cậu chỉ muốn yên tĩnh một lát.`
  3. **Xóa đuôi `mất thôi` ở câu phán đoán / miêu tả tâm lý:** Chuyển về cấu trúc khẳng định sắc nét (`ắt sẽ`, `sớm muộn cũng`, `như sắp`, `suýt chút nữa`).
     - *Sai:* `Cứ thế này thì điên mất thôi.` / `Tim cậu như muốn nhảy ra ngoài mất thôi.`
     - *Chuẩn:* `Cứ tiếp tục thế này ắt sẽ phát điên.` / `Tim cậu như chực nhảy khỏi lồng ngực.`
- **Định mức kiểm duyệt QC:**
  - Cắt giảm **90–95%** các đuôi trên trong văn trần thuật; **cấm tuyệt đối** 2 câu/đoạn trần thuật liên tiếp hoặc gần nhau kết thúc bằng trợ từ tình thái.
  - **Không sửa nhầm:** Giữ tự nhiên trong lời thoại trực tiếp `“...”` theo ngữ khí nhân vật, và giữ nguyên động từ thực nghĩa `mất` (*biến mất*, *mất tích*, *đánh mất*, *mất mạng*).

## 5. QUY TẮC TOÀN SOURCE DÀNH CHO CODING AGENT (ZERO GOOGLE API KEY MANDATE)
- **Tự thân dịch & xử lý trực tiếp:** Trên toàn bộ source, khi người dùng yêu cầu dịch thuật hoặc xử lý file, AI Code Agent (Coding Agent trong Antigravity IDE) **BẮT BUỘC PHẢI tự mình đọc nguyên tác (`source.md`) và dịch/xử lý trực tiếp** bằng ngữ cảnh và năng lực ngôn ngữ của chính Agent.
- **NGHIÊM CẤM DÙNG TOOL GỌI GOOGLE API KEY:** Tuyệt đối **KHÔNG** được khởi chạy bất kỳ script Python, batch file hay tool bên ngoài nào tiêu tốn `GEMINI_API_KEY` / Google API Key (như `google.genai`, `GEMINI_API_KEY_x`...). Áp dụng cho mọi tác vụ trên toàn bộ source code nhằm triệt tiêu các lỗi 429 Resource Exhausted (hạn mức RPM), 503 Service Unavailable và không tiêu hao quota của người dùng.
- **Thực thi trọn vẹn:** Agent tự đọc `source.md` -> tự dịch từng đoạn 1:1 -> ghi file `translation.md` -> tự làm báo cáo `qc_report.md` -> cập nhật `meta.json` và `timeline.json`.

