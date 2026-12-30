"""
PSD Diff & Photoshop Script Updater (0 AI - chạy thuần Python)
Tự động đọc text layer trực tiếp từ binary PSD (UTF-16BE), đối chiếu với file
review (.txt), duyệt trực quan và sinh script ExtendScript (.jsx) cho Photoshop.
"""

import difflib
import html
import json
import os
import re
import struct
from pathlib import Path

import streamlit as st


# ---------------------------------------------------------------------------
# 1. PSD BINARY TEXT LAYER READER
# ---------------------------------------------------------------------------
def read_psd_texts(path: str) -> list[dict]:
    """Đọc toàn bộ text layer (TySh) trực tiếp từ header/layer section của file PSD."""
    texts: list[dict] = []
    with open(path, "rb") as f:
        header = f.read(26)
        if len(header) < 26:
            return texts
        sig, ver, _, ch, h, w, depth, mode = struct.unpack(">4sH6sHIIHH", header)
        if sig != b"8BPS":
            return texts

        (color_len,) = struct.unpack(">I", f.read(4))
        f.seek(color_len, 1)
        (res_len,) = struct.unpack(">I", f.read(4))
        f.seek(res_len, 1)

        (layer_mask_len,) = struct.unpack(">I", f.read(4))
        if layer_mask_len == 0 or ver == 2:
            return texts

        (layer_info_len,) = struct.unpack(">I", f.read(4))
        (layer_count,) = struct.unpack(">h", f.read(2))
        n = abs(layer_count)

        for idx in range(n):
            top, left, bottom, right, nch = struct.unpack(">iiiiH", f.read(18))
            f.seek(nch * 6, 1)
            blend_sig, blend_key, opacity, clip, flags, filler, extra_len = struct.unpack(
                ">4s4sBBBB I", f.read(16)
            )
            extra_start = f.tell()

            (mask_len,) = struct.unpack(">I", f.read(4))
            f.seek(mask_len, 1)
            (blend_len,) = struct.unpack(">I", f.read(4))
            f.seek(blend_len, 1)

            name_len = f.read(1)[0]
            f.read(name_len)
            pad = (4 - ((1 + name_len) % 4)) % 4
            f.seek(pad, 1)

            hidden = bool(flags & 2)

            while f.tell() < extra_start + extra_len:
                block_hdr = f.read(8)
                if len(block_hdr) < 8:
                    break
                sig_b, key = struct.unpack(">4s4s", block_hdr)
                if sig_b not in (b"8BIM", b"8B64"):
                    break
                (b_len,) = struct.unpack(">I", f.read(4))
                if key == b"TySh":
                    data = f.read(b_len)
                    pos = data.find(b"Txt TEXT")
                    if pos != -1 and pos + 12 <= len(data):
                        (tlen,) = struct.unpack(">I", data[pos + 8 : pos + 12])
                        raw_t = data[pos + 12 : pos + 12 + tlen * 2]
                        txt = raw_t.decode("utf-16-be", errors="replace").rstrip("\x00")
                        texts.append(
                            {
                                "layer_idx": idx,
                                "top": top,
                                "left": left,
                                "bottom": bottom,
                                "right": right,
                                "hidden": hidden,
                                "raw": txt,
                                "clean": clean_inline(txt),
                            }
                        )
                else:
                    f.seek(b_len, 1)
                if b_len % 2 == 1:
                    f.seek(1, 1)

            f.seek(extra_start + extra_len)

    texts.sort(key=lambda x: (x["top"], x["left"]))
    return texts


def clean_inline(s: str) -> str:
    return " ".join(s.replace("\r", " ").replace("\n", " ").split())


def norm_text(s: str) -> str:
    s = s.replace("\r", " ").replace("\n", " ").replace("\u2026", "...")
    return re.sub(r"\s+", " ", s).strip().lower()


def natural_psd_sort(filename: str) -> tuple:
    nums = re.findall(r"\d+", filename)
    return (int(nums[0]) if nums else 999999, filename.lower())


