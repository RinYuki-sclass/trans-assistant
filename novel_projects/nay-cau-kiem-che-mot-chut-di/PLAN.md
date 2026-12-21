# KẾ HOẠCH TRIỂN KHAI DỊCH THUẬT: NÀY! CẬU KIỀM CHẾ MỘT CHÚT ĐI!

## 1. Tổng quan Dự án
- **Tên tiếng Việt:** Này! Cậu Kiềm Chế Một Chút Đi!
- **Tên gốc:** 《喂！你克制一点啊！》 — Tác giả: Lục Giác Tuyết (六角雪)
- **Ngôn ngữ:** Trung $\rightarrow$ Việt
- **Tổng số chương raw:** **52 chương** (`ch_001` – `ch_052`, Chính văn hoàn; `ch_046` & `ch_048` bổ sung đầy đủ từ nguồn `xbanxia`).
- **Ngôi kể & Xưng hô chuẩn:** Thẩm Kế = `cậu`, Thánh Lộ = `hắn`.

---

## 2. Phân chia Arc & Mốc Xưng hô
- **Arc 1 (Ch 001 – 015): Thí nghiệm xuyên không & Đụng độ tại Nhà thờ Cự Thần**
  - Thẩm Kế xuyên về năm 4222 thời đại Ca Nhã, ám sát Thánh Lộ bất thành và bị kẹt trong vòng vây tổ chức Sa Tinh.
  - Xưng hô: Thẩm Kế (`tôi` – `anh`/`Thánh Lộ`/`ngươi`), Thánh Lộ (`ta`/`tôi` – `cậu`/`Thẩm Kế`/`bảo bối`).
- **Arc 2 (Ch 016 – 036): Giam giữ, Đánh dấu & Thân mật**
  - Từ giằng co sang quấn quýt thể xác, Thánh Lộ chủ động cầu cắn tuyến thể và lộ rõ sự ỷ lại.
  - Xưng hô chuyển cố định sang **`em` (Thẩm Kế) – `anh` (Thánh Lộ)** khi xác lập quan hệ.
- **Arc 3 (Ch 037 – 052): Bí mật Đa Nặc Vạn, Thân thế & Tận thế Ca Nhã**
  - Kết nối trực tiếp với hệ liệt *Sau Khi Giả Beta, Tôi Cưới Được Nguyên Soái Alpha Tuyệt Vời Nhất* (xuất hiện Thẩm Y), giải quyết nút thắt tận thế Ca Nhã và cái kết HE.
  - Xưng hô cố định **`em` – `anh`**.

---

## 3. Lộ trình Thực thi Mini-Batch
- **Batch 1 (Ch 001 – 010):** Dùng model `inherit` / `pro` cho `ch_001`–`ch_005` để định hình văn phong hài hước pha u tối của cặp đôi; `flash` cho `ch_006`–`ch_010`.
- **Batch 2 (Ch 011 – 025):** Chia 3 worker song song (5 chương/worker, model `flash`).
- **Batch 3 (Ch 026 – 040):** Chia 3 worker song song (5 chương/worker, model `flash`).
- **Batch 4 (Ch 041 – 052):** Chia 3 worker song song (4 chương/worker, model `flash`; lưu ý `ch_046` & `ch_048` là bản Phồn thể từ `xbanxia`).
- **QC tổng hợp cuối mỗi Batch:** Chạy script Python kiểm tra 1:1 số đoạn, `\n\n`, ngoặc kép cong `“...”`, không sót chữ Hán, không đệm đuôi cảm thán thừa trong câu tự sự, và đồng bộ `TOC.md` + `chapters_index.json`.

---

## 4. Ghi chú 6 Phiên ngoại VIP (Chưa có Free Raw)
- **Nguồn gốc JJWXC:** https://www.jjwxc.net/onebook.php?novelid=8252846
  - **Ch 53 (PN 1):** `变态跟踪。`
  - **Ch 54 (PN 2):** `见个家长。`
  - **Ch 55 (PN 3):** `【亲爱的星友们，跟男朋友有很大的年龄差，最近男朋友对我有点冷淡……`
  - **Ch 56 (PN 4):** `终于怀孕。`
  - **Ch 57 (PN 5):** `真的不乖。`
  - **Ch 58 (PN 6):** `伴侣关系。`
