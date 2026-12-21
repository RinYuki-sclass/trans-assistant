import html
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone, timedelta

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = 'nay-cau-kiem-che-mot-chut-di'
PROJECT_DIR = os.path.join(BASE_DIR, 'novel_projects', SLUG)
CHAPTERS_DIR = os.path.join(PROJECT_DIR, 'chapters')

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

AD_SUBSTRINGS = [
    '52书库',
    '传送门：',
    '目录 上一页',
    '阅读记录',
    '上一页 下一页',
    '尾页',
    '52shuku',
    'www.52shuku',
    'xbanxia',
    '半夏小說',
    '本站無彈窗',
    '本章未完',
]


def clean_text(t: str) -> str:
    t = html.unescape(t)
    t = re.sub(r'<[^>]+>', '', t)
    t = t.replace('\xa0', ' ').replace('\u3000', ' ')
    t = (
        t.replace('&nbsp;', ' ')
        .replace('&hellip;', '…')
        .replace('&mdash;', '—')
        .replace('&ldquo;', '“')
        .replace('&rdquo;', '”')
    )
    return t.strip()


def fetch_52shuku_page(page_idx: int):
    url = f'https://www.52shuku.net/jiakong/01_b/bjZpf_{page_idx}.html'
    for _ in range(4):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                content = resp.read().decode('utf-8', errors='ignore')
            m_art = re.search(r'<article[^>]*>(.*?)</article>', content, re.DOTALL | re.IGNORECASE)
            body = m_art.group(1) if m_art else content
            p_tags = re.findall(r'<p[^>]*>(.*?)</p>', body, re.DOTALL | re.IGNORECASE)
            lines = []
            for p in p_tags:
                cl = clean_text(p)
                if not cl or any(ad in cl for ad in AD_SUBSTRINGS):
                    continue
                lines.append(cl)
            return page_idx, lines
        except Exception:
            time.sleep(1)
    return page_idx, []


def fetch_xbanxia_chapter(url: str):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        content = resp.read().decode('utf-8', errors='ignore')
    m = re.search(r'<div id="nr1"[^>]*>(.*?)<div id="anchor"', content, re.DOTALL | re.IGNORECASE)
    if not m:
        m = re.search(r'<div id="nr1"[^>]*>(.*?)<nav class="nav2', content, re.DOTALL | re.IGNORECASE)
    body = m.group(1) if m else ''
    body = re.sub(r'<div[^>]*>.*?</div>', '', body, flags=re.DOTALL | re.IGNORECASE)
    body = re.sub(r'<script[^>]*>.*?</script>', '', body, flags=re.DOTALL | re.IGNORECASE)
    body = re.sub(r'<br\s*/?>', '\n', body, flags=re.IGNORECASE)
    raw_lines = [clean_text(l) for l in body.splitlines()]
    lines = [l for l in raw_lines if l and not any(ad in l for ad in AD_SUBSTRINGS)]
    if not lines:
        return '第?章', []
    title = lines[0]
    return title, lines[1:]


def extract_ch_num(title: str) -> int:
    m = re.search(r'第\s*(\d+)\s*章', title)
    if m:
        return int(m.group(1))
    return 0


def main():
    os.makedirs(CHAPTERS_DIR, exist_ok=True)
    max_page = 60
    print(f'Downloading pages 2..{max_page} from 52shuku.net...')
    t0 = time.time()
    pages_data = {}
    with ThreadPoolExecutor(max_workers=12) as executor:
        futures = {executor.submit(fetch_52shuku_page, p): p for p in range(2, max_page + 1)}
        for f in as_completed(futures):
            pidx, lines = f.result()
            pages_data[pidx] = lines

    all_lines = []
    for p in range(2, max_page + 1):
        all_lines.extend(pages_data.get(p, []))

    ch_pattern = re.compile(r'^(?:☆、\s*)?第\s*\d+\s*章')
    chapter_map = {}
    cur_title = None
    cur_lines = []

    for line in all_lines:
        if ch_pattern.match(line) and len(line) < 60:
            if cur_title is not None and cur_lines:
                num = extract_ch_num(cur_title)
                if num:
                    chapter_map[num] = (cur_title, cur_lines)
            cur_title = line
            cur_lines = []
        else:
            if cur_title is not None:
                cur_lines.append(line)

    if cur_title is not None and cur_lines:
        num = extract_ch_num(cur_title)
        if num:
            chapter_map[num] = (cur_title, cur_lines)

    # Supplement missing ch 46 and 48 from xbanxia
    missing_xb = {
        46: 'https://www.xbanxia.cc/books/379408/67610080.html',
        48: 'https://www.xbanxia.cc/books/379408/67610082.html',
    }
    for num, url in missing_xb.items():
        if num not in chapter_map:
            t, ls = fetch_xbanxia_chapter(url)
            chapter_map[num] = (t, ls)
            print(f'Supplemented ch {num} from xbanxia: {t} ({len(ls)} paras)')

    sorted_nums = sorted(chapter_map.keys())
    print(f'Total chapters assembled: {len(sorted_nums)} (range: {sorted_nums[0]}..{sorted_nums[-1]}) in {time.time() - t0:.1f}s')

    toc_lines = [
        '# Mục Lục Tiểu Thuyết: Này! Cậu Kiềm Chế Một Chút Đi!',
        '',
        '> **Tác giả:** Lục Giác Tuyết (六角雪 — 《喂！你克制一点啊！》)',
        f'> **Tiến độ dịch:** 0/{len(sorted_nums)} Chương (0.0%)',
        '',
        '---',
        '',
    ]

    index_chapters = []
    gmt7 = timezone(timedelta(hours=7))
    now_iso = datetime.now(gmt7).isoformat()

    for num in sorted_nums:
        title, lines = chapter_map[num]
        ch_id = f'ch_{num:03d}'
        ch_dir = os.path.join(CHAPTERS_DIR, ch_id)
        os.makedirs(ch_dir, exist_ok=True)
        src_path = os.path.join(ch_dir, 'source.md')
        clean_title = title.replace('☆、', '').strip()
        with open(src_path, 'w', encoding='utf-8') as f:
            f.write(f'# {clean_title}\n\n')
            f.write('\n\n'.join(lines) + '\n')

        toc_lines.append(f'- [Chương {num}: {clean_title}](chapters/{ch_id}/source.md) - **Chưa dịch**')
        index_chapters.append({
            'chapter_id': ch_id,
            'chapter_number': num,
            'title': clean_title,
            'status': 'raw_ready',
            'has_translation': False,
            'updated_at': now_iso,
        })

    with open(os.path.join(PROJECT_DIR, 'TOC.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(toc_lines) + '\n')

    with open(os.path.join(PROJECT_DIR, 'chapters_index.json'), 'w', encoding='utf-8') as f:
        json.dump({'total_chapters': len(sorted_nums), 'chapters': index_chapters}, f, ensure_ascii=False, indent=2)

    print('Saved all 52 chapters, TOC.md, and chapters_index.json!')


if __name__ == '__main__':
    main()
