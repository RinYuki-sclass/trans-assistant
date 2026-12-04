"""
Import all 58 pre-translated Vietnamese chapters of
"Sau Khi Nhân Vật Chính Tiểu Thuyết Xâm Nhập Vào Hiện Thực" (小说主角们入侵现实后)
from Star Audio Đam Mỹ (staraudiodammy.wordpress.com) via WordPress.com public REST API.
"""

import os
import re
import sys
import json
import argparse
from datetime import datetime, timezone, timedelta
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup, NavigableString, Tag

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

GMT7 = timezone(timedelta(hours=7))

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = "sau-khi-nhan-vat-chinh-tieu-thuyet-xam-nhap-vao-hien-thuc"
PROJECT_DIR = os.path.join(BASE_DIR, "novel_projects", SLUG)
CHAPTERS_DIR = os.path.join(PROJECT_DIR, "chapters")

WP_API_URL = (
    "https://public-api.wordpress.com/wp/v2/sites/"
    "staraudiodammy.wordpress.com/posts?search=nhan-vat-chinh&per_page=100"
)
COVER_URL = (
    "https://staraudiodammy.wordpress.com/wp-content/uploads/2026/02/"
    "green-pastel-watercolor-floral-notebook-book-cover-70-x-112-px-6.png"
)
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

AD_PATTERNS = [
    r"bấm link shopee",
    r"chỉ cần bấm link",
    r"ủng hộ bé nha",
]


def clean_text(text: str) -> str:
    text = text.replace("\xa0", " ").replace("\u200b", "")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def is_ad_paragraph(text: str, classes: list) -> bool:
    if "has-small-font-size" in classes:
        return True
    low = text.lower()
    return any(re.search(pat, low) for pat in AD_PATTERNS)


def extract_paragraphs_from_p(p_tag: Tag) -> list:
    """Extract text from a <p> tag, splitting on <br> into separate paragraphs."""
    parts = []
    buf = []
    for child in p_tag.descendants:
        if isinstance(child, Tag) and child.name == "br":
            seg = clean_text("".join(buf))
            if seg:
                parts.append(seg)
            buf = []
        elif isinstance(child, NavigableString):
            buf.append(str(child))
    tail = clean_text("".join(buf))
    if tail:
        parts.append(tail)
    return parts


def parse_chapter_html(html: str) -> list:
    soup = BeautifulSoup(html, "html.parser")
    paragraphs = []
    for el in soup.find_all(recursive=False):
        if el.name != "p":
            continue
        classes = el.get("class") or []
        raw_text = clean_text(el.get_text(" ", strip=True))
        if not raw_text:
            continue
        if is_ad_paragraph(raw_text, classes):
            continue
        for seg in extract_paragraphs_from_p(el):
            if seg and not is_ad_paragraph(seg, classes):
                paragraphs.append(seg)
    return paragraphs


def extract_toc_order(toc_post: dict) -> list:
    """Return ordered list of (chapter_no, slug, url) parsed from the TOC post."""
    soup = BeautifulSoup(toc_post["content"]["rendered"], "html.parser")
    seen = {}
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        txt = clean_text(a.get_text(" ", strip=True))
        if "staraudiodammy.wordpress.com" not in href:
            continue
        if "share=" in href or "muc-luc" in href:
            continue
        m = re.search(r"Chương\s+(\d+)", txt, re.IGNORECASE)
        if not m:
            continue
        ch_num = int(m.group(1))
        slug = urlparse(href).path.strip("/").split("/")[-1]
        if ch_num not in seen:
            seen[ch_num] = (ch_num, slug, href)
    return [seen[k] for k in sorted(seen.keys())]


def download_cover():
    cover_path = os.path.join(PROJECT_DIR, "cover.png")
    if os.path.exists(cover_path) and os.path.getsize(cover_path) > 0:
        return
    r = requests.get(COVER_URL, headers=HEADERS, timeout=20)
    r.raise_for_status()
    with open(cover_path, "wb") as f:
        f.write(r.content)
    print(f"[COVER] Saved {cover_path} ({len(r.content)} bytes)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", help="Optional path to pre-fetched wp_posts.json")
    args = parser.parse_args()

    os.makedirs(CHAPTERS_DIR, exist_ok=True)
    download_cover()

    if args.cache and os.path.exists(args.cache):
        with open(args.cache, "r", encoding="utf-8") as f:
            posts = json.load(f)
        print(f"[INFO] Loaded {len(posts)} posts from cache: {args.cache}")
    else:
        print(f"[INFO] Fetching posts from WordPress.com REST API...")
        r = requests.get(WP_API_URL, headers=HEADERS, timeout=60)
        r.raise_for_status()
        posts = r.json()
        print(f"[INFO] Fetched {len(posts)} posts from API")

    posts_by_slug = {p["slug"]: p for p in posts}
    toc_posts = [p for p in posts if "muc-luc" in p.get("slug", "")]
    if not toc_posts:
        raise RuntimeError("Could not find TOC post in fetched posts.")

    toc_entries = extract_toc_order(toc_posts[0])
    print(f"[INFO] TOC entries extracted: {len(toc_entries)}")

    now_iso = datetime.now(GMT7).isoformat()
    imported = 0
    missing = []

    for ch_num, slug, url in toc_entries:
        post = posts_by_slug.get(slug)
        if not post:
            missing.append((ch_num, slug, url))
            continue

        paragraphs = parse_chapter_html(post["content"]["rendered"])
        if not paragraphs:
            raise RuntimeError(f"Empty paragraphs for chapter {ch_num} ({slug})")

        ch_id = f"ch_{ch_num:03d}"
        ch_dir = os.path.join(CHAPTERS_DIR, ch_id)
        os.makedirs(ch_dir, exist_ok=True)

        title_vi = f"Chương {ch_num}"
        trans_content = f"# {title_vi}\n\n" + "\n\n".join(paragraphs) + "\n"
        trans_path = os.path.join(ch_dir, "translation.md")
        with open(trans_path, "w", encoding="utf-8") as f:
            f.write(trans_content)

        word_count = sum(len(p.split()) for p in paragraphs)
        meta = {
            "chapter_id": ch_id,
            "chapter": ch_num,
            "chapter_number": ch_num,
            "title": title_vi,
            "title_vi": title_vi,
            "original_header": f"第{ch_num}章",
            "paragraph_count": len(paragraphs),
            "word_count": word_count,
            "status": "translated",
            "source_url": url,
            "source_translation_url": url,
            "translator": "Star Audio Đam Mỹ",
            "imported_at": now_iso,
            "updated_at": now_iso,
        }
        meta_path = os.path.join(ch_dir, "meta.json")
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)

        imported += 1

    print(f"[DONE] Imported {imported}/{len(toc_entries)} chapters into {CHAPTERS_DIR}")
    if missing:
        print(f"[WARN] Missing chapters: {missing}")


if __name__ == "__main__":
    main()
