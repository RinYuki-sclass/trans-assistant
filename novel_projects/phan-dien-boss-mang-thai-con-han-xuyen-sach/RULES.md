# BỘ QUY CHUẨN DỊCH THUẬT (TRANSLATION RULES)
## DỰ ÁN: PHẢN DIỆN BOSS MANG THAI CON HẮN [XUYÊN SÁCH] (反派BOSS怀了他的孩子[穿书])

---

## ⛔ PHẦN 1: QUY TẮC TỐI THƯỢNG

1. **Universal Zero Google API Key Mandate:** 100% công đoạn (Pre-scan, Dịch, QC, Lorekeeper) do AI Agent tự thân thực hiện trực tiếp. Cấm gọi script/API ngoài dùng `GOOGLE_API_KEY` / `GEMINI_API_KEY`.
2. **Zero Conversational Pause:** Khi chạy batch tự hành, Agent xử lý liên hoàn không tự dừng hỏi giữa chừng.

---

## 📖 PHẦN 2: BẢO TOÀN NGUYÊN TÁC & ĐỊNH DẠNG

1. **1:1 Paragraph Alignment:** Số đoạn của `translation.md` phải bằng chính xác số đoạn của `source.md`.
2. **Khoảng cách chuẩn `\n\n`:** Mọi đoạn cách nhau đúng 1 dòng trống (`\n\n`).
3. **Dấu thoại `“...”`:** Dùng ngoặc kép cong tiếng Việt `“...”`, không dùng `- ` đầu dòng hoặc ngoặc thẳng `"..."`.

---

## 👥 PHẦN 3: NHÂN VẬT & MA TRẬN XƯNG HÔ (ĐƠN TÔN - ĐƠN NGHĨA)

### 3.1. Trần Thuật Ngôi 3 (Một Dòng Một Vua)
- **Nhan Húc Chi (`颜旭之`)** — Công chính: cố định **`y`**.
- **Tuân Tiêu (`荀箫`)** — Thụ chính (Phản diện BOSS): cố định **`hắn`**.
- **Nam chính nguyên tác / Phản diện phụ:** dùng **`gã`**, **`tên kia`**, **`ông ta`** hoặc gọi thẳng tên. Tuyệt đối không để lẫn `hắn` với Tuân Tiêu trong cùng một đoạn đối đầu.

### 3.2. Ma Trận Xưng Hô Đối Thoại (Chốt Cứng Theo Giai Đoạn)

| Cặp Giao Tiếp | Giai Đoạn & Mốc Chuyển | Người Nói | Tự Xưng | Gọi Đối Phương | Ghi Chú |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **Nhan Húc Chi ↔ Tuân Tiêu** | **Giai đoạn 1:** Sơ ngộ / Tỉ thí / Đồ đệ nấu rượu | Nhan Húc Chi | **ta** | **ngươi** / **huynh đệ** / **Tiêu** | Phong thái giang hồ phóng khoáng, trêu chọc. |
| | | Tuân Tiêu | **ta** | **ngươi** / **Nhan huynh** | Kiềm chế, ẩn nhẫn thân phận thật. |
| | **Mốc chuyển:** Sau Đại hội Võ lâm (Tuân Tiêu vác bụng bầu đòi danh phận) | — | — | — | Ghi mốc chương cụ thể vào `memory/relationships.json`. |
| | **Giai đoạn 2:** Xác lập quan hệ phu phu / Dưỡng thai | Nhan Húc Chi | **ta** | **ngươi** / **A Tiêu** | Dỗ dành, sủng nịnh, nhận trách nhiệm. |
| | | Tuân Tiêu | **ta** | **ngươi** / **Nhan Húc Chi** | Bá đạo nhưng mềm lòng trước y. |
| **Nhan Húc Chi ↔ Giang hồ nhân sĩ** | Toàn truyện | Nhan Húc Chi | **ta** / **tại hạ** | **ngươi** / **các hạ** | Chuẩn văn phong võ hiệp trung cổ. Cấm dùng `tao - mày` trong bối cảnh võ lâm. |

---

## 📚 PHẦN 4: BẢNG THUẬT NGỮ VÕ HIỆP (GLOSSARY)

- **穿书** → xuyên sách
- **反派BOSS** → phản diện BOSS / đại phản diện
- **武林大会** → Đại hội Võ lâm
- **走火入魔** → tẩu hỏa nhập ma
- **内力 / 真气** → nội lực / chân khí
- **酿酒学徒** → đồ đệ nấu rượu
- **白莲花** → bạch liên hoa
- **生子** → sinh tử / mang thai

---

## 🔍 PHẦN 5: TIÊU CHUẨN KIỂM ĐỊNH QC 6 LỚP

1. **Paragraph Count 1:1:** Chênh lệch số đoạn = 0.
2. **Spacing Consistency:** 100% cách nhau `\n\n`.
3. **Dialogue Quotes:** 100% dùng ngoặc kép cong `“...”`.
4. **Pronoun Binding:** Nhan Húc Chi = `y`, Tuân Tiêu = `hắn`; đối thoại đúng Đơn Tôn - Đơn Nghĩa; 0 lỗi đá ngôi.
5. **Completeness & De-AI:** Không sót chữ Hán, không thêm bớt nội dung, văn phong võ hiệp hài hước mượt mà.
6. **Zero External API:** 100% Agent tự thân thực hiện.
