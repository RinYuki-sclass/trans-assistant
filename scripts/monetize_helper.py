"""
💰 Monetize Novel Studio & Library Hub
Giao diện quản lý dự án xuất bản kiếm tiền (monetize_projects/) đồng bộ 100% trải nghiệm với Novel Project (novel_projects/).
Tuân thủ tuyệt đối Universal Zero Google API Key Mandate (100% xử lý local & sinh prompt subagent cho Antigravity IDE).
"""

import os
import re
import json
import time
import base64
import shutil
import html as html_lib
from datetime import datetime, timezone, timedelta
from collections import Counter

import streamlit as st
import pandas as pd


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MONETIZE_PROJECTS_DIR = os.path.join(BASE_DIR, "monetize_projects")
NOVEL_PROJECTS_DIR = os.path.join(BASE_DIR, "novel_projects")
os.makedirs(MONETIZE_PROJECTS_DIR, exist_ok=True)


def _now_gmt7() -> datetime:
    return datetime.now(timezone(timedelta(hours=7)))


def mn_slugify(title: str) -> str:
    s = (title or "").strip().lower()
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"[\s_-]+", "-", s)
    return s[:48] or "monetize-novel"


def mn_project_dir(slug: str) -> str:
    return os.path.join(MONETIZE_PROJECTS_DIR, slug)


def mn_raw_project_dir(slug: str) -> str:
    return os.path.join(NOVEL_PROJECTS_DIR, slug)


def mn_load_json(path: str, default=None):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8-sig") as f:
                return json.load(f)
        except Exception:
            pass
    return default if default is not None else {}


