# Kế Hoạch Dịch Thuật: Âm Thấp Trà Xanh Công Trọng Sinh Full Cấp

## 1. Tổng Quan
- **Tên truyện:** Âm Thấp Trà Xanh Công Trọng Sinh Full Cấp (`阴湿绿茶攻满级重生后`)
- **Tác giả:** Miên Vô Thành Miên (眠毋成眠)
- **Ngôn ngữ gốc:** Tiếng Trung (JJWXC `novelid=9074657`)
- **Tổng số chương gốc:** 98 chương (363,524 chữ)
- **Raw hiện có:** **15 chương miễn phí** (`ch_001`–`ch_015`, ~65,300 chữ, trung bình ~4,350 chữ/chương)
- **Phần còn thiếu:** **83 chương VIP** (`ch_016`–`ch_098`) chưa có bản mirror miễn phí công khai (`52shuku` chưa lưu). Cần nạp thêm raw nếu người dùng có nguồn TXT/VIP.

---

## 2. Phân Chia Arc & Mốc Xưng Hô

### Arc 1 (Hiện có raw): Hành Tinh Rác & Nhặt Vợ Về Nhà (`ch_001`–`ch_015`)
- **Nội dung:** Chu Đồng Phong trọng sinh về hành tinh rác, chờ đợi bị ép cưới nhưng bất ngờ nhặt được Thương Trạc Trần trọng thương rơi xuống; cậu dùng khoang trị liệu tự chế cứu hắn, đóng vai *"Phong Phong"* ngoan ngoãn vô hại, chính thức gắn mác *"Dẫn đường độc quyền"* cho vị Công tước Bạch Hổ.
- **Xưng hô:** Chu Đồng Phong → Thương Trạc Trần chốt **`em - anh`**; Thương Trạc Trần → Chu Đồng Phong chốt **`anh - cậu` / `Phong Phong`**.
- **Ngôi 3:** Công = **`cậu`**, Thụ = **`hắn`**.

### Arc 2+ (Chờ nạp raw VIP): Trở Về Đế Đô / Hào Môn / Tháo Mặt Nạ (`ch_016`–`ch_098`)
- Khi có raw tiếp theo sẽ rà soát mốc đổi chiều cao/vai vế để cập nhật `AGENTS.md` và `memory/relationships.json` nếu cần.

---

## 3. Kế Hoạch Thực Thi Mini-Batch (Cho 15 Chương Hiện Có)

| Đợt | Phạm vi | Phân bổ worker | Model | Mục tiêu |
|---|---|---|---|---|
| **Batch 1** | `ch_001`–`ch_005` (5 chương) | 1 worker | `inherit` / `pro` | Định hình giọng văn hài hước tếu táo, từ vựng Lính gác–Dẫn đường, xưng hô `em - anh`. |
| **Batch 2** | `ch_006`–`ch_010` (5 chương) | 1 worker | `flash` | Duy trì mạch ngọt sủng tinh thần thể (cáo × hổ), ghen tuông hài. |
| **Batch 3** | `ch_011`–`ch_015` (5 chương) | 1 worker | `flash` | Cao trào nhỏ ở hành tinh rác, xác lập *"Dẫn đường độc quyền"*. |
| **QC tổng** | `ch_001`–`ch_015` | Main Orchestrator | Script Python | Kiểm tra khớp 1:1, `\n\n`, Mục 13, sinh `meta.json`, cập nhật `TOC.md` và `timeline.json`. |