def find_psd_files(folder: str) -> list[str]:
    p = Path(folder)
    if not p.is_dir():
        return []
    files = [f.name for f in p.iterdir() if f.is_file() and f.suffix.lower() == ".psd"]
    files.sort(key=natural_psd_sort)
    return files


# ---------------------------------------------------------------------------
# 2. REVIEW TXT PARSER
# ---------------------------------------------------------------------------
def parse_review_txt(content: str) -> dict[int, list[dict]]:
    lines = content.splitlines()
    pages: dict[int, list[dict]] = {}
    cur_page = None
    i = 0

    while i < len(lines):
        line = lines[i].strip()
        m = re.match(r"^(?:📄\s*)?(?:ẢNH|ANH|PAGE)\s*:?\s*(\d+)(?:\.\w+)?\s*$", line, re.IGNORECASE)
        if m:
            cur_page = int(m.group(1))
            pages[cur_page] = []
            i += 1
            continue

        if cur_page is not None and line.startswith("[") and line.endswith("]"):
            speaker = line[1:-1].strip()
            i += 1
            kr = ""
            vi_lines = []
            while i < len(lines):
                l2 = lines[i].strip()
                if not l2:
                    break
                if l2.startswith("//"):
                    i += 1
                    continue
                if l2.startswith("KR:"):
                    kr = l2[3:].strip()
                elif re.match(r"^(?:📄\s*)?(?:ẢNH|ANH|PAGE)\s*:?\s*\d+", l2, re.IGNORECASE):
                    break
                else:
                    vi_lines.append(l2)
                i += 1
            if vi_lines:
                pages[cur_page].append(
                    {
                        "speaker": speaker,
                        "kr": kr,
                        "vi": " ".join(vi_lines),
                    }
                )
            continue

        i += 1

    return pages


