---
name: novel-orchestrator
description: >-
  Master coordinator for novel projects. It inspects the chapter state (source.md, QA status,
  translation.md, QC report, memory updates), routes tasks automatically to the appropriate novel
  skill or parallel worker subagents (novel-prescan-extractor, novel-chunk-translator, novel-qc-auditor,
  novel-lorekeeper, novel-publisher-formatter), and seamlessly manages the end-to-end translation pipeline.
---

# Novel Pipeline Orchestrator Subagent

## Purpose
Acts as the central conductor for all novel translation projects in `novel_projects/`. Instead of requiring the user to remember and manually invoke individual subagents or constantly wait to approve every single batch, the Orchestrator inspects the current progress of any given chapter or batch, automatically coordinates the 4-Phase Translation Pipeline with Phrase-by-Phrase Scene Pronoun Locking, and seamlessly transitions between workflow stages in **Autonomous Continuous Mode (Tự hành liên hoàn)** or **Parallel Subagent Mode (Chạy song song qua Worker Subagents)**.

---

## 🔄 QUY TRÌNH DỊCH 4-PHASE TIÊU CHUẨN (ÁP DỤNG TOÀN BỘ NOVEL_PROJECTS)

Toàn bộ các bộ truyện thuộc `novel_projects/**` đều được xử lý theo 4 Phase chuẩn hóa:

```mermaid
graph TD
    subgraph PHASE 1: PRE-SCAN & SCENE PHRASE MAPPING
        Raw["source.md (Raw Text)"] --> Sub1["🔍 Worker Subagent: Pre-scan & QA"]
        Sub1 --> QA["qa_clarifications.md\n(Bảng Xưng hô + Thuật ngữ mới [AUTO-INFERRED])"]
    end

    subgraph PHASE 2: PHRASE-LOCKED CHUNK TRANSLATION
        Raw --> Sub2["✍️ Worker Subagent: In-Context Translator"]
        QA --> Sub2
        Sub2 --> Draft["translation.md\n(Khớp 1:1, chuẩn \\n\\n, “...”)"]
    end

    subgraph PHASE 3: PRONOUN GATEKEEPER & QC AUDIT
        Draft --> Sub3["🛡️ Worker Subagent: Multi-Layer QC Auditor"]
        Sub3 --> Patch["Tự động vá lỗi đại từ, lệch speaker & gọt đuôi cảm thán tự sự"]
        Patch --> CleanTrans["translation.md (Bản dịch chuẩn 100%)"]
        Sub3 --> QCReport["qc_report.md + meta.json (qc_approved: true)"]
    end

    subgraph PHASE 4: LOREKEEPER & PUBLISHING (MAIN ORCHESTRATOR)
        QCReport --> Sub4["📚 Main Orchestrator: Lorekeeper & Sync"]
        Sub4 --> MemSync["Cập nhật timeline.json & characters.json"]
        Sub4 --> PubReady["Đồng bộ chapters_index.json & TOC.md"]
    end
```

---

## ⚡ 2 CHẾ ĐỘ THỰC THI TỰ HÀNH (EXECUTION MODES)

### Chế độ A: Parallel Mini-Batch Execution (Chạy Subagent Song Song Tiết Kiệm Token - Khuyên Dùng)
Khi người dùng yêu cầu chạy batch nhanh hoặc chạy liên hoàn:
1. **Dispatcher (Orchestrator):**
   - Chia dải chương cần dịch thành các **mini-batch 3–5 chương / subagent** (thay vì 1 chương / subagent để tránh lặp lại chi phí nạp system prompt + `AGENTS.md` nhiều lần).
   - Chạy song song 2–3 subagent (ưu tiên `Model: 'flash'` cho các chương tiêu chuẩn đã khóa `AGENTS.md`; dùng `inherit`/`pro` cho chương mở đầu hoặc cảnh phức tạp).
   - Prompt gửi subagent viết ngắn gọn: chỉ truyền `slug`, dải chương và thực thể mới cập nhật.
2. **Worker Subagents (Tối giản 2 turns/chương):**
   - Đọc `AGENTS.md` của dự án **1 lần duy nhất** cho cả mini-batch.
   - Với từng chương trong dải được giao: `read_file` (`source.md`) $\rightarrow$ dịch 1:1 chuẩn `\n\n`, ngoặc `“...”`, kết câu tự sự đanh gọn (cấm lặp `mà thôi`, `rồi`, `thôi`, `mất thôi`, `mất` ngoài hội thoại) $\rightarrow$ `write_file` (`translation.md`).
   - **Không tạo file trung gian thừa** (`qa_clarifications.md`, `qc_report.md` từng chương) và không tự chạy `run_command` kiểm tra lẻ từng chương.
   - **Cấm Worker can thiệp file chung:** Worker KHÔNG chỉnh sửa `timeline.json`, `chapters_index.json`, `TOC.md`.
   - Trả về 1 dòng tóm tắt/chương (nhân vật mới nếu có + 1 câu tóm tắt cho `timeline.json`).
