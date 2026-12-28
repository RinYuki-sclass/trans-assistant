import os
import re
import sys
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from bs4 import BeautifulSoup

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_DIR = os.path.join(BASE_DIR, 'novel_projects', 'tram-chu')
CHAPTERS_DIR = os.path.join(PROJECT_DIR, 'chapters')
CONFIG_PATH = os.path.join(PROJECT_DIR, 'config.json')
INDEX_PATH = os.path.join(PROJECT_DIR, 'chapters_index.json')
TOC_PATH = os.path.join(PROJECT_DIR, 'TOC.md')

os.makedirs(CHAPTERS_DIR, exist_ok=True)
os.makedirs(os.path.join(PROJECT_DIR, 'memory'), exist_ok=True)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}
TOTAL_PAGES = 506

# Common 52shuku pinyin anti-censorship fixes
PINYIN_FIXES = [
    ('chuáng', '床'), ('chuang', '床'),
    ('jīng神', '精神'), ('jīng', '精'),
    ('gān', '干'), ('qiáng', '强'),
    ('sǐ', '死'), ('shā', '杀'),
    ('xìng', '性'), ('qíng', '情'),
    ('lù', '露'), ('ruò', '弱'),
    ('tuō', '脱'), ('cāo', '操'),
    ('wěn', '吻'), ('xiōng', '胸'),
    ('tǐ', '体'), ('jiāo', '交'),
    ('dǎng', '党'), ('zhèng', '政'),
    ('jūn', '军'), ('fǎ', '法'),
    ('gōng', '公'), ('yù', '欲'),
    ('shēn', '身'), ('sè', '色'),
    ('luàn', '乱'), ('jìn', '禁'),
    ('zhōng', '中'), ('huá', '华'),
    ('yín', '淫'), ('dàng', '荡'),
    ('ruǎn', '软'), ('ròu', '肉'),
    ('mō', '摸'), ('nòng', '弄'),
    ('tǐng', '挺'), ('cắm', '插'),
    ('chā', '插'), ('xuè', '血'),
    ('xiǎo穴', '小穴'), ('yāo', '腰'),
    ('kù', '裤'), ('yī', '衣'),
    ('bào', '爆'), ('luǒ', '裸'),
    ('piàn', '片'), ('rǔ', '乳'),
    ('shǒu', '手'), ('zhǐ', '指'),
    ('chún', '唇'), ('shé', '舌'),
    ('tuǐ', '腿'), ('tún', '臀'),
    ('kuà', '胯'), ('lì', '力'),
    ('jī', '激'), ('liè', '烈'),
    ('zhàn', '战'), ('dòu', '斗'),
    ('pò', '破'), ('fēng', '疯'),
    ('biàn', '变'), ('tài', '态'),
]

def fix_pinyin(text):
    # Only replace accented pinyin tokens to avoid damaging normal English words
    for k, v in PINYIN_FIXES:
        if any(ord(c) > 127 and not ('\u4e00' <= c <= '\u9fff') for c in k):
            text = text.replace(k, v)
    return text

def fetch_page(page_num):
    url = f"https://www.52shuku.net/chongsheng/183_{page_num}.html" if page_num > 1 else "https://www.52shuku.net/chongsheng/183.html"
    last_err = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as resp:
                html = resp.read().decode('utf-8', errors='ignore')
            soup = BeautifulSoup(html, 'html.parser')
            art = soup.find('article', class_='article-content')
            if not art:
                return page_num, []
            for tag in art.find_all(['script', 'style']):
                tag.decompose()
            raw = art.get_text('\n')
            lines = []
            for line in raw.splitlines():
                line = line.replace('\xa0', ' ').strip()
                if not line:
                    continue
                if any(s in line for s in ['52书库', '哦豁，小伙伴们', '传送门：', 'Tips：', '开始阅读 | 阅读记录', '排行榜单', 'ad_header']):
                    continue
                if line in ('目录', '上一页', '下一页', '尾页', '楚寒衣青'):
                    continue
                if line.startswith('所属专题：'):
                    continue
                lines.append(fix_pinyin(line))
            return page_num, lines
        except Exception as e:
            last_err = e
            time.sleep(0.8 * (attempt + 1))
    print(f"FAILED page {page_num}: {last_err}", flush=True)
    return page_num, []

# Chapter heading pattern observed on 52shuku for 《沉舟》:
# e.g. "142、第一四二章 来自各方的压力" or "1、第一章 ..." or "163、番外一 ..."
CH_RE = re.compile(r'^\s*(\d+)\s*[、.．]\s*(.+)$')
ALT_RE = re.compile(r'^\s*(第[零一二三四五六七八九十百千万\d]+章.*|番外.*)$')

