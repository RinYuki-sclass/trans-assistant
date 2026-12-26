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
SLUG = 'ke-nao-muon-do-cung-voi-toi-deu-bi-toi-de-roi'
PROJECT_DIR = os.path.join(BASE_DIR, 'novel_projects', SLUG)
CHAPTERS_DIR = os.path.join(PROJECT_DIR, 'chapters')
MEMORY_DIR = os.path.join(PROJECT_DIR, 'memory')
os.makedirs(CHAPTERS_DIR, exist_ok=True)
os.makedirs(MEMORY_DIR, exist_ok=True)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://www.52shuku.net/chongsheng/hw96.html'
}

START_PAGE = 2
END_PAGE = 187
BASE_URL = 'https://www.52shuku.net/chongsheng/hw96'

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

STANDALONE_JUNK = {'目录', '上一页', '下一页', '尾页', '|', '系统', '快穿文', '强取豪夺'}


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
            # Clean inline pagination nav tags BEFORE extracting <p>
            for nav in art.select('.pagination2, .pagelist, #pages, .pagination'):
                nav.decompose()
            paras = []
            for p_tag in art.find_all('p'):
                txt = p_tag.get_text('')
                txt = html.unescape(txt).replace('\xa0', ' ').replace('\u3000', ' ')
                for line in txt.split('\n'):
                    line = line.strip()
                    if not line or is_junk(line):
                        continue
                    paras.append(line)
            return p, paras, None
        except Exception as e:
            if attempt == 3:
                return p, [], str(e)
            time.sleep(1 + attempt)


def is_chapter_heading(line: str) -> bool:
    s = line.strip()
    if len(s) > 60:
        return False
    if s.endswith(('。', '！', '？', '，', '”', '"', '…', '；')):
        return False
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

    all_lines = []
    for p in range(START_PAGE, END_PAGE + 1):
        all_lines.extend(pages.get(p, []))

    # Strip pagination artifact blocks (目录 上一页 下一页 尾页 | ...)
    cleaned = []
    i = 0
    removed_blocks = 0
    while i < len(all_lines):
        if all_lines[i] in ('目录', '上一页', '下一页', '尾页') and i + 1 < len(all_lines) and all_lines[i + 1] in STANDALONE_JUNK:
            removed_blocks += 1
            while i < len(all_lines) and all_lines[i] in STANDALONE_JUNK:
                i += 1
            continue
        cleaned.append(all_lines[i])
        i += 1

    print(f'Raw lines: {len(all_lines)} | Cleaned lines: {len(cleaned)} | Removed pagination blocks: {removed_blocks}')

    # Skip synopsis preamble before the first chapter heading
    first_ch_idx = 0
    for idx, line in enumerate(cleaned):
        if is_chapter_heading(line):
            first_ch_idx = idx
            break
    print(f'Skipping {first_ch_idx} preamble lines before: {cleaned[first_ch_idx] if first_ch_idx < len(cleaned) else "?"}')
    body_lines = cleaned[first_ch_idx:]

    # Split into chapters
    chapters = []
    cur_title = None
    cur_paras = []
    for line in body_lines:
        if is_chapter_heading(line):
            if cur_title is not None and len(cur_paras) > 0:
                chapters.append((cur_title, cur_paras))
                cur_paras = []
            elif cur_title is not None and len(cur_paras) == 0:
                cur_title = line.strip()
                continue
            cur_title = line.strip()
        else:
            if cur_title is not None:
                cur_paras.append(line)

    if cur_title is not None and cur_paras:
        chapters.append((cur_title, cur_paras))

    print(f'Detected {len(chapters)} chapters!')
    if chapters:
        print('  First 5:', [c[0] for c in chapters[:5]])
        print('  Last 5:', [c[0] for c in chapters[-5:]])

    short = [(i+1, c[0], len(c[1])) for i, c in enumerate(chapters) if len(c[1]) < 5]
    if short:
        print('  Short chapters (<5 paras):', short)

    total_paras = 0
    total_chars = 0
    index_items = []
    toc_lines = [
        '# MỤC LỤC — Kẻ Nào Muốn Đọ Cứng Với Tôi Đều Bị Tôi Đè Rồi (《想刚我的都被我刚了》)',
        '',
        '- **Tác giả:** Thường Niệm Quân (常念君)',
        f'- **Nguồn raw:** 52shuku (`{BASE_URL}.html`) & JJWXC (`novelid=3936641`)',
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
        cc = sum(len(x) for x in paras)
        total_paras += len(paras)
        total_chars += cc
        index_items.append({
            'id': ch_id,
            'number': idx,
            'title_raw': title,
            'title_vi': '',
            'paragraphs': len(paras),
            'chars': cc,
            'status': 'raw'
        })
        toc_lines.append(f'| {idx} | `{ch_id}` | {title} | {len(paras)} | {cc} | Raw |')

    with open(os.path.join(PROJECT_DIR, 'chapters_index.json'), 'w', encoding='utf-8') as f:
        json.dump(index_items, f, ensure_ascii=False, indent=2)
    with open(os.path.join(PROJECT_DIR, 'TOC.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(toc_lines) + '\n')

    # Save arc breakdown stats (based on chapter title prefix)
    arcs = {}
    for idx, (title, _) in enumerate(chapters, 1):
        key = re.sub(r'^第\s*\d+\s*章\s*', '', title)
        key = re.sub(r'[（(]\d+[)）].*$', '', key).strip()
        arcs.setdefault(key, []).append(idx)
    print('  Arcs detected:')
    for k, v in arcs.items():
        print(f'    {k}: ch_{v[0]:03d}..ch_{v[-1]:03d} ({len(v)} chs)')

    print(f'Done in {time.time() - t0:.1f}s | Paras: {total_paras} | Chars: {total_chars} | Avg: {total_chars//max(1,len(chapters))} chars/ch | Errors: {len(errors)}')


if __name__ == '__main__':
    main()
