import os
import re
import sys
import html
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone, timedelta
from bs4 import BeautifulSoup

sys.stdout.reconfigure(encoding='utf-8')

GMT7 = timezone(timedelta(hours=7))
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = 'gia-vo-trai-thang-xuyen-sach'
PROJECT_DIR = os.path.join(BASE_DIR, 'novel_projects', SLUG)
CHAPTERS_DIR = os.path.join(PROJECT_DIR, 'chapters')
MEMORY_DIR = os.path.join(PROJECT_DIR, 'memory')
os.makedirs(CHAPTERS_DIR, exist_ok=True)
os.makedirs(MEMORY_DIR, exist_ok=True)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://www.52shuku.net/chongsheng/hzbJ.html'
}

START_PAGE = 2
END_PAGE = 215
BASE_URL = 'https://www.52shuku.net/chongsheng/hzbJ'

JUNK_PATTERNS = [
    r'52shuku',
    r'52书库',
    r'如果觉得52不错',
    r'收藏唯一网址',
    r'Tips[：:]',
    r'传送门[：:]',
    r'小贴士',
    r'哦豁[，,]小伙伴们',
    r'目录\s+上一页',
    r'上一页\s+目录',
    r'返回目录',
    r'排行榜单',
    r'开始阅读\|阅读记录',
    r'所属专题[：:]',
]

CHAPTER_HEAD_RE = re.compile(
    r'^(?:第\s*[0-9一二三四五六七八九十百千万]+\s*[章回节](?:\s+.*)?|番外(?:\s*[0-9一二三四五六七八九十]+|\s*[：:·\-].*|\s+.*)?)$'
)


def is_junk(line: str) -> bool:
    for pat in JUNK_PATTERNS:
        if re.search(pat, line, re.IGNORECASE):
            return True
    return False


def fetch_page(p: int):
    url = f'{BASE_URL}_{p}.html'
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as resp:
                raw = resp.read().decode('utf-8', errors='ignore')
            soup = BeautifulSoup(raw, 'html.parser')
            art = soup.find('article', class_='article-content')
            if not art:
                return p, [], f'No article-content at page {p}'
            paras = []
            for p_tag in art.find_all('p'):
                txt = p_tag.get_text('\n')
                for line in txt.split('\n'):
                    line = html.unescape(line).replace('\xa0', ' ').replace('\u3000', ' ').strip()
                    if not line:
                        continue
                    if is_junk(line):
                        continue
                    # Skip stray page divider if empty
                    paras.append(line)
            return p, paras, None
        except Exception as e:
            if attempt == 3:
                return p, [], str(e)
            time.sleep(1 + attempt)


def download_cover():
    cover_url = 'https://i9-static.jjwxc.net/novelimage.php?novelid=3987871&coverid=54&ver=ca65c52bfef0b6522e4a60cbc2aba414'
    try:
        req = urllib.request.Request(cover_url, headers={
            'User-Agent': HEADERS['User-Agent'],
            'Referer': 'https://www.jjwxc.net/onebook.php?novelid=3987871'
        })
        with urllib.request.urlopen(req, timeout=15) as resp:
            ctype = resp.headers.get('Content-Type', '')
            data = resp.read()
        ext = 'jpg'
        if 'png' in ctype:
            ext = 'png'
        elif 'webp' in ctype:
            ext = 'webp'
        out = os.path.join(PROJECT_DIR, f'cover.{ext}')
        with open(out, 'wb') as f:
            f.write(data)
        print(f'Cover saved: {out} ({len(data)} bytes, {ctype})')
        return f'cover.{ext}', cover_url
    except Exception as e:
        print(f'Cover download failed: {e}')
        return None, cover_url


def is_chapter_heading(line: str) -> bool:
    s = line.strip()
    if len(s) > 50:
        return False
    # Exclude normal dialogue/sentences ending with punctuation like 。！？，”
    if s.endswith(('。', '！', '？', '，', '”', '"', '…', '；')):
        return False
    # Must match 제/第X章 or 番外X
    if re.match(r'^第\s*[0-9一二三四五六七八九十百千万]+\s*章(?:\s.*|[：:·\-].*)?$', s):
        return True
    if re.match(r'^番外\s*(?:[0-9一二三四五六七八九十]+|[：:·\-一二三四五六七八九十]).*$', s):
        return True
    return False


