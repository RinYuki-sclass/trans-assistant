# 💰 MONETIZE PROJECTS — HƯỚNG DẪN & QUY TRÌNH SUBAGENTS XUẤT BẢN KIẾM TIỀN

Tài liệu này quy định **quy trình chuẩn và danh sách Subagents bắt buộc** khi dịch, biên tập và xuất bản các bộ truyện trong thư mục `monetize_projects/` (ưu tiên thị trường tiếng Anh trên **Foxaholic / Novel Updates + Ko-fi** và tiếng Việt trên **TruyenHD**).

> ⛔ **QUY TẮC TỐI THƯỢNG (ZERO GOOGLE API KEY MANDATE):**
> Toàn bộ quy trình dịch, khử mùi AI và kiểm tra nhất quán phải được AI Agent & Subagents thực hiện **100% in-context trực tiếp**. Tuyệt đối cấm chạy bất kỳ script nào gọi Google API Key (`GEMINI_API_KEY`, `GOOGLE_API_KEY`).

---

## 🔄 1. DÂY CHUYỀN 3 BƯỚC BẮT BUỘC CHO MỖI CHƯƠNG (PUBLISHING PIPELINE)

```mermaid
flowchart LR
    Raw["1. Đọc Raw gốc<br/>novel_projects/&lt;slug&gt;/chapters/ch_xxx/source.md<br/>+ glossary_en.json"] --> Trans["2. Dịch in-context<br/>Lưu vào chapters_en/ch_xxx.md<br/>(Khớp 1:1 đoạn, cách dòng \\n\\n)"]
    Trans --> DeAI["3. Subagent: novel-deai-humanizer<br/>Gỡ sạch dấu '—' trần thuật<br/>& khử cụm từ mùi AI"]
    DeAI --> Guard["4. Subagent: novel-consistency-guardian<br/>Khóa tên nhân vật, thuật ngữ, đại từ<br/>& gom thực thể mới vào glossary_en.json"]
    Guard --> Pub["5. Sẵn sàng đăng<br/>Foxaholic / Ko-fi<br/>& cập nhật PUBLISH_TRACKER.md"]
```

---

## 🤖 2. DANH SÁCH SUBAGENTS CHUYÊN BIỆT ĐANG ÁP DỤNG

