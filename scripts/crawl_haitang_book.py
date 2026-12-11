"""Crawl full raw chapters from Haitang / Senhuang (ShipSay CMS) into novel_projects/<slug>/chapters/."""

import argparse
import html
import json
import os
import re
import time
from typing import List, Tuple
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "http://136.243.15.95:2323"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


def fetch_text(session: requests.Session, url: str, retries: int = 4) -> str:
    """Fetch URL text with retries."""
    for attempt in range(retries):
        try:
            resp = session.get(url, timeout=20)
            resp.raise_for_status()
            resp.encoding = resp.apparent_encoding or "utf-8"
            return resp.text
        except Exception as exc:
            if attempt == retries - 1:
                raise RuntimeError(f"Failed to fetch {url}: {exc}") from exc
            time.sleep(1.5 * (attempt + 1))
    return ""


def parse_chapter_list(session: requests.Session, book_id: str) -> List[Tuple[str, str]]:
    """Return ordered list of (chapter_title, chapter_url) from #ul_all_chapters."""
    book_url = f"{BASE_URL}/book/{book_id}/"
    raw_html = fetch_text(session, book_url)
    soup = BeautifulSoup(raw_html, "html.parser")
    ul = soup.find("ul", id="ul_all_chapters")
    if not ul:
        raise RuntimeError(f"Could not find #ul_all_chapters on {book_url}")

    chapters: List[Tuple[str, str]] = []
    for a in ul.find_all("a", href=True):
        href = a["href"].strip()
        if f"/read/{book_id}/" not in href:
            continue
        title = html.unescape(a.get_text(strip=True))
        chapters.append((title, urljoin(BASE_URL, href)))
    return chapters


def fetch_chapter_pages(session: requests.Session, first_page_url: str) -> List[str]:
    """Fetch all paginated parts of a chapter and return clean paragraphs."""
    paragraphs: List[str] = []
    next_url = first_page_url
    visited = set()

    while next_url and next_url not in visited:
        visited.add(next_url)
        page_html = fetch_text(session, next_url)

        m = re.search(r'(/getcontent/[^"]+)"\s*\+\s*"([^"]+)"', page_html)
        if m:
            content_url = urljoin(BASE_URL, m.group(1) + m.group(2))
            content_html = fetch_text(session, content_url)
            csoup = BeautifulSoup(content_html, "html.parser")
            ps = csoup.find_all("p")
            if ps:
                for p in ps:
                    txt = html.unescape(p.get_text(" ", strip=True)).strip()
                    if txt and "Loading..." not in txt and "内容未加载完成" not in txt:
                        paragraphs.append(txt)
            else:
                for line in csoup.get_text("\n").splitlines():
                    txt = line.strip()
                    if txt:
                        paragraphs.append(txt)
        else:
            # Fallback to static #article if no AJAX token found
            soup = BeautifulSoup(page_html, "html.parser")
            article = soup.find("article", id="article")
            if article:
                for p in article.find_all("p"):
                    txt = html.unescape(p.get_text(" ", strip=True)).strip()
                    if txt and "Loading..." not in txt and "内容未加载完成" not in txt and "推荐使用" not in txt:
                        paragraphs.append(txt)

        # Check for "下一页"
        soup = BeautifulSoup(page_html, "html.parser")
        next_a = soup.find("a", id="next_url")
        if next_a and "下一页" in next_a.get_text(strip=True) and next_a.get("href"):
            next_url = urljoin(BASE_URL, next_a["href"].strip())
            time.sleep(0.15)
        else:
            next_url = ""

    return paragraphs


def crawl_book(book_id: str, slug: str, out_root: str = "novel_projects") -> None:
    """Crawl all chapters of a Haitang book into novel_projects/<slug>/chapters/."""
    session = requests.Session()
    session.headers.update(HEADERS)

    chapters = parse_chapter_list(session, book_id)
    print(f"[{slug}] Found {len(chapters)} chapters for book/{book_id}")

    proj_dir = os.path.join(out_root, slug)
    chapters_dir = os.path.join(proj_dir, "chapters")
    os.makedirs(chapters_dir, exist_ok=True)

    toc_lines = [f"# Mục Lục — {slug}\n"]
    total_chars = 0

    for idx, (title, url) in enumerate(chapters, start=1):
        ch_id = f"ch_{idx:03d}"
        ch_dir = os.path.join(chapters_dir, ch_id)
        os.makedirs(ch_dir, exist_ok=True)
        out_file = os.path.join(ch_dir, "source.md")

        paragraphs = fetch_chapter_pages(session, url)
        body = "\n\n".join(paragraphs)
        content = f"# {title}\n\n{body}\n"
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(content)

        char_count = sum(len(p) for p in paragraphs)
        total_chars += char_count
        toc_lines.append(f"- `{ch_id}`: {title} ({len(paragraphs)} đoạn, {char_count} chữ)")
        if idx % 10 == 0 or idx == len(chapters):
            print(f"[{slug}] Crawled {idx}/{len(chapters)} ({ch_id}: {len(paragraphs)} paras, {char_count} chars)")
        time.sleep(0.15)

    with open(os.path.join(proj_dir, "TOC.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(toc_lines) + "\n")

    # Sync basic config.json from monetize_projects if missing
    novel_cfg = os.path.join(proj_dir, "config.json")
    monetize_cfg = os.path.join("monetize_projects", slug, "config.json")
    if not os.path.exists(novel_cfg) and os.path.exists(monetize_cfg):
        with open(monetize_cfg, "r", encoding="utf-8") as f:
            mdata = json.load(f)
        ndata = {
            "title": mdata.get("vi_title") or mdata.get("title", slug),
            "chinese_title": mdata.get("chinese_title", ""),
            "author": mdata.get("author", ""),
            "slug": slug,
            "source_lang": mdata.get("source_lang", "Chinese"),
            "total_chapters": len(chapters),
            "raw_links": mdata.get("raw_links", {}),
            "description": mdata.get("description", ""),
            "is_completed": False,
            "is_dropped": False,
        }
        with open(novel_cfg, "w", encoding="utf-8") as f:
            json.dump(ndata, f, ensure_ascii=False, indent=2)

    print(f"[{slug}] DONE! {len(chapters)} chapters, {total_chars:,} chars total.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Crawl Haitang / Senhuang book into novel_projects")
    parser.add_argument("--book-id", required=True, help="Haitang book ID")
    parser.add_argument("--slug", required=True, help="Target project slug")
    args = parser.parse_args()
    crawl_book(args.book_id, args.slug)


if __name__ == "__main__":
    main()
