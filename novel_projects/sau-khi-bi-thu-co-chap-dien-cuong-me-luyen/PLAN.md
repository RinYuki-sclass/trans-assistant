# PLAN — Sau Khi Bị Thụ Cố Chấp Điên Cuồng Mê Luyến [Xuyên Nhanh]

## Tổng quan
- **Tên gốc:** 被偏执受疯狂迷恋后[快穿] (Tác giả: Hải Diêm Tự / 海盐屿)
- **Nguồn:** `https://www.jjwxc.net/onebook.php?novelid=9096624`
- **Số chương raw đã lấy:** 10 chương đầu (`ch_001`–`ch_010`) — bản free chính chủ trên JJWXC (tổng cộng 24 chương free trước khi khóa VIP).
- **Ngôn ngữ:** Trung → Việt.

## Phân chia Arc & Mốc xưng hô
- **Thế giới 1 (`ch_001`–`ch_010`):** Cha dượng trên danh nghĩa vô lương (không có quan hệ nhận nuôi hợp pháp) × thiếu niên/phản phái cố chấp Lộc Thương. Giai đoạn đầu: chỉ số căm hận tăng, Lộc Thương dần nảy sinh chấp niệm bệnh hoạn.
- **Các thế giới sau (VIP):** Minh tinh Alpha × Tổng tài Beta; Trọng hình phạm × Cai ngục trưởng; Bác sĩ tâm lý × Thụ có xu hướng ngược đãi.

## Kế hoạch thực thi Mini-Batch
- **Đợt 1 (yêu cầu hiện tại):** Dịch `ch_001`–`ch_010` (chia 2 worker subagent: `ch_001`–`ch_005`, `ch_006`–`ch_010`).
- **QC & Đồng bộ:** Chạy script Python tổng hợp kiểm tra 1:1 số đoạn, quét trợ từ đuôi tự sự Mục 13, sinh `meta.json`, cập nhật `chapters_index.json`, `TOC.md`, `timeline.json`.
