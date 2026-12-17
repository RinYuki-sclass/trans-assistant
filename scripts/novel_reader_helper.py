"""
📖 Novel Project Reader & 1:1 Diff Helper
Cloned from Monetize Novel Reader Mode (Warm Editorial Studio).
"""

import html as html_lib
import os
import re
import time
import streamlit as st

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOVEL_PROJECTS_DIR = os.path.join(BASE_DIR, "novel_projects")


def _na_natural_key(s: str):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def na_list_translated_chapters(slug: str) -> list[str]:
    """Return naturally sorted chapter IDs that have a non-empty translation.md."""
    ch_root = os.path.join(NOVEL_PROJECTS_DIR, slug, "chapters")
    if not os.path.isdir(ch_root):
        return []
    out = []
    for d in sorted(os.listdir(ch_root), key=_na_natural_key):
        tp = os.path.join(ch_root, d, "translation.md")
        if os.path.isfile(tp) and os.path.getsize(tp) > 0:
            out.append(d)
    return out


def na_load_text(path: str, default: str = "") -> str:
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return default


def na_save_text(path: str, content: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def _na_split_chapter_md(md_text: str, fallback_title: str = "") -> tuple[str, list[str], str]:
    """Split chapter markdown into (heading_title, body_paragraphs, clean_body_str)."""
    txt = re.sub(r"^---[\s\S]*?---\s*", "", (md_text or "").strip(), count=1).strip()
    if not txt:
        return fallback_title, [], ""
    lines = txt.splitlines()
    title = fallback_title
    body_txt = txt
    if lines and lines[0].lstrip().startswith("#"):
        title = lines[0].lstrip("#").strip()
        body_txt = "\n".join(lines[1:]).strip()
    paras = [p.strip() for p in re.split(r"\n\s*\n", body_txt) if p.strip()]
    if len(paras) <= 1 and "\n" in body_txt:
        paras = [p.strip() for p in body_txt.splitlines() if p.strip()]
    return title, paras, "\n\n".join(paras)


def _na_render_reader_paragraphs(
    vi_paras: list[str],
    memory_data: dict | None = None,
    hl_glossary: bool = False,
) -> str:
    """Render escaped HTML paragraphs with optional Character & Glossary inline highlights."""
    term_map: dict[str, str] = {}
    if hl_glossary and memory_data:
        for c in memory_data.get("characters", []):
            if not isinstance(c, dict):
                continue
            orig = (c.get("original") or c.get("name_cn") or c.get("name_kr") or "").strip()
            role = (c.get("role") or "").strip()
            tip = f"{orig} ({role})" if (orig and role) else (orig or role or "Nhân vật")
            candidates = [
                c.get("name", ""),
                c.get("name_vi", ""),
                c.get("name_hv", ""),
            ]
            aliases = c.get("aliases") or c.get("alias") or []
            if isinstance(aliases, str):
                candidates.extend(aliases.split("/"))
            elif isinstance(aliases, list):
                candidates.extend(str(a) for a in aliases)
            for raw_n in candidates:
                n = str(raw_n or "").strip()
                if len(n) >= 2 and n.lower() not in term_map:
                    term_map[n] = tip

        for g in memory_data.get("glossary", []):
            if not isinstance(g, dict):
                continue
            orig_t = (g.get("original") or "").strip()
            cat_t = (g.get("category") or "").strip()
            tip = f"{orig_t} ({cat_t})" if (orig_t and cat_t) else (orig_t or cat_t or "Glossary")
            trans_str = str(g.get("translation") or "")
            for raw_t in trans_str.split("/"):
                t = raw_t.strip()
                if len(t) >= 3 and t.lower() not in term_map:
                    term_map[t] = tip

    gl_pattern = None
    if term_map:
        sorted_terms = sorted(term_map.keys(), key=len, reverse=True)
        gl_pattern = re.compile(
            r"(?<!\w)(" + "|".join(re.escape(x) for x in sorted_terms) + r")(?!\w)",
            flags=re.IGNORECASE,
        )
        lower_tip = {k.lower(): v for k, v in term_map.items()}
    else:
        lower_tip = {}

    rendered = []
    for p in vi_paras:
        safe = html_lib.escape(p)
        if gl_pattern is not None:
            def _rep_gl(m):
                txt = m.group(1)
                tip = html_lib.escape(lower_tip.get(txt.lower(), "Glossary"), quote=True)
                return f'<span class="na-gl-term" title="{tip}">{txt}</span>'
            safe = gl_pattern.sub(_rep_gl, safe)
        rendered.append(f"<p>{safe}</p>")
    return "".join(rendered)


def _na_render_side_by_side(
    left_paras: list[str],
    right_paras: list[str],
    left_label: str,
    right_label: str,
    height: int = 560,
):
    max_len = max(len(left_paras), len(right_paras))
    if max_len == 0:
        st.info("Chưa có dữ liệu để đối chiếu.")
        return

    rows = []
    for idx in range(max_len):
        lp = left_paras[idx] if idx < len(left_paras) else None
        rp = right_paras[idx] if idx < len(right_paras) else None
        n = idx + 1
        l_cell = (
            f"<span class='sbs-num'>[{n}]</span> {html_lib.escape(lp)}"
            if lp is not None
            else "<span class='sbs-empty'>(Không có đoạn tương ứng)</span>"
        )
        r_cell = (
            f"<span class='sbs-num'>[{n}]</span> {html_lib.escape(rp)}"
            if rp is not None
            else "<span class='sbs-empty'>(Thiếu đoạn dịch tương ứng)</span>"
        )
        bg_warn = " style='background:rgba(239,68,68,0.08);'" if (lp is None or rp is None) else ""
        rows.append(f"<tr{bg_warn}><td style='width:50%;'>{l_cell}</td><td style='width:50%;'>{r_cell}</td></tr>")

    html_table = (
        f"<div class='sbs-wrap' style='max-height:{height}px;'>"
        f"<table class='sbs-table'>"
        f"<thead><tr><th style='width:50%;'>{html_lib.escape(left_label)} ({len(left_paras)} đoạn)</th>"
        f"<th style='width:50%;'>{html_lib.escape(right_label)} ({len(right_paras)} đoạn)</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table></div>"
    )
    st.markdown(html_table, unsafe_allow_html=True)


def render_novel_reader_view(
    na_proj: str,
    na_cfg: dict,
    memory_data: dict,
):
    """Render the full Warm Editorial Studio Novel Reader view for a novel_projects/<slug>."""
    try:
        from ui_theme import render_kpi_strip
    except ImportError:
        try:
            from scripts.ui_theme import render_kpi_strip
        except ImportError:
            def render_kpi_strip(items):
                cols = st.columns(len(items))
                for c, it in zip(cols, items):
                    c.metric(it.get("label", ""), it.get("value", ""))

    st.markdown("### 📖 Đọc Truyện & Đối Chiếu 1:1")

    tr_chs = na_list_translated_chapters(na_proj)
    if not tr_chs:
        st.info(
            f"Dự án **{na_cfg.get('title', na_proj)}** hiện chưa có chương nào đã dịch (`translation.md`). "
            "Hãy dịch chương ở tab **🌐 Translate** trước."
        )
        return

    active_key = f"na_active_ch_{na_proj}"
    box_key = f"na_sel_ch_box_{na_proj}"
    pending_key = f"na_pending_ch_{na_proj}"

    pending_ch = st.session_state.pop(pending_key, None)
    if pending_ch in tr_chs:
        st.session_state[active_key] = pending_ch
        st.session_state[box_key] = pending_ch
    elif box_key not in st.session_state or st.session_state[box_key] not in tr_chs:
        fallback_ch = st.session_state.get(active_key)
        st.session_state[box_key] = fallback_ch if fallback_ch in tr_chs else tr_chs[0]

    cur_ch_idx = tr_chs.index(st.session_state[box_key])

    def _na_jump_to_ch(target_ch: str):
        st.session_state[pending_key] = target_ch
        st.session_state["na_scroll_to_top"] = True
        st.rerun()

    c_nav1, c_nav2, c_nav3 = st.columns([1.3, 3.4, 1.3], vertical_alignment="bottom")
    with c_nav1:
        if st.button("⬅️ Trước", key=f"na_prev_ch_{na_proj}", disabled=(cur_ch_idx <= 0), use_container_width=True):
            _na_jump_to_ch(tr_chs[cur_ch_idx - 1])
    with c_nav2:
        sel_ch = st.selectbox(
            f"Chọn chương ({len(tr_chs)} chương đã dịch):",
            tr_chs,
            key=box_key,
        )
        st.session_state[active_key] = sel_ch
        cur_ch_idx = tr_chs.index(sel_ch)
    with c_nav3:
        if st.button("Sau ➡️", key=f"na_next_ch_{na_proj}", disabled=(cur_ch_idx >= len(tr_chs) - 1), use_container_width=True):
            _na_jump_to_ch(tr_chs[cur_ch_idx + 1])

    ch_dir = os.path.join(NOVEL_PROJECTS_DIR, na_proj, "chapters", sel_ch)
    vi_path = os.path.join(ch_dir, "translation.md")
    raw_path = os.path.join(ch_dir, "source.md")

    vi_full = na_load_text(vi_path, "")
    raw_full = na_load_text(raw_path, "")

    ch_title, vi_paras, vi_clean_body = _na_split_chapter_md(vi_full, sel_ch)
    _, raw_paras, _ = _na_split_chapter_md(raw_full, sel_ch)

    word_cnt_top = len(vi_clean_body.split())
    if raw_paras:
        diff_n = abs(len(vi_paras) - len(raw_paras))
        align_val = "Khớp 100%" if diff_n == 0 else f"Lệch {diff_n} đoạn"
        align_pill = f"{len(vi_paras)} / {len(raw_paras)} đoạn"
        align_tone = "green" if diff_n == 0 else "amber"
    else:
        align_val = f"{len(vi_paras)} đoạn"
        align_pill = "Chưa có raw"
        align_tone = "neutral"

    prog_pct = round(((cur_ch_idx + 1) / len(tr_chs)) * 100)
    n_chars = len(memory_data.get("characters", [])) if memory_data else 0
    n_terms = len(memory_data.get("glossary", [])) if memory_data else 0

    render_kpi_strip([
        {"icon": "📝", "label": "Số từ", "value": f"{word_cnt_top:,}", "pill": f"~{max(1, round(word_cnt_top / 220))} phút đọc", "tone": "teal"},
        {"icon": "⚖️", "label": "Khớp đoạn 1:1", "value": align_val, "pill": align_pill, "tone": align_tone},
        {"icon": "✨", "label": "Bộ nhớ truyện", "value": f"{n_chars} NV · {n_terms} từ", "pill": "Glossary & Nhân vật", "tone": "amber"},
        {"icon": "📊", "label": "Tiến độ đọc", "value": f"Ch. {cur_ch_idx + 1} / {len(tr_chs)}", "pill": f"{prog_pct}%", "tone": "green" if prog_pct >= 80 else "neutral"},
    ])

    ch_modes = st.tabs([
        "📖 Đọc Truyện",
        "⚖️ Đối Chiếu Song Ngữ 1:1",
        "✏️ Chỉnh Sửa Trực Tiếp",
    ])

    with ch_modes[0]:
        rc1, rc2, rc3, rc4 = st.columns([1.3, 1.5, 1.1, 1.1], vertical_alignment="bottom")
        with rc1:
            paper_theme = st.selectbox(
                "Nền giấy",
                ["Warm Paper", "Sepia Cổ Điển", "Night Ink"],
                key=f"na_rdr_theme_{na_proj}",
            )
        with rc2:
            font_choice = st.selectbox(
                "Font chữ",
                ["Merriweather (Serif)", "Georgia (Serif)", "Inter (Sans)"],
                key=f"na_rdr_font_{na_proj}",
            )
        with rc3:
            font_px = st.select_slider(
                "Cỡ chữ",
                options=[15, 16, 17, 18, 19, 20, 22],
                value=18,
                key=f"na_rdr_size_{na_proj}",
            )
        with rc4:
            col_width = st.selectbox(
                "Khổ trang",
                ["680px (Sách)", "820px (Vừa)", "100% (Rộng)"],
                key=f"na_rdr_width_{na_proj}",
            )

        tg1, tg_toc, tg_copy, tg3 = st.columns([1.4, 1.3, 1.3, 2.0], vertical_alignment="center")
        with tg1:
            hl_glossary = st.toggle("✨ Glossary & Nhân vật", value=True, key=f"na_rdr_hl_gl_{na_proj}")
        with tg_toc:
            @st.dialog("📑 Mục Lục Chương")
            def _na_open_toc_dialog():
                toc_filter = st.text_input("Tìm chương:", placeholder="VD: 12 hoặc ch_012...", key=f"na_toc_q_{na_proj}")
                filtered_chs = [
                    c for c in tr_chs
                    if not toc_filter.strip() or toc_filter.strip().lower() in c.lower()
                ]
                st.caption(f"Hiển thị {len(filtered_chs)} / {len(tr_chs)} chương đã dịch — bấm để nhảy tới chương.")
                with st.container(height=360):
                    toc_cols = st.columns(3)
                    for idx_c, ch_id in enumerate(filtered_chs):
                        is_cur = (ch_id == sel_ch)
                        btn_lbl = f"● {ch_id}" if is_cur else ch_id
                        with toc_cols[idx_c % 3]:
                            if st.button(
                                btn_lbl,
                                key=f"na_toc_jump_{na_proj}_{ch_id}",
                                type="primary" if is_cur else "secondary",
                                use_container_width=True,
                            ):
                                _na_jump_to_ch(ch_id)

            if st.button("📑 Mục Lục", key=f"na_btn_open_toc_{na_proj}", use_container_width=True):
                _na_open_toc_dialog()
        with tg_copy:
            with st.popover("📋 Copy / Tải", use_container_width=True):
                st.text_input("Tiêu đề chương:", value=ch_title, key=f"na_cp_title_{na_proj}_{sel_ch}")
                st.text_area("Nội dung sạch:", value=vi_clean_body, height=200, key=f"na_cp_body_{na_proj}_{sel_ch}")
                st.download_button(
                    "⬇️ Tải file (.md)",
                    data=vi_full,
                    file_name=f"{na_proj}_{sel_ch}.md",
                    mime="text/markdown",
                    key=f"na_dl_ch_{na_proj}_{sel_ch}",
                    use_container_width=True,
                )
        with tg3:
            word_cnt = len(vi_clean_body.split())
            read_mins = max(1, round(word_cnt / 220))
            st.markdown(
                f"<div style='text-align:right;font-size:0.82rem;color:#6E675F;'>"
                f"📖 {len(vi_paras)} đoạn · {word_cnt:,} từ · ~{read_mins}p</div>",
                unsafe_allow_html=True,
            )

        theme_tokens = {
            "Warm Paper": ("#FCFBF7", "#2D2A26", "#6E675F", "rgba(45,42,38,0.10)", "#0D9488", "rgba(166,112,30,0.14)"),
            "Sepia Cổ Điển": ("#F4ECD8", "#3B2F23", "#6E5D4F", "rgba(59,47,35,0.14)", "#0F766E", "rgba(166,112,30,0.18)"),
            "Night Ink": ("#1E1D1B", "#E5E0D8", "#9E978E", "rgba(229,224,216,0.12)", "#2DD4BF", "rgba(245,158,11,0.18)"),
        }[paper_theme]
        bg_c, ink_c, muted_c, bdr_c, accent_c, gl_bg = theme_tokens

        font_css = {
            "Merriweather (Serif)": "'Merriweather', Georgia, serif",
            "Georgia (Serif)": "Georgia, 'Times New Roman', serif",
            "Inter (Sans)": "'Inter', -apple-system, BlinkMacSystemFont, sans-serif",
        }[font_choice]
        max_w_css = {
            "680px (Sách)": "680px",
            "820px (Vừa)": "820px",
            "100% (Rộng)": "100%",
        }[col_width]

        book_title_disp = html_lib.escape(na_cfg.get("title", na_proj))
        ch_title_disp = html_lib.escape(ch_title)
        reader_body_html = _na_render_reader_paragraphs(vi_paras, memory_data=memory_data, hl_glossary=hl_glossary)

        st.markdown(
            f"""
            <style>
            .na-book-canvas {{
                background: {bg_c};
                color: {ink_c};
                border: 1px solid {bdr_c};
                border-radius: 16px;
                padding: 2.2rem clamp(1.2rem, 4vw, 3.2rem);
                margin: 0.5rem auto 1rem auto;
                max-width: {max_w_css};
                box-shadow: 0 2px 12px rgba(45, 42, 38, 0.05);
                font-family: {font_css};
                font-size: {font_px}px;
                line-height: 1.85;
            }}
            .na-book-eyebrow {{
                font-family: 'Inter', sans-serif;
                font-size: 0.72rem;
                font-weight: 700;
                letter-spacing: 0.1em;
                text-transform: uppercase;
                color: {accent_c};
                margin-bottom: 0.45rem;
            }}
            .na-book-title {{
                font-family: 'Merriweather', Georgia, serif;
                font-size: 1.55em;
                font-weight: 700;
                line-height: 1.35;
                color: {ink_c};
                margin: 0 0 1.1rem 0;
                padding-bottom: 0.9rem;
                border-bottom: 1px solid {bdr_c};
            }}
            .na-book-canvas p {{
                margin: 0 0 1.15em 0;
                text-align: left;
            }}
            .na-gl-term {{
                background: {gl_bg};
                border-bottom: 1.5px dashed #A6701E;
                border-radius: 3px;
                padding: 0 2px;
                cursor: help;
            }}
            </style>
            <div class="na-book-canvas">
                <div class="na-book-eyebrow">{book_title_disp} &nbsp;·&nbsp; {html_lib.escape(sel_ch)} &nbsp;·&nbsp; {word_cnt:,} từ</div>
                <h2 class="na-book-title">{ch_title_disp}</h2>
                {reader_body_html}
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div style="max-width:{max_w_css};margin:0 auto 0.65rem auto;">
                <div style="display:flex;justify-content:space-between;font-size:0.78rem;color:#6E675F;margin-bottom:0.3rem;">
                    <span>Tiến độ đọc</span>
                    <span>Chương {cur_ch_idx + 1} / {len(tr_chs)} ({prog_pct}%)</span>
                </div>
                <div style="width:100%;height:5px;background:#EFECE6;border-radius:999px;overflow:hidden;">
                    <div style="width:{prog_pct}%;height:100%;background:#0D9488;border-radius:999px;"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        bn1, bn2, bn3 = st.columns([1.4, 2.2, 1.4])
        with bn1:
            if st.button("⬅️ Chương trước", key=f"na_bot_prev_{na_proj}_{sel_ch}", disabled=(cur_ch_idx <= 0), use_container_width=True):
                _na_jump_to_ch(tr_chs[cur_ch_idx - 1])
        with bn2:
            st.markdown(
                f"<div style='text-align:center;font-size:0.84rem;color:#6E675F;padding-top:0.45rem;'>"
                f"Đang đọc <strong>{html_lib.escape(sel_ch)}</strong></div>",
                unsafe_allow_html=True,
            )
        with bn3:
            if st.button("Chương sau ➡️", type="primary", key=f"na_bot_next_{na_proj}_{sel_ch}", disabled=(cur_ch_idx >= len(tr_chs) - 1), use_container_width=True):
                _na_jump_to_ch(tr_chs[cur_ch_idx + 1])

    with ch_modes[1]:
        if not raw_paras:
            st.warning(f"Chưa tìm thấy file raw tại `novel_projects/{na_proj}/chapters/{sel_ch}/source.md`.")
        else:
            _na_render_side_by_side(raw_paras, vi_paras, "📖 Raw Gốc (source.md)", "🇻🇳 Bản Dịch Tiếng Việt (translation.md)")

    with ch_modes[2]:
        edited_md = st.text_area(
            f"Chỉnh sửa trực tiếp `chapters/{sel_ch}/translation.md`:",
            value=vi_full,
            height=460,
            key=f"na_edit_vi_area_{na_proj}_{sel_ch}",
        )
        if st.button("💾 Lưu thay đổi", key=f"na_save_vi_edit_{na_proj}_{sel_ch}", type="primary"):
            na_save_text(vi_path, edited_md)
            st.success(f"✅ Đã lưu `chapters/{sel_ch}/translation.md`!")
            st.rerun()
