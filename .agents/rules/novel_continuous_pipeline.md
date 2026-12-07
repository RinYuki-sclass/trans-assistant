---
description: "QUY CHUẨN TỰ HÀNH LIÊN HOÀN (AUTONOMOUS CONTINUOUS PIPELINE) - Hỗ trợ Subagent song song & Không dừng chờ duyệt giữa các batch / phrase trong novel projects"
globs: "novel_projects/**"
alwaysApply: true
---

# 🚀 QUY CHUẨN WORKFLOW TỰ HÀNH LIÊN HOÀN & SUBAGENT SONG SONG (AUTONOMOUS NOVEL TRANSLATION PIPELINE)

Quy tắc này áp dụng cho toàn bộ hoạt động dịch thuật, kiểm toán và xử lý tiểu thuyết trong `novel_projects/**`.

---

## 1. NGUYÊN TẮC VẬN HÀNH "ZERO-WAIT" (KHÔNG DỪNG CHỜ DUYỆT THỦ CÔNG)

Khi người dùng ra lệnh dịch truyện (*"dịch tiếp", "chạy đi", "chạy batch", "dịch liên hoàn từ ch_X đến ch_Y", "tiếp tục", "chạy subagent"*):
1. **Tuyệt đối không dừng lại giữa chừng (Anti-Pause / Zero Turn Yield):**
   - ❌ **CẤM:** Không dừng lại sau Phase 1 để bắt người dùng duyệt bảng `qa_clarifications.md`.
   - ❌ **CẤM:** Không dừng lại sau mỗi Phrase trong chương để hỏi *"Có dịch tiếp phrase 2 không?"*.
   - ❌ **CẤM:** Không dừng lại sau Phase 3 để bắt người dùng bấm duyệt `qc_report.md`.
   - ❌ **CẤM:** Không dừng lại giữa các chương trong cùng một Batch.
   - ❌ **CẤM TUYỆT ĐỐI BẪY DỪNG HỘI THOẠI (CONVERSATIONAL TURN PAUSE TRAP):** Nghiêm cấm xuất các mẫu câu dừng như:
     - *"Bạn chỉ cần nhắn 'tiếp tục' hoặc 'dịch tiếp'..."*
     - *"🎯 KẾ HOẠCH BATCH TIẾP THEO: Hàng đợi sẵn sàng... Bạn hãy nhắn..."*
     - *"Bạn có muốn tiếp tục chạy chương tiếp theo không?"*
   - **BẮT BUỘC:** Khi hàng đợi/batch còn chương chưa hoàn thiện, Agent **BẮT BUỘC PHẢI TIẾP TỤC GỌI TOOL** (`read_file` -> dịch -> `write_file` -> QC hoặc điều phối Subagent) để xử lý chương kế tiếp ngay lập tức trong chuỗi công cụ, không được nhả quyền điều khiển (yield turn) về cho người dùng.

2. **Cơ chế Tự Động Hóa Toàn Trình:**
   - **Auto Pre-scan:** Tự động đối chiếu `memory/characters.json` và quy chuẩn `AGENTS.md` (nạp 1 lần cho cả mini-batch 3–5 chương, không tạo file trung gian `qa_clarifications.md` khi chạy tự hành để tiết kiệm token).
   - **Continuous Translation:** Dịch tuần tự từng chương trong mini-batch (hoặc từng Phrase nếu chương >120 đoạn), khóa cứng xưng hô phân cảnh, bảo toàn 1:1 số đoạn văn, chuẩn khoảng cách dòng `\n\n`, kết câu tự sự đanh gọn (cấm đệm đuôi cảm thán `mà thôi`, `rồi`, `thôi`, `mất thôi`, `mất` cuối câu trần thuật), lưu trực tiếp vào `chapters/ch_xxx/translation.md`.
   - **Auto-QC & Self-Healing (Batch Script + Targeted Patch):** Thay vì từng subagent tự chạy terminal và xuất `qc_report.md` lẻ từng chương, **Main Orchestrator chạy 1 script Python kiểm định hàng loạt** sau khi xong cả đợt (check 1:1 số đoạn, check `\n\n`, check ngoặc kép, quét đuôi cảm thán tự sự Mục 13, tạo `meta.json` với `qc_approved: true`). Chỉ gọi patch sửa khi phát hiện chương lỗi.
   - **Lorekeeper & Auto-Advance:** Tự động cập nhật `timeline.json`, đồng bộ `chapters_index.json` và `TOC.md` theo đợt. Ngay sau khi xong một đợt, **tự động nạp đợt kế tiếp** mà không dừng lại chờ người dùng gõ lệnh.

