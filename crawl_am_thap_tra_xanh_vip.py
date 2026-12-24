#!/usr/bin/env python3
"""
JJWXC VIP & Free Chapter Crawler for:
  novel_projects/am-thap-tra-xanh-cong-trong-sinh-full-cap (novelid=9074657)

Features:
  - Uses Playwright + system Chrome (headless) with logged-in cookies so JJWXC's
    client-side VIP JS decryption executes cleanly.
  - Automatically detects jjwxcfont, downloads .ttf (or .woff2), and decodes
    PUA glyphs 100% offline using aspect-ratio-preserved 48x48 bitmap matching
    against Windows Microsoft YaHei (msyh.ttc) + GB2312 character set.
  - Safe random delay 2.2-4.0s between chapters, resumable (skips existing).
  - Updates jjwxc_toc_raw.json, chapters_index.json, TOC.md, and config.json.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import random
import re
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import requests
from bs4 import BeautifulSoup

NOVEL_ID = "9074657"
VIP_URL = "https://my.jjwxc.net/onebook_vip.php"
FREE_URL = "https://www.jjwxc.net/onebook.php"

PROJECT_DIR = Path(__file__).resolve().parent / "novel_projects" / "am-thap-tra-xanh-cong-trong-sinh-full-cap"
CHAPTERS_DIR = PROJECT_DIR / "chapters"
FONT_CACHE_DIR = PROJECT_DIR / ".jjwxc_font_cache"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7",
    "Referer": f"https://www.jjwxc.net/onebook.php?novelid={NOVEL_ID}",
}

PUA_RE = re.compile(r"[\ue000-\uf8ff]")
ZW_RE = re.compile(r"[\u200b\u200c\u200d\ufeff]")


# ---------------------------------------------------------------------------
# Cookie & Session Helpers
# ---------------------------------------------------------------------------

def parse_cookie_text(raw: str) -> Dict[str, str]:
    """Parse raw cookie string, 'Cookie: ...', or 'Copy as cURL' (bash or cmd) output."""
    text = raw.strip()
    if not text:
        return {}

    if text.lower().startswith("curl ") and ('^"' in text or '^%^' in text):
        text = (
            text.replace("^%^", "%")
            .replace('^"', '"')
            .replace("^&", "&")
            .replace("^\\", "\\")
            .replace("^\n", " ")
            .replace("^\r\n", " ")
        )

    if text.lower().startswith("curl "):
        m = re.search(r"(?:-H|--header)\s+['\"]cookie:\s*([^'\"]+)['\"]", text, re.IGNORECASE)
        if not m:
            m = re.search(r"(?:-b|--cookie)\s+['\"]([^'\"]+)['\"]", text)
        if m:
            text = m.group(1).strip()

    text = re.sub(r"^cookie\s*:\s*", "", text, flags=re.IGNORECASE).strip()

    cookies: Dict[str, str] = {}
    for part in text.split(";"):
        part = part.strip()
        if "=" in part:
            k, v = part.split("=", 1)
            cookies[k.strip()] = v.strip()
    return cookies


def build_requests_session(cookies: Dict[str, str]) -> requests.Session:
    session = requests.Session()
    session.headers.update(HEADERS)
    for k, v in cookies.items():
        session.cookies.set(k, v, domain=".jjwxc.net")
    return session


def decode_jjwxc_html(content: bytes) -> str:
    for enc in ("gb18030", "utf-8", "gbk"):
        try:
            text = content.decode(enc)
            if "晋江" in text or "chapter" in text.lower() or "novel" in text.lower():
                return text
        except UnicodeDecodeError:
            continue
    return content.decode("gb18030", errors="replace")


# ---------------------------------------------------------------------------
# JJWXC Font (jjwxcfont) Decoder — 48x48 Square-Padded MSYH + GB2312
# ---------------------------------------------------------------------------

def extract_font_info(html_text: str) -> Tuple[Optional[str], Optional[str]]:
    """Return (font_family_name, ttf_or_woff2_url) if jjwxcfont @font-face is found."""
    m = re.search(r"@font-face\s*\{([^}]+)\}", html_text, re.IGNORECASE | re.DOTALL)
    if m:
        block = m.group(1)
        m_name = re.search(r"font-family\s*:\s*['\"]?(jjwxcfont_[^'\"};\s]+)", block, re.IGNORECASE)
        font_name = m_name.group(1).strip() if m_name else None
        # Prefer .ttf first (Pillow loads directly), then .woff2
        for ext in ("ttf", "woff2", "woff"):
            m_url = re.search(rf"url\(['\"]?([^'\")]+?\.{ext}[^'\")]*)['\"]?\)", block, re.IGNORECASE)
            if m_url:
                url = m_url.group(1).strip()
                if url.startswith("//"):
                    url = "https:" + url
                elif url.startswith("/"):
                    url = "https://static.jjwxc.net" + url
                return font_name, url
        return font_name, None
    return None, None


def _render_char_square(font, ch: str, size: int = 48):
    """Render character to a normalized aspect-ratio-preserved 48x48 vector."""
    import numpy as np
    from PIL import Image, ImageDraw

    canvas = Image.new("L", (80, 80), 255)
    ImageDraw.Draw(canvas).text((12, 12), ch, font=font, fill=0)
    arr = np.array(canvas)
    ys, xs = np.where(arr < 220)
    if len(xs) == 0 or len(ys) == 0:
        return None
    crop = arr[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = crop.shape
    side = max(h, w)
    sq = np.full((side, side), 255, dtype=np.uint8)
    sq[(side - h) // 2:(side - h) // 2 + h, (side - w) // 2:(side - w) // 2 + w] = crop
    img = Image.fromarray(sq).resize((size, size), Image.Resampling.BILINEAR)
    vec = (255.0 - np.array(img, dtype=np.float32)).flatten()
    norm = np.linalg.norm(vec)
    return vec / norm if norm > 0 else vec


def _build_reference_vectors():
    """Build or load cached GB2312 reference vectors from msyh.ttc + simsun.ttc."""
    import numpy as np
    from PIL import ImageFont

    FONT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ref_npz = FONT_CACHE_DIR / "ref_gb2312_ensemble_48.npz"
    if ref_npz.exists():
        data = np.load(ref_npz, allow_pickle=False)
        return data["chars"].tolist(), data["vecs_msyh"], data["vecs_simsun"]

    msyh_path = r"C:\Windows\Fonts\msyh.ttc"
    simsun_path = r"C:\Windows\Fonts\simsun.ttc"
    if not os.path.exists(msyh_path) or not os.path.exists(simsun_path):
        raise RuntimeError("Không tìm thấy msyh.ttc hoặc simsun.ttc trong C:\\Windows\\Fonts.")

    print("[FontDecoder] Tạo cache vector GB2312 ensemble (msyh + simsun, chỉ chạy 1 lần)...")
    f_msyh = ImageFont.truetype(msyh_path, 52)
    f_simsun = ImageFont.truetype(simsun_path, 52)
    chars: List[str] = []
    v_msyh, v_simsun = [], []

    candidates: List[str] = []
    for cp in range(0x4E00, 0x9FA6):
        ch = chr(cp)
        try:
            ch.encode("gb2312")
            candidates.append(ch)
        except UnicodeEncodeError:
            continue
    candidates.extend(list("，。！？；：“”‘’（）《》—…、·"))

    for ch in candidates:
        a = _render_char_square(f_msyh, ch)
        b = _render_char_square(f_simsun, ch)
        if a is not None and b is not None:
            chars.append(ch)
            v_msyh.append(a)
            v_simsun.append(b)

    m1 = np.vstack(v_msyh).astype(np.float32)
    m2 = np.vstack(v_simsun).astype(np.float32)
    np.savez_compressed(ref_npz, chars=np.array(chars), vecs_msyh=m1, vecs_simsun=m2)
    print(f"[FontDecoder] Đã lưu {len(chars)} vector tham chiếu vào {ref_npz.name}.")
    return chars, m1, m2


def decode_pua_with_font(
    session: requests.Session,
    pua_chars: List[str],
    font_name: str,
    font_url: Optional[str],
) -> Dict[str, str]:
    """Download jjwxcfont and map each PUA character to its real Chinese character."""
    if not pua_chars:
        return {}

    FONT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    map_cache = FONT_CACHE_DIR / f"{font_name}_v3.json"
    if map_cache.exists():
        cached = json.loads(map_cache.read_text(encoding="utf-8"))
        if all(c in cached for c in pua_chars):
            return cached
    else:
        cached = {}

    if not font_url:
        raise RuntimeError(f"Phát hiện {font_name} nhưng không tìm thấy URL .ttf/.woff2 trong HTML.")

    ext = ".woff2" if ".woff2" in font_url.lower() else ".ttf"
    raw_font_path = FONT_CACHE_DIR / f"{font_name}{ext}"
    ttf_path = FONT_CACHE_DIR / f"{font_name}.ttf"

    if not raw_font_path.exists():
        print(f"[FontDecoder] Tải font: {font_url}")
        resp = session.get(font_url, timeout=20)
        resp.raise_for_status()
        raw_font_path.write_bytes(resp.content)

    if ext == ".woff2" and not ttf_path.exists():
        from fontTools.ttLib import TTFont
        tt = TTFont(str(raw_font_path))
        tt.flavor = None
        tt.save(str(ttf_path))

    import numpy as np
    from PIL import ImageFont

    font_obj = ImageFont.truetype(str(ttf_path), 52)
    ref_chars, ref_m1, ref_m2 = _build_reference_vectors()

    for ch in pua_chars:
        if ch in cached:
            continue
        vec = _render_char_square(font_obj, ch)
        if vec is None:
            cached[ch] = ch
            continue
        dists = np.abs(ref_m1 - vec).sum(axis=1) + 0.5 * np.abs(ref_m2 - vec).sum(axis=1)
        cached[ch] = ref_chars[int(np.argmin(dists))]

    map_cache.write_text(json.dumps(cached, ensure_ascii=False, indent=2), encoding="utf-8")
    return cached


# ---------------------------------------------------------------------------
# Playwright Page Fetcher & Content Extractor
# ---------------------------------------------------------------------------

def launch_chrome_context(playwright, cookies: Dict[str, str]):
    browser = None
    for ch in ("chrome", "msedge", None):
        try:
            kwargs = {"headless": True}
            if ch:
                kwargs["channel"] = ch
            browser = playwright.chromium.launch(**kwargs)
            break
        except Exception:
            continue
    if browser is None:
        raise RuntimeError("Không mở được Chrome/Edge headless.")

    context = browser.new_context(
        user_agent=HEADERS["User-Agent"],
        locale="zh-CN",
    )
    pw_cookies = [{"name": k, "value": v, "domain": ".jjwxc.net", "path": "/"} for k, v in cookies.items()]
    context.add_cookies(pw_cookies)
    return browser, context


def fetch_rendered_chapter_html(page, ch_num: int, is_vip: bool = True) -> str:
    url = f"{VIP_URL if is_vip else FREE_URL}?novelid={NOVEL_ID}&chapterid={ch_num}"
    page.goto(url, wait_until="domcontentloaded", timeout=30000)

    # Wait for VIP JS decryption if loading placeholder exists
    if is_vip:
        try:
            page.wait_for_selector("#paragraph_comment_content span.loading", state="detached", timeout=15000)
        except Exception:
            pass
    page.wait_for_timeout(400)
    return page.content()


def check_access(html_text: str) -> Tuple[bool, str]:
    if "请先登录" in html_text or "您还未登录" in html_text:
        return False, "Chưa đăng nhập (cookie hết hạn hoặc thiếu cookie)."
    if "您需要购买" in html_text or "购买VIP章节" in html_text or "余额不足" in html_text:
        return False, "Tài khoản chưa mở khóa chương VIP này."
    if "noveltext" not in html_text and "novelbody" not in html_text:
        return False, "Không tìm thấy khung nội dung truyện."
    return True, "OK"


def extract_chapter_content(
    session: requests.Session,
    html_text: str,
) -> Tuple[str, List[str], Dict[str, object]]:
    soup = BeautifulSoup(html_text, "lxml")

    title_raw = ""
    h2 = soup.select_one("div.noveltext h2") or soup.select_one("h2")
    if h2:
        title_raw = h2.get_text(strip=True)

    font_name, font_url = extract_font_info(html_text)

    # Remove comment count bubbles before extracting text
    for bubble in soup.select("span.onebook_paragraph_comment_bubble_mount, span.onebook_paragraph_comment_bubble"):
        bubble.decompose()

    # Primary: JJWXC rendered paragraph spans
    para_spans = soup.select("span.onebook_paragraph_comment_text")
    raw_lines: List[str] = []

    if para_spans:
        for sp in para_spans:
            t = ZW_RE.sub("", html.unescape(sp.get_text())).lstrip("\u3000 \t").strip()
            if t:
                raw_lines.append(t)
    else:
        # Fallback for free chapters without paragraph comment spans
        body = soup.select_one("div.noveltext") or soup.select_one("div.novelbody")
        if not body:
            raise RuntimeError("Không tìm thấy nội dung chương.")
        for bad in body.select("script, style, h1, h2, div.readsmall, div[align='right'], div.float_favorite, div#report_box, div#mongolia_layer"):
            bad.decompose()
        for br in body.find_all("br"):
            br.replace_with("\n")
        for line in body.get_text("\n").splitlines():
            t = ZW_RE.sub("", html.unescape(line)).lstrip("\u3000 \t").strip()
            if not t:
                continue
            if any(x in t for x in ["[添加书签]", "推荐给朋友", "[投诉]", "晋江文学城独家发表", "请支持正版"]):
                continue
            if "作者有话要说" in t or "感谢在" in t:
                break
            raw_lines.append(t)

    pua_chars = sorted(set(PUA_RE.findall("\n".join(raw_lines))))
    char_map: Dict[str, str] = {}
    if pua_chars:
        char_map = decode_pua_with_font(session, pua_chars, font_name or "jjwxcfont_unknown", font_url)

    lines: List[str] = []
    for line in raw_lines:
        if char_map:
            line = "".join(char_map.get(c, c) for c in line)
        # Filter residual JJWXC UI / promo lines
        compact = re.sub(r"\s+", "", line)
        if not compact or compact in {"[", "]", "[]"}:
            continue
        if any(noise in compact for noise in ("免费得晋江币", "晋江文学城独家发表", "请支持正版", "插入书签")):
            continue
        if "作者有话要说" in compact or "感谢在" in compact:
            break
        lines.append(line)

    diag = {
        "font_name": font_name,
        "font_url": font_url,
        "pua_unique_count": len(pua_chars),
        "paragraph_count": len(lines),
        "char_count": sum(len(x) for x in lines),
    }
    return title_raw, lines, diag


# ---------------------------------------------------------------------------
# TOC & Project Metadata Sync
# ---------------------------------------------------------------------------

def fetch_latest_toc(session: requests.Session) -> List[dict]:
    url = f"{FREE_URL}?novelid={NOVEL_ID}"
    resp = session.get(url, timeout=25)
    resp.raise_for_status()
    html_text = decode_jjwxc_html(resp.content)
    soup = BeautifulSoup(html_text, "lxml")

    chapters = []
    table = soup.select_one("table#oneboolt")
    if not table:
        return []

    for tr in table.select("tr[itemprop='chapter'], tr[itemprop='chapter newestChapter']"):
        tds = tr.find_all("td")
        if len(tds) < 4:
            continue
        num_text = tds[0].get_text(strip=True)
        if not num_text.isdigit():
            continue
        num = int(num_text)
        a_tag = tds[1].find("a")
        title = a_tag.get_text(strip=True) if a_tag else tds[1].get_text(strip=True)
        href = a_tag.get("href", "") if a_tag else ""
        is_vip = "[VIP]" in tds[1].get_text() or bool(tds[1].select_one("font[color='red']")) or "vip" in (href or "").lower()
        summary = tds[2].get_text(strip=True)
        word_count = tds[3].get_text(strip=True)
        chapters.append({
            "num": num,
            "title": title,
            "summary": summary,
            "word_count": word_count,
            "href": href,
            "is_vip": is_vip,
        })

    if chapters:
        toc_raw_path = PROJECT_DIR / "jjwxc_toc_raw.json"
        existing = json.loads(toc_raw_path.read_text(encoding="utf-8")) if toc_raw_path.exists() else {}
        existing["novel_id"] = NOVEL_ID
        existing["chapters"] = chapters
        toc_raw_path.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[TOC] Đã đồng bộ mục lục mới nhất từ JJWXC: {len(chapters)} chương.")
    return chapters


def sync_project_files(toc_chapters: List[dict]) -> None:
    index_path = PROJECT_DIR / "chapters_index.json"
    config_path = PROJECT_DIR / "config.json"
    toc_md_path = PROJECT_DIR / "TOC.md"

    old_index = json.loads(index_path.read_text(encoding="utf-8")) if index_path.exists() else {}
    old_by_num = {c["num"]: c for c in old_index.get("chapters", [])}

    new_entries = []
    downloaded_count = 0
    translated_count = 0

    for ch in toc_chapters:
        num = ch["num"]
        cid = f"ch_{num:03d}"
        src_path = CHAPTERS_DIR / cid / "source.md"
        src_exists = src_path.exists()
        is_app_only = False
        if src_exists:
            src_head = src_path.read_text(encoding="utf-8", errors="ignore")[:300]
            if "目前无法在PC站显示" in src_head:
                is_app_only = True
                src_exists = False
        trans_exists = (CHAPTERS_DIR / cid / "translation.md").exists()
        if src_exists:
            downloaded_count += 1
        if trans_exists:
            translated_count += 1

        prev = old_by_num.get(num, {})
        entry = {
            "id": cid,
            "num": num,
            "title_raw": ch["title"],
            "summary_raw": ch["summary"],
            "word_count": str(ch["word_count"]),
            "is_vip": bool(ch["is_vip"]),
            "has_source": src_exists,
            "has_translation": trans_exists,
        }
        if is_app_only:
            entry["app_only"] = True
        if prev.get("title_vi"):
            entry["title_vi"] = prev["title_vi"]
        new_entries.append(entry)

    total = len(new_entries)
    missing = total - downloaded_count

    new_index = {
        "novel_id": NOVEL_ID,
        "total_chapters": total,
        "free_downloaded": sum(1 for e in new_entries if not e["is_vip"] and e["has_source"]),
        "vip_downloaded": sum(1 for e in new_entries if e["is_vip"] and e["has_source"]),
        "vip_missing": missing,
        "chapters": new_entries,
        "translated_count": translated_count,
    }
    index_path.write_text(json.dumps(new_index, ensure_ascii=False, indent=2), encoding="utf-8")

    if config_path.exists():
        cfg = json.loads(config_path.read_text(encoding="utf-8"))
        cfg["chapters_count"] = total
        config_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# Mục Lục: Âm Thấp Trà Xanh Công Trọng Sinh Full Cấp (阴湿绿茶攻满级重生后)",
        "",
        "- **Tác giả:** Miên Vô Thành Miên (眠毋成眠)",
        f"- **Nguồn:** JJWXC (`novelid={NOVEL_ID}`) — **Tổng:** {total} chương (đã tải **{downloaded_count}/{total}** chương raw; đã dịch **{translated_count}** chương)",
        "- **Trạng thái:** `is_completed: false` (mặc định thư viện)",
        "",
        "| # | Mã | Tên chương gốc | Tóm tắt gốc | Raw | Dịch |",
        "|---|---|---|---|---|---|",
    ]
    for e in new_entries:
        if e.get("app_only"):
            raw_badge = "📱 App Only"
        elif e["has_source"]:
            raw_badge = "✅ VIP" if e["is_vip"] else "✅ Free"
        else:
            raw_badge = "🔒 VIP" if e["is_vip"] else "⏳"
        trans_badge = f"✅ {e.get('title_vi', '')}".strip() if e["has_translation"] else "⏳"
        t_raw = e["title_raw"].replace("|", "\\|")
        s_raw = e["summary_raw"].replace("|", "\\|")
        lines.append(f"| {e['num']} | `{e['id']}` | {t_raw} | {s_raw} | {raw_badge} | {trans_badge} |")

    toc_md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[Sync] Đã cập nhật chapters_index.json, config.json, TOC.md ({downloaded_count}/{total} raw).")


# ---------------------------------------------------------------------------
# Main CLI
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description="Crawl JJWXC VIP chapters for novel 9074657")
    parser.add_argument("--cookie-file", type=Path, default=Path("jjwxc_cookie.txt"), help="Đường dẫn file chứa cookie hoặc cURL")
    parser.add_argument("--test", type=int, default=None, help="Chỉ kiểm tra thử 1 chương (vd: --test 16)")
    parser.add_argument("--start", type=int, default=16, help="Chương bắt đầu crawl (mặc định: 16)")
    parser.add_argument("--end", type=int, default=99, help="Chương kết thúc crawl (mặc định: 99)")
    parser.add_argument("--force", action="store_true", help="Ghi đè kể cả khi source.md đã tồn tại")
    args = parser.parse_args()

    if not args.cookie_file.exists():
        print(f"[Auth] Không tìm thấy file cookie: {args.cookie_file}")
        return 1

    cookies = parse_cookie_text(args.cookie_file.read_text(encoding="utf-8", errors="ignore"))
    print(f"[Auth] Đọc được {len(cookies)} cookies từ {args.cookie_file}.")
    session = build_requests_session(cookies)

    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser, context = launch_chrome_context(pw, cookies)
        page = context.new_page()

        try:
            if args.test is not None:
                ch_num = args.test
                print(f"\n=== KIỂM TRA THỬ CHƯƠNG {ch_num} ===")
                html_text = fetch_rendered_chapter_html(page, ch_num, is_vip=True)
                ok, msg = check_access(html_text)
                print(f"[Access] {ok} — {msg}")
                if not ok:
                    return 1

                title_raw, paragraphs, diag = extract_chapter_content(session, html_text)
                print(f"[Title] {title_raw}")
                print(f"[Font] font_name={diag['font_name']} | pua_unique={diag['pua_unique_count']} | font_url={diag['font_url']}")
                print(f"[Stats] {diag['paragraph_count']} đoạn, {diag['char_count']} ký tự")
                print("\n--- PREVIEW 6 ĐOẠN ĐẦU ---")
                for p in paragraphs[:6]:
                    print(p)
                    print()
                return 0

            # Full crawl mode
            toc_chapters = fetch_latest_toc(session)
            if not toc_chapters:
                toc_raw = PROJECT_DIR / "jjwxc_toc_raw.json"
                toc_chapters = json.loads(toc_raw.read_text(encoding="utf-8"))["chapters"]
            toc_map = {c["num"]: c for c in toc_chapters}

            for num in range(args.start, args.end + 1):
                cid = f"ch_{num:03d}"
                out_path = CHAPTERS_DIR / cid / "source.md"
                if out_path.exists() and not args.force and out_path.stat().st_size > 200:
                    print(f"[{cid}] Đã có sẵn ({out_path.stat().st_size} bytes) -> Bỏ qua.")
                    continue

                ch_meta = toc_map.get(num, {"num": num, "title": "", "is_vip": True})
                is_vip = bool(ch_meta.get("is_vip", True))

                try:
                    html_text = fetch_rendered_chapter_html(page, num, is_vip=is_vip)
                    ok, msg = check_access(html_text)
                    if not ok:
                        print(f"[{cid}] LỖI TRUY CẬP: {msg}")
                        break

                    title_raw, paragraphs, diag = extract_chapter_content(session, html_text)
                    final_title = title_raw or ch_meta.get("title", "")
                    header = f"# 第{num}章 {final_title}".strip()
                    content = header + "\n\n" + "\n\n".join(paragraphs) + "\n"

                    out_path.parent.mkdir(parents=True, exist_ok=True)
                    out_path.write_text(content, encoding="utf-8")
                    print(
                        f"[{cid}] OK | {diag['paragraph_count']} đoạn | {diag['char_count']} chữ | "
                        f"font={diag['font_name'] or 'plain'} (PUA={diag['pua_unique_count']})"
                    )
                except Exception as exc:
                    print(f"[{cid}] LỖI: {exc}")
                    break

                if num < args.end:
                    time.sleep(random.uniform(2.2, 4.0))

            sync_project_files(toc_chapters)
        finally:
            browser.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
