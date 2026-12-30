import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from bs4 import BeautifulSoup

sys.stdout.reconfigure(encoding='utf-8')

BASE_URL = "https://www.52shuku.net/jiakong/b/bjMPn_{}.html"
START_PAGE = 2
END_PAGE = 124
OUT_DIR = r"C:\Users\Innotech\.gemini\antigravity\brain\092cf8f6-7fc4-4bab-9c0e-2ce65684dcc6\scratch"
os.makedirs(OUT_DIR, exist_ok=True)
OUT_FILE = os.path.join(OUT_DIR, "bjMPn_pages.json")

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

def clean_paragraph_text(raw_text):
    text = raw_text.replace('\xa0', ' ').replace('\u3000', ' ')
    text = re.split(r'目录\s+上一页', text)[0]
    text = re.split(r'哦豁[，,]小伙伴们', text)[0]
    text = re.split(r'传送门[：:]', text)[0]
    text = re.split(r'Tips[：:]', text)[0]
    return text.strip()

def fetch_page(page_num, retries=4):
    url = BASE_URL.format(page_num)
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as resp:
                html = resp.read().decode('utf-8', errors='ignore')
            soup = BeautifulSoup(html, 'html.parser')
            art = soup.find('article', class_='article-content')
            if not art:
                raise ValueError("Missing article-content")
            paras = []
            for p in art.find_all('p'):
                # Handle <br> tags inside a single <p>
                for br in p.find_all('br'):
                    br.replace_with('\n')
                cleaned = clean_paragraph_text(p.get_text())
                for line in cleaned.splitlines():
                    line = line.strip()
                    if not line:
                        continue
                    if line.startswith("目录") and "上一页" in line:
                        continue
                    if "52书库" in line or "52shuku" in line:
                        continue
                    if line.startswith("传送门") or line.startswith("Tips："):
                        continue
                    paras.append(line)
            return page_num, paras, None
        except Exception as e:
            if attempt == retries - 1:
                return page_num, [], str(e)
            time.sleep(1.0 * (attempt + 1))

def main():
    import json
    pages = {}
    errors = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(fetch_page, p): p for p in range(START_PAGE, END_PAGE + 1)}
        for fut in as_completed(futs):
            p, paras, err = fut.result()
            if err:
                errors.append((p, err))
            else:
                pages[p] = paras
            done = len(pages) + len(errors)
            if done % 25 == 0 or done == (END_PAGE - START_PAGE + 1):
                print(f"Fetched {done}/{END_PAGE - START_PAGE + 1} (errors={len(errors)})", flush=True)

    if errors:
        print("ERRORS:", errors)
    ordered = {str(p): pages.get(p, []) for p in range(START_PAGE, END_PAGE + 1)}
    with open(OUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(ordered, f, ensure_ascii=False, indent=2)

    all_lines = []
    for p in range(START_PAGE, END_PAGE + 1):
        all_lines.extend(pages.get(p, []))
    print(f"Total paragraphs fetched: {len(all_lines)}")

    header_re = re.compile(r'^(第\s*\d+\s*章|番外|【?作者有话|●?\s*第\s*\d+\s*章)')
    headers = []
    for idx, line in enumerate(all_lines):
        if header_re.match(line) and len(line) < 60:
            headers.append((idx, line))
    print(f"Found {len(headers)} candidate headers:")
    for idx, h in headers:
        print(f"  [{idx:5d}] {h}")

if __name__ == '__main__':
    main()