| Thứ tự | Tên Subagent / Skill | File định nghĩa | Nhiệm vụ bắt buộc trong `monetize_projects/` |
| :---: | :--- | :--- | :--- |
| **1** | **`novel-deai-humanizer`** | [SKILL.md](file:///d:/Nhung/trans-tool/.agents/skills/novel-deai-humanizer/SKILL.md) | **Khử dấu vân tay AI:** Loại bỏ 95–100% dấu gạch ngang dài (`—`) trong câu trần thuật (chỉ giữ khi thoại bị cắt ngang đột ngột), xóa các cụm sáo rỗng đặc trưng LLM (`none other than`, `it couldn't be helped`, `a flicker of ... crossed his eyes`, `unmistakable`, `palpable`...), chống lặp nhịp câu máy móc để đọc tự nhiên như dịch giả bản xứ. |
| **2** | **`novel-consistency-guardian`** | [SKILL.md](file:///d:/Nhung/trans-tool/.agents/skills/novel-consistency-guardian/SKILL.md) | **Chốt chặn Nhất quán:** Kiểm tra 100% tên nhân vật Pinyin, bí danh, danh xưng/honorifics (`Sister He`, `Brother Yao`, `Elder Chu`...), thuật ngữ bối cảnh đối chiếu với `glossary_en.json`; bắt gắt lỗi trượt đại từ giới tính (`he/him` ↔ `she/her`); giữ chuẩn 1:1 đoạn văn; tự động liệt kê nhân vật & thuật ngữ mới để khóa vào `glossary_en.json`. |

*(Lưu ý: Luôn chạy **`novel-deai-humanizer` TRƯỚC**, sau đó chạy **`novel-consistency-guardian` SAU** để đảm bảo quá trình biên tập tự nhiên hóa văn phong không làm lệch bất kỳ thuật ngữ hay đại từ nào đã khóa!)*

---

## 📋 3. CẤU TRÚC CHUẨN CỦA MỘT BỘ TRUYỆN TRONG `monetize_projects/`

```text
monetize_projects/
├── AGENTS.md                   <-- Tài liệu quy chuẩn này (tự động nạp cho mọi Agent)
├── PUBLISH_TRACKER.md          <-- Bảng theo dõi tổng tiến độ, lịch Coin & doanh thu
└── <slug>/                     <-- Ví dụ: lau-dai-den-phuc-dam
    ├── meta_en.md              <-- Tựa tiếng Anh, English Synopsis (đã de-AI), Tags NU, kế hoạch Coin
    ├── glossary_en.json        <-- Từ điển khóa cứng tên nhân vật Pinyin & thuật ngữ EN
    └── chapters_en/            <-- Các chương tiếng Anh sạch đã qua đủ 2 subagent (ch_001.md...)
```

---

## 🛡️ 4. QUY TẮC SỐNG CÒN KHI XUẤT BẢN KIẾM TIỀN (FOXAHOLIC & KO-FI)

1. **Kiểm tra trùng lặp trước khi mở bộ mới:** Luôn tra tên Hán tự gốc, tên tác giả và tên nhân vật chính trên `novelupdates.com` để chắc chắn chưa có nhóm nào đang dịch (tránh lỗi *sniping*).
2. **Phân luồng tên miền Foxaholic:**
   - Truyện nguồn **Tấn Giang (JJWXC)** sạch / kéo rèm (không H trần trụi) $\rightarrow$ Đăng thẳng **trang chính `foxaholic.com`** để ăn đơn giá Ads cao nhất + tệp ví Coin đông nhất.
   - Chỉ đăng bên `18.foxaholic.com` khi bộ truyện là dòng cao H / Smut xuyên suốt.
3. **Quy tắc khóa Coin & Lịch mở miễn phí:**
   - Mở miễn phí 10–12 chương đầu để kéo khách từ Novel Updates.
   - Khi bật khóa Coin (giữ gối đầu 30–40 chương VIP), **bắt buộc ghi rõ lịch mở khóa free ở Summary và duy trì mở ≥ 1–3 chương/tuần**.
4. **Quy tắc Ko-fi an toàn (CHỐNG BAN TÀI KHOẢN):**
   - ✅ Dùng Ko-fi để nhận Tip tự nguyện, *Sponsored Bonus Chapters* (`$6–$8`/chương mở sớm cho cả nhà) hoặc Tier đọc sớm trên nền web chống copy.
   - ❌ **TUYỆT ĐỐI KHÔNG đóng gói file `.epub` / `.pdf` bán trực tiếp trên Ko-fi Shop** (tránh bị Foxaholic ban nick, PayPal khóa cổng và bị leak file sau 5 phút).

---

## 🎯 5. BỘ TIÊU CHUẨN TÌM TRUYỆN MỚI (`18.foxaholic.com` + KO-FI)

Mỗi khi tìm kiếm, đề xuất hoặc `init` bộ truyện cao H mới vào `monetize_projects/`, bắt buộc đối chiếu đủ các tiêu chuẩn sau:

1. **Cao H không che:** Nội dung 18+ trực diện (nguồn Hải Đường / Phế Văn / PO18), không kéo rèm.
2. **Đã hoàn 100% ở bản gốc & có full free raw:** Có nhãn `全本` / `完结` (hoặc chương cuối đã khép lại trọn vẹn, không lấy truyện `连载` bị drop lâu ngày) và cào được đủ toàn bộ chương miễn phí trên mirror/web raw.
3. **100% nhân vật trưởng thành (0 underage):** Tuyệt đối không có tình tiết hay hồi ức liên quan đến nhân vật dưới 18 tuổi (bảo đảm tuân thủ chính sách `18.foxaholic.com`, Ko-fi, PayPal/Stripe).
4. **Cường thụ:** Thụ mạnh mẽ, kiêu ngạo, có thực lực hoặc địa vị (quân nhân, tướng quân, lão đại, đại đế, nam chính cũ...).
5. **Mindbreak:** Có yếu tố sụp đổ tâm lý, ác đọa / thư đọa, cưỡng ép thuần phục, giam cầm hoặc điều giáo tinh thần.
6. **Độc quyền EN:** Chưa có bản dịch trên `foxaholic.com` và `novelupdates.com` (tránh trùng lặp / sniping).
7. **Tránh BDSM thuần câu lạc bộ:** Ưu tiên cốt truyện áp chế, thuần phục, giam cầm hoặc biến đổi nhận thức hơn là S/M đồng thuận kiểu club.

---

## ⚡ 6. CÂU LỆNH MẪU ĐỂ TÁI SỬ DỤNG TRONG CÁC PHIÊN SAU

* **Dịch + Chạy đủ 2 subagent cho 1 chương hoặc 1 batch:**
  > `"Dịch ch_002 đến ch_005 bộ lau-dai-den-phuc-dam sang tiếng Anh vào monetize_projects/, sau đó lần lượt chạy novel-deai-humanizer rồi novel-consistency-guardian và cập nhật glossary_en.json + PUBLISH_TRACKER.md."`
* **Khởi tạo thêm bộ mới vào khu kiếm tiền:**
  > `"Kiểm tra bộ <slug> trên Novel Updates, nếu chưa có bản EN thì khởi tạo khung trong monetize_projects/ theo chuẩn AGENTS.md."`