def is_chapter_header(line):
    if len(line) > 65:
        return None
    m = CH_RE.match(line)
    if m:
        body = m.group(2).strip()
        if ('章' in body or '番外' in body or '尾声' in body or '后记' in body):
            return int(m.group(1)), body
    m2 = ALT_RE.match(line)
    if m2:
        return None, m2.group(1).strip()
    return None

def main():
    print(f"Fetching pages 2..{TOTAL_PAGES} from 52shuku.net...", flush=True)
    pages = {}
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(fetch_page, p): p for p in range(2, TOTAL_PAGES + 1)}
        done = 0
        for f in as_completed(futs):
            p, lines = f.result()
            pages[p] = lines
            done += 1
            if done % 100 == 0 or done == TOTAL_PAGES - 1:
                print(f"  Progress: {done}/{TOTAL_PAGES - 1}", flush=True)

    empty_pages = [p for p in range(2, TOTAL_PAGES + 1) if not pages.get(p)]
    print(f"Empty pages: {len(empty_pages)} -> {empty_pages[:15]}", flush=True)

    # Concatenate all lines in order
    all_lines = []
    for p in range(2, TOTAL_PAGES + 1):
        all_lines.extend(pages.get(p, []))

    print(f"Total raw lines collected: {len(all_lines)}", flush=True)

    # Split into chapters
    chapters = []
    cur_title = None
    cur_lines = []
    synopsis_lines = []
    started = False

    for line in all_lines:
        hdr = is_chapter_header(line)
        if hdr is not None:
            num, title_text = hdr
            if started and cur_lines:
                chapters.append((cur_title, cur_lines))
            started = True
            cur_title = title_text
            cur_lines = []
        else:
            if not started:
                synopsis_lines.append(line)
            else:
                cur_lines.append(line)

    if started and cur_lines:
        chapters.append((cur_title, cur_lines))

    print(f"Total chapters detected: {len(chapters)}", flush=True)
    if chapters:
        print(f"  First: {chapters[0][0]} ({len(chapters[0][1])} paras)")
        print(f"  Last:  {chapters[-1][0]} ({len(chapters[-1][1])} paras)")

    # Save synopsis for inspection
    syn_path = os.path.join(PROJECT_DIR, 'synopsis_raw.txt')
    with open(syn_path, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(synopsis_lines))

    # Write chapters & index
    index_list = []
    toc_lines = [
        "# Mục lục: Trầm Chu (沉舟)",
        "",
        "- **Tác giả:** Sở Hàn Y Thanh (楚寒衣青)",
        "- **Ngôn ngữ gốc:** Tiếng Trung",
        "- **Nguồn raw:** https://www.52shuku.net/chongsheng/183.html",
        f"- **Tổng số chương raw:** {len(chapters)}",
        "",
        "| STT | ID | Tiêu đề gốc | Số đoạn | Trạng thái |",
        "| :--- | :--- | :--- | :---: | :---: |",
    ]

    for idx, (title_text, body_lines) in enumerate(chapters, 1):
        ch_id = f"ch_{idx:03d}"
        ch_dir = os.path.join(CHAPTERS_DIR, ch_id)
        os.makedirs(ch_dir, exist_ok=True)
        src_path = os.path.join(ch_dir, 'source.md')
        content = f"# {title_text}\n\n" + "\n\n".join(body_lines) + "\n"
        with open(src_path, 'w', encoding='utf-8') as f:
            f.write(content)
        index_list.append({
            "id": ch_id,
            "number": idx,
            "title": title_text,
            "raw_paragraphs": len(body_lines),
            "status": "raw_only",
            "has_source": True,
            "has_translation": False
        })
        toc_lines.append(f"| {idx} | `{ch_id}` | {title_text} | {len(body_lines)} | Raw |")

    with open(INDEX_PATH, 'w', encoding='utf-8') as f:
        json.dump(index_list, f, ensure_ascii=False, indent=2)

    with open(TOC_PATH, 'w', encoding='utf-8') as f:
        f.write("\n".join(toc_lines) + "\n")

    # Update config.json
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            cfg = json.load(f)
        cfg['chapters_count'] = len(chapters)
        with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)

    print("DONE! Saved all chapters, chapters_index.json, TOC.md, and updated config.json.", flush=True)

if __name__ == '__main__':
    main()
