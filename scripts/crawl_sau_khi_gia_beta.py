import html
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = 'sau-khi-gia-beta-toi-cuoi-duoc-nguyen-soai-alpha-tuyet-voi-nhat'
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


def fetch_page(page_idx: int):
    url = f'https://www.52shuku.net/jiakong/09_b/bjXgr_{page_idx}.html'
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
                if not cl:
                    continue
                if any(ad in cl for ad in AD_SUBSTRINGS):
                    continue
                lines.append(cl)
            return page_idx, lines
        except Exception:
            time.sleep(1)
    return page_idx, []


def main():
    os.makedirs(CHAPTERS_DIR, exist_ok=True)
    max_page = 232
    print(f'Downloading pages 2..{max_page} from 52shuku.net...')
    t0 = time.time()
    pages_data = {}
    with ThreadPoolExecutor(max_workers=12) as executor:
        futures = {executor.submit(fetch_page, p): p for p in range(2, max_page + 1)}
        for f in as_completed(futures):
            pidx, lines = f.result()
            pages_data[pidx] = lines

    missing = [p for p in range(2, max_page + 1) if not pages_data.get(p)]
    print(f'Downloaded {len(pages_data)}/{max_page - 1} pages in {time.time() - t0:.1f}s (empty/missing: {missing})')

    all_lines = []
    for p in range(2, max_page + 1):
        all_lines.extend(pages_data.get(p, []))

    ch_pattern = re.compile(
        r'^(?:☆、\s*)?(第\s*[0-9零一二三四五六七八九十百千万两]+\s*[章回节]|番外\s*[0-9一二三四五六七八九十]*)'
    )
    chapters = []
    cur_title = None
    cur_lines = []

    for line in all_lines:
        if ch_pattern.match(line) and len(line) < 60:
            if cur_title is not None and cur_lines:
                chapters.append((cur_title, cur_lines))
            cur_title = line
            cur_lines = []
        else:
            if cur_title is not None:
                cur_lines.append(line)

    if cur_title is not None and cur_lines:
        chapters.append((cur_title, cur_lines))

    print(f'Total chapters parsed: {len(chapters)}')
    if chapters:
        print(f'  First: {chapters[0][0]} ({len(chapters[0][1])} paras)')
        print(f'  Last:  {chapters[-1][0]} ({len(chapters[-1][1])} paras)')

    toc_lines = [
        '# Mục Lục Tiểu Thuyết: Sau Khi Giả Beta, Tôi Cưới Được Nguyên Soái Alpha Tuyệt Vời Nhất',
        '',
        '> **Tác giả:** Lục Giác Tuyết (六角雪 — 《装Beta后我迎娶了顶A元帅》)',
        f'> **Tiến độ dịch:** 0/{len(chapters)} Chương (0.0%)',
        '',
        '---',
        '',
    ]

    for idx, (title, paras) in enumerate(chapters, start=1):
        ch_id = f'ch_{idx:03d}'
        ch_dir = os.path.join(CHAPTERS_DIR, ch_id)
        os.makedirs(ch_dir, exist_ok=True)
        src_path = os.path.join(ch_dir, 'source.md')
        content = f'# {title}\n\n' + '\n\n'.join(paras) + '\n'
        with open(src_path, 'w', encoding='utf-8') as f:
            f.write(content)
        toc_lines.append(f'- [Chương {idx}: {title}](chapters/{ch_id}/source.md) - **Chưa dịch**')

    with open(os.path.join(PROJECT_DIR, 'TOC.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(toc_lines) + '\n')

    cfg_path = os.path.join(PROJECT_DIR, 'config.json')
    with open(cfg_path, 'r', encoding='utf-8') as f:
        cfg = json.load(f)

    cfg['chapters_count'] = len(chapters)
    cfg['raw_links'] = {
        'jjwxc': 'https://www.jjwxc.net/onebook.php?novelid=7933325',
        '52shuku': 'https://www.52shuku.net/jiakong/09_b/bjXgr.html',
    }
    with open(cfg_path, 'w', encoding='utf-8') as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

    print('Saved all chapters and updated TOC.md & config.json.')


if __name__ == '__main__':
    main()
