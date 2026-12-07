import html
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone

sys.stdout.reconfigure(encoding='utf-8')

GMT7 = timezone(timedelta(hours=7))
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = 'sau-khi-cưỡng-ép-cưới-long-ngạo-thiên'
PROJECT_DIR = os.path.join(BASE_DIR, 'novel_projects', SLUG)
CHAPTERS_DIR = os.path.join(PROJECT_DIR, 'chapters')
MEMORY_DIR = os.path.join(PROJECT_DIR, 'memory')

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
    t = t.replace('&nbsp;', ' ').replace('&hellip;', '…').replace('&mdash;', '—').replace('&ldquo;', '“').replace('&rdquo;', '”')
    return t.strip()


def fetch_page(page_idx: int):
    url = f'https://www.52shuku.net/jiakong/20_b/bkfZT_{page_idx}.html'
    for _ in range(4):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                content = resp.read().decode('utf-8', errors='ignore')
            # Restrict to main article content if present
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
    os.makedirs(MEMORY_DIR, exist_ok=True)

    print('Downloading pages 2..120 from 52shuku.net...')
    t0 = time.time()
    pages_data = {}
    with ThreadPoolExecutor(max_workers=12) as executor:
        futures = {executor.submit(fetch_page, p): p for p in range(2, 121)}
        for f in as_completed(futures):
            pidx, lines = f.result()
            pages_data[pidx] = lines

    missing = [p for p in range(2, 121) if not pages_data.get(p)]
    print(f'Downloaded {len(pages_data)}/119 pages in {time.time() - t0:.1f}s (empty/missing: {missing})')

    all_lines = []
    for p in range(2, 121):
        all_lines.extend(pages_data.get(p, []))

    # Find chapter headings
    ch_pattern = re.compile(r'^(第\s*[0-9零一二三四五六七八九十百千万两]+\s*[章回节]|番外\s*[0-9一二三四五六七八九十]*)')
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

    # Write chapters/ch_XXX/source.md
    toc_lines = [
        '# Mục Lục Tiểu Thuyết: Sau Khi Cưỡng Ép Cưới Long Ngạo Thiên',
        '',
        '> **Tác giả:** Thập Ma A Lộ (什么阿路 — 《强娶龙傲天之后》)',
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

    # Write config.json
    description = (
        "Đam mỹ tiên hiệp tu chân, xuyên thư/biết trước cốt truyện, tiên hôn hậu ái, chủ công, 1v1, HE.\n\n"
        "Thành chủ Hoa Triều Thành là Triều Bạch Tẫn vô tình biết được tương lai mình sẽ trở thành “ông anh vợ oan gia” của Long Ngạo Thiên, "
        "cam tâm tình nguyện dâng hai tay cả Hoa Triều Thành mà mình dày công gây dựng để cởi giáp về quê.\n\n"
        "Triều Bạch Tẫn dứt khoát nhân lúc Long Ngạo Thiên chưa đủ lông đủ cánh, cưỡng ép cưới luôn Long Ngạo Thiên. "
        "Như vậy, cho dù tương lai hắn có mê muội đầu óc, chỉ cần hai người không ly hôn thì Hoa Triều Thành vẫn mãi là tài sản chung của cả hai.\n\n"
        "Khi tin cầu hôn từ Hoa Triều Thành truyền tới, Lý Vân Thiên vừa mới bị từ hôn. Trong lúc tức khí, hắn gật đầu đồng ý ngay. "
        "Đến đêm tân hôn, Lý Vân Thiên bị lột sạch sẽ rồi mới phát hiện người thành thân với mình không phải em gái của Thành chủ Hoa Triều Thành, mà là một người đàn ông.\n\n"
        "Ẩn nhẫn ở Hoa Triều Thành suốt ba năm, Lý Vân Thiên âm thầm tu luyện cuối cùng cũng tìm được cơ hội lật đổ Triều Bạch Tẫn. "
        "Triều Bạch Tẫn rơi xuống vực sâu không rõ tung tích. Lý Vân Thiên trở thành Thành chủ Hoa Triều Thành, chỉ dùng một năm đã thống nhất lục giới. "
        "Thế nhưng, cái bụng nhỏ ngày một nhô cao luôn nhắc nhở hắn — hắn vẫn còn có một người đàn ông."
    )

    style_guide = (
        "Đam mỹ tiên hiệp tu chân, tiên hôn hậu ái, sinh tử, chủ công (Triều Bạch Tẫn công × Lý Vân Thiên thụ), 1v1, HE.\n\n"
        "QUY TẮC BẮT BUỘC:\n"
        "1. Khoảng cách đoạn văn chuẩn \\n\\n, bảo toàn 1:1 số đoạn với source.md.\n"
        "2. Lời thoại dùng ngoặc kép cong tiếng Việt “...”.\n"
        "3. Ngôi 3 trần thuật: Triều Bạch Tẫn dùng 'y' (hoặc 'anh'), Lý Vân Thiên dùng 'hắn' (hoặc 'y' tùy cảnh, giữ nhất quán)."
    )

    cfg = {
        'title': 'Sau Khi Cưỡng Ép Cưới Long Ngạo Thiên',
        'chinese_title': '强娶龙傲天之后',
        'author': 'Thập Ma A Lộ (什么阿路)',
        'description': description,
        'slug': SLUG,
        'source_lang': 'Chinese',
        'target_lang': 'Vietnamese',
        'raw_links': {
            'jjwxc': 'https://www.jjwxc.net/onebook.php?novelid=10274284',
            '52shuku': 'https://www.52shuku.net/jiakong/20_b/bkfZT.html',
        },
        'style_guide': style_guide,
        'confidence_threshold': 0.8,
        'chunk_size': 20,
        'created_at': datetime.now(GMT7).isoformat(),
        'chapters_count': len(chapters),
        'is_completed': False,
        'is_dropped': False,
        'drop_reason': '',
    }
    with open(os.path.join(PROJECT_DIR, 'config.json'), 'w', encoding='utf-8') as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

    # Initialize memory files if not present
    mem_defaults = {
        'characters.json': [
            {
                'name': '朝白烬',
                'hanviet_name': 'Triều Bạch Tẫn',
                'role': 'Công chính',
                'gender': 'Nam',
                'third_person_pronoun': 'y',
                'notes': 'Thành chủ Hoa Triều Thành, cưỡng ép cưới Long Ngạo Thiên để giữ cơ nghiệp.'
            },
            {
                'name': '李云天',
                'hanviet_name': 'Lý Vân Thiên',
                'role': 'Thụ chính',
                'gender': 'Nam',
                'third_person_pronoun': 'hắn',
                'notes': 'Long Ngạo Thiên, bị từ hôn rồi bị Triều Bạch Tẫn cưới về, sau thống nhất lục giới và mang thai.'
            }
        ],
        'glossary.json': [
            {'source': '花朝城', 'target': 'Hoa Triều Thành', 'category': 'Địa danh'}
        ],
        'relationships.json': [],
        'timeline.json': [],
    }
    for fname, data in mem_defaults.items():
        fpath = os.path.join(MEMORY_DIR, fname)
        if not os.path.exists(fpath):
            with open(fpath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

    # Initialize AGENTS.md
    agents_md = f"""# AGENT RULES: SAU KHI CƯỠNG ÉP CƯỚI LONG NGẠO THIÊN (强娶龙傲天之后)

> **Tác giả:** Thập Ma A Lộ (什么阿路)  
> **Thể loại:** Đam mỹ, tiên hiệp tu chân, tiên hôn hậu ái, sinh tử, chủ công, 1v1, HE.  
> **Quy mô dự án:** {len(chapters)} chương (Đã cào raw đầy đủ từ 52shuku).  
> **Thư mục dự án:** `novel_projects/{SLUG}`

---

## 1. Quy chuẩn chung
- Tuân thủ tuyệt đối quy chuẩn `AGENTS.md` gốc của workspace: bảo toàn 1:1 số đoạn, khoảng cách `\\n\\n`, dấu ngoặc kép `“...”`, không thêm/bớt ý, không dùng trợ từ đuôi cảm thán thừa trong văn tự sự.
- **Công chính:** Triều Bạch Tẫn (Thành chủ Hoa Triều Thành).
- **Thụ chính:** Lý Vân Thiên (Long Ngạo Thiên).
"""
    with open(os.path.join(PROJECT_DIR, 'AGENTS.md'), 'w', encoding='utf-8') as f:
        f.write(agents_md)

    print('Project initialized successfully at:', PROJECT_DIR)


if __name__ == '__main__':
    main()
