# 📋 KẾ HOẠCH TỔNG DỊCH SONG SONG 18 BỘ TIỂU THUYẾT (`novel_projects/`)

## 1. Tổng Quan Khối Lượng Công Việc

- **Tổng số bộ mục tiêu:** **18 bộ**
- **Đã có sẵn Raw (`source.md`):** **14 bộ** — tổng cộng **940 chương** còn lại cần dịch & QC.
- **Chưa có Raw (`0` chương):** **4 bộ** — cần chạy cào raw trước (3 bộ đã có sẵn link `52shuku` trong `config.json`, 1 bộ tìm nguồn theo `AGENTS.md`).
- **Kiến trúc thực thi:** Chia thành **8 Conversation độc lập** chạy song song (mỗi Conversation sở hữu hoàn toàn các thư mục `novel_projects/<slug>/` riêng biệt → **0% xung đột ghi file / Race Condition**). Bên trong mỗi Conversation tiếp tục bật **Parallel Subagents (3–4 worker/cửa sổ)** để đạt tốc độ tối đa.

```mermaid
flowchart LR
    subgraph W1 ["WAVE 1: 7 CONVERSATION DỊCH SONG SONG (940 CHƯƠNG)"]
        C1["Conv 1: 4 bộ ngắn\n(109 chương)"]
        C2["Conv 2: 3 bộ vừa\n(136 chương)"]
        C3["Conv 3: 2 bộ vừa\n(132 chương)"]
        C4["Conv 4: 2 bộ dài\n(169 chương)"]
        C5["Conv 5: Thân Ái Tang Tiên Sinh\n(101 chương)"]
        C6["Conv 6: Đè Các Tra Công\n(130 chương)"]
        C7["Conv 7: Xuyên Thành Kẻ Lót Đường\n(163 chương)"]
    end

    subgraph W2 ["LUỒNG SONG SONG: CÀO RAW & DỊCH 4 BỘ CÒN LẠI"]
        C8["Conv 8: Crawl 4 bộ chưa có Raw\n(3 link 52shuku + 1 tìm nguồn)"]
    end

    C8 -->|"Cào xong Raw"| W1
```

---

## 2. Phân Bổ Chi Tiết 8 Conversation Độc Lập

> [!TIP]
> Trong mỗi Conversation mới, bạn có thể bật kèm lệnh `/goal` để Agent tự hành xuyên suốt không dừng giữa chừng cho đến khi hoàn thành 100% các bộ được giao.

### 🔹 Conversation 1 — Cụm 4 Bộ Ngắn Về Đích Nhanh (**109 chương**)
| STT | Tên truyện | Thư mục (`slug`) | Dải chương cần dịch | Số chương |
| :-: | :--- | :--- | :--- | :-: |
| 1 | Bạn Trai Tang Thi Của Tôi | `ban-trai-tang-thi-cua-toi` | `ch_011` → `ch_017` | 7 |
| 2 | Sau Khi Bị Chú Nhỏ Của Thanh Mai Trúc Mã Cưỡng Đoạt | `sau-khi-bi-chu-nho-cua-thanh-mai-truc-ma-cuong-doat` | `ch_001` → `ch_031` | 31 |
| 3 | Màn Phản Đòn Của Nhân Vật Thụ! [Xuyên Nhanh] | `nghịch-tập-nhân-vật-thụ` | `ch_058` → `ch_090` | 33 |
| 4 | Ma Tôn Trọng Sinh Được Kẻ Thù Truyền Kiếp Cưng Chiều | `ma-ton-trong-sinh-duoc-ke-thu-truyen-kiep-cung-chieu` | `ch_011` → `ch_048` | 38 |

### 🔹 Conversation 2 — Cụm 3 Bộ Vừa (**136 chương**)
| STT | Tên truyện | Thư mục (`slug`) | Dải chương cần dịch | Số chương |
| :-: | :--- | :--- | :--- | :-: |
| 1 | Là Trai Thẳng Nhưng Lại Đánh Dấu Anh Em Tốt Long Ngạo Thiên | `trai-thang-danh-dau-anh-em-tot-long-ngao-thien` | `ch_051` → `ch_082`, `ch_092` → `ch_098` | 39 |
| 2 | Tra Công Từ Chối Truy Thê Hỏa Táng Tràng | `tra-cong-tu-choi-truy-the-hoa-tang-trang` | `ch_001` → `ch_047` | 47 |
| 3 | Biến Tình Địch Thành Vợ | `bien-tinh-dich-thanh-vo` | `ch_033` → `ch_082` | 50 |