---

## 2. ⚡ CHẾ ĐỘ PHÂN LUỒNG SUBAGENT SONG SONG (PARALLEL SUBAGENT EXECUTION)

Nhằm tối ưu hóa tốc độ và giữ context window luôn sạch sẽ khi xử lý các dải batch lớn:

1. **Phân quyền Master - Worker Tiết Kiệm Token (Mini-Batch Subagents):**
   - **Worker Subagent (Gom 3–5 chương / subagent):** Mỗi subagent đảm nhiệm một dải 3–5 chương liên tiếp (ví dụ `ch_001`..`ch_004`). Worker chỉ đọc `AGENTS.md` và `memory/` **1 lần duy nhất**, rồi với mỗi chương chỉ thực hiện **2 thao tác tối giản**: `read_file` (`source.md`) $\rightarrow$ `write_file` (`translation.md`).
     - **Cấm tạo file trung gian thừa khi chạy tự hành:** Không xuất `qa_clarifications.md`, `qc_report.md` từng chương, không tự chạy `run_command` kiểm tra lẻ từng chương.
     - **Phân tầng Model hợp lý:** Các chương hội thoại / tự sự chuẩn đã khóa sẵn trong `AGENTS.md` ưu tiên dùng `Model: 'flash'` để tối đa tốc độ và hạn mức quota; chỉ dùng model cấp cao (`inherit` / `pro`) cho chương mở đầu định hình văn phong hoặc cảnh phức tạp.
     - **CẤM Worker chỉnh sửa file dùng chung:** Worker tuyệt đối không ghi vào `memory/timeline.json`, `memory/characters.json`, `chapters_index.json` hoặc `TOC.md` để tránh Race Condition.
   - **Master Orchestrator:**
     - Lập kế hoạch cửa sổ trượt (song song 2–3 subagent, mỗi subagent ôm 3–5 chương).
     - Prompt giao việc cho Worker viết ngắn gọn (chỉ truyền `slug`, dải chương, danh sách thực thể mới bổ sung; không lặp lại toàn văn rules).
     - Khi các worker xong, **chạy 1 script Python tổng hợp** để kiểm tra 1:1 toàn bộ đợt, quét đuôi cảm thán tự sự Mục 13, sinh `meta.json` (`qc_approved: true`), và đồng bộ `timeline.json`, `chapters_index.json`, `TOC.md`.
     - Nếu có chương lệch 1:1 hoặc dính lỗi Mục 13 thì mới patch cục bộ; ngược lại lập tức kích hoạt đợt tiếp theo.

2. **Tuân thủ Tuyệt đối Zero Google API Key:**
   - Cả Master Orchestrator và Worker Subagent đều kế thừa mô hình in-context của IDE, tự thân đọc file và ghi file, tuyệt đối cấm gọi script ngoài dùng `GEMINI_API_KEY` / `GOOGLE_API_KEY`.

---

## 3. CIRCUIT BREAKER (CHỈ DỪNG DUY NHẤT KHI GẶP LỖI BẤT THƯỜNG CHÍ MẠNG)

Agent CHỈ ĐƯỢC PHÉP tạm dừng quy trình tự hành và báo cáo người dùng trong 3 tình huống bất khả kháng sau:
1. **Lệch số đoạn nghiêm trọng:** Sau khi tự kiểm tra và cân chỉnh, `abs(len(source) - len(trans)) > 3` đoạn.
2. **Hỏng file nguồn:** File `chapters/ch_xxx/source.md` bị thiếu hoặc hoàn toàn rỗng (0 bytes).
3. **Mâu thuẫn định danh nhân vật chí mạng:** Nhân vật phản diện trùng 100% tên nhân vật chính trong cùng bối cảnh mà Agent không thể suy luận được chủ thể phát ngôn/hành động.

---

## 4. QUẢN LÝ CONTEXT WINDOW & TIẾN ĐỘ TINH GỌN (TOKEN-EFFICIENT LOGGING)

Để duy trì hiệu suất context lớn mà không bị nghẽn token khi dịch liên tục nhiều chương:
- Sau mỗi chương hoàn thành, chỉ ghi log 1 dòng tóm tắt:
  ```text
  ✅ [PASS] ch_xxx: 120/120 đoạn (1:1) | QC 100% | Timeline Updated
  🚀 [NEXT] Kích hoạt subagent ch_xxx+1...
  ```
- Không in toàn bộ văn bản dịch dài dòng ra màn hình chat; toàn bộ bản dịch sạch được ghi trực tiếp vào file `translation.md`.
