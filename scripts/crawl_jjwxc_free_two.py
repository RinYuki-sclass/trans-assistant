import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from bs4 import BeautifulSoup
from curl_cffi import requests as cf_requests

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = r"d:\Nhung\RIDI\trans-assistant\novel_projects"
TARGETS = [
    {
        "novel_id": "7388402",
        "slug": "phan-phai-co-chap-cuop-mat-nhan-vat-chinh-lanh-lung",
    },
    {
        "novel_id": "9096624",
        "slug": "sau-khi-bi-thu-co-chap-dien-cuong-me-luyen",
    },
]

NOISE_EXACT = {
    "[添加书签]", "[", "推荐给朋友", "]", "[投诉]",
    "插入书签", "请稍候", "查看作者专栏", "收藏此文章",
    "★～点我收藏我吧～★",
}

def get_free_toc(novel_id):
    url = f"https://www.jjwxc.net/onebook.php?novelid={novel_id}"
    r = cf_requests.get(url, impersonate="chrome120", timeout=20)
    html = r.content.decode("gb18030", errors="replace")
    soup = BeautifulSoup(html, "lxml")
    free_rows = []
    for tr in soup.select("table#oneboolt tr[itemprop]"):
        a = tr.find("a", href=True)
        if not a:
            continue
        href = a.get("href", "")
        rel = a.get("rel", [""])[0] if isinstance(a.get("rel"), list) else str(a.get("rel", ""))
        if "vip" in rel or "my.jjwxc.net" in href:
            continue
        if "chapterid=" in href:
            m = re.search(r"chapterid=(\d+)", href)
            if m:
                free_rows.append((int(m.group(1)), a.get_text(strip=True)))
    return free_rows

def fetch_chapter(novel_id, ch_num, retries=4):
    url = f"https://www.jjwxc.net/onebook.php?novelid={novel_id}&chapterid={ch_num}"
    for attempt in range(retries):
        try:
            r = cf_requests.get(url, impersonate="chrome120", timeout=20)
            html = r.content.decode("gb18030", errors="replace")
            soup = BeautifulSoup(html, "lxml")
            nt = soup.select_one("div.noveltext")
            if not nt:
                raise ValueError("Missing div.noveltext")
            # Remove author note & UI chrome
            for sel in [
                "script", "style", "div.readsmall", "h2",
                "#favoriteshow_3", "#favoriteshow_4",
                "div#note_str", "div.author_say", "span.redtext",
                "div#leftbig", "div#noveltext_bottom",
            ]:
                for tag in nt.select(sel):
                    tag.decompose()
            # Also drop everything from div[align="right"] (bookmark controls) at the end
            raw_text = nt.get_text("\n")
            lines = []
            for l in raw_text.splitlines():
                s = l.replace("\xa0", " ").replace("\u3000", " ").strip()
                if not s:
                    continue
                if s in NOISE_EXACT:
                    continue
                if s.startswith("作者有话") or s.startswith("插入书签"):
                    break
                if s.startswith("←") or s.startswith("→") or "晋江文学城" in s:
                    continue
                lines.append(s)
            if len(lines) < 5:
                raise ValueError(f"Too few lines ({len(lines)})")
            return ch_num, lines, None
        except Exception as e:
            if attempt == retries - 1:
                return ch_num, [], str(e)
            time.sleep(1.0 * (attempt + 1))

def process_novel(novel_id, slug):
    proj_dir = os.path.join(BASE_DIR, slug)
    ch_dir_root = os.path.join(proj_dir, "chapters")
    idx_path = os.path.join(proj_dir, "chapters_index.json")
    cfg_path = os.path.join(proj_dir, "config.json")
    toc_path = os.path.join(proj_dir, "TOC.md")

    free_toc = get_free_toc(novel_id)
    title_map = {n: t for n, t in free_toc}
    print(f"\n=== {slug} ({novel_id}): {len(free_toc)} free chapters ===")

    with open(idx_path, "r", encoding="utf-8") as f:
        existing_list = json.load(f)
    existing_by_num = {c["number"]: c for c in existing_list}

    to_fetch = [n for n, _ in free_toc if n not in existing_by_num]
    print(f"Existing: {len(existing_by_num)}, to fetch: {len(to_fetch)}")

    fetched = {}
    errors = []
    if to_fetch:
        with ThreadPoolExecutor(max_workers=5) as ex:
            futs = {ex.submit(fetch_chapter, novel_id, n): n for n in to_fetch}
            for fut in as_completed(futs):
                n, lines, err = fut.result()
                if err:
                    errors.append((n, err))
                else:
                    fetched[n] = lines
        print(f"Fetched OK: {len(fetched)}/{len(to_fetch)}, errors: {len(errors)}")
        if errors:
            print("Errors:", errors)

    new_list = []
    for n, title_zh in free_toc:
        if n in existing_by_num:
            new_list.append(existing_by_num[n])
            continue
        if n not in fetched:
            continue
        body_paras = fetched[n]
        ch_id = f"ch_{n:03d}"
        c_dir = os.path.join(ch_dir_root, ch_id)
        os.makedirs(c_dir, exist_ok=True)
        with open(os.path.join(c_dir, "source.md"), "w", encoding="utf-8") as f:
            f.write("\n\n".join(body_paras) + "\n")
        new_list.append({
            "chapter_id": ch_id,
            "number": n,
            "source_chapter_id": n,
            "title_zh": title_map.get(n, f"第{n}章"),
            "title_vi": "",
            "paragraphs": len(body_paras),
            "chars": sum(len(p) for p in body_paras),
            "status": "pending",
            "translated_paragraphs": 0,
            "alignment_ok": False,
        })

    with open(idx_path, "w", encoding="utf-8") as f:
        json.dump(new_list, f, ensure_ascii=False, indent=2)

    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    cfg["chapters_count"] = len(new_list)
    cfg["free_chapters_available_jjwxc"] = len(free_toc)
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

    translated_count = sum(1 for c in new_list if c.get("status") == "translated")
    toc_lines = [
        f"# {cfg['title']} ({cfg['chinese_title']})",
        "",
        f"- **Tác giả:** {cfg['author']}",
        f"- **Nguồn chính chủ JJWXC:** {cfg['raw_links'].get('jjwxc', '')}",
        f"- **Tiến độ:** {translated_count} / {len(new_list)} chương raw free JJWXC đã dịch xong (chưa có nguồn mirror full).",
        "",
        "## Mục lục",
        "",
    ]
    for c in new_list:
        ch_id = c["chapter_id"]
        t = c.get("title_zh", "")
        p = c.get("paragraphs", 0)
        if c.get("status") == "translated":
            toc_lines.append(f"- [{ch_id}](chapters/{ch_id}/translation.md) — {t} ({p} đoạn · ✅ đã dịch)")
        else:
            toc_lines.append(f"- [{ch_id}](chapters/{ch_id}/source.md) — {t} ({p} đoạn · ⏳ raw)")
    with open(toc_path, "w", encoding="utf-8") as f:
        f.write("\n".join(toc_lines) + "\n")

    total_chars = sum(c["chars"] for c in new_list)
    print(f"Synced {slug}: total={len(new_list)}, translated={translated_count}, total_chars={total_chars:,}")

def main():
    for t in TARGETS:
        process_novel(t["novel_id"], t["slug"])

if __name__ == "__main__":
    main()