### 🔹 Conversation 3 — Cụm 2 Bộ Vừa (**132 chương**)
| STT | Tên truyện | Thư mục (`slug`) | Dải chương cần dịch | Số chương |
| :-: | :--- | :--- | :--- | :-: |
| 1 | Nghe Nói Vợ Tôi Là Đại Lão Phản Diện | `nghe-nói-vợ-tôi-là-đại-lão-phản-diện` | `ch_061` → `ch_122` | 62 |
| 2 | Hệ Thống Chi Tổng Công Chi Lộ | `he-thong-chi-tong-cong-chi-lo` | `ch_001` → `ch_070` | 70 |

### 🔹 Conversation 4 — Cụm 2 Bộ Dài (**169 chương**)
| STT | Tên truyện | Thư mục (`slug`) | Dải chương cần dịch | Số chương |
| :-: | :--- | :--- | :--- | :-: |
| 1 | Đá Thụ Tra, Đổi Vợ Khác | `da-thu-tra-doi-vo-khac` | `ch_001` → `ch_073` | 73 |
| 2 | Sau Khi Bị Mỹ Nhân Điên Cuồng Tỏ Tình | `bị-mỹ-nhân-phong-phê-cầu-ái-sau-đó` | `chapter_001` → `chapter_025`, `chapter_041` → `chapter_111` | 96 |

### 🔹 Conversation 5 — Bộ Dài Độc Lập #1 (**101 chương**)
| STT | Tên truyện | Thư mục (`slug`) | Dải chương cần dịch | Số chương |
| :-: | :--- | :--- | :--- | :-: |
| 1 | Thân Ái Tang Tiên Sinh [Mạt Thế] | `than-ai-tang-tien-sinh` | `ch_011` → `ch_111` | 101 |

### 🔹 Conversation 6 — Bộ Dài Độc Lập #2 (**130 chương**)
| STT | Tên truyện | Thư mục (`slug`) | Dải chương cần dịch | Số chương |
| :-: | :--- | :--- | :--- | :-: |
| 1 | Đè Các Tra Công | `đè-các-tra-công` | `ch_001` → `ch_004`, `ch_006` → `ch_130`, `ch_165` | 130 |

### 🔹 Conversation 7 — Bộ Dài Độc Lập #3 (**163 chương**)
| STT | Tên truyện | Thư mục (`slug`) | Dải chương cần dịch | Số chương |
| :-: | :--- | :--- | :--- | :-: |
| 1 | Xuyên Thành Kẻ Lót Đường Trừ Khử Phản Diện, Không Phải Làm Kiểu Này Đâu! | `xuyên-thành-pháo-hôi-cán-điệu-phản-phái-bất-thị-giá-cán-pháp` | `ch_011` → `ch_173` | 163 |

### 🔹 Conversation 8 — Cào Raw & Khởi Chạy 4 Bộ Chưa Có Raw
| STT | Tên truyện | Thư mục (`slug`) | Nguồn Raw sẵn có |
| :-: | :--- | :--- | :--- |
| 1 | Đổi Vợ Mới Thì Đã Sao? [Trọng Sinh] | `hoan-ca-tan-lao-ba-tam-ma-lieu` | `https://www.52shuku.net/chongsheng/11_b/bjM65.html` |
| 2 | Bạn Nối Khố Của Long Ngạo Thiên Có Điều Muốn Nói | `long-ngao-thien-dich-phat-tieu-huu-thoai-yeu-thuyet` | `https://www.52shuku.net/chongsheng/21_b/bjw88.html` |
| 3 | Anh Công Xui Xẻo Quyết Định Đổi Vợ | `oan-chung-cong-han-quyet-dinh-doi-lao-ba` | `https://www.52shuku.net/chongsheng/13_b/bjT82.html` |
| 4 | Ký Chủ Ơi, Nhiệm Vụ Đâu Có Bảo Cậu Đi Yêu Đương! | `túc-chủ-nhậm-vụ-một-nhượng-nhĩ-đàm-luyến-ái` | Tìm link raw từ `AGENTS.md` / 52shuku / xbanxia rồi cào |

---

## 3. Tiêu Chuẩn Chất Lượng Bắt Buộc Cho Mọi Conversation

