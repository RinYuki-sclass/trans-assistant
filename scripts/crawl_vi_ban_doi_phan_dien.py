import os
import re
import sys
import json

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = "vi-ban-doi-phan-dien-nay-cung-co-the-khong-lam"
PROJECT_DIR = os.path.join(BASE_DIR, "novel_projects", SLUG)
CHAPTERS_DIR = os.path.join(PROJECT_DIR, "chapters")
CACHE_PATH = os.path.join(PROJECT_DIR, "raw_pages_cache.json")
TOTAL_PAGES = 494


def main():
    with open(os.path.join(PROJECT_DIR, "jjwxc_chapters.json"), "r", encoding="utf-8") as f:
        jjwxc_chapters = json.load(f)

    with open(CACHE_PATH, "r", encoding="utf-8") as f:
        pages_data = {int(k): v for k, v in json.load(f).items()}

    all_lines = []
    for p_num in range(2, TOTAL_PAGES + 1):
        all_lines.extend(pages_data[p_num])

    chapter_re = re.compile(r"^第\s*(\d+)\s*章(?:\s+(.*))?$")
    seq_chapters = []
    cur_lines = None

    for line in all_lines:
        m = chapter_re.match(line)
        if m:
            if cur_lines is not None:
                seq_chapters.append(cur_lines)
            cur_lines = [line]
        else:
            if cur_lines is not None:
                cur_lines.append(line)

    if cur_lines is not None:
        seq_chapters.append(cur_lines)

    assert len(seq_chapters) == 244, f"Expected 244 chapters, got {len(seq_chapters)}"

    index_list = []
    for idx, lines in enumerate(seq_chapters, start=1):
        jj = jjwxc_chapters.get(str(idx), {})
        jj_title = jj.get("title", "").replace("[VIP]", "").strip()
        jj_sub = jj.get("summary", "").strip()
        clean_header = f"第{idx}章 {jj_title} {jj_sub}".strip()
        lines[0] = clean_header

        ch_id = f"ch_{idx:03d}"
        ch_dir = os.path.join(CHAPTERS_DIR, ch_id)
        os.makedirs(ch_dir, exist_ok=True)
        with open(os.path.join(ch_dir, "source.md"), "w", encoding="utf-8") as f:
            f.write("\n\n".join(lines) + "\n")

        index_list.append({
            "chapter_id": ch_id,
            "chapter_num": idx,
            "chinese_title": f"{jj_title} {jj_sub}".strip(),
            "title": "",
            "status": "raw",
            "paragraphs": len(lines),
        })

    with open(os.path.join(PROJECT_DIR, "chapters_index.json"), "w", encoding="utf-8") as f:
        json.dump(index_list, f, ensure_ascii=False, indent=2)

    if os.path.exists(CACHE_PATH):
        os.remove(CACHE_PATH)

    print(f"Successfully wrote {len(index_list)} chapters (ch_001..ch_244) and cleaned cache.")


if __name__ == "__main__":
    main()
