---
description: "Bắt buộc lưu mẫu lỗi và chạy kiểm thử hồi quy (test_style_regression.py) mỗi khi sửa bug trong photoshop_scripts/"
globs: "photoshop_scripts/**"
alwaysApply: true
---

# Quy chuẩn Học Hỏi Từ Bug & Kiểm Thử Hồi Quy (`photoshop_scripts`)

Mỗi khi phát hiện lỗi mới trong `photoshop_scripts/` (như nhận diện sai Fill/Stroke/Glow trong `debug_previews/`), Agent **BẮT BUỘC** thực hiện quy trình 3 bước sau để script tích lũy kinh nghiệm và không bao giờ tái phát lỗi cũ:

1. **Lưu mẫu lỗi (Capture Fixture) trước hoặc ngay khi sửa:**
   - **Với Style Analyzer (`style_analyzer.py` / `batch_analyzer.py`):**
     ```powershell
     python photoshop_scripts/test_style_regression.py --capture <idx> --id <ten_bug_ngan_gon> --note "<mo_ta_loi>"
     ```
     Sau đó cập nhật trường `"expected"` trong `photoshop_scripts/regression_cases/cases.json`.
   - **Với Scrollbar Remover (`scroll_remover.py` / `RemoveScrollBar.jsx`):** (ảnh debug nằm riêng ở `photoshop_scripts/debug_previews_scroll/`)
     ```powershell
     python photoshop_scripts/test_scroll_regression.py --capture <idx> --id <ten_bug_ngan_gon> --note "<mo_ta_loi>"
     ```
     (Thêm cờ `--negative` nếu là ca báo nhầm không có thanh scroll.)

2. **Sửa code nguồn (`style_analyzer.py`, `batch_analyzer.py`, `scroll_remover.py`, v.v.):**
   - Sửa đúng nguyên nhân gốc, tránh vá chắp làm hỏng các dạng nền/hiệu ứng khác.

3. **Chạy toàn bộ bộ kiểm thử hồi quy (Regression Suite) sau khi sửa:**
   - Bắt buộc chạy bộ test tương ứng (hoặc cả hai):
     ```powershell
     python photoshop_scripts/test_style_regression.py
     python photoshop_scripts/test_scroll_regression.py
     ```
   - Chỉ được báo hoàn thành khi **100% các case lịch sử đều PASS**.