Mọi Conversation và Subagent bắt buộc tuân thủ 5 chốt chặn sau:
1. **Zero Google API Key:** 100% dịch in-context trực tiếp, tuyệt đối không chạy script gọi `GEMINI_API_KEY` / `GOOGLE_API_KEY`.
2. **Parallel Subagents (3–4 worker/cửa sổ):** Mỗi worker xử lý trọn vẹn 1 chương (Phase 1 Pre-scan → Phase 2 Translate 1:1 → Phase 3 QC & Self-Healing) chỉ ghi trong thư mục `chapters/ch_xxx/`. Main Orchestrator gom kết quả và đồng bộ Phase 4 (`timeline.json`, `chapters_index.json`, `TOC.md`).
3. **Rule mới khử đuôi cảm thán tự sự (Mục 13 `AGENTS.md`):** Quét và cắt bỏ 90–95% các đuôi cảm thán/trợ từ dịch nô ngoài ngoặc kép hội thoại (`mà thôi`, `rồi`, `thôi`, `mất thôi`, `mất rồi`, `mất`) để câu tự sự đanh gọn.
4. **Chuẩn định dạng & xưng hô:** Khớp 1:1 số đoạn, cách nhau đúng 1 dòng trống `\n\n`, ngoặc kép `“...”`, tuân thủ tuyệt đối ma trận đại từ trong `novel_projects/<slug>/AGENTS.md` và cặp `tao - mày` hiện đại.
5. **Zero-Wait Continuous Execution:** Tự hành liên hoàn từ chương đầu đến chương cuối, không dừng hỏi giữa batch.

---

## 4. Bộ Prompt Mẫu Copy-Paste Cho Từng Conversation

Bạn chỉ cần mở các Conversation mới (tối đa bao nhiêu luồng tùy tốc độ máy/quota, khuyến nghị 3–4 Conv chạy song song cùng lúc theo từng đợt) và dán đúng prompt tương ứng:

### 📌 Prompt mẫu cho Conv 1
```text
Chạy chế độ tự hành liên hoàn (Parallel Subagents 3-4 worker/lượt, không dừng hỏi giữa chừng) để dịch hoàn thiện 100% các chương còn thiếu của 4 bộ sau theo đúng AGENTS.md toàn workspace và AGENTS.md riêng từng bộ:
1. novel_projects/ban-trai-tang-thi-cua-toi (ch_011..ch_017)
2. novel_projects/sau-khi-bi-chu-nho-cua-thanh-mai-truc-ma-cuong-doat (ch_001..ch_031)
3. novel_projects/nghịch-tập-nhân-vật-thụ (ch_058..ch_090)
4. novel_projects/ma-ton-trong-sinh-duoc-ke-thu-truyen-kiep-cung-chieu (ch_011..ch_048)

Lưu ý bắt buộc:
- Tuyệt đối không dùng Google API Key.
- Bảo toàn 1:1 số đoạn, cách dòng \n\n, ngoặc kép “...”, khóa cứng đại từ theo AGENTS.md từng bộ.
- Tuân thủ nghiêm Rule mới (Mục 13 AGENTS.md): Cấm lạm dụng đuôi cảm thán/trợ từ thừa ("mà thôi", "rồi", "thôi", "mất thôi", "mất rồi", "mất") trong câu tự sự ngoài hội thoại.
- Sau mỗi lượt worker xong, đồng bộ timeline.json, chapters_index.json và TOC.md rồi tự động nạp lượt tiếp theo cho đến khi xong 100%.
```

### 📌 Prompt mẫu cho Conv 2
```text
Chạy chế độ tự hành liên hoàn (Parallel Subagents 3-4 worker/lượt, không dừng hỏi giữa chừng) để dịch hoàn thiện 100% các chương còn thiếu của 3 bộ sau theo đúng AGENTS.md toàn workspace và AGENTS.md riêng từng bộ:
1. novel_projects/trai-thang-danh-dau-anh-em-tot-long-ngao-thien (ch_051..ch_082, ch_092..ch_098)
2. novel_projects/tra-cong-tu-choi-truy-the-hoa-tang-trang (ch_001..ch_047)
3. novel_projects/bien-tinh-dich-thanh-vo (ch_033..ch_082)

Tuân thủ: Zero Google API Key, khớp 1:1, cách dòng \n\n, khóa đại từ, cấm spam đuôi cảm thán tự sự ("mà thôi", "rồi", "thôi", "mất thôi", "mất"), tự đồng bộ timeline/index/TOC sau mỗi đợt.
```

### 📌 Prompt mẫu cho Conv 3
```text
Chạy chế độ tự hành liên hoàn (Parallel Subagents 3-4 worker/lượt, không dừng hỏi giữa chừng) để dịch hoàn thiện 100% các chương còn thiếu của 2 bộ sau theo đúng AGENTS.md toàn workspace và AGENTS.md riêng từng bộ:
1. novel_projects/nghe-nói-vợ-tôi-là-đại-lão-phản-diện (ch_061..ch_122)
2. novel_projects/he-thong-chi-tong-cong-chi-lo (ch_001..ch_070)

Tuân thủ: Zero Google API Key, khớp 1:1, cách dòng \n\n, khóa đại từ, cấm spam đuôi cảm thán tự sự ("mà thôi", "rồi", "thôi", "mất thôi", "mất"), tự đồng bộ timeline/index/TOC sau mỗi đợt.
```

