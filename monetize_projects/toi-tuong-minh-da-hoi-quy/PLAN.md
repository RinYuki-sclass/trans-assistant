# 🗺️ TRANSLATION & MONETIZATION PLAN — *I Thought I Regressed!* (`toi-tuong-minh-da-hoi-quy`)

- **Nguồn Raw:** `../../novel_projects/toi-tuong-minh-da-hoi-quy/chapters/ch_001` $\rightarrow$ `ch_008` (**8/8 tập chính văn + ngoại truyện kết thúc**, tổng **2.715 đoạn**, đã kiểm tra đầy đủ).
- **Đầu ra EN (chuẩn 1:1):** `./chapters_en/ch_001.md` $\rightarrow$ `./chapters_en/ch_008.md`.
- **Sàn xuất bản:** **`foxaholic.com`** *(hoặc `18.foxaholic.com` nếu kiểm tra có cảnh R-18 trần trụi)* + **Ko-fi** (**Độc quyền 100% — chưa có bản EN trên Novel Updates**).
- **Quy chuẩn áp dụng:** [RULES.md](file:///d:/Nhung/RIDI/trans-assistant/monetize_projects/toi-tuong-minh-da-hoi-quy/RULES.md) & [glossary_en.json](file:///d:/Nhung/RIDI/trans-assistant/monetize_projects/toi-tuong-minh-da-hoi-quy/glossary_en.json).

---

## 📊 1. KIỂM KÊ NGUỒN HIỆN CÓ (SOURCE AUDIT)

Bộ này có đặc thù **nguồn đa ngôn ngữ** và **mỗi tập RIDI rất dài** (244–551 đoạn/tập):

| Tập | Tiêu đề | Ngôn ngữ `source.md` | Số đoạn | Chiến lược xử lý |
| :---: | :--- | :---: | :---: | :--- |
| `ch_001` | *Why Isn't This Working?* (Sao Cái Này Lại Không Được?) | **VI** | 254 | Dịch VI $\rightarrow$ EN chuẩn Tây phương huyễn huyễn + De-AI + Guardian |
| `ch_002` | *No Money* (Không Có Tiền) | **VI** | 294 | Dịch VI $\rightarrow$ EN + De-AI + Guardian |
| `ch_003` | *This Makes Things Difficult for Me* (이러시면 곤란합니다.) | **KR** | 323 | Dịch trực tiếp KR $\rightarrow$ EN + De-AI + Guardian |
| `ch_004` | *Even Extinguished Fires Should Be Checked Again* (꺼진 불도 다시 보자) | **KR** | 551 | Dịch trực tiếp KR $\rightarrow$ EN + De-AI + Guardian (chia 2 lượt đọc/dịch vì 551 đoạn) |
| `ch_005` | *Autumn Daffodils* (가을의 수선화) | **EN (thô)** | 488 | **Biên tập & De-AI** (xóa `—` trần thuật, nâng mượt văn phong, khóa tên/đại từ qua Guardian) |
| `ch_006` | *A Cult and 5 Gold* (사이비와 5골드) | **KR** | 453 | Dịch trực tiếp KR $\rightarrow$ EN + De-AI + Guardian |
| `ch_007` | *Everything Done for Love* (사랑으로 한 모든 것) | **KR** | 244 | Dịch trực tiếp KR $\rightarrow$ EN + De-AI + Guardian |
| `ch_008` | *Epilogue* (Ngoại truyện kết thúc) | **KR** | 108 | Dịch trực tiếp KR $\rightarrow$ EN + De-AI + Guardian |

---

## 📦 2. LỘ TRÌNH DỊCH THEO BATCH (4 BATCH)

Chia 8 tập dài thành **4 Batch** cân đối theo ngôn ngữ nguồn và khối lượng đoạn văn:

| Batch | Phạm vi | Khối lượng | Trọng tâm cốt truyện & Xử lý kỹ thuật | Mục tiêu xuất bản | Trạng thái |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **Batch 1** | **Ch. 001 – Ch. 002** | 548 đoạn *(VI $\rightarrow$ EN)* | Hết hồi quy lần thứ 42 sau khi đè Đại Công tước Kayden; bỏ trốn bất thành, bị bắt về dinh và nhận lời cầu hôn; khủng hoảng tài chính tân hôn. | **FREE LAUNCH PACK** (tách thành **Ch. 1–6** trên Foxaholic + tạo trang Novel Updates). | ⬜ Pending |
| **Batch 2** | **Ch. 003 – Ch. 004** | 874 đoạn *(KR $\rightarrow$ EN)* | Chuẩn bị quà sinh nhật cho Kayden, phát hiện ánh mắt theo dõi ngoài phố (phép dò tìm), tiệc sinh nhật & công bố kết hôn gây chấn động giới quý tộc. | **FREE / BUFFER** (tách thành **Ch. 7–14**: giữ Ch. 7–8 Free, còn lại đưa vào kho Coin). | ⬜ Pending |
| **Batch 3** | **Ch. 005** | 488 đoạn *(EN thô $\rightarrow$ Clean EN)* | Tuyến điều tra tổ chức tội phạm / pháp sư hắc ám (`Solomon Grundy` rhyme, án mạng kho hàng). **Chỉ cần biên tập + `novel-deai-humanizer` + `novel-consistency-guardian`.** | **VIP COIN BUFFER** (tách thành **Ch. 15–18**). | ⬜ Pending |
| **Batch 4** | **Ch. 006 – Ch. 008** | 805 đoạn *(KR $\rightarrow$ EN)* | Bức thư xanh của Victor Michel, tiến cử Công chúa Abigail, sự cố Đồng bằng Sturatia, màn giải cứu của Kayden và **Epilogue** viên mãn. | **FINALE & KO-FI BONUS** (tách thành **Ch. 19–24**, chốt hoàn tất bộ). | ⬜ Pending |

---

## 💰 3. KẾ HOẠCH KIẾM TIỀN (MONETIZATION & RELEASE SCHEDULE)

1. **Chiến lược tách chương khi đăng (Rất quan trọng với truyện RIDI):**
   - Trong `chapters_en/`, vẫn giữ nguyên 8 file `ch_001.md` $\rightarrow$ `ch_008.md` khớp 1:1 với `source.md` để QC chính xác.
   - Khi đăng lên **Foxaholic**, tách mỗi tập dài thành **2–3 phần** (~100–150 đoạn/phần, tương đương 1.800–2.500 chữ tiếng Anh — chuẩn độ dài webnovel) để tối ưu **doanh thu Ads**, **số chương khóa Coin**, và **tần suất đẩy bài lên trang chủ Novel Updates**.
   - Tổng sau tách: **~22–24 chương web**.
2. **Giai đoạn Khởi động (Launch — Tuần 1):**
   - Hoàn thành **Batch 1 (`ch_001`–`ch_002`)** qua đủ 2 lớp QC (`novel-deai-humanizer` + `novel-consistency-guardian`).
   - Đăng **4–6 chương tách đầu tiên** lên Foxaholic kèm [meta_en.md](file:///d:/Nhung/RIDI/trans-assistant/monetize_projects/toi-tuong-minh-da-hoi-quy/meta_en.md), đồng thời tạo trang trên **Novel Updates** để kéo traffic độc quyền.
3. **Giai đoạn Bật Coin & Ko-fi (Tuần 2 trở đi):**
   - Mở miễn phí **8 chương tách đầu tiên**, từ chương 9 trở đi bật **VIP Coin / Ko-fi Early Access**.
   - **Lịch mở Free cố định:** Mở **2–3 chương miễn phí / tuần** (Thứ 3, Thứ 5, Chủ nhật) và ghi rõ lịch này ở phần Summary trên Foxaholic.
   - **Ko-fi:** Đặt *Sponsored Chapter* (`$6–$8`/chương mở sớm cho toàn bộ độc giả) + Tip tự nguyện. **Tuyệt đối không bán file `.epub`/`.pdf`.**

---

## ⚡ 4. CÂU LỆNH THỰC THI NHANH CHO TỪNG BATCH

- **Chạy Batch 1 (Ch. 1–2 — Free Launch Pack):**
  > `"Dịch ch_001 và ch_002 bộ toi-tuong-minh-da-hoi-quy sang tiếng Anh vào monetize_projects/toi-tuong-minh-da-hoi-quy/chapters_en/ theo đúng RULES.md, chạy novel-deai-humanizer rồi novel-consistency-guardian và cập nhật glossary_en.json + PUBLISH_TRACKER.md."`
- **Chạy Batch 3 nhanh nhất (Ch. 5 đã có EN thô — chỉ cần làm sạch & QC):**
  > `"Biên tập và làm sạch ch_005 bộ toi-tuong-minh-da-hoi-quy từ source.md sang monetize_projects/toi-tuong-minh-da-hoi-quy/chapters_en/ch_005.md theo RULES.md, chạy novel-deai-humanizer rồi novel-consistency-guardian."`
- **Chạy Batch 2 (Ch. 3–4) hoặc Batch 4 (Ch. 6–8):**
  > `"Dịch ch_003 và ch_004 bộ toi-tuong-minh-da-hoi-quy sang tiếng Anh theo RULES.md, chạy đủ 2 subagent QC và cập nhật glossary_en.json."`
