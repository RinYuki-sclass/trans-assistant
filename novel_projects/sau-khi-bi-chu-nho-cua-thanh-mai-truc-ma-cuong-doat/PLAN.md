# 🗺️ KẾ HOẠCH TRIỂN KHAI DỊCH THUẬT (PLAN)
## SAU KHI BỊ CHÚ NHỎ CỦA THANH MAI TRÚC MÃ CƯỠNG ĐOẠT (《被竹马小叔巧取豪夺以后》)

> **Tác giả:** Khương Tiêu Ngư Quyển (姜椒鱼卷)  
> **Quy mô dự án:** 31 chương đã nạp sẵn trong `chapters/ch_001` – `chapters/ch_031`  
> **Chủ đề chính:** Chủ công, Đô thị hào môn, Đổi thụ, Cưới trước yêu sau, Giới giải trí, Thanh lãnh mỹ nhân công (Đàm Châm) × Tổng tài quyền thế thụ (Dung Giam), Ngọt sảng, HE.

---

## 🎯 1. MỤC TIÊU CỐT LÕI

1. **Chất Lượng Văn Phong:**
   - Khắc họa rõ khí chất **thanh lãnh, trầm tĩnh, sắc sảo** của Đàm Châm (không yếu đuối, không lụy tình tra nam) và phong thái **quyền lực, áp bức, thâm sâu khó lường nhưng cưng chiều công** của Dung Giam.
   - Giữ nhịp sảng văn Tấn Giang: vả mặt tra nam Dung Huyền và bạch liên hoa Lục Ninh Vãn dứt khoát, tình cảm giữa Đàm Châm và Dung Giam tiến triển đầy lực kéo (căng thẳng – ám muội – ngọt sảng).
2. **Kỷ Luật Định Dạng & Kỹ Thuật (Zero Tolerance):**
   - **Zero Google API Key Mandate:** AI Code Agent tự thân đọc `source.md`, đối chiếu quy chuẩn và dịch trực tiếp. Tuyệt đối không gọi API ngoài.
   - **1:1 Paragraph Alignment:** Số đoạn tiếng Việt trong `translation.md` phải khớp chính xác 1:1 với `source.md`.
   - **Khoảng cách `\n\n` & Ngoặc kép `“...”`:** Mọi đoạn văn và lời thoại cách nhau đúng 1 dòng trống (`\n\n`), lời thoại đặt trong ngoặc kép cong `“...”`.
   - **Không Đá Ngôi:** Trần thuật ngôi 3 tách bạch: Đàm Châm = **"cậu"**, Dung Giam = **"anh"** (hoặc **"hắn"** khi nhấn mạnh khí thế áp bức), Dung Huyền = **"gã"** / **"hắn"**.

---

## 📅 2. PHÂN KỲ TRIỂN KHAI THEO CỐT TRUYỆN (ARCS)

| Giai đoạn | Phạm vi chương | Trọng tâm nội dung |
| :--- | :--- | :--- |
| **Arc 1: Đêm Mưa Vỡ Mộng & Lĩnh Chứng** | Chương 1 – Chương 10 | Bắt gặp Dung Huyền và Lục Ninh Vãn dây dưa; được Dung Giam đón về; quyết định đổi đối tượng kết hôn, đăng ký kết hôn chớp nhoáng và dọn về ở chung. |
| **Arc 2: Cưới Trước Yêu Sau & Vả Mặt Tra Nam** | Chương 11 – Chương 21 | Cuộc sống hôn nhân với "chú nhỏ"; sự nghiệp giới giải trí của Đàm Châm khởi sắc nhờ hậu thuẫn; Dung Huyền – Lục Ninh Vãn liên tiếp mất mặt và trả giá. |
| **Arc 3: Chân Tình Bộc Lộ & Viên Mãn** | Chương 22 – Chương 31 | Gỡ bỏ lớp phòng bị, xác lập tình cảm thật sự giữa Đàm Châm và Dung Giam; thanh lý triệt để mâu thuẫn gia tộc và kết thúc HE ngọt sảng. |

---

## 🚀 3. KẾ HOẠCH BATCH DỊCH TỰ HÀNH

| Đợt chạy (Batch) | Phạm vi | Trọng tâm thực hiện |
| :--- | :--- | :--- |
| **Batch 1** | Chương 1 – 5 | Khởi động, chốt cứng xưng hô Đàm Châm – Dung Giam – Dung Huyền – Lục Ninh Vãn, kiểm tra chuẩn 1:1. |
| **Batch 2** | Chương 6 – 15 | Tăng tốc mạch cưới trước yêu sau, cập nhật `memory/characters.json` và `memory/relationships.json`. |
| **Batch 3** | Chương 16 – 23 | Hoàn thiện tuyến giới giải trí & vả mặt tra nam. |
| **Batch 4** | Chương 24 – 31 | Cao trào tình cảm, hoàn tất toàn bộ 31 chương và đồng bộ `TOC.md`. |

---

## 🔍 4. QUY TRÌNH KIỂM SOÁT CHẤT LƯỢNG (QC CHECKLIST)

1. `[ ]` **Paragraph Count Check:** Số đoạn `translation.md` = Số đoạn `source.md`.
2. `[ ]` **Spacing Check:** Giữa các đoạn đúng `\n\n`, không dính dòng.
3. `[ ]` **Pronoun Audit:** Đơn tôn – đơn nghĩa theo đúng `RULES.md`; không đá ngôi trần thuật (`cậu` / `anh`) và không phạm luật `tao - mày`.
4. `[ ]` **Quote Normalization:** Thoại dùng `“...”`, không dùng `-`.
5. `[ ]` **Sync Memory:** Cập nhật nhân vật mới, mốc đổi xưng hô và sự kiện vào `memory/` sau mỗi batch.
