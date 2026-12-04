# 💰 MONETIZE PROJECTS — PUBLISH TRACKER

Thư mục quản lý riêng các bộ truyện xuất bản kiếm tiền (tiếng Anh trên **Foxaholic / Novel Updates** & tiếng Việt trên **TruyenHD**).
> *Lưu ý: Thư mục gốc `novel_projects/<slug>/` vẫn giữ nguyên làm kho raw (`source.md`), bản dịch tiếng Việt và memory gốc.*

---

## 📊 BẢNG THEO DÕI TỔNG HỢP

| # | Slug | Tên truyện (EN / VI) | Sàn mục tiêu | Trạng thái Novel Updates | Tiến độ dịch | Lịch mở khóa / Coin | Doanh thu / Ghi chú |
| :---: | :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| 1 | `alpha-sao-co-the-yeu-alpha` | **How Could an Alpha Possibly Fall in Love with Another Alpha?**<br>*(Alpha Sao Có Thể Yêu Alpha?)* | **18.foxaholic.com + Ko-fi** | ⚠️ Đã có bản trên 18.foxaholic.com | `15 / 33` *(ch_019–ch_033)* | Free Ch 1–10 -> Coin / Ko-fi early access, mở 2–3c/tuần | ✅ ch_019–ch_021 đã dịch EN, qua novel-deai-humanizer & PASSED novel-consistency-guardian. |
| 2 | `con-duong-thuan-phuc-dung-si` | **The Demon King's Path to Taming Heroes**<br>*(Con Đường Thuần Phục Dũng Sĩ)* | **18.foxaholic.com + Ko-fi** | ✅ Chưa có bản EN (Độc quyền 100%) | `0 / 21` | Dự kiến: Free 8c đầu -> Coin / Ko-fi 1–2c/tuần | 🆕 Đã khởi tạo khung meta_en.md & glossary_en.json. Chờ cào raw từ Haitang (book/61827). |
| 3 | `lau-dai-den-phuc-dam` | **Fu Tan Black Fortress [Apocalypse]**<br>*(Lâu Đài Đen Phục Đàm [Mạt Thế])* | **foxaholic.com + Ko-fi** | ✅ Chưa có bản EN (Độc quyền 100%) | `1 / 138` *(ch_001)* | Free 10c đầu -> Giữ 30–40c Coin VIP, mở 3c/tuần | ✅ Ch 1 đã dịch EN & PASSED novel-consistency-guardian (sẵn sàng nộp test Discord Foxaholic). |
| 4 | `nhat-ky-tong-tai-bi-de` | **The CEO Was Suppressed**<br>*(Nhật Ký Tổng Tài Bị Đè)* | **18.foxaholic.com + Ko-fi** | ✅ Chưa có bản EN (Độc quyền 100%) | `10 / 44` *(ch_001–ch_010)* | Free Ch 1–10 -> Giữ Coin VIP / Ko-fi early access, mở 2–3c/tuần | ✅ Batch 1 (Ch. 1–10) đã dịch EN, qua `novel-deai-humanizer` & PASSED `novel-consistency-guardian` (sẵn sàng đăng Free Launch Pack). |
| 5 | `tham-ngo-ac-lang` | **Tragic Encounter with a Wicked Wolf**<br>*(Thảm Ngộ Ác Lang)* | **18.foxaholic.com + Ko-fi** | ✅ Chưa có bản EN (Độc quyền 100%) | `0 / 36` | Dự kiến: Free 10c đầu -> Coin / Ko-fi 2–3c/tuần | 🆕 Đã khởi tạo khung meta_en.md & glossary_en.json. Chờ cào raw từ Haitang (book/61838). |
| 6 | `toi-tuong-minh-da-hoi-quy` | **I Thought I Regressed!**<br>*(Tôi Tưởng Mình Đã Hồi Quy!)* | **foxaholic.com + Ko-fi** | ✅ Chưa có bản EN (Độc quyền 100%) | `0 / 8` *(2.715 đoạn)* | Tách 8 tập dài -> ~22–24c web: Free 8c đầu -> Coin / Ko-fi 2–3c/tuần | 🆕 Đã khởi tạo khung `config.json`, `meta_en.md`, `glossary_en.json`, `RULES.md`, `PLAN.md`. Ch. 5 đã có EN thô chờ QC; Ch. 1–2 có VI; Ch. 3–4, 6–8 là raw KR. |

---

## 📝 QUY TRÌNH VẬN HÀNH CHUẨN (WORKFLOW)
> Chi tiết đầy đủ quy chuẩn & câu lệnh mẫu xem tại **[AGENTS.md](file:///d:/Nhung/trans-tool/monetize_projects/AGENTS.md)**.

1. **Kiểm tra trùng lặp:** Tra tên gốc tiếng Trung & tác giả trên `novelupdates.com` trước khi thêm bộ mới vào thư mục này.
2. **Chuẩn bị hồ sơ:** Tạo `meta_en.md` (Tựa EN, Synopsis đã khử mùi AI, Tags chuẩn NU) và `glossary_en.json` (Tên nhân vật Pinyin + Thuật ngữ tiếng Anh cố định).
3. **Dây chuyền dịch & 2 Subagents bắt buộc:**
   - **Bước 3.1 (Dịch in-context):** Đọc raw từ `../../novel_projects/<slug>/chapters/ch_xxx/source.md` -> xuất bản tiếng Anh vào `chapters_en/ch_xxx.md`.
   - **Bước 3.2 (`novel-deai-humanizer`):** Chạy subagent `.agents/skills/novel-deai-humanizer/SKILL.md` để gỡ dấu `—` trần thuật và khử toàn bộ cụm từ mùi AI.
   - **Bước 3.3 (`novel-consistency-guardian`):** Chạy subagent `.agents/skills/novel-consistency-guardian/SKILL.md` để chốt chặn nhất quán tên nhân vật, thuật ngữ, đại từ (`he/she`) và bổ sung thực thể mới vào `glossary_en.json`.
4. **Quy tắc Foxaholic & Ko-fi:**
   - Giữ lịch mở khóa miễn phí đều đặn (tối thiểu 1–3 chương/tuần) để lên trang chủ Novel Updates.
   - Gắn link Ko-fi theo mô hình **Sponsored Chapters / Tip** (tuyệt đối không bán file `.epub` rời).