# ---------------------------------------------------------------------------
# 3. SMART DIFF & TYPO HINTS
# ---------------------------------------------------------------------------
def highlight_word_diff(old_s: str, new_s: str) -> tuple[str, str]:
    old_words = old_s.split()
    new_words = new_s.split()
    sm = difflib.SequenceMatcher(None, [w.lower() for w in old_words], [w.lower() for w in new_words])
    old_html, new_html = [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            old_html.append(html.escape(" ".join(old_words[i1:i2])))
            new_html.append(html.escape(" ".join(new_words[j1:j2])))
        elif tag == "replace":
            old_html.append(
                f'<span style="background:#ffe0e0;color:#900;padding:1px 3px;border-radius:3px;">'
                f'{html.escape(" ".join(old_words[i1:i2]))}</span>'
            )
            new_html.append(
                f'<span style="background:#d9f7be;color:#135200;padding:1px 3px;border-radius:3px;">'
                f'{html.escape(" ".join(new_words[j1:j2]))}</span>'
            )
        elif tag == "delete":
            old_html.append(
                f'<span style="background:#ffe0e0;color:#900;text-decoration:line-through;padding:1px 3px;border-radius:3px;">'
                f'{html.escape(" ".join(old_words[i1:i2]))}</span>'
            )
        elif tag == "insert":
            new_html.append(
                f'<span style="background:#d9f7be;color:#135200;padding:1px 3px;border-radius:3px;">'
                f'{html.escape(" ".join(new_words[j1:j2]))}</span>'
            )
    return " ".join(old_html), " ".join(new_html)


def detect_warnings(s: str) -> list[str]:
    warns = []
    if re.search(r"[A-Za-zÀ-ỹ]- [A-Za-zÀ-ỹ]", s):
        warns.append("Dư dấu cách sau dấu gạch nối `-`")
    if re.search(r"\s[,.!?;:]", s):
        warns.append("Dư khoảng trắng trước dấu câu")
    if "  " in s:
        warns.append("Có 2 dấu cách liên tiếp")
    return warns


def build_page_diff(psd_items: list[dict], new_items: list[dict]) -> dict:
    psd_norm = [norm_text(x["clean"]) for x in psd_items]
    new_norm = [norm_text(x["vi"]) for x in new_items]

    sm = difflib.SequenceMatcher(None, psd_norm, new_norm)
    entries = []
    auto_split_count = 0

    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                pi = psd_items[i1 + k]
                ni = new_items[j1 + k]
                entries.append(
                    {
                        "kind": "equal",
                        "psd_idx": i1 + k + 1,
                        "psd_text": pi["clean"],
                        "psd_raw": pi["raw"],
                        "psd_y": pi["top"],
                        "hidden": pi["hidden"],
                        "new_idx": j1 + k + 1,
                        "new_text": ni["vi"],
                        "speaker": ni["speaker"],
                        "kr": ni["kr"],
                    }
                )
        elif tag == "replace":
            p_slice = psd_items[i1:i2]
            n_slice = new_items[j1:j2]

            pi_cur = 0
            ni_cur = 0
            while pi_cur < len(p_slice) or ni_cur < len(n_slice):
                if pi_cur < len(p_slice) and ni_cur < len(n_slice):
                    target_n = norm_text(n_slice[ni_cur]["vi"])
                    matched_span = 0
                    acc = ""
                    for span in range(1, min(5, len(p_slice) - pi_cur + 1)):
                        acc = (acc + " " + p_slice[pi_cur + span - 1]["clean"]).strip()
                        if norm_text(acc) == target_n:
                            matched_span = span
                            break
                    if matched_span > 1:
                        auto_split_count += 1
                        for k in range(matched_span):
                            pi = p_slice[pi_cur + k]
                            entries.append(
                                {
                                    "kind": "equal_split",
                                    "psd_idx": i1 + pi_cur + k + 1,
                                    "psd_text": pi["clean"],
                                    "psd_raw": pi["raw"],
                                    "psd_y": pi["top"],
                                    "hidden": pi["hidden"],
                                    "new_idx": j1 + ni_cur + 1,
                                    "new_text": n_slice[ni_cur]["vi"],
                                    "speaker": n_slice[ni_cur]["speaker"],
                                    "kr": n_slice[ni_cur]["kr"],
                                }
                            )
                        pi_cur += matched_span
                        ni_cur += 1
                        continue
                    if matched_span == 1:
                        pi = p_slice[pi_cur]
                        entries.append(
                            {
                                "kind": "equal",
                                "psd_idx": i1 + pi_cur + 1,
                                "psd_text": pi["clean"],
                                "psd_raw": pi["raw"],
                                "psd_y": pi["top"],
                                "hidden": pi["hidden"],
                                "new_idx": j1 + ni_cur + 1,
                                "new_text": n_slice[ni_cur]["vi"],
                                "speaker": n_slice[ni_cur]["speaker"],
                                "kr": n_slice[ni_cur]["kr"],
                            }
                        )
                        pi_cur += 1
                        ni_cur += 1
                        continue
                    pi = p_slice[pi_cur]
                    ni = n_slice[ni_cur]
                    entries.append(
                        {
                            "kind": "replace",
                            "psd_idx": i1 + pi_cur + 1,
                            "psd_text": pi["clean"],
                            "psd_raw": pi["raw"],
                            "psd_y": pi["top"],
                            "hidden": pi["hidden"],
                            "new_idx": j1 + ni_cur + 1,
                            "new_text": ni["vi"],
                            "speaker": ni["speaker"],
                            "kr": ni["kr"],
                        }
                    )
                    pi_cur += 1
                    ni_cur += 1
                elif pi_cur < len(p_slice):
                    pi = p_slice[pi_cur]
                    entries.append(
                        {
                            "kind": "only_psd",
                            "psd_idx": i1 + pi_cur + 1,
                            "psd_text": pi["clean"],
                            "psd_raw": pi["raw"],
                            "psd_y": pi["top"],
                            "hidden": pi["hidden"],
                            "new_idx": None,
                            "new_text": "",
                            "speaker": "",
                            "kr": "",
                        }
                    )
                    pi_cur += 1
                else:
                    ni = n_slice[ni_cur]
                    entries.append(
                        {
                            "kind": "only_new",
                            "psd_idx": None,
                            "psd_text": "",
                            "psd_raw": "",
                            "psd_y": None,
                            "hidden": False,
                            "new_idx": j1 + ni_cur + 1,
                            "new_text": ni["vi"],
                            "speaker": ni["speaker"],
                            "kr": ni["kr"],
                        }
                    )
                    ni_cur += 1
        elif tag == "delete":
            for k in range(i1, i2):
                pi = psd_items[k]
                entries.append(
                    {
                        "kind": "only_psd",
                        "psd_idx": k + 1,
                        "psd_text": pi["clean"],
                        "psd_raw": pi["raw"],
                        "psd_y": pi["top"],
                        "hidden": pi["hidden"],
                        "new_idx": None,
                        "new_text": "",
                        "speaker": "",
                        "kr": "",
                    }
                )
        elif tag == "insert":
            for k in range(j1, j2):
                ni = new_items[k]
                entries.append(
                    {
                        "kind": "only_new",
                        "psd_idx": None,
                        "psd_text": "",
                        "psd_raw": "",
                        "psd_y": None,
                        "hidden": False,
                        "new_idx": k + 1,
                        "new_text": ni["vi"],
                        "speaker": ni["speaker"],
                        "kr": ni["kr"],
                    }
                )

    return {"entries": entries, "auto_split_count": auto_split_count}


# ---------------------------------------------------------------------------
# 4. LINE WRAP & JSX GENERATOR
# ---------------------------------------------------------------------------
def auto_wrap_for_point_text(text: str, max_chars: int = 24) -> str:
    """Chèn \\r hợp lý cho Point Text nếu câu dài, giữ nguyên xuống dòng có sẵn."""
    if "\r" in text or "\n" in text:
        return text.replace("\r\n", "\r").replace("\n", "\r")
    words = text.split()
    if len(text) <= max_chars or len(words) <= 2:
        return text
    lines = []
    cur = []
    cur_len = 0
    for w in words:
        add = len(w) + (1 if cur else 0)
        if cur and cur_len + add > max_chars:
            lines.append(" ".join(cur))
            cur = [w]
            cur_len = len(w)
        else:
            cur.append(w)
            cur_len += add
    if cur:
        lines.append(" ".join(cur))
    return "\r".join(lines)


def generate_jsx(base_folder: str, updates_by_file: dict[str, list[dict]], file_order: list[str]) -> str:
    js_base = base_folder.replace("\\", "/").rstrip("/")
    updates_json = json.dumps(updates_by_file, ensure_ascii=False, indent=4)
    files_json = json.dumps(file_order, ensure_ascii=False)

    return f"""#target photoshop
app.bringToFront();

(function () {{
    var baseFolder = {json.dumps(js_base, ensure_ascii=False)};
    var outFolder = new Folder(baseFolder + "/updated");
    if (!outFolder.exists) {{
        outFolder.create();
    }}

    var updates = {updates_json};
    var fileNames = {files_json};

    function normalizeText(s) {{
        if (!s) return "";
        s = s.replace(/\\r\\n/g, " ");
        s = s.replace(/\\r/g, " ");
        s = s.replace(/\\n/g, " ");
        s = s.replace(/\\u2026/g, "...");
        s = s.replace(/\\s+/g, " ");
        s = s.replace(/^\\s+|\\s+$/g, "");
        return s.toLowerCase();
    }}

    function collectTextLayers(container, outArr) {{
        for (var i = 0; i < container.layers.length; i++) {{
            var layer = container.layers[i];
            if (layer.typename === "LayerSet") {{
                collectTextLayers(layer, outArr);
            }} else if (layer.typename === "ArtLayer" && layer.kind === LayerKind.TEXT) {{
                outArr.push(layer);
            }}
        }}
    }}

    var prevDisplayDialogs = app.displayDialogs;
    app.displayDialogs = DialogModes.NO;

    var logs = [];
    var totalUpdated = 0;
    var totalMissing = 0;

    var saveOpts = new PhotoshopSaveOptions();
    saveOpts.layers = true;
    saveOpts.embedColorProfile = true;

    try {{
        for (var f = 0; f < fileNames.length; f++) {{
            var fname = fileNames[f];
            var rules = updates[fname];
            if (!rules || rules.length === 0) continue;

            var srcFile = new File(baseFolder + "/" + fname);
            if (!srcFile.exists) {{
                logs.push("[SKIP] Không tìm thấy file: " + fname);
                continue;
            }}

            logs.push("=== " + fname + " ===");
            var doc = app.open(srcFile);
            var textLayers = [];
            collectTextLayers(doc, textLayers);

            var fileUpdated = 0;
            for (var r = 0; r < rules.length; r++) {{
                var rule = rules[r];
                var targetNorm = normalizeText(rule.find);
                var matched = false;

                for (var l = 0; l < textLayers.length; l++) {{
                    var tLayer = textLayers[l];
                    var curNorm = normalizeText(tLayer.textItem.contents);
                    if (curNorm === targetNorm) {{
                        var newContents = rule.replace;
                        if (tLayer.textItem.kind === TextType.PARAGRAPHTEXT) {{
                            newContents = newContents.replace(/\\r/g, " ");
                        }}
                        tLayer.textItem.contents = newContents;
                        logs.push("  [OK] " + rule.find + " -> " + rule.replace.replace(/\\r/g, " / "));
                        matched = true;
                        fileUpdated++;
                        totalUpdated++;
                        break;
                    }}
                }}

                if (!matched) {{
                    logs.push("  [NOT FOUND] " + rule.find);
                    totalMissing++;
                }}
            }}

            var outFile = new File(outFolder.fsName + "/" + fname);
            doc.saveAs(outFile, saveOpts, true, Extension.LOWERCASE);
            doc.close(SaveOptions.DONOTSAVECHANGES);
            logs.push("  -> Đã lưu: " + outFile.fsName + " (" + fileUpdated + "/" + rules.length + " layers)");
        }}
    }} catch (e) {{
        logs.push("[ERROR] " + e.toString() + " (line " + e.line + ")");
    }} finally {{
        app.displayDialogs = prevDisplayDialogs;
    }}

    var logFile = new File(outFolder.fsName + "/update_log.txt");
    logFile.encoding = "UTF-8";
    logFile.open("w");
    logFile.write(logs.join("\\r\\n"));
    logFile.close();

    alert(
        "Hoàn tất cập nhật PSD!\\n" +
        "- Đã sửa: " + totalUpdated + " layers\\n" +
        "- Không tìm thấy: " + totalMissing + " layers\\n\\n" +
        "File lưu tại:\\n" + outFolder.fsName + "\\n" +
        "Log: update_log.txt"
    );
}})();
"""


# ---------------------------------------------------------------------------
# 5. MAIN HUB RENDERER (called inside Rin Workspace Tab 21)
# ---------------------------------------------------------------------------
def render_psd_diff_hub():
    st.markdown("### 🧩 PSD Diff & Photoshop Script Updater")
    st.caption(
        "Đọc trực tiếp text layer từ file `.psd`, đối chiếu với file review `.txt`, duyệt nhanh và xuất script `.jsx` cho Photoshop (0 tốn AI)."
    )

    with st.container(border=True):
        col1, col2 = st.columns([2, 2])
        with col1:
            psd_folder = st.text_input(
                "📁 Thư mục chứa file PSD",
                value=st.session_state.get("psd_diff_folder", r"C:\Users\Innotech\Downloads\194"),
                placeholder=r"VD: C:\Users\Innotech\Downloads\194",
                key="psd_diff_folder_input",
            )
        with col2:
            uploaded_txt = st.file_uploader(
                "📄 Upload file review (.txt)",
                type=["txt"],
                key="psd_diff_uploader",
            )
            txt_path_input = st.text_input(
                "Hoặc đường dẫn file review (.txt)",
                value="",
                placeholder="Để trống sẽ tự tìm file new_*.txt trong thư mục PSD",
                key="psd_diff_txt_path_input",
            )

        btn_col1, btn_col2 = st.columns([1, 1])
        with btn_col1:
            run_diff_btn = st.button(
                "🔍 Đọc PSD & Đối chiếu Diff",
                type="primary",
                use_container_width=True,
                key="psd_diff_run_btn",
            )
        with btn_col2:
            verify_btn = st.button(
                "✅ Verify thư mục updated/",
                use_container_width=True,
                key="psd_diff_verify_btn",
            )

    if run_diff_btn:
        st.session_state["psd_diff_folder"] = psd_folder.strip()
        psd_files = find_psd_files(psd_folder.strip())
        if not psd_files:
            st.error(f"Không tìm thấy file `.psd` nào trong: `{psd_folder}`")
            return

        review_content = ""
        review_source = ""
        if uploaded_txt is not None:
            review_content = uploaded_txt.getvalue().decode("utf-8-sig", errors="replace")
            review_source = uploaded_txt.name
        elif txt_path_input.strip() and os.path.isfile(txt_path_input.strip()):
            with open(txt_path_input.strip(), "r", encoding="utf-8-sig", errors="replace") as f:
                review_content = f.read()
            review_source = txt_path_input.strip()
        else:
            candidates = sorted(Path(psd_folder.strip()).glob("new_*.txt"))
            if not candidates:
                candidates = sorted(Path(psd_folder.strip()).glob("*.txt"))
            if candidates:
                with open(candidates[0], "r", encoding="utf-8-sig", errors="replace") as f:
                    review_content = f.read()
                review_source = str(candidates[0])

        if not review_content:
            st.error("Không tìm thấy file review `.txt`. Hãy upload hoặc nhập đường dẫn file.")
            return

        parsed_pages = parse_review_txt(review_content)
        diffs = {}
        total_layers = 0
        total_replace = 0
        total_only_psd = 0
        total_auto_split = 0

        with st.spinner(f"Đang đọc {len(psd_files)} file PSD..."):
            for fname in psd_files:
                m = re.search(r"(\d+)", fname)
                page_num = int(m.group(1)) if m else None
                psd_items = read_psd_texts(os.path.join(psd_folder.strip(), fname))
                new_items = parsed_pages.get(page_num, []) if page_num is not None else []
                d = build_page_diff(psd_items, new_items)
                diffs[fname] = {
                    "page_num": page_num,
                    "psd_count": len(psd_items),
                    "new_count": len(new_items),
                    "entries": d["entries"],
                    "auto_split_count": d["auto_split_count"],
                }
                total_layers += len(psd_items)
                total_replace += sum(1 for e in d["entries"] if e["kind"] == "replace")
                total_only_psd += sum(1 for e in d["entries"] if e["kind"] == "only_psd")
                total_auto_split += d["auto_split_count"]

        st.session_state["psd_diff_data"] = {
            "folder": psd_folder.strip(),
            "review_source": review_source,
            "psd_files": psd_files,
            "diffs": diffs,
            "stats": {
                "files": len(psd_files),
                "layers": total_layers,
                "replace": total_replace,
                "only_psd": total_only_psd,
                "auto_split": total_auto_split,
            },
        }
        for k in list(st.session_state.keys()):
            if k.startswith("psd_diff_choice_") or k.startswith("psd_diff_custom_"):
                del st.session_state[k]

    # --- VERIFY MODE ---
    if verify_btn:
        base_dir = psd_folder.strip()
        upd_dir = os.path.join(base_dir, "updated")
        if not os.path.isdir(upd_dir):
            st.warning(f"Chưa có thư mục `{upd_dir}`. Hãy chạy script `.jsx` trong Photoshop trước.")
        else:
            st.subheader("🔎 Kết quả kiểm tra thư mục `updated/`")
            upd_files = find_psd_files(upd_dir)
            rows = []
            for fname in upd_files:
                orig_p = os.path.join(base_dir, fname)
                upd_p = os.path.join(upd_dir, fname)
                if not os.path.isfile(orig_p):
                    continue
                o = read_psd_texts(orig_p)
                u = read_psd_texts(upd_p)
                changed = 0
                for idx in range(min(len(o), len(u))):
                    if norm_text(o[idx]["clean"]) != norm_text(u[idx]["clean"]):
                        changed += 1
                rows.append(
                    {
                        "File": fname,
                        "Layer gốc": len(o),
                        "Layer updated": len(u),
                        "Số layer đã đổi": changed,
                        "Trạng thái": "✅ Khớp số layer" if len(o) == len(u) else "⚠️ Lệch số layer",
                    }
                )
            if rows:
                st.dataframe(rows, use_container_width=True, hide_index=True)

            for log_name in ("update_log.txt", "update_194_log.txt"):
                lp = os.path.join(upd_dir, log_name)
                if os.path.isfile(lp):
                    with st.expander(f"📜 Xem log: {log_name}"):
                        with open(lp, "r", encoding="utf-8-sig", errors="replace") as f:
                            st.code(f.read(), language="text")
                    break

    # --- DIFF REVIEW UI ---
    data = st.session_state.get("psd_diff_data")
    if not data:
        return

    stats = data["stats"]
    st.success(f"Đã đọc xong từ: `{data['review_source']}`")

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("File PSD", stats["files"])
    m2.metric("Text layers", stats["layers"])
    m3.metric("Câu khác nội dung", stats["replace"])
    m4.metric("Layer chỉ có trong PSD", stats["only_psd"])
    m5.metric("Tự gộp tách bong bóng", stats["auto_split"])

    ctrl1, ctrl2, ctrl3 = st.columns([2, 1, 1])
    with ctrl1:
        only_changed = st.toggle("Chỉ hiển thị các câu có khác biệt", value=True, key="psd_diff_only_changed")
        force_upper = st.toggle("Tự viết HOA chữ thay thế (đồng bộ PSD)", value=True, key="psd_diff_force_upper")
    with ctrl2:
        if st.button("✨ Chốt bản mới tất cả", use_container_width=True, key="psd_diff_all_new"):
            for fname, pinfo in data["diffs"].items():
                for idx, e in enumerate(pinfo["entries"]):
                    if e["kind"] == "replace":
                        st.session_state[f"psd_diff_choice_{fname}_{idx}"] = "Dùng bản mới"
            st.rerun()
    with ctrl3:
        if st.button("↩️ Giữ PSD gốc tất cả", use_container_width=True, key="psd_diff_all_old"):
            for fname, pinfo in data["diffs"].items():
                for idx, e in enumerate(pinfo["entries"]):
                    if e["kind"] == "replace":
                        st.session_state[f"psd_diff_choice_{fname}_{idx}"] = "Giữ PSD gốc"
            st.rerun()

    updates_by_file: dict[str, list[dict]] = {}
    selected_count = 0

    for fname in data["psd_files"]:
        pinfo = data["diffs"][fname]
        entries = pinfo["entries"]
        diff_entries = [e for e in entries if e["kind"] in ("replace", "only_psd", "only_new")]
        replace_count = sum(1 for e in entries if e["kind"] == "replace")

        label = f"{fname}  —  {replace_count} câu khác"
        if pinfo["auto_split_count"]:
            label += f" · tự gộp {pinfo['auto_split_count']} cụm tách bong bóng"
        only_psd_c = sum(1 for e in entries if e["kind"] == "only_psd")
        if only_psd_c:
            label += f" · {only_psd_c} layer thừa/SFX"

        with st.expander(label, expanded=(replace_count > 0)):
            if replace_count == 0 and not diff_entries:
                st.info("File này giống hệt bản review.")
                continue

            if replace_count > 0:
                pc1, pc2, _ = st.columns([1, 1, 3])
                with pc1:
                    if st.button(f"Chốt mới ({fname})", key=f"psd_diff_allnew_{fname}"):
                        for idx, e in enumerate(entries):
                            if e["kind"] == "replace":
                                st.session_state[f"psd_diff_choice_{fname}_{idx}"] = "Dùng bản mới"
                        st.rerun()
                with pc2:
                    if st.button(f"Giữ gốc ({fname})", key=f"psd_diff_allold_{fname}"):
                        for idx, e in enumerate(entries):
                            if e["kind"] == "replace":
                                st.session_state[f"psd_diff_choice_{fname}_{idx}"] = "Giữ PSD gốc"
                        st.rerun()

            file_rules = []
            for idx, e in enumerate(entries):
                kind = e["kind"]
                if only_changed and kind in ("equal", "equal_split"):
                    continue

                if kind == "replace":
                    old_h, new_h = highlight_word_diff(e["psd_text"], e["new_text"])
                    warns = detect_warnings(e["psd_text"]) + detect_warnings(e["new_text"])

                    with st.container(border=True):
                        head = f"**#{e['psd_idx']}** (y={e['psd_y']})"
                        if e["speaker"]:
                            head += f" · `{e['speaker']}`"
                        if warns:
                            head += " · ⚠️ " + ", ".join(sorted(set(warns)))
                        st.markdown(head)

                        c_old, c_new = st.columns(2)
                        with c_old:
                            st.markdown(f"<small><b>PSD gốc:</b></small><br>{old_h}", unsafe_allow_html=True)
                        with c_new:
                            st.markdown(f"<small><b>Bản mới:</b></small><br>{new_h}", unsafe_allow_html=True)
                        if e["kr"]:
                            st.caption(f"KR: {e['kr']}")

                        ck = f"psd_diff_choice_{fname}_{idx}"
                        choice = st.radio(
                            "Chọn bản giữ lại",
                            options=["Dùng bản mới", "Giữ PSD gốc", "Sửa tay"],
                            horizontal=True,
                            key=ck,
                            label_visibility="collapsed",
                        )

                        final_val = None
                        if choice == "Dùng bản mới":
                            final_val = e["new_text"]
                        elif choice == "Sửa tay":
                            tk = f"psd_diff_custom_{fname}_{idx}"
                            default_edit = e["new_text"].upper() if force_upper else e["new_text"]
                            final_val = st.text_area(
                                "Nội dung tùy chỉnh",
                                value=st.session_state.get(tk, default_edit),
                                height=72,
                                key=tk,
                                label_visibility="collapsed",
                            )

                        if final_val is not None:
                            out_text = final_val.upper() if (force_upper and choice != "Sửa tay") else final_val
                            wrapped = auto_wrap_for_point_text(out_text)
                            file_rules.append({"find": e["psd_text"], "replace": wrapped})
                            selected_count += 1

                elif kind == "only_psd":
                    st.markdown(
                        f"🔇 **Chỉ có trong PSD #{e['psd_idx']}** (y={e['psd_y']}): `{e['psd_text']}`"
                        + (" `[HIDDEN]`" if e["hidden"] else "")
                    )
                elif kind == "only_new":
                    st.markdown(f"➕ **Chỉ có trong bản mới #{e['new_idx']}**: `{e['new_text']}`")
                else:
                    st.markdown(f"✔️ #{e['psd_idx']}: {e['psd_text']}")

            if file_rules:
                updates_by_file[fname] = file_rules

    st.divider()
    st.subheader(f"📦 Xuất Script Photoshop ({selected_count} layer sẽ được sửa)")

    jsx_content = generate_jsx(data["folder"], updates_by_file, data["psd_files"])
    folder_slug = Path(data["folder"]).name or "psd"
    jsx_filename = f"update_{folder_slug}.jsx"
    jsx_path = os.path.join(data["folder"], jsx_filename)

    ex1, ex2 = st.columns([1, 1])
    with ex1:
        if st.button(
            f"💾 Lưu thẳng vào `{jsx_filename}`",
            type="primary",
            use_container_width=True,
            disabled=(selected_count == 0),
            key="psd_diff_save_jsx",
        ):
            with open(jsx_path, "wb") as f:
                f.write(b"\xef\xbb\xbf" + jsx_content.encode("utf-8"))
            st.success(f"Đã lưu: `{jsx_path}`\nMở Photoshop → **File → Scripts → Browse...** và chọn file này.")
    with ex2:
        st.download_button(
            f"⬇️ Tải về {jsx_filename}",
            data=b"\xef\xbb\xbf" + jsx_content.encode("utf-8"),
            file_name=jsx_filename,
            mime="application/javascript",
            use_container_width=True,
            disabled=(selected_count == 0),
            key="psd_diff_download_jsx",
        )