def main():
    t0 = time.time()
    print(f'Downloading pages {START_PAGE}..{END_PAGE} from {BASE_URL}_*.html ...')
    pages = {}
    errors = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(fetch_page, p): p for p in range(START_PAGE, END_PAGE + 1)}
        done = 0
        total = END_PAGE - START_PAGE + 1
        for f in as_completed(futs):
            p, paras, err = f.result()
            done += 1
            if err:
                errors.append((p, err))
            else:
                pages[p] = paras
            if done % 30 == 0 or done == total:
                print(f'  Progress: {done}/{total}')

    if errors:
        print(f'Retrying {len(errors)} failed pages...')
        for p, _ in list(errors):
            p2, paras, err = fetch_page(p)
            if not err:
                pages[p2] = paras
                errors = [(ep, ee) for ep, ee in errors if ep != p]
            else:
                print(f'  Still failed p{p}: {err}')

    # Flatten all paragraphs in order
    all_lines = []
    for p in range(START_PAGE, END_PAGE + 1):
        all_lines.extend(pages.get(p, []))

    print(f'Total raw lines collected: {len(all_lines)}')

    # Split into chapters
    chapters = []
    cur_title = None
    cur_paras = []

    for line in all_lines:
        if is_chapter_heading(line):
            # Ignore stray duplicate heading right at start with 0 paras if same
            if cur_title is not None and len(cur_paras) > 0:
                chapters.append((cur_title, cur_paras))
                cur_paras = []
            elif cur_title is not None and len(cur_paras) == 0:
                # Merge / replace empty title
                cur_title = line.strip()
                continue
            cur_title = line.strip()
        else:
            if cur_title is None:
                # Before first chapter heading
                cur_title = '第1章'
            cur_paras.append(line)

    if cur_title is not None and cur_paras:
        chapters.append((cur_title, cur_paras))

    print(f'Detected {len(chapters)} chapters!')
    if chapters:
        print('  First 5:', [c[0] for c in chapters[:5]])
        print('  Last 5:', [c[0] for c in chapters[-5:]])

    # Check if there are suspiciously short chapters (probably false heading splits)
    short = [(i+1, c[0], len(c[1])) for i, c in enumerate(chapters) if len(c[1]) < 5]
    if short:
        print('  Short chapters (<5 paras):', short)

    # Save chapters
    index_items = []
    toc_lines = [
        '# MỤC LỤC — Giả Vờ Trai Thẳng [Xuyên Sách] (《伪装直男[穿书]》)',
        '',
        f'- **Tác giả:** 常念君 (Thường Niệm Quân)',
        f'- **Nguồn raw:** 52shuku (`{BASE_URL}.html`) & JJWXC (`novelid=3987871`)',
        f'- **Tổng số chương:** {len(chapters)}',
        f'- **Cập nhật:** {datetime.now(GMT7).strftime("%Y-%m-%d %H:%M")} (GMT+7)',
        '',
        '| # | ID | Tiêu đề gốc | Số đoạn | Ký tự | Trạng thái |',
        '|---|---|---|---|---|---|',
    ]

    for idx, (title, paras) in enumerate(chapters, 1):
        ch_id = f'ch_{idx:03d}'
        ch_dir = os.path.join(CHAPTERS_DIR, ch_id)
        os.makedirs(ch_dir, exist_ok=True)
        content = f'# {title}\n\n' + '\n\n'.join(paras) + '\n'
        with open(os.path.join(ch_dir, 'source.md'), 'w', encoding='utf-8') as f:
            f.write(content)
        char_count = sum(len(x) for x in paras)
        index_items.append({
            'id': ch_id,
            'number': idx,
            'title_raw': title,
            'title_vi': '',
            'paragraphs': len(paras),
            'chars': char_count,
            'status': 'raw'
        })
        toc_lines.append(f'| {idx} | `{ch_id}` | {title} | {len(paras)} | {char_count} | Raw |')

    with open(os.path.join(PROJECT_DIR, 'chapters_index.json'), 'w', encoding='utf-8') as f:
        json.dump(index_items, f, ensure_ascii=False, indent=2)

    with open(os.path.join(PROJECT_DIR, 'TOC.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(toc_lines) + '\n')

    # Save raw intro / debug stats
    cover_file, cover_url = download_cover()

    print(f'Done in {time.time() - t0:.1f}s. Errors remaining: {len(errors)}')
    print(f'Chapters saved: {len(chapters)}, Cover: {cover_file}')

if __name__ == '__main__':
    main()