def mn_save_json(path: str, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def mn_load_text(path: str, default: str = "") -> str:
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8-sig") as f:
                return f.read()
        except Exception:
            pass
    return default


def mn_save_text(path: str, content: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def _nat_key(s: str):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", str(s))]


def mn_parse_meta_md_fallback(slug: str) -> dict:
    """Fallback parser if a folder in monetize_projects/ only has meta_en.md & glossary_en.json without config.json."""
    p_dir = mn_project_dir(slug)
    meta_txt = mn_load_text(os.path.join(p_dir, "meta_en.md"), "")
    gl_data = mn_load_json(os.path.join(p_dir, "glossary_en.json"), {})
    raw_cfg = mn_load_json(os.path.join(mn_raw_project_dir(slug), "config.json"), {})

    title = gl_data.get("english_title") or ""
    if not title and meta_txt:
        m_t = re.search(r"\*\*English Title:\*\*\s*(.+)", meta_txt)
        if m_t:
            title = m_t.group(1).strip()
        else:
            m_h1 = re.search(r"^#\s+(.+?)(?:\s*\(|$)", meta_txt, re.MULTILINE)
            if m_h1:
                title = m_h1.group(1).strip()

    cn_title = gl_data.get("chinese_title") or raw_cfg.get("chinese_title") or ""
    if not cn_title and meta_txt:
        m_cn = re.search(r"\*\*Raw Title:\*\*\s*(.+)", meta_txt)
        if m_cn:
            cn_title = m_cn.group(1).strip()

    author = gl_data.get("author") or raw_cfg.get("author") or "Web Novel"
    if meta_txt:
        m_au = re.search(r"\*\*Author:\*\*\s*(.+)", meta_txt)
        if m_au:
            author = m_au.group(1).strip()

    platform = "foxaholic.com + Ko-fi"
    if meta_txt:
        m_pl = re.search(r"\*\*Target Platform:\*\*\s*(.+)", meta_txt)
        if m_pl:
            platform = re.sub(r"[`*]", "", m_pl.group(1)).strip()

    nu_status = ""
    if meta_txt:
        m_nu = re.search(r"\*\*Novel Updates Status:\*\*\s*(.+)", meta_txt)
        if m_nu:
            nu_status = re.sub(r"[*]", "", m_nu.group(1)).strip()

    total_ch = raw_cfg.get("chapters_count", 0)
    if meta_txt and not total_ch:
        m_ch = re.search(r"(\d+)\s*Chapters", meta_txt, re.IGNORECASE)
        if m_ch:
            total_ch = int(m_ch.group(1))

    desc = ""
    if meta_txt:
        m_syn = re.search(r"##\s*📖\s*English Synopsis.*?\n([\s\S]*?)(?:\n---|\n##\s|$)", meta_txt)
        if m_syn:
            desc = m_syn.group(1).strip()

    tags = []
    if meta_txt:
        m_tags = re.search(r"\*\*Genre / Tags:\*\*\s*(.+)", meta_txt)
        if m_tags:
            tags = [t.strip(" `*,") for t in m_tags.group(1).split(",") if t.strip(" `*,")]

    return {
        "title": title or raw_cfg.get("title") or slug,
        "vi_title": raw_cfg.get("title") or "",
        "chinese_title": cn_title,
        "korean_title": raw_cfg.get("korean_title") or "",
        "author": author,
        "slug": slug,
        "source_lang": raw_cfg.get("source_lang") or ("Chinese" if cn_title else "Chinese"),
        "target_lang": "English",
        "target_platform": platform,
        "nu_status": nu_status,
        "total_chapters": total_ch,
        "free_chapters_plan": "",
        "revenue_notes": "",
        "tags": tags,
        "description": desc or raw_cfg.get("description", ""),
        "style_guide": "English literary prose. Zero narrative em-dashes (—). 1:1 paragraph alignment with double newline (\\n\\n).",
        "cover_url": raw_cfg.get("cover_url") or "",
        "raw_links": raw_cfg.get("raw_links", {}),
        "created_at": raw_cfg.get("created_at") or "",
        "is_completed": False,
        "is_dropped": False,
    }


def mn_load_config(slug: str) -> dict:
    cfg_path = os.path.join(mn_project_dir(slug), "config.json")
    fallback = mn_parse_meta_md_fallback(slug)
    if os.path.exists(cfg_path):
        saved = mn_load_json(cfg_path, {})
        merged = dict(fallback)
        merged.update({k: v for k, v in saved.items() if v is not None})
        return merged
    return fallback


def mn_save_config(slug: str, cfg: dict):
    mn_save_json(os.path.join(mn_project_dir(slug), "config.json"), cfg)


def mn_list_projects(include_dropped: bool = False, include_completed: bool = False) -> list[str]:
    if not os.path.exists(MONETIZE_PROJECTS_DIR):
        return []
    result = []
    for name in sorted(os.listdir(MONETIZE_PROJECTS_DIR)):
        p_dir = os.path.join(MONETIZE_PROJECTS_DIR, name)
        if not os.path.isdir(p_dir) or name.startswith("."):
            continue
        has_marker = any(
            os.path.exists(os.path.join(p_dir, fn))
            for fn in ("config.json", "meta_en.md", "glossary_en.json", "chapters_en")
        )
        if not has_marker:
            continue
        if not include_dropped or not include_completed:
            cfg = mn_load_config(name)
            if not include_dropped and cfg.get("is_dropped", False):
                continue
            if not include_completed and cfg.get("is_completed", False):
                continue
        result.append(name)
    return result


def mn_set_project_dropped(slug: str, is_dropped: bool = True, drop_reason: str = None) -> bool:
    try:
        cfg = mn_load_config(slug)
        cfg["is_dropped"] = is_dropped
        if is_dropped:
            cfg["is_completed"] = False
            if drop_reason is not None:
                cfg["drop_reason"] = drop_reason.strip()
        mn_save_config(slug, cfg)
        return True
    except Exception:
        return False


def mn_set_project_completed(slug: str, is_completed: bool = True) -> bool:
    try:
        cfg = mn_load_config(slug)
        cfg["is_completed"] = is_completed
        if is_completed:
            cfg["is_dropped"] = False
        mn_save_config(slug, cfg)
        return True
    except Exception:
        return False


def mn_list_en_chapters(slug: str) -> list[str]:
    """Return sorted list of translated chapter IDs (e.g. ['ch_001', 'ch_019']) from chapters_en/."""
    ch_dir = os.path.join(mn_project_dir(slug), "chapters_en")
    if not os.path.exists(ch_dir):
        return []
    items = []
    for fn in os.listdir(ch_dir):
        if fn.lower().endswith(".md") and not fn.startswith("."):
            items.append(os.path.splitext(fn)[0])
    return sorted(items, key=_nat_key)


def mn_list_raw_chapters(slug: str) -> list[str]:
    """Return sorted list of raw chapter IDs available in novel_projects/<slug>/chapters/."""
    raw_ch_root = os.path.join(mn_raw_project_dir(slug), "chapters")
    if not os.path.exists(raw_ch_root):
        return []
    return sorted(
        [d for d in os.listdir(raw_ch_root) if os.path.isdir(os.path.join(raw_ch_root, d))],
        key=_nat_key,
    )


def mn_load_glossary(slug: str) -> dict:
    p = os.path.join(mn_project_dir(slug), "glossary_en.json")
    data = mn_load_json(p, {})
    if not isinstance(data, dict):
        data = {}
    chars = data.get("characters", [])
    if not isinstance(chars, list):
        chars = []
    terms = data.get("terms", {})
    if isinstance(terms, list):
        t_dict = {}
        for item in terms:
            if isinstance(item, dict) and item.get("original"):
                t_dict[item["original"]] = item.get("translation", "")
        terms = t_dict
    elif not isinstance(terms, dict):
        terms = {}
    data["characters"] = chars
    data["terms"] = terms
    return data


def mn_save_glossary(slug: str, gl_data: dict):
    cfg = mn_load_config(slug)
    gl_out = {
        "project": slug,
        "english_title": gl_data.get("english_title") or cfg.get("title", slug),
        "chinese_title": gl_data.get("chinese_title") or cfg.get("chinese_title", ""),
        "author": gl_data.get("author") or cfg.get("author", ""),
        "characters": gl_data.get("characters", []),
        "terms": gl_data.get("terms", {}),
    }
    mn_save_json(os.path.join(mn_project_dir(slug), "glossary_en.json"), gl_out)


def mn_resolve_cover_src(slug: str, cover_url: str = "") -> tuple[str, str]:
    """
    Resolve cover image for both HTML <img src='...'> (using data URI for local files)
    and st.image() path/url. Returns (html_img_src, raw_path_or_url).
    """
    c_val = (cover_url or "").strip()
    search_dirs = [mn_project_dir(slug), mn_raw_project_dir(slug)]

    if not c_val:
        raw_cfg = mn_load_json(os.path.join(mn_raw_project_dir(slug), "config.json"), {})
        c_val = (raw_cfg.get("cover_url") or "").strip()

    local_file = ""
    if c_val and os.path.exists(c_val):
        local_file = c_val
    elif not c_val or not c_val.startswith(("http://", "https://", "data:")):
        for d in search_dirs:
            if not os.path.exists(d):
                continue
            for ext in ("jpg", "jpeg", "png", "webp"):
                cand = os.path.join(d, f"cover.{ext}")
                if os.path.exists(cand):
                    local_file = cand
                    break
            if local_file:
                break

    if local_file and os.path.exists(local_file):
        try:
            ext = os.path.splitext(local_file)[1].lower().lstrip(".")
            mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
            with open(local_file, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
            return f"data:{mime};base64,{b64}", local_file
        except Exception:
            return "", local_file

    if c_val.startswith(("http://", "https://", "data:")):
        return c_val, c_val

    return "", ""


def mn_get_project_summary_stats(slug: str) -> dict:
    cfg = mn_load_config(slug)
    en_chs = mn_list_en_chapters(slug)
    raw_chs = mn_list_raw_chapters(slug)

    n_trans = len(en_chs)
    n_raw_local = len(raw_chs)
    n_total = max(int(cfg.get("total_chapters") or 0), n_raw_local, n_trans)

    gl = mn_load_glossary(slug)
    n_chars = len(gl.get("characters", []))
    n_terms = len(gl.get("terms", {}))

    pct = int((n_trans / n_total) * 100) if n_total > 0 else 0
    html_cov, raw_cov = mn_resolve_cover_src(slug, cfg.get("cover_url", ""))

    return {
        "slug": slug,
        "title": cfg.get("title") or slug,
        "vi_title": cfg.get("vi_title") or "",
        "chinese_title": cfg.get("chinese_title") or "",
        "korean_title": cfg.get("korean_title") or "",
        "author": (cfg.get("author") or "Web Novel").strip(),
        "source_lang": cfg.get("source_lang") or "Chinese",
        "target_lang": cfg.get("target_lang") or "English",
        "target_platform": cfg.get("target_platform") or "foxaholic.com + Ko-fi",
        "nu_status": cfg.get("nu_status") or "",
        "free_chapters_plan": cfg.get("free_chapters_plan") or "",
        "revenue_notes": cfg.get("revenue_notes") or "",
        "tags": cfg.get("tags", []),
        "description": cfg.get("description") or "",
        "created_at": cfg.get("created_at") or "",
        "style_guide": cfg.get("style_guide") or "",
        "raw_links": cfg.get("raw_links", {}),
        "n_chapters": n_total,
        "n_raw_local": n_raw_local,
        "n_translated": n_trans,
        "en_chapters": en_chs,
        "progress_pct": pct,
        "n_chars": n_chars,
        "n_terms": n_terms,
        "is_dropped": bool(cfg.get("is_dropped", False)),
        "is_completed": bool(cfg.get("is_completed", False)),
        "drop_reason": cfg.get("drop_reason", ""),
        "cover_html_src": html_cov,
        "cover_raw": raw_cov,
    }


def mn_get_all_projects_summary(include_archived: bool = True) -> list[dict]:
    slugs = mn_list_projects(include_dropped=include_archived, include_completed=include_archived)
    out = []
    for s in slugs:
        try:
            out.append(mn_get_project_summary_stats(s))
        except Exception:
            pass
    return out


def mn_get_unique_authors(summaries: list[dict]) -> list[tuple[str, int]]:
    counts = Counter()
    for item in summaries:
        auth = (item.get("author") or "").strip() or "Chưa rõ tác giả"
        counts[auth] += 1
    return sorted(counts.items(), key=lambda x: (-x[1], x[0].lower()))


def mn_generate_meta_md_from_config(cfg: dict) -> str:
    title = cfg.get("title", cfg.get("slug", "Novel"))
    cn_title = cfg.get("chinese_title") or cfg.get("korean_title") or ""
    h1_suffix = f" ({cn_title})" if cn_title else ""
    tags_list = cfg.get("tags", [])
    tags_str = ", ".join(f"`{t}`" for t in tags_list) if tags_list else "`Danmei`, `Romance`"
    slug = cfg.get("slug", "")

    return (
        f"# {title}{h1_suffix}\n\n"
        f"## 📌 Basic Info (Foxaholic / Novel Updates Ready)\n"
        f"- **English Title:** {title}\n"
        f"- **Raw Title:** {cn_title or '-'}\n"
        f"- **Vietnamese Title:** {cfg.get('vi_title') or '-'}\n"
        f"- **Author:** {cfg.get('author') or '-'}\n"
        f"- **Source:** {cfg.get('source_site') or cfg.get('source_lang', 'Chinese')}\n"
        f"- **Raw Path:** `../../novel_projects/{slug}/chapters/`\n"
        f"- **Target Platform:** {cfg.get('target_platform') or 'foxaholic.com + Ko-fi'}\n"
        f"- **Novel Updates Status:** {cfg.get('nu_status') or 'Chưa kiểm tra'}\n"
        f"- **Genre / Tags:** {tags_str}\n\n"
        f"---\n\n"
        f"## 📖 English Synopsis\n\n"
        f"{cfg.get('description') or 'Synopsis pending...'}\n\n"
        f"---\n\n"
        f"## 💡 Publishing & Monetization Plan\n"
        f"- **Schedule & Coin Plan:** {cfg.get('free_chapters_plan') or 'Free Ch 1–10 -> Coin VIP / Ko-fi early access, unlock 2–3 ch/week.'}\n"
        f"- **Status / Notes:** {cfg.get('revenue_notes') or 'Initialized.'}\n"
    )


def mn_sync_publish_tracker_md():
    """Regenerate the summary table inside monetize_projects/PUBLISH_TRACKER.md from live project states."""
    summaries = mn_get_all_projects_summary(include_archived=True)
    rows = []
    for idx, p in enumerate(summaries, 1):
        sub = p.get("vi_title") or p.get("chinese_title") or ""
        name_col = f"**{p['title']}**" + (f"<br>*({sub})*" if sub else "")
        en_chs = p.get("en_chapters", [])
        ch_range = ""
        if en_chs:
            ch_range = f" *({en_chs[0]}–{en_chs[-1]})*" if len(en_chs) > 1 else f" *({en_chs[0]})*"
        prog_col = f"`{p['n_translated']} / {p['n_chapters']}`{ch_range}"
        rows.append(
            f"| {idx} | `{p['slug']}` | {name_col} | **{p['target_platform']}** | "
            f"{p['nu_status'] or '-'} | {prog_col} | {p['free_chapters_plan'] or '-'} | {p['revenue_notes'] or '-'} |"
        )

    table_str = "\n".join(rows) if rows else "| - | - | Chưa có dự án | - | - | - | - | - |"
    md = (
        "# 💰 MONETIZE PROJECTS — PUBLISH TRACKER\n\n"
        "Thư mục quản lý riêng các bộ truyện xuất bản kiếm tiền (tiếng Anh trên **Foxaholic / Novel Updates** & tiếng Việt trên **TruyenHD**).\n"
        "> *Lưu ý: Thư mục gốc `novel_projects/<slug>/` vẫn giữ nguyên làm kho raw (`source.md`), bản dịch tiếng Việt và memory gốc.*\n\n"
        "---\n\n"
        "## 📊 BẢNG THEO DÕI TỔNG HỢP\n\n"
        "| # | Slug | Tên truyện (EN / VI) | Sàn mục tiêu | Trạng thái Novel Updates | Tiến độ dịch | Lịch mở khóa / Coin | Doanh thu / Ghi chú |\n"
        "| :---: | :--- | :--- | :--- | :--- | :---: | :--- | :--- |\n"
        f"{table_str}\n\n"
        "---\n\n"
        "## 📝 QUY TRÌNH VẬN HÀNH CHUẨN (WORKFLOW)\n"
        "> Chi tiết đầy đủ quy chuẩn & câu lệnh mẫu xem tại **[AGENTS.md](file:///d:/Nhung/trans-tool/monetize_projects/AGENTS.md)**.\n\n"
        "1. **Kiểm tra trùng lặp:** Tra tên gốc tiếng Trung & tác giả trên `novelupdates.com` trước khi thêm bộ mới vào thư mục này.\n"
        "2. **Chuẩn bị hồ sơ:** Tạo `meta_en.md` (Tựa EN, Synopsis đã khử mùi AI, Tags chuẩn NU) và `glossary_en.json` (Tên nhân vật Pinyin + Thuật ngữ tiếng Anh cố định).\n"
        "3. **Dây chuyền dịch & 2 Subagents bắt buộc:**\n"
        "   - **Bước 3.1 (Dịch in-context):** Đọc raw từ `../../novel_projects/<slug>/chapters/ch_xxx/source.md` -> xuất bản tiếng Anh vào `chapters_en/ch_xxx.md`.\n"
        "   - **Bước 3.2 (`novel-deai-humanizer`):** Chạy subagent `.agents/skills/novel-deai-humanizer/SKILL.md` để gỡ dấu `—` trần thuật và khử toàn bộ cụm từ mùi AI.\n"
        "   - **Bước 3.3 (`novel-consistency-guardian`):** Chạy subagent `.agents/skills/novel-consistency-guardian/SKILL.md` để chốt chặn nhất quán tên nhân vật, thuật ngữ, đại từ (`he/she`) và bổ sung thực thể mới vào `glossary_en.json`.\n"
        "4. **Quy tắc Foxaholic & Ko-fi:**\n"
        "   - Giữ lịch mở khóa miễn phí đều đặn (tối thiểu 1–3 chương/tuần) để lên trang chủ Novel Updates.\n"
        "   - Gắn link Ko-fi theo mô hình **Sponsored Chapters / Tip** (tuyệt đối không bán file `.epub` rời).\n"
    )
    mn_save_text(os.path.join(MONETIZE_PROJECTS_DIR, "PUBLISH_TRACKER.md"), md)
    return md


@st.dialog("📖 Văn Án & Kế Hoạch Monetize Tiểu Thuyết", width="large")
def mn_show_synopsis_dialog(p: dict):
    """Modal dialog hiển thị Văn án EN, Tags NU, Trạng thái độc quyền & Kế hoạch Coin (đồng bộ Novel Project)."""
    title = p.get("title", "Monetize Novel")
    vi_title = p.get("vi_title", "")
    orig_title = p.get("chinese_title") or p.get("korean_title") or ""
    author = p.get("author") or "Chưa rõ tác giả"
    src_lang = p.get("source_lang", "Chinese")
    tgt_lang = p.get("target_lang", "English")
    desc = (p.get("description") or "").strip()
    n_trans = p.get("n_translated", 0)
    n_ch = p.get("n_chapters", 0)
    prog_pct = p.get("progress_pct", 0)
    slug = p.get("slug", "")
    platform = p.get("target_platform", "")
    nu_status = p.get("nu_status", "")
    coin_plan = p.get("free_chapters_plan", "")
    tags = p.get("tags", [])

    sub_line = ""
    if vi_title or orig_title:
        parts_sub = [x for x in [vi_title, orig_title] if x]
        sub_line = f"<div style='font-size:0.92rem;color:#64748B;margin-top:3px;'>{' &nbsp;•&nbsp; '.join(html_lib.escape(x) for x in parts_sub)}</div>"

    st.markdown(
        f"<div style='margin-bottom:8px;'>"
        f"<div style='font-size:1.35rem;font-weight:700;color:#0F172A;line-height:1.3;'>{html_lib.escape(title)}</div>"
        f"{sub_line}"
        f"</div>",
        unsafe_allow_html=True,
    )

    info_badges = [
        f"✍️ <b>Tác giả:</b> <span style='color:#0D9488;font-weight:600;'>{html_lib.escape(author)}</span>",
        f"🌐 <b>Ngôn ngữ:</b> {html_lib.escape(src_lang)} → {html_lib.escape(tgt_lang)}",
        f"🦊 <b>Sàn:</b> <span style='color:#0F766E;font-weight:600;'>{html_lib.escape(platform)}</span>",
        f"📊 <b>Tiến độ:</b> {n_trans}/{n_ch} chương ({prog_pct}%)",
    ]
    if nu_status:
        info_badges.append(f"🔎 <b>NU:</b> {html_lib.escape(nu_status)}")

    st.markdown(
        f"<div style='font-size:0.85rem;color:#475569;margin-bottom:12px;padding:8px 12px;background:#F1F5F9;border-radius:6px;display:flex;flex-wrap:wrap;gap:12px;align-items:center;'>"
        f"{' &nbsp;•&nbsp; '.join(info_badges)}"
        f"</div>",
        unsafe_allow_html=True,
    )

    if tags:
        tags_html = "".join(
            f"<span style='background:#CCFBF1;color:#0F766E;padding:2px 8px;border-radius:12px;font-size:0.76rem;font-weight:600;margin-right:6px;margin-bottom:4px;display:inline-block;'>{html_lib.escape(str(t))}</span>"
            for t in tags
        )
        st.markdown(f"<div style='margin-bottom:12px;'>{tags_html}</div>", unsafe_allow_html=True)

    cover_raw = p.get("cover_raw") or ""
    synopsis_box_html = (
        f"<div style='background:#F8FAFC;border:1px solid #E2E8F0;border-left:4px solid #0D9488;border-radius:8px;"
        f"padding:16px 20px;font-size:0.92rem;line-height:1.75;color:#1E293B;max-height:420px;overflow-y:auto;"
        f"white-space:pre-wrap;font-family:system-ui, -apple-system, sans-serif;box-shadow:inset 0 1px 2px rgba(0,0,0,0.03);margin-bottom:12px;'>"
        f"{html_lib.escape(desc) if desc else 'Chưa có nội dung English Synopsis.'}"
        f"</div>"
    )

    if cover_raw:
        col_cov, col_desc = st.columns([1, 2.5])
        with col_cov:
            try:
                st.image(cover_raw, use_container_width=True, caption=f"Bìa: {title}")
            except Exception:
                st.caption("🖼️ [Ảnh bìa không khả dụng]")
        with col_desc:
            st.markdown(synopsis_box_html, unsafe_allow_html=True)
    else:
        st.markdown(synopsis_box_html, unsafe_allow_html=True)

    if coin_plan or p.get("revenue_notes"):
        st.markdown(
            f"<div style='background:#FFFBEB;border:1px solid #FDE68A;border-radius:8px;padding:10px 14px;font-size:0.86rem;color:#92400E;margin-bottom:14px;'>"
            f"💰 <b>Kế hoạch Mở Khóa & Coin:</b> {html_lib.escape(coin_plan or 'Chưa đặt')} "
            f"{('<br>📌 <b>Ghi chú:</b> ' + html_lib.escape(p.get('revenue_notes', ''))) if p.get('revenue_notes') else ''}"
            f"</div>",
            unsafe_allow_html=True,
        )

    col_act1, col_act2 = st.columns([2, 1])
    with col_act1:
        is_active = st.session_state.get("mn_project") == slug
        if not is_active:
            if st.button("🚀 Mở Dự Án Này Làm Việc", key=f"mn_btn_dlg_open_{slug}", type="primary", use_container_width=True):
                st.session_state["mn_project"] = slug
                st.rerun()
        else:
            st.success("🎯 Dự án này hiện đang được mở làm việc")
    with col_act2:
        st.caption(f"📁 Slug: `{slug}`")


def mn_export_local_epub_bytes(slug: str) -> tuple[bytes, str] | None:
    """Đóng gói EPUB đọc thử nội bộ trên thiết bị cá nhân (KHÔNG dùng để bán rời trên Ko-fi)."""
    cfg = mn_load_config(slug)
    en_chs = mn_list_en_chapters(slug)
    if not en_chs:
        return None
    from epub_generator import create_epub

    ch_list = []
    for ch in en_chs:
        p = os.path.join(mn_project_dir(slug), "chapters_en", f"{ch}.md")
        raw_md = mn_load_text(p, "").strip()
        if not raw_md:
            continue
        lines = raw_md.splitlines()
        ch_title = ch
        body = raw_md
        if lines and lines[0].lstrip().startswith("#"):
            ch_title = lines[0].lstrip("#").strip()
            body = "\n".join(lines[1:]).strip()
        paras = [pr.strip() for pr in re.split(r"\n\s*\n", body) if pr.strip()]
        ch_list.append({
            "title": ch_title,
            "paragraphs": paras,
            "full_text": body,
            "word_count": len(body.split()),
        })
    if not ch_list:
        return None

    fname = f"{mn_slugify(cfg.get('title') or slug)}-en.epub"
    ep_bytes = create_epub(
        title=cfg.get("title") or slug,
        author=cfg.get("author") or "Monetize Studio",
        chapters=ch_list,
        description=cfg.get("description") or "",
        language="en",
    )
    return ep_bytes, fname


def _mn_split_chapter_md(md_text: str, fallback_title: str = "") -> tuple[str, list[str], str]:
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


def mn_run_local_deai_and_consistency_audit(en_text: str, raw_text: str, gl_data: dict) -> dict:
    """
    100% Local Rule-Based De-AI & Consistency Audit (0 API Key):
    1. Quét dấu em-dash '—' trong câu trần thuật vs lời thoại cắt ngang
    2. Quét từ vựng / cấu trúc sáo rỗng mùi AI (LLM clichés từ novel-deai-humanizer)
    3. Kiểm tra khớp đoạn 1:1 với Raw (source.md) & kiểm tra khoảng cách dòng \\n\\n
    4. Kiểm tra xuất hiện tên nhân vật & thuật ngữ khóa cứng trong glossary_en.json
    """
    _, en_paras, _ = _mn_split_chapter_md(en_text)
    _, raw_paras, _ = _mn_split_chapter_md(raw_text)

    # 1. Em-dash check
    narrative_em_dashes = []
    dialogue_em_dashes = []
    for idx, p in enumerate(en_paras, 1):
        if "—" in p:
            # Allowed if interrupting speech right before closing quote: —" or —”
            cleaned_interrupt = re.sub(r"—[\"”']", "", p)
            if "—" in cleaned_interrupt:
                narrative_em_dashes.append((idx, p))
            else:
                dialogue_em_dashes.append((idx, p))

    # 2. Banned AI Clichés from novel-deai-humanizer SKILL.md
    ai_cliches_patterns = [
        (r"\bnone other than\b", "none other than (cụm sáo rỗng LLM)"),
        (r"\bit couldn'?t be helped\b", "it couldn't be helped (dịch máy từ 没办法)"),
        (r"\ba flicker of\b", "a flicker of ... (khuôn mẫu cảm xúc AI)"),
        (r"\ba hint of\b", "a hint of ... (lặp cụm cảm xúc AI)"),
        (r"\ba trace of\b", "a trace of ... (lặp cụm cảm xúc AI)"),
        (r"\bunmistakable\b", "unmistakable (từ mùi AI)"),
        (r"\bpalpable\b", "palpable (từ mùi AI: tension was palpable)"),
        (r"\bsent shivers down\b", "sent shivers down [one's] spine (cliché)"),
        (r"\blet out a sigh\b", "let out a sigh -> nên gọn thành sighed"),
        (r"\btestament to\b", "testament to (văn phong AI)"),
        (r"\btapestry\b", "tapestry (từ vựng đặc trưng GPT/LLM)"),
        (r"\bdelve\b", "delve (từ vựng đặc trưng LLM)"),
    ]
    cliche_hits = []
    for idx, p in enumerate(en_paras, 1):
        for pat, desc in ai_cliches_patterns:
            if re.search(pat, p, flags=re.IGNORECASE):
                cliche_hits.append({"para": idx, "rule": desc, "snippet": p[:180] + ("..." if len(p) > 180 else "")})

    # 3. Glossary check against raw_text
    missing_chars = []
    matched_chars = []
    if raw_text:
        for c in gl_data.get("characters", []):
            cn = (c.get("cn") or "").strip()
            en_name = (c.get("en") or "").strip()
            alias_en = (c.get("alias_en") or "").strip()
            if cn and cn in raw_text and en_name:
                possible_en = [x.strip() for x in ([en_name] + alias_en.split("/")) if x.strip()]
                if any(pe.lower() in en_text.lower() for pe in possible_en):
                    matched_chars.append(f"{cn} → {en_name}")
                else:
                    missing_chars.append({"cn": cn, "expected_en": en_name, "role": c.get("role", "")})

    missing_terms = []
    matched_terms = []
    if raw_text:
        for cn_t, en_t in gl_data.get("terms", {}).items():
            if cn_t and cn_t in raw_text and en_t:
                variants = [v.strip() for v in str(en_t).split("/") if v.strip()]
                if any(v.lower() in en_text.lower() for v in variants):
                    matched_terms.append(f"{cn_t} → {en_t}")
                else:
                    missing_terms.append({"cn": cn_t, "expected_en": en_t})

    return {
        "n_en_paras": len(en_paras),
        "n_raw_paras": len(raw_paras),
        "para_aligned": (len(en_paras) == len(raw_paras)) if raw_paras else True,
        "narrative_em_dashes": narrative_em_dashes,
        "dialogue_em_dashes": dialogue_em_dashes,
        "cliche_hits": cliche_hits,
        "missing_chars": missing_chars,
        "matched_chars": matched_chars,
        "missing_terms": missing_terms,
        "matched_terms": matched_terms,
    }


def _mn_render_reader_paragraphs(
    en_paras: list[str],
    gl_data: dict,
    hl_glossary: bool = False,
    hl_deai: bool = False,
) -> str:
    """Render escaped HTML paragraphs with optional Glossary & De-AI inline highlights."""
    term_map: dict[str, str] = {}
    if hl_glossary and gl_data:
        for c in gl_data.get("characters", []):
            cn = (c.get("cn") or "").strip()
            role = (c.get("role") or "").strip()
            tip = f"{cn} ({role})" if (cn and role) else (cn or role or "Nhân vật")
            for raw_n in [c.get("en", "")] + str(c.get("alias_en", "")).split("/"):
                n = raw_n.strip()
                if len(n) >= 2 and n.lower() not in term_map:
                    term_map[n] = tip
        for cn_t, en_t in (gl_data.get("terms") or {}).items():
            for raw_t in str(en_t).split("/"):
                t = raw_t.strip()
                if len(t) >= 3 and t.lower() not in term_map:
                    term_map[t] = str(cn_t or "Glossary")

    gl_pattern = None
    if term_map:
        sorted_terms = sorted(term_map.keys(), key=len, reverse=True)
        gl_pattern = re.compile(
            r"(?<![A-Za-z0-9_])(" + "|".join(re.escape(x) for x in sorted_terms) + r")(?![A-Za-z0-9_])",
            flags=re.IGNORECASE,
        )
        lower_tip = {k.lower(): v for k, v in term_map.items()}
    else:
        lower_tip = {}

    deai_pattern = None
    if hl_deai:
        deai_pattern = re.compile(
            r"(—(?![\"”'])|\b(?:none other than|it couldn'?t be helped|a flicker of|a hint of|a trace of|unmistakable|palpable|sent shivers down|let out a sigh|testament to|tapestry|delve)\b)",
            flags=re.IGNORECASE,
        )

    rendered = []
    for p in en_paras:
        safe = html_lib.escape(p)
        if gl_pattern is not None:
            def _rep_gl(m):
                txt = m.group(1)
                tip = html_lib.escape(lower_tip.get(txt.lower(), "Glossary"), quote=True)
                return f'<span class="mn-gl-term" title="{tip}">{txt}</span>'
            safe = gl_pattern.sub(_rep_gl, safe)
        if deai_pattern is not None:
            def _rep_deai(m):
                txt = m.group(1)
                return f'<span class="mn-deai-flag" title="Cảnh báo De-AI: cân nhắc gọt tự nhiên hơn">{txt}</span>'
            if "<span" in safe:
                parts = re.split(r"(<[^>]+>)", safe)
                safe = "".join(
                    part if part.startswith("<") else deai_pattern.sub(_rep_deai, part)
                    for part in parts
                )
            else:
                safe = deai_pattern.sub(_rep_deai, safe)
        rendered.append(f"<p>{safe}</p>")
    return "".join(rendered)


def _mn_render_side_by_side(left_paras: list[str], right_paras: list[str], left_label: str, right_label: str, height: int = 560):
    max_len = max(len(left_paras), len(right_paras))
    if max_len == 0:
        st.info("Chưa có dữ liệu để đối chiếu.")
        return

    rows = []
    for idx in range(max_len):
        lp = left_paras[idx] if idx < len(left_paras) else None
        rp = right_paras[idx] if idx < len(right_paras) else None
        n = idx + 1
        l_cell = f"<span class='sbs-num'>[{n}]</span> {html_lib.escape(lp)}" if lp is not None else "<span class='sbs-empty'>(Không có đoạn tương ứng)</span>"
        r_cell = f"<span class='sbs-num'>[{n}]</span> {html_lib.escape(rp)}" if rp is not None else "<span class='sbs-empty'>(Thiếu đoạn dịch tương ứng)</span>"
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


def render_monetize_novel_hub():
    """Main renderer for Tab 💰 Monetize Novel — Warm Editorial Studio."""
    try:
        from ui_theme import render_editorial_page_header, render_kpi_strip, render_section_header
    except ImportError:
        try:
            from scripts.ui_theme import render_editorial_page_header, render_kpi_strip, render_section_header
        except ImportError:
            def render_editorial_page_header(title, subtitle="", **kwargs):
                st.markdown(f"## {title}")
                if subtitle:
                    st.caption(subtitle)
            def render_kpi_strip(items):
                cols = st.columns(len(items))
                for c, it in zip(cols, items):
                    c.metric(it.get("label", ""), it.get("value", ""))
            def render_section_header(title, subtitle="", **kwargs):
                st.markdown(f"### {title}")
                if subtitle:
                    st.caption(subtitle)

    MN_VIEWS = [
        "📁 Projects",
        "📥 Import & Prompt Dịch",
        "🌐 Đọc & Biên Tập Chương",
        "🧠 Memory & Glossary",
        "📊 Publish Tracker",
    ]
    active_view = st.session_state.get("mn_active_view", MN_VIEWS[0])
    if active_view not in MN_VIEWS:
        active_view = MN_VIEWS[0]
        st.session_state["mn_active_view"] = active_view

    is_focus_reader = bool(
        active_view == "🌐 Đọc & Biên Tập Chương"
        and st.session_state.get("mn_reader_focus_mode", False)
    )

    if st.session_state.pop("mn_scroll_to_top", False):
        import streamlit.components.v1 as _mn_components
        _mn_scroll_ts = int(time.time() * 1000)
        _mn_components.html(
            f"""<script>
            (function() {{
                const _ts = {_mn_scroll_ts};
                try {{
                    const doc = window.parent.document;
                    const targets = [
                        window.parent,
                        doc.documentElement,
                        doc.body,
                        doc.querySelector('[data-testid="stMain"]'),
                        doc.querySelector('section.main'),
                        doc.querySelector('.main'),
                        doc.querySelector('[data-testid="stAppViewContainer"]')
                    ];
                    const doScroll = () => {{
                        targets.forEach(el => {{
                            if (!el) return;
                            try {{
                                if (typeof el.scrollTo === 'function') el.scrollTo({{ top: 0, behavior: 'instant' }});
                                if ('scrollTop' in el) el.scrollTop = 0;
                            }} catch(e) {{}}
                        }});
                    }};
                    doScroll();
                    setTimeout(doScroll, 60);
                    setTimeout(doScroll, 180);
                }} catch(e) {{}}
            }})();
            </script>""",
            height=0,
        )

    if is_focus_reader:
        f_proj = st.session_state.get("mn_project", "")
        f_cfg = mn_load_config(f_proj) if f_proj else {}
        f_title = html_lib.escape(f_cfg.get("title", f_proj or "Chưa chọn truyện"))
        fc1, fc2, fc3 = st.columns([1.25, 3.3, 1.45], vertical_alignment="center")
        with fc1:
            if st.button("← Về Kệ Sách", key="mn_focus_back_shelf", use_container_width=True):
                st.session_state["mn_reader_focus_mode"] = False
                st.session_state["mn_active_view"] = MN_VIEWS[0]
                st.session_state["mn_scroll_to_top"] = True
                st.rerun()
        with fc2:
            st.markdown(
                f"<div style='text-align:center;font-family:\"Merriweather\",Georgia,serif;font-weight:700;font-size:1.05rem;color:#2D2A26;'>"
                f"📖 {f_title}</div>",
                unsafe_allow_html=True,
            )
        with fc3:
            if st.button("⚙️ Hiện Menu Tab", key="mn_focus_show_tabs", use_container_width=True):
                st.session_state["mn_reader_focus_mode"] = False
                st.rerun()
    else:
        render_editorial_page_header(
            "💰 Monetize Novel",
            "Quản lý dự án dịch & xuất bản kiếm tiền (Foxaholic · Novel Updates · Ko-fi · TruyenHD) — Khử mùi AI · Khóa Glossary 100% · Zero API Key.",
            badge="● Monetize Studio",
            badge_tone="teal",
        )
        nav_cols = st.columns(len(MN_VIEWS))
        for idx_v, v_name in enumerate(MN_VIEWS):
            with nav_cols[idx_v]:
                is_cur_v = (active_view == v_name)
                if st.button(
                    v_name,
                    key=f"mn_top_nav_{idx_v}",
                    type="primary" if is_cur_v else "secondary",
                    use_container_width=True,
                ):
                    st.session_state["mn_active_view"] = v_name
                    st.session_state["mn_reader_focus_mode"] = False
                    st.rerun()

    all_projects_active = mn_list_projects(include_dropped=True, include_completed=True)

    # ===================== SUB-TAB 0: PROJECTS (MONETIZE LIBRARY HUB) =====================
    if active_view == MN_VIEWS[0]:
        render_section_header(
            "📚 Thư Viện Tiểu Thuyết Kiếm Tiền (Monetize Library Hub)",
            "Quản lý toàn bộ dự án kiếm tiền trong monetize_projects/, lọc theo sàn đăng, tác giả, theo dõi tiến độ Coin & mở nhanh studio",
        )

        all_summaries = mn_get_all_projects_summary(include_archived=True)
        active_summaries = [p for p in all_summaries if not p["is_dropped"] and not p["is_completed"]]
        completed_summaries = [p for p in all_summaries if p["is_completed"]]
        dropped_summaries = [p for p in all_summaries if p["is_dropped"]]

        cur_lib_tab = st.session_state.get("mn_lib_tab_mode", "active")
        if cur_lib_tab not in ("active", "completed", "dropped"):
            cur_lib_tab = "active"

        target_list_for_authors = (
            completed_summaries if cur_lib_tab == "completed"
            else (dropped_summaries if cur_lib_tab == "dropped" else active_summaries)
        )
        unique_authors = mn_get_unique_authors(target_list_for_authors)

        total_active_cnt = len(active_summaries)
        total_completed_cnt = len(completed_summaries)
        total_dropped_cnt = len(dropped_summaries)
        total_chapters_cnt = sum(p["n_chapters"] for p in active_summaries)
        total_trans_cnt = sum(p["n_translated"] for p in active_summaries)

        # --- TOP KPI STRIP (Warm Editorial Studio) ---
        pct_str = f"{int(total_trans_cnt / total_chapters_cnt * 100)}%" if total_chapters_cnt > 0 else "0%"
        curr_act = st.session_state.get("mn_project")
        curr_title = next((p["title"] for p in all_summaries if p["slug"] == curr_act), "Chưa chọn")
        render_kpi_strip([
            {"icon": "📚", "label": "Đang Theo Dõi", "value": f"{total_active_cnt}", "pill": f"{total_completed_cnt} hoàn thành · {total_dropped_cnt} drop", "tone": "teal"},
            {"icon": "✍️", "label": "Chương Đã Dịch", "value": f"{total_trans_cnt} / {total_chapters_cnt}", "pill": f"{pct_str} hoàn tất", "tone": "green"},
            {"icon": "📖", "label": "Dự Án Đang Mở", "value": curr_title[:20] + ("..." if len(curr_title) > 20 else ""), "pill": "Monetize Workspace", "tone": "amber"},
        ])

        # --- CONTINUE READING QUICK BAR (1-CLICK INTO FOCUS READER) ---
        readable_projs = [p for p in all_summaries if p["n_translated"] > 0]
        if readable_projs:
            cont_p = next((p for p in readable_projs if p["slug"] == curr_act), readable_projs[0])
            cont_chs = mn_list_en_chapters(cont_p["slug"])
            cont_ch = st.session_state.get(f"mn_active_ch_{cont_p['slug']}")
            if cont_ch not in cont_chs and cont_chs:
                cont_ch = cont_chs[0]
            cr1, cr2 = st.columns([3.8, 1.2], vertical_alignment="center")
            with cr1:
                st.markdown(
                    f"<div style='background:#FCFBF7;border:1px solid rgba(13,148,136,0.28);border-left:4px solid #0D9488;"
                    f"border-radius:10px;padding:0.6rem 0.95rem;font-size:0.86rem;color:#2D2A26;'>"
                    f"📖 <strong>Đọc tiếp nhanh:</strong> {html_lib.escape(cont_p['title'])} "
                    f"<span style='color:#6E675F;'>· {html_lib.escape(cont_ch or '')} ({cont_p['n_translated']} chương EN)</span>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
            with cr2:
                if st.button("📖 Đọc tiếp →", key="mn_btn_continue_read", type="primary", use_container_width=True):
                    st.session_state["mn_project"] = cont_p["slug"]
                    st.session_state["mn_active_view"] = MN_VIEWS[2]
                    st.session_state["mn_reader_focus_mode"] = True
                    st.session_state["mn_scroll_to_top"] = True
                    st.rerun()

        # --- EXPANDER TẠO PROJECT MONETIZE MỚI ---
        with st.expander("➕ Tạo Project Monetize Mới (Liên kết từ Kho Raw hoặc Tạo Mới)", expanded=False):
            existing_novel_slugs = []
            if os.path.exists(NOVEL_PROJECTS_DIR):
                existing_novel_slugs = sorted([
                    d for d in os.listdir(NOVEL_PROJECTS_DIR)
                    if os.path.isdir(os.path.join(NOVEL_PROJECTS_DIR, d)) and not os.path.exists(os.path.join(MONETIZE_PROJECTS_DIR, d))
                ])
            link_opts = ["(Tạo thủ công mới hoàn toàn)"] + existing_novel_slugs
            linked_raw_slug = st.selectbox(
                "🔗 Chọn nhanh từ kho `novel_projects/` (tự động điền Tác giả, Tên gốc, Số chương, Ảnh bìa):",
                link_opts,
                key="mn_create_from_raw_sel",
            )
            prefill_cfg = {}
            prefill_raw_chs = 0
            if linked_raw_slug != "(Tạo thủ công mới hoàn toàn)":
                prefill_cfg = mn_load_json(os.path.join(NOVEL_PROJECTS_DIR, linked_raw_slug, "config.json"), {})
                prefill_raw_chs = len(mn_list_raw_chapters(linked_raw_slug))

            with st.form("mn_create_form_modern"):
                col_cf1, col_cf2 = st.columns([2, 1])
                with col_cf1:
                    mn_en_title = st.text_input("Tên phát hành (English Title / Tựa xuất bản) *", placeholder="VD: Fu Tan Black Fortress [Apocalypse]")
                    mn_vi_title = st.text_input("Tên Tiếng Việt (để tra cứu nhanh):", value=prefill_cfg.get("title", ""), placeholder="VD: Lâu Đài Đen Phục Đàm [Mạt Thế]")
                    mn_cn_title = st.text_input("Tên nguyên tác (Chinese / Korean Title):", value=prefill_cfg.get("chinese_title") or prefill_cfg.get("korean_title") or "")
                    mn_author = st.text_input("Tác giả (Pinyin / Gốc) *", value=prefill_cfg.get("author", ""), placeholder="VD: Bi Xiu Ke Mu (必修科目)")
                with col_cf2:
                    _langs_s = ["Chinese", "Korean", "Japanese", "Other"]
                    s_default = _langs_s.index(prefill_cfg["source_lang"]) if prefill_cfg.get("source_lang") in _langs_s else 0
                    mn_src_lang = st.selectbox("Ngôn ngữ gốc", _langs_s, index=s_default)
                    mn_tgt_lang = st.selectbox("Ngôn ngữ xuất bản", ["English", "Vietnamese"], index=0)
                    mn_platform = st.selectbox(
                        "Sàn mục tiêu",
                        [
                            "foxaholic.com + Ko-fi",
                            "18.foxaholic.com + Ko-fi",
                            "TruyenHD (VIP Coin)",
                            "Foxaholic + TruyenHD + Ko-fi",
                            "Khác",
                        ],
                    )
                    mn_total_ch = st.number_input("Tổng số chương gốc", min_value=0, max_value=5000, value=int(prefill_cfg.get("chapters_count") or prefill_raw_chs or 0))

                col_nu1, col_nu2 = st.columns(2)
                with col_nu1:
                    mn_nu_status = st.text_input("Trạng thái Novel Updates:", value="✅ Chưa có bản EN (Độc quyền 100%)")
                with col_nu2:
                    mn_coin_plan = st.text_input("Kế hoạch Free & Coin VIP:", value="Free 10c đầu -> Giữ 30–40c Coin VIP, mở 3c/tuần")

                mn_tags_str = st.text_input("Genre / Tags (cách nhau bởi dấu phẩy):", value="Danmei, Yaoi, Romance, 1v1")
                mn_desc = st.text_area(
                    "English Synopsis / Văn án xuất bản (đã khử mùi AI):",
                    value=prefill_cfg.get("description", ""),
                    height=110,
                )

                submitted_mn = st.form_submit_button("🚀 Khởi Tạo Dự Án Monetize Ngay", type="primary", use_container_width=True)
                if submitted_mn:
                    if not mn_en_title.strip():
                        st.error("❌ Tên phát hành (English Title) không được để trống!")
                    else:
                        slug_new = linked_raw_slug if linked_raw_slug != "(Tạo thủ công mới hoàn toàn)" else mn_slugify(mn_vi_title or mn_en_title)
                        if os.path.exists(mn_project_dir(slug_new)):
                            slug_new = f"{slug_new}-{int(time.time()) % 10000}"
                        tags_clean = [t.strip() for t in mn_tags_str.split(",") if t.strip()]
                        cfg_new = {
                            "title": mn_en_title.strip(),
                            "vi_title": mn_vi_title.strip(),
                            "chinese_title": mn_cn_title.strip(),
                            "author": mn_author.strip() or "Unknown Author",
                            "slug": slug_new,
                            "source_lang": mn_src_lang,
                            "target_lang": mn_tgt_lang,
                            "target_platform": mn_platform,
                            "nu_status": mn_nu_status.strip(),
                            "total_chapters": int(mn_total_ch),
                            "free_chapters_plan": mn_coin_plan.strip(),
                            "revenue_notes": "🆕 Đã khởi tạo khung dự án trên Monetize Hub.",
                            "tags": tags_clean,
                            "description": mn_desc.strip(),
                            "style_guide": "English literary prose. Zero narrative em-dashes (—). 1:1 paragraph alignment with double newline (\\n\\n). Strictly follow glossary_en.json.",
                            "cover_url": prefill_cfg.get("cover_url", ""),
                            "raw_links": prefill_cfg.get("raw_links", {}),
                            "created_at": _now_gmt7().isoformat(),
                            "is_completed": False,
                            "is_dropped": False,
                        }
                        p_new_dir = mn_project_dir(slug_new)
                        os.makedirs(os.path.join(p_new_dir, "chapters_en"), exist_ok=True)
                        mn_save_config(slug_new, cfg_new)
                        mn_save_text(os.path.join(p_new_dir, "meta_en.md"), mn_generate_meta_md_from_config(cfg_new))
                        mn_save_glossary(slug_new, {
                            "english_title": cfg_new["title"],
                            "chinese_title": cfg_new["chinese_title"],
                            "author": cfg_new["author"],
                            "characters": [],
                            "terms": {},
                        })
                        mn_sync_publish_tracker_md()
                        st.session_state["mn_project"] = slug_new
                        st.success(f"🎉 Đã khởi tạo thành công dự án kiếm tiền **{mn_en_title}** (`{slug_new}`)!")
                        st.rerun()

        st.markdown("<hr style='margin:0.8rem 0;border-color:#E5E7EB;'/>", unsafe_allow_html=True)

        # --- TAB CHỌN: ĐANG THEO DÕI VS ĐÃ HOÀN THÀNH VS DROP LIST ---
        col_t_act, col_t_done, col_t_drop = st.columns(3)
        with col_t_act:
            if st.button(
                f"📚 Đang Theo Dõi ({total_active_cnt})",
                key="mn_btn_mode_active",
                type="primary" if cur_lib_tab == "active" else "secondary",
                use_container_width=True,
            ):
                st.session_state["mn_lib_tab_mode"] = "active"
                st.rerun()
        with col_t_done:
            if st.button(
                f"✅ Đã Hoàn Thành ({total_completed_cnt})",
                key="mn_btn_mode_completed",
                type="primary" if cur_lib_tab == "completed" else "secondary",
                use_container_width=True,
            ):
                st.session_state["mn_lib_tab_mode"] = "completed"
                st.rerun()
        with col_t_drop:
            if st.button(
                f"📦 Drop List ({total_dropped_cnt})",
                key="mn_btn_mode_dropped",
                type="primary" if cur_lib_tab == "dropped" else "secondary",
                use_container_width=True,
            ):
                st.session_state["mn_lib_tab_mode"] = "dropped"
                st.rerun()

        if cur_lib_tab == "completed":
            st.info("✅ **Danh Sách Đã Hoàn Thành:** Những bộ truyện đã hoàn tất dịch và xuất bản. Toàn bộ file trong `monetize_projects/` vẫn được lưu giữ an toàn 100%.")
        elif cur_lib_tab == "dropped":
            st.info("📦 **Drop List:** Danh sách các bộ truyện tạm ngừng khai thác. Toàn bộ file trong `monetize_projects/` vẫn được giữ nguyên 100%, có thể bấm **🔄 Khôi phục** bất kỳ lúc nào.")

        # --- SEARCH & FILTER TOOLBAR (IDENTICAL TO NOVEL PROJECT) ---
        st.markdown("#### 🔍 Bộ Lọc & Tìm Kiếm Dự Án")
        search_query = st.text_input(
            "Tìm kiếm theo tên truyện (EN / VI / Trung), tác giả, sàn hoặc tag:",
            value=st.session_state.get("mn_lib_search", ""),
            placeholder="Nhập tên truyện, tác giả (VD: Fu Tan, Alpha, Foxaholic, Apocalypse, ABO...)",
            key="mn_lib_search_input",
        )

        cur_tab_items = (
            completed_summaries if cur_lib_tab == "completed"
            else (dropped_summaries if cur_lib_tab == "dropped" else active_summaries)
        )
        cnt_all = len(cur_tab_items)
        cnt_fox_sfw = sum(1 for p in cur_tab_items if "foxaholic" in p["target_platform"].lower() and "18." not in p["target_platform"].lower())
        cnt_fox_18 = sum(1 for p in cur_tab_items if "18.foxaholic" in p["target_platform"].lower())
        cnt_cn = sum(1 for p in cur_tab_items if "chinese" in p["source_lang"].lower() or bool(p.get("chinese_title")))
        cnt_kr = sum(1 for p in cur_tab_items if "korean" in p["source_lang"].lower() or bool(p.get("korean_title")))

        pill_keys = ["all", "fox_main", "fox_18", "chinese", "korean"]
        pill_labels = {
            "all": f"🌐 Tất cả ({cnt_all})",
            "fox_main": f"🦊 foxaholic.com ({cnt_fox_sfw})",
            "fox_18": f"🔞 18.foxaholic ({cnt_fox_18})",
            "chinese": f"🇨🇳 Truyện Trung ({cnt_cn})",
            "korean": f"🇰🇷 Truyện Hàn ({cnt_kr})",
        }
        cur_pill = st.session_state.get("mn_filter_pill", "all")
        if cur_pill not in pill_keys:
            cur_pill = "all"

        st.markdown("**Sàn xuất bản & Ngôn ngữ nguồn:**")
        sel_pill = st.pills(
            "Lọc nhanh:",
            options=pill_keys,
            format_func=lambda x: pill_labels.get(x, x),
            selection_mode="single",
            default=cur_pill,
            key="mn_filter_pills_widget",
            label_visibility="collapsed",
        )
        if not sel_pill:
            sel_pill = "all"
        st.session_state["mn_filter_pill"] = sel_pill

        col_flt1, col_flt2 = st.columns([3, 2])
        author_options = ["Tất cả tác giả"] + [f"{a} ({cnt})" for a, cnt in unique_authors]
        cur_author_filter = st.session_state.get("mn_filter_author", "Tất cả tác giả")
        if cur_author_filter not in author_options:
            cur_author_filter = "Tất cả tác giả"

        with col_flt1:
            sel_author = st.selectbox(
                "✍️ Lọc theo Tác giả:",
                author_options,
                index=author_options.index(cur_author_filter),
                key="mn_filter_author_widget",
            )
            st.session_state["mn_filter_author"] = sel_author

        with col_flt2:
            nu_filter_opts = ["Tất cả trạng thái NU", "✅ Độc quyền (Chưa có bản EN)", "⚠️ Đã có bản EN"]
            sel_nu_dropdown = st.selectbox("🔎 Trạng thái Novel Updates:", nu_filter_opts, key="mn_filter_nu_detail")

        has_active_filters = (
            bool(search_query.strip())
            or sel_author != "Tất cả tác giả"
            or sel_pill != "all"
            or sel_nu_dropdown != "Tất cả trạng thái NU"
        )
        if has_active_filters:
            if st.button("🧹 Xóa tất cả bộ lọc (Hiện toàn bộ truyện)", key="mn_reset_filters_btn"):
                st.session_state["mn_lib_search"] = ""
                st.session_state["mn_filter_author"] = "Tất cả tác giả"
                st.session_state["mn_filter_pill"] = "all"
                st.session_state["mn_filter_nu_detail"] = "Tất cả trạng thái NU"
                st.rerun()

        # --- FILTERING ---
        filtered = list(cur_tab_items)
        if search_query.strip():
            q_low = search_query.strip().lower()
            filtered = [
                p for p in filtered
                if q_low in p["title"].lower()
                or q_low in p.get("vi_title", "").lower()
                or q_low in p.get("chinese_title", "").lower()
                or q_low in p["author"].lower()
                or q_low in p["slug"].lower()
                or q_low in p["target_platform"].lower()
                or q_low in p["description"].lower()
                or any(q_low in str(t).lower() for t in p.get("tags", []))
            ]

        if sel_author != "Tất cả tác giả":
            target_author_name = sel_author.rsplit(" (", 1)[0].strip().lower()
            filtered = [p for p in filtered if p["author"].strip().lower() == target_author_name]

        if sel_pill == "fox_main":
            filtered = [p for p in filtered if "foxaholic" in p["target_platform"].lower() and "18." not in p["target_platform"].lower()]
        elif sel_pill == "fox_18":
            filtered = [p for p in filtered if "18.foxaholic" in p["target_platform"].lower()]
        elif sel_pill == "chinese":
            filtered = [p for p in filtered if "chinese" in p["source_lang"].lower() or bool(p.get("chinese_title"))]
        elif sel_pill == "korean":
            filtered = [p for p in filtered if "korean" in p["source_lang"].lower() or bool(p.get("korean_title"))]

        if sel_nu_dropdown == "✅ Độc quyền (Chưa có bản EN)":
            filtered = [p for p in filtered if "chưa có" in p.get("nu_status", "").lower() or "độc quyền" in p.get("nu_status", "").lower()]
        elif sel_nu_dropdown == "⚠️ Đã có bản EN":
            filtered = [p for p in filtered if "đã có" in p.get("nu_status", "").lower()]

        filtered.sort(key=lambda x: x.get("created_at", ""), reverse=True)

        col_res_cnt, col_view_sw = st.columns([3, 1])
        with col_res_cnt:
            st.caption(f"Hiển thị **{len(filtered)}** / {len(cur_tab_items)} dự án tiểu thuyết kiếm tiền")
        with col_view_sw:
            view_mode = st.radio(
                "Chế độ xem:",
                ["🎴 Thẻ Kệ Sách", "📋 Bảng Danh Sách"],
                horizontal=True,
                label_visibility="collapsed",
                key="mn_view_mode_sw",
            )

        # --- RENDER PROJECTS ---
        if not filtered:
            st.info("🔍 Không tìm thấy dự án nào khớp điều kiện lọc.")
        elif view_mode == "📋 Bảng Danh Sách":
            table_rows = []
            for idx, p in enumerate(filtered, 1):
                is_active = st.session_state.get("mn_project") == p["slug"]
                p_status = "✅ Đã hoàn thành" if p["is_completed"] else ("📦 Đã Drop" if p["is_dropped"] else "🟢 Đang theo dõi")
                table_rows.append({
                    "STT": idx,
                    "Tên phát hành (EN)": ("👉 " if is_active else "") + p["title"],
                    "Tên VI / Gốc": p["vi_title"] or p["chinese_title"] or "-",
                    "Tác giả": p["author"],
                    "Sàn mục tiêu": p["target_platform"],
                    "Novel Updates": p["nu_status"] or "-",
                    "Chương đã dịch": f"{p['n_translated']} / {p['n_chapters']}",
                    "Tiến độ": f"{p['progress_pct']}%",
                    "Nhân vật": p["n_chars"],
                    "Thuật ngữ": p["n_terms"],
                    "Trạng thái": p_status,
                })
            st.dataframe(pd.DataFrame(table_rows), use_container_width=True, hide_index=True)

            col_ts1, col_ts_va, col_ts2 = st.columns([3, 1.3, 1.5])
            with col_ts1:
                sel_tb_proj = st.selectbox(
                    "Chọn dự án thao tác nhanh:",
                    [p["slug"] for p in filtered],
                    format_func=lambda s: next((p["title"] for p in filtered if p["slug"] == s), s),
                    key="mn_tb_quick_sel",
                )
            with col_ts_va:
                if st.button("📖 Đọc Văn Án", key="mn_btn_view_va_tb", use_container_width=True):
                    sel_obj = next((x for x in filtered if x["slug"] == sel_tb_proj), None)
                    if sel_obj:
                        mn_show_synopsis_dialog(sel_obj)
            with col_ts2:
                if st.button("📖 Đọc Ngay", key="mn_btn_read_tb", type="primary", use_container_width=True):
                    st.session_state["mn_project"] = sel_tb_proj
                    st.session_state["mn_active_view"] = MN_VIEWS[2]
                    st.session_state["mn_reader_focus_mode"] = True
                    st.session_state["mn_scroll_to_top"] = True
                    st.rerun()
        else:
            # 2-COLUMN MODERN SHELF CARDS (EXACT VISUAL MATCH WITH NOVEL PROJECT)
            for row_idx in range(0, len(filtered), 2):
                cols = st.columns(2)
                for col_idx in range(2):
                    item_idx = row_idx + col_idx
                    if item_idx >= len(filtered):
                        continue
                    p = filtered[item_idx]
                    with cols[col_idx]:
                        is_active = st.session_state.get("mn_project") == p["slug"]
                        card_border = "#0D9488" if is_active else "#E5E7EB"
                        card_bg = "rgba(13, 148, 136, 0.05)" if is_active else "#FFFFFF"

                        if cur_lib_tab == "completed":
                            badge_top = "<span style='background:#10B981;color:#ffffff;padding:2px 8px;border-radius:12px;font-size:0.75rem;font-weight:600;'>ĐÃ HOÀN THÀNH</span>"
                        elif cur_lib_tab == "dropped":
                            badge_top = "<span style='background:#64748B;color:#ffffff;padding:2px 8px;border-radius:12px;font-size:0.75rem;font-weight:600;'>ĐÃ DROP</span>"
                        else:
                            badge_top = "<span style='background:#0D9488;color:#ffffff;padding:2px 8px;border-radius:12px;font-size:0.75rem;font-weight:600;'>ĐANG CHỌN</span>" if is_active else ""

                        prog_pct = p["progress_pct"]
                        prog_bar_color = "#0D9488" if prog_pct >= 80 else ("#F59E0B" if prog_pct >= 25 else "#6B7280")
                        desc_snip = html_lib.escape((p["description"][:125] + "...") if len(p["description"]) > 125 else (p["description"] or "Chưa có văn án giới thiệu..."))

                        src_l = p["source_lang"].lower()
                        tgt_code = "EN" if "english" in p["target_lang"].lower() else "VI"
                        if "chinese" in src_l:
                            lang_badge = f"🇨🇳 CN → {tgt_code}"
                        elif "korean" in src_l:
                            lang_badge = f"🇰🇷 KR → {tgt_code}"
                        else:
                            lang_badge = f"{html_lib.escape(p['source_lang'])} → {tgt_code}"

                        plat_low = p["target_platform"].lower()
                        if "18.foxaholic" in plat_low:
                            plat_badge = "<span style='background:#FFE4E6;color:#BE123C;padding:2px 7px;border-radius:6px;font-size:0.73rem;font-weight:600;white-space:nowrap;'>🔞 Fox18</span>"
                        elif "foxaholic" in plat_low:
                            plat_badge = "<span style='background:#FEF3C7;color:#B45309;padding:2px 7px;border-radius:6px;font-size:0.73rem;font-weight:600;white-space:nowrap;'>🦊 Foxaholic</span>"
                        else:
                            plat_badge = f"<span style='background:#E0F2FE;color:#0369A1;padding:2px 7px;border-radius:6px;font-size:0.73rem;font-weight:600;white-space:nowrap;'>{html_lib.escape(p['target_platform'][:14])}</span>"

                        nu_badge = ""
                        if "độc quyền" in p.get("nu_status", "").lower() or "chưa có" in p.get("nu_status", "").lower():
                            nu_badge = "<span style='background:#DCFCE7;color:#15803D;padding:1px 7px;border-radius:6px;font-size:0.72rem;font-weight:600;'>✨ Độc quyền NU</span>"
                        elif "đã có" in p.get("nu_status", "").lower():
                            nu_badge = "<span style='background:#FEF9C3;color:#A16207;padding:1px 7px;border-radius:6px;font-size:0.72rem;font-weight:600;'>⚠️ Đã có trên sàn</span>"

                        if p.get("cover_html_src"):
                            cover_thumb_html = (
                                f"<div style='flex-shrink:0;width:72px;height:102px;border-radius:6px;overflow:hidden;box-shadow:0 2px 6px rgba(0,0,0,0.12);margin-right:12px;border:1px solid #E2E8F0;background:#F8FAFC;'>"
                                f"<img src='{p['cover_html_src']}' style='width:100%;height:100%;object-fit:cover;' />"
                                f"</div>"
                            )
                        else:
                            initials = "".join(w[0].upper() for w in p["title"].split()[:2] if w and w[0].isalnum()) or "EN"
                            cover_thumb_html = (
                                f"<div style='flex-shrink:0;width:72px;height:102px;border-radius:6px;overflow:hidden;box-shadow:0 2px 6px rgba(0,0,0,0.08);margin-right:12px;border:1px solid #CCFBF1;"
                                f"background:linear-gradient(145deg,#0D9488 0%,#115E59 100%);display:flex;flex-direction:column;align-items:center;justify-content:center;color:#ffffff;padding:4px;text-align:center;'>"
                                f"<span style='font-size:1.15rem;font-weight:800;letter-spacing:0.5px;'>{html_lib.escape(initials)}</span>"
                                f"<span style='font-size:0.62rem;opacity:0.85;margin-top:3px;'>MONETIZE</span>"
                                f"</div>"
                            )

                        sub_title_parts = [x for x in [p.get("vi_title"), p.get("chinese_title")] if x]
                        sub_title_html = (
                            f"<div style='font-size:0.79rem;color:#64748B;margin-bottom:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;'>"
                            f"{' · '.join(html_lib.escape(x) for x in sub_title_parts)}</div>"
                            if sub_title_parts else ""
                        )

                        coin_line_html = ""
                        if p.get("free_chapters_plan"):
                            coin_line_html = (
                                f"<div style='font-size:0.77rem;color:#0F766E;background:#F0FDFA;border:1px solid #CCFBF1;border-radius:5px;padding:3px 8px;margin-bottom:6px;'>"
                                f"💰 {html_lib.escape(p['free_chapters_plan'])}</div>"
                            )

                        drop_reason_html = ""
                        if cur_lib_tab == "dropped" and p.get("drop_reason"):
                            drop_reason_html = f"<div style='margin-bottom:6px;padding:5px 9px;background:#FFF1F2;color:#BE123C;border-radius:6px;font-size:0.79rem;border:1px solid #FECDD3;'>💭 <b>Lý do drop:</b> {html_lib.escape(p['drop_reason'])}</div>"

                        card_html = (
                            f"<div style='border:1px solid {card_border};border-radius:12px;padding:1.1rem 1.25rem;margin-bottom:0.8rem;background:{card_bg};box-shadow:0 1px 3px rgba(0,0,0,0.03);min-height:195px;display:flex;flex-direction:column;justify-content:space-between;'>"
                            f"<div>"
                            f"<div style='display:flex;align-items:flex-start;'>"
                            f"{cover_thumb_html}"
                            f"<div style='flex-grow:1;min-width:0;'>"
                            f"<div style='display:flex;justify-content:space-between;align-items:flex-start;gap:8px;margin-bottom:2px;'>"
                            f"<div style='font-size:1.04rem;font-weight:700;color:#1E293B;line-height:1.35;'>{html_lib.escape(p['title'])}</div>"
                            f"<div style='display:flex;align-items:center;gap:5px;flex-shrink:0;'>{badge_top}{plat_badge}<span style='background:#F1F5F9;color:#475569;padding:2px 7px;border-radius:6px;font-size:0.73rem;font-weight:600;white-space:nowrap;'>{lang_badge}</span></div>"
                            f"</div>"
                            f"{sub_title_html}"
                            f"<div style='font-size:0.82rem;color:#64748B;margin-bottom:5px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;'>"
                            f"<span>✍️ <b>Tác giả:</b> <span style='color:#0D9488;font-weight:600;'>{html_lib.escape(p['author'])}</span></span>"
                            f"{nu_badge}"
                            f"</div>"
                            f"{drop_reason_html}"
                            f"{coin_line_html}"
                            f"<div style='font-size:0.82rem;color:#475569;line-height:1.45;margin-bottom:6px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;'>{desc_snip}</div>"
                            f"</div>"
                            f"</div>"
                            f"</div>"
                            f"<div>"
                            f"<div style='display:flex;justify-content:space-between;font-size:0.78rem;color:#64748B;margin-bottom:4px;margin-top:6px;'>"
                            f"<span>Tiến độ dịch EN: <b>{p['n_translated']} / {p['n_chapters']}</b> chương &nbsp;·&nbsp; Raw kho: <b>{p['n_raw_local']}</b> &nbsp;·&nbsp; Glossary: <b>{p['n_chars']} NV / {p['n_terms']} từ</b></span>"
                            f"<span style='font-weight:700;color:{prog_bar_color};'>{prog_pct}%</span>"
                            f"</div>"
                            f"<div style='width:100%;background:#F1F5F9;border-radius:4px;height:4px;overflow:hidden;'>"
                            f"<div style='width:{prog_pct}%;background:{prog_bar_color};height:100%;border-radius:4px;'></div>"
                            f"</div>"
                            f"</div>"
                            f"</div>"
                        )
                        st.markdown(card_html, unsafe_allow_html=True)

                        # Card Action Buttons (1-Click Read + Studio Open + Synopsis + EPUB)
                        c_read, c_top1, c_top_va, c_top2 = st.columns([1.5, 1.5, 1.6, 2.0])
                        with c_read:
                            if p["n_translated"] > 0:
                                if st.button("📖 Đọc", key=f"mn_read_grid_{cur_lib_tab}_{p['slug']}", type="primary", use_container_width=True):
                                    st.session_state["mn_project"] = p["slug"]
                                    st.session_state["mn_active_view"] = MN_VIEWS[2]
                                    st.session_state["mn_reader_focus_mode"] = True
                                    st.session_state["mn_scroll_to_top"] = True
                                    st.rerun()
                            else:
                                st.button("📖 Đọc", key=f"mn_read_dis_{cur_lib_tab}_{p['slug']}", disabled=True, help="Chưa có chương EN để đọc", use_container_width=True)
                        with c_top1:
                            if cur_lib_tab in ("completed", "dropped"):
                                lbl_rest = "🔄 Đọc Lại" if cur_lib_tab == "completed" else "🔄 Khôi Phục"
                                if st.button(lbl_rest, key=f"mn_rest_grid_{p['slug']}", type="secondary", use_container_width=True):
                                    if cur_lib_tab == "completed":
                                        mn_set_project_completed(p["slug"], False)
                                    else:
                                        mn_set_project_dropped(p["slug"], False)
                                    st.rerun()
                            else:
                                if not is_active:
                                    if st.button("✅ Mở", key=f"mn_open_grid_{p['slug']}", type="secondary", use_container_width=True):
                                        st.session_state["mn_project"] = p["slug"]
                                        st.rerun()
                                else:
                                    st.button("🎯 Đang mở", key=f"mn_act_lbl_{p['slug']}", disabled=True, use_container_width=True)
                        with c_top_va:
                            if st.button("📖 Văn Án", key=f"mn_va_grid_{cur_lib_tab}_{p['slug']}", help="Xem toàn bộ English Synopsis, Tags NU & Kế hoạch Coin", use_container_width=True):
                                mn_show_synopsis_dialog(p)
                        with c_top2:
                            ep_state_key = f"mn_ep_bytes_{p['slug']}"
                            if p["n_translated"] <= 0:
                                st.button("📚 EPUB (Nội bộ)", key=f"mn_ep_dis_{cur_lib_tab}_{p['slug']}", disabled=True, help="Chưa có chương EN để đóng gói đọc thử nội bộ", use_container_width=True)
                            elif ep_state_key in st.session_state:
                                ep_b, ep_fn = st.session_state[ep_state_key]
                                st.download_button(
                                    "⬇️ Tải EPUB Nội Bộ",
                                    data=ep_b,
                                    file_name=ep_fn,
                                    mime="application/epub+zip",
                                    key=f"mn_dl_ep_{cur_lib_tab}_{p['slug']}",
                                    help="Chỉ dùng đọc thử cá nhân — TUYỆT ĐỐI KHÔNG bán file .epub rời trên Ko-fi!",
                                    use_container_width=True,
                                )
                            else:
                                if st.button("📚 EPUB (Nội bộ)", key=f"mn_gen_ep_{cur_lib_tab}_{p['slug']}", help="Đóng gói đọc thử cá nhân (Không bán rời trên Ko-fi)", use_container_width=True):
                                    res_ep = mn_export_local_epub_bytes(p["slug"])
                                    if res_ep:
                                        st.session_state[ep_state_key] = res_ep
                                        st.rerun()

                        if cur_lib_tab == "active":
                            c_sub1, c_sub2, c_sub3, c_sub4 = st.columns([2, 3, 2, 1])
                            with c_sub1:
                                if st.button("🔍 Tác giả", key=f"mn_auth_card_{p['slug']}", use_container_width=True):
                                    matching_opt = next((opt for opt in author_options if opt.startswith(p["author"])), None)
                                    if matching_opt:
                                        st.session_state["mn_filter_author"] = matching_opt
                                        st.rerun()
                            with c_sub2:
                                if st.button("✨ Hoàn Thành", key=f"mn_done_btn_{p['slug']}", use_container_width=True):
                                    mn_set_project_completed(p["slug"], True)
                                    st.rerun()
                            with c_sub3:
                                if st.button("📦 Drop", key=f"mn_drop_btn_{p['slug']}", use_container_width=True):
                                    mn_set_project_dropped(p["slug"], True)
                                    st.rerun()
                            with c_sub4:
                                if st.button("🗑️", key=f"mn_del_btn_{p['slug']}", help="Xóa dự án khỏi monetize_projects/ (không ảnh hưởng kho raw novel_projects/)", use_container_width=True):
                                    st.session_state[f"mn_del_confirm_{p['slug']}"] = True

                        if st.session_state.get(f"mn_del_confirm_{p['slug']}"):
                            st.warning(f"Xóa dự án kiếm tiền **{p['title']}** khỏi `monetize_projects/`? (Kho raw trong `novel_projects/` vẫn giữ nguyên 100%)")
                            cd1, cd2 = st.columns(2)
                            with cd1:
                                if st.button("✅ Xóa khỏi Monetize", key=f"mn_del_ok_{p['slug']}", type="primary", use_container_width=True):
                                    shutil.rmtree(mn_project_dir(p["slug"]), ignore_errors=True)
                                    if st.session_state.get("mn_project") == p["slug"]:
                                        del st.session_state["mn_project"]
                                    del st.session_state[f"mn_del_confirm_{p['slug']}"]
                                    mn_sync_publish_tracker_md()
                                    st.rerun()
                            with cd2:
                                if st.button("❌ Hủy", key=f"mn_del_canc_{p['slug']}", use_container_width=True):
                                    del st.session_state[f"mn_del_confirm_{p['slug']}"]
                                    st.rerun()

        # --- ACTIVE PROJECT BANNER & CONFIG EDITOR (IDENTICAL TO NOVEL PROJECT) ---
        if st.session_state.get("mn_project") in all_projects_active:
            ap = st.session_state["mn_project"]
            apcfg = mn_load_config(ap)
            st.success(f"🎯 Dự án Monetize đang chọn: **{apcfg.get('title', ap)}** ({apcfg.get('source_lang')} → {apcfg.get('target_lang')} · Sàn: **{apcfg.get('target_platform')}**)")

            raw_links_map = apcfg.get("raw_links", {})
            if raw_links_map and isinstance(raw_links_map, dict):
                links_md = [f"[{k.upper()}]({v})" for k, v in raw_links_map.items() if v and isinstance(v, str)]
                if links_md:
                    st.markdown(f"🔗 **Liên kết nguồn Raw:** {' &nbsp;•&nbsp; '.join(links_md)}")

            with st.expander(f"⚙️ Chỉnh Sửa Thông Tin, Văn Án & Kế Hoạch Coin: {apcfg.get('title', ap)}", expanded=False):
                with st.form(f"mn_edit_cfg_form_{ap}"):
                    c_e1, c_e2 = st.columns(2)
                    with c_e1:
                        ed_title = st.text_input("English Title / Tên phát hành:", value=apcfg.get("title", ap))
                        ed_vi = st.text_input("Tên Tiếng Việt:", value=apcfg.get("vi_title", ""))
                        ed_cn = st.text_input("Tên gốc (Chinese / Korean):", value=apcfg.get("chinese_title", ""))
                        ed_auth = st.text_input("Tác giả:", value=apcfg.get("author", ""))
                    with c_e2:
                        ed_plat = st.text_input("Sàn mục tiêu:", value=apcfg.get("target_platform", "foxaholic.com + Ko-fi"))
                        ed_nu = st.text_input("Trạng thái Novel Updates:", value=apcfg.get("nu_status", ""))
                        ed_tot = st.number_input("Tổng số chương gốc:", min_value=0, max_value=5000, value=int(apcfg.get("total_chapters") or 0))
                        ed_cover = st.text_input("Cover URL (tùy chọn):", value=apcfg.get("cover_url", ""))

                    ed_coin = st.text_input("Kế hoạch mở khóa Free & Coin VIP:", value=apcfg.get("free_chapters_plan", ""))
                    ed_rev = st.text_input("Ghi chú tiến độ / Doanh thu:", value=apcfg.get("revenue_notes", ""))
                    ed_tags = st.text_input("Tags NU (phân tách bằng dấu phẩy):", value=", ".join(apcfg.get("tags", [])))
                    ed_desc = st.text_area("English Synopsis (Văn án xuất bản):", value=apcfg.get("description", ""), height=140)
                    ed_sync_meta = st.checkbox("📄 Đồng bộ cập nhật sang file `meta_en.md` và `PUBLISH_TRACKER.md`", value=True)

                    if st.form_submit_button("💾 Lưu Cập Nhật Dự Án Monetize", type="primary", use_container_width=True):
                        apcfg["title"] = ed_title.strip() or ap
                        apcfg["vi_title"] = ed_vi.strip()
                        apcfg["chinese_title"] = ed_cn.strip()
                        apcfg["author"] = ed_auth.strip()
                        apcfg["target_platform"] = ed_plat.strip()
                        apcfg["nu_status"] = ed_nu.strip()
                        apcfg["total_chapters"] = int(ed_tot)
                        apcfg["cover_url"] = ed_cover.strip()
                        apcfg["free_chapters_plan"] = ed_coin.strip()
                        apcfg["revenue_notes"] = ed_rev.strip()
                        apcfg["tags"] = [t.strip() for t in ed_tags.split(",") if t.strip()]
                        apcfg["description"] = ed_desc.strip()
                        mn_save_config(ap, apcfg)
                        if ed_sync_meta:
                            mn_save_text(os.path.join(mn_project_dir(ap), "meta_en.md"), mn_generate_meta_md_from_config(apcfg))
                            mn_sync_publish_tracker_md()
                        st.success("✅ Đã cập nhật thông tin dự án thành công!")
                        st.rerun()

    def _mn_require_project() -> str | None:
        p = st.session_state.get("mn_project")
        if p not in all_projects_active:
            st.warning("⚠️ Chọn hoặc tạo một dự án ở tab **📁 Projects** trước.")
            return None
        return p

    # ===================== SUB-TAB 1: IMPORT & PROMPT DỊCH SUBAGENTS =====================
    if active_view == MN_VIEWS[1]:
        st.markdown("### 📥 Nạp Chương Dịch & Sinh Lệnh Subagents Chuẩn (Zero API Key)")
        mn_proj = _mn_require_project()
        if mn_proj:
            mn_cfg = mn_load_config(mn_proj)
            raw_chs = mn_list_raw_chapters(mn_proj)
            en_chs = mn_list_en_chapters(mn_proj)
            en_set = set(en_chs)

            c_i1, c_i2, c_i3 = st.columns(3)
            c_i1.metric("Kho Raw (`novel_projects/`)", f"{len(raw_chs)} chương")
            c_i2.metric("Đã dịch EN (`chapters_en/`)", f"{len(en_chs)} chương")
            pending_raw = [c for c in raw_chs if c not in en_set]
            c_i3.metric("Chờ dịch sang EN", f"{len(pending_raw)} chương")

            st.markdown("#### 🤖 1. Sinh Câu Lệnh Dây Chuyền 3 Bước Cho Antigravity IDE")
            st.caption("Theo đúng `monetize_projects/AGENTS.md`: Dịch in-context 1:1 ➔ Chạy `novel-deai-humanizer` ➔ Chạy `novel-consistency-guardian` ➔ Cập nhật `glossary_en.json` & `PUBLISH_TRACKER.md`.")

            col_p1, col_p2 = st.columns(2)
            default_start = pending_raw[0] if pending_raw else (raw_chs[0] if raw_chs else "ch_001")
            default_end = pending_raw[min(3, len(pending_raw) - 1)] if pending_raw else default_start
            with col_p1:
                ch_from = st.text_input("Từ chương:", value=default_start, key=f"mn_pr_from_{mn_proj}")
            with col_p2:
                ch_to = st.text_input("Đến chương:", value=default_end, key=f"mn_pr_to_{mn_proj}")

            range_label = ch_from.strip() if ch_from.strip() == ch_to.strip() else f"{ch_from.strip()} đến {ch_to.strip()}"
            pipeline_prompt = (
                f"Dịch {range_label} bộ {mn_proj} từ kho raw `novel_projects/{mn_proj}/chapters/` sang tiếng Anh chuẩn xuất bản vào `monetize_projects/{mn_proj}/chapters_en/` "
                f"(bảo toàn 1:1 số đoạn và khoảng cách `\\n\\n`, bám sát `glossary_en.json`).\n"
                f"Sau khi dịch xong, bắt buộc chạy lần lượt 2 subagent theo đúng thứ tự:\n"
                f"1. `novel-deai-humanizer` (gỡ sạch dấu gạch ngang dài `—` trần thuật và khử toàn bộ cụm từ mùi AI).\n"
                f"2. `novel-consistency-guardian` (kiểm tra khóa cứng tên nhân vật Pinyin, danh xưng, đại từ giới tính, bổ sung thực thể mới vào `glossary_en.json` và cập nhật `PUBLISH_TRACKER.md`)."
            )
            st.code(pipeline_prompt, language=None)

            st.divider()
            st.markdown("#### 📄 2. Dán Hoặc Upload Bản Dịch Chương Thủ Công Vào `chapters_en/`")
            next_idx = len(en_chs) + 1
            sug_id = pending_raw[0] if pending_raw else f"ch_{next_idx:03d}"

            col_up1, col_up2 = st.columns([1, 2])
            with col_up1:
                new_ch_id = st.text_input("Mã chương (Chapter ID):", value=sug_id, help="VD: ch_001, ch_022", key=f"mn_imp_id_{mn_proj}")
            with col_up2:
                new_ch_heading = st.text_input("Tiêu đề chương (Dòng H1 đầu file):", value=f"# Chapter {re.sub(r'[^0-9]', '', sug_id) or next_idx}: ", key=f"mn_imp_h1_{mn_proj}")

            new_ch_body = st.text_area(
                "Nội dung chương tiếng Anh (mỗi đoạn cách nhau 1 dòng trống `\\n\\n`):",
                height=240,
                placeholder="Paste English chapter paragraphs here...",
                key=f"mn_imp_body_{mn_proj}",
            )
            if st.button("💾 Lưu Chương Vào `chapters_en/`", type="primary", key=f"mn_btn_save_imp_{mn_proj}", use_container_width=True):
                cid = new_ch_id.strip().replace(".md", "")
                if not cid or not new_ch_body.strip():
                    st.error("❌ Vui lòng nhập Mã chương và Nội dung chương!")
                else:
                    body_clean = new_ch_body.strip()
                    if not body_clean.startswith("#") and new_ch_heading.strip():
                        h1 = new_ch_heading.strip()
                        if not h1.startswith("#"):
                            h1 = f"# {h1}"
                        full_md_out = f"{h1}\n\n{body_clean}\n"
                    else:
                        full_md_out = f"{body_clean}\n"
                    out_p = os.path.join(mn_project_dir(mn_proj), "chapters_en", f"{cid}.md")
                    mn_save_text(out_p, full_md_out)
                    mn_sync_publish_tracker_md()
                    st.success(f"✅ Đã lưu chương `{cid}.md` thành công!")
                    st.rerun()

            if raw_chs:
                with st.expander(f"📋 Trạng thái toàn bộ {len(raw_chs)} chương trong Kho Raw (`novel_projects/{mn_proj}`)", expanded=False):
                    status_rows = []
                    for rc in raw_chs:
                        has_raw = os.path.exists(os.path.join(mn_raw_project_dir(mn_proj), "chapters", rc, "source.md"))
                        has_vi = os.path.exists(os.path.join(mn_raw_project_dir(mn_proj), "chapters", rc, "translation.md"))
                        has_en = rc in en_set
                        status_rows.append({
                            "Chapter ID": rc,
                            "Raw Gốc (source.md)": "✅ Có" if has_raw else "❌",
                            "Bản Việt (translation.md)": "✅ Đã dịch VI" if has_vi else "⬜ Chưa",
                            "Bản Anh Kiếm Tiền (chapters_en/)": "💰 Đã sẵn sàng EN" if has_en else "⏳ Chờ dịch",
                        })
                    st.dataframe(pd.DataFrame(status_rows), use_container_width=True, hide_index=True)

    # ===================== SUB-TAB 2: ĐỌC & BIÊN TẬP CHƯƠNG (READER, 1:1 DIFF & LOCAL QC) =====================
    if active_view == MN_VIEWS[2]:
        st.markdown("### 🌐 Đọc, Đối Chiếu 1:1 & Kiểm Duyệt Chương Xuất Bản")
        mn_proj = _mn_require_project()
        if mn_proj:
            mn_cfg = mn_load_config(mn_proj)
            en_chs = mn_list_en_chapters(mn_proj)
            if not en_chs:
                st.info(f"Dự án **{mn_cfg.get('title', mn_proj)}** hiện chưa có chương nào trong `chapters_en/`. Hãy nạp hoặc dịch chương ở tab **📥 Import & Prompt Dịch**.")
            else:
                active_key = f"mn_active_ch_{mn_proj}"
                box_key = f"mn_sel_ch_box_{mn_proj}"
                pending_key = f"mn_pending_ch_{mn_proj}"

                pending_ch = st.session_state.pop(pending_key, None)
                if pending_ch in en_chs:
                    st.session_state[active_key] = pending_ch
                    st.session_state[box_key] = pending_ch
                elif box_key not in st.session_state or st.session_state[box_key] not in en_chs:
                    fallback_ch = st.session_state.get(active_key)
                    st.session_state[box_key] = fallback_ch if fallback_ch in en_chs else en_chs[0]

                cur_ch_idx = en_chs.index(st.session_state[box_key])

                def _mn_jump_to_ch(target_ch: str):
                    st.session_state[pending_key] = target_ch
                    st.session_state["mn_scroll_to_top"] = True
                    st.rerun()

                c_nav1, c_nav2, c_nav3 = st.columns([1.3, 3.4, 1.3], vertical_alignment="bottom")
                with c_nav1:
                    if st.button("⬅️ Trước", key=f"mn_prev_ch_{mn_proj}", disabled=(cur_ch_idx <= 0), use_container_width=True):
                        _mn_jump_to_ch(en_chs[cur_ch_idx - 1])
                with c_nav2:
                    sel_ch = st.selectbox(
                        f"Chọn chương ({len(en_chs)} chương đã có trong `chapters_en/`):",
                        en_chs,
                        key=box_key,
                    )
                    st.session_state[active_key] = sel_ch
                    cur_ch_idx = en_chs.index(sel_ch)
                with c_nav3:
                    if st.button("Sau ➡️", key=f"mn_next_ch_{mn_proj}", disabled=(cur_ch_idx >= len(en_chs) - 1), use_container_width=True):
                        _mn_jump_to_ch(en_chs[cur_ch_idx + 1])

                en_path = os.path.join(mn_project_dir(mn_proj), "chapters_en", f"{sel_ch}.md")
                raw_path = os.path.join(mn_raw_project_dir(mn_proj), "chapters", sel_ch, "source.md")
                vi_path = os.path.join(mn_raw_project_dir(mn_proj), "chapters", sel_ch, "translation.md")

                en_full = mn_load_text(en_path, "")
                raw_full = mn_load_text(raw_path, "")
                vi_full = mn_load_text(vi_path, "")

                ch_title, en_paras, en_clean_body = _mn_split_chapter_md(en_full, sel_ch)
                _, raw_paras, _ = _mn_split_chapter_md(raw_full, sel_ch)
                _, vi_paras, _ = _mn_split_chapter_md(vi_full, sel_ch)

                gl_curr = mn_load_glossary(mn_proj)
                audit = mn_run_local_deai_and_consistency_audit(en_full, raw_full, gl_curr)

                # Metrics bar for current chapter (Warm Editorial KPI strip — no truncation)
                word_cnt_top = len(en_clean_body.split())
                if raw_paras:
                    diff_n = abs(len(en_paras) - len(raw_paras))
                    align_val = "Khớp 100%" if diff_n == 0 else f"Lệch {diff_n} đoạn"
                    align_pill = f"{len(en_paras)} / {len(raw_paras)} đoạn"
                    align_tone = "green" if diff_n == 0 else "amber"
                else:
                    align_val = f"{len(en_paras)} đoạn"
                    align_pill = "Chưa có raw"
                    align_tone = "neutral"
                em_cnt = len(audit["narrative_em_dashes"])
                cliche_cnt = len(audit["cliche_hits"])
                render_kpi_strip([
                    {"icon": "📝", "label": "Số từ", "value": f"{word_cnt_top:,}", "pill": f"~{max(1, round(word_cnt_top / 220))} phút đọc", "tone": "teal"},
                    {"icon": "⚖️", "label": "Khớp đoạn 1:1", "value": align_val, "pill": align_pill, "tone": align_tone},
                    {"icon": "✒️", "label": "Dấu '—' trần thuật", "value": "Sạch (0)" if em_cnt == 0 else f"{em_cnt} đoạn", "pill": "De-AI Check", "tone": "green" if em_cnt == 0 else "amber"},
                    {"icon": "🛡️", "label": "Cụm sáo rỗng AI", "value": "Sạch (0)" if cliche_cnt == 0 else f"{cliche_cnt} vị trí", "pill": "Humanizer", "tone": "green" if cliche_cnt == 0 else "amber"},
                ])

                ch_modes = st.tabs([
                    "📖 Đọc Truyện",
                    "⚖️ Đối Chiếu Song Ngữ 1:1",
                    "✏️ Chỉnh Sửa Trực Tiếp",
                    "🛡️ Báo Cáo De-AI & Nhất Quán",
                ])

                with ch_modes[0]:
                    # --- Reader Controls Bar (2 crisp rows so labels never wrap or truncate) ---
                    rc1, rc2, rc3, rc4 = st.columns([1.3, 1.5, 1.1, 1.1], vertical_alignment="bottom")
                    with rc1:
                        paper_theme = st.selectbox(
                            "Nền giấy",
                            ["Warm Paper", "Sepia Cổ Điển", "Night Ink"],
                            key=f"mn_rdr_theme_{mn_proj}",
                        )
                    with rc2:
                        font_choice = st.selectbox(
                            "Font chữ",
                            ["Merriweather (Serif)", "Georgia (Serif)", "Inter (Sans)"],
                            key=f"mn_rdr_font_{mn_proj}",
                        )
                    with rc3:
                        font_px = st.select_slider(
                            "Cỡ chữ",
                            options=[15, 16, 17, 18, 19, 20, 22],
                            value=18,
                            key=f"mn_rdr_size_{mn_proj}",
                        )
                    with rc4:
                        col_width = st.selectbox(
                            "Khổ trang",
                            ["680px (Sách)", "820px (Vừa)", "100% (Rộng)"],
                            key=f"mn_rdr_width_{mn_proj}",
                        )

                    tg1, tg2, tg_toc, tg_copy, tg3 = st.columns([1.05, 1.05, 1.25, 1.30, 1.35], vertical_alignment="center")
                    with tg1:
                        hl_glossary = st.toggle("✨ Glossary", value=True, key=f"mn_rdr_hl_gl_{mn_proj}")
                    with tg2:
                        hl_deai = st.toggle("🛡️ Soi De-AI", value=False, key=f"mn_rdr_hl_deai_{mn_proj}")
                    with tg_toc:
                        @st.dialog("📑 Mục Lục Chương")
                        def _mn_open_toc_dialog():
                            toc_filter = st.text_input("Tìm chương:", placeholder="VD: 12 hoặc ch_012...", key=f"mn_toc_q_{mn_proj}")
                            filtered_chs = [
                                c for c in en_chs
                                if not toc_filter.strip() or toc_filter.strip().lower() in c.lower()
                            ]
                            st.caption(f"Hiển thị {len(filtered_chs)} / {len(en_chs)} chương trong `chapters_en/` — bấm để nhảy tới chương.")
                            with st.container(height=360):
                                toc_cols = st.columns(3)
                                for idx_c, ch_id in enumerate(filtered_chs):
                                    is_cur = (ch_id == sel_ch)
                                    btn_lbl = f"● {ch_id}" if is_cur else ch_id
                                    with toc_cols[idx_c % 3]:
                                        if st.button(
                                            btn_lbl,
                                            key=f"mn_toc_jump_{mn_proj}_{ch_id}",
                                            type="primary" if is_cur else "secondary",
                                            use_container_width=True,
                                        ):
                                            _mn_jump_to_ch(ch_id)

                        if st.button("📑 Mục Lục", key=f"mn_btn_open_toc_{mn_proj}", use_container_width=True):
                            _mn_open_toc_dialog()
                    with tg_copy:
                        with st.popover("📋 Copy / Tải", use_container_width=True):
                            st.text_input("Post Title:", value=ch_title, key=f"mn_cp_title_{mn_proj}_{sel_ch}")
                            st.text_area("Body sạch (Foxaholic / WP / Ko-fi):", value=en_clean_body, height=200, key=f"mn_cp_body_{mn_proj}_{sel_ch}")
                            st.download_button(
                                "⬇️ Tải file (.md)",
                                data=en_full,
                                file_name=f"{mn_proj}_{sel_ch}.md",
                                mime="text/markdown",
                                key=f"mn_dl_ch_{mn_proj}_{sel_ch}",
                                use_container_width=True,
                            )
                    with tg3:
                        is_clean_deai = (
                            not audit["narrative_em_dashes"]
                            and not audit["cliche_hits"]
                            and not audit["missing_chars"]
                            and not audit["missing_terms"]
                            and audit["para_aligned"]
                        )
                        st_pill = "🟢 Sạch De-AI" if is_clean_deai else "🟡 Cần soát"
                        word_cnt = len(en_clean_body.split())
                        read_mins = max(1, round(word_cnt / 220))
                        st.markdown(
                            f"<div style='text-align:right;font-size:0.8rem;color:#6E675F;'>"
                            f"{st_pill} · {word_cnt:,} từ · ~{read_mins}p</div>",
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

                    book_title_disp = html_lib.escape(mn_cfg.get("title", mn_proj))
                    ch_title_disp = html_lib.escape(ch_title)
                    reader_body_html = _mn_render_reader_paragraphs(en_paras, gl_data=gl_curr, hl_glossary=hl_glossary, hl_deai=hl_deai)

                    st.markdown(
                        f"""
                        <style>
                        .mn-book-canvas {{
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
                        .mn-book-eyebrow {{
                            font-family: 'Inter', sans-serif;
                            font-size: 0.72rem;
                            font-weight: 700;
                            letter-spacing: 0.1em;
                            text-transform: uppercase;
                            color: {accent_c};
                            margin-bottom: 0.45rem;
                        }}
                        .mn-book-title {{
                            font-family: 'Merriweather', Georgia, serif;
                            font-size: 1.55em;
                            font-weight: 700;
                            line-height: 1.35;
                            color: {ink_c};
                            margin: 0 0 1.1rem 0;
                            padding-bottom: 0.9rem;
                            border-bottom: 1px solid {bdr_c};
                        }}
                        .mn-book-canvas p {{
                            margin: 0 0 1.15em 0;
                            text-align: left;
                        }}
                        .mn-gl-term {{
                            background: {gl_bg};
                            border-bottom: 1.5px dashed #A6701E;
                            border-radius: 3px;
                            padding: 0 2px;
                            cursor: help;
                        }}
                        .mn-deai-flag {{
                            background: rgba(198, 40, 40, 0.12);
                            border-bottom: 2px wavy #C62828;
                            border-radius: 3px;
                            padding: 0 2px;
                            cursor: help;
                        }}
                        </style>
                        <div class="mn-book-canvas">
                            <div class="mn-book-eyebrow">{book_title_disp} &nbsp;·&nbsp; {html_lib.escape(sel_ch)} &nbsp;·&nbsp; {word_cnt:,} words</div>
                            <h2 class="mn-book-title">{ch_title_disp}</h2>
                            {reader_body_html}
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    # --- Bottom Reading Progress & Chapter Navigation ---
                    prog_pct = round(((cur_ch_idx + 1) / len(en_chs)) * 100)
                    st.markdown(
                        f"""
                        <div style="max-width:{max_w_css};margin:0 auto 0.65rem auto;">
                            <div style="display:flex;justify-content:space-between;font-size:0.78rem;color:#6E675F;margin-bottom:0.3rem;">
                                <span>Tiến độ đọc</span>
                                <span>Chương {cur_ch_idx + 1} / {len(en_chs)} ({prog_pct}%)</span>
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
                        if st.button("⬅️ Chương trước", key=f"mn_bot_prev_{mn_proj}_{sel_ch}", disabled=(cur_ch_idx <= 0), use_container_width=True):
                            _mn_jump_to_ch(en_chs[cur_ch_idx - 1])
                    with bn2:
                        st.markdown(
                            f"<div style='text-align:center;font-size:0.84rem;color:#6E675F;padding-top:0.45rem;'>"
                            f"Đang đọc <strong>{html_lib.escape(sel_ch)}</strong></div>",
                            unsafe_allow_html=True,
                        )
                    with bn3:
                        if st.button("Chương sau ➡️", type="primary", key=f"mn_bot_next_{mn_proj}_{sel_ch}", disabled=(cur_ch_idx >= len(en_chs) - 1), use_container_width=True):
                            _mn_jump_to_ch(en_chs[cur_ch_idx + 1])

                with ch_modes[1]:
                    pair_mode = st.radio(
                        "Chế độ đối chiếu 1:1:",
                        ["🇨🇳/🇰🇷 Raw gốc (`source.md`) ↔ 🇬🇧 Bản Anh (`chapters_en/`)", "🇻🇳 Bản Việt (`translation.md`) ↔ 🇬🇧 Bản Anh (`chapters_en/`)"],
                        horizontal=True,
                        key=f"mn_sbs_mode_{mn_proj}_{sel_ch}",
                    )
                    if pair_mode.startswith("🇨🇳"):
                        if not raw_paras:
                            st.warning(f"Chưa tìm thấy file raw tại `novel_projects/{mn_proj}/chapters/{sel_ch}/source.md`.")
                        else:
                            _mn_render_side_by_side(raw_paras, en_paras, "📖 Raw Gốc (source.md)", "🇬🇧 English Monetize (chapters_en)")
                    else:
                        if not vi_paras:
                            st.warning(f"Chưa tìm thấy bản dịch tiếng Việt tại `novel_projects/{mn_proj}/chapters/{sel_ch}/translation.md`.")
                        else:
                            _mn_render_side_by_side(vi_paras, en_paras, "🇻🇳 Bản Dịch Tiếng Việt", "🇬🇧 English Monetize (chapters_en)")

                with ch_modes[2]:
                    edited_md = st.text_area(
                        f"Chỉnh sửa trực tiếp `chapters_en/{sel_ch}.md`:",
                        value=en_full,
                        height=480,
                        key=f"mn_edit_area_{mn_proj}_{sel_ch}",
                    )
                    if st.button("💾 Lưu Bản Dịch Chương", type="primary", key=f"mn_btn_save_ch_{mn_proj}_{sel_ch}"):
                        mn_save_text(en_path, edited_md.rstrip() + "\n")
                        st.success(f"✅ Đã lưu cập nhật vào `chapters_en/{sel_ch}.md`!")
                        st.rerun()

                with ch_modes[3]:
                    st.markdown("#### 🛡️ Kết Quả Quét De-AI & Nhất Quán Thuật Ngữ (100% Local)")
                    if not audit["narrative_em_dashes"] and not audit["cliche_hits"] and not audit["missing_chars"] and not audit["missing_terms"] and audit["para_aligned"]:
                        st.success("🎉 **PASSED 100%!** Chương này sạch bóng dấu `—` trần thuật, không dính cụm sáo rỗng AI, khớp đoạn 1:1 và tuân thủ trọn vẹn `glossary_en.json`!")
                    else:
                        if not audit["para_aligned"]:
                            st.warning(f"⚠️ **Lệch số đoạn 1:1:** Raw có **{audit['n_raw_paras']}** đoạn nhưng bản EN có **{audit['n_en_paras']}** đoạn.")
                        if audit["narrative_em_dashes"]:
                            st.error(f"❌ Phát hiện **{len(audit['narrative_em_dashes'])}** đoạn văn còn chứa dấu gạch ngang dài `—` trong câu trần thuật (Cần gỡ theo quy chuẩn `novel-deai-humanizer`):")
                            for p_no, p_txt in audit["narrative_em_dashes"]:
                                st.markdown(f"- **Đoạn [{p_no}]:** `{p_txt}`")
                        if audit["cliche_hits"]:
                            st.warning(f"⚠️ Phát hiện **{len(audit['cliche_hits'])}** cụm từ nằm trong danh sách cần hạn chế của `novel-deai-humanizer`:")
                            st.dataframe(pd.DataFrame(audit["cliche_hits"]), use_container_width=True, hide_index=True)
                        if audit["missing_chars"]:
                            st.error("❌ Nhân vật xuất hiện trong Raw nhưng chưa thấy đúng tên khóa cứng trong bản EN:")
                            st.dataframe(pd.DataFrame(audit["missing_chars"]), use_container_width=True, hide_index=True)
                        if audit["missing_terms"]:
                            st.warning("⚠️ Thuật ngữ xuất hiện trong Raw nhưng chưa khớp từ khóa trong `glossary_en.json`:")
                            st.dataframe(pd.DataFrame(audit["missing_terms"]), use_container_width=True, hide_index=True)

                    if audit["matched_chars"] or audit["matched_terms"]:
                        with st.expander(f"✅ Các thực thể đã khớp chuẩn Glossary trong chương ({len(audit['matched_chars'])} nhân vật, {len(audit['matched_terms'])} thuật ngữ)"):
                            if audit["matched_chars"]:
                                st.markdown("**Nhân vật khớp chuẩn:** " + " · ".join(f"`{x}`" for x in audit["matched_chars"]))
                            if audit["matched_terms"]:
                                st.markdown("**Thuật ngữ khớp chuẩn:** " + " · ".join(f"`{x}`" for x in audit["matched_terms"]))

    # ===================== SUB-TAB 3: MEMORY & GLOSSARY (glossary_en.json & meta_en.md) =====================
    if active_view == MN_VIEWS[3]:
        st.markdown("### 🧠 Quản Lý Glossary Khóa Cứng & Hồ Sơ Xuất Bản")
        mn_proj = _mn_require_project()
        if mn_proj:
            mn_cfg = mn_load_config(mn_proj)
            gl_data = mn_load_glossary(mn_proj)

            mem_tabs = st.tabs([
                f"🧑 Nhân vật ({len(gl_data.get('characters', []))})",
                f"📖 Glossary Thuật ngữ ({len(gl_data.get('terms', {}))})",
                "📄 Hồ Sơ `meta_en.md`",
                "⚙️ Cấu hình `config.json`",
            ])

            with mem_tabs[0]:
                st.caption("Danh sách nhân vật khóa cứng trong `glossary_en.json` — dùng cho subagent `novel-consistency-guardian`.")
                chars_list = gl_data.get("characters", [])
                char_rows = [
                    {
                        "Tên Gốc (CN/KR)": c.get("cn", ""),
                        "Tên Xuất Bản (EN)": c.get("en", ""),
                        "Bí Danh Gốc": c.get("alias_cn", ""),
                        "Bí Danh EN / Xưng Hô": c.get("alias_en", ""),
                        "Vai Trò (Role)": c.get("role", ""),
                        "Ghi Chú (Notes)": c.get("notes", ""),
                    }
                    for c in chars_list
                ]
                if not char_rows:
                    char_rows = [{"Tên Gốc (CN/KR)": "", "Tên Xuất Bản (EN)": "", "Bí Danh Gốc": "", "Bí Danh EN / Xưng Hô": "", "Vai Trò (Role)": "", "Ghi Chú (Notes)": ""}]
                ed_chars_df = st.data_editor(pd.DataFrame(char_rows), num_rows="dynamic", use_container_width=True, key=f"mn_ed_chars_{mn_proj}")
                if st.button("💾 Lưu Bảng Nhân Vật Vào `glossary_en.json`", type="primary", key=f"mn_save_chars_{mn_proj}"):
                    new_chars = []
                    for _, r in ed_chars_df.iterrows():
                        cn_v = str(r.get("Tên Gốc (CN/KR)", "") or "").strip()
                        en_v = str(r.get("Tên Xuất Bản (EN)", "") or "").strip()
                        if not (cn_v or en_v):
                            continue
                        item = {"cn": cn_v, "en": en_v}
                        if str(r.get("Bí Danh Gốc", "") or "").strip():
                            item["alias_cn"] = str(r.get("Bí Danh Gốc", "")).strip()
                        if str(r.get("Bí Danh EN / Xưng Hô", "") or "").strip():
                            item["alias_en"] = str(r.get("Bí Danh EN / Xưng Hô", "")).strip()
                        item["role"] = str(r.get("Vai Trò (Role)", "") or "").strip()
                        item["notes"] = str(r.get("Ghi Chú (Notes)", "") or "").strip()
                        new_chars.append(item)
                    gl_data["characters"] = new_chars
                    mn_save_glossary(mn_proj, gl_data)
                    st.success(f"✅ Đã lưu {len(new_chars)} nhân vật vào `glossary_en.json`!")
                    st.rerun()

            with mem_tabs[1]:
                st.caption("Từ điển thuật ngữ khóa cứng 100% trong `glossary_en.json`.")
                terms_map = gl_data.get("terms", {})
                term_rows = [{"Thuật Ngữ Gốc (CN/KR)": k, "Bản Dịch Khóa Cứng (EN)": v} for k, v in terms_map.items()]
                if not term_rows:
                    term_rows = [{"Thuật Ngữ Gốc (CN/KR)": "", "Bản Dịch Khóa Cứng (EN)": ""}]
                ed_terms_df = st.data_editor(pd.DataFrame(term_rows), num_rows="dynamic", use_container_width=True, key=f"mn_ed_terms_{mn_proj}")
                if st.button("💾 Lưu Thuật Ngữ Vào `glossary_en.json`", type="primary", key=f"mn_save_terms_{mn_proj}"):
                    new_terms = {}
                    for _, r in ed_terms_df.iterrows():
                        k_v = str(r.get("Thuật Ngữ Gốc (CN/KR)", "") or "").strip()
                        v_v = str(r.get("Bản Dịch Khóa Cứng (EN)", "") or "").strip()
                        if k_v:
                            new_terms[k_v] = v_v
                    gl_data["terms"] = new_terms
                    mn_save_glossary(mn_proj, gl_data)
                    st.success(f"✅ Đã lưu {len(new_terms)} thuật ngữ vào `glossary_en.json`!")
                    st.rerun()

            with mem_tabs[2]:
                meta_p = os.path.join(mn_project_dir(mn_proj), "meta_en.md")
                meta_cur = mn_load_text(meta_p, mn_generate_meta_md_from_config(mn_cfg))
                ed_meta = st.text_area("Nội dung `meta_en.md` (Tựa EN, Synopsis đăng Foxaholic/NU, Tags & Kế hoạch Coin):", value=meta_cur, height=420, key=f"mn_meta_ed_{mn_proj}")
                if st.button("💾 Lưu `meta_en.md`", type="primary", key=f"mn_save_meta_{mn_proj}"):
                    mn_save_text(meta_p, ed_meta.rstrip() + "\n")
                    st.success("✅ Đã lưu `meta_en.md` thành công!")

            with mem_tabs[3]:
                st.json(mn_cfg)

    # ===================== SUB-TAB 4: PUBLISH TRACKER & QUY TẮC KIẾM TIỀN =====================
    if active_view == MN_VIEWS[4]:
        st.markdown("### 📊 Bảng Điều Khiển Xuất Bản & Doanh Thu (`PUBLISH_TRACKER.md`)")
        col_pt1, col_pt2 = st.columns([3, 1])
        with col_pt1:
            st.caption("Theo dõi tập trung tiến độ dịch EN, lịch mở khóa Free, gói Coin VIP trên Foxaholic / Ko-fi / TruyenHD.")
        with col_pt2:
            if st.button("🔄 Đồng Bộ Lại PUBLISH_TRACKER.md", type="primary", use_container_width=True, key="mn_btn_resync_tracker"):
                mn_sync_publish_tracker_md()
                st.success("✅ Đã đồng bộ số chương và tiến độ mới nhất vào `monetize_projects/PUBLISH_TRACKER.md`!")
                st.rerun()

        tracker_path = os.path.join(MONETIZE_PROJECTS_DIR, "PUBLISH_TRACKER.md")
        tracker_md = mn_load_text(tracker_path, "")
        if tracker_md:
            st.markdown(tracker_md)

        with st.expander("🛡️ Quy Tắc Sống Còn Khi Xuất Bản Foxaholic & Ko-fi (AGENTS.md)", expanded=False):
            agents_md = mn_load_text(os.path.join(MONETIZE_PROJECTS_DIR, "AGENTS.md"), "")
            st.markdown(agents_md or "_Chưa có AGENTS.md_")