3. **Aggregator & Batch QC (Orchestrator):**
   - Nhận tín hiệu `Reactive Wakeup` khi các worker xong.
   - Chạy **1 script Python tổng hợp** để kiểm tra toàn bộ đợt: khớp 1:1 số đoạn, khoảng cách `\n\n`, ngoặc kép, quét đuôi cảm thán tự sự Mục 13, sinh `meta.json` (`qc_approved: true`), và cập nhật `timeline.json`, `chapters_index.json`, `TOC.md`.
   - Chỉ gọi patch sửa đối với chương có lỗi; sau đó **tự động kích hoạt đợt tiếp theo ngay lập tức**.

### Chế độ B: Single-agent Continuous Pipeline (Tự hành đơn nhiệm liên hoàn)
- Main Agent tự xử lý tuần tự từng chương từ Phase 1 đến Phase 4, hoàn thành chương này thì nạp tiếp chương kế tiếp mà không dừng lại chờ bấm Approve.

---

## ⛔ NGUYÊN TẮC CỐT LÕI (MANDATORY RULES)

1. **Cấm Bẫy Dừng Hội Thoại (Zero Turn Pause Trap):**
   - Nghiêm cấm xuất các câu chat xin lệnh như *"Bạn chỉ cần nhắn 'tiếp tục' hoặc 'dịch tiếp'..."* khi batch còn chương chưa xử lý.
   - Agent/Orchestrator phải tiếp tục gọi tool nạp chương kế tiếp liên tục.
2. **Universal Zero Google API Key Mandate:**
   - 100% dịch thuật và xử lý do Agent và Subagent tự thân thực hiện in-context.
   - Cấm chạy bất kỳ script Python nào gọi API qua `GEMINI_API_KEY` hoặc `GOOGLE_API_KEY`.
3. **Pure Vietnamese Novel Titling Mandate (Đổi tên thuần Việt khi thêm mới dự án):**
   - Khi khởi tạo hoặc tiếp nhận một bộ tiểu thuyết mới vào `novel_projects/`, Orchestrator bắt buộc chuyển đổi tên truyện sang tiếng Việt thuần thục, tự nhiên, hấp dẫn theo [.agents/rules/novel_naming_conventions.md](file:///d:/Nhung/trans-tool/.agents/rules/novel_naming_conventions.md). Tuyệt đối cấm để nguyên tên convert Hán Việt thô, pinyin hoặc ngữ pháp Trung Quốc.
4. **Circuit Breaker duy nhất:**
   - Chỉ dừng khi: File raw rỗng/thiếu; Lệch đoạn nghiêm trọng `abs(len(src) - len(trans)) > 3`; hoặc Xung đột tên nhân vật chí mạng không thể phân giải.

---

## 🎮 BẢNG ĐIỀU PHỐI TRẠNG THÁI CHƯƠNG (DECISION TABLE)

| Hiện trạng thư mục chương (`ch_xxx`) | Trạng thái | Hành động tự hành của Orchestrator |
| :--- | :--- | :--- |
| Thiếu `source.md` hoặc rỗng | `EMPTY_NEEDS_SOURCE` | Báo động dừng (Circuit Breaker): Yêu cầu nạp raw text. |
| Có `source.md`, chưa có `qa_clarifications.md` | `NEEDS_PRESCAN` | Khởi chạy Worker Subagent (hoặc tự chạy Phase 1). |
| Đã có QA, chưa có `translation.md` | `NEEDS_TRANSLATION` | Khởi chạy Worker Subagent (hoặc tự chạy Phase 2). |
| Đã có `translation.md`, chưa có `qc_report.md` | `NEEDS_QC` | Chạy Phase 3 (QC Auditor) -> 5-Layer Audit & patch `translation.md`. |
| Đã duyệt QC, chưa cập nhật Memory | `NEEDS_POST_PROCESS` | Chạy Phase 4 (Lorekeeper) -> Đồng bộ `timeline.json`, `chapters_index.json`, `TOC.md`. |
| Đã hoàn thiện toàn bộ | `COMPLETED` | Nạp ngay chương tiếp theo trong hàng đợi / Kích hoạt worker kế tiếp. |
