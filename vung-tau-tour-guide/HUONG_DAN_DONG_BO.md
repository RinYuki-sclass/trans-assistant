# Hướng dẫn đồng bộ nhóm bằng Google Sheets + Apps Script (Netlify)

Chỉ làm **1 lần duy nhất** (~2 phút). Sau khi gắn link vào `index.html` và kéo thả lên Netlify, **cả nhóm chỉ cần mở 1 đường link Netlify** — mọi thay đổi sẽ tự động gửi lên Google Sheets và **máy người khác tự cập nhật mỗi 10 giây**!

## Bước 1: Tạo Google Sheet
1. Tạo 1 file Google Sheets mới trên Google Drive (đặt tên ví dụ `Vung Tau 3N2D Sync`).
2. Vào **Tiện ích mở rộng (Extensions) → Apps Script**.

## Bước 2: Dán mã đồng bộ
1. Xóa code mặc định `function myFunction() {}`.
2. Copy toàn bộ nội dung file `google-apps-script.gs` dán vào rồi bấm **Lưu (Ctrl + S)**.

## Bước 3: Deploy thành Web App
1. Bấm **Triển khai (Deploy) → Tùy chọn triển khai mới (New deployment)**.
2. Bấm bánh răng chọn **Ứng dụng web (Web app)**.
3. Chọn:
   - **Thực thi với tư cách:** `Tôi (Me)`
   - **Ai có quyền truy cập:** `Bất kỳ ai (Anyone)`
4. Bấm **Triển khai (Deploy)** → cấp quyền Google nếu được hỏi.
5. Copy đường link có dạng `https://script.google.com/macros/s/.../exec`.

## Bước 4: Gắn vào web & đưa lên Netlify
- **Cách khuyên dùng (cả nhóm khỏi phải dán link):** Gửi link đó cho mình (hoặc tự dán vào dòng `const DEFAULT_SHEETS_SYNC_URL = '...';` trong `index.html`), sau đó kéo thả thư mục `Travel-Planner-Web` lên **Netlify Drop** (`https://app.netlify.com/drop`).
- **Cách thử nhanh:** Mở web → bấm nút **Lưu máy này** ở góc trên → dán link → bấm **Lưu & Kết nối**.
