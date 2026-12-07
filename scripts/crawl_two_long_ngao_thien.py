import html
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone

from bs4 import BeautifulSoup

sys.stdout.reconfigure(encoding='utf-8')

GMT7 = timezone(timedelta(hours=7))
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

AD_SUBSTRINGS_52 = [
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
    t = t.replace('&nbsp;', ' ').replace('&hellip;', '…').replace('&mdash;', '—').replace('&ldquo;', '“').replace('&rdquo;', '”')
    return t.strip()


def fetch_url(url: str, timeout: int = 15) -> str:
    for _ in range(4):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode('utf-8', errors='ignore')
        except Exception:
            time.sleep(1)
    return ''


def init_project_files(slug: str, cfg: dict, chapters: list[tuple[str, list[str]]], characters: list, agents_md: str):
    proj_dir = os.path.join(BASE_DIR, 'novel_projects', slug)
    ch_root = os.path.join(proj_dir, 'chapters')
    mem_dir = os.path.join(proj_dir, 'memory')
    os.makedirs(ch_root, exist_ok=True)
    os.makedirs(mem_dir, exist_ok=True)

    toc_lines = [
        f"# Mục Lục Tiểu Thuyết: {cfg['title']}",
        '',
        f"> **Tác giả:** {cfg['author']} ({cfg['chinese_title']})",
        f"> **Tiến độ dịch:** 0/{len(chapters)} Chương (0.0%)",
        '',
        '---',
        '',
    ]

    for idx, (title, paras) in enumerate(chapters, start=1):
        ch_id = f'ch_{idx:03d}'
        ch_dir = os.path.join(ch_root, ch_id)
        os.makedirs(ch_dir, exist_ok=True)
        src_path = os.path.join(ch_dir, 'source.md')
        with open(src_path, 'w', encoding='utf-8') as f:
            f.write(f'# {title}\n\n' + '\n\n'.join(paras) + '\n')
        toc_lines.append(f'- [Chương {idx}: {title}](chapters/{ch_id}/source.md) - **Chưa dịch**')

    with open(os.path.join(proj_dir, 'TOC.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(toc_lines) + '\n')

    cfg['chapters_count'] = len(chapters)
    with open(os.path.join(proj_dir, 'config.json'), 'w', encoding='utf-8') as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

    mem_defaults = {
        'characters.json': characters,
        'glossary.json': [],
        'relationships.json': [],
        'timeline.json': [],
    }
    for fname, data in mem_defaults.items():
        fpath = os.path.join(mem_dir, fname)
        if not os.path.exists(fpath):
            with open(fpath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

    with open(os.path.join(proj_dir, 'AGENTS.md'), 'w', encoding='utf-8') as f:
        f.write(agents_md)


def crawl_book1_52shuku():
    print('=== [1/2] Crawling 52shuku: 炮灰要如何在龙傲天文里苟活 ===')
    t0 = time.time()
    index_html = fetch_url('https://www.52shuku.net/chongsheng/06_b/bkfLX.html')
    soup = BeautifulSoup(index_html, 'html.parser')
    max_p = 136
    for a in soup.find_all('a', href=True):
        m = re.search(r'bkfLX_(\d+)\.html', a['href'])
        if m:
            max_p = max(max_p, int(m.group(1)))

    def fetch_52_page(pidx: int):
        content = fetch_url(f'https://www.52shuku.net/chongsheng/06_b/bkfLX_{pidx}.html')
        if not content:
            return pidx, []
        m_art = re.search(r'<article[^>]*>(.*?)</article>', content, re.DOTALL | re.IGNORECASE)
        body = m_art.group(1) if m_art else content
        p_tags = re.findall(r'<p[^>]*>(.*?)</p>', body, re.DOTALL | re.IGNORECASE)
        lines = []
        for p in p_tags:
            cl = clean_text(p)
            if not cl or any(ad in cl for ad in AD_SUBSTRINGS_52):
                continue
            lines.append(cl)
        return pidx, lines

    pages_data = {}
    with ThreadPoolExecutor(max_workers=12) as ex:
        futs = {ex.submit(fetch_52_page, p): p for p in range(2, max_p + 1)}
        for f in as_completed(futs):
            pidx, lines = f.result()
            pages_data[pidx] = lines

    missing = [p for p in range(2, max_p + 1) if not pages_data.get(p)]
    print(f'  Pages downloaded: {len(pages_data)}/{max_p - 1} in {time.time() - t0:.1f}s (missing: {missing})')

    all_lines = []
    for p in range(2, max_p + 1):
        all_lines.extend(pages_data.get(p, []))

    ch_pattern = re.compile(r'^(第\s*[0-9零一二三四五六七八九十百千万两]+\s*[章回节]|番外\s*[0-9一二三四五六七八九十]*)')
    chapters = []
    cur_title = None
    cur_lines = []
    for line in all_lines:
        if ch_pattern.match(line) and len(line) < 70:
            if cur_title is not None and cur_lines:
                chapters.append((cur_title, cur_lines))
            cur_title = line
            cur_lines = []
        elif cur_title is not None:
            cur_lines.append(line)
    if cur_title is not None and cur_lines:
        chapters.append((cur_title, cur_lines))

    print(f'  Chapters parsed: {len(chapters)}')
    if chapters:
        print(f'    First: {chapters[0][0]} | Last: {chapters[-1][0]}')

    slug = 'phao-hoi-song-sot-the-nao-trong-truyen-long-ngao-thien'
    cfg = {
        'title': 'Pháo Hôi Sống Sót Thế Nào Trong Truyện Long Ngạo Thiên',
        'chinese_title': '炮灰要如何在龙傲天文里苟活',
        'author': 'Sơn Yêu Vân Khứ (山邀云去)',
        'description': (
            "Đam mỹ, chủ công, xuyên thư, hệ thống, đơn nguyên văn, mỹ công soái thụ, ngọt sủng, HE.\n\n"
            "Hệ thống cứu vớt pháo hôi 001 mới ra đời cảm thấy thế giới bên ngoài hoàn toàn khác lời các tiền bối — "
            "làm nhiệm vụ chẳng hề nhàn nhã chút nào vì ký chủ nào cũng kỳ quái, không đi theo sáo lộ!\n\n"
            "• Thế giới 1 (Hiện đại): Anh trai pháo hôi ăn chơi ngốc nghếch công × Em trai Long Ngạo Thiên tâm cơ thâm trầm thụ.\n"
            "• Thế giới 2 (Võng du): Mỹ công mê nhan sắc hay tự luyến ốm yếu × Anh chàng ngầu ít nói thụ.\n"
            "• Thế giới 3 (Hướng dẫn viên / Lính gác): Dẫn đường thánh phụ dịu dàng chán đời công × Đại lính gác phóng khoáng thụ."
        ),
        'slug': slug,
        'source_lang': 'Chinese',
        'target_lang': 'Vietnamese',
        'raw_links': {
            '52shuku': 'https://www.52shuku.net/chongsheng/06_b/bkfLX.html',
        },
        'style_guide': (
            "Đam mỹ chủ công, xuyên thư, hệ thống, đơn nguyên văn, hài hước ngọt sủng.\n\n"
            "QUY TẮC BẮT BUỘC:\n"
            "1. Khoảng cách đoạn văn chuẩn \\n\\n, bảo toàn 1:1 số đoạn với source.md.\n"
            "2. Lời thoại dùng ngoặc kép cong tiếng Việt “...”."
        ),
        'confidence_threshold': 0.8,
        'chunk_size': 20,
        'created_at': datetime.now(GMT7).isoformat(),
        'is_completed': False,
        'is_dropped': False,
        'drop_reason': '',
    }
    agents_md = f"""# AGENT RULES: PHÁO HÔI SỐNG SÓT THẾ NÀO TRONG TRUYỆN LONG NGẠO THIÊN (炮灰要如何在龙傲天文里苟活)

> **Tác giả:** Sơn Yêu Vân Khứ (山邀云去)  
> **Thể loại:** Đam mỹ, chủ công, xuyên thư, hệ thống, đơn nguyên văn, ngọt sủng, HE.  
> **Quy mô dự án:** {len(chapters)} chương (Đã cào raw đầy đủ từ 52shuku).  
> **Thư mục dự án:** `novel_projects/{slug}`
"""
    init_project_files(slug, cfg, chapters, [], agents_md)


def crawl_book2_xbanxia():
    print('=== [2/2] Crawling xbanxia: 我穿反派后攻了龙傲天！[快穿] ===')
    t0 = time.time()
    index_html = fetch_url('https://www.xbanxia.cc/books/420681.html')
    soup = BeautifulSoup(index_html, 'html.parser')
    book_list = soup.select_one('div.book-list') or soup
    ch_links = []
    seen = set()
    for a in book_list.find_all('a', href=True):
        href = a['href']
        if '/books/420681/' in href and href not in seen:
            seen.add(href)
            ch_links.append((a.get_text(strip=True), 'https://www.xbanxia.cc' + href))

    print(f'  Found {len(ch_links)} chapter links on xbanxia')

    def fetch_xb_ch(idx: int, title: str, url: str):
        html_str = fetch_url(url)
        if not html_str:
            return idx, title, []
        s = BeautifulSoup(html_str, 'html.parser')
        nr = s.find(id='nr1')
        if not nr:
            return idx, title, []
        # Split by <br> or lines
        for br in nr.find_all('br'):
            br.replace_with('\n')
        raw_lines = [clean_text(ln) for ln in nr.get_text('\n').splitlines()]
        lines = [ln for ln in raw_lines if ln and '半夏小說' not in ln and 'xbanxia' not in ln]
        if lines and (lines[0] == title or title in lines[0] or lines[0].startswith('第')):
            # Use cleaned heading line as title and drop duplicate heading line from body
            title_clean = lines[0]
            lines = lines[1:]
        else:
            title_clean = title
        return idx, title_clean, lines

    results = {}
    with ThreadPoolExecutor(max_workers=12) as ex:
        futs = {ex.submit(fetch_xb_ch, i, t, u): i for i, (t, u) in enumerate(ch_links, start=1)}
        for f in as_completed(futs):
            idx, t_clean, paras = f.result()
            results[idx] = (t_clean, paras)

    chapters = [results[i] for i in range(1, len(ch_links) + 1) if results.get(i) and results[i][1]]
    empty_idx = [i for i in range(1, len(ch_links) + 1) if not results.get(i) or not results[i][1]]
    print(f'  Downloaded {len(chapters)}/{len(ch_links)} chapters in {time.time() - t0:.1f}s (empty: {empty_idx})')
    if chapters:
        print(f'    First: {chapters[0][0]} | Last: {chapters[-1][0]}')

    slug = 'sau-khi-xuyen-thanh-phan-dien-toi-cong-luon-long-ngao-thien'
    cfg = {
        'title': 'Sau Khi Xuyên Thành Phản Diện Tôi Công Luôn Long Ngạo Thiên [Xuyên Nhanh]',
        'chinese_title': '我穿反派后攻了龙傲天！[快穿]',
        'author': 'Ngã Hòa Độc Giả Bỉ Mệnh Trường (我和读者比命长)',
        'description': (
            "Đam mỹ, chủ công, xuyên nhanh, hệ thống, cường cường, ngọt sủng, 1v1, HE.\n\n"
            "Giang Tuân nhận nhiệm vụ xuyên vào các thế giới với thân phận phản diện/pháo hôi để ngăn chặn nam chính Long Ngạo Thiên Tạ Quân mở hậu cung, "
            "kiên trì tuyến 1v1 thuần ái. Kết quả trong quá trình đối đầu và tiếp xúc, Giang Tuân trực tiếp dùng cách nhanh gọn nhất — công luôn cả Long Ngạo Thiên!"
        ),
        'slug': slug,
        'source_lang': 'Chinese',
        'target_lang': 'Vietnamese',
        'raw_links': {
            'xbanxia': 'https://www.xbanxia.cc/books/420681.html',
        },
        'style_guide': (
            "Đam mỹ chủ công, xuyên nhanh, hệ thống, cường cường, hài hước ngọt sủng.\n\n"
            "QUY TẮC BẮT BUỘC:\n"
            "1. Khoảng cách đoạn văn chuẩn \\n\\n, bảo toàn 1:1 số đoạn với source.md.\n"
            "2. Lời thoại dùng ngoặc kép cong tiếng Việt “...”."
        ),
        'confidence_threshold': 0.8,
        'chunk_size': 20,
        'created_at': datetime.now(GMT7).isoformat(),
        'is_completed': False,
        'is_dropped': False,
        'drop_reason': '',
    }
    characters = [
        {
            'name': '江峋',
            'hanviet_name': 'Giang Tuân',
            'role': 'Công chính',
            'gender': 'Nam',
            'third_person_pronoun': 'anh',
            'notes': 'Nhân vật chính xuyên nhanh đóng vai phản diện ngăn Long Ngạo Thiên mở hậu cung.'
        },
        {
            'name': '謝昀',
            'hanviet_name': 'Tạ Quân',
            'role': 'Thụ chính',
            'gender': 'Nam',
            'third_person_pronoun': 'hắn',
            'notes': 'Nam chính Long Ngạo Thiên qua các thế giới.'
        }
    ]
    agents_md = f"""# AGENT RULES: SAU KHI XUYÊN THÀNH PHẢN DIỆN TÔI CÔNG LUÔN LONG NGẠO THIÊN [XUYÊN NHANH] (我穿反派后攻了龙傲天！[快穿])

> **Tác giả:** Ngã Hòa Độc Giả Bỉ Mệnh Trường (我和读者比命长)  
> **Thể loại:** Đam mỹ, chủ công, xuyên nhanh, hệ thống, cường cường, 1v1, HE.  
> **Quy mô dự án:** {len(chapters)} chương (Đã cào raw từ xbanxia).  
> **Thư mục dự án:** `novel_projects/{slug}`
"""
    init_project_files(slug, cfg, chapters, characters, agents_md)


if __name__ == '__main__':
    crawl_book1_52shuku()
    crawl_book2_xbanxia()
    print('ALL DONE!')
