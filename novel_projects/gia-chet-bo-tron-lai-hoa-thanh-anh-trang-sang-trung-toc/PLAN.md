# PLAN — Giả Chết Bỏ Trốn Lại Hóa Thành Ánh Trăng Sáng [Trùng Tộc]

## Tổng quan
- **Tên gốc:** 死遁成了白月光！[虫族] (Tác giả: Nãi Sa / 奶鲨)
- **Nguồn:** `https://www.jjwxc.net/onebook.php?novelid=6422934`
- **Số chương raw đã lấy:** 10 chương đầu (`ch_001`–`ch_010`) — bản free chính chủ trên JJWXC (tổng cộng 21 chương free trước khi khóa VIP).
- **Ngôn ngữ:** Trung → Việt.

## Phân chia Arc & Mốc xưng hô
- **Giai đoạn 1 (`ch_001`–`ch_010`):** Mở đầu xuyên thư, phiên tòa xét xử Caesar, thỏa thuận kết hôn (Bùi Hoài Thanh lập Caesar làm thư quân thay vì thư nô), giai đoạn sống chung lạnh nhạt pha vụng về. Xưng hô: `tôi` – `điện hạ`/`Caesar`.
- **Giai đoạn 2 (sau VIP):** Tử độn rút lui → Caesar hối hận/ám ảnh → tái ngộ và truy đuổi (gương vỡ lại lành, HE).

## Kế hoạch thực thi Mini-Batch
- **Đợt 1 (yêu cầu hiện tại):** Dịch `ch_001`–`ch_010` (chia 2 worker subagent: `ch_001`–`ch_005`, `ch_006`–`ch_010`).
- **QC & Đồng bộ:** Chạy script Python tổng hợp kiểm tra 1:1 số đoạn, quét trợ từ đuôi tự sự Mục 13, sinh `meta.json`, cập nhật `chapters_index.json`, `TOC.md`, `timeline.json`.
