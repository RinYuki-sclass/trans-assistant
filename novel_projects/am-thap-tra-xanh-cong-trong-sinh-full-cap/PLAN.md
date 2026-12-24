# Kế Hoạch Dịch Thuật: Âm Thấp Trà Xanh Công Trọng Sinh Full Cấp

## 1. Tổng Quan Tiến Độ
- **Tên truyện:** Âm Thấp Trà Xanh Công Trọng Sinh Full Cấp (`阴湿绿茶攻满级重生后`)
- **Tác giả:** Miên Vô Thành Miên (眠毋成眠)
- **Ngôn ngữ gốc:** Tiếng Trung (JJWXC `novelid=9074657`)
- **Tổng số chương gốc:** **99 chương** (71 chương chính văn + 28 chương phiên ngoại)
- **Trạng thái Raw hiện có (`83/99` chương):**
  - ✅ **15 chương Free (`ch_001`–`ch_015`):** Đã có raw & **đã dịch xong** (`15/15`).
  - ✅ **68 chương VIP (`ch_016`–`ch_071`, `ch_078`–`ch_083`, `ch_094`–`ch_099`):** Đã crawl đầy đủ và giải mã `jjwxcfont` sạch 100%, **sẵn sàng dịch**.
  - 📱 **16 chương `[福利番外]` (`ch_072`–`ch_077`, `ch_084`–`ch_093`):** Khóa hiển thị trên web PC (`App Only`), chờ nạp text bổ sung từ App nếu muốn dịch.

---

## 2. Phân Chia Arc & Mốc Xưng Hô

### Arc 1 (Đã dịch xong): Hành Tinh Rác & Nhặt Vợ Về Nhà (`ch_001`–`ch_015`)
- **Nội dung:** Chu Đồng Phong trọng sinh về hành tinh rác, cứu Thương Trạc Trần bị trọng thương, đóng vai *"Phong Phong"* ngoan ngoãn vô hại, chính thức trở thành *"Dẫn đường độc quyền"*.
- **Xưng hô:** Chu Đồng Phong → Thương Trạc Trần chốt **`em - anh`**; Thương Trạc Trần → Chu Đồng Phong chốt **`anh - cậu` / `Phong Phong`**.
- **Ngôi 3:** Công = **`cậu`**, Thụ = **`hắn`**.

### Arc 2 (Sẵn sàng dịch): Đế Đô, Hào Môn & Tháo Mặt Nạ (`ch_016`–`ch_057`)
- **Nội dung:** Trở về Đế đô / gia tộc họ Thương & họ Chu, xử lý thế lực phản diện, Chu Đồng Phong tiếp tục diễn trà xanh bám vợ đồng thời âm thầm hồi phục thể chất (cao dần lên) và thu hồi sổ tư liệu.
- **Lưu ý dịch thuật:** Rà soát kỹ mốc Chu Đồng Phong trổ mã (cao `1m70 → 1m95`) và rớt áo giáp ở cuối arc để cập nhật `AGENTS.md` / `memory/relationships.json` nếu có bước ngoặt xưng hô.

### Arc 3 (Sẵn sàng dịch): Lật Bài, Xác Lập Đôi Lứa & Kết Chính Văn (`ch_058`–`ch_071`)
- **Nội dung:** Thương Trạc Trần rớt áo giáp / nhận ra chân tướng (`ch_058`), độ tương thích 100% & thức tỉnh Dẫn đường cấp SSS (`ch_066–067`), đêm tân hôn & hợp nhất hai thế giới (`ch_070–071`).
- **Model khuyến nghị:** Ưu tiên `inherit` / `pro` cho các chương cao trào (`ch_058`–`ch_071`) để giữ văn phong sắc nét và đồng bộ xưng hô sau khi lật bài.

### Phiên Ngoại VIP (Sẵn sàng dịch): Đời Sống Hôn Nhân & Roleplay (`ch_078`–`ch_083`, `ch_094`–`ch_099`)
- **Nội dung:**
  - `ch_078`–`ch_083`: Hóa thú, livestream đám cưới toàn vũ trụ, áo len hở lưng, sổ tư liệu bị phát hiện, bảo mẫu ở quê.
  - `ch_094`–`ch_099`: Roleplay (*Thợ sửa ống nước & vợ người*, *Chồng & vợ người*, *Thổ phỉ cướp dâu*, *Dũng sĩ cứu công chúa*).
- **Phiên ngoại `App Only` (Tạm bỏ qua đến khi có raw):**
  - `ch_072`–`ch_077`: *Bí mật của anh kế* (6 chương).
  - `ch_084`–`ch_093`: *Ly nào cũng rót đầy* (10 chương).

---

## 3. Kế Hoạch Thực Thi Mini-Batch (68 Chương VIP Đã Có Raw)

Áp dụng kiến trúc **Mini-Batch Song Song** (3–5 chương/worker, chạy song song 2–3 worker mỗi đợt; Main Orchestrator kiểm tra 1:1, `\n\n`, Mục 13, sinh `meta.json` và đồng bộ `TOC.md` / `timeline.json` sau mỗi đợt):

| Đợt | Phạm vi | Số chương | Phân bổ worker | Model | Trọng tâm |
|---|---|---|---|---|---|
| **Đợt 1 (Done)** | `ch_001`–`ch_015` | 15 | — | — | ✅ Đã hoàn thành dịch & đồng bộ. |
| **Đợt 2** | `ch_016`–`ch_030` | 15 | 3 workers (5 ch/worker) | `flash` | Nhập gia tộc họ Thương, hài hước tinh tế, giữ vững xưng hô `em - anh`. |
| **Đợt 3** | `ch_031`–`ch_045` | 15 | 3 workers (5 ch/worker) | `flash` | Đấu đá hào môn họ Chu, hồi phục sức mạnh & sổ tư liệu. |
| **Đợt 4** | `ch_046`–`ch_057` | 12 | 3 workers (4 ch/worker) | `flash` | Đẩy cao trào thả thính, giăng bẫy thu lưới phe phản diện. |
| **Đợt 5** | `ch_058`–`ch_071` | 14 | 3 workers (4–5 ch/worker) | `inherit` / `pro` | Rớt áo giáp, thức tỉnh SSS, đêm tân hôn & kết chính văn (`ch_071`). |
| **Đợt 6** | `ch_078`–`ch_083`, `ch_094`–`ch_099` | 12 | 3 workers (4 ch/worker) | `flash` | Hoàn tất toàn bộ 12 chương phiên ngoại VIP đã có raw. |
| **Bổ sung (Tùy chọn)** | `ch_072`–`ch_077`, `ch_084`–`ch_093` | 16 | — | — | Dịch bổ sung ngay khi người dùng nạp text từ App Tấn Giang. |
