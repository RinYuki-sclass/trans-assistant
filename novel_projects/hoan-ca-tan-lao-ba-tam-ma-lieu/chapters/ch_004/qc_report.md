# QC REPORT — Chương 4 (`ch_004`)

## 1. Tổng quan Kiểm định
- **Dự án:** Đổi Vợ Mới Thì Đã Sao? [Trọng Sinh] (`hoan-ca-tan-lao-ba-tam-ma-lieu`)
- **Chương:** Chương 4 (`ch_004`)
- **Trạng thái:** `qc_approved` (Đạt chuẩn 100%)

## 2. Kết quả Đối chiếu Tự động & Thủ công
1. **Khớp đoạn 1:1 (`len(src) == len(trans)`):** `88 / 88` đoạn (`MATCH: True`).
   - *Lưu ý làm sạch raw:* Đã gỡ 8 dòng điều hướng rác của 52shuku (`传送门：`, `排行榜单`, `|`, `校园`, `情有独钟`, `暮雨雨`, `主受文`, `主攻文`) và nối 1 câu bị chẻ thẻ HTML `<a>` trong `source.md` trước khi đối chiếu 1:1.
2. **Khoảng cách đoạn `\n\n` & Dấu ngoặc thoại `“...”`:** Đạt chuẩn 100%, không còn dấu ngoặc thẳng `"` (`STRAIGHT_Q: []`), không sót chữ Hán (`CN: []`).
3. **Ma trận Đại từ (Pronoun Binding & Đơn Tôn - Đơn Nghĩa):**
   - Ngôi 3 trần thuật: Cố Tích = `anh` (duy nhất); Ngôn Tòng Du = `cậu`; Lâm Thanh Nhiên = `cậu ta`. Không nhảy đại từ, không đá ngôi trong câu nội tâm (đoạn 69, đoạn 79 đã chuẩn hóa hoàn toàn về ngôi 3).
   - Đối thoại: Cố Tích ↔ Ngôn Tòng Du chốt cứng `tôi - cậu`; Cố Tích ↔ Lâm Thanh Nhiên chốt cứng `tôi - cậu`. Nhất quán 100%.
4. **Quy tắc Cấm Đệm Đuôi Cảm Thán / Trợ Từ Tình Thái Thừa trong Tự sự (Mục 13 AGENTS.md):**
   - Kết quả quét tự động ngoài ngoặc kép `“...”`: `NARR_TAILS: []` (0 lỗi kết câu bằng `mà thôi`, `rồi`, `thôi`, `mất thôi`, `mất rồi`, `mất`).
   - Toàn bộ câu trần thuật kết thúc đanh gọn bằng động từ, tính từ hoặc vị ngữ thực chất.
5. **Trung thành nguyên tác:** Không thêm bớt ý, giữ trọn nhịp đối đáp sắc sảo giữa Cố Tích và Lâm Thanh Nhiên cũng như nét mập mờ tinh tế của Ngôn Tòng Du.

## 3. Kết luận
**APPROVED** — Sẵn sàng xuất bản và đồng bộ mục lục / timeline.
