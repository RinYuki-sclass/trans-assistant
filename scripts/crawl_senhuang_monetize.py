import os
import re
import sys
import time
import requests
from bs4 import BeautifulSoup

sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGIN = "http://136.243.15.95:2323"

BOOKS = [
    ("61827", "con-duong-thuan-phuc-dung-si"),
    ("23265", "nhat-ky-tong-tai-bi-de"),
    ("61838", "tham-ngo-ac-lang"),
]


def make_session() -> requests.Session:
    s = requests.Session()
    s.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    })
    return s


def get_chapter_list(session: requests.Session, book_id: str):
    url = f"{ORIGIN}/book/{book_id}/"
    r = session.get(url, timeout=20)
    r.encoding = "utf-8"
    soup = BeautifulSoup(r.text, "html.parser")
    ch_map = {}
    for a in soup.select(f"a[href*='/read/{book_id}/']"):
        href = a.get("href", "")
        title = a.get_text(strip=True)
        if title in ("开始阅读", "继续阅读"):
            continue
        m = re.search(rf"/read/{book_id}/(\d+)\.html$", href)
        if m:
            cid = int(m.group(1))
            if cid not in ch_map:
                ch_map[cid] = (title, href)
    return [(cid, ch_map[cid][0], ch_map[cid][1]) for cid in sorted(ch_map.keys())]


def fetch_page_content(session: requests.Session, page_path: str):
    page_url = ORIGIN + page_path
    for attempt in range(4):
        try:
            r = session.get(page_url, timeout=20)
            r.encoding = "utf-8"
            m = re.search(r'"(/getcontent/[^"]+\?abc=)"\s*\+\s*"([^"]+)"', r.text)
            if not m:
                time.sleep(0.5)
                continue
            api_url = ORIGIN + m.group(1) + m.group(2)
            r2 = session.get(
                api_url,
                headers={"Referer": page_url, "X-Requested-With": "XMLHttpRequest"},
                timeout=20,
            )
            r2.encoding = "utf-8"
            if "*** 请求已过期 ***" in r2.text:
                time.sleep(0.5)
                continue
            soup_c = BeautifulSoup(r2.text, "html.parser")
            paras = []
            for p in soup_c.find_all("p"):
                txt = p.get_text(strip=True).replace("\xa0", " ").strip()
                if txt and "Loading..." not in txt and "内容未加载完成" not in txt and "推荐使用" not in txt:
                    paras.append(txt)
            # Check for next page link in main page HTML
            soup_p = BeautifulSoup(r.text, "html.parser")
            next_path = None
            for a in soup_p.select("a"):
                if "下一页" in a.get_text(strip=True):
                    nh = a.get("href", "")
                    if "_" in nh and nh.endswith(".html"):
                        next_path = nh
                    break
            return paras, next_path
        except Exception as e:
            time.sleep(0.8 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {page_path}")


def crawl_book(book_id: str, slug: str):
    session = make_session()
    chapters = get_chapter_list(session, book_id)
    print(f"[{slug}] Found {len(chapters)} chapters for book/{book_id}")
    chapters_dir = os.path.join(BASE_DIR, "novel_projects", slug, "chapters")
    os.makedirs(chapters_dir, exist_ok=True)

    for idx, (cid, title, first_path) in enumerate(chapters, 1):
        ch_dir = os.path.join(chapters_dir, f"ch_{idx:03d}")
        src_path = os.path.join(ch_dir, "source.md")
        if os.path.exists(src_path) and os.path.getsize(src_path) > 50:
            continue
        os.makedirs(ch_dir, exist_ok=True)
        all_paras = []
        cur_path = first_path
        visited = set()
        while cur_path and cur_path not in visited:
            visited.add(cur_path)
            paras, next_path = fetch_page_content(session, cur_path)
            all_paras.extend(paras)
            cur_path = next_path
            if cur_path:
                time.sleep(0.15)
        content = f"# {title}\n\n" + "\n\n".join(all_paras) + "\n"
        with open(src_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"  [{slug}] ch_{idx:03d} ({len(all_paras)} paras) - {title}")
        time.sleep(0.15)


if __name__ == "__main__":
    for bid, slug in BOOKS:
        crawl_book(bid, slug)
    print("ALL CRAWLS DONE!")
