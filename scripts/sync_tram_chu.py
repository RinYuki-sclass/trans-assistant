import os
import re
import json
import sys
from datetime import datetime, timezone, timedelta

sys.stdout.reconfigure(encoding='utf-8')
GMT7 = timezone(timedelta(hours=7))

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_DIR = os.path.join(BASE_DIR, 'novel_projects', 'tram-chu')
CHAPTERS_DIR = os.path.join(PROJECT_DIR, 'chapters')
INDEX_PATH = os.path.join(PROJECT_DIR, 'chapters_index.json')
TOC_PATH = os.path.join(PROJECT_DIR, 'TOC.md')

MODAL_TAIL_RE = re.compile(r'(mà thôi|thôi|mất rồi|mất thôi|mất)\.\s*$')

def split_paras(text):
    lines = [p.strip() for p in re.split(r'\n\s*\n', text.strip()) if p.strip()]
    return lines

def is_dialogue(p):
    return '“' in p or '”' in p or p.startswith('"') or p.startswith('‘')

def main():
    with open(INDEX_PATH, 'r', encoding='utf-8') as f:
        index_list = json.load(f)

    done_count = 0
    issues = []

    for item in index_list:
        ch_id = item['id']
        ch_dir = os.path.join(CHAPTERS_DIR, ch_id)
        src_path = os.path.join(ch_dir, 'source.md')
        tr_path = os.path.join(ch_dir, 'translation.md')
        meta_path = os.path.join(ch_dir, 'meta.json')

        has_tr = os.path.exists(tr_path) and os.path.getsize(tr_path) > 50
        item['has_translation'] = has_tr

        if not has_tr:
            item['status'] = 'raw_only'
            continue

        done_count += 1
        item['status'] = 'translated'

        src_text = open(src_path, encoding='utf-8').read()
        tr_text = open(tr_path, encoding='utf-8').read()
        src_paras = split_paras(src_text)
        tr_paras = split_paras(tr_text)

        # Count non-separator paragraphs for fair 1:1 comparison
        src_body = [p for p in src_paras if p not in ('|', '* * *', '***')]
        tr_body = [p for p in tr_paras if p not in ('|', '* * *', '***')]

        modal_hits = 0
        for p in tr_body:
            if not is_dialogue(p) and MODAL_TAIL_RE.search(p):
                modal_hits += 1

        diff = len(tr_body) - len(src_body)
        if abs(diff) > 2 or modal_hits > 5:
            issues.append((ch_id, len(src_body), len(tr_body), diff, modal_hits))

        # Write meta.json
        meta = {
            "id": ch_id,
            "number": item['number'],
            "title": item['title'],
            "status": "translated",
            "source_paragraphs": len(src_body),
            "translated_paragraphs": len(tr_body),
            "modal_tail_warnings": modal_hits,
            "updated_at": datetime.now(GMT7).isoformat()
        }
        with open(meta_path, 'w', encoding='utf-8') as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)

    with open(INDEX_PATH, 'w', encoding='utf-8') as f:
        json.dump(index_list, f, ensure_ascii=False, indent=2)

    toc_lines = [
        "# Mục lục: Trầm Chu (沉舟)",
        "",
        "- **Tác giả:** Sở Hàn Y Thanh (楚寒衣青)",
        "- **Ngôn ngữ gốc:** Tiếng Trung",
        "- **Nguồn raw:** https://www.52shuku.net/chongsheng/183.html",
        f"- **Tiến độ dịch:** {done_count}/{len(index_list)} chương",
        "",
        "| STT | ID | Tiêu đề gốc | Số đoạn | Trạng thái |",
        "| :--- | :--- | :--- | :---: | :---: |",
    ]
    for item in index_list:
        st = "Đã dịch" if item['has_translation'] else "Raw"
        toc_lines.append(f"| {item['number']} | `{item['id']}` | {item['title']} | {item['raw_paragraphs']} | {st} |")

    with open(TOC_PATH, 'w', encoding='utf-8') as f:
        f.write("\n".join(toc_lines) + "\n")

    print(f"SYNCED: {done_count}/{len(index_list)} chapters translated.")
    if issues:
        print(f"WARNINGS ({len(issues)}):")
        for ch_id, sb, tb, diff, mh in issues[:25]:
            print(f"  {ch_id}: src={sb}, tr={tb}, diff={diff:+d}, modal_tail={mh}")
    else:
        print("QC: 0 warnings across all translated chapters!")

if __name__ == '__main__':
    main()
