# JobRadar Local — Trợ lý săn việc IT cá nhân (Web & Mobile)

Công cụ nội bộ chạy 100% trên máy cá nhân (`localhost:3000`, SQLite local, không cần hosting), sử dụng **Google AI Studio (Gemini Free Tier)** để tự động lọc JD khớp với kinh nghiệm 5 năm Web/Mobile và né các job đòi BE nặng.

## Cài đặt & Chạy nhanh

1. Copy `.env.example` thành `.env.local` và điền `GEMINI_API_KEY` (lấy miễn phí tại Google AI Studio).
2. (Tùy chọn tự động kéo job) Điền `GMAIL_USER`, `GMAIL_APP_PASSWORD` và `GMAIL_LABEL=JobAlerts`.
3. Chạy server local:

```bash
npm run dev
```

Mở trình duyệt tại `http://localhost:3000`.

## Cài Chrome Extension (1-Click lưu JD)
1. Mở `chrome://extensions`
2. Bật **Developer mode**
3. Chọn **Load unpacked** → trỏ tới thư mục `chrome-extension/` trong dự án này.