### 📌 Prompt mẫu cho Conv 4
```text
Chạy chế độ tự hành liên hoàn (Parallel Subagents 3-4 worker/lượt, không dừng hỏi giữa chừng) để dịch hoàn thiện 100% các chương còn thiếu của 2 bộ sau theo đúng AGENTS.md toàn workspace và AGENTS.md riêng từng bộ:
1. novel_projects/da-thu-tra-doi-vo-khac (ch_001..ch_073)
2. novel_projects/bị-mỹ-nhân-phong-phê-cầu-ái-sau-đó (chapter_001..chapter_025, chapter_041..chapter_111)

Tuân thủ: Zero Google API Key, khớp 1:1, cách dòng \n\n, khóa đại từ, cấm spam đuôi cảm thán tự sự ("mà thôi", "rồi", "thôi", "mất thôi", "mất"), tự đồng bộ timeline/index/TOC sau mỗi đợt.
```

### 📌 Prompt mẫu cho Conv 5 / Conv 6 / Conv 7 (Mỗi bộ dài 1 Conv)
- **Conv 5:** `novel_projects/than-ai-tang-tien-sinh` (`ch_011..ch_111` — 101 chương)
- **Conv 6:** `novel_projects/đè-các-tra-công` (`ch_001..ch_004`, `ch_006..ch_130`, `ch_165` — 130 chương)
- **Conv 7:** `novel_projects/xuyên-thành-pháo-hôi-cán-điệu-phản-phái-bất-thị-giá-cán-pháp` (`ch_011..ch_173` — 163 chương)

```text
Chạy chế độ tự hành liên hoàn (Parallel Subagents 3-4 worker/lượt, không dừng hỏi giữa chừng) để dịch hoàn thiện 100% các chương còn thiếu của bộ [DÁN ĐƯỜNG DẪN VÀ DẢI CHƯƠNG TƯƠNG ỨNG] theo đúng AGENTS.md toàn workspace và AGENTS.md riêng của bộ truyện.
Tuân thủ: Zero Google API Key, khớp 1:1, cách dòng \n\n, khóa đại từ, cấm spam đuôi cảm thán tự sự ("mà thôi", "rồi", "thôi", "mất thôi", "mất"), tự đồng bộ timeline/index/TOC sau mỗi đợt.
```

### 📌 Prompt mẫu cho Conv 8 (Cào Raw & Dịch 4 Bộ Chưa Có Raw)
```text
Thực hiện cào toàn bộ raw source.md sạch vào chapters/ch_xxx/source.md và cập nhật chapters_index.json cho 4 bộ sau:
1. novel_projects/hoan-ca-tan-lao-ba-tam-ma-lieu (link 52shuku trong config.json)
2. novel_projects/long-ngao-thien-dich-phat-tieu-huu-thoai-yeu-thuyet (link 52shuku trong config.json)
3. novel_projects/oan-chung-cong-han-quyet-dinh-doi-lao-ba (link 52shuku trong config.json)
4. novel_projects/túc-chủ-nhậm-vụ-một-nhượng-nhĩ-đàm-luyến-ái (đọc AGENTS.md để lấy tên gốc tiếng Trung, tìm nguồn raw 52shuku/xbanxia rồi cào)

Sau khi cào xong raw và kiểm tra sạch, chạy chế độ tự hành liên hoàn (Parallel Subagents 3-4 worker/lượt, không dừng hỏi, Zero Google API Key, tuân thủ Rule mới khử đuôi cảm thán tự sự) để dịch lần lượt từ bộ ngắn nhất trở đi.
```

---

## 5. Khuyến Nghị Lộ Trình Chạy Thực Tế

- **Đợt 1 (Chạy song song 4 Conversation):** Mở **Conv 1 + Conv 2 + Conv 5 + Conv 8** (vừa chốt nhanh 7 bộ ngắn/vừa + 1 bộ dài, vừa cào sẵn raw cho 4 bộ cuối).
- **Đợt 2 (Chạy song song 4 Conversation):** Mở **Conv 3 + Conv 4 + Conv 6 + Conv 7** (xử lý dứt điểm 6 bộ vừa/dài còn lại).
- **Đợt 3 (Dọn nốt 4 bộ từ Conv 8):** Chia 4 bộ vừa cào xong raw sang các Conversation đã trống để chốt 100% cả 18 bộ.
