"""
📖 Trans-Tool Web Interface
AI Novel Translation Tool with Diff View
"""

import streamlit as st
import streamlit.components.v1 as components
import difflib
import os
import sys
import time
import html as html_lib
import threading
import random
import json
from datetime import datetime, timezone, timedelta

def now_gmt7():
    return datetime.now(timezone(timedelta(hours=7)))
from dotenv import load_dotenv
import re
_re = re
import shutil
import requests
import base64
from free_translator import translate_free_google
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
Image.MAX_IMAGE_PIXELS = None

def render_safe_image(image_input, caption=None, use_container_width=True):
    """
    Safely renders an image in Streamlit, automatically handling images exceeding
    Pillow JPEG 65,500px dimension limits (common in long manhwa strips).
    """
    try:
        if isinstance(image_input, str) and os.path.exists(image_input):
            with Image.open(image_input) as img:
                w, h = img.size
                if max(w, h) > 60000:
                    scale = 60000.0 / max(w, h)
                    new_size = (max(1, int(w * scale)), max(1, int(h * scale)))
                    resized_img = img.resize(new_size, Image.Resampling.BILINEAR)
                    st.image(resized_img, caption=caption, use_container_width=use_container_width)
                    return
        st.image(image_input, caption=caption, use_container_width=use_container_width)
    except Exception as e:
        try:
            if isinstance(image_input, str) and os.path.exists(image_input):
                with Image.open(image_input) as img:
                    w, h = img.size
                    max_dim = 40000
                    if max(w, h) > max_dim:
                        scale = float(max_dim) / max(w, h)
                        new_size = (max(1, int(w * scale)), max(1, int(h * scale)))
                        img = img.resize(new_size, Image.Resampling.BILINEAR)
                    st.image(img, caption=caption, use_container_width=use_container_width, output_format="PNG")
            else:
                st.error(f"Không thể hiển thị ảnh: {e}")
        except Exception as err2:
            st.error(f"⚠️ Lỗi hiển thị ảnh ({os.path.basename(str(image_input))}): {err2}")

# ============================================================
# CONFIG & PATHS
# ============================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, '.env'), override=True)

def get_env(key: str, default=None):
    """Read from st.secrets (Streamlit Cloud) first, then fall back to os.environ (local)."""
    try:
        return st.secrets[key]
    except Exception:
        return os.environ.get(key, default)

def get_windows_sort_key(filename):
    """Hỗ trợ sort Natural và format copy của Windows: '60.jpg' vs '60 (1).jpg'"""
    m = re.match(r'^(.*?)(?: \(([0-9]+)\))?(\.[a-zA-Z0-9_]+)?$', filename)
    if m:
        base, dup_num, ext = m.groups()
        base_parts = [int(c) if c.isdigit() else c.lower() for c in re.split(r'(\d+)', base or "")]
        return base_parts + [int(dup_num) if dup_num else 0, ext or ""]
    return [filename]

# ============================================================
# LOGGING SYSTEM  
# ============================================================
LOGS_DIR = os.path.join(BASE_DIR, 'logs')
os.makedirs(LOGS_DIR, exist_ok=True)

# 50 con vật dễ thương — mỗi session được gán 1 tên ngẫu nhiên
ANIMAL_TOKENS = [
    "🦫 Hải Ly",     "🦊 Cáo",        "🐼 Gấu Trúc",   "🐧 Chim Cánh Cụt",
    "🦉 Cú Mèo",    "🦁 Sư Tử",      "🐯 Hổ",         "🐨 Koala",
    "🦒 Hươu Cao Cổ","🦓 Ngựa Vằn",  "🐘 Voi",         "🦏 Tê Giác",
    "🦛 Hà Mã",     "🐆 Báo",        "🐺 Sói",         "🦌 Nai",
    "🦔 Nhím",      "🐿️ Sóc",        "🐰 Thỏ",         "🦘 Kangaroo",
    "🐸 Ếch",       "🦎 Kỳ Nhông",   "🐢 Rùa",         "🦑 Mực",
    "🐙 Bạch Tuộc", "🦞 Tôm Hùm",   "🦀 Cua",         "🐡 Cá Nóc",
    "🐬 Cá Heo",    "🦈 Cá Mập",     "🦢 Thiên Nga",   "🦩 Hồng Hạc",
    "🦜 Vẹt",       "🦚 Công",        "🦃 Gà Tây",      "🦤 Chim Dodo",
    "🐦 Chim Sẻ",   "🦆 Vịt",         "🦅 Đại Bàng",    "🦋 Bướm",
    "🐝 Ong",       "🪲 Bọ Cánh Cứng","🦗 Dế",          "🕷️ Nhện",
    "🦂 Bọ Cạp",   "🐊 Cá Sấu",     "🦭 Hải Cẩu",    "🐻 Gấu",
    "🐮 Bò",        "🐷 Lợn",
]

def _get_cookie_manager():
    """CookieManager must be initialized in every run to handle browser communication."""
    import extra_streamlit_components as stx
    if 'cookie_manager' not in st.session_state:
        st.session_state['cookie_manager'] = stx.CookieManager(key="trans_tool_cookies")
    return st.session_state['cookie_manager']

def assign_animal_token() -> str:
    """
    Assign a random animal name that persists in the browser cookie across F5 reloads.
    Resets only when the user clears browser cookies/cache, or the app is redeployed.
    """
    # 1. Fast path: already in session_state this run
    if 'animal_token' in st.session_state:
        return st.session_state['animal_token']

    # 2. Try reading synchronously from browser headers (fixes F5 reset issue)
    try:
        import urllib.parse
        cookies_str = ""
        if hasattr(st, "context") and hasattr(st.context, "headers"):
            cookies_str = st.context.headers.get("Cookie", "") or st.context.headers.get("cookie", "")
        for item in cookies_str.split(";"):
            item = item.strip()
            if item.startswith("trans_animal="):
                val = urllib.parse.unquote(item.split("=", 1)[1])
                if val.startswith('"') and val.endswith('"'): val = val[1:-1]
                if val in ANIMAL_TOKENS:
                    st.session_state['animal_token'] = val
                    return val
    except Exception:
        pass

    # 2.5 Fallback to CookieManager
    try:
        cm = _get_cookie_manager()
        existing = cm.get("trans_animal")
        if existing and existing in ANIMAL_TOKENS:
            st.session_state['animal_token'] = existing
            return existing
    except Exception:
        pass

    # 3. First visit / cookie not set — pick a new animal and persist it
    token = random.choice(ANIMAL_TOKENS)
    st.session_state['animal_token'] = token
    try:
        from datetime import timedelta
        cm = _get_cookie_manager()
        cm.set("trans_animal", token, expires_at=now_gmt7() + timedelta(days=365))
    except Exception:
        pass
    return token


def get_device_type() -> str:
    """Get a simple device type label from the User-Agent header."""
    try:
        ua = st.context.headers.get("User-Agent", "")
        if "Mobile" in ua or "Android" in ua or "iPhone" in ua:
            return "Mobile"
        elif "Tablet" in ua or "iPad" in ua:
            return "Tablet"
        elif ua:
            return "Desktop"
    except Exception:
        pass
    return "Unknown"

def log_action(feature: str, details: str = ""):
    """Append one line to the daily log file. Never crashes the app."""
    if feature == "Truy cập":
        return
    try:
        today_str = now_gmt7().strftime("%Y-%m-%d")
        log_file = os.path.join(LOGS_DIR, f"{today_str}.log")
        token = assign_animal_token()
        device = get_device_type()
        ts = now_gmt7().strftime("%H:%M:%S")
        entry = f"[{today_str} {ts}] | {token:<18} | {device:<8} | {feature:<22} | {details}\n"
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(entry)
    except Exception:
        pass

st.set_page_config(
    page_title="Trans-Tool | AI Novel Translator",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# CHẶN POPUP CLEAR CACHE KHI BẤM CTRL + C HOẶC C
# ============================================================
components.html("""
<script>
(function() {
    try {
        const parentDoc = window.parent.document;
        const parentWin = window.parent;
        if (!parentDoc || parentWin._clearCacheShortcutBlocked) return;
        parentWin._clearCacheShortcutBlocked = true;

        function interceptKey(e) {
            // Khi nhấn phím C (code 67 hoặc key 'c'/'C')
            if (e.key === 'c' || e.key === 'C' || e.keyCode === 67) {
                if (e.ctrlKey || e.metaKey) {
                    // Thao tác Copy (Ctrl+C / Cmd+C):
                    // Chặn ngay lập tức không cho Streamlit Hotkeys bắt được sự kiện này
                    // để KHÔNG bật popup Clear Cache, nhưng KHÔNG gọi preventDefault() để trình duyệt vẫn copy bình thường!
                    e.stopImmediatePropagation();
                    return;
                }
                // Nếu bấm phím C đơn lẻ bên ngoài ô nhập liệu
                const target = e.target;
                const isInput = target && (
                    target.tagName === 'INPUT' ||
                    target.tagName === 'TEXTAREA' ||
                    target.isContentEditable ||
                    (target.closest && target.closest('input, textarea, [contenteditable="true"]'))
                );
                if (!isInput) {
                    // Chặn triệt để shortcut 'C' mở Clear Cache modal của Streamlit
                    e.stopImmediatePropagation();
                    e.preventDefault();
                }
            }
        }

        // Đăng ký ở chế độ CAPTURING (true) để chạy trước mọi event listener của React/Streamlit
        parentWin.addEventListener('keydown', interceptKey, true);
        parentDoc.addEventListener('keydown', interceptKey, true);

        // Lớp bảo vệ bổ sung: Ẩn và tự động đóng modal Clear Cache nếu bằng cách nào đó xuất hiện
        const style = parentDoc.createElement('style');
        style.innerHTML = `
            [data-testid="stClearCacheDialog"],
            div[role="dialog"]:has([data-testid="stClearCacheDialog"]) {
                display: none !important;
                visibility: hidden !important;
                pointer-events: none !important;
            }
        `;
        parentDoc.head.appendChild(style);

        const observer = new MutationObserver(function() {
            const dialog = parentDoc.querySelector('[data-testid="stClearCacheDialog"]');
            if (dialog) {
                const cancelBtn = dialog.querySelector('button');
                if (cancelBtn) cancelBtn.click();
                const parentModal = dialog.closest('[role="dialog"]') || dialog.parentElement;
                if (parentModal) parentModal.style.display = 'none';
            }
        });
        observer.observe(parentDoc.documentElement, { childList: true, subtree: true });
    } catch (err) {}
})();
</script>
""", height=0, width=0)

PATHS = {
    'eng_trans': os.path.join(BASE_DIR, 'input', 'trans', 'eng.txt'),
    'kor_trans': os.path.join(BASE_DIR, 'input', 'trans', 'kor.txt'),
    'vi_qc': os.path.join(BASE_DIR, 'input', 'qc', 'vi_to_qc.txt'),
    'kor_qc': os.path.join(BASE_DIR, 'input', 'qc', 'kor.txt'),
    'eng_qc': os.path.join(BASE_DIR, 'input', 'qc', 'eng.txt'),
    'glossary': os.path.join(BASE_DIR, 'glossary', 'glossary.md'),
    'notes': os.path.join(BASE_DIR, 'glossary', 'personal_notes.md'),
    'output': os.path.join(BASE_DIR, 'output', 'vi_final.txt'),
    'output_prev': os.path.join(BASE_DIR, 'output', 'vi_previous.txt'),
    'qc_report': os.path.join(BASE_DIR, 'output', 'qc_report.txt'),
    'new_terms': os.path.join(BASE_DIR, 'output', 'new_glossary_terms.txt'),
    'qc_diff_dir': os.path.join(BASE_DIR, 'output', 'qc_diff'),
}

HIDE_LOCAL_FILE_OPTION = str(get_env("HIDE_LOCAL_FILE_OPTION")).strip().lower() in ("true", "1", "yes")

# ============================================================
# CUSTOM CSS (Warm Editorial Studio Design System)
# ============================================================
try:
    from ui_theme import (
        inject_editorial_theme,
        render_sidebar_navigation,
        render_slim_topbar,
        render_editorial_page_header,
        render_kpi_strip,
        render_section_header,
    )
except ImportError:
    from scripts.ui_theme import (
        inject_editorial_theme,
        render_sidebar_navigation,
        render_slim_topbar,
        render_editorial_page_header,
        render_kpi_strip,
        render_section_header,
    )

inject_editorial_theme()

# ============================================================
# API KEY ROTATOR + RPD TRACKER
# ============================================================
RPD_COUNTER_FILE = os.path.join(LOGS_DIR, "rpd_counter.json")
@st.cache_resource
def get_rpd_lock():
    return threading.Lock()

_rpd_lock = get_rpd_lock()

# RPD limits for each model per API key
RPD_LIMITS = {
    # "gemini-2.5-flash": 1500,
    "gemini-3.8-flash": 1500,
    "gemini-3.6-flash": 1500,
    "gemini-3-flash-preview": 1500,
    "gemini-3.5-flash-lite": 2000,
    "gemini-3.1-flash-lite": 2000,
    "gemini-flash-lite-latest": 2000,
}

def _load_rpd_counter() -> dict:
    """Load today's request counts from JSON file."""
    today = now_gmt7().strftime("%Y-%m-%d")
    try:
        if os.path.exists(RPD_COUNTER_FILE):
            with open(RPD_COUNTER_FILE, 'r') as f:
                data = json.load(f)
            if data.get('date') == today:
                return data
    except Exception:
        pass
    return {'date': today, 'counts': {}}

def _save_rpd_counter(data: dict):
    try:
        with open(RPD_COUNTER_FILE, 'w') as f:
            json.dump(data, f)
    except Exception:
        pass

def increment_rpd(key_idx: int, model: str):
    """Increment request count for key_idx and model. Thread-safe."""
    with _rpd_lock:
        data = _load_rpd_counter()
        k = f"{key_idx}_{model}"
        data['counts'][k] = data['counts'].get(k, 0) + 1
        _save_rpd_counter(data)

def increment_rpd_to_limit(key_idx: int, model: str, limit: int):
    """Set request count to limit to mark it as exhausted. Thread-safe."""
    with _rpd_lock:
        data = _load_rpd_counter()
        k = f"{key_idx}_{model}"
        data['counts'][k] = max(data['counts'].get(k, 0), limit)
        _save_rpd_counter(data)

def get_rpd_counts() -> dict:
    """Return counts dict for today."""
    with _rpd_lock:
        return _load_rpd_counter().get('counts', {})


class GeminiKeyRotator:
    """Thread-safe multi-key rotator with per-model RPD awareness."""
    def __init__(self, clients: list):
        self._clients = clients
        self._idx = 0
        self._lock = threading.Lock()
        self._blacklisted = set() # Store indices of permanently failed keys (e.g. leaked)

    @property
    def current(self):
        return self._clients[self._idx]

    @property
    def current_idx(self):
        return self._idx

    @property
    def total(self):
        return len(self._clients)

    def is_near_limit(self, idx: int, model: str, threshold: float = 0.95) -> bool:
        """True if key has used >= threshold of its RPD for the target model."""
        lim = RPD_LIMITS.get(model, 20)
        used = get_rpd_counts().get(f"{idx}_{model}", 0)
        return used >= lim * threshold

    def rotate(self, model: str, reason: str = ""):
        """Rotate to next key. Skips keys near RPD limit or blacklisted."""
        with self._lock:
            original = self._idx
            for _ in range(self.total):
                self._idx = (self._idx + 1) % self.total
                if self._idx not in self._blacklisted and not self.is_near_limit(self._idx, model):
                    break
                if self._idx == original:
                    break  # all exhausted or blacklisted, stay
        return self._idx
        
    def blacklist(self, idx: int):
        """Permanently disable a key for this session (e.g. 403 Leaked)."""
        with self._lock:
            self._blacklisted.add(idx)

    def mark_exhausted(self, idx: int, model: str):
        """Set request count in RPD file to the limit so it's skipped for this model."""
        lim = RPD_LIMITS.get(model, 20)
        increment_rpd_to_limit(idx, model, lim)

    def is_exhausted(self, model: str, threshold: float = 0.95) -> bool:
        """True if ALL keys have reached their RPD limit for this model."""
        with self._lock:
            for idx in range(self.total):
                if not self.is_near_limit(idx, model, threshold):
                    return False
        return True

    def ensure_best_key(self, model: str):
        """Before a call, proactively switch if current key is near limit."""
        with self._lock:
            if self.is_near_limit(self._idx, model) and self.total > 1:
                original = self._idx
                for _ in range(self.total):
                    self._idx = (self._idx + 1) % self.total
                    if not self.is_near_limit(self._idx, model):
                        break
                    if self._idx == original:
                        break

    def acquire_client(self, model: str, advance: bool = True):
        """Thread-safely pick a healthy key (round-robin when advance=True) and return (client, idx)."""
        with self._lock:
            if self.total > 1 and (advance or self._idx in self._blacklisted or self.is_near_limit(self._idx, model)):
                original = self._idx
                for _ in range(self.total):
                    self._idx = (self._idx + 1) % self.total
                    if self._idx not in self._blacklisted and not self.is_near_limit(self._idx, model):
                        break
                    if self._idx == original:
                        break
            return self._clients[self._idx], self._idx

@st.cache_resource
def init_rotator():
    import json
    from google import genai
    keys = []
    i = 1
    while True:
        key = get_env(f"GEMINI_API_KEY_{i}") or (get_env("GEMINI_API_KEY") if i == 1 else None)
        if not key or key.strip() == "":
            break
        keys.append(key.strip())
        i += 1
        if i > 20:
            break
    if not keys:
        return None
    clients = [genai.Client(api_key=k) for k in keys]
    return GeminiKeyRotator(clients)

rotator = init_rotator()
client = rotator.current if rotator else None  # kept for backward compat

# ============================================================
# UTILITY FUNCTIONS
# ============================================================
def load_file(path, default=""):
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    return default

def save_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

def get_real_lan_ip() -> str:
    """Detect the true local LAN IP address, prioritizing actual Wi-Fi/Ethernet adapters over virtual VPNs (OpenVPN/WSL/VMware)."""
    import socket
    candidates = []
    try:
        hostname = socket.gethostname()
        for item in socket.getaddrinfo(hostname, None):
            if item[0] == socket.AF_INET:
                ip = item[4][0]
                if not ip.startswith('127.') and not ip.startswith('169.254.'):
                    candidates.append(ip)
    except Exception:
        pass

    # Priority 1: 192.168.x.x (standard home/office Wi-Fi or Ethernet LAN)
    lan_192 = [ip for ip in candidates if ip.startswith('192.168.')]
    if lan_192:
        return lan_192[0]

    # Priority 2: 10.x.x.x
    lan_10 = [ip for ip in candidates if ip.startswith('10.')]
    if lan_10:
        return lan_10[0]

    # Priority 3: 172.16-31.x.x
    for ip in candidates:
        parts = ip.split('.')
        if len(parts) == 4 and parts[0] == '172' and parts[1].isdigit() and 16 <= int(parts[1]) <= 31:
            return ip

    # Priority 4: socket connect test (fallback)
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        sock_ip = s.getsockname()[0]
        s.close()
        if sock_ip and not sock_ip.startswith("127.") and not sock_ip.startswith("169.254."):
            return sock_ip
    except Exception:
        pass

    if candidates:
        return candidates[0]
    return "localhost"

def na_slugify(title: str) -> str:
    """Slugify Vietnamese or standard text for file names."""
    import re
    s = title.strip().lower()
    s = re.sub(r'[^\w\s-]', '', s)
    s = re.sub(r'[\s_-]+', '-', s)
    return s[:48] or 'novel'

def na_find_existing_epub(slug: str, title: str = "") -> tuple[str, str] | None:
    """Find existing EPUB on disk for a project. Returns (full_path, filename) or None."""
    output_dir = os.path.join(BASE_DIR, 'output', 'epub')
    scripts_static = os.path.join(BASE_DIR, 'scripts', 'static', 'epub')
    if not os.path.exists(output_dir):
        return None

    # Check 1: expected title slug
    if title:
        expected = f"{na_slugify(title)}.epub"
        for d in [output_dir, scripts_static]:
            p = os.path.join(d, expected)
            if os.path.exists(p):
                return p, expected

    # Check 2: slug.epub
    expected_slug = f"{slug}.epub"
    for d in [output_dir, scripts_static]:
        p = os.path.join(d, expected_slug)
        if os.path.exists(p):
            return p, expected_slug

    # Check 3: search for partial match in output_dir
    files = [f for f in os.listdir(output_dir) if f.lower().endswith('.epub')]
    clean_slug = slug.strip().lower()
    for f in files:
        f_lower = f.lower()
        if f_lower.startswith(clean_slug) or clean_slug in f_lower:
            return os.path.join(output_dir, f), f
    if title:
        slug_title = na_slugify(title)[:24]
        for f in files:
            if slug_title in f.lower():
                return os.path.join(output_dir, f), f

    # Check 4: check project dir itself (e.g. novel_projects/<slug>/*.epub)
    proj_dir = os.path.join(BASE_DIR, 'novel_projects', slug)
    if os.path.exists(proj_dir):
        p_epubs = [f for f in os.listdir(proj_dir) if f.lower().endswith('.epub')]
        if p_epubs:
            p_epubs.sort(key=lambda x: os.path.getmtime(os.path.join(proj_dir, x)), reverse=True)
            best_f = p_epubs[0]
            best_p = os.path.join(proj_dir, best_f)
            try:
                dest = os.path.join(output_dir, best_f)
                if not os.path.exists(dest):
                    shutil.copy2(best_p, dest)
                return dest, best_f
            except Exception:
                return best_p, best_f

    return None

@st.cache_resource
def start_global_epub_server():
    """Start a lightweight background HTTP + OPDS 1.2 server on port 8088 to serve EPUB files."""
    from epub_opds_server import start_epub_opds_server
    output_dir = os.path.join(BASE_DIR, 'output', 'epub')
    return start_epub_opds_server(output_dir)

EPUB_SERVER_PORT = start_global_epub_server()

def na_save_and_get_epub_download_info(filename: str, epub_bytes: bytes = None) -> dict:
    """Save EPUB bytes to output/epub, scripts/static/epub & static/epub directories and generate LAN / WAN download links & QR Code."""
    import urllib.parse
    safe_filename = filename if filename.lower().endswith('.epub') else f"{filename}.epub"
    
    output_dir = os.path.join(BASE_DIR, 'output', 'epub')
    scripts_static_dir = os.path.join(BASE_DIR, 'scripts', 'static', 'epub')
    root_static_dir = os.path.join(BASE_DIR, 'static', 'epub')
    
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(scripts_static_dir, exist_ok=True)
    os.makedirs(root_static_dir, exist_ok=True)
    
    output_path = os.path.join(output_dir, safe_filename)
    scripts_static_path = os.path.join(scripts_static_dir, safe_filename)
    root_static_path = os.path.join(root_static_dir, safe_filename)
    
    if epub_bytes is not None:
        for p in [output_path, scripts_static_path, root_static_path]:
            try:
                with open(p, 'wb') as f:
                    f.write(epub_bytes)
            except Exception:
                pass
    else:
        # If epub_bytes not provided, locate existing file from any directory and sync
        for src in [output_path, scripts_static_path, root_static_path]:
            if os.path.exists(src):
                try:
                    with open(src, 'rb') as f:
                        epub_bytes = f.read()
                    break
                except Exception:
                    pass
        if epub_bytes is not None:
            for p in [output_path, scripts_static_path, root_static_path]:
                if not os.path.exists(p):
                    try:
                        with open(p, 'wb') as f:
                            f.write(epub_bytes)
                    except Exception:
                        pass
        
    local_ip = get_real_lan_ip()
        
    encoded_name = urllib.parse.quote(safe_filename)
    lan_url = f"http://{local_ip}:{EPUB_SERVER_PORT}/{encoded_name}"
    local_url = f"http://localhost:{EPUB_SERVER_PORT}/{encoded_name}"
    opds_url = f"http://{local_ip}:{EPUB_SERVER_PORT}/opds"
    eink_url = f"http://{local_ip}:{EPUB_SERVER_PORT}/"
    streamlit_lan_url = f"http://{local_ip}:8501/app/static/epub/{encoded_name}"
    streamlit_local_url = f"http://localhost:8501/app/static/epub/{encoded_name}"
    static_rel_url = f"app/static/epub/{encoded_name}"
    qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=180x180&data={lan_url}"
    
    return {
        'filename': safe_filename,
        'static_path': scripts_static_path,
        'output_path': output_path,
        'lan_url': lan_url,
        'local_url': local_url,
        'opds_url': opds_url,
        'eink_url': eink_url,
        'streamlit_lan_url': streamlit_lan_url,
        'streamlit_local_url': streamlit_local_url,
        'static_rel_url': static_rel_url,
        'qr_url': qr_url,
        'local_ip': local_ip,
        'port': EPUB_SERVER_PORT,
        'bytes': epub_bytes
    }

def render_epub_3rd_party_download(info: dict):
    if not info:
        return
    with st.expander("🌐 Link Tải Trực Tiếp & Cho Thiết Bị Khác (KOReader OPDS / LAN / QR Code)", expanded=True):
        st.markdown("Bạn có thể tải trực tiếp file EPUB bằng các đường link dưới đây, quét mã QR, hoặc add **OPDS Catalog** vào KOReader:")
        c_link, c_qr = st.columns([3, 1])
        with c_link:
            if info.get('opds_url'):
                st.markdown("**📚 Thư Viện OPDS cho KOReader (Add 1 lần, tự cập nhật mọi truyện mới):**")
                st.code(info['opds_url'], language=None)
            if info.get('eink_url'):
                st.markdown(f"**📖 Trang Danh Sách E-Ink (Mở trên trình duyệt máy đọc sách):** `{info['eink_url']}`")
            st.markdown(f"**🔗 Link Tải Trực Tiếp (Mạng LAN & Thiết bị cùng Wifi):**")
            st.markdown(f"👉 **[📥 Bấm vào đây để tải trực tiếp file EPUB qua LAN]({info['lan_url']})**")
            st.code(info['lan_url'], language=None)
            
            st.markdown(f"**🔗 Link Dự Phòng (Streamlit Web Server):**")
            st.markdown(f"👉 **[📥 Bấm vào đây để tải qua Streamlit Server]({info['streamlit_lan_url']})**")
            st.code(info['streamlit_lan_url'], language=None)
            
            if info.get('local_url'):
                st.markdown(f"**💻 Link Localhost (Dành cho trình duyệt máy này):**")
                st.markdown(f"👉 **[📥 Bấm vào đây để tải qua Localhost]({info['local_url']})**")
                st.code(info['local_url'], language=None)
                
            st.caption(f"📁 **File đã lưu tại**: `{info['output_path']}`")
        
        with c_qr:
            st.markdown("**📱 Quét QR Tải Về:**")
            st.image(info['qr_url'], width=140, caption="Quét bằng Điện thoại")

def na_push_epub_to_sync(filename: str, epub_bytes: bytes = None) -> str:
    """Copy or write an EPUB file into output/epub_sync for Syncthing."""
    safe_filename = os.path.basename(filename if filename.lower().endswith('.epub') else f"{filename}.epub")
    sync_dir = os.path.join(BASE_DIR, 'output', 'epub_sync')
    os.makedirs(sync_dir, exist_ok=True)
    dest_path = os.path.join(sync_dir, safe_filename)
    if epub_bytes is not None:
        with open(dest_path, 'wb') as f:
            f.write(epub_bytes)
    else:
        src_path = os.path.join(BASE_DIR, 'output', 'epub', safe_filename)
        if os.path.exists(src_path):
            shutil.copy2(src_path, dest_path)
    return dest_path


def na_load_adb_config() -> dict:
    cfg_path = os.path.join(BASE_DIR, 'data', 'adb_config.json')
    default_cfg = {'wifi_ip': '', 'remote_dir': '/sdcard/Books'}
    if os.path.exists(cfg_path):
        try:
            with open(cfg_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if isinstance(data, dict):
                default_cfg.update({k: v for k, v in data.items() if v is not None})
        except Exception:
            pass
    return default_cfg


def na_save_adb_config(wifi_ip: str = '', remote_dir: str = '/sdcard/Books'):
    cfg_path = os.path.join(BASE_DIR, 'data', 'adb_config.json')
    os.makedirs(os.path.dirname(cfg_path), exist_ok=True)
    with open(cfg_path, 'w', encoding='utf-8') as f:
        json.dump({'wifi_ip': wifi_ip.strip(), 'remote_dir': (remote_dir or '/sdcard/Books').strip()}, f, ensure_ascii=False, indent=2)


def na_find_adb_executable() -> str | None:
    import glob
    found = shutil.which('adb')
    if found:
        return found
    local_app = os.environ.get('LOCALAPPDATA', '')
    candidates = [
        os.path.join(local_app, 'Microsoft', 'WinGet', 'Links', 'adb.exe'),
        r'C:\platform-tools\adb.exe',
        os.path.join(local_app, 'Android', 'Sdk', 'platform-tools', 'adb.exe'),
    ]
    candidates.extend(glob.glob(os.path.join(local_app, 'Microsoft', 'WinGet', 'Packages', 'Google.PlatformTools*', 'platform-tools', 'adb.exe')))
    for c in candidates:
        if c and os.path.exists(c):
            return c
    return None


def na_get_adb_connected_devices(adb_exe: str) -> list[str]:
    import subprocess
    res = subprocess.run([adb_exe, 'devices'], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=10)
    devices = []
    for line in (res.stdout or '').splitlines()[1:]:
        parts = line.strip().split()
        if len(parts) >= 2 and parts[1] == 'device':
            devices.append(parts[0])
    return devices


def na_send_epub_adb(filename: str, epub_bytes: bytes = None) -> tuple[bool, str]:
    """Push an EPUB file directly to an Android e-reader via ADB (USB or Wi-Fi)."""
    import subprocess
    adb_exe = na_find_adb_executable()
    if not adb_exe:
        return False, "Chưa tìm thấy adb.exe. Hãy cài Google.PlatformTools."

    safe_filename = os.path.basename(filename if filename.lower().endswith('.epub') else f"{filename}.epub")
    epub_dir = os.path.join(BASE_DIR, 'output', 'epub')
    os.makedirs(epub_dir, exist_ok=True)
    target_path = os.path.join(epub_dir, safe_filename)
    if not os.path.exists(target_path) and epub_bytes is not None:
        with open(target_path, 'wb') as f:
            f.write(epub_bytes)
    if not os.path.exists(target_path):
        return False, f"Không tìm thấy file {safe_filename}"

    cfg = na_load_adb_config()
    remote_dir = (cfg.get('remote_dir') or '/sdcard/Books').rstrip('/')
    wifi_ip = (cfg.get('wifi_ip') or '').strip()

    try:
        devices = na_get_adb_connected_devices(adb_exe)
        if not devices and wifi_ip:
            addr = wifi_ip if ':' in wifi_ip else f"{wifi_ip}:5555"
            subprocess.run([adb_exe, 'connect', addr], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=10)
            devices = na_get_adb_connected_devices(adb_exe)

        if not devices:
            return False, "Chưa có thiết bị ADB nào kết nối. Hãy cắm cáp USB (bật USB Debugging) hoặc nhập IP Wi-Fi ADB trong phần cấu hình."

        dev = devices[0]
        subprocess.run([adb_exe, '-s', dev, 'shell', 'mkdir', '-p', remote_dir], capture_output=True, text=True, timeout=10)
        remote_path = f"{remote_dir}/{safe_filename}"
        push_res = subprocess.run(
            [adb_exe, '-s', dev, 'push', target_path, remote_path],
            capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60
        )
        if push_res.returncode == 0:
            return True, f"Đã đẩy xong `{safe_filename}` vào `{remote_dir}/` trên `{dev}`!"
        err_msg = (push_res.stderr or push_res.stdout or 'Lỗi adb push').strip()
        return False, err_msg
    except Exception as e:
        return False, str(e)


def na_send_epub_bluetooth(filename: str, epub_bytes: bytes = None) -> tuple[bool, str]:
    """Ensure EPUB exists in output/epub and launch Windows Bluetooth File Transfer (fsquirt -send)."""
    import subprocess
    safe_filename = os.path.basename(filename if filename.lower().endswith('.epub') else f"{filename}.epub")
    epub_dir = os.path.join(BASE_DIR, 'output', 'epub')
    os.makedirs(epub_dir, exist_ok=True)
    target_path = os.path.join(epub_dir, safe_filename)
    if not os.path.exists(target_path) and epub_bytes is not None:
        with open(target_path, 'wb') as f:
            f.write(epub_bytes)
    if os.name != 'nt':
        return False, "Tính năng fsquirt Bluetooth chỉ hỗ trợ trên Windows."
    fsquirt_path = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'System32', 'fsquirt.exe')
    if not os.path.exists(fsquirt_path):
        fsquirt_path = 'fsquirt.exe'
    try:
        subprocess.Popen([fsquirt_path, '-send', target_path])
        return True, target_path
    except Exception as e:
        return False, str(e)


def render_epub_download_box(filename: str, epub_bytes: bytes, info: dict, key_prefix: str = "epub"):
    """Hiển thị khối download hoàn chỉnh với nút tải, nút gửi Syncthing, Bluetooth, link LAN và QR code."""
    if not info:
        return
    if not epub_bytes and info.get('bytes'):
        epub_bytes = info['bytes']
    if not epub_bytes:
        return
    size_mb = len(epub_bytes) / (1024 * 1024)
    lan_url = info.get('lan_url', '')
    local_url = info.get('local_url', '')
    safe_fname = os.path.basename(filename if filename.lower().endswith('.epub') else f"{filename}.epub")
    sync_path = os.path.join(BASE_DIR, 'output', 'epub_sync', safe_fname)
    already_synced = os.path.exists(sync_path)
    
    c_btn1, c_btn2, c_btn3, c_btn4, c_btn5, c_btn6 = st.columns([1.25, 1.0, 0.95, 0.85, 0.75, 0.75])
    with c_btn1:
        st.download_button(
            label=f"📥 Tải Về Máy ({size_mb:.2f} MB)",
            data=epub_bytes,
            file_name=filename,
            mime="application/epub+zip",
            type="primary",
            use_container_width=True,
            key=f"{key_prefix}_dl_btn"
        )
    with c_btn2:
        sync_label = "🔄 Cập nhật Sync" if already_synced else "📤 Gửi Sync"
        if st.button(
            sync_label,
            key=f"{key_prefix}_sync_btn",
            help="Chép file EPUB vào output/epub_sync để Syncthing tự đẩy sang máy đọc sách",
            use_container_width=True,
        ):
            saved_sync = na_push_epub_to_sync(safe_fname, epub_bytes)
            st.toast(f"✅ Đã đẩy vào thư mục Sync: {safe_fname}")
            st.success(f"✅ Đã đưa vào `output/epub_sync/{safe_fname}` — Syncthing sẽ tự đồng bộ sang máy đọc sách!")
    with c_btn3:
        if st.button(
            "📶 Bluetooth",
            key=f"{key_prefix}_bt_btn",
            help="Mở Windows Bluetooth File Transfer và nạp sẵn file EPUB để gửi sang máy đọc sách",
            use_container_width=True,
        ):
            ok_bt, msg_bt = na_send_epub_bluetooth(safe_fname, epub_bytes)
            if ok_bt:
                st.toast(f"📶 Đã mở Bluetooth gửi: {safe_fname}", icon="📶")
            else:
                st.error(f"❌ Không mở được Bluetooth: {msg_bt}")
    with c_btn4:
        if st.button(
            "📲 ADB",
            key=f"{key_prefix}_adb_btn",
            help="Đẩy thẳng file EPUB sang máy đọc sách Android qua ADB (USB hoặc Wi-Fi)",
            use_container_width=True,
        ):
            ok_adb, msg_adb = na_send_epub_adb(safe_fname, epub_bytes)
            if ok_adb:
                st.toast(f"📲 {msg_adb}", icon="📲")
                st.success(f"📲 {msg_adb}")
            else:
                st.error(f"❌ ADB: {msg_adb}")
    with c_btn5:
        if lan_url:
            st.link_button(
                label="🔗 LAN",
                url=lan_url,
                help="Mở link tải trực tiếp qua mạng LAN (hỗ trợ điện thoại, iPad, Kindle cùng Wifi)",
                use_container_width=True
            )
    with c_btn6:
        if local_url:
            st.link_button(
                label="💻 Local",
                url=local_url,
                help="Mở link tải trực tiếp trên máy hiện tại",
                use_container_width=True
            )
            
    if lan_url:
        st.markdown("**🔗 Link Tải Trực Tiếp File EPUB (Mạng LAN):**")
        st.code(lan_url, language=None)
        
    render_epub_3rd_party_download(info)

_INVALID_MODELS_LOCK = threading.Lock()
_INVALID_MODELS = set()


def _get_invalid_models() -> set:
    with _INVALID_MODELS_LOCK:
        mods = set(_INVALID_MODELS)
    try:
        if 'invalid_models' in st.session_state:
            mods |= set(st.session_state['invalid_models'])
    except Exception:
        pass
    return mods


def _add_invalid_model(model: str):
    with _INVALID_MODELS_LOCK:
        _INVALID_MODELS.add(model)
    try:
        if 'invalid_models' not in st.session_state:
            st.session_state['invalid_models'] = set()
        st.session_state['invalid_models'].add(model)
    except Exception:
        pass


def generate_with_retry(model, contents, system_instruction, status_w=None, retries=8, temp=0.3, max_output_tokens=None):
    from google.genai import types
    
    # Cấu hình bỏ qua bộ lọc an toàn để tránh bị AI từ chối dịch truyện tranh
    safety_settings = [
        types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="BLOCK_NONE"),
        types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="BLOCK_NONE"),
        types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="BLOCK_NONE"),
        types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="BLOCK_NONE"),
    ]
    
    config_kwargs = {
        "system_instruction": system_instruction,
        "temperature": temp,
        "safety_settings": safety_settings,
    }
    if max_output_tokens is not None:
        config_kwargs["max_output_tokens"] = max_output_tokens
    config = types.GenerateContentConfig(**config_kwargs)
    
    # Chuỗi dự phòng thông minh (Waterfall)
    model_chain = [
        "gemini-3.8-flash",
        "gemini-3.6-flash",
        "gemini-3-flash-preview",
        "gemini-3.5-flash-lite",
        "gemini-3.1-flash-lite",
        "gemini-flash-lite-latest",
        "gemini-2.5-flash-lite",
    ]
    invalid_mods = _get_invalid_models()
    
    if model in invalid_mods or (rotator and rotator.is_exhausted(model)):
        for fallback in model_chain:
            if fallback not in invalid_mods and (not rotator or not rotator.is_exhausted(fallback)):
                if status_w and model != fallback:
                    status_w.warning(f"⚠️ `{model}` hết lượt hoặc không khả dụng! Chuyển sang `{fallback}`.")
                model = fallback
                break

    for i in range(retries):
        if rotator:
            invalid_mods = _get_invalid_models()
            if model in invalid_mods or rotator.is_exhausted(model):
                for fallback in model_chain:
                    if fallback not in invalid_mods and not rotator.is_exhausted(fallback):
                        if status_w and model != fallback:
                            status_w.warning(f"⚠️ `{model}` không khả dụng! Chuyển sang `{fallback}`.")
                        model = fallback
                        break
            active_client, key_idx = rotator.acquire_client(model, advance=True)
        else:
            return ""

        key_label = f"Key {key_idx + 1}"
        try:
            resp = active_client.models.generate_content(model=model, contents=contents, config=config)
            if resp and resp.text:
                increment_rpd(key_idx, model)
                return resp.text
            
            # Nếu không có text, có thể do bị chặn bởi lý do khác (finish_reason)
            if status_w: status_w.warning(f"⚠️ [{key_label}] AI không trả về text (Lần {i+1}). Đang thử lại...")
            time.sleep(2)
        except Exception as e:
            err_str = str(e)
            if "leaked" in err_str.lower() or "permission_denied" in err_str.lower() or "403" in err_str:
                # Bảo vệ chống lỗi Cache: Chỉ gọi blacklist nếu object đã được cập nhật
                if rotator and hasattr(rotator, 'blacklist'):
                    rotator.blacklist(key_idx)
                
                if rotator.total > 1:
                    new_idx = rotator.rotate(model)
                    if status_w: status_w.error(f"☠️ [{key_label}] Key bị khóa (Leaked)! Đã loại bỏ. Đang dùng Key {new_idx+1}...")
                else:
                    if status_w: status_w.error(f"☠️ [{key_label}] Key duy nhất đã bị khóa! Hãy thay Key mới.")
                    return ""
            elif "404" in err_str or "not_found" in err_str.lower() or "no longer available" in err_str.lower():
                # Model không còn tồn tại / 404, đưa vào danh sách đen để không bao giờ retry/switch lại model này
                _add_invalid_model(model)
                invalid_mods = _get_invalid_models()
                available = [m for m in model_chain if m not in invalid_mods]
                if not available:
                    if status_w: status_w.error(f"❌ Không có model Gemini nào khả dụng!")
                    return ""
                next_model = available[0]
                for m in available:
                    if rotator and not rotator.is_exhausted(m):
                        next_model = m
                        break
                if status_w:
                    status_w.warning(f"⚠️ Model `{model}` không còn khả dụng (404). Tự động chuyển sang `{next_model}`...")
                model = next_model
                time.sleep(1)
            elif "429" in err_str or "503" in err_str or "unavailable" in err_str.lower() or "quota" in err_str.lower() or "resource_exhausted" in err_str.lower():
                # Mark this key/model as exhausted if it's a quota / resource exhausted error
                if rotator and hasattr(rotator, 'mark_exhausted'):
                    if "quota" in err_str.lower() or "429" in err_str or "resource_exhausted" in err_str.lower():
                        rotator.mark_exhausted(key_idx, model)
                
                # Chuyển đổi model thông minh khi bị 503 quá tải hoặc hết quota
                if "503" in err_str or "unavailable" in err_str.lower() or (rotator and rotator.is_exhausted(model)) or i >= 1:
                    invalid_mods = _get_invalid_models()
                    available = [m for m in model_chain if m != model and m not in invalid_mods]
                    if available:
                        next_model = available[0]
                        for m in available:
                            if not rotator or not rotator.is_exhausted(m):
                                next_model = m
                                break
                        if status_w and model != next_model:
                            status_w.warning(f"⚠️ Model `{model}` gặp lỗi quá tải (503/429). Tự động chuyển sang `{next_model}`...")
                        model = next_model

                if rotator and rotator.total > 1:
                    new_idx = rotator.rotate(model)
                    if status_w:
                        status_w.warning(f"⚠️ [{key_label}] Server quá tải hoặc Hết lượt (503/429)! Đổi sang Key {new_idx + 1}... (Lần {i+1})")
                    time.sleep(2)
                else:
                    if status_w: status_w.warning(f"⚠️ Server Google đang quá tải. Đang thử lại với `{model}`... (Lần {i+1})")
                    time.sleep(2)
            elif "safety" in err_str.lower():
                if status_w: status_w.warning(f"⚠️ [{key_label}] Nội dung bị lọc an toàn. Đang thử lại với cấu hình khác...")
                time.sleep(2)
            else:
                if status_w: status_w.error(f"❌ Lỗi API [{key_label}]: {err_str}")
                time.sleep(4)
    return ""

def optimize_image_for_api(img, max_dimension=3500):
    """
    Giảm kích thước ảnh và convert sang định dạng tối ưu để tránh lỗi payload/rate limit
    nhưng vẫn giữ độ nét tương đối cho OCR.
    """
    import PIL.Image, PIL.ImageEnhance
    import io
    
    # Chỉ xử lý nếu ảnh tồn tại và là loại hình ảnh
    if not isinstance(img, PIL.Image.Image):
        return img
        
    # Chuyển đổi sang RGB nếu đang ở định dạng có alpha (RGBA/P)
    if img.mode in ('RGBA', 'P'):
        img = img.convert('RGB')
        
    # --- Cải thiện chất lượng ảnh cho OCR ---
    # 1. Tăng độ tương phản để chữ đen trên nền trắng rõ hơn
    enhancer = PIL.ImageEnhance.Contrast(img)
    img = enhancer.enhance(1.2)
    # 2. Tăng độ sắc nét để các nét chữ rời rạc dễ nhận diện hơn
    enhancer = PIL.ImageEnhance.Sharpness(img)
    img = enhancer.enhance(1.5)

    # Resize thông minh cho Manhwa: Giữ Width khoảng 1000-1200px, Height <= 4800px để tránh downscale mờ chữ
    max_w = 1200
    max_h = 4800
    width, height = img.size
    if width > max_w or height > max_h:
        ratio = min(max_w / width, max_h / height)
        new_width = int(width * ratio)
        new_height = int(height * ratio)
        img = img.resize((new_width, new_height), PIL.Image.Resampling.LANCZOS)
    
    # Save qua bộ nhớ đệm
    img_byte_arr = io.BytesIO()
    # Lưu dưới chuẩn chất lượng JPEG sắc nét (92) để nét chữ không bị nhiễu hạt
    img.save(img_byte_arr, format='JPEG', quality=92)
    
    # Load lại ảnh nhẹ từ bytes
    img_byte_arr.seek(0)
    optimized_img = PIL.Image.open(img_byte_arr)
    return optimized_img

def find_smart_cut_y(img, target_y, search_range=500):
    """
    Tìm điểm cắt thông minh (Smart Gutter Cut) tại khoảng trống trắng/đen giữa các khung tranh.
    """
    import numpy as np

    w, h = img.size
    min_y = max(0, target_y - search_range)
    max_y = min(h - 1, target_y + 100)

    if min_y >= max_y:
        return target_y, False

    crop = img.crop((0, min_y, w, max_y)).convert('L')
    arr = np.array(crop, dtype=np.float32)

    # Tính độ biến thiên pixel và giá trị trung bình theo từng hàng ngang
    row_stds = np.std(arr, axis=1)
    row_means = np.mean(arr, axis=1)

    # Gutter chuẩn webtoon: nền trắng (mean > 220) hoặc nền đen (mean < 35) có độ biến thiên rất thấp (std < 6)
    is_white_gutter = (row_stds < 6.0) & (row_means > 220.0)
    is_black_gutter = (row_stds < 6.0) & (row_means < 35.0)
    is_gutter_row = is_white_gutter | is_black_gutter

    def _find_longest_block(mask):
        best_start = -1
        best_len = 0
        cur_start = -1
        cur_len = 0
        for idx, val in enumerate(mask):
            if val:
                if cur_start == -1:
                    cur_start = idx
                    cur_len = 1
                else:
                    cur_len += 1
            else:
                if cur_len > best_len:
                    best_len = cur_len
                    best_start = cur_start
                cur_start = -1
                cur_len = 0
        if cur_len > best_len:
            best_len = cur_len
            best_start = cur_start
        return best_start, best_len

    # Ưu tiên 1: Gutter trắng hoặc đen chuẩn của webtoon
    best_start, best_len = _find_longest_block(is_gutter_row)
    if best_len >= 8:
        mid_idx = best_start + best_len // 2
        return int(min_y + mid_idx), True

    # Ưu tiên 2: Bất kỳ hàng nào có màu đồng nhất (std < 5.0)
    any_solid_row = row_stds < 5.0
    best_start, best_len = _find_longest_block(any_solid_row)
    if best_len >= 8:
        mid_idx = best_start + best_len // 2
        return int(min_y + mid_idx), True

    # Ưu tiên 3: Chọn hàng có độ biến thiên nhỏ nhất gần target_y
    best_row = int(np.argmin(row_stds))
    return int(min_y + best_row), False

def split_long_image(img, max_h=2400, overlap=150):
    """
    Tự động cắt ảnh dài thành các phần nhỏ hơn (~2400px) bằng Smart Gutter Detection
    để không bị đứt hoặc mất nội dung/bóng thoại ở đường cắt.
    """
    w, h = img.size
    if h <= max_h:
        return [img]

    parts = []
    y = 0
    while y < h:
        target_end = y + max_h
        if target_end >= h:
            parts.append(img.crop((0, y, w, h)))
            break

        cut_y, is_clean = find_smart_cut_y(img, target_end, search_range=500)
        if cut_y <= y + 800:
            cut_y = target_end

        parts.append(img.crop((0, y, w, cut_y)))

        if is_clean:
            y = cut_y
        else:
            y = max(y + 1, cut_y - overlap)

    return parts

def render_diff_html(text1, text2):
    """Render unified diff as colored HTML."""
    lines1 = text1.splitlines()
    lines2 = text2.splitlines()
    diff_lines = list(difflib.unified_diff(lines1, lines2, fromfile="Bản cũ", tofile="Bản mới", lineterm=""))
    if not diff_lines:
        return '<div style="text-align:center;color:#51cf66;padding:2rem;font-size:1.1rem;">✅ Hai bản giống nhau hoàn toàn!</div>'
    html = ['<div class="diff-container">']
    for line in diff_lines:
        esc = html_lib.escape(line)
        if line.startswith('+++') or line.startswith('---'):
            html.append(f'<div class="diff-info">{esc}</div>')
        elif line.startswith('+'):
            html.append(f'<div class="diff-add">{esc}</div>')
        elif line.startswith('-'):
            html.append(f'<div class="diff-del">{esc}</div>')
        elif line.startswith('@@'):
            html.append(f'<div class="diff-info">{esc}</div>')
        else:
            html.append(f'<div class="diff-ctx">{esc}</div>')
    html.append('</div>')
    return '\n'.join(html)

def compute_diff_stats(text1, text2):
    sm = difflib.SequenceMatcher(None, text1.splitlines(), text2.splitlines())
    added = deleted = changed = 0
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'insert': added += j2 - j1
        elif op == 'delete': deleted += i2 - i1
        elif op == 'replace': changed += max(i2 - i1, j2 - j1)
    return added, deleted, changed

@st.cache_data
def build_highlight_pattern(gl_text, notes_text):
    import re
    terms = set()
    for text in [gl_text, notes_text]:
        if not text: continue
        for line in text.splitlines():
            line = line.strip()
            if not line.startswith('-'): continue
            if '->' in line:
                parts = line.split('->')
                term_part = parts[-1].split('/')[0].strip() # in case of multiple with /
                if term_part: terms.add(term_part)
            else:
                m = re.match(r'- ([A-Za-z0-9\s\w]+)(?:[\(\[]|$)', line)
                if m:
                    name = m.group(1).strip()
                    if name and len(name) > 2: terms.add(name)
                    
    # Only keep terms with length >= 3 to avoid matching common short words
    valid_terms = [re.escape(t) for t in terms if len(t) >= 3]
    valid_terms.sort(key=len, reverse=True) # Sort longest first to prioritize exact full names
    if not valid_terms: return None
    
    # Word boundary doesn't always work perfectly with unicode if not re.UNICODE
    # But Python 3 re defaults to unicode. Using `\b` is generally fine.
    pattern_str = r'\b(' + '|'.join(valid_terms) + r')\b'
    try:
        return re.compile(pattern_str, re.IGNORECASE)
    except:
        return None

# ============================================================
# ROUTING & WORKSPACE MODE (Howl Portal vs Rin Workspace)
# ============================================================
query_page = st.query_params.get("page", "").strip().lower()
if query_page == "rin":
    st.session_state["is_rin_mode"] = True
elif query_page == "howl":
    st.session_state["is_rin_mode"] = False

is_rin_mode = st.session_state.get("is_rin_mode", False)

if is_rin_mode:
    MENU_ITEMS = [
        "🏠 Hướng Dẫn Rin Tool",
        # "📖 Novel Workflow",
        "🤖 Novel Agent",
        "💰 Monetize Novel",
        "🎨 Truyện Tranh",
        "🧩 PSD Diff Updater",
        "✂️ Cắt Ảnh",
        "🎧 Audio Converter",
        "🔓 Ridi Decryptor",
        "📋 Reformat Script",
        "🌐 Đăng WordPress",
        "🔀 Ghép Xen Kẽ Song Ngữ",
        "🧹 Xóa Raw",
        "🦉 Howl Team Tracker"
    ]
    TAB_NAMES_MAP = {
        0: "🏠 Hướng Dẫn Rin Tool",
        1: "📝 Dịch Thuật",
        2: "🔍 QC Review",
        3: "📊 So Sánh",
        4: "📖 Đối Chiếu",
        5: "🎨 Truyện Tranh",
        6: "📥 Tải Truyện",
        7: "📚 Glossary",
        8: "✂️ Cắt Ảnh",
        9: "📋 Reformat Script",
        10: "🔎 QC Diff",
        11: "🤖 Novel Agent",
        12: "🎧 Audio Converter",
        13: "🌐 Đăng WordPress",
        14: "📖 Novel Workflow",
        15: "🦉 Howl Team Tracker",
        16: "🔀 Ghép Xen Kẽ Song Ngữ",
        17: "📤 Nộp File Lên Drive",
        18: "🧹 Xóa Raw",
        19: "💰 Monetize Novel",
        20: "🔓 Ridi Decryptor",
        21: "🧩 PSD Diff Updater"
    }
else:
    MENU_ITEMS = [
        "🏠 Hướng Dẫn Howl",
        "⏰ Báo Cáo & Quản Lý Tiến Độ",
        "📤 Nộp File Lên Drive",
        "🔀 Ghép Xen Kẽ Song Ngữ",
        "🧹 Xóa Raw"
    ]
    TAB_NAMES_MAP = {
        0: "🏠 Hướng Dẫn Howl",
        15: "⏰ Báo Cáo & Quản Lý Tiến Độ",
        16: "🔀 Ghép Xen Kẽ Song Ngữ",
        17: "📤 Nộp File Lên Drive",
        18: "🧹 Xóa Raw"
    }

# ============================================================
# SIDEBAR (Editorial Rail + Settings Expander)
# ============================================================
with st.sidebar:
    active_nav_item = render_sidebar_navigation(is_rin_mode, MENU_ITEMS)

    if is_rin_mode:
        st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
        if st.button("🦉 Về Howl Portal", key="btn_switch_to_howl", use_container_width=True, help="Quay lại giao diện dành cho thành viên nhóm Howl"):
            st.query_params.clear()
            st.session_state["is_rin_mode"] = False
            st.session_state.pop("active_nav_item", None)
            st.rerun()

    st.divider()
    with st.expander("⚙️ Cấu hình API & Logs", expanded=False):
        if rotator:
            if rotator.total == 1:
                st.success("🟢 API Key OK (1 key)")
            else:
                st.success(f"🟢 {rotator.total} API Keys — Key {rotator.current_idx + 1} đang dùng")
        else:
            st.error("🔴 Thiếu API Key!")
            
        if st.button("🔄 Tải lại API Keys", use_container_width=True, help="Click nếu bạn mới cập nhật file .env"):
            init_rotator.clear()
            st.rerun()

        # ⚡ Quick Test Key & Model Widget
        with st.expander("⚡ Quick Test Key & Model", expanded=False):
            st.caption("Kiểm tra phản hồi thực tế từ Google GenAI API cho từng Key và Model.")
            test_type = st.radio("Chế độ test:", ["Test API Keys", "Test Models"], horizontal=True, key="quick_test_mode")
            
            if test_type == "Test API Keys":
                if not rotator or rotator.total == 0:
                    st.warning("Chưa cấu hình API Key nào trong file .env.")
                else:
                    test_model = st.selectbox(
                        "Model dùng để test:",
                        [
                            "gemini-3.6-flash",
                            "gemini-3.1-flash-lite",
                            "gemini-3.5-flash-lite",
                        ],
                        key="quick_test_key_model"
                    )
                    if st.button("🧪 Test Tất Cả API Keys", key="run_test_keys_btn", type="primary", use_container_width=True):
                        import time
                        results = []
                        with st.spinner(f"Đang kiểm tra {rotator.total} API keys với model `{test_model}`..."):
                            for idx, client_obj in enumerate(rotator.clients):
                                t0 = time.time()
                                try:
                                    resp = client_obj.models.generate_content(model=test_model, contents="Ping")
                                    elapsed = time.time() - t0
                                    if resp and resp.text:
                                        results.append((idx + 1, True, f"OK ({elapsed:.2f}s)"))
                                    else:
                                        results.append((idx + 1, False, "Rỗng (No response)"))
                                except Exception as ex:
                                    err = str(ex)
                                    if "429" in err:
                                        status_msg = "429 Hết Quota (Rate Limit)"
                                    elif "404" in err:
                                        status_msg = "404 Model không hỗ trợ"
                                    else:
                                        status_msg = err[:60]
                                    results.append((idx + 1, False, status_msg))
                        
                        for k_idx, is_ok, msg in results:
                            if is_ok:
                                st.success(f"🟢 **Key {k_idx}**: {msg}")
                            else:
                                st.error(f"🔴 **Key {k_idx}**: {msg}")

            else:  # Test Models
                cand_models = [
                    "gemini-3.8-flash",
                    "gemini-3.6-flash",
                    "gemini-3-flash-preview",
                    "gemini-3.5-flash-lite",
                    "gemini-3.1-flash-lite",
                    "gemini-flash-lite-latest",
                    # "gemini-2.5-flash",
                    "gemini-2.5-pro"
                ]
                selected_models = st.multiselect(
                    "Chọn Models cần test:",
                    cand_models,
                    default=["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3-flash-preview", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"],
                    key="quick_test_mod_sel"
                )
                if st.button("🧪 Test Models Được Chọn", key="run_test_models_btn", type="primary", use_container_width=True):
                    if not rotator or rotator.total == 0:
                        st.warning("Chưa cấu hình API Key nào trong file .env.")
                    else:
                        import time
                        with st.spinner(f"Đang kiểm tra {len(selected_models)} models..."):
                            mod_results = []
                            test_client = rotator.current
                            for m in selected_models:
                                t0 = time.time()
                                try:
                                    resp = test_client.models.generate_content(model=m, contents="Ping")
                                    elapsed = time.time() - t0
                                    if resp and resp.text:
                                        mod_results.append((m, True, f"Khả dụng ({elapsed:.2f}s)"))
                                    else:
                                        mod_results.append((m, False, "Không phản hồi"))
                                except Exception as ex:
                                    err = str(ex)
                                    if "429" in err:
                                        msg = "429 Hết Quota (Rate Limit)"
                                    elif "404" in err:
                                        msg = "404 Không tồn tại / Bị ngưng"
                                    else:
                                        msg = err[:60]
                                    mod_results.append((m, False, msg))
                        
                            for m_name, is_ok, msg in mod_results:
                                if is_ok:
                                    st.success(f"🟢 **{m_name}**: {msg}")
                                else:
                                    st.error(f"🔴 **{m_name}**: {msg}")

        # User-facing Model Selection & RPD guide
        model_guide = {
            # "gemini-2.5-flash": "🔍 QC Review / Standard Flash",
            "gemini-3.6-flash": "🚀 Gemini 3.6 Flash",
            "gemini-3-flash-preview": "📝 Gemini 3 Flash Preview",
            "gemini-3.5-flash-lite": "🎨 Truyện Tranh (3.5 Lite)",
            "gemini-3.1-flash-lite": "🛡️ Trợ thủ Fallback (3.1 Lite)",
            "gemini-flash-lite-latest": "💎 Flash Lite Latest"
        }
    
        st.markdown("**🤖 AI Models / Tự động điều phối**")
        st.caption("Ứng dụng tự động chọn model phù hợp nhất cho từng tác vụ và tự động chạy sang Fallback khi hết Rate Limit.")
    
        # RPD Usage tracker for ALL models — real-time via fragment
        if rotator and rotator.total > 0:
            @st.fragment(run_every=10)
            def _rpd_tracker():
                counts = get_rpd_counts()
                for mod, desc in model_guide.items():
                    with st.expander(f"{desc} ({mod})", expanded=True):
                        lim = RPD_LIMITS.get(mod, 20)
                        for idx in range(rotator.total):
                            used = counts.get(f"{idx}_{mod}", 0)
                            label = f"Key {idx+1}"
                            pct = min(used / lim, 1.0) if lim > 0 else 0
                            if pct >= 0.95:
                                color = "#c62828"   # đỏ
                            elif pct >= 0.75:
                                color = "#d08400"   # cam
                            else:
                                color = "#2f9e44"   # xanh
                            st.markdown(
                                f"""
                                <div style='margin-bottom:6px'>
                                <div style='font-size:11px;color:#5c564d;display:flex;justify-content:space-between'>
                                    <span>{label}</span><span style='color:{color}'>{used:,} / {lim:,}</span></div>
                                <div style='background:#D1CFC7;border-radius:4px;height:4px;overflow:hidden'>
                                    <div style='width:{pct*100:.1f}%;background:{color};height:100%;border-radius:4px;
                                    transition:width 0.3s'></div></div></div>
                                """,
                                unsafe_allow_html=True
                            )
            _rpd_tracker()

        chunk_size = st.slider("Đoạn/chunk (dịch)", 5, 30, 15, 5)

        st.divider()
        # Log viewer
        st.markdown("### 📋 Activity Logs")
        log_dates = sorted(
            [f.replace('.log', '') for f in os.listdir(LOGS_DIR) if f.endswith('.log')],
            reverse=True
        )
        if not log_dates:
            st.caption("Chưa có log nào.")
        else:
            selected_date = st.selectbox("Chọn ngày:", log_dates, key="log_date_sel")
            log_path = os.path.join(LOGS_DIR, f"{selected_date}.log")
            if os.path.exists(log_path):
                with open(log_path, 'r', encoding='utf-8') as f:
                    lines = [l for l in f if "Truy cập" not in l]
                st.caption(f"{len(lines)} sự kiện (đã lọc Truy cập)")
                # Show last 50 entries, newest first
                log_text = "".join(reversed(lines[-50:]))
                st.code(log_text.strip(), language=None)
                st.download_button(
                    "⬇️ Tải log", ''.join(lines),
                    f"log_{selected_date}.txt",
                    key="log_dl"
                )
    st.caption(f"📅 {now_gmt7().strftime('%d/%m/%Y %H:%M')}")

# JavaScript automatic redirection if URL path ends with /rin
sync_routing_js = """
<script>
(function() {
    try {
        const path = window.parent.location.pathname;
        if ((path.endsWith('/rin') || path.endsWith('/rin/')) && !window.parent.location.search.includes('page=rin')) {
            window.parent.location.href = '/?page=rin';
        }
    } catch(e) {}
})();
</script>
"""
import streamlit.components.v1 as components
components.html(sync_routing_js, height=0)

render_slim_topbar(active_nav_item, is_rin_mode)

# Deadline Notification Helper
try:
    from deadline_helper import (
        render_deadline_alert_banner,
        render_deadline_dashboard,
        render_interleaved_merger_tool,
        render_drive_uploader_tool,
        render_clean_raw_tool
    )
except ImportError:
    try:
        from scripts.deadline_helper import (
            render_deadline_alert_banner,
            render_deadline_dashboard,
            render_interleaved_merger_tool,
            render_drive_uploader_tool,
            render_clean_raw_tool
        )
    except ImportError:
        def render_deadline_alert_banner(): pass
        def render_deadline_dashboard(): st.info("Deadline helper chưa sẵn sàng.")
        def render_interleaved_merger_tool(): st.info("Ghép song ngữ chưa sẵn sàng.")
        def render_drive_uploader_tool(): st.info("Nộp Drive chưa sẵn sàng.")
        def render_clean_raw_tool(): st.info("Bóc tách bản dịch chưa sẵn sàng.")

# Hiển thị banner cảnh báo nếu có chap quá hạn hoặc mất file
render_deadline_alert_banner()

class _SmartTabProxy:
    def __init__(self, active_item, name_map):
        self._active_item = active_item
        self._name_map = name_map
    def is_active(self, idx):
        name = self._name_map.get(idx) if isinstance(idx, int) else idx
        return bool(name and name == self._active_item)
    def __contains__(self, idx):
        return self.is_active(idx)
    def __getitem__(self, idx):
        return st.container()

tabs = _SmartTabProxy(active_nav_item, TAB_NAMES_MAP)
current_menu = active_nav_item

# Log page visit (once per session)
if 'session_logged' not in st.session_state:
    st.session_state['session_logged'] = True
    # log_action("Truy cập", "Mở ứng dụng")

# =================== TAB 0: HOME / HƯỚNG DẪN ===================
if tabs.is_active(0):
    with tabs[0]:
        if not is_rin_mode:
            # HƯỚNG DẪN DÀNH CHO HOWL TEAM — Warm Editorial Studio
            render_editorial_page_header(
                "🦉 Cẩm Nang Howl Team Portal",
                "Cổng hỗ trợ theo dõi tiến độ phân công, nộp bản dịch Google Drive và tiện ích song ngữ dành cho thành viên Howl Team.",
                badge="● Portal Ready",
                badge_tone="teal",
                meta_text="Howl Team",
            )
            render_kpi_strip([
                {"icon": "⏰", "label": "Tiến Độ & Deadline", "value": "Real-time", "pill": "Theo dõi Trans / Beta", "tone": "teal"},
                {"icon": "📤", "label": "Nộp File Drive", "value": "Auto Docs", "pill": "Chuẩn hóa tên chương", "tone": "green"},
                {"icon": "🔀", "label": "Tiện Ích Song Ngữ", "value": "1:1 Sync", "pill": "Ghép & Xóa Raw nhanh", "tone": "amber"},
            ])
            render_section_header("Quy Trình Làm Việc Cốt Lõi", "Chọn công cụ tương ứng ở thanh điều hướng bên trái để bắt đầu.")
            st.markdown(
                """
                <div class="wes-guide-grid">
                    <div class="wes-editorial-card">
                        <h4>⏰ 1. Quản Lý Tiến Độ &amp; Phân Công</h4>
                        <ul>
                            <li><strong>Bảng Phân Công:</strong> Tra cứu nhanh các chương được giao (<code>Chap đang làm</code> &amp; <code>Chap sẽ làm</code>), lọc theo vai trò <code>Trans</code> / <code>Beta</code>.</li>
                            <li><strong>Link Nhanh:</strong> Mở trực tiếp <strong>Source Raw EN / KR</strong> và file <strong>Google Docs</strong> ngay trên thẻ chương.</li>
                            <li><strong>Cảnh Báo Deadline:</strong> 🟢 Đang làm (0–7 ngày) · 🔴 Quá hạn (&gt; 7 ngày) cần ưu tiên xử lý.</li>
                        </ul>
                    </div>
                    <div class="wes-editorial-card">
                        <h4>📤 2. Nộp Bản Dịch Lên Google Drive</h4>
                        <ul>
                            <li><strong>2 Phương Thức:</strong> Kéo thả file (<code>.txt</code>, <code>.docx</code>, <code>.md</code>) hoặc dán nội dung trực tiếp.</li>
                            <li><strong>Tự Động Phân Loại:</strong> Đọc số chương (VD: <code>Chương 347</code>) và lưu đúng thư mục <code>Trans/</code> hoặc <code>Beta/</code>.</li>
                            <li><strong>Google Docs:</strong> Tự động chuyển đổi sang định dạng Docs để nhóm đọc và duyệt ngay.</li>
                        </ul>
                    </div>
                    <div class="wes-editorial-card">
                        <h4>🔀 3. Ghép Xen Kẽ Song Ngữ</h4>
                        <ul>
                            <li><strong>Ghép Cặp 1:1:</strong> Dán bản gốc (Raw / KR / EN) bên trái và bản dịch tiếng Việt bên phải để tạo định dạng <code>Raw: ...</code>.</li>
                            <li><strong>So Sánh Lệch Đoạn:</strong> Tự động cảnh báo vị trí lệch số đoạn giữa hai bên.</li>
                            <li><strong>Đồng Bộ Format:</strong> Chuẩn hóa khoảng cách dòng trống <code>\\n\\n</code> chỉ với 1 click.</li>
                        </ul>
                    </div>
                    <div class="wes-editorial-card">
                        <h4>🧹 4. Xóa Raw &amp; Mẹo Thao Tác</h4>
                        <ul>
                            <li><strong>Lọc Sạch 100%:</strong> Tự động nhận diện và loại bỏ dòng <code>Raw:</code>, <code>KR:</code>, <code>EN:</code> hoặc chữ Hàn/Anh không tag.</li>
                            <li><strong>Bảo Toàn Tiếng Việt:</strong> Giữ nguyên lời thoại, dấu câu và đường phân cách chương.</li>
                            <li><strong>Ưu Tiên Copy/Paste:</strong> Thao tác dán văn bản trực tiếp luôn nhanh và ít lỗi định dạng nhất.</li>
                        </ul>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            # HƯỚNG DẪN DÀNH CHO RIN TOOL — Warm Editorial Studio
            render_editorial_page_header(
                "📖 Cẩm Nang Rin Translation Studio",
                "Không gian biên dịch tiểu thuyết, truyện tranh Manhwa, Audio TTS và xuất bản WordPress theo chuẩn Warm Editorial Studio.",
                badge="● Studio Ready",
                badge_tone="teal",
                meta_text="4 Nhóm Công Cụ",
            )
            render_kpi_strip([
                {"icon": "📚", "label": "Tiểu Thuyết & Xuất Bản", "value": "4 Modules", "pill": "Workflow · Agent · Monetize · WP", "tone": "teal"},
                {"icon": "🎨", "label": "Truyện Tranh Manhwa", "value": "3 Modules", "pill": "OCR · Cắt Ảnh · Reformat", "tone": "amber"},
                {"icon": "🎧", "label": "Audio & Tiện Ích", "value": "4 Modules", "pill": "TTS · Song Ngữ · Xóa Raw · Tracker", "tone": "green"},
            ])
            render_section_header("Hệ Sinh Thái Công Cụ", "Toàn bộ công cụ được phân nhóm trực quan tại thanh điều hướng bên trái.")
            st.markdown(
                """
                <div class="wes-guide-grid">
                    <div class="wes-editorial-card">
                        <h4>📖 Novel Workflow &amp; Novel Agent</h4>
                        <ul>
                            <li><strong>Novel Workflow SOP:</strong> Quy trình dịch &amp; QC 1:1 liền mạch, kiểm tra căn lề đoạn và cập nhật Long-term Memory.</li>
                            <li><strong>Novel Agent:</strong> Quản lý thư viện tiểu thuyết, nhân vật, glossary, timeline và biên tập chương.</li>
                            <li><strong>Monetize Novel:</strong> Quản lý dự án xuất bản kiếm tiền (Ko-fi, Foxaholic, Novel Updates) chuẩn khử mùi AI.</li>
                        </ul>
                    </div>
                    <div class="wes-editorial-card">
                        <h4>🎨 Truyện Tranh Manhwa</h4>
                        <ul>
                            <li><strong>Truyện Tranh:</strong> OCR chữ Hàn từ bong bóng thoại, gắn tag <code>[Người nói]</code> và dịch tiếng Việt theo ngữ cảnh.</li>
                            <li><strong>Cắt Ảnh Strip:</strong> Đánh dấu nét cắt trực tiếp trên ảnh dài ngay trên trình duyệt.</li>
                            <li><strong>Reformat Script:</strong> Lọc bỏ header khung thoại và dòng <code>KR:</code> để xuất bản dịch sạch.</li>
                        </ul>
                    </div>
                    <div class="wes-editorial-card">
                        <h4>🎧 Audio Converter &amp; EPUB</h4>
                        <ul>
                            <li><strong>Google Cloud TTS:</strong> Chuyển chương truyện thành audio MP3 chất lượng cao, lưu trữ trên Cloudflare R2.</li>
                            <li><strong>Crawl &amp; Export EPUB:</strong> Đóng gói Ebook <code>.epub</code> chuẩn từ nhiều nguồn truyện hoặc từ Novel Agent.</li>
                            <li><strong>Trình Phát Tích Hợp:</strong> Nghe trực tiếp với playlist và tự động chuyển chương.</li>
                        </ul>
                    </div>
                    <div class="wes-editorial-card">
                        <h4>🌐 WordPress &amp; Team Tracker</h4>
                        <ul>
                            <li><strong>Đăng WordPress:</strong> Chuẩn hóa text Notepad++ sang HTML chuẩn <code>&lt;p&gt;</code>, footnotes và đăng thẳng lên <code>lazyhowlteam.com</code>.</li>
                            <li><strong>Howl Team Tracker:</strong> Giám sát tiến độ phân công, deadline Trans/Beta của cả team.</li>
                            <li><strong>Ghép Song Ngữ &amp; Xóa Raw:</strong> Bộ đôi tiện ích xử lý văn bản đối chiếu nhanh 1:1.</li>
                        </ul>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # =================== TAB 1: DỊCH THUẬT ===================
if tabs.is_active(1):
    with tabs[1]:
        if not client:
            st.warning("⚠️ Cấu hình API Key trong `.env` trước.")
            st.stop()

        st.markdown("#### 📥 Dữ liệu đầu vào")
        src_opts = ["📋 Paste"] if HIDE_LOCAL_FILE_OPTION else ["📂 File có sẵn (input/trans/)", "📋 Paste"]
        src_idx = 0 if len(src_opts) == 1 else 1
        src = st.radio("Nguồn:", src_opts, index=src_idx, horizontal=True, key="t_src")

        if not src.startswith("📋"):
            eng_text = load_file(PATHS['eng_trans'])
            kor_text = load_file(PATHS['kor_trans'])
            c1, c2 = st.columns(2)
            with c1: st.info(f"EN: {len(eng_text.splitlines())} dòng" if eng_text else "⚠️ Chưa có eng.txt")
            with c2: st.info(f"KR: {len(kor_text.splitlines())} dòng" if kor_text else "⚠️ Chưa có kor.txt")
        else:
            c1, c2 = st.columns(2)
            with c1: eng_text = st.text_area("Tiếng Anh", height=220, key="t_en")
            with c2: kor_text = st.text_area("Tiếng Hàn", height=220, key="t_kr")

        mode = st.radio("Chế độ:", ["🔄 Dịch mới (Draft+Refine)", "✨ Re-Refine (chỉnh vi_final)"], horizontal=True, key="t_mode")

        if st.button("🚀 Bắt đầu dịch", type="primary"):
            # target_model = "gemini-2.5-flash"
            target_model = "gemini-3.5-flash-lite"
            log_action("Dịch Thuật", f"Chế độ: {'Re-Refine' if mode.startswith('✨') else 'Dịch mới'} | EN: {len((eng_text or '').splitlines())} dòng | Model: {target_model}")

            if not eng_text.strip() and not kor_text.strip():
                st.error("❌ Thiếu dữ liệu EN hoặc KR! Vui lòng nhập ít nhất một ngôn ngữ nguồn.")
                st.stop()

            glossary = load_file(PATHS['glossary'])
            notes = load_file(PATHS['notes'])

            # Backup for diff
            prev = load_file(PATHS['output'])
            if prev: save_file(PATHS['output_prev'], prev)

            eng_p = [p.strip() for p in eng_text.split('\n') if p.strip()]
            kor_p = [p.strip() for p in kor_text.split('\n') if p.strip()]
            is_refine = mode.startswith("✨")

            draft_p = []
            if is_refine:
                dt = load_file(PATHS['output'])
                if not dt:
                    st.error("❌ Không có vi_final.txt để re-refine!")
                    st.stop()
                draft_p = [p.strip() for p in dt.split('\n') if p.strip()]

            n_chunks = (max(len(eng_p), len(kor_p)) + chunk_size - 1) // chunk_size
            final = [None] * n_chunks
            bar = st.progress(0, "Chuẩn bị...")
            status = st.status(f"🚀 {'Re-Refine' if is_refine else 'Dịch'} — {n_chunks} phần (Smart Chunking & Parallel)", expanded=True)
            t0 = time.time()

            def process_chunk(idx):
                s, e = idx * chunk_size, (idx+1) * chunk_size
                ec = "\n\n".join(eng_p[s:e])
                kc = "\n\n".join(kor_p[s:e])
            
                # Context Aware: get last 2 paragraphs from previous chunk
                prev_ec = ""
                prev_kc = ""
                if idx > 0:
                    prev_s = max(0, (idx-1) * chunk_size)
                    prev_ec = "\n".join(eng_p[prev_s:s][-2:])
                    prev_kc = "\n".join(kor_p[prev_s:s][-2:])

                draft = ""
                if not is_refine:
                    sys_d = (
                        "You are a professional novel translator. Translate English into natural Vietnamese. "
                        "VIETNAMESE FLOW: Avoid overusing commas and clause-splitting pauses. Write smooth, cohesive sentences without unnecessary commas or fragmented clauses. "
                        "STRICT RULE: ONLY include suffixes (-ie,-ah,-ya) IF present in source. "
                        "CRITICAL RULE: Translate line by line. DO NOT skip, merge, or omit any paragraphs. The number of output paragraphs MUST exactly match the 'TRANSLATE THIS' input. "
                        "Output ONLY the translation without any notes or confirmation."
                    )
                    prompt_d = f"--- PREVIOUS CONTEXT (For reference only) ---\n{prev_ec}\n\n--- TRANSLATE THIS ---\n{ec}" if prev_ec else ec
                    draft = generate_with_retry(target_model, prompt_d, sys_d, None)
                else:
                    draft = "\n\n".join(draft_p[s:e])

                sys_r = (
                    "You are a strict novel editor. Refine Vietnamese translation comparing EN and KR sources. "
                    "RULES: 1.Output ONLY final Vietnamese without any notes. 2.Follow source dialogue structure exactly. "
                    "3.Keep suffixes from EN source. 4.Keep ahjussi,-ssi,-nim,-gun. "
                    "5.Follow Glossary. 6.No creative rewriting. "
                    "7.CRITICAL: DO NOT skip or merge any paragraphs. The number of output paragraphs MUST exactly match the input. "
                    "8.Vietnamese Flow: Reduce excess commas and pauses. Make sentences flow naturally, smoothly, and fluidly without unnecessary pauses or fragmented clauses."
                )
            
                context_str = f"--- PREVIOUS CONTEXT (DO NOT TRANSLATE) ---\nEN: {prev_ec}\nKR: {prev_kc}\n\n" if prev_ec else ""
                pr = f"{context_str}--- GLOSSARY ---\n{glossary}\n\n--- NOTES ---\n{notes}\n\n--- EN ---\n{ec}\n\n--- KR ---\n{kc}\n\n--- DRAFT ---\n{draft}"
                refined = generate_with_retry(target_model, pr, sys_r, None)

                lines = refined.strip().split('\n')
                clean = [l for l in lines if not l.startswith(('Đây là', 'Bản dịch', 'Tuyệt vời', 'Đã sửa', 'Dưới đây là', 'Sau đây là', 'Sure'))]
                return idx, "\n".join(clean)

            import concurrent.futures
            completed = 0
            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
                futures = [executor.submit(process_chunk, i) for i in range(n_chunks)]
                for future in concurrent.futures.as_completed(futures):
                    try:
                        idx, text = future.result()
                        final[idx] = text
                        completed += 1
                        bar.progress(completed / n_chunks, f"Hoàn thành {completed}/{n_chunks} phần...")
                        status.write(f"  ✅ Phần {idx+1} đã xong!")
                    except Exception as e:
                        status.write(f"  ❌ Lỗi ở một phần: {e}")

            bar.progress(1.0, "✅ Hoàn tất!")
            status.update(label=f"✅ Xong trong {time.time()-t0:.0f}s!", state="complete")

            result = "\n\n".join(final)
            # Apply smart quotes
            # Mở rộng để thay thế cặp "" và ''
            import re
            result = re.sub(r'"([^"]*)"', r'“\1”', result)
            result = re.sub(r"'([^']*)'", r'‘\1’', result)
            save_file(PATHS['output'], result)
            st.session_state['trans_result'] = result
            st.session_state['_t_out_ver'] = st.session_state.get('_t_out_ver', 0) + 1
            st.balloons()

        if 'trans_result' in st.session_state:
            st.divider()
            st.markdown("#### 📤 Kết quả")
            st.text_area("Bản dịch", st.session_state['trans_result'], height=350, key=f"t_out_{st.session_state.get('_t_out_ver', 0)}")
            c1, c2 = st.columns([1, 3])
            with c1:
                st.download_button("⬇️ Tải file", st.session_state['trans_result'],
                                   f"vi_final_{now_gmt7().strftime('%Y%m%d_%H%M')}.txt", use_container_width=True)
            with c2:
                st.info("💾 Đã lưu `output/vi_final.txt` | Bản cũ lưu tại `vi_previous.txt`")

    # =================== TAB 2: QC REVIEW ===================
if tabs.is_active(2):
    with tabs[2]:
        if not client:
            st.warning("⚠️ Cấu hình API Key trước.")
        else:
            st.markdown("#### 📥 Dữ liệu QC")
            qsrc_opts = ["📋 Paste"] if HIDE_LOCAL_FILE_OPTION else ["📂 File (input/qc/)", "📋 Paste"]
            qsrc_idx = 0 if len(qsrc_opts) == 1 else 1
            qsrc = st.radio("Nguồn:", qsrc_opts, index=qsrc_idx, horizontal=True, key="q_src")

            if not qsrc.startswith("📋"):
                vi_t = load_file(PATHS['vi_qc'])
                kr_t = load_file(PATHS['kor_qc'])
                en_t = load_file(PATHS['eng_qc'])
                st.info(f"VI: {len(vi_t.splitlines())} dòng | KR: {len(kr_t.splitlines())} | EN: {len(en_t.splitlines())}")
            else:
                vi_t = st.text_area("Bản dịch VI", height=200, key="q_vi")
                c1, c2 = st.columns(2)
                with c1: kr_t = st.text_area("Tiếng Hàn", height=200, key="q_kr")
                with c2: en_t = st.text_area("Tiếng Anh (tùy chọn)", height=200, key="q_en")

            qc_model = st.selectbox(
                "🤖 AI Model (QC):",
                [
                    # "gemini-2.5-flash",
                    "gemini-3.5-flash-lite",
                    "gemini-3.1-flash-lite",
                ],
                index=0,
                key="q_model_sel",
                help="gemini-3.5-flash-lite có nhiều quota và tốc độ phản hồi nhanh."
            )

            if st.button("🔍 Chạy QC", type="primary"):
                target_model = qc_model
                log_action("QC Review", f"VI: {len((vi_t or '').splitlines())} dòng | KR: {len((kr_t or '').splitlines())} dòng | Model: {target_model}")
                if not vi_t.strip():
                    st.error("❌ Thiếu Bản dịch VI để đối chiếu!")
                    st.stop()
                if not kr_t.strip() and not en_t.strip():
                    st.error("❌ Cần ít nhất một ngôn ngữ nguồn (KR hoặc EN) để đối chiếu!")
                    st.stop()

                glossary = load_file(PATHS['glossary'])
                notes = load_file(PATHS['notes'])
                vi_lines = vi_t.split('\n')
                kr_lines = kr_t.split('\n')
                en_lines = en_t.split('\n') if en_t else []

                lpc = 50
                nc = (max(len(vi_lines), len(kr_lines)) + lpc - 1) // lpc
                report = [f"# BÁO CÁO QC — {now_gmt7().strftime('%d/%m/%Y %H:%M')}\n"]
                new_terms = []

                bar = st.progress(0)
                status = st.status(f"🔍 QC — {nc} phần", expanded=True)

                for i in range(nc):
                    si, ei = i*lpc, (i+1)*lpc
                    bar.progress(i/nc, f"Phần {i+1}/{nc}...")
                    status.write(f"📋 Phần {i+1}/{nc} — dòng {si+1}~{min(ei, len(vi_lines))}")

                    vi_chunk = ""
                    for idx, ln in enumerate(vi_lines[si:ei], start=si+1):
                        vi_chunk += f"{idx}: {ln}\n"
                    kr_chunk = "\n".join(kr_lines[si:ei])
                    en_ref = ""
                    if en_lines:
                        en_ref = f"==== EN ====\n{chr(10).join(en_lines[si:ei])}\n\n"

                    pqc = (
                        f"==== GLOSSARY ====\n{glossary}\n\n==== NOTES ====\n{notes}\n\n"
                        "==== TASK ====\nCompare VI translation with sources. Report by line number.\n"
                        "Format: ### Dòng [N]:\n- [Lỗi]: \"quote\" - reason\n- [Gợi ý]: fix\n\n"
                        f"==== KR ====\n{kr_chunk}\n\n{en_ref}==== VI ====\n{vi_chunk}"
                    )
                    rc = generate_with_retry(target_model, pqc, "Professional QC Editor.", status)
                    if rc and rc.strip():
                        report.append(rc)
                        status.write(f"  ⚠️ Lỗi ở phần {i+1}")
                    else:
                        status.write(f"  ✅ Phần {i+1} OK")

                    # Extract new terms
                    pe = (
                        f"Find terms in SOURCE not in GLOSSARY.\n==== GLOSSARY ====\n{glossary}\n{notes}\n\n"
                        f"==== SOURCE ====\n{kr_chunk}\n\nFormat: - [Term]: [Translation]"
                    )
                    ec = generate_with_retry(target_model, pe, "Glossary Extractor.", status)
                    if ec and ec.strip(): new_terms.append(ec.strip())
                    time.sleep(2)

                bar.progress(1.0, "✅ QC xong!")
                status.update(label="✅ QC Hoàn tất!", state="complete")

                rpt = "\n".join([str(r) for r in report if r])
                save_file(PATHS['qc_report'], rpt)
                st.session_state['qc_report'] = rpt

                if new_terms:
                    nt = "\n".join(list(set(new_terms)))
                    save_file(PATHS['new_terms'], nt)
                    st.session_state['new_terms'] = nt

            if 'qc_report' in st.session_state:
                st.divider()
                st.markdown("#### 📋 Báo cáo QC")
                st.markdown(st.session_state['qc_report'])
                st.download_button("⬇️ Tải báo cáo", st.session_state['qc_report'], "qc_report.txt")
                if 'new_terms' in st.session_state:
                    with st.expander("✨ Thuật ngữ mới gợi ý"):
                        st.markdown(st.session_state['new_terms'])

    # =================== TAB 3: SO SÁNH (DIFF) ===================
if tabs.is_active(3):
    with tabs[3]:
        st.markdown("#### 📊 So sánh bản dịch")
        st.caption("So sánh hai phiên bản dịch để thấy sự khác biệt — hữu ích sau khi Re-Refine.")

        diff_font = st.slider("🔤 Cỡ chữ (px)", 13, 22, 15, 1, key="diff_font")

        diff_src_opts = ["📋 Paste thủ công"] if HIDE_LOCAL_FILE_OPTION else ["📂 vi_previous.txt ↔ vi_final.txt (tự động)", "📋 Paste thủ công"]
        
        diff_src_idx = 0 if len(diff_src_opts) == 1 else 1
        diff_src = st.radio("Nguồn dữ liệu:", diff_src_opts, index=diff_src_idx, horizontal=True, key="d_src")

        if not diff_src.startswith("📋"):
            old_text = load_file(PATHS['output_prev'])
            new_text = load_file(PATHS['output'])
            if not old_text:
                st.warning("⚠️ Chưa có `vi_previous.txt`. Hãy dịch hoặc Re-Refine 1 lần để tạo bản backup.")
            elif not new_text:
                st.warning("⚠️ Chưa có `vi_final.txt`.")
            else:
                st.success(f"✅ Bản cũ: {len(old_text.splitlines())} dòng | Bản mới: {len(new_text.splitlines())} dòng")
        else:
            c1, c2 = st.columns(2)
            with c1:
                old_text = st.text_area("📄 Bản cũ", height=250, key="d_old", placeholder="Paste bản cũ...")
            with c2:
                new_text = st.text_area("📄 Bản mới", height=250, key="d_new", placeholder="Paste bản mới...")

        if st.button("🔍 So sánh", type="primary", key="d_btn"):
            log_action("So Sánh (Diff)", f"Bản cũ: {len((old_text or '').splitlines())} dòng | Bản mới: {len((new_text or '').splitlines())} dòng")
            if not old_text or not new_text:
                st.error("❌ Cần cả hai bản để so sánh!")
            else:
                added, deleted, changed = compute_diff_stats(old_text, new_text)

                st.divider()
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("➕ Thêm mới", f"{added} dòng")
                c2.metric("➖ Xóa bỏ", f"{deleted} dòng")
                c3.metric("✏️ Thay đổi", f"{changed} dòng")
                total_changes = added + deleted + changed
                total_lines = max(len(old_text.splitlines()), len(new_text.splitlines()))
                pct = (total_changes / total_lines * 100) if total_lines else 0
                c4.metric("📊 Tỷ lệ thay đổi", f"{pct:.1f}%")

                diff_html = render_diff_html(old_text, new_text)
                st.markdown(f'<div style="font-size:{diff_font}px;line-height:1.7;">{diff_html}</div>', unsafe_allow_html=True)

                st.session_state['last_diff'] = diff_html

    # =================== TAB 4: ĐỐI CHIẾU SIDE-BY-SIDE ===================
if tabs.is_active(4):
    with tabs[4]:
        st.markdown("#### 📖 Đối chiếu bản dịch với bản gốc")
        st.caption("Hiển thị song song từng dòng bản dịch và bản gốc để bạn tự đối chiếu, rà soát.")

        sbs_font = st.slider("🔤 Cỡ chữ (px)", 13, 22, 15, 1, key="sbs_font")
        c_s1, c_s2 = st.columns(2)
        with c_s1:
            edit_mode = st.toggle("✏️ Chế độ chỉnh sửa tay", value=False, key="sbs_edit",
                                  help="Bật để chỉnh sửa trực tiếp bản dịch VI theo từng dòng")
        with c_s2:
            hl_mode = st.toggle("✨ Highlight Thuật ngữ", value=True, key="sbs_hl",
                                help="Bôi sáng các thuật ngữ có trong Glossary")

        # --- Chọn nguồn ---
        sbs_src_opts = ["📋 Paste thủ công"] if HIDE_LOCAL_FILE_OPTION else ["📂 Từ file có sẵn", "📋 Paste thủ công"]
        sbs_src_idx = 0 if len(sbs_src_opts) == 1 else 1
        sbs_src = st.radio("Nguồn bản gốc:", sbs_src_opts, index=sbs_src_idx, horizontal=True, key="sbs_src")
        sbs_lang = st.radio("Ngôn ngữ gốc hiển thị:", ["🇺🇸 Tiếng Anh (EN)", "🇰🇷 Tiếng Hàn (KR)", "🇺🇸🇰🇷 Cả hai"], horizontal=True, key="sbs_lang")

        if not sbs_src.startswith("📋"):
            sbs_vi = load_file(PATHS['output'])
            sbs_en = load_file(PATHS['eng_trans'])
            sbs_kr = load_file(PATHS['kor_trans'])
            info_parts = []
            if sbs_vi: info_parts.append(f"VI: {len(sbs_vi.splitlines())} dòng")
            if sbs_en: info_parts.append(f"EN: {len(sbs_en.splitlines())} dòng")
            if sbs_kr: info_parts.append(f"KR: {len(sbs_kr.splitlines())} dòng")
            if info_parts:
                st.info(" | ".join(info_parts))
            if not sbs_vi:
                st.warning("⚠️ Chưa có `output/vi_final.txt`. Hãy dịch trước.")
        else:
            # Key widget thay đổi mỗi lần Lưu → Streamlit tạo widget mới, nhận value mới
            _vi_ver = st.session_state.get('_sbs_vi_ver', 0)
            _vi_default = ""
            if '_sbs_vi_pending' in st.session_state:
                _vi_default = st.session_state.pop('_sbs_vi_pending')
            sbs_vi = st.text_area("Bản dịch Tiếng Việt", value=_vi_default, height=180,
                                   key=f"sbs_vi_in_{_vi_ver}", placeholder="Paste bản dịch VI...")
            c1, c2 = st.columns(2)
            with c1:
                sbs_en = st.text_area("Bản gốc EN", height=180, key="sbs_en_in", placeholder="Paste bản EN...")
            with c2:
                sbs_kr = st.text_area("Bản gốc KR", height=180, key="sbs_kr_in", placeholder="Paste bản KR...")

        if st.button("📖 Hiển thị đối chiếu", type="primary", key="sbs_btn"):
            log_action("Đối Chiếu (SBS)", f"VI: {len((sbs_vi or '').splitlines())} dòng | Ngôn ngữ: {sbs_lang}")
            if not sbs_vi:
                st.error("❌ Thiếu bản dịch VI!")
            else:
                st.session_state['sbs_current_page'] = 1
                st.session_state['sbs_data'] = {
                    'vi': sbs_vi.splitlines(),
                    'en': (sbs_en.splitlines() if sbs_en else []),
                    'kr': (sbs_kr.splitlines() if sbs_kr else []),
                }

        # --- Hiển thị kết quả (dùng session_state để persist qua reruns) ---
        if 'sbs_data' in st.session_state:
            vi_lines = list(st.session_state['sbs_data']['vi'])
            en_lines = st.session_state['sbs_data']['en']
            kr_lines = st.session_state['sbs_data']['kr']

            show_en = "EN" in sbs_lang or "Cả hai" in sbs_lang
            show_kr = "KR" in sbs_lang or "Cả hai" in sbs_lang
            show_both = show_en and show_kr
            max_lines = max(len(vi_lines), len(en_lines), len(kr_lines))

            # Phân trang
            lines_per_page = 50
            total_pages = max(1, (max_lines + lines_per_page - 1) // lines_per_page)

            # Khởi tạo trạng thái trang nếu chưa có
            if 'sbs_current_page' not in st.session_state:
                st.session_state['sbs_current_page'] = 1
        
            def update_sbs_page(key):
                st.session_state['sbs_current_page'] = st.session_state[key]
                st.session_state['sbs_scroll_top'] = True

            page_options = list(range(1, total_pages + 1))
            page_format = lambda x: f"Trang {x} (dòng {(x-1)*lines_per_page+1}~{min(x*lines_per_page, max_lines)})"

            st.markdown('<div id="sbs-top-anchor"></div>', unsafe_allow_html=True)
            if st.session_state.pop('sbs_scroll_top', False):
                import streamlit.components.v1 as components
                components.html(
                    '''<script>
                        const anchor = window.parent.document.getElementById('sbs-top-anchor');
                        if(anchor) anchor.scrollIntoView({behavior: 'smooth'});
                    </script>''', height=0
                )

            st.divider()
            c1, c2, c3 = st.columns([1, 2, 1])
            with c2:
                # Dropdown phía TRÊN
                st.selectbox(f"Trang (tổng {total_pages})",
                             page_options,
                             index=st.session_state['sbs_current_page'] - 1,
                             key="sbs_top",
                             on_change=update_sbs_page,
                             args=("sbs_top",),
                             format_func=page_format)
        
            # Lấy giá trị trang hiện tại để tính toán start/end
            page = st.session_state['sbs_current_page']

            st.divider()
            c1, c2, c3 = st.columns([1, 2, 1])
            start = (page - 1) * lines_per_page
            end = min(start + lines_per_page, max_lines)

            if not edit_mode:
                # ===== CHẾ ĐỘ XEM (READ-ONLY) =====
                # Build highlight pattern
                hl_pattern = None
                if hl_mode:
                    gl_text_hl = load_file(PATHS['glossary'])
                    notes_text_hl = load_file(PATHS['notes'])
                    hl_pattern = build_highlight_pattern(gl_text_hl, notes_text_hl)

                html_parts = [f'<div class="sbs-wrap"><table class="sbs-table" style="font-size:{sbs_font}px;line-height:1.8;">']
                if show_both:
                    html_parts.append('<tr><th class="sbs-num">#</th><th>🇺🇸 English</th><th>🇰🇷 Korean</th><th>🇻🇳 Tiếng Việt</th></tr>')
                elif show_en:
                    html_parts.append('<tr><th class="sbs-num">#</th><th>🇺🇸 English</th><th>🇻🇳 Tiếng Việt</th></tr>')
                else:
                    html_parts.append('<tr><th class="sbs-num">#</th><th>🇰🇷 Korean</th><th>🇻🇳 Tiếng Việt</th></tr>')

                for idx in range(start, end):
                    num = idx + 1
                    vi_l = html_lib.escape(vi_lines[idx]) if idx < len(vi_lines) else '<span class="sbs-empty">—</span>'
                    if hl_pattern and idx < len(vi_lines) and vi_lines[idx].strip():
                        vi_l = hl_pattern.sub(r'<span class="term-hl" title="Thuật ngữ Glossary">\1</span>', vi_l)
                
                    en_l = html_lib.escape(en_lines[idx]) if idx < len(en_lines) else '<span class="sbs-empty">—</span>'
                    kr_l = html_lib.escape(kr_lines[idx]) if idx < len(kr_lines) else '<span class="sbs-empty">—</span>'
                    if show_both:
                        html_parts.append(f'<tr><td class="sbs-num">{num}</td><td class="sbs-src">{en_l}</td><td class="sbs-src">{kr_l}</td><td class="sbs-vi">{vi_l}</td></tr>')
                    elif show_en:
                        html_parts.append(f'<tr><td class="sbs-num">{num}</td><td class="sbs-src">{en_l}</td><td class="sbs-vi">{vi_l}</td></tr>')
                    else:
                        html_parts.append(f'<tr><td class="sbs-num">{num}</td><td class="sbs-src">{kr_l}</td><td class="sbs-vi">{vi_l}</td></tr>')

                html_parts.append('</table></div>')
                st.markdown('\n'.join(html_parts), unsafe_allow_html=True)
                st.caption(f"Hiển thị dòng {start+1} → {end} / {max_lines}")

                # Pagination ở dưới cho chế độ xem
                st.divider()
                cb1, cb2, cb3 = st.columns([1, 2, 1])
                with cb2:
                    st.selectbox("Trang dưới",
                                 page_options,
                                 index=st.session_state['sbs_current_page'] - 1,
                                 key="sbs_bottom_view",
                                 on_change=update_sbs_page,
                                 args=("sbs_bottom_view",),
                                 format_func=page_format,
                                 label_visibility="collapsed")
            else:
                # ===== CHẾ ĐỘ CHỈNH SỬA TAY (custom rows - tự giãn chiều cao) =====
                st.info("✏️ Chỉnh sửa trực tiếp ô **Tiếng Việt** bên phải. Bấm **💾 Lưu** khi xong.")

                # Xác định bố cục cột dựa vào nguồn hiển thị
                if show_en and show_kr:
                    ratios = [1, 5, 5, 7]
                    hdr_labels = ["#", "🇺🇸 EN", "🇰🇷 KR", "🇻🇳 Tiếng Việt"]
                elif show_en:
                    ratios = [1, 6, 7]
                    hdr_labels = ["#", "🇺🇸 EN", "🇻🇳 Tiếng Việt"]
                else:
                    ratios = [1, 6, 7]
                    hdr_labels = ["#", "🇰🇷 KR", "🇻🇳 Tiếng Việt"]

                # Header
                hdr_cols = st.columns(ratios)
                for i, lbl in enumerate(hdr_labels):
                    hdr_cols[i].markdown(f"<small><b>{lbl}</b></small>", unsafe_allow_html=True)
                st.divider()

                # Từng dòng
                for idx in range(start, end):
                    vi_val = vi_lines[idx] if idx < len(vi_lines) else ""
                    # Tính chiều cao text_area dựa trên số dòng thực tế (tối thiểu 3 dòng)
                    n_lines = max(3, len(vi_val.splitlines()) + 1) if vi_val else 3
                    ta_height = min(400, max(100, n_lines * 26 + 20))

                    cols = st.columns(ratios)
                    with cols[0]:
                        st.markdown(
                            f"<div style='padding-top:8px;color:#888;font-size:12px;text-align:center'>{idx+1}</div>",
                            unsafe_allow_html=True
                        )
                    src_col_i = 1
                    if show_en:
                        with cols[src_col_i]:
                            en_val = html_lib.escape(en_lines[idx]) if idx < len(en_lines) else ""
                            st.markdown(
                                f"<div style='padding:6px 4px;font-size:13px;white-space:pre-wrap;word-break:break-word;line-height:1.5'>{en_val}</div>",
                                unsafe_allow_html=True
                            )
                        src_col_i += 1
                    if show_kr:
                        with cols[src_col_i]:
                            kr_val = html_lib.escape(kr_lines[idx]) if idx < len(kr_lines) else ""
                            st.markdown(
                                f"<div style='padding:6px 4px;font-size:13px;white-space:pre-wrap;word-break:break-word;line-height:1.5'>{kr_val}</div>",
                                unsafe_allow_html=True
                            )
                    with cols[-1]:
                        # Dùng key duy nhất cho mỗi dòng
                        st.text_area(
                            "VI", value=vi_val, height=ta_height,
                            key=f"vi_edit_p{page}_{idx}",
                            label_visibility="collapsed"
                        )
                    st.divider()

                # Dropdown phía DƯỚI (Chế độ Sửa) - đưa lên trước nút Lưu
                st.divider()
                cb1, cb2, cb3 = st.columns([1, 2, 1])
                with cb2:
                    st.selectbox("Trang dưới edit",
                                 page_options,
                                 index=st.session_state['sbs_current_page'] - 1,
                                 key="sbs_bottom_edit",
                                 on_change=update_sbs_page,
                                 args=("sbs_bottom_edit",),
                                 format_func=page_format,
                                 label_visibility="collapsed")

                col_save, col_info = st.columns([1, 3])
                with col_save:
                    if st.button("💾 Lưu thay đổi", type="primary", key="sbs_save"):
                        for idx in range(start, end):
                            new_val = st.session_state.get(
                                f"vi_edit_p{page}_{idx}",
                                vi_lines[idx] if idx < len(vi_lines) else ""
                            )
                            if idx < len(vi_lines):
                                vi_lines[idx] = new_val
                        st.session_state['sbs_data']['vi'] = vi_lines
                        full_text = "\n".join(vi_lines)
                        save_file(PATHS['output'], full_text)
                        # Cập nhật state để phản hồi ngay lập tức
                        st.session_state['_sbs_vi_pending'] = full_text
                        st.session_state['trans_result'] = full_text
                        st.session_state['_sbs_vi_ver'] = st.session_state.get('_sbs_vi_ver', 0) + 1
                        st.rerun()
                with col_info:
                    st.caption(f"Đang sửa dòng {start+1} → {end} / {max_lines}")

def _mh_timer_path(sess_dir: str) -> str:
    return os.path.join(sess_dir, "timer.json")

def _mh_load_timer(sess_dir: str, chapter_name: str = "") -> dict:
    """Load per-chapter translation timer metadata from timer.json."""
    p = _mh_timer_path(sess_dir)
    default = {
        "chapter": chapter_name or os.path.basename(sess_dir),
        "ai_scan_seconds": 0.0,
        "manual_seconds": 0.0,
        "is_completed": False,
        "updated_at": "",
    }
    if os.path.exists(p):
        try:
            with open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                default.update(data)
        except Exception:
            pass
    return default

def _mh_save_timer(sess_dir: str, data: dict) -> None:
    """Persist per-chapter translation timer metadata to timer.json."""
    os.makedirs(sess_dir, exist_ok=True)
    data["updated_at"] = now_gmt7().strftime("%Y-%m-%d %H:%M:%S")
    with open(_mh_timer_path(sess_dir), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def _mh_fmt_duration(seconds: float) -> str:
    """Format seconds as human-readable duration (e.g. 18m 42s or 1h 05m 12s)."""
    sec = max(0, int(round(seconds)))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    if h > 0:
        return f"{h}h {m:02d}m {s:02d}s"
    if m > 0:
        return f"{m}m {s:02d}s"
    return f"{s}s"

def _mh_fmt_clock(seconds: float) -> str:
    """Format seconds as HH:MM:SS clock string."""
    sec = max(0, int(seconds))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"

def _mh_collect_all_timers(mh_hist_dir: str, sessions: list) -> list:
    """Collect timer stats for all chapters that have recorded time."""
    rows = []
    for ch in sessions:
        s_dir = os.path.join(mh_hist_dir, ch)
        if not os.path.exists(_mh_timer_path(s_dir)):
            continue
        td = _mh_load_timer(s_dir, ch)
        ai_s = float(td.get("ai_scan_seconds", 0.0) or 0.0)
        man_s = float(td.get("manual_seconds", 0.0) or 0.0)
        total_s = ai_s + man_s
        if total_s > 0 or td.get("is_completed"):
            rows.append({
                "chapter": ch,
                "ai_scan_seconds": ai_s,
                "manual_seconds": man_s,
                "total_seconds": total_s,
                "is_completed": bool(td.get("is_completed", False)),
                "updated_at": td.get("updated_at", ""),
            })
    return rows

    # =================== TAB 5: TRUYỆN TRANH ===================
if tabs.is_active(5):
    with tabs[5]:
        with st.container():
            mh_hist_dir = os.path.join(BASE_DIR, 'output', 'manhwa_history')
            os.makedirs(mh_hist_dir, exist_ok=True)
            sessions = sorted([d for d in os.listdir(mh_hist_dir) if os.path.isdir(os.path.join(mh_hist_dir, d))], reverse=True)

            render_editorial_page_header(
                "🎨 Dịch Truyện Tranh (Manhwa Studio)",
                "Tải ảnh chapter hoặc chọn phiên bản đã lưu để OCR thoại Hàn, tự dịch thủ công và theo dõi thời gian hoàn thành.",
                badge="● Manhwa Studio",
                badge_tone="teal",
                meta_text=f"{len(sessions)} Chapters",
            )
            _kpi_placeholder = st.empty()
            _stats_placeholder = st.empty()

            c_sess1, c_sess2 = st.columns([5, 3])
            with c_sess1:
                opts = ["+ TẠO PHIÊN BẢN MỚI"] + sessions
                default_ix = 0
                if 'current_mh_sess' in st.session_state and st.session_state['current_mh_sess'] in opts:
                    default_ix = opts.index(st.session_state['current_mh_sess'])

                sess_choice = st.selectbox("📂 Chọn Chapter / Phiên bản đã lưu:", opts, index=default_ix)
                # Auto-pause & flush previous chapter timer when switching chapters
                _prev_mh = st.session_state.get('_mh_prev_sess')
                if _prev_mh and _prev_mh != sess_choice and _prev_mh != "+ TẠO PHIÊN BẢN MỚI":
                    _prev_t_key = f"_mh_timer_state_{_prev_mh}"
                    _prev_t = st.session_state.get(_prev_t_key)
                    if _prev_t and _prev_t.get("is_running"):
                        _now_ts = time.time()
                        _prev_elapsed = _prev_t["base_seconds"] + max(0.0, _now_ts - _prev_t["start_ts"])
                        _prev_t["base_seconds"] = _prev_elapsed
                        _prev_t["start_ts"] = _now_ts
                        _prev_t["is_running"] = False
                        _prev_dir = os.path.join(mh_hist_dir, _prev_mh)
                        if os.path.isdir(_prev_dir):
                            _prev_td = _mh_load_timer(_prev_dir, _prev_mh)
                            _prev_td["manual_seconds"] = round(_prev_elapsed, 1)
                            _mh_save_timer(_prev_dir, _prev_td)
                st.session_state['_mh_prev_sess'] = sess_choice
                st.session_state['current_mh_sess'] = sess_choice

            # Render KPI strip & Stats AFTER sess_choice is resolved (no 1-rerun lag)
            _mh_timed_rows = _mh_collect_all_timers(mh_hist_dir, sessions)
            _mh_done_rows = [r for r in _mh_timed_rows if r["is_completed"]]
            _mh_avg_sec = (
                sum(r["total_seconds"] for r in _mh_done_rows) / len(_mh_done_rows)
                if _mh_done_rows else 0.0
            )
            with _kpi_placeholder.container():
                render_kpi_strip([
                    {"icon": "🗂️", "label": "Chapter Đã Lưu", "value": str(len(sessions)), "pill": "output/manhwa_history", "tone": "teal"},
                    {"icon": "📖", "label": "Phiên Bản Đang Mở", "value": sess_choice[:22] if sess_choice != "+ TẠO PHIÊN BẢN MỚI" else "Tạo mới", "pill": "Sẵn sàng biên tập", "tone": "amber"},
                    {"icon": "💬", "label": "Chuẩn Thoại", "value": "[Speaker]", "pill": "KR + VI Single Line", "tone": "green"},
                    {"icon": "⏱️", "label": "TB / Chap", "value": _mh_fmt_duration(_mh_avg_sec) if _mh_done_rows else "—", "pill": f"{len(_mh_done_rows)} chap đã chốt" if _mh_done_rows else "Chưa chốt chap nào", "tone": "neutral"},
                ])

            if _mh_timed_rows:
                with _stats_placeholder.container():
                    with st.expander(f"📊 Thống kê thời gian dịch các chap ({len(_mh_done_rows)} đã chốt / {len(_mh_timed_rows)} có dữ liệu)", expanded=False):
                        _stat_pool = _mh_done_rows if _mh_done_rows else _mh_timed_rows
                        _fastest = min(_stat_pool, key=lambda r: r["total_seconds"])
                        _slowest = max(_stat_pool, key=lambda r: r["total_seconds"])
                        _sc1, _sc2 = st.columns(2)
                        _sc1.metric("Chap đã chốt / Tổng có dữ liệu", f"{len(_mh_done_rows)} / {len(_mh_timed_rows)} chap")
                        _sc2.metric("Trung bình / chap (đã chốt)", _mh_fmt_duration(_mh_avg_sec) if _mh_done_rows else "—")
                        _sc3, _sc4 = st.columns(2)
                        _sc3.metric("Nhanh nhất", f"{_mh_fmt_duration(_fastest['total_seconds'])} ({_fastest['chapter']})")
                        _sc4.metric("Lâu nhất", f"{_mh_fmt_duration(_slowest['total_seconds'])} ({_slowest['chapter']})")

                        _table_rows = [
                            {
                                "Chapter": r["chapter"],
                                "AI Quét": _mh_fmt_duration(r["ai_scan_seconds"]),
                                "Tự Dịch": _mh_fmt_duration(r["manual_seconds"]),
                                "Tổng": _mh_fmt_duration(r["total_seconds"]),
                                "Trạng Thái": "✅ Đã chốt" if r["is_completed"] else "⏱️ Đang làm",
                                "Cập Nhật": r["updated_at"] or "—",
                            }
                            for r in _mh_timed_rows
                        ]
                        st.dataframe(_table_rows, use_container_width=True, hide_index=True)
            
            with c_sess2:
                st.write(" ")
                if sess_choice != "+ TẠO PHIÊN BẢN MỚI":
                    # Create small columns for Refresh, Rename, Delete
                    cr_ref, cr1, cr2 = st.columns([1.2, 1, 1])
                    with cr_ref:
                        if st.button("🔄 Nạp lại", use_container_width=True, key=f"btn_refresh_top_bar_{sess_choice}", help="Nạp lại text từ file script.txt trên ổ đĩa (trong trường hợp vừa sửa thẳng trong code)"):
                            st.session_state[f'_mh_ver_{sess_choice}'] = st.session_state.get(f'_mh_ver_{sess_choice}', 0) + 1
                            for k in list(st.session_state.keys()):
                                if k.startswith(f"mh_edit_{sess_choice}_") or k.startswith(f"mh_raw_edit_{sess_choice}"):
                                    del st.session_state[k]
                            st.session_state[f'_mh_refreshed_{sess_choice}'] = True
                            st.rerun()
                    with cr1:
                        if st.button("✏️ Đổi tên", use_container_width=True):
                            st.session_state['mh_rename_mode'] = sess_choice
                    with cr2:
                        if st.button("🗑️ Xóa", use_container_width=True, help="Xóa vĩnh viễn phiên bản này"):
                            import shutil
                            shutil.rmtree(os.path.join(mh_hist_dir, sess_choice))
                            st.success("✅ Đã xóa!")
                            st.rerun()

            st.divider()

            # Logic đổi tên dùng session_state để không bị mất khi rerun
            if sess_choice != "+ TẠO PHIÊN BẢN MỚI" and st.session_state.get('mh_rename_mode') == sess_choice:
                with st.container(border=True):
                    new_n = st.text_input("Nhập tên mới cho folder:", value=sess_choice, key="rename_val_input")
                    c_rn1, c_rn2, c_rn3 = st.columns([1, 1, 3])
                    if c_rn1.button("Lưu ✅", type="primary"):
                        new_n = new_n.strip().replace('/', '-').replace('\\', '-')
                        if new_n and new_n != sess_choice:
                            old_p = os.path.join(mh_hist_dir, sess_choice)
                            new_p = os.path.join(mh_hist_dir, new_n)
                            if os.path.exists(new_p):
                                st.error("❌ Tên này đã tồn tại!")
                            else:
                                try:
                                    os.rename(old_p, new_p)
                                    st.session_state.pop(f"_mh_timer_state_{sess_choice}", None)
                                    st.session_state['current_mh_sess'] = new_n
                                    del st.session_state['mh_rename_mode']
                                    st.success(f"✅ Đã đổi tên thành `{new_n}`")
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"❌ Lỗi: {e}")
                    if c_rn2.button("Hủy ❌"):
                        del st.session_state['mh_rename_mode']
                        st.rerun()

            if sess_choice == "+ TẠO PHIÊN BẢN MỚI":
                # Initialize a stable default name if not exists
                if 'mh_new_sess_def' not in st.session_state:
                    st.session_state['mh_new_sess_def'] = f"Chapter_{now_gmt7().strftime('%Y%m%d_%H%M')}"
                
                new_sess_name = st.text_input("Tên Chapter mới (Tạo thư mục):", 
                                             value=st.session_state['mh_new_sess_def'],
                                             key="mh_new_sess_input")
            
                # Use the user's input from the widget key to be safe
                final_sess_name = st.session_state["mh_new_sess_input"].strip().replace('/', '-').replace('\\', '-')
                if not final_sess_name:
                    final_sess_name = st.session_state['mh_new_sess_def']
            
                # --- CHỌN NGUỒN ẢNH: Upload hoặc Google Drive ---
                try:
                    from scripts.google_helper import is_configured as _gd_configured
                    _has_gdrive = _gd_configured()
                except Exception:
                    try:
                        from google_helper import is_configured as _gd_configured
                        _has_gdrive = _gd_configured()
                    except Exception:
                        _has_gdrive = False

                img_source_opts = ["📁 Upload ảnh"]
                if _has_gdrive:
                    img_source_opts.append("☁️ Google Drive")
                img_source = st.radio("Nguồn ảnh:", img_source_opts, horizontal=True, key="mh_img_source")
                uploaded_files = None
                drive_images_ready = False

                if img_source == "📁 Upload ảnh":
                    uploaded_files = st.file_uploader("🖼️ Chọn ảnh truyện tranh (JPG, PNG, WEBP)", type=["png", "jpg", "jpeg", "webp"], accept_multiple_files=True)
                elif img_source == "☁️ Google Drive":
                    try:
                        from scripts.google_helper import list_images_in_folder, list_subfolders, download_file_to_bytes, parse_folder_id_from_url
                    except ImportError:
                        from google_helper import list_images_in_folder, list_subfolders, download_file_to_bytes, parse_folder_id_from_url

                    drive_input = st.text_input("🔗 Link hoặc ID folder Google Drive chứa ảnh raw:", 
                                                placeholder="https://drive.google.com/drive/folders/... hoặc Folder ID",
                                                key="mh_drive_folder")
                    if st.button("🔍 Quét folder Drive", key="mh_scan_drive"):
                        if not drive_input.strip():
                            st.error("❌ Hãy nhập link hoặc ID folder!")
                        else:
                            try:
                                fid = parse_folder_id_from_url(drive_input)
                                with st.spinner("⏳ Đang quét folder..."):
                                    imgs = list_images_in_folder(fid)
                                    subs = list_subfolders(fid)
                                    # Also scan sub-folders for images
                                    for sub in subs:
                                        sub_imgs = list_images_in_folder(sub["id"])
                                        for si in sub_imgs:
                                            si["_subfolder"] = sub["name"]
                                        imgs.extend(sub_imgs)
                                if imgs:
                                    st.session_state['mh_drive_images'] = imgs
                                    st.session_state['mh_drive_folder_id'] = fid
                                    st.success(f"✅ Tìm thấy **{len(imgs)}** ảnh trên Drive!")
                                else:
                                    st.warning("⚠️ Không tìm thấy ảnh nào trong folder này.")
                            except Exception as e:
                                st.error(f"❌ Lỗi khi quét Drive: {e}")

                    if 'mh_drive_images' in st.session_state:
                        imgs_list = st.session_state['mh_drive_images']
                        st.caption(f"📋 {len(imgs_list)} ảnh: " + ", ".join([f"`{i['name']}`" for i in imgs_list[:10]]) + ("..." if len(imgs_list) > 10 else ""))
                        drive_images_ready = True

                stitch_mh = st.checkbox("🧩 Tự động nối dải ảnh trước khi dịch", value=False, help="Nếu ảnh bị cắt ngắn, ghép chúng lại thành dải dài (Stitching) sẽ giúp AI đọc chuẩn xác không bị đứt câu.")
            
                target_model = st.selectbox("🤖 AI Model (nếu dùng AI Quét & Dịch):", 
                                          [
                                              "gemini-3.8-flash",
                                              "gemini-3.6-flash",
                                              "gemini-3-flash-preview",
                                              "gemini-3.5-flash-lite",
                                              "gemini-3.1-flash-lite",
                                          ], 
                                          index=0, help="Ưu tiên các bản Flash đầy đủ (3.8 -> 3.6 -> 3-preview) để OCR/dịch chính xác; dùng Flash-Lite (3.5 -> 3.1) khi cần nhiều quota.")
                c_act1, c_act2 = st.columns(2)
                with c_act1:
                    manual_create_btn = st.button("✍️ Tạo Chapter Tự Dịch (Không dùng AI)", use_container_width=True, help="Lưu ảnh vào chapter mới và mở trình biên tập để tự dịch & bấm giờ ngay")
                with c_act2:
                    process_btn = st.button("🚀 Bắt đầu AI Quét & Dịch", type="primary", use_container_width=True)

                if (process_btn or manual_create_btn) and not uploaded_files and not drive_images_ready:
                    st.warning("⚠️ Vui lòng tải lên ít nhất 1 ảnh (hoặc quét folder Drive) trước!")
                elif process_btn and not client:
                    st.warning("⚠️ Chưa cấu hình Gemini API Key! Bạn vẫn có thể dùng nút **✍️ Tạo Chapter Tự Dịch** bên cạnh.")

                # --- TẢI ẢNH TỪ DRIVE NẾU CẦN ---
                if (process_btn or manual_create_btn) and drive_images_ready and not uploaded_files:
                    import PIL.Image as _PILImg
                    import io as _io
                    drive_img_list = st.session_state.get('mh_drive_images', [])
                    if drive_img_list:
                        status_dl = st.status(f"☁️ Đang tải {len(drive_img_list)} ảnh từ Drive...", expanded=True)
                        class DriveImg:
                            def __init__(self, name, img):
                                self.name = name
                                self.img = img
                        uploaded_files = []
                        for idx, dimg in enumerate(drive_img_list):
                            status_dl.write(f"📥 [{idx+1}/{len(drive_img_list)}] `{dimg['name']}`")
                            try:
                                img_bytes = download_file_to_bytes(dimg["id"])
                                pil_img = _PILImg.open(_io.BytesIO(img_bytes)).convert('RGB')
                                uploaded_files.append(DriveImg(dimg["name"], pil_img))
                            except Exception as e:
                                status_dl.write(f"   ⚠️ Lỗi tải `{dimg['name']}`: {e}")
                        status_dl.update(label=f"✅ Đã tải xong!", state="complete")
                        st.session_state['_mh_drive_sourced'] = True

                if (manual_create_btn or (process_btn and client)) and uploaded_files:
                    # target_model đã được lấy từ selectbox ở trên
                    log_action("Truyện Tranh", f"Ảnh: {len(uploaded_files)} | Session: {final_sess_name} | Model: {target_model}")
                    import PIL.Image
                
                    # --- STITCHING PRE-PROCESSING ---
                    files_to_process = []
                    if stitch_mh and len(uploaded_files) > 1:
                        status_stitch = st.status("🧩 Đang phân tích và ghép nối ảnh...", expanded=True)
                        # Sắp xếp thứ tự tự nhiên (Natural Sort) + xử lý Windows Duplicate (VD: ảnh (1) xếp sau ảnh gốc)
                        uploaded_files = sorted(uploaded_files, key=lambda x: get_windows_sort_key(x.name))
                        images = []
                        for uf in uploaded_files:
                            try:
                                im = PIL.Image.open(uf).convert('RGB')
                                images.append((uf.name, im))
                            except Exception:
                                pass
                    
                        if images:
                            stitched_chunks = []
                            current_chunk = []
                            current_h = 0
                            current_w = 0
                            MAX_HEIGHT = 4500
                        
                            for f, img in images:
                                if current_h + img.height > MAX_HEIGHT and current_chunk:
                                    stitched_chunks.append((current_chunk, current_w, current_h))
                                    current_chunk = [(f, img)]
                                    current_h = img.height
                                    current_w = img.width
                                else:
                                    current_chunk.append((f, img))
                                    current_h += img.height
                                    current_w = max(current_w, img.width)
                                
                            if current_chunk:
                                stitched_chunks.append((current_chunk, current_w, current_h))
                            
                            class StitchedImg:
                                def __init__(self, name, img):
                                    self.name = name
                                    self.img = img
                                
                            for i, (chunk, w, h) in enumerate(stitched_chunks):
                                canvas = PIL.Image.new('RGB', (w, h), (255, 255, 255))
                                y_offset = 0
                                for f, img in chunk:
                                    x_offset = (w - img.width) // 2
                                    canvas.paste(img, (x_offset, y_offset))
                                    y_offset += img.height
                            
                                fname = f"stitched_{i+1:03d}.jpg"
                                files_to_process.append(StitchedImg(fname, canvas))
                        
                            status_stitch.update(label=f"✅ Nối ảnh xong! (Ghép thành {len(files_to_process)} dải dài)", state="complete")
                
                    if not files_to_process:
                        if st.session_state.get('_mh_drive_sourced'):
                            # Drive images are already PIL objects with .name and .img
                            files_to_process = uploaded_files
                        else:
                            class RawImg:
                                def __init__(self, name, uf):
                                    self.name = name
                                    self.img = PIL.Image.open(uf).convert('RGB')
                            files_to_process = [RawImg(uf.name, uf) for uf in uploaded_files]
                
                    # --- TẠO THƯ MỤC VÀ LƯU ẢNH GỐC DẠNG JPEG NHẸ ĐỂ BACKUP ---
                    sess_dir = os.path.join(mh_hist_dir, final_sess_name)
                    sess_img_dir = os.path.join(sess_dir, 'images')
                    os.makedirs(sess_img_dir, exist_ok=True)
                
                    used_names = set()
                    for fo in files_to_process:
                        base_name, ext = os.path.splitext(fo.name)
                        jpg_name = f"{base_name}.jpg"
                        if jpg_name in used_names:
                            jpg_name = fo.name
                        used_names.add(jpg_name)
                        fo.name = jpg_name
                        save_path = os.path.join(sess_img_dir, fo.name)
                        if not os.path.exists(save_path):
                            save_img = fo.img.convert('RGB') if fo.img.mode != 'RGB' else fo.img
                            save_img.save(save_path, format='JPEG', quality=90)
                
                    if manual_create_btn:
                        _manual_script = "\n\n".join([f"📄 ẢNH: {fo.name}\n\n" for fo in files_to_process])
                        save_file(os.path.join(sess_dir, "script.txt"), _manual_script)
                        _td_manual = _mh_load_timer(sess_dir, final_sess_name)
                        _td_manual["mode"] = "manual"
                        _mh_save_timer(sess_dir, _td_manual)
                        st.session_state['current_mh_sess'] = final_sess_name
                        if 'mh_new_sess_def' in st.session_state:
                            del st.session_state['mh_new_sess_def']
                        st.toast(f"✅ Đã tạo chapter tự dịch `{final_sess_name}` ({len(files_to_process)} ảnh)!", icon="✍️")
                        st.rerun()

                    glossary = load_file(PATHS['glossary'])
                    notes = load_file(PATHS['notes'])
                
                    status = st.status(f"🚀 Đang chuẩn bị cắt và xử lý {len(files_to_process)} ảnh...", expanded=True)
                    bar = st.progress(0)
                
                    t0 = time.time()
                    MAX_H_LIMIT = 4500
                    sys_m = (
                        "You are an expert Manhwa/Webtoon translator and typesetter assistant. "
                        "Your primary task is to accurately OCR ALL Korean text from the image and translate it into natural Vietnamese.\n\n"
                        "CRITICAL EXHAUSTIVE EXTRACTION MANDATE:\n"
                        "- You MUST detect and extract 100% of all readable text in this image without skipping anything.\n"
                        "- Scan methodically panel-by-panel, from top to bottom, right to left.\n"
                        "- Do NOT skip small speech bubbles, whisper dialogues (dotted border), small handwritten side remarks/thoughts next to characters, rectangular narration/caption boxes, or system message/quest windows.\n"
                        "- If a single speech bubble contains multiple lines of text, join them into a SINGLE line separated by a space in both KR and VI.\n\n"
                        "Format your output cleanly and exactly like this:\n"
                        "[Người nói/narrator]\n"
                        "KR: <Exact Korean transcription in a SINGLE line>\n"
                        "<Natural Vietnamese translation in a SINGLE line>\n\n"
                        "CRITICAL RULES:\n"
                        "1. Speaker Identification: Identify who is speaking [Speaker/narrator] based on balloon tails, character appearance, and context. Use [Narrator] for narration boxes, [Độc thoại] for inner monologue, [SFX] for critical sound effects, or [Bóng thoại] if unsure.\n"
                        "2. Punctuation Matching (SUPREME RULE): Ensure punctuation marks and counts (!, ?, ..., ~, commas, quotes, ending marks) in the Vietnamese translation strictly match the Korean KR line.\n"
                        "3. '형' (Hyung): When Han Yoohyun addresses Han Yoojin as '형', always preserve it as 'Hyung' in Vietnamese.\n"
                        "4. Name Suffixes: Keep Korean name suffixes attached as romanized forms: '-아'/'-야' -> '-ah'/'-yah' (e.g. '유현아' -> 'Yoohyun-ah'), '-씨' -> '-ssi' (e.g. '성현제 씨' -> 'Sung Hyunjae-ssi', '성모 씨' -> 'Sungmo-ssi', '한유진 씨' -> 'Han Yoojin-ssi'), '-군' -> '-gun' (e.g. '한유진 군' -> 'Han Yoojin-gun').\n"
                        "5. Politeness & Nuance: For sentences ending in -요, do not overuse 'ạ'; keep Vietnamese natural. For formal honorifics like -했습니까, -하십시오, use complete subject-predicate structure and polite phrasing instead of adding 'ạ'.\n"
                        "6. Pronouns:\n"
                        "   - Han Yoojin (YJ) <-> Han Yoohyun (YH): Anh - Em (Yoohyun-ah / em trai) & Em - Anh (Hyung).\n"
                        "   - Sung Hyunjae (HJ) -> Han Yoojin (YJ): Tôi - Cậu (Han Yoojin-gun). Han Yoojin -> Sung Hyunjae: Tôi - Anh (Sung Hyunjae-ssi / Sungmo-ssi).\n"
                        "   - Park Yerim (YR) -> Han Yoojin (YJ): Tôi/Bọn mình - Chú/Ahjussi. Park Yerim -> Han Yoohyun: Tôi - Anh. Park Yerim -> Sung Hyunjae: Cháu - Chú.\n"
                        "   - Song Taewon (TW) <-> Han Yoojin (YJ): Tôi - Cậu (Han Yoojin-ssi) & Tôi - Anh.\n"
                        "   - Yoo Myungwoo (YMW): Tự xưng 'Tôi'."
                    )
                    prompt = f"--- GLOSSARY ---\n{glossary}\n\n--- NOTES ---\n{notes}\n\n--- TASK ---\nExtract ALL dialogues, captions, whispers, and side texts from this image exhaustively and translate them to Vietnamese. Keep them in reading order (top to bottom, right to left)."

                    # Cắt trước toàn bộ ảnh để chạy song song theo số API key
                    slice_tasks = []
                    results_grid = []
                    for i, file_obj in enumerate(files_to_process):
                        fname = file_obj.name
                        raw_img = file_obj.img
                        if raw_img.height > MAX_H_LIMIT:
                            slices = split_long_image(raw_img, max_h=MAX_H_LIMIT, overlap=200)
                            status.write(f"✂️ Ảnh `{fname}` dài ({raw_img.height}px), chia thông minh {len(slices)} phần (max {MAX_H_LIMIT}px)...")
                        else:
                            slices = [raw_img]
                        results_grid.append([""] * len(slices))
                        for s_idx, slc_img in enumerate(slices):
                            slice_tasks.append((i, s_idx, len(slices), fname, slc_img))

                    max_workers = min(4, rotator.total) if rotator and rotator.total > 0 else 2
                    total_tasks = len(slice_tasks)
                    status.write(f"⚡ Chạy song song {total_tasks} lát ảnh trên {max_workers} luồng...")

                    def _process_slice(task):
                        img_idx, s_idx, n_slices, fname, slc_img = task
                        optimized_img = optimize_image_for_api(slc_img)
                        contents = [optimized_img, prompt]
                        max_attempts = 2
                        slice_res = ""
                        for attempt in range(1, max_attempts + 1):
                            try:
                                res = generate_with_retry(target_model, contents, sys_m, None, temp=0.1)
                                if res and res.strip():
                                    slice_res = res.strip()
                                    break
                                if attempt < max_attempts:
                                    time.sleep(3)
                                else:
                                    slice_res = f"[LỖI: AI KHÔNG TRẢ VỀ KẾT QUẢ PHẦN {s_idx+1}]"
                            except Exception as e:
                                if attempt < max_attempts:
                                    time.sleep(3)
                                else:
                                    slice_res = f"[LỖI HỆ THỐNG PHẦN {s_idx+1}: {e}]"
                        return img_idx, s_idx, n_slices, fname, slice_res

                    def _build_script_text():
                        blocks = []
                        for idx, fo in enumerate(files_to_process):
                            parts_done = [p for p in results_grid[idx] if p]
                            if parts_done:
                                blocks.append(f"📄 ẢNH: {fo.name}\n\n" + "\n\n".join(parts_done) + "\n")
                        return "\n\n".join(blocks)

                    import concurrent.futures
                    completed = 0
                    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                        futures = [executor.submit(_process_slice, t) for t in slice_tasks]
                        for future in concurrent.futures.as_completed(futures):
                            img_idx, s_idx, n_slices, fname, slice_res = future.result()
                            results_grid[img_idx][s_idx] = slice_res
                            completed += 1
                            part_info = f" (Phần {s_idx+1}/{n_slices})" if n_slices > 1 else ""
                            bar.progress(completed / max(1, total_tasks), f"Đang quét song song {completed}/{total_tasks} lát ảnh...")
                            status.write(f"   ✅ Xong `{fname}`{part_info}")
                            if completed % max_workers == 0 or completed == total_tasks:
                                save_file(os.path.join(sess_dir, "script.txt"), _build_script_text())

                    save_file(os.path.join(sess_dir, "script.txt"), _build_script_text())
                    _ai_scan_elapsed = round(time.time() - t0, 1)
                    _td_scan = _mh_load_timer(sess_dir, final_sess_name)
                    _td_scan["ai_scan_seconds"] = round(float(_td_scan.get("ai_scan_seconds", 0.0) or 0.0) + _ai_scan_elapsed, 1)
                    _mh_save_timer(sess_dir, _td_scan)
                    bar.progress(1.0, "✅ Hoàn tất tiến trình hiện tại!")
                    status.update(label=f"✅ Kết thúc quá trình quét (Save Backup) trong {_ai_scan_elapsed:.0f}s", state="complete")
                
                    st.balloons()
                    st.session_state['current_mh_sess'] = final_sess_name
                    if 'mh_new_sess_def' in st.session_state: del st.session_state['mh_new_sess_def']
                    st.rerun()
            
            elif sess_choice != "+ TẠO PHIÊN BẢN MỚI":
                # Mode: View and Edit existing history
                sess_dir = os.path.join(mh_hist_dir, sess_choice)
                sess_script_path = os.path.join(sess_dir, "script.txt")
                sess_img_dir = os.path.join(sess_dir, "images")
            
                if st.session_state.get(f'_mh_refreshed_{sess_choice}'):
                    del st.session_state[f'_mh_refreshed_{sess_choice}']
                    st.toast("🔄 Đã nạp lại toàn bộ text mới nhất từ file script.txt!", icon="✅")

                if st.session_state.get(f'_mh_saved_{sess_choice}'):
                    del st.session_state[f'_mh_saved_{sess_choice}']
                    st.toast("💾 Đã lưu toàn bộ bản dịch thành công!", icon="✅")

                mh_content = load_file(sess_script_path)
            
                # Helper: Parse master script into a dict of {filename: content}
                import re
                parts = re.split(r'📄 ẢNH: (.*?)\n', mh_content)
                parsed_data = {}
                if len(parts) > 1:
                    for i in range(1, len(parts), 2):
                        fname = parts[i].strip()
                        text = parts[i+1].strip() if i+1 < len(parts) else ""
                        parsed_data[fname] = text
            
                # Lấy thời gian sửa đổi gần nhất của script.txt để người dùng tiện đối chiếu
                script_mtime_str = ""
                if os.path.exists(sess_script_path):
                    mtime = os.path.getmtime(sess_script_path)
                    dt = datetime.fromtimestamp(mtime, tz=timezone(timedelta(hours=7)))
                    script_mtime_str = dt.strftime("%H:%M:%S (%d/%m/%Y)")

                def _render_copy_chapter_btn(text_val: str, dom_id: str, label: str = "📋 Copy toàn bộ chap"):
                    import json as _json
                    payload = _json.dumps(text_val or "")
                    components.html(
                        f"""
                        <style>
                            html, body {{
                                margin: 0;
                                padding: 0;
                                overflow: hidden;
                                background: transparent;
                            }}
                        </style>
                        <div style="margin:0;padding:0;">
                            <button id="{dom_id}" style="
                                width:100%;height:40px;box-sizing:border-box;border-radius:8px;
                                border:1px solid #d0d7de;background:#ffffff;color:#1f2328;
                                font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
                                font-size:14px;font-weight:500;cursor:pointer;
                                display:flex;align-items:center;justify-content:center;gap:6px;
                                transition:all 0.15s ease;
                            " onmouseover="this.style.borderColor='#0d9488';this.style.color='#0d9488';"
                              onmouseout="this.style.borderColor='#d0d7de';this.style.color='#1f2328';">
                                {label}
                            </button>
                        </div>
                        <script>
                        (function() {{
                            const btn = document.getElementById("{dom_id}");
                            const text = {payload};
                            btn.addEventListener("click", async () => {{
                                try {{
                                    await navigator.clipboard.writeText(text);
                                }} catch (e) {{
                                    const ta = document.createElement("textarea");
                                    ta.value = text;
                                    ta.style.position = "fixed";
                                    ta.style.opacity = "0";
                                    document.body.appendChild(ta);
                                    ta.select();
                                    document.execCommand("copy");
                                    document.body.removeChild(ta);
                                }}
                                const orig = btn.innerHTML;
                                btn.innerHTML = "✅ Đã copy!";
                                btn.style.borderColor = "#0d9488";
                                btn.style.color = "#0d9488";
                                setTimeout(() => {{ btn.innerHTML = orig; }}, 2000);
                            }});
                        }})();
                        </script>
                        """,
                        height=40,
                    )

                col_title, col_copy_top, col_ref_btn = st.columns([2.6, 1.2, 1.2])
                with col_title:
                    st.markdown(f"#### 📑 Biên tập Chapter: {sess_choice}")
                    if script_mtime_str:
                        st.caption(f"🕒 File `script.txt` cập nhật lần cuối: **{script_mtime_str}**")
                with col_copy_top:
                    _render_copy_chapter_btn(mh_content, f"mh_copy_top_{sess_choice}")
                with col_ref_btn:
                    if st.button("🔄 Nạp lại text (Refresh)", key=f"btn_refresh_header_{sess_choice}", use_container_width=True, help="Tải lại toàn bộ kịch bản từ file script.txt trên ổ đĩa (trong trường hợp vừa sửa trực tiếp trong code/file)."):
                        st.session_state[f'_mh_ver_{sess_choice}'] = st.session_state.get(f'_mh_ver_{sess_choice}', 0) + 1
                        for k in list(st.session_state.keys()):
                            if k.startswith(f"mh_edit_{sess_choice}_") or k.startswith(f"mh_raw_edit_{sess_choice}"):
                                del st.session_state[k]
                        st.session_state[f'_mh_refreshed_{sess_choice}'] = True
                        st.rerun()

                # --- BỘ ĐẾM THỜI GIAN DỊCH CHAPTER (LIVE STOPWATCH) ---
                _t_data = _mh_load_timer(sess_dir, sess_choice)
                _t_key = f"_mh_timer_state_{sess_choice}"
                if _t_key not in st.session_state:
                    st.session_state[_t_key] = {
                        "base_seconds": float(_t_data.get("manual_seconds", 0.0) or 0.0),
                        "start_ts": time.time(),
                        "is_running": False,  # Mặc định chờ người dùng bấm Bắt đầu dịch, không tự đếm khi mới mở xem
                    }
                _t_state = st.session_state[_t_key]
                _ai_sec = float(_t_data.get("ai_scan_seconds", 0.0) or 0.0)
                _is_done_ch = bool(_t_data.get("is_completed", False))
                if _is_done_ch and _t_state["is_running"]:
                    _t_state["is_running"] = False
                _cur_manual_sec = _t_state["base_seconds"] + (
                    max(0.0, time.time() - _t_state["start_ts"]) if _t_state["is_running"] else 0.0
                )

                def _flush_mh_timer(mark_completed=None, keep_running=None):
                    _now_ts = time.time()
                    _elapsed = _t_state["base_seconds"] + (
                        max(0.0, _now_ts - _t_state["start_ts"]) if _t_state["is_running"] else 0.0
                    )
                    _t_state["base_seconds"] = _elapsed
                    _t_state["start_ts"] = _now_ts
                    if keep_running is not None:
                        _t_state["is_running"] = keep_running
                    _td = _mh_load_timer(sess_dir, sess_choice)
                    _td["manual_seconds"] = round(_elapsed, 1)
                    if mark_completed is not None:
                        _td["is_completed"] = mark_completed
                    _mh_save_timer(sess_dir, _td)
                    return _elapsed, _td

                with st.container(border=True):
                    _status_text = "Đang đếm" if _t_state["is_running"] else ("Đã chốt chap" if _is_done_ch else ("Tạm dừng" if _cur_manual_sec > 0 else "Chờ bắt đầu"))
                    _dot_color = "#10b981" if _t_state["is_running"] else ("#0d9488" if _is_done_ch else "#f59e0b")
                    _ai_badge_txt = f"AI quét: {_mh_fmt_duration(_ai_sec)}" if _ai_sec > 0 else "AI quét: 0s"
                    _timer_dom_id = f"mh_sw_{abs(hash(sess_choice))}"
                    components.html(
                        f"""
                        <style>
                            html, body {{ margin:0; padding:0; overflow:hidden; background:transparent; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif; }}
                            .sw-bar {{
                                display:flex; align-items:center; justify-content:space-between; gap:16px;
                                height:44px; padding:0 14px; border-radius:8px; box-sizing:border-box;
                                border:1px solid #e2e8f0; background:#f8fafc; color:#1f2328; white-space:nowrap;
                            }}
                            .sw-left {{ display:flex; align-items:center; gap:8px; font-size:13px; font-weight:500; }}
                            .sw-dot {{ width:9px; height:9px; border-radius:50%; background:{_dot_color}; display:inline-block; flex-shrink:0; }}
                            .sw-time {{ font-family:'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace; font-size:18px; font-weight:700; color:#0f172a; letter-spacing:0.5px; }}
                            .sw-meta {{ font-size:13px; color:#475569; white-space:nowrap; }}
                        </style>
                        <div class="sw-bar">
                            <div class="sw-left">
                                <span class="sw-dot"></span>
                                <span>⏱️ Thời gian dịch ({_status_text}):</span>
                                <span id="{_timer_dom_id}" class="sw-time">{_mh_fmt_clock(_cur_manual_sec)}</span>
                            </div>
                            <div class="sw-meta">{_ai_badge_txt} &nbsp;|&nbsp; Tổng chap: <strong id="{_timer_dom_id}_tot">{_mh_fmt_clock(_cur_manual_sec + _ai_sec)}</strong></div>
                        </div>
                        <script>
                        (function() {{
                            let sec = {int(_cur_manual_sec)};
                            const aiSec = {int(_ai_sec)};
                            const running = {"true" if _t_state["is_running"] else "false"};
                            const el = document.getElementById("{_timer_dom_id}");
                            const elTot = document.getElementById("{_timer_dom_id}_tot");
                            function fmt(t) {{
                                const h = Math.floor(t / 3600);
                                const m = Math.floor((t % 3600) / 60);
                                const s = t % 60;
                                return String(h).padStart(2,'0') + ':' + String(m).padStart(2,'0') + ':' + String(s).padStart(2,'0');
                            }}
                            if (running) {{
                                setInterval(() => {{
                                    sec += 1;
                                    if (el) el.textContent = fmt(sec);
                                    if (elTot) elTot.textContent = fmt(sec + aiSec);
                                }}, 1000);
                            }}
                        }})();
                        </script>
                        """,
                        height=46,
                    )
                    if _is_done_ch:
                        _tc_info, _tc_reopen = st.columns([2, 1])
                        with _tc_info:
                            st.caption("🔒 Chapter này đã chốt thời gian hoàn thành. Bấm **🔓 Mở lại** nếu muốn tiếp tục biên tập & tính giờ.")
                        with _tc_reopen:
                            if st.button("🔓 Mở lại", key=f"mh_sw_reopen_{sess_choice}", use_container_width=True, help="Mở khóa để tiếp tục tính giờ biên tập cho chap này"):
                                _flush_mh_timer(mark_completed=False, keep_running=True)
                                st.rerun()
                    else:
                        _tc_pause, _tc_done, _tc_reset = st.columns(3)
                        with _tc_pause:
                            if _t_state["is_running"]:
                                if st.button("⏸️ Tạm dừng", key=f"mh_sw_pause_{sess_choice}", use_container_width=True):
                                    _flush_mh_timer(keep_running=False)
                                    st.rerun()
                            else:
                                _start_lbl = "▶️ Tiếp tục" if _cur_manual_sec > 0 else "▶️ Bắt đầu dịch"
                                if st.button(_start_lbl, key=f"mh_sw_resume_{sess_choice}", type="primary", use_container_width=True):
                                    _t_state["start_ts"] = time.time()
                                    _t_state["is_running"] = True
                                    st.rerun()
                        with _tc_done:
                            if st.button("✅ Chốt chap", key=f"mh_sw_done_{sess_choice}", use_container_width=True, help="Lưu thời gian và đánh dấu đã hoàn thành chap này để đưa vào thống kê TB/chap"):
                                _el, _td_done = _flush_mh_timer(mark_completed=True, keep_running=False)
                                _tot_s = _el + float(_td_done.get("ai_scan_seconds", 0.0) or 0.0)
                                st.toast(f"🏁 Đã chốt chap `{sess_choice}` — Tổng thời gian: {_mh_fmt_duration(_tot_s)}", icon="✅")
                                st.rerun()
                        with _tc_reset:
                            if st.button("🔄 Đặt lại", key=f"mh_sw_reset_{sess_choice}", use_container_width=True, help="Đặt lại bộ đếm biên tập về 0"):
                                _t_state["base_seconds"] = 0.0
                                _t_state["start_ts"] = time.time()
                                _t_state["is_running"] = False
                                _td_r = _mh_load_timer(sess_dir, sess_choice)
                                _td_r["manual_seconds"] = 0.0
                                _td_r["is_completed"] = False
                                _mh_save_timer(sess_dir, _td_r)
                                st.rerun()

                # Danh sách ảnh: Ưu tiên đọc từ script.txt (bảo toàn trên Git), kết hợp với ảnh cục bộ trên đĩa
                script_img_names = list(parsed_data.keys())
                disk_imgs = sorted(os.listdir(sess_img_dir)) if os.path.exists(sess_img_dir) else []
                
                if script_img_names:
                    saved_imgs = list(script_img_names)
                    for di in disk_imgs:
                        if di not in saved_imgs:
                            saved_imgs.append(di)
                else:
                    saved_imgs = disk_imgs

                if not disk_imgs:
                    st.info("ℹ️ **Lưu ý Git:** Thư mục ảnh cục bộ không có trên máy (do `.gitignore` loại trừ file ảnh để tránh phình dung lượng repository). Kịch bản dịch vẫn được nạp đầy đủ 100% bên dưới.")

                # Tùy chọn nạp/bổ sung ảnh gốc cho chapter nếu người dùng muốn xem song song
                with st.expander("📤 Nạp / Bổ sung ảnh gốc cho Chapter này (tùy chọn)", expanded=not bool(disk_imgs) and not bool(saved_imgs)):
                    st.caption("Nếu bạn có sẵn các file ảnh gốc của chapter này, hãy tải lên để xem ảnh trực quan song song cùng bản dịch.")
                    uploaded_patch_imgs = st.file_uploader(
                        "Chọn các file ảnh:",
                        accept_multiple_files=True,
                        type=['png', 'jpg', 'jpeg', 'webp', 'avif'],
                        key=f"upload_patch_{sess_choice}"
                    )
                    if uploaded_patch_imgs:
                        if st.button("💾 Lưu ảnh vào Chapter", key=f"btn_save_patch_{sess_choice}", type="secondary"):
                            os.makedirs(sess_img_dir, exist_ok=True)
                            for uf in uploaded_patch_imgs:
                                out_p = os.path.join(sess_img_dir, uf.name)
                                with open(out_p, "wb") as f:
                                    f.write(uf.getbuffer())
                            st.success(f"✅ Đã lưu {len(uploaded_patch_imgs)} ảnh vào thư mục `{sess_choice}/images`!")
                            st.rerun()

                # Tính năng: Dịch lại các ảnh lỗi (không báo lỗi giả cho chap tự dịch thủ công khi ô dịch còn trống)
                _is_manual_mode = _t_data.get("mode") == "manual"
                failed_imgs = []
                for img_name in saved_imgs:
                    text = parsed_data.get(img_name, "").strip()
                    if "[LỖI" in text or (not _is_manual_mode and text == ""):
                        failed_imgs.append(img_name)
                    
                if failed_imgs and saved_imgs:
                    available_failed = [f for f in failed_imgs if os.path.exists(os.path.join(sess_img_dir, f))] if os.path.exists(sess_img_dir) else []
                    if available_failed:
                        st.warning(f"⚠️ Phát hiện {len(failed_imgs)} ảnh bị lỗi trong quá trình dịch ({len(available_failed)} ảnh có sẵn file gốc để quét lại).")
                        if st.button("🔄 Dịch lại các ảnh bị lỗi", type="primary", use_container_width=True):
                            if not client:
                                st.warning("⚠️ Cấu hình Gemini API Key trước khi dùng AI dịch lại ảnh lỗi.")
                                st.stop()
                            import PIL.Image
                            glossary = load_file(PATHS['glossary'])
                            notes = load_file(PATHS['notes'])
                            target_model = "gemini-3.1-flash-lite"
                        
                            status_retry = st.status(f"🚀 Đang dịch lại {len(available_failed)} ảnh lỗi...", expanded=True)
                            bar_retry = st.progress(0)
                        
                            for i, fname in enumerate(available_failed):
                                bar_retry.progress(i / len(available_failed), f"Đang quét lại ảnh {i+1}/{len(available_failed)}...")
                                status_retry.write(f"🖼️ Đang quét lại: `{fname}`")
                            
                                img_path = os.path.join(sess_img_dir, fname)
                                if not os.path.exists(img_path):
                                    status_retry.write(f"   ❌ Không tìm thấy file gốc `{fname}`.")
                                    continue
                                
                                max_attempts = 3
                                for attempt in range(1, max_attempts + 1):
                                    try:
                                        raw_img = PIL.Image.open(img_path).convert('RGB')
                                        optimized_img = optimize_image_for_api(raw_img)
                                    
                                        sys_m = (
                                            "You are an expert Manhwa/Webtoon translator and typesetter assistant. "
                                            "Your primary task is to accurately OCR ALL Korean text from the image and translate it into natural Vietnamese.\n\n"
                                            "CRITICAL EXHAUSTIVE EXTRACTION MANDATE:\n"
                                            "- You MUST detect and extract 100% of all readable text in this image without skipping anything.\n"
                                            "- Scan methodically panel-by-panel, from top to bottom, right to left.\n"
                                            "- Do NOT skip small speech bubbles, whisper dialogues (dotted border), small handwritten side remarks/thoughts next to characters, rectangular narration/caption boxes, or system message/quest windows.\n"
                                            "- If a single speech bubble contains multiple lines of text, join them into a SINGLE line separated by a space in both KR and VI.\n\n"
                                            "Format your output cleanly and exactly like this:\n"
                                            "[Người nói/narrator]\n"
                                            "KR: <Exact Korean transcription in a SINGLE line>\n"
                                            "<Natural Vietnamese translation in a SINGLE line>\n\n"
                                            "CRITICAL RULES:\n"
                                            "1. Speaker Identification: Identify who is speaking [Speaker/narrator] based on balloon tails, character appearance, and context. Use [Narrator] for narration boxes, [Độc thoại] for inner monologue, [SFX] for critical sound effects, or [Bóng thoại] if unsure.\n"
                                            "2. Punctuation Matching (SUPREME RULE): Ensure punctuation marks and counts (!, ?, ..., ~, commas, quotes, ending marks) in the Vietnamese translation strictly match the Korean KR line.\n"
                                            "3. '형' (Hyung): When Han Yoohyun addresses Han Yoojin as '형', always preserve it as 'Hyung' in Vietnamese.\n"
                                            "4. Name Suffixes: Keep Korean name suffixes attached as romanized forms: '-아'/'-야' -> '-ah'/'-yah' (e.g. '유현아' -> 'Yoohyun-ah'), '-씨' -> '-ssi' (e.g. '성현제 씨' -> 'Sung Hyunjae-ssi', '성모 씨' -> 'Sungmo-ssi', '한유진 씨' -> 'Han Yoojin-ssi'), '-군' -> '-gun' (e.g. '한유진 군' -> 'Han Yoojin-gun').\n"
                                            "5. Politeness & Nuance: For sentences ending in -요, do not overuse 'ạ'; keep Vietnamese natural. For formal honorifics like -했습니까, -하십시오, use complete subject-predicate structure and polite phrasing instead of adding 'ạ'.\n"
                                            "6. Pronouns:\n"
                                            "   - Han Yoojin (YJ) <-> Han Yoohyun (YH): Anh - Em (Yoohyun-ah / em trai) & Em - Anh (Hyung).\n"
                                            "   - Sung Hyunjae (HJ) -> Han Yoojin (YJ): Tôi - Cậu (Han Yoojin-gun). Han Yoojin -> Sung Hyunjae: Tôi - Anh (Sung Hyunjae-ssi / Sungmo-ssi).\n"
                                            "   - Park Yerim (YR) -> Han Yoojin (YJ): Tôi/Bọn mình - Chú/Ahjussi. Park Yerim -> Han Yoohyun: Tôi - Anh. Park Yerim -> Sung Hyunjae: Cháu - Chú.\n"
                                            "   - Song Taewon (TW) <-> Han Yoojin (YJ): Tôi - Cậu (Han Yoojin-ssi) & Tôi - Anh.\n"
                                            "   - Yoo Myungwoo (YMW): Tự xưng 'Tôi'."
                                        )
                                    
                                        prompt = f"--- GLOSSARY ---\n{glossary}\n\n--- NOTES ---\n{notes}\n\n--- TASK ---\nExtract ALL dialogues, captions, whispers, and side texts from this image exhaustively and translate them to Vietnamese. Keep them in reading order (top to bottom, right to left)."
                                    
                                        contents = [optimized_img, prompt]
                                        res = generate_with_retry(target_model, contents, sys_m, status_retry)
                                    
                                        if res and res.strip() and "[LỖI" not in res:
                                            parsed_data[fname] = res.strip()
                                            status_retry.write(f"   ✅ Xong `{fname}`")
                                            # Cập nhật master script ngay lập tức
                                            reconstructed = "\n\n".join([f"📄 ẢNH: {n}\n\n{parsed_data.get(n, '')}\n" for n in saved_imgs])
                                            save_file(sess_script_path, reconstructed)
                                            time.sleep(15) 
                                            break # Thành công
                                        else:
                                            if attempt < max_attempts:
                                                status_retry.write(f"   ⚠️ Thất bại `{fname}` (Lần {attempt}/{max_attempts}). Đang thử lại sau 20s...")
                                                time.sleep(20)
                                            else:
                                                status_retry.write(f"   ❌ Bỏ qua `{fname}` sau {max_attempts} lần thử.")
                                    except Exception as e:
                                        if attempt < max_attempts:
                                            status_retry.write(f"   ⚠️ Lỗi `{fname}` (Lần {attempt}/{max_attempts}): {e}. Đang thử lại sau 20s...")
                                            time.sleep(20)
                                        else:
                                            status_retry.write(f"   ❌ Bỏ qua `{fname}` do lỗi hệ thống.")
                                        
                            bar_retry.progress(1.0, "✅ Hoàn tất dịch lại!")
                            status_retry.update(label=f"✅ Đã xử lý xong các ảnh lỗi", state="complete")
                            st.rerun()
                    else:
                        st.warning(f"⚠️ Phát hiện {len(failed_imgs)} ảnh bị lỗi trong kịch bản. (Cần tải ảnh gốc lên ở mục phía trên để AI có thể quét lại).")

                if saved_imgs:
                    st.divider()
                
                    # Individual image-text rows
                    new_parsed_data = {}
                    save_clicked = False
                    for idx, img_name in enumerate(saved_imgs):
                        st.markdown(f"🖼️ **{img_name}**")
                        c1, c2 = st.columns([1, 1])
                        img_path = os.path.join(sess_img_dir, img_name) if os.path.exists(sess_img_dir) else ""
                        with c1:
                            if img_path and os.path.exists(img_path):
                                render_safe_image(img_path, use_container_width=True)
                            else:
                                st.info(f"📷 Không tìm thấy file ảnh `{img_name}` trên máy này.\n\n*(Ảnh không lưu trên Git)*")
                        with c2:
                            st.markdown('<div class="sticky-anchor"></div>', unsafe_allow_html=True)
                            current_val = parsed_data.get(img_name, "")
                            st.markdown('<style>textarea[aria-label="Bản dịch:"] { font-size: 26px !important; line-height: 1.5 !important; }</style>', unsafe_allow_html=True)
                            ver = st.session_state.get(f'_mh_ver_{sess_choice}', 0)
                            input_val = st.text_area("Bản dịch:", current_val, height=500, key=f"mh_edit_{sess_choice}_{img_name}_v{ver}")
                            new_parsed_data[img_name] = input_val
                            if st.button("💾 Lưu tất cả thay đổi", type="primary", use_container_width=True, key=f"mh_save_page_{sess_choice}_{idx}", help="Lưu ngay toàn bộ bản dịch của tất cả các page vào file script.txt"):
                                save_clicked = True
                        st.divider()

                    # Reconstruct script for saving/downloading
                    reconstructed_script = "\n\n".join([f"📄 ẢNH: {n}\n\n{new_parsed_data.get(n, '')}\n" for n in saved_imgs])

                    if save_clicked:
                        save_file(sess_script_path, reconstructed_script)
                        _flush_mh_timer()
                        st.session_state[f'_mh_saved_{sess_choice}'] = True
                        st.rerun()

                    # Check Google API availability
                    try:
                        from scripts.google_helper import is_configured as _gd_check, create_google_doc, get_root_folder_id, create_subfolder as _gd_mkdir
                        _has_gdocs = _gd_check()
                    except ImportError:
                        try:
                            from google_helper import is_configured as _gd_check, create_google_doc, get_root_folder_id, create_subfolder as _gd_mkdir
                            _has_gdocs = _gd_check()
                        except Exception:
                            _has_gdocs = False

                    # Bottom Actions
                    if _has_gdocs:
                        col_ref, col_copy_btm, col_dl, col_gdoc = st.columns([1, 1, 1, 1])
                    else:
                        col_ref, col_copy_btm, col_dl = st.columns([1, 1, 1])
                        col_gdoc = None

                    with col_ref:
                        if st.button("🔄 Nạp lại từ file", use_container_width=True, key=f"mh_ref_bottom_{sess_choice}", help="Hủy các sửa đổi trên web chưa lưu và nạp lại text mới nhất từ file script.txt"):
                            st.session_state[f'_mh_ver_{sess_choice}'] = st.session_state.get(f'_mh_ver_{sess_choice}', 0) + 1
                            for k in list(st.session_state.keys()):
                                if k.startswith(f"mh_edit_{sess_choice}_") or k.startswith(f"mh_raw_edit_{sess_choice}"):
                                    del st.session_state[k]
                            st.session_state[f'_mh_refreshed_{sess_choice}'] = True
                            st.rerun()

                    with col_copy_btm:
                        _render_copy_chapter_btn(reconstructed_script, f"mh_copy_btm_{sess_choice}")

                    with col_dl:
                         st.download_button("⬇️ Tải Kịch bản (.txt)", reconstructed_script, 
                                           f"{sess_choice}.txt", use_container_width=True)

                    if col_gdoc is not None:
                        with col_gdoc:
                            if st.button("📤 Đẩy lên Google Docs", use_container_width=True, key="mh_push_gdoc"):
                                st.session_state['_show_gdoc_options'] = True

                    if st.session_state.get('_show_gdoc_options'):
                        try:
                            from scripts.google_helper import parse_folder_id_from_url as _parse_fid
                        except ImportError:
                            from google_helper import parse_folder_id_from_url as _parse_fid
                        gdoc_folder_input = st.text_input(
                            "📂 Folder Drive của Chapter (VD: folder '156'):",
                            placeholder="Paste link folder chapter trên Drive...",
                            key="gdoc_folder_input",
                            help="Doc sẽ được tạo trực tiếp trong folder này với tên '{chapter}'"
                        )
                        if st.button("✅ Xác nhận đẩy lên Docs", type="primary", key="gdoc_confirm"):
                            with st.spinner("☁️ Đang tạo Google Doc..."):
                                try:
                                    if gdoc_folder_input.strip():
                                        target_fid = _parse_fid(gdoc_folder_input)
                                    else:
                                        target_fid = get_root_folder_id()
                                    
                                    import re
                                    gdoc_script = reconstructed_script
                                    # 1. Bỏ "KR: " và "VI: "
                                    gdoc_script = re.sub(r'^(?:KR|VI):\s*', '', gdoc_script, flags=re.MULTILINE | re.IGNORECASE)
                                
                                    # 2. Rút gọn ghi chú ẢNH
                                    parts = gdoc_script.split("📄 ẢNH: ")
                                    if len(parts) > 1:
                                        processed_gdoc = parts[0]
                                        current_group = None
                                        for part in parts[1:]:
                                            lines = part.split('\n', 1)
                                            img_name = lines[0].strip()
                                            content = lines[1] if len(lines) > 1 else ""
                                        
                                            group_name = img_name.split('_')[0] if '_' in img_name else img_name.rsplit('.', 1)[0]
                                        
                                            if group_name != current_group:
                                                processed_gdoc += f"\n📄 ẢNH: {group_name}\n"
                                                current_group = group_name
                                        
                                            processed_gdoc += content
                                    
                                        # Cleanup multiple newlines
                                        gdoc_script = re.sub(r'\n{3,}', '\n\n', processed_gdoc).strip()

                                    # Đặt Doc trực tiếp trong folder chapter, tên "{chapter}"
                                    result = create_google_doc(
                                        title=f"{sess_choice}",
                                        content=gdoc_script,
                                        folder_id=target_fid,
                                    )
                                    st.success(f"✅ Đã tạo Google Doc!")
                                    st.markdown(f"🔗 [Mở Google Docs]({result['doc_url']})")
                                    log_action("Google Docs", f"Tạo Doc: {sess_choice}")
                                    st.session_state['_show_gdoc_options'] = False
                                except Exception as e:
                                    st.error(f"❌ Lỗi tạo Google Doc: {e}")

                else:
                    st.info("Chưa có danh sách ảnh nào được ghi nhận cho Lịch sử này.")
                    ver = st.session_state.get(f'_mh_ver_{sess_choice}', 0)
                    mh_raw_edit = st.text_area("Nội dung kịch bản:", mh_content, height=600, key=f"mh_raw_edit_{sess_choice}_v{ver}")
                    c_raw_save, c_raw_copy, c_raw_ref = st.columns([1, 1, 1])
                    with c_raw_save:
                        if st.button("💾 Lưu thay đổi", type="primary", key="mh_raw_save", use_container_width=True):
                            save_file(sess_script_path, mh_raw_edit)
                            _flush_mh_timer()
                            st.success("✅ Đã lưu kịch bản!")
                            st.rerun()
                    with c_raw_copy:
                        _render_copy_chapter_btn(mh_raw_edit, f"mh_copy_raw_{sess_choice}")
                    with c_raw_ref:
                        if st.button("🔄 Nạp lại text (Refresh)", key=f"mh_raw_refresh_{sess_choice}", use_container_width=True, help="Nạp lại nội dung từ file script.txt"):
                            if f"mh_raw_edit_{sess_choice}" in st.session_state:
                                del st.session_state[f"mh_raw_edit_{sess_choice}"]
                            st.session_state[f'_mh_refreshed_{sess_choice}'] = True
                            st.rerun()

    # =================== TAB 6: TẢI TRUYỆN ===================
if tabs.is_active(6):
    with tabs[6]:
        st.markdown("#### 📥 Tải ảnh truyện tranh hàng loạt")
        st.caption("Công cụ này sử dụng `gallery-dl` để tự động cào ảnh gốc từ các trang truyện (Naver, Kakao, Webtoons...) về rồi nén thành file ZIP cho bạn.")
    
        dl_url = st.text_input("🔗 Nhập Link Truyện (URL):", placeholder="https://comic.naver.com/webtoon/detail?titleId=...")
        stitch_images = st.checkbox("🧩 Tự động nối các dải ảnh bị cắt đứt (Stitching)", value=True, help="Ghép nối liền mạch các ảnh bị cắt ngắn (VD: Webtoon) thành 1 dải ảnh dài. Giới hạn 15,000px cấu hình mỗi file ảnh để tránh quá khổ cho AI và trình xem.")
    
        c1, c2 = st.columns([1, 1])
        with c1:
            submit_dl = st.button("🚀 Bắt đầu Tải & Nén", type="primary", use_container_width=True)
        
        if submit_dl:
            if not dl_url.strip():
                st.error("❌ Link không được bỏ trống!")
            else:
                log_action("Tải Truyện", f"URL: {dl_url[:40]}...")
                import tempfile, subprocess
            
                with st.spinner("⏳ Đang cào ảnh từ Web... Xin vui lòng đợi, quá trình này có thể mất vài phút! (Không F5 hay đóng trang)"):
                    tmp_dir = tempfile.mkdtemp()
                    zip_path = os.path.join(tempfile.gettempdir(), f"manhwa_{int(time.time())}")
                    try:
                        # Execute gallery-dl module
                        res = subprocess.run([sys.executable, "-m", "gallery_dl", "--directory", tmp_dir, dl_url], capture_output=True, text=True)
                    
                        # Optional stitching logic
                        if stitch_images:
                            import PIL.Image
                            for root, dirs, files in os.walk(tmp_dir):
                                img_files = [f for f in files if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.gif'))]
                                if not img_files:
                                    continue
                            
                                # Sort properly using natural sorting + Windows Duplicate handling
                                img_files.sort(key=get_windows_sort_key)
                            
                                images = []
                                for f in img_files:
                                    try:
                                        img = PIL.Image.open(os.path.join(root, f))
                                        if img.mode != 'RGB':
                                            img = img.convert('RGB')
                                        images.append((f, img))
                                    except Exception:
                                        pass
                            
                                if not images:
                                    continue
                            
                                stitched_chunks = []
                                current_chunk = []
                                current_h = 0
                                current_w = 0
                                MAX_HEIGHT = 15000
                            
                                for f, img in images:
                                    if current_h + img.height > MAX_HEIGHT and current_chunk:
                                        stitched_chunks.append((current_chunk, current_w, current_h))
                                        current_chunk = [(f, img)]
                                        current_h = img.height
                                        current_w = img.width
                                    else:
                                        current_chunk.append((f, img))
                                        current_h += img.height
                                        current_w = max(current_w, img.width)
                                    
                                if current_chunk:
                                    stitched_chunks.append((current_chunk, current_w, current_h))
                                
                                # Create new images and delete old ones
                                for i, (chunk, w, h) in enumerate(stitched_chunks):
                                    canvas = PIL.Image.new('RGB', (w, h), (255, 255, 255))
                                    y_offset = 0
                                    for f, img in chunk:
                                        x_offset = (w - img.width) // 2  # Center align
                                        canvas.paste(img, (x_offset, y_offset))
                                        y_offset += img.height
                                
                                    save_path = os.path.join(root, f"stitched_{i+1:03d}.jpg")
                                    canvas.save(save_path, 'JPEG', quality=90)
                                
                                for f, img in images:
                                    img.close()
                                    try:
                                        os.remove(os.path.join(root, f))
                                    except Exception:
                                        pass

                        # Count downloaded/stitched images
                        total_files = 0
                        for root, dirs, files in os.walk(tmp_dir):
                            total_files += len([f for f in files if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.gif'))])
                        
                        if total_files > 0:
                            st.success(f"✅ Đã tải về thành công **{total_files}** ảnh. Đang nén thành Zip...")
                        
                            # Zip the directory
                            shutil.make_archive(zip_path, 'zip', tmp_dir)
                        
                            with open(f"{zip_path}.zip", "rb") as f:
                                zip_data = f.read()
                            
                            mb_size = f"{len(zip_data) / (1024 * 1024):.2f}"
                            st.download_button(
                                label=f"⬇️ TẢI FILE ZIP ({mb_size} MB)",
                                data=zip_data,
                                file_name=f"truyen_{int(time.time())}.zip",
                                mime="application/zip",
                                type="primary",
                                use_container_width=True
                            )
                        else:
                            st.error("❌ Không tải được ảnh nào. Có thể trang web này không được hỗ trợ hoặc cần đăng nhập (Trả phí).")
                            if res.stderr or res.stdout:
                                with st.expander("Xem bảng log hệ thống"):
                                    st.code(res.stderr + "\n" + res.stdout)
                                
                    except Exception as e:
                        st.error(f"❌ Có lỗi hệ thống bất ngờ xảy ra: {e}")
                    finally:
                        # Cleanup generated files from server disk
                        shutil.rmtree(tmp_dir, ignore_errors=True)
                        try:
                            os.remove(f"{zip_path}.zip")
                        except Exception:
                            pass

    # =================== TAB 7: GLOSSARY ===================
if tabs.is_active(7):
    with tabs[7]:
        st.markdown("#### 📚 Quản lý Glossary")

        g_tab1, g_tab2, g_tab3 = st.tabs(["📖 Glossary", "📝 Personal Notes", "🔄 Đồng bộ"])

        with g_tab1:
            gl = load_file(PATHS['glossary'])
            if gl:
                st.markdown(f'<div class="glossary-box">{gl[:8000]}{"..." if len(gl)>8000 else ""}</div>', unsafe_allow_html=True)
                st.caption(f"📏 {len(gl)} ký tự | {len(gl.splitlines())} dòng")
            else:
                st.info("Chưa có glossary. Chạy đồng bộ từ Google Sheets.")

        with g_tab2:
            notes = load_file(PATHS['notes'])
            edited = st.text_area("Chỉnh sửa Personal Notes:", notes, height=300, key="g_notes")
            if st.button("💾 Lưu Notes", key="g_save"):
                save_file(PATHS['notes'], edited)
                st.success("✅ Đã lưu!")
                st.rerun()

        with g_tab3:
            st.markdown("Đồng bộ glossary từ Google Sheets bằng script `update_glossary.py`.")
            if st.button("🔄 Chạy đồng bộ", key="g_sync"):
                with st.spinner("Đang đồng bộ..."):
                    import subprocess
                    result = subprocess.run(
                        [sys.executable, os.path.join(BASE_DIR, 'scripts', 'update_glossary.py')],
                        capture_output=True, text=True, cwd=BASE_DIR, encoding='utf-8'
                    )
                    if result.returncode == 0:
                        st.success("✅ Đồng bộ thành công!")
                        st.code(result.stdout)
                    else:
                        st.error("❌ Lỗi đồng bộ!")
                        st.code(result.stderr)

    # =================== TAB 8: CẮT ẢNH ===================
if tabs.is_active(8):
    with tabs[8]:
        render_editorial_page_header(
            "✂️ Cắt Ảnh Dạng Strip",
            "Tải nhiều ảnh manhwa dài lên, chuyển trang mượt mà không nặng web và tự động giữ nguyên toàn bộ mốc cắt.",
            badge="● Web Cutter",
            badge_tone="teal",
        )
    
        try:
            from streamlit_image_coordinates import streamlit_image_coordinates
            import PIL.Image
            from PIL import ImageDraw
            _cutter_ok = True
        except ImportError as _cutter_err:
            _cutter_ok = False
            st.error(f"❌ Thư viện `streamlit-image-coordinates` không tương thích với Streamlit hiện tại.")
            st.info("Chạy lệnh sau để cập nhật:\n```\npip install --upgrade streamlit-image-coordinates\n```")
            st.caption(f"Chi tiết lỗi: `{_cutter_err}`")
        
        if _cutter_ok:
            import hashlib
            import io
            import base64

            # Khởi tạo các state bền vững (không bị reset khi chuyển trang hoặc đổi tab)
            if 'cutter_files' not in st.session_state:
                st.session_state['cutter_files'] = []
            if 'cutter_points_map' not in st.session_state:
                st.session_state['cutter_points_map'] = {}
            if 'cutter_last_click_map' not in st.session_state:
                st.session_state['cutter_last_click_map'] = {}
            if 'cutter_widget_ver_map' not in st.session_state:
                st.session_state['cutter_widget_ver_map'] = {}
            if 'cutter_done_map' not in st.session_state:
                st.session_state['cutter_done_map'] = {}
            if 'cutter_page_idx' not in st.session_state:
                st.session_state['cutter_page_idx'] = 0
            if 'cutter_uploader_ver' not in st.session_state:
                st.session_state['cutter_uploader_ver'] = 0

            cutter_cache_dir = os.path.join(BASE_DIR, 'data', 'cache', 'cutter_uploads')
            os.makedirs(cutter_cache_dir, exist_ok=True)

            upl_imgs = st.file_uploader(
                "🖼️ Chọn ảnh manhwa dài để cắt (hỗ trợ chọn nhiều ảnh cùng lúc)",
                type=["png", "jpg", "jpeg", "webp"],
                accept_multiple_files=True,
                key=f"cutter_uploader_{st.session_state['cutter_uploader_ver']}"
            )

            # Lưu ảnh mới upload xuống disk cache & đăng ký vào cutter_files (tránh nặng RAM & mất state khi chuyển tab)
            if upl_imgs:
                existing_ids = {item['id'] for item in st.session_state['cutter_files']}
                added_count = 0
                for uf in upl_imgs:
                    f_size = getattr(uf, 'size', 0)
                    img_id = f"{uf.name}_{f_size}"
                    safe_hash = hashlib.md5(img_id.encode('utf-8')).hexdigest()[:12]
                    cache_path = os.path.join(cutter_cache_dir, f"{safe_hash}_{os.path.basename(uf.name)}")
                    if not os.path.exists(cache_path):
                        with open(cache_path, 'wb') as out_f:
                            out_f.write(uf.getvalue())
                    if img_id not in existing_ids:
                        st.session_state['cutter_files'].append({
                            'id': img_id,
                            'name': uf.name,
                            'size': f_size,
                            'path': cache_path,
                        })
                        st.session_state['cutter_points_map'].setdefault(img_id, [])
                        existing_ids.add(img_id)
                        added_count += 1
                if added_count > 0:
                    st.toast(f"📥 Đã nạp thêm {added_count} ảnh vào danh sách cắt.")

            def _cut_and_save_strip(file_item, cut_points):
                """Cắt 1 ảnh từ đường dẫn disk gốc theo danh sách tọa độ Y và lưu ra output/."""
                with PIL.Image.open(file_item['path']) as raw_img:
                    original_img = raw_img.convert('RGB') if raw_img.mode != 'RGB' else raw_img.copy()
                base_name, ext = os.path.splitext(file_item['name'])
                out_dir = os.path.join(BASE_DIR, 'output', f"{base_name}_cut")
                os.makedirs(out_dir, exist_ok=True)

                w, h = original_img.size
                pts = [0] + sorted(cut_points) + [h]
                part_num = 1
                for i in range(len(pts) - 1):
                    y1, y2 = pts[i], pts[i + 1]
                    if y2 <= y1:
                        continue
                    cropped = original_img.crop((0, y1, w, y2))
                    out_path = os.path.join(out_dir, f"{base_name}_{part_num:03d}{ext}")
                    if ext.lower() in ['.jpg', '.jpeg']:
                        cropped.save(out_path, quality=100, subsampling=0)
                    elif ext.lower() == '.webp':
                        cropped.save(out_path, quality=100, lossless=True)
                    else:
                        cropped.save(out_path)
                    part_num += 1
                return part_num - 1, out_dir

        @st.fragment
        def render_manhwa_cutter():
            files_list = st.session_state.get('cutter_files', [])
            if not files_list:
                st.info("👆 Hãy tải lên một hoặc nhiều ảnh manhwa dài để bắt đầu đặt mốc cắt.")
                return

            total_files = len(files_list)
            try:
                cur_idx = int(st.session_state.get('cutter_page_idx', 0))
            except (TypeError, ValueError):
                cur_idx = 0
            cur_idx = max(0, min(cur_idx, total_files - 1))
            st.session_state['cutter_page_idx'] = cur_idx

            cur_item = files_list[cur_idx]
            img_id = cur_item['id']

            # --- THANH PAGINATION CHUYỂN ẢNH ---
            p_prev, p_sel, p_next, p_del = st.columns([1.2, 4.5, 1.2, 1.3], gap="small")
            with p_prev:
                if st.button("⬅️ Ảnh trước", disabled=(cur_idx <= 0), use_container_width=True, key="cutter_prev_btn"):
                    st.session_state['cutter_page_idx'] = cur_idx - 1
                    st.rerun(scope="fragment")
            with p_sel:
                selected_idx = st.selectbox(
                    "Chọn ảnh",
                    options=list(range(total_files)),
                    index=cur_idx,
                    format_func=lambda i: f"[{i + 1}/{total_files}] {files_list[i]['name']}",
                    label_visibility="collapsed",
                    key=f"cutter_page_select_box_{cur_idx}",
                )
                if isinstance(selected_idx, int) and selected_idx != cur_idx:
                    st.session_state['cutter_page_idx'] = selected_idx
                    st.rerun(scope="fragment")
            with p_next:
                if st.button("Ảnh sau ➡️", disabled=(cur_idx >= total_files - 1), use_container_width=True, key="cutter_next_btn"):
                    st.session_state['cutter_page_idx'] = cur_idx + 1
                    st.rerun(scope="fragment")
            with p_del:
                if st.button("🗑️ Bỏ ảnh", use_container_width=True, key="cutter_remove_one_btn", help="Xóa ảnh đang xem khỏi danh sách"):
                    removed = st.session_state['cutter_files'].pop(cur_idx)
                    r_id = removed['id']
                    st.session_state['cutter_points_map'].pop(r_id, None)
                    st.session_state['cutter_last_click_map'].pop(r_id, None)
                    st.session_state['cutter_widget_ver_map'].pop(r_id, None)
                    st.session_state['cutter_done_map'].pop(r_id, None)
                    if st.session_state.get('cutter_disp_cache_id') == r_id:
                        st.session_state.pop('cutter_disp_cache_id', None)
                        st.session_state.pop('cutter_disp_cache_img', None)
                    try:
                        if os.path.exists(removed['path']):
                            os.remove(removed['path'])
                    except OSError:
                        pass
                    new_idx = min(cur_idx, max(0, len(st.session_state['cutter_files']) - 1))
                    st.session_state['cutter_page_idx'] = new_idx
                    st.rerun(scope="fragment")

            # Đảm bảo file trên disk vẫn tồn tại
            if not os.path.exists(cur_item['path']):
                st.error(f"⚠️ Không tìm thấy file tạm của `{cur_item['name']}`. Vui lòng tải lại ảnh.")
                return

            # LAZY LOAD: Chỉ nén & cache duy nhất ảnh của trang hiện tại (giữ RAM cực nhẹ)
            if st.session_state.get('cutter_disp_cache_id') != img_id:
                with PIL.Image.open(cur_item['path']) as raw_img:
                    sys_img = raw_img.convert('RGB') if raw_img.mode != 'RGB' else raw_img.copy()
                orig_w, orig_h = sys_img.size
                max_display_width = 800
                display_scale = max_display_width / orig_w if orig_w > max_display_width else 1.0

                if display_scale < 1.0:
                    new_size = (int(orig_w * display_scale), int(orig_h * display_scale))
                    sys_img = sys_img.resize(new_size, PIL.Image.BILINEAR)

                buf = io.BytesIO()
                sys_img.save(buf, format="JPEG", quality=55, optimize=True)
                buf.seek(0)
                disp_loaded = PIL.Image.open(buf)
                disp_loaded.load()

                st.session_state['cutter_disp_cache_id'] = img_id
                st.session_state['cutter_disp_cache_img'] = disp_loaded
                st.session_state['cutter_disp_scale'] = display_scale
                st.session_state['cutter_orig_size'] = (orig_w, orig_h)

            cur_points = st.session_state['cutter_points_map'].setdefault(img_id, [])
            cur_ver = st.session_state['cutter_widget_ver_map'].get(img_id, 0)

            c1, c2 = st.columns([2, 1])

            with c2:
                st.markdown('<div class="sticky-anchor"></div>', unsafe_allow_html=True)
                st.markdown("### 🎛️ Bảng Điều Khiển")
                orig_w, orig_h = st.session_state.get('cutter_orig_size', (0, 0))
                st.caption(f"📄 **{cur_item['name']}** ({orig_w}×{orig_h}px)")

                cb1, cb2 = st.columns(2)
                with cb1:
                    if st.button("⏪ Hoàn tác", use_container_width=True, key=f"cutter_undo_{img_id}"):
                        if cur_points:
                            cur_points.pop()
                            st.session_state['cutter_last_click_map'][img_id] = None
                            st.session_state['cutter_widget_ver_map'][img_id] = cur_ver + 1
                            st.rerun(scope="fragment")
                with cb2:
                    if st.button("🗑️ Xóa sạch", use_container_width=True, key=f"cutter_clear_{img_id}"):
                        st.session_state['cutter_points_map'][img_id] = []
                        st.session_state['cutter_last_click_map'][img_id] = None
                        st.session_state['cutter_widget_ver_map'][img_id] = cur_ver + 1
                        st.rerun(scope="fragment")

                st.write(f"📍 Đang có: **{len(cur_points)} điểm cắt**")
                if cur_points:
                    st.code(", ".join([str(y) for y in cur_points]))

                st.divider()
                if st.button("✂️ CẮT & LƯU ẢNH NÀY", type="primary", use_container_width=True, key=f"cutter_exec_one_{img_id}"):
                    if not cur_points:
                        st.warning("⚠️ Bạn chưa click chọn điểm cắt nào trên ảnh này!")
                    else:
                        with st.spinner("⏳ Đang tải ảnh gốc và cắt các mảnh..."):
                            parts_cnt, out_dir = _cut_and_save_strip(cur_item, cur_points)
                            st.session_state['cutter_done_map'][img_id] = {"parts": parts_cnt, "out_dir": out_dir}
                            st.success(f"🎉 Thành công! Đã cắt thành **{parts_cnt}** mảnh.")
                            st.info(f"📂 Đã lưu tại:\n`{out_dir}`")

                ready_items = [
                    it for it in files_list
                    if len(st.session_state['cutter_points_map'].get(it['id'], [])) > 0
                ]
                if len(ready_items) > 1:
                    if st.button(f"⚡ CẮT TẤT CẢ ({len(ready_items)} ảnh có mốc)", use_container_width=True, key="cutter_exec_all"):
                        with st.spinner(f"⏳ Đang cắt hàng loạt {len(ready_items)} ảnh..."):
                            total_parts = 0
                            for it in ready_items:
                                pts_it = st.session_state['cutter_points_map'].get(it['id'], [])
                                parts_cnt, out_dir = _cut_and_save_strip(it, pts_it)
                                st.session_state['cutter_done_map'][it['id']] = {"parts": parts_cnt, "out_dir": out_dir}
                                total_parts += parts_cnt
                            st.success(f"🎉 Hoàn tất! Đã cắt **{len(ready_items)}** ảnh thành tổng cộng **{total_parts}** mảnh.")
                            st.balloons()

                if st.button("🧹 Xóa toàn bộ danh sách ảnh", use_container_width=True, key="cutter_clear_all_files"):
                    for it in st.session_state['cutter_files']:
                        try:
                            if os.path.exists(it['path']):
                                os.remove(it['path'])
                        except OSError:
                            pass
                    st.session_state['cutter_files'] = []
                    st.session_state['cutter_points_map'] = {}
                    st.session_state['cutter_last_click_map'] = {}
                    st.session_state['cutter_widget_ver_map'] = {}
                    st.session_state['cutter_done_map'] = {}
                    st.session_state['cutter_page_idx'] = 0
                    st.session_state.pop('cutter_disp_cache_id', None)
                    st.session_state.pop('cutter_disp_cache_img', None)
                    st.session_state['cutter_uploader_ver'] = st.session_state.get('cutter_uploader_ver', 0) + 1
                    st.rerun()

                # Hiển thị list Preview các mảnh đã cắt (lazy toggle để không làm nặng DOM)
                base_name_preview = os.path.splitext(cur_item['name'])[0]
                preview_dir = os.path.join(BASE_DIR, 'output', f"{base_name_preview}_cut")
                if os.path.exists(preview_dir):
                    with st.expander("👁️ Xem trước các mảnh đã cắt"):
                        if st.checkbox("Tải ảnh xem trước", value=False, key=f"cutter_prev_chk_{img_id}"):
                            files = sorted([f for f in os.listdir(preview_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))])
                            for f in files:
                                render_safe_image(os.path.join(preview_dir, f), caption=f)

            with c1:
                st.info("👈 Click trực tiếp lên ảnh để đặt mốc. Vạch mốc sẽ hiện ở thanh Thước bên trái.")

                disp_img = st.session_state['cutter_disp_cache_img']
                scale = st.session_state.get('cutter_disp_scale', 1.0)

                ruler_w = 50
                r_col, i_col = st.columns([ruler_w, disp_img.width], gap="small")

                with r_col:
                    ruler_img = PIL.Image.new("RGB", (ruler_w, disp_img.height), "#1a1b26")
                    r_draw = ImageDraw.Draw(ruler_img)
                    for y_pt in cur_points:
                        disp_y = int(y_pt * scale)
                        r_draw.line([(5, disp_y), (ruler_w - 5, disp_y)], fill="#3498db", width=12)

                    buffered = io.BytesIO()
                    ruler_img.save(buffered, format="PNG")
                    img_base64 = base64.b64encode(buffered.getvalue()).decode()

                    st.markdown(
                        f'<img src="data:image/png;base64,{img_base64}" style="width:{ruler_w}px; height:{disp_img.height}px; display:block; border-radius:4px; margin-top: 1rem;">',
                        unsafe_allow_html=True
                    )

                with i_col:
                    st.markdown(f"""
                        <style>
                            div[data-testid="stHorizontalBlock"] img {{
                                height: {disp_img.height}px !important;
                                max-width: none !important;
                            }}
                        </style>
                    """, unsafe_allow_html=True)

                    cutter_key = f"img_cutter_{img_id}_{cur_ver}"
                    value = streamlit_image_coordinates(
                        disp_img,
                        key=cutter_key
                    )

                if value is not None and value != st.session_state['cutter_last_click_map'].get(img_id):
                    st.session_state['cutter_last_click_map'][img_id] = value
                    clicked_y = int(value['y'] / scale)
                    if clicked_y not in cur_points:
                        cur_points.append(clicked_y)
                        cur_points.sort()
                        st.rerun(scope="fragment")

        if _cutter_ok:
            render_manhwa_cutter()

    # =================== TAB 9: REFORMAT SCRIPT ===================
if tabs.is_active(9):
    with tabs[9]:
        render_editorial_page_header(
            "📋 Reformat Script",
            "Lọc script dịch manhwa: giữ lại chỉ phần thoại tiếng Việt, loại bỏ tag [Khung thoại] và dòng KR:.",
            badge="● Text Formatter",
            badge_tone="amber",
        )

        def reformat_translation_script(raw: str, case_mode: str, remove_empty_and_double_space: bool = False) -> str:
            import re
            result = []
            for line in raw.splitlines():
                stripped = line.strip()
                if not stripped:
                    continue
                if re.match(r'^\[[^\[\]]+\]$', stripped):
                    continue
                if re.match(r'^KR\s*:', stripped):
                    continue
            
                # Xử lý viết hoa theo chế độ được chọn
                if case_mode == "VIẾT HOA TOÀN BỘ":
                    line = line.upper()
                elif case_mode == "Viết hoa chữ cái đầu câu":
                    parts = re.split(r'((?<=[.!?])\s+)', line)
                    for i in range(0, len(parts), 2):
                        s = parts[i]
                        if s.isupper():
                            s = s.lower()
                        parts[i] = re.sub(r'([^\W\d_])', lambda m: m.group(1).upper(), s, count=1)
                    line = "".join(parts)
                
                result.append(line)
        
            join_char = '\n\n' if remove_empty_and_double_space else '\n'
            return join_char.join(result)

        case_mode = st.radio(
            "Chế độ viết hoa (Case Mode):",
            options=["Giữ nguyên (As-is)", "VIẾT HOA TOÀN BỘ", "Viết hoa chữ cái đầu câu"],
            index=0,
            horizontal=True,
            key="reformat_case_mode"
        )

        remove_empty_and_double_space = st.checkbox(
            "🧹 Xóa toàn bộ dòng trống và cách 1 dòng trống giữa các đoạn",
            value=False,
            help="Loại bỏ toàn bộ dòng trống trong input, sau đó thêm đúng 1 dòng trống phân cách giữa các dòng/đoạn văn dịch.",
            key="reformat_remove_empty_and_double_space"
        )

        rf_input = st.text_area(
            "Dán script dịch vào đây:",
            height=350,
            key="reformat_input",
            placeholder="[Khung thoại]\nKR: 화염 저항 아이템 협찬 성현제\nTrang bị kháng lửa\nNgười tài trợ\nSung Hyunjae\n\n[Khung thoại]\nKR: 지나간 자리마다 폐허!\nNơi cô đi qua đều trở thành phế tích!"
        )

        col_rf_btn, col_rf_reset = st.columns([1, 1])
        with col_rf_btn:
            do_reformat = st.button("▶ Reformat", key="reformat_btn", type="primary", use_container_width=True)
        with col_rf_reset:
            def _reset_reformat_state():
                st.session_state['reformat_input'] = ""
                st.session_state.pop('reformat_output', None)
                st.session_state.pop('reformat_output_area', None)

            st.button("🔄 Xóa / Reset", key="reformat_reset_btn", on_click=_reset_reformat_state, use_container_width=True)

        if do_reformat:
            if rf_input.strip():
                reformatted = reformat_translation_script(rf_input, case_mode, remove_empty_and_double_space)
                st.session_state['reformat_output'] = reformatted
                st.session_state['reformat_output_area'] = reformatted
            else:
                st.warning("Vui lòng dán script vào ô trên.")

        if st.session_state.get('reformat_output'):
            if 'reformat_output_area' not in st.session_state:
                st.session_state['reformat_output_area'] = st.session_state['reformat_output']
            st.text_area(
                "Kết quả:",
                height=350,
                key="reformat_output_area"
            )
            st.download_button(
                label="⬇ Tải xuống .txt",
                data=st.session_state.get('reformat_output_area', st.session_state['reformat_output']),
                file_name="script_vi.txt",
                mime="text/plain",
                key="reformat_download"
            )

# =================== TAB 10: NOVEL AGENT ===================
# ============================================================
# NOVEL AGENT — Helper functions (isolated, no global glossary)
# ============================================================
import sys as _sys
_audio_mod_dir = os.path.join(BASE_DIR, 'scripts')
if _audio_mod_dir not in _sys.path:
    _sys.path.insert(0, _audio_mod_dir)
try:
    from audio.crawler import crawl_chapter, fetch_series_chapters
except Exception:
    pass

NOVEL_PROJECTS_DIR = os.path.join(BASE_DIR, 'novel_projects')
os.makedirs(NOVEL_PROJECTS_DIR, exist_ok=True)

def na_project_dir(slug: str) -> str:
    return os.path.join(NOVEL_PROJECTS_DIR, slug)

def na_load_json(path: str, default=None):
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8-sig') as f:
                return json.load(f)
        except Exception:
            pass
    return default if default is not None else {}

def na_save_json(path: str, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def na_get_project_last_updated_ts(slug: str) -> float:
    """Return the latest content modification timestamp (epoch seconds) across project files.

    Excludes config.json when content files exist so bulk metadata updates (e.g. pov_tag,
    published_date) do not scramble the actual updated-time sort order.
    """
    p_dir = na_project_dir(slug)
    last_mtime = 0.0
    for fname in ('TOC.md', 'AGENTS.md', 'PLAN.md', 'chapters_index.json'):
        fpath = os.path.join(p_dir, fname)
        if os.path.isfile(fpath):
            try:
                last_mtime = max(last_mtime, os.path.getmtime(fpath))
            except OSError:
                pass
    mem_dir = os.path.join(p_dir, 'memory')
    if os.path.isdir(mem_dir):
        try:
            for entry in os.scandir(mem_dir):
                if entry.is_file():
                    last_mtime = max(last_mtime, entry.stat().st_mtime)
        except OSError:
            pass
    ch_dir = os.path.join(p_dir, 'chapters')
    if os.path.isdir(ch_dir):
        try:
            for ch_entry in os.scandir(ch_dir):
                if ch_entry.is_dir():
                    for f_entry in os.scandir(ch_entry.path):
                        if f_entry.is_file():
                            last_mtime = max(last_mtime, f_entry.stat().st_mtime)
        except OSError:
            pass
    if last_mtime == 0.0:
        cfg_path = os.path.join(p_dir, 'config.json')
        if os.path.isfile(cfg_path):
            try:
                last_mtime = os.path.getmtime(cfg_path)
            except OSError:
                pass
    return last_mtime

def na_list_projects(include_dropped: bool = False, include_completed: bool = False) -> list:
    if not os.path.exists(NOVEL_PROJECTS_DIR):
        return []
    items = []
    for name in os.listdir(NOVEL_PROJECTS_DIR):
        cfg_path = os.path.join(NOVEL_PROJECTS_DIR, name, 'config.json')
        if os.path.exists(cfg_path):
            try:
                cfg = na_load_config(name)
                # Skip monetize-only (English target) projects; their raw chapters stay here for monetize_projects/
                if (cfg.get('target_lang') or '').strip().lower() == 'english':
                    continue
                if not include_dropped and cfg.get('is_dropped', False):
                    continue
                if not include_completed and cfg.get('is_completed', False):
                    continue
            except Exception:
                pass
            items.append((na_get_project_last_updated_ts(name), name))
    items.sort(key=lambda x: (-x[0], x[1].lower()))
    return [name for _, name in items]

def na_load_config(slug: str) -> dict:
    return na_load_json(os.path.join(na_project_dir(slug), 'config.json'), {})

def na_save_config(slug: str, cfg: dict):
    na_save_json(os.path.join(na_project_dir(slug), 'config.json'), cfg)

def na_set_project_dropped(slug: str, is_dropped: bool = True, drop_reason: str = None) -> bool:
    """Mark a project as dropped or active in its config.json, optionally saving drop_reason."""
    try:
        cfg = na_load_config(slug)
        cfg['is_dropped'] = is_dropped
        if is_dropped:
            cfg['is_completed'] = False
            if drop_reason is not None:
                cfg['drop_reason'] = drop_reason.strip()
        na_save_config(slug, cfg)
        return True
    except Exception:
        return False

def na_set_project_completed(slug: str, is_completed: bool = True) -> bool:
    """Mark a project as completed (finished reading) or active in its config.json."""
    try:
        cfg = na_load_config(slug)
        cfg['is_completed'] = is_completed
        if is_completed:
            cfg['is_dropped'] = False
        na_save_config(slug, cfg)
        return True
    except Exception:
        return False

def na_load_pronunciation_map(slug: str) -> str:
    """Load the saved pronunciation map text for a project, or '' if none exists."""
    path = os.path.join(na_project_dir(slug), 'pronunciation_map.txt')
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return f.read().strip()
        except Exception:
            pass
    return ""

def na_save_pronunciation_map(slug: str, text: str):
    """Persist the pronunciation map text for a project."""
    path = os.path.join(na_project_dir(slug), 'pronunciation_map.txt')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)

def na_chapter_dir(slug: str, chapter_id: str) -> str:
    return os.path.join(na_project_dir(slug), 'chapters', chapter_id)

def na_list_chapters(slug: str) -> list:
    ch_root = os.path.join(na_project_dir(slug), 'chapters')
    if not os.path.exists(ch_root):
        return []
    import re as _re
    def _nat_key(s):
        return [int(text) if text.isdigit() else text.lower() for text in _re.split(r'(\d+)', s)]
    return sorted([d for d in os.listdir(ch_root)
                   if os.path.isdir(os.path.join(ch_root, d))], key=_nat_key)

def na_load_memory(slug: str) -> dict:
    mem_dir = os.path.join(na_project_dir(slug), 'memory')

    # Characters normalization
    chars_raw = na_load_json(os.path.join(mem_dir, 'characters.json'), [])
    if isinstance(chars_raw, dict):
        if 'characters' in chars_raw and isinstance(chars_raw['characters'], list):
            chars_raw = chars_raw['characters']
        else:
            chars_norm = []
            for k, v in chars_raw.items():
                if isinstance(v, dict):
                    item = dict(v)
                    if 'name' not in item:
                        item['name'] = str(k)
                    chars_norm.append(item)
                else:
                    chars_norm.append({'name': str(k), 'notes': str(v)})
            chars_raw = chars_norm

    if isinstance(chars_raw, list):
        norm_chars = []
        for c in chars_raw:
            if isinstance(c, dict):
                item = dict(c)
                if 'name' not in item:
                    item['name'] = item.get('name_hv') or item.get('name_vi') or item.get('name_cn') or item.get('id', '')
                norm_chars.append(item)
            else:
                norm_chars.append({'name': str(c)})
        chars_raw = norm_chars
    else:
        chars_raw = []

    # Glossary normalization
    gl_raw = na_load_json(os.path.join(mem_dir, 'glossary.json'), [])
    if isinstance(gl_raw, dict):
        if 'glossary' in gl_raw and isinstance(gl_raw['glossary'], list):
            gl_raw = gl_raw['glossary']
        elif 'terms' in gl_raw and isinstance(gl_raw['terms'], list):
            gl_raw = gl_raw['terms']
        else:
            gl_norm = []
            for k, v in gl_raw.items():
                if isinstance(v, dict):
                    item = dict(v)
                    if 'original' not in item:
                        item['original'] = str(k)
                    gl_norm.append(item)
                else:
                    gl_norm.append({
                        'original': str(k),
                        'translation': str(v),
                        'hanviet': '',
                        'category': 'Thuật ngữ',
                        'confidence': 1.0,
                        'approved': True,
                        'chapter_first_seen': '',
                        'notes': ''
                    })
            gl_raw = gl_norm

    if isinstance(gl_raw, list):
        gl_norm = []
        for item in gl_raw:
            if isinstance(item, dict):
                norm_item = dict(item)
                if 'original' not in norm_item:
                    norm_item['original'] = norm_item.get('cn') or norm_item.get('kr') or norm_item.get('en', '')
                if 'translation' not in norm_item:
                    norm_item['translation'] = norm_item.get('vi', '')
                gl_norm.append(norm_item)
            elif isinstance(item, str):
                gl_norm.append({
                    'original': item,
                    'translation': item,
                    'hanviet': '',
                    'category': 'Thuật ngữ',
                    'confidence': 1.0,
                    'approved': True,
                    'chapter_first_seen': '',
                    'notes': ''
                })
        gl_raw = gl_norm
    else:
        gl_raw = []

    # Timeline normalization
    tl_raw = na_load_json(os.path.join(mem_dir, 'timeline.json'), [])
    if isinstance(tl_raw, dict):
        if 'timeline' in tl_raw and isinstance(tl_raw['timeline'], list):
            tl_raw = tl_raw['timeline']
        elif 'events' in tl_raw and isinstance(tl_raw['events'], list):
            tl_raw = tl_raw['events']
        else:
            tl_norm = []
            for k, v in tl_raw.items():
                if isinstance(v, dict):
                    for sub_k, sub_v in v.items():
                        tl_norm.append({'chapter_id': str(sub_k), 'event': str(sub_v)})
                else:
                    tl_norm.append({'chapter_id': str(k), 'event': str(v)})
            tl_raw = tl_norm

    if isinstance(tl_raw, list):
        tl_norm = []
        for t in tl_raw:
            if isinstance(t, dict):
                ev = t.get('event') or t.get('events') or t.get('description') or t.get('title') or ''
                if isinstance(ev, list):
                    ev = '; '.join(str(x) for x in ev)
                ch_id = t.get('chapter_id') or t.get('chapter') or ''
                tl_norm.append({'chapter_id': str(ch_id), 'event': str(ev)})
            else:
                tl_norm.append({'chapter_id': '', 'event': str(t)})
        tl_raw = tl_norm
    else:
        tl_raw = []

    # Relationships normalization
    rel_raw = na_load_json(os.path.join(mem_dir, 'relationships.json'), [])
    if isinstance(rel_raw, dict):
        if 'relationships' in rel_raw and isinstance(rel_raw['relationships'], list):
            rel_raw = rel_raw['relationships']
        else:
            rel_norm = []
            for k, v in rel_raw.items():
                parts = str(k).split(' - ') if ' - ' in str(k) else str(k).split('-')
                char_a = parts[0].strip() if len(parts) > 0 else str(k)
                char_b = parts[1].strip() if len(parts) > 1 else ''
                qhe = str(v) if isinstance(v, (str, int, float)) else (v.get('Quan hệ', '') if isinstance(v, dict) else str(v))
                gchu = '' if isinstance(v, (str, int, float)) else (v.get('Ghi chú', '') if isinstance(v, dict) else '')
                rel_norm.append({
                    'Nhân vật A': char_a,
                    'Quan hệ': qhe,
                    'Nhân vật B': char_b,
                    'Ghi chú': gchu
                })
            rel_raw = rel_norm

    if isinstance(rel_raw, list):
        rel_norm = []
        for r in rel_raw:
            if isinstance(r, dict):
                if 'Nhân vật A' in r or 'char_a' in r:
                    rel_norm.append(r)
                elif 'source' in r or 'target' in r:
                    rel_norm.append({
                        'Nhân vật A': r.get('source', ''),
                        'Quan hệ': r.get('type') or r.get('relationship', ''),
                        'Nhân vật B': r.get('target', ''),
                        'Ghi chú': r.get('description') or r.get('notes', '')
                    })
                else:
                    rel_norm.append(r)
            elif isinstance(r, (list, tuple)) and len(r) >= 2:
                rel_norm.append({
                    'Nhân vật A': str(r[0]),
                    'Quan hệ': str(r[1]) if len(r) > 1 else '',
                    'Nhân vật B': str(r[2]) if len(r) > 2 else '',
                    'Ghi chú': str(r[3]) if len(r) > 3 else ''
                })
        rel_raw = rel_norm
    else:
        rel_raw = []

    return {
        'characters': chars_raw,
        'glossary':   gl_raw,
        'timeline':   tl_raw,
        'relationships': rel_raw,
    }

def na_save_memory(slug: str, memory: dict):
    mem_dir = os.path.join(na_project_dir(slug), 'memory')
    os.makedirs(mem_dir, exist_ok=True)
    for key in ['characters', 'glossary', 'timeline', 'relationships']:
        if key in memory:
            na_save_json(os.path.join(mem_dir, f'{key}.json'), memory[key])

def na_merge_character_entry(char_list: list, new_entry: dict) -> dict:
    """Safely merge or append a character entry to prevent duplicates (name/hanviet/alias match)."""
    c_name = (new_entry.get('name') or '').strip()
    c_hv = (new_entry.get('hanviet_name') or '').strip()
    c_aliases = [a.strip() for a in new_entry.get('aliases', []) if isinstance(a, str) and a.strip()]

    if not (c_name or c_hv):
        return None

    new_keys = set()
    for val in [c_name, c_hv] + c_aliases:
        if val:
            new_keys.add(val.lower())

    matched_entry = None
    for item in char_list:
        item_keys = set()
        for k in ['name', 'hanviet_name']:
            v = (item.get(k) or '').strip()
            if v:
                item_keys.add(v.lower())
        for a in item.get('aliases', []):
            if isinstance(a, str) and a.strip():
                item_keys.add(a.strip().lower())
        if new_keys & item_keys:
            matched_entry = item
            break

    if matched_entry:
        if c_hv and not matched_entry.get('hanviet_name'):
            matched_entry['hanviet_name'] = c_hv
        if c_name and not matched_entry.get('name'):
            matched_entry['name'] = c_name
        
        existing_aliases = matched_entry.setdefault('aliases', [])
        existing_aliases_lower = {a.lower() for a in existing_aliases if isinstance(a, str)}
        for val in [c_name, c_hv] + c_aliases:
            if val and val.lower() not in existing_aliases_lower:
                existing_aliases.append(val)
                existing_aliases_lower.add(val.lower())
        
        if new_entry.get('gender') and not matched_entry.get('gender'):
            matched_entry['gender'] = new_entry['gender']
        if new_entry.get('third_person_pronoun'):
            matched_entry['third_person_pronoun'] = new_entry['third_person_pronoun']
        if new_entry.get('honorifics') and not matched_entry.get('honorifics'):
            matched_entry['honorifics'] = new_entry['honorifics']
        if new_entry.get('speech_style') and not matched_entry.get('speech_style'):
            matched_entry['speech_style'] = new_entry['speech_style']
        if new_entry.get('notes') and not matched_entry.get('notes'):
            matched_entry['notes'] = new_entry['notes']
        return matched_entry
    else:
        aliases = list(dict.fromkeys([v for v in [c_name, c_hv] + c_aliases if v]))
        entry = {
            'name': c_name or c_hv,
            'hanviet_name': c_hv,
            'gender': new_entry.get('gender', ''),
            'third_person_pronoun': new_entry.get('third_person_pronoun', ''),
            'aliases': aliases,
            'honorifics': new_entry.get('honorifics', ''),
            'speech_style': new_entry.get('speech_style', ''),
            'notes': new_entry.get('notes', '')
        }
        char_list.append(entry)
        return entry

def na_merge_glossary_entry(glossary_list: list, new_entry: dict) -> dict:
    """Safely merge or append a glossary entry to prevent duplicates (case-insensitive concept match)."""
    t_orig = (new_entry.get('original') or '').strip()
    t_trans = (new_entry.get('translation') or '').strip()
    t_hanviet = (new_entry.get('hanviet') or '').strip()

    if not (t_orig or t_trans or t_hanviet):
        return None

    new_keys = set()
    for val in [t_orig, t_trans, t_hanviet]:
        if val:
            new_keys.add(val.lower())

    matched_entry = None
    for item in glossary_list:
        item_keys = set()
        for k in ['original', 'translation', 'hanviet']:
            v = (item.get(k) or '').strip()
            if v:
                item_keys.add(v.lower())
        if new_keys & item_keys:
            matched_entry = item
            break

    if matched_entry:
        if t_hanviet and not matched_entry.get('hanviet'):
            matched_entry['hanviet'] = t_hanviet
        if t_trans and not matched_entry.get('translation'):
            matched_entry['translation'] = t_trans
        if t_orig and not matched_entry.get('original'):
            matched_entry['original'] = t_orig
        if new_entry.get('category') and matched_entry.get('category', 'other') in ('', 'other'):
            matched_entry['category'] = new_entry.get('category')
        return matched_entry
    else:
        entry = {
            'original': t_orig or t_trans or t_hanviet,
            'translation': t_trans,
            'hanviet': t_hanviet,
            'category': new_entry.get('category', 'other'),
            'confidence': new_entry.get('confidence', 0.8),
            'approved': new_entry.get('approved', True)
        }
        if 'chapter_first_seen' in new_entry:
            entry['chapter_first_seen'] = new_entry['chapter_first_seen']
        glossary_list.append(entry)
        return entry

def na_merge_relationship_entry(rel_list: list, new_entry: dict) -> dict:
    """Safely merge or append a character relationship / address entry."""
    p_from = (new_entry.get('from') or '').strip()
    p_to = (new_entry.get('to') or '').strip()
    pair = (new_entry.get('pair') or '').strip()
    address = (new_entry.get('address') or '').strip()

    if not pair and p_from and p_to:
        pair = f"{p_from} → {p_to}"
    elif pair and (not p_from or not p_to):
        import re
        m = re.search(r'^(.*?)\s*(?:→|->)\s*(.*?)$', pair)
        if m:
            p_from = m.group(1).strip()
            p_to = m.group(2).strip()

    if not (pair or (p_from and p_to)):
        return None

    for r in rel_list:
        if (r.get('pair', '').lower() == pair.lower()) or (
            p_from and p_to and r.get('from', '').lower() == p_from.lower() and r.get('to', '').lower() == p_to.lower()
        ):
            if address:
                r['address'] = address
            if p_from and not r.get('from'):
                r['from'] = p_from
            if p_to and not r.get('to'):
                r['to'] = p_to
            return r

    entry = {
        'pair': pair or f"{p_from} → {p_to}",
        'from': p_from,
        'to': p_to,
        'address': address
    }
    rel_list.append(entry)
    return entry

def na_clean_entity_name(s: str) -> str:
    """Strip parenthetical annotations like '(ngôi thứ 3)', '(tên dịch)', '(đối thoại)', '(thú tinh thần)', etc."""
    if not s:
        return ''
    import re as _re
    cleaned = _re.sub(r'[\(\[\{]\s*(?:ngôi\s*(?:thứ\s*)?[123]|3rd\s*person|lời\s*kể|văn\s*kể|trần\s*thuật|tên\s*dịch|tên\s*nhân\s*vật|tên\s*gốc|đối\s*thoại|xưng\s*hô|nhân\s*vật|thú\s*tinh\s*thần).*?[\)\]\}]', '', s, flags=_re.IGNORECASE).strip()
    return cleaned or s.strip()

def na_extract_char_name_from_pronoun(orig_str: str) -> str:
    """Strip '(ngôi thứ 3)', '(ngôi 3)', '(3rd person)', etc. from pronoun/entity question string."""
    return na_clean_entity_name(orig_str)

def na_is_character_known(name_str: str, characters: list) -> dict | None:
    """Check if a character name/alias is already recognized in characters list."""
    if not name_str:
        return None
    target = name_str.strip().lower()
    clean_target = na_clean_entity_name(target).lower()
    for c in characters:
        names_to_check = [c.get('name', ''), c.get('hanviet_name', '')] + list(c.get('aliases', []))
        for n in names_to_check:
            if not n:
                continue
            n_clean = n.strip().lower()
            n_clean_sub = na_clean_entity_name(n_clean).lower()
            if n_clean in (target, clean_target) or (n_clean_sub and n_clean_sub in (target, clean_target)):
                return c
    return None

def na_format_known_characters_for_analysis(memory: dict) -> list[str]:
    """Format known characters list comprehensively for LLM prompt with pronouns, Han-Viet and roles."""
    result = []
    for c in memory.get('characters', []):
        name = (c.get('name') or '').strip()
        hv = (c.get('hanviet_name') or '').strip()
        pronoun = (c.get('third_person_pronoun') or '').strip()
        gender = (c.get('gender') or '').strip()
        role = (c.get('role') or c.get('speech_style') or '').strip()
        aliases = [a for a in c.get('aliases', []) if a and a != name and a != hv]
        
        parts = [name]
        if hv and hv != name:
            parts.append(f"Hán-Việt: {hv}")
        if pronoun:
            parts.append(f"đại từ ngôi 3 kể chuyện: {pronoun}")
        if gender:
            parts.append(f"giới tính: {gender}")
        if role:
            parts.append(f"vai trò: {role}")
        if aliases:
            parts.append(f"bí danh/tên khác: {', '.join(aliases[:3])}")
        result.append(" | ".join(parts))
    return result

def na_load_all_project_clarifications(slug: str, exclude_chapter: str = None) -> dict:
    """Load and aggregate all past clarification questions and their confirmed answers across all chapters."""
    all_resolved = {}
    import re as _re
    for ch in na_list_chapters(slug):
        if exclude_chapter and ch == exclude_chapter:
            continue
        clar_path = os.path.join(na_chapter_dir(slug, ch), 'clarifications.json')
        if os.path.exists(clar_path):
            c_data = na_load_json(clar_path, {})
            answers = c_data.get('answers', {})
            questions = {q.get('id'): q for q in c_data.get('questions', []) if q.get('id')}
            for qid, ans in answers.items():
                val = (ans.get('custom') or ans.get('choice') or '').strip()
                if not val or val == 'Custom':
                    continue
                q_obj = questions.get(qid)
                if q_obj:
                    orig = (q_obj.get('original') or '').strip()
                    cat = (q_obj.get('category') or '').strip()
                    if orig:
                        all_resolved[orig.lower()] = {'value': val, 'category': cat, 'chapter': ch}
                        clean_orig = na_clean_entity_name(orig)
                        if clean_orig:
                            all_resolved[clean_orig.lower()] = {'value': val, 'category': cat, 'chapter': ch}
                        if cat == 'pronoun' or 'ngôi' in orig.lower():
                            all_resolved[f"{clean_orig.lower()}_pronoun"] = {'value': val, 'category': 'pronoun', 'chapter': ch}
                        if cat == 'relationship' or '→' in orig or '->' in orig or '-' in orig:
                            m = _re.search(r'(.+?)\s*(?:→|->|—|--|-)\s*(.+)', orig)
                            if m:
                                rf = na_clean_entity_name(m.group(1)).lower()
                                rt = na_clean_entity_name(m.group(2)).lower()
                                if rf and rt:
                                    all_resolved[f"rel::{rf}::{rt}"] = {'value': val, 'category': 'relationship', 'chapter': ch}
                                    all_resolved[f"{rf} → {rt}"] = {'value': val, 'category': 'relationship', 'chapter': ch}
                                    all_resolved[f"{rf} -> {rt}"] = {'value': val, 'category': 'relationship', 'chapter': ch}
    return all_resolved

def na_get_resolved_answer(item: dict, memory: dict, all_past_answers: dict) -> dict | None:
    """Find confirmed answer for an ambiguous item/question from past answers or project memory."""
    orig = (item.get('original') or '').strip()
    cat = (item.get('category') or '').strip().lower()
    if not orig:
        return None

    import re as _re
    orig_lower = orig.lower()
    clean_orig = na_clean_entity_name(orig)
    clean_lower = clean_orig.lower()

    # 1. Direct past answer match
    if orig_lower in all_past_answers:
        ans = all_past_answers[orig_lower]
        return {'choice': ans['value'], 'source': f"Chapter {ans.get('chapter', '')}"}
    if clean_lower in all_past_answers:
        ans = all_past_answers[clean_lower]
        return {'choice': ans['value'], 'source': f"Chapter {ans.get('chapter', '')}"}

    # 2. Pronoun match
    if cat == 'pronoun' or 'ngôi' in orig_lower:
        if f"{clean_lower}_pronoun" in all_past_answers:
            ans = all_past_answers[f"{clean_lower}_pronoun"]
            return {'choice': ans['value'], 'source': f"Chapter {ans.get('chapter', '')}"}
        matched_c = na_is_character_known(clean_orig, memory.get('characters', []))
        if matched_c:
            c_name = (matched_c.get('name') or '').lower()
            c_hv = (matched_c.get('hanviet_name') or '').lower()
            if f"{c_name}_pronoun" in all_past_answers:
                ans = all_past_answers[f"{c_name}_pronoun"]
                return {'choice': ans['value'], 'source': f"Chapter {ans.get('chapter', '')}"}
            if c_hv and f"{c_hv}_pronoun" in all_past_answers:
                ans = all_past_answers[f"{c_hv}_pronoun"]
                return {'choice': ans['value'], 'source': f"Chapter {ans.get('chapter', '')}"}
            if matched_c.get('third_person_pronoun'):
                return {'choice': matched_c['third_person_pronoun'], 'source': f"Memory: {matched_c.get('name')}"}

    # 3. Character name match
    if cat == 'name':
        matched_c = na_is_character_known(clean_orig, memory.get('characters', []))
        if matched_c and (matched_c.get('hanviet_name') or matched_c.get('name')):
            val = matched_c.get('hanviet_name') or matched_c.get('name')
            return {'choice': val, 'source': f"Memory: {matched_c.get('name')}"}

    # 4. Relationship match (directional & bidirectional alias cross-reference)
    if cat == 'relationship' or '→' in orig or '->' in orig or '-' in orig:
        m = _re.search(r'(.+?)\s*(?:→|->|—|--|-)\s*(.+)', orig)
        if m:
            from_name = na_clean_entity_name(m.group(1))
            to_name = na_clean_entity_name(m.group(2))
            
            c_from = na_is_character_known(from_name, memory.get('characters', []))
            c_to = na_is_character_known(to_name, memory.get('characters', []))

            from_aliases = {from_name.lower()}
            if c_from:
                for a in [c_from.get('name'), c_from.get('hanviet_name')] + list(c_from.get('aliases', [])):
                    if a:
                        from_aliases.add(a.strip().lower())
            
            to_aliases = {to_name.lower()}
            if c_to:
                for a in [c_to.get('name'), c_to.get('hanviet_name')] + list(c_to.get('aliases', [])):
                    if a:
                        to_aliases.add(a.strip().lower())

            for fa in from_aliases:
                for ta in to_aliases:
                    k1 = f"rel::{fa}::{ta}"
                    if k1 in all_past_answers:
                        ans = all_past_answers[k1]
                        return {'choice': ans['value'], 'source': f"Chapter {ans.get('chapter', '')}"}
                    if f"{fa} → {ta}" in all_past_answers:
                        ans = all_past_answers[f"{fa} → {ta}"]
                        return {'choice': ans['value'], 'source': f"Chapter {ans.get('chapter', '')}"}
                    if f"{fa} -> {ta}" in all_past_answers:
                        ans = all_past_answers[f"{fa} -> {ta}"]
                        return {'choice': ans['value'], 'source': f"Chapter {ans.get('chapter', '')}"}

            for r in memory.get('relationships', []):
                if not r.get('address'):
                    continue
                rf = (r.get('from') or '').strip().lower()
                rt = (r.get('to') or '').strip().lower()
                rp = (r.get('pair') or '').strip().lower()
                if rf in from_aliases and rt in to_aliases:
                    return {'choice': r['address'], 'source': f"Memory: {r.get('pair', '')}"}
                m_r = _re.search(r'(.+?)\s*(?:→|->|—|--|-)\s*(.+)', rp)
                if m_r:
                    r1 = na_clean_entity_name(m_r.group(1)).lower()
                    r2 = na_clean_entity_name(m_r.group(2)).lower()
                    if r1 in from_aliases and r2 in to_aliases:
                        return {'choice': r['address'], 'source': f"Memory: {r.get('pair', '')}"}
                    if '-' in rp and not ('→' in rp or '->' in rp):
                        if r1 in to_aliases and r2 in from_aliases:
                            return {'choice': r['address'], 'source': f"Memory (đối thoại 2 chiều): {r.get('pair', '')}"}

    # 5. Glossary match
    for g in memory.get('glossary', []):
        if g.get('approved', False) or g.get('translation'):
            g_orig = (g.get('original') or '').strip().lower()
            g_hv = (g.get('hanviet') or '').strip().lower()
            if g_orig in (orig_lower, clean_lower) or (g_hv and g_hv in (orig_lower, clean_lower)):
                val = g.get('translation') or g.get('hanviet')
                return {'choice': val, 'source': 'Memory Glossary'}

    return None

def na_is_item_already_resolved(item: dict, memory: dict, all_past_answers: dict) -> bool:
    """Check if an ambiguous item or clarification question has already been answered or established in memory."""
    res = na_get_resolved_answer(item, memory, all_past_answers)
    return bool(res)

def na_propagate_clarifications_to_all_chapters(slug: str, memory: dict = None) -> dict:
    """
    Auto-propagate confirmed clarifications and memory definitions
    to all chapters across the project.
    Ensures that once a question is answered in any chapter (e.g. ch 11),
    all subsequent chapters (12, 13, 14, 15...) will have those questions
    automatically answered / resolved without asking again.
    """
    if not memory:
        memory = na_load_memory(slug)
    all_past = na_load_all_project_clarifications(slug)
    total_propagated = 0
    affected_chapters = []

    for ch in na_list_chapters(slug):
        ch_dir = na_chapter_dir(slug, ch)
        analysis_path = os.path.join(ch_dir, 'analysis.json')
        clar_path = os.path.join(ch_dir, 'clarifications.json')

        if not os.path.exists(analysis_path) and not os.path.exists(clar_path):
            continue

        analysis_data = na_load_json(analysis_path, {}) if os.path.exists(analysis_path) else {}
        clar_data = na_load_json(clar_path, {'chapter_id': ch, 'questions': [], 'answers': {}})

        questions = clar_data.setdefault('questions', [])
        existing_q_ids = {q.get('id') for q in questions if q.get('id')}

        for a in analysis_data.get('ambiguous', []):
            if a.get('id') not in existing_q_ids:
                questions.append(a)
                existing_q_ids.add(a.get('id'))

        answers = clar_data.setdefault('answers', {})
        newly_resolved_in_ch = 0

        for q in questions:
            qid = q.get('id')
            if not qid:
                continue
            # If already manually answered, keep user's manual answer
            if qid in answers and answers[qid].get('choice') and not answers[qid].get('auto_propagated'):
                continue

            res = na_get_resolved_answer(q, memory, all_past)
            if res and res.get('choice'):
                answers[qid] = {
                    'choice': res['choice'],
                    'custom': res.get('custom'),
                    'auto_propagated': True,
                    'propagated_from': res.get('source', 'Memory / Previous Chapter')
                }
                newly_resolved_in_ch += 1

        if newly_resolved_in_ch > 0:
            clar_data['answers'] = answers
            clar_data['updated_at'] = now_gmt7().isoformat()
            na_save_json(clar_path, clar_data)
            total_propagated += newly_resolved_in_ch
            affected_chapters.append(ch)

    return {'total_propagated': total_propagated, 'affected_chapters': affected_chapters}

def na_find_character_context(item: dict, chapter_analysis: dict, memory: dict) -> list[dict]:
    """Find character information (gender, role, description) for a question to display context in Clarification Center."""
    orig = (item.get('original') or '').strip()
    cat = (item.get('category') or '').strip().lower()
    results = []

    names_to_find = []
    if cat == 'relationship' or '→' in orig:
        import re as _re
        m = _re.search(r'(.+?)\s*(?:→|->)\s*(.+)', orig)
        if m:
            names_to_find.append((m.group(1).strip(), "Người gọi"))
            names_to_find.append((m.group(2).strip(), "Người được gọi"))
        else:
            names_to_find.append((orig, "Nhân vật"))
    else:
        clean_name = na_extract_char_name_from_pronoun(orig)
        names_to_find.append((clean_name or orig, "Nhân vật"))

    new_chars = chapter_analysis.get('new_characters', []) if isinstance(chapter_analysis, dict) else []
    mem_chars = memory.get('characters', []) if isinstance(memory, dict) else []

    for name_query, role_label in names_to_find:
        q_clean = name_query.strip().lower()
        found = None
        is_new = False

        # Search in new_characters first
        for nc in new_chars:
            nc_names = [nc.get('name', ''), nc.get('hanviet_name', '')] + list(nc.get('aliases', []))
            if any(n and n.strip().lower() == q_clean for n in nc_names):
                found = dict(nc)
                is_new = True
                break

        # Search in memory if not in new_characters
        if not found:
            for mc in mem_chars:
                mc_names = [mc.get('name', ''), mc.get('hanviet_name', '')] + list(mc.get('aliases', []))
                if any(n and n.strip().lower() == q_clean for n in mc_names):
                    found = dict(mc)
                    is_new = False
                    break

        if found:
            found['query_role_label'] = role_label
            found['is_new'] = is_new
            results.append(found)

    return results

def na_auto_update_memory_for_chapter(slug: str, chapter_id: str, translation_text: str, analysis_data: dict = None):
    """Auto extract characters, pronouns/honorifics and glossary terms after batch translation."""
    try:
        memory = na_load_memory(slug)
        if not analysis_data:
            analysis_path = os.path.join(na_chapter_dir(slug, chapter_id), 'analysis.json')
            analysis_data = na_load_json(analysis_path, {})

        if analysis_data:
            for nc in analysis_data.get('new_characters', []):
                na_merge_character_entry(memory.get('characters', []), nc)
            
            for nt in analysis_data.get('new_terms', []):
                g_dict = {
                    'original': nt.get('original'),
                    'translation': nt.get('suggested', ''),
                    'hanviet': nt.get('hanviet', ''),
                    'category': nt.get('category', 'other'),
                    'confidence': nt.get('confidence', 0.8),
                    'approved': True,
                    'chapter_first_seen': chapter_id
                }
                na_merge_glossary_entry(memory.get('glossary', []), g_dict)

        sys_mem = (
            "You are a memory manager for a novel translation project.\n"
            "Extract from the translation sample:\n"
            "1. New characters with name, hanviet_name (Sino-Vietnamese Hán-Việt name for Chinese names if applicable), gender, speech_style, honorifics (xưng hô)\n"
            "2. New glossary terms with original, translation, hanviet (Sino-Vietnamese Hán-Việt translation for Chinese terms if applicable)\n"
            "Output ONLY valid JSON:\n"
            "{\"new_characters\": [{\"name\":\"\",\"hanviet_name\":\"\",\"gender\":\"\",\"aliases\":[],\"speech_style\":\"\",\"honorifics\":\"\",\"notes\":\"\"}],"
            "\"new_glossary\": [{\"original\":\"\",\"translation\":\"\",\"hanviet\":\"\",\"category\":\"\",\"confidence\":0.9}]}"
        )
        prompt_mem = f"=== CHAPTER {chapter_id} TRANSLATION ===\n{translation_text[:3500]}"
        # mem_raw = generate_with_retry("gemini-2.5-flash", prompt_mem, sys_mem, None, retries=2, temp=0.2)
        mem_raw = generate_with_retry("gemini-3.5-flash-lite", prompt_mem, sys_mem, None, retries=2, temp=0.2)
        if mem_raw:
            new_mem_data = na_safe_parse_json(mem_raw)
            for nc in new_mem_data.get('new_characters', []):
                na_merge_character_entry(memory.get('characters', []), nc)

            for ng in new_mem_data.get('new_glossary', []):
                ng['approved'] = True
                ng['chapter_first_seen'] = chapter_id
                na_merge_glossary_entry(memory.get('glossary', []), ng)

        na_save_memory(slug, memory)
        na_save_json(os.path.join(na_chapter_dir(slug, chapter_id), 'memory_synced.json'), {
            'chapter_id': chapter_id,
            'synced_at': now_gmt7().isoformat()
        })
        return True
    except Exception as e:
        print(f"[auto_memory] Error updating memory for {chapter_id}: {e}")
        return False

def na_export_quick_epub_bytes(slug: str) -> tuple[bytes, str] | None:
    """Quickly compile translated chapters of a project into EPUB bytes."""
    cfg = na_load_config(slug)
    p_dir = na_project_dir(slug)
    ch_list = na_list_chapters(slug)
    tr_chs = []
    for ch in ch_list:
        tp = os.path.join(p_dir, 'chapters', ch, 'translation.md')
        if os.path.exists(tp):
            tr_chs.append((ch, tp))
    if not tr_chs:
        return None
    from epub_generator import create_epub, parse_translation_md_for_epub
    epub_ch_list = []
    for ch, tp in tr_chs:
        try:
            meta_p = os.path.join(p_dir, 'chapters', ch, 'meta.json')
            epub_ch_list.append(parse_translation_md_for_epub(tp, ch, meta_p))
        except Exception:
            pass
    if not epub_ch_list:
        return None
    fname = f"{na_slugify(cfg.get('title') or slug)}.epub"
    ep_bytes = create_epub(
        title=cfg.get('title') or slug,
        author=cfg.get('author') or "Web Novel / Rin Translation",
        chapters=epub_ch_list,
        description=cfg.get('description') or "",
        language="vi"
    )
    info = na_save_and_get_epub_download_info(fname, ep_bytes)
    return ep_bytes, fname, info

def na_render_bookshelf_epub_widget(p: dict, key_suffix: str = ""):
    """Render standard EPUB download, repack, direct links and QR code widget for bookshelf cards."""
    if p.get('n_translated', 0) <= 0:
        st.button("📚 EPUB", key=f"na_gen_ep_dis_{key_suffix}_{p['slug']}", disabled=True, help="Chưa có chương nào được dịch để xuất EPUB", use_container_width=True)
        return

    epub_ready_key = f"na_quick_ep_{p['slug']}"
    if epub_ready_key not in st.session_state:
        found_ep = na_find_existing_epub(p['slug'], p.get('title'))
        if found_ep:
            epub_disk_p, expected_slug_fname = found_ep
            try:
                with open(epub_disk_p, 'rb') as _f_ep:
                    _disk_bytes = _f_ep.read()
                _disk_info = na_save_and_get_epub_download_info(expected_slug_fname, _disk_bytes)
                st.session_state[epub_ready_key] = (_disk_bytes, expected_slug_fname, _disk_info)
            except Exception:
                pass

    if epub_ready_key in st.session_state:
        ep_data = st.session_state[epub_ready_key]
        ep_bytes = ep_data[0]
        ep_fname = ep_data[1]
        ep_info = ep_data[2] if len(ep_data) > 2 else na_save_and_get_epub_download_info(ep_fname, ep_bytes)
        safe_ep_fname = os.path.basename(ep_fname if ep_fname.lower().endswith('.epub') else f"{ep_fname}.epub")
        local_ep_path = os.path.normpath(os.path.join(BASE_DIR, 'output', 'epub', safe_ep_fname))

        def _open_local_epub_in_explorer():
            import subprocess
            os.makedirs(os.path.dirname(local_ep_path), exist_ok=True)
            if not os.path.exists(local_ep_path) and ep_bytes:
                with open(local_ep_path, 'wb') as _f_loc:
                    _f_loc.write(ep_bytes)
            if os.name == 'nt':
                subprocess.Popen(['explorer', '/select,', local_ep_path])
            elif sys.platform == 'darwin':
                subprocess.Popen(['open', '-R', local_ep_path])
            else:
                subprocess.Popen(['xdg-open', os.path.dirname(local_ep_path)])

        with st.container(key=f"wes_desktop_ep_{key_suffix}_{p['slug']}"):
            col_dl, col_re, col_loc = st.columns([1, 1, 1])
            with col_dl:
                st.download_button("⬇️ Tải", data=ep_bytes, file_name=ep_fname, mime="application/epub+zip", key=f"na_dl_ep_btn_{key_suffix}_{p['slug']}", help="Tải file EPUB về máy", use_container_width=True)
            with col_re:
                if st.button("🔄 Gói", key=f"na_re_ep_{key_suffix}_{p['slug']}", help="Đóng gói lại toàn bộ các chương đã dịch sang file EPUB mới nhất", use_container_width=True):
                    with st.spinner("Đang đóng gói lại EPUB..."):
                        res_ep = na_export_quick_epub_bytes(p['slug'])
                        if res_ep:
                            st.session_state[epub_ready_key] = res_ep
                            st.toast("🎉 Đã đóng gói lại EPUB thành công!", icon="📚")
                            st.rerun()
                        else:
                            st.warning("Không có chương dịch để xuất EPUB")
            with col_loc:
                if st.button("💻 Local", key=f"na_loc_ep_{key_suffix}_{p['slug']}", help=f"Mở Explorer dẫn thẳng tới file: {local_ep_path}", use_container_width=True):
                    try:
                        _open_local_epub_in_explorer()
                        st.toast(f"📂 Đã mở Explorer tới: {safe_ep_fname}", icon="💻")
                    except Exception as _ex_loc:
                        st.error(f"❌ Không mở được Explorer: {_ex_loc}")
            if ep_info and ep_info.get('lan_url'):
                st.link_button("🔗 LAN Link", ep_info.get('lan_url', ''), use_container_width=True, help="Tải trực tiếp qua mạng LAN/Wifi cho điện thoại, iPad, Kindle")

        with st.container(key=f"wes_mobile_ep_{key_suffix}_{p['slug']}"):
            m_col_dl, m_col_re, m_col_loc = st.columns([1.2, 1, 1])
            with m_col_dl:
                st.download_button("⬇️ Tải EPUB", data=ep_bytes, file_name=ep_fname, mime="application/epub+zip", key=f"na_dl_ep_mob_{key_suffix}_{p['slug']}", use_container_width=True)
            with m_col_re:
                if st.button("🔄 Gói", key=f"na_re_ep_mob_{key_suffix}_{p['slug']}", use_container_width=True):
                    with st.spinner("Đang đóng gói lại EPUB..."):
                        res_ep = na_export_quick_epub_bytes(p['slug'])
                        if res_ep:
                            st.session_state[epub_ready_key] = res_ep
                            st.toast("🎉 Đã đóng gói lại EPUB thành công!", icon="📚")
                            st.rerun()
                        else:
                            st.warning("Không có chương dịch để xuất EPUB")
            with m_col_loc:
                if st.button("💻 Local", key=f"na_loc_ep_mob_{key_suffix}_{p['slug']}", use_container_width=True):
                    try:
                        _open_local_epub_in_explorer()
                        st.toast(f"📂 Đã mở Explorer tới: {safe_ep_fname}", icon="💻")
                    except Exception as _ex_loc:
                        st.error(f"❌ Không mở được Explorer: {_ex_loc}")
            if ep_info and ep_info.get('lan_url'):
                st.link_button("🔗 LAN Link", ep_info.get('lan_url', ''), use_container_width=True)

        if ep_info:
            with st.expander("🔗 LAN Link & QR (Wifi / Mobile)", expanded=False):
                st.markdown(f"**LAN Link (Wifi/Mobile):**\n`{ep_info.get('lan_url','')}`")
                st.markdown(f"**Streamlit Server:**\n`{ep_info.get('streamlit_lan_url','')}`")
                if ep_info.get('qr_url'):
                    st.image(ep_info.get('qr_url', ''), width=130, caption="Quét bằng Điện thoại")
    else:
        if st.button("📚 EPUB", key=f"na_gen_ep_{key_suffix}_{p['slug']}", help="Đóng gói và tải nhanh EPUB", use_container_width=True):
            with st.spinner("Đang đóng gói EPUB..."):
                res_ep = na_export_quick_epub_bytes(p['slug'])
                if res_ep:
                    st.session_state[epub_ready_key] = res_ep
                    st.toast("🎉 Đã đóng gói EPUB thành công!", icon="📚")
                    st.rerun()
                else:
                    st.warning("Không có chương dịch để xuất EPUB")

def na_get_project_summary_stats(slug: str) -> dict:
    """Calculate summary statistics for a project: chapter count, translated count, QC count, characters count, etc."""
    cfg = na_load_config(slug)
    ch_list = na_list_chapters(slug)
    n_ch = len(ch_list)
    
    n_raw_crawled = 0
    n_trans = 0
    n_qc = 0
    p_dir = na_project_dir(slug)
    for ch in ch_list:
        ch_p = os.path.join(p_dir, 'chapters', ch)
        if os.path.exists(os.path.join(ch_p, 'source.md')):
            n_raw_crawled += 1
        if os.path.exists(os.path.join(ch_p, 'translation.md')):
            n_trans += 1
        if os.path.exists(os.path.join(ch_p, 'review_report.json')) or os.path.exists(os.path.join(ch_p, 'qc_report.md')):
            n_qc += 1

    raw_total_val = cfg.get('total_chapters')
    n_raw_total = int(raw_total_val) if isinstance(raw_total_val, (int, float)) and raw_total_val > 0 else 0

    mem = na_load_memory(slug)
    n_chars = len(mem.get('characters', []))
    n_terms = len(mem.get('glossary', []))
    n_rels = len(mem.get('relationships', []))

    pct = int((n_trans / n_raw_crawled) * 100) if n_raw_crawled > 0 else (int((n_trans / n_ch) * 100) if n_ch > 0 else 0)
    
    raw_author = (cfg.get('author') or '').strip()
    author_disp = raw_author if raw_author else "Web Novel / Rin Translation"

    last_updated_ts = na_get_project_last_updated_ts(slug)
    last_updated_disp = (
        datetime.fromtimestamp(last_updated_ts, tz=timezone(timedelta(hours=7))).strftime('%d/%m/%Y %H:%M')
        if last_updated_ts > 0 else ''
    )
    
    raw_genre = cfg.get('genre') or []
    if isinstance(raw_genre, str):
        genre_list = [g.strip() for g in raw_genre.split(',') if g.strip()]
    elif isinstance(raw_genre, list):
        genre_list = [str(g).strip() for g in raw_genre if str(g).strip()]
    else:
        genre_list = []

    pov_tag = (cfg.get('pov_tag') or '').strip()
    if not pov_tag:
        g_low = [g.lower() for g in genre_list]
        if any('chủ thụ' in g or 'tổng thụ' in g for g in g_low):
            pov_tag = 'Chủ thụ'
        elif any('chủ công' in g or 'tổng công' in g for g in g_low):
            pov_tag = 'Chủ công'

    return {
        'slug': slug,
        'title': cfg.get('title') or slug,
        'chinese_title': cfg.get('chinese_title') or '',
        'korean_title': cfg.get('korean_title') or '',
        'author': author_disp,
        'source_lang': cfg.get('source_lang') or 'Other',
        'target_lang': cfg.get('target_lang') or 'Vietnamese',
        'genre': genre_list,
        'pov_tag': pov_tag,
        'description': cfg.get('description') or '',
        'published_date': cfg.get('published_date') or '',
        'completed_date': cfg.get('completed_date') or '',
        'created_at': cfg.get('created_at') or '',
        'last_updated_ts': last_updated_ts,
        'last_updated': last_updated_disp,
        'style_guide': cfg.get('style_guide') or '',
        'raw_links': cfg.get('raw_links', {}),
        'n_chapters': n_ch,
        'n_raw_total': n_raw_total,
        'n_raw_crawled': n_raw_crawled,
        'n_translated': n_trans,
        'n_qc': n_qc,
        'progress_pct': pct,
        'n_chars': n_chars,
        'n_terms': n_terms,
        'n_rels': n_rels,
        'is_dropped': bool(cfg.get('is_dropped', False)),
        'is_completed': bool(cfg.get('is_completed', False)),
        'drop_reason': cfg.get('drop_reason', ''),
        'cover_url': cfg.get('cover_url') or '',
        'ridi_url': cfg.get('ridi_url') or '',
    }

def na_get_all_projects_summary(include_archived: bool = True) -> list[dict]:
    """Get summary stats for all existing projects."""
    projects = na_list_projects(include_dropped=include_archived, include_completed=include_archived)
    summaries = []
    for p in projects:
        try:
            summaries.append(na_get_project_summary_stats(p))
        except Exception:
            pass
    return summaries

def na_get_unique_authors(all_projects_summary: list) -> list[tuple[str, int]]:
    """Extract unique authors with counts from all project summaries."""
    from collections import Counter
    counts = Counter()
    for item in all_projects_summary:
        auth = (item.get('author') or '').strip()
        if auth:
            counts[auth] += 1
        else:
            counts['Chưa rõ tác giả'] += 1
    return sorted(counts.items(), key=lambda x: (-x[1], x[0].lower()))

def _na_fmt_date_vn(val: str) -> str:
    """Format YYYY-MM-DD string as DD/MM/YYYY for UI display."""
    s = (val or '').strip()
    if len(s) >= 10 and s[4] == '-' and s[7] == '-':
        return f"{s[8:10]}/{s[5:7]}/{s[0:4]}"
    return s

@st.dialog("📖 Văn Án & Giới Thiệu Tiểu Thuyết", width="large")
def na_show_synopsis_dialog(p: dict):
    """Display full novel synopsis (văn án) in a fast, clean modal dialog."""
    import html as _html
    title = p.get('title', 'Tiểu thuyết')
    orig_title = p.get('chinese_title') or p.get('korean_title') or ''
    author = p.get('author') or 'Chưa rõ tác giả'
    src_lang = p.get('source_lang', '')
    tgt_lang = p.get('target_lang', 'Vietnamese')
    desc = (p.get('description') or '').strip()
    n_raw_total = p.get('n_raw_total', 0)
    n_raw_crawled = p.get('n_raw_crawled', p.get('n_chapters', 0))
    n_trans = p.get('n_translated', 0)
    n_ch = p.get('n_chapters', 0)
    prog_pct = p.get('progress_pct', 0)
    raw_total_disp = str(n_raw_total) if n_raw_total > 0 else '—'
    slug = p.get('slug', '')

    # Header Info
    st.markdown(
        f"<div style='margin-bottom:8px;'>"
        f"<div style='font-size:1.35rem;font-weight:700;color:#0F172A;line-height:1.3;'>{_html.escape(title)}</div>"
        f"</div>",
        unsafe_allow_html=True
    )
    
    info_badges = []
    if orig_title:
        info_badges.append(f"<b>Nguyên tác:</b> {_html.escape(orig_title)}")
    info_badges.append(f"✍️ <b>Tác giả:</b> <span style='color:#0D9488;font-weight:600;'>{_html.escape(author)}</span>")
    info_badges.append(f"🌐 <b>Ngôn ngữ:</b> {src_lang} → {tgt_lang}")
    info_badges.append(f"📊 <b>Raw gốc:</b> {raw_total_disp} · <b>Đã cào:</b> {n_raw_crawled} · <b>Đã dịch:</b> {n_trans} ({prog_pct}%)")
    pub_date = _na_fmt_date_vn(p.get('published_date') or '')
    comp_date = _na_fmt_date_vn(p.get('completed_date') or '')
    if pub_date:
        date_str = f"📅 <b>Xuất bản:</b> {_html.escape(pub_date)}"
        if comp_date:
            date_str += f" → {_html.escape(comp_date)}"
        info_badges.append(date_str)

    st.markdown(
        f"<div style='font-size:0.85rem;color:#475569;margin-bottom:14px;padding:6px 12px;background:#F1F5F9;border-radius:6px;display:flex;flex-wrap:wrap;gap:12px;align-items:center;'>"
        f"{' &nbsp;•&nbsp; '.join(info_badges)}"
        f"</div>",
        unsafe_allow_html=True
    )

    # Content: Cover Image (nếu có) + Văn án
    cover_url = p.get('cover_url') or ''
    # Kiểm tra cover local trong thư mục novel_projects/<slug>/cover.*
    if not cover_url:
        p_dir = na_project_dir(slug)
        for ext in ['jpg', 'jpeg', 'png', 'webp']:
            loc_c = os.path.join(p_dir, f'cover.{ext}')
            if os.path.exists(loc_c):
                cover_url = loc_c
                break

    if cover_url:
        col_cov, col_desc = st.columns([1, 2.5])
        with col_cov:
            try:
                st.image(cover_url, use_container_width=True, caption=f"Bìa: {title}")
            except Exception:
                st.caption("🖼️ [Ảnh bìa không khả dụng]")
        with col_desc:
            if desc:
                st.markdown(
                    f"<div style='background:#F8FAFC;border:1px solid #E2E8F0;border-left:4px solid #0D9488;border-radius:8px;padding:16px 20px;font-size:0.92rem;line-height:1.75;color:#1E293B;max-height:480px;overflow-y:auto;white-space:pre-wrap;font-family:system-ui, -apple-system, sans-serif;box-shadow:inset 0 1px 2px rgba(0,0,0,0.03);margin-bottom:18px;'>"
                    f"{_html.escape(desc)}"
                    f"</div>",
                    unsafe_allow_html=True
                )
            else:
                st.info("💡 Dự án này hiện chưa có nội dung văn án giới thiệu.")
    else:
        # Synopsis Content Box (Full width)
        if desc:
            st.markdown(
                f"<div style='background:#F8FAFC;border:1px solid #E2E8F0;border-left:4px solid #0D9488;border-radius:8px;padding:16px 20px;font-size:0.92rem;line-height:1.75;color:#1E293B;max-height:450px;overflow-y:auto;white-space:pre-wrap;font-family:system-ui, -apple-system, sans-serif;box-shadow:inset 0 1px 2px rgba(0,0,0,0.03);margin-bottom:18px;'>"
                f"{_html.escape(desc)}"
                f"</div>",
                unsafe_allow_html=True
            )
        else:
            st.info("💡 Dự án này hiện chưa có nội dung văn án giới thiệu.")

    # Action Buttons
    col_act1, col_act2 = st.columns([2, 1])
    with col_act1:
        is_active = (st.session_state.get('na_project') == slug)
        if not is_active:
            if st.button("🚀 Mở Dự Án Này Làm Việc", key=f"btn_dlg_open_{slug}", type="primary", use_container_width=True):
                st.session_state['na_project'] = slug
                st.rerun()
        else:
            st.success("🎯 Dự án này hiện đang được mở làm việc")
    with col_act2:
        st.caption(f"📁 Slug: `{slug}`")

def na_get_address_matrix_data(slug: str) -> dict:
    """
    Build a 2-way address matrix for characters in the project.
    Returns:
    - characters: list of dicts with name, hanviet_name, display_name, pronoun, gender, role
    - matrix: dict {from_name: {to_name: address_str}}
    - pair_status: dict {(from_name, to_name): 'complete' | 'one_way' | 'empty'}
    """
    import re as _re
    memory = na_load_memory(slug)
    raw_chars = memory.get('characters', [])
    
    char_list = []
    seen_names = set()
    for c in raw_chars:
        if not isinstance(c, dict):
            continue
        name = (c.get('name') or '').strip()
        hv = (c.get('hanviet_name') or '').strip()
        if not (name or hv):
            continue
        primary_name = hv or name
        if primary_name.lower() in seen_names:
            continue
        seen_names.add(primary_name.lower())
        
        p3 = (c.get('third_person_pronoun') or c.get('narration_pronoun') or '').strip()
        gender = (c.get('gender') or '').strip()
        role = (c.get('role') or '').strip()
        
        char_list.append({
            'name': name,
            'hanviet_name': hv,
            'display_name': f"{hv} ({name})" if (hv and name and hv != name) else (hv or name),
            'key_name': primary_name,
            'pronoun': p3 or 'chưa đặt',
            'gender': gender or 'Chưa rõ',
            'role': role or 'Nhân vật',
            'raw': c
        })

    address_map = {}
    for r in memory.get('relationships', []):
        if not isinstance(r, dict):
            continue
        addr = (r.get('address') or '').strip()
        if not addr:
            continue
        p_from = (r.get('from') or '').strip()
        p_to = (r.get('to') or '').strip()
        pair = (r.get('pair') or '').strip()
        if pair and (not p_from or not p_to):
            m = _re.search(r'^(.*?)\s*(?:→|->|—|--|-)\s*(.*?)$', pair)
            if m:
                p_from = m.group(1).strip()
                p_to = m.group(2).strip()
        if p_from and p_to:
            address_map[(p_from.lower(), p_to.lower())] = addr

    matrix = {}
    pair_status = {}
    for c1 in char_list:
        k1 = c1['key_name']
        k1_lowers = {k1.lower(), c1['name'].lower(), c1['hanviet_name'].lower()} - {''}
        matrix[k1] = {}
        for c2 in char_list:
            k2 = c2['key_name']
            k2_lowers = {k2.lower(), c2['name'].lower(), c2['hanviet_name'].lower()} - {''}
            if k1 == k2:
                matrix[k1][k2] = c1['pronoun']
                pair_status[(k1, k2)] = 'self'
            else:
                found_addr = ''
                for f_low in k1_lowers:
                    for t_low in k2_lowers:
                        if (f_low, t_low) in address_map:
                            found_addr = address_map[(f_low, t_low)]
                            break
                    if found_addr:
                        break
                matrix[k1][k2] = found_addr

    for c1 in char_list:
        k1 = c1['key_name']
        for c2 in char_list:
            k2 = c2['key_name']
            if k1 == k2:
                continue
            a_to_b = matrix.get(k1, {}).get(k2, '')
            b_to_a = matrix.get(k2, {}).get(k1, '')
            if a_to_b and b_to_a:
                pair_status[(k1, k2)] = 'complete'
            elif a_to_b or b_to_a:
                pair_status[(k1, k2)] = 'one_way'
            else:
                pair_status[(k1, k2)] = 'empty'

    return {
        'characters': char_list,
        'matrix': matrix,
        'pair_status': pair_status
    }

def na_save_address_matrix_entry(slug: str, char_a: str, char_b: str, addr_a_to_b: str, addr_b_to_a: str):
    """Save bi-directional address pairs between Character A and Character B."""
    memory = na_load_memory(slug)
    rels = memory.setdefault('relationships', [])
    gl = memory.setdefault('glossary', [])

    if addr_a_to_b and addr_a_to_b.strip():
        na_merge_relationship_entry(rels, {
            'from': char_a.strip(),
            'to': char_b.strip(),
            'pair': f"{char_a.strip()} → {char_b.strip()}",
            'address': addr_a_to_b.strip()
        })
        na_merge_glossary_entry(gl, {
            'original': f"{char_a.strip()} → {char_b.strip()}",
            'translation': addr_a_to_b.strip(),
            'category': 'relationship',
            'confidence': 1.0,
            'approved': True
        })

    if addr_b_to_a and addr_b_to_a.strip():
        na_merge_relationship_entry(rels, {
            'from': char_b.strip(),
            'to': char_a.strip(),
            'pair': f"{char_b.strip()} → {char_a.strip()}",
            'address': addr_b_to_a.strip()
        })
        na_merge_glossary_entry(gl, {
            'original': f"{char_b.strip()} → {char_a.strip()}",
            'translation': addr_b_to_a.strip(),
            'category': 'relationship',
            'confidence': 1.0,
            'approved': True
        })

    na_save_memory(slug, memory)
    return True

def na_slugify(title: str) -> str:
    import re
    s = title.strip().lower()
    s = re.sub(r'[^\w\s-]', '', s)
    s = re.sub(r'[\s_-]+', '-', s)
    return s[:48] or 'novel'

def na_format_memory_for_prompt(memory: dict) -> str:
    lines = []
    if memory.get('characters'):
        lines.append('=== CHARACTERS ===')
        for c in memory['characters'][:30]:  # cap to avoid huge prompts
            hv_str = f" / Hán-Việt: {c['hanviet_name']}" if c.get('hanviet_name') else ""
            pronoun_str = f" | Đại từ ngôi 3: {c['third_person_pronoun']}" if c.get('third_person_pronoun') else ""
            aliases = ', '.join(c.get('aliases', []))
            lines.append(f"- {c.get('name','')}{hv_str} ({c.get('gender','')}){pronoun_str} | Aliases: {aliases} | Speech: {c.get('speech_style','')} | Honorifics: {c.get('honorifics','')}")
    if memory.get('relationships'):
        lines.append('\n=== CHARACTER FORMS OF ADDRESS (Xưng hô đối thoại 2 chiều) ===')
        for r in memory['relationships'][:40]:
            lines.append(f"- {r.get('pair', '')}: {r.get('address', '')}")
    if memory.get('glossary'):
        lines.append('\n=== PROJECT GLOSSARY ===')
        for g in memory['glossary'][:60]:
            hv_str = f" (Hán-Việt: {g['hanviet']})" if g.get('hanviet') else ""
            lines.append(f"- {g.get('original','')} → {g.get('translation','')}{hv_str} [{g.get('category','')}]")
    return '\n'.join(lines)

def na_format_clarifications_for_prompt(clarifications: dict) -> str:
    answers = clarifications.get('answers', {})
    questions = clarifications.get('questions', [])
    lines = []
    for q in questions:
        qid = q.get('id', '')
        if qid in answers:
            ans = answers[qid]
            chosen = ans.get('custom') or ans.get('choice', '')
            if not chosen:
                continue
            if "Tự quyết" in str(chosen):
                sugg = q.get('suggested', '')
                if sugg:
                    lines.append(f"- [{q.get('category','').upper()}] \"{q.get('original','')}\" → AI tự quyết định linh hoạt theo ngữ cảnh phù hợp nhất (Gợi ý tham khảo: {sugg})")
                else:
                    lines.append(f"- [{q.get('category','').upper()}] \"{q.get('original','')}\" → AI tự quyết định linh hoạt theo ngữ cảnh phù hợp nhất")
            else:
                lines.append(f"- [{q.get('category','').upper()}] \"{q.get('original','')}\" → Use: {chosen}")
    return '\n'.join(lines) if lines else 'None'

def na_build_translation_prompt(cfg: dict, memory: dict, prev_summary: str,
                                 curr_analysis: dict, clarifications: dict,
                                 prev_chunk_tail: str, chunk_text: str) -> str:
    target_lang = cfg.get('target_lang', 'Vietnamese')
    style_guide = cfg.get('style_guide', '')
    mem_str = na_format_memory_for_prompt(memory)
    clar_str = na_format_clarifications_for_prompt(clarifications)
    ch_summary = curr_analysis.get('chapter_summary', '') if curr_analysis else ''

    parts = []
    if style_guide:
        parts.append(f"=== STYLE GUIDE ===\n{style_guide}")
    if prev_summary:
        parts.append(f"=== PREVIOUS CHAPTER SUMMARY ===\n{prev_summary}")
    if ch_summary:
        parts.append(f"=== CURRENT CHAPTER CONTEXT ===\n{ch_summary}")
    if mem_str:
        parts.append(f"=== NOVEL MEMORY ===\n{mem_str}")
    if clar_str and clar_str != 'None':
        parts.append(f"=== USER DECISIONS (Clarifications) ===\n{clar_str}")
    if prev_chunk_tail:
        parts.append(f"=== PREVIOUS CONTEXT (DO NOT RETRANSLATE) ===\n{prev_chunk_tail}")
    parts.append(f"=== TRANSLATE TO {target_lang.upper()} ===\n{chunk_text}")
    return '\n\n'.join(parts)

def na_get_chapter_summary(slug: str, chapter_id: str) -> str:
    s_path = os.path.join(na_chapter_dir(slug, chapter_id), 'summary.json')
    s_data = na_load_json(s_path, {})
    if s_data.get('summary'):
        return s_data['summary'].strip()
    a_path = os.path.join(na_chapter_dir(slug, chapter_id), 'analysis.json')
    a_data = na_load_json(a_path, {})
    if a_data.get('chapter_summary'):
        return a_data['chapter_summary'].strip()
    return ''

def na_save_chapter_summary(slug: str, chapter_id: str, summary_text: str):
    s_path = os.path.join(na_chapter_dir(slug, chapter_id), 'summary.json')
    os.makedirs(os.path.dirname(s_path), exist_ok=True)
    na_save_json(s_path, {
        'chapter_id': chapter_id,
        'summary': summary_text.strip(),
        'generated_at': now_gmt7().isoformat()
    })

def na_get_prev_chapter_summary(slug: str, chapter_id: str) -> str:
    chapters = na_list_chapters(slug)
    if chapter_id not in chapters:
        return ''
    idx = chapters.index(chapter_id)
    if idx == 0:
        return ''
    prev_ch = chapters[idx - 1]
    return na_get_chapter_summary(slug, prev_ch)

def na_get_story_summary(slug: str) -> str:
    p = os.path.join(na_project_dir(slug), 'memory', 'story_summary.json')
    data = na_load_json(p, {})
    return data.get('summary', '').strip()

def na_save_story_summary(slug: str, text: str):
    p = os.path.join(na_project_dir(slug), 'memory', 'story_summary.json')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    na_save_json(p, {
        'slug': slug,
        'summary': text.strip(),
        'updated_at': now_gmt7().isoformat()
    })

# def na_generate_chapter_summary(slug: str, chapter_id: str, model: str = "gemini-2.5-flash", stat_obj=None) -> str:
def na_generate_chapter_summary(slug: str, chapter_id: str, model: str = "gemini-3.5-flash-lite", stat_obj=None) -> str:
    tr_path = os.path.join(na_chapter_dir(slug, chapter_id), 'translation.md')
    text_content = ""
    if os.path.exists(tr_path):
        with open(tr_path, 'r', encoding='utf-8') as f:
            full_md = f.read()
        text_content = re.sub(r'^---[\s\S]*?---\s*', '', full_md, count=1).strip()
    if not text_content:
        raw_path = os.path.join(na_chapter_dir(slug, chapter_id), 'source.md')
        if os.path.exists(raw_path):
            with open(raw_path, 'r', encoding='utf-8') as f:
                text_content = f.read().strip()
    if not text_content:
        raise ValueError(f"Chương {chapter_id} chưa có nội dung để tóm tắt.")

    meta = na_load_json(os.path.join(na_chapter_dir(slug, chapter_id), 'meta.json'), {})
    ch_title = meta.get('title') or chapter_id

    sys_prompt = (
        "Bạn là biên tập viên tiểu thuyết chuyên nghiệp. Nhiệm vụ của bạn là tóm tắt chương truyện sau bằng Tiếng Việt.\n"
        "Yêu cầu:\n"
        "1. Tóm tắt súc tích, mạch lạc (khoảng 150 - 280 từ).\n"
        "2. Nêu bật các sự kiện và hành động chính diễn ra trong chương.\n"
        "3. Thể hiện sự phát triển tâm lý, lời thoại quan trọng hoặc biến chuyển quan hệ nhân vật.\n"
        "4. Nêu tình huống kết chương / điểm thắt (cliffhanger) nếu có.\n"
        "5. Tuyệt đối không mở đầu bằng các câu sáo rỗng như 'Chương này nói về...', 'Sau đây là tóm tắt...', hãy đi thẳng vào nội dung."
    )
    user_prompt = f"=== TIÊU ĐỀ: {ch_title} ===\n\n=== NỘI DUNG CHƯƠNG ===\n{text_content[:15000]}"
    result = generate_with_retry(
        model,
        user_prompt,
        sys_prompt,
        status_w=stat_obj,
        retries=3,
        temp=0.2,
        max_output_tokens=600
    )
    if result:
        clean_res = result.strip()
        na_save_chapter_summary(slug, chapter_id, clean_res)
        return clean_res
    raise RuntimeError("AI không phản hồi tóm tắt chương.")

# def na_generate_story_summary(slug: str, model: str = "gemini-2.5-flash", stat_obj=None) -> str:
def na_generate_story_summary(slug: str, model: str = "gemini-3.5-flash-lite", stat_obj=None) -> str:
    cfg = na_load_config(slug)
    title = cfg.get('title', slug)
    author = cfg.get('author', '')
    desc = cfg.get('description', '')
    mem = na_load_memory(slug)
    chars = mem.get('characters', [])
    char_info = []
    for c in chars[:8]:
        c_name = c.get('name') or c.get('hanviet_name') or ''
        c_role = c.get('notes') or c.get('speech_style') or ''
        if c_name:
            char_info.append(f"- {c_name}: {c_role}")

    chapters = na_list_chapters(slug)
    ch_summaries = []
    for ch in chapters:
        s = na_get_chapter_summary(slug, ch)
        meta = na_load_json(os.path.join(na_chapter_dir(slug, ch), 'meta.json'), {})
        ch_title = meta.get('title') or ch
        if s:
            ch_summaries.append(f"[{ch_title}]: {s}")

    if not ch_summaries and not desc:
        raise ValueError("Chưa có tóm tắt chương hoặc văn án nào để tổng hợp tóm tắt cốt truyện.")

    sys_prompt = (
        "Bạn là biên tập viên văn học và tiểu thuyết gia xuất sắc. Hãy viết một bản Tóm Tắt Toàn Bộ Cốt Truyện (Story Recap / Overview) "
        "toàn diện và lôi cuốn cho tác phẩm, chuẩn văn phong tiếng Việt mượt mà.\n"
        "Cấu trúc bản tóm tắt:\n"
        "1. Bối cảnh & Tiền đề: Thiết lập thế giới, thân phận nhân vật chính, xung đột mở đầu.\n"
        "2. Diễn biến cốt truyện chính: Các sự kiện trọng tâm theo dòng thời gian qua các chương đã có.\n"
        "3. Bước ngoặt & Mối quan hệ: Sự phát triển cảm xúc, liên minh, hoặc mâu thuẫn then chốt giữa các nhân vật.\n"
        "4. Định hướng tiếp theo: Trạng thái hiện tại của câu chuyện.\n"
        "Viết liền mạch, chia 3-5 đoạn văn chuẩn, độ dài khoảng 300 - 600 từ. Không thêm lời dẫn rườm rà."
    )
    user_prompt = (
        f"=== THÔNG TIN TRUYỆN: {title} ===\n"
        f"Tác giả: {author}\n"
        f"Văn án gốc: {desc}\n\n"
        f"=== NHÂN VẬT CHÍNH ===\n" + "\n".join(char_info) + "\n\n"
        f"=== TÓM TẮT CÁC CHƯƠNG ĐÃ DỊCH ===\n" + "\n\n".join(ch_summaries)
    )
    result = generate_with_retry(
        model,
        user_prompt,
        sys_prompt,
        status_w=stat_obj,
        retries=3,
        temp=0.3,
        max_output_tokens=1500
    )
    if result:
        clean_res = result.strip()
        na_save_story_summary(slug, clean_res)
        return clean_res
    raise RuntimeError("AI không phản hồi tóm tắt cốt truyện.")

def na_save_chapter_as_md(slug: str, chapter_id: str, content: str):
    """Save translated chapter as .md with frontmatter."""
    cfg = na_load_config(slug)
    title = f"{cfg.get('title', slug)} — {chapter_id}"
    md_content = f"---\ntitle: {title}\n---\n\n{content}"
    out_path = os.path.join(na_chapter_dir(slug, chapter_id), 'translation.md')
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(md_content)
    return out_path

def na_run_consistency_review_for_chapter(slug: str, chapter_id: str, cfg: dict = None, memory: dict = None, stat_obj=None) -> str:
    """Run consistency review for a single translated chapter and save review_report.json."""
    ch_dir = na_chapter_dir(slug, chapter_id)
    trans_path = os.path.join(ch_dir, 'translation.md')
    if not os.path.exists(trans_path):
        return None
    with open(trans_path, 'r', encoding='utf-8') as _f:
        raw_trans = _f.read()
    import re as _re
    clean_trans = _re.sub(r'^---[\s\S]*?---\s*', '', raw_trans, count=1).strip()
    if not clean_trans:
        return None

    if not cfg:
        cfg = na_load_config(slug)
    if not memory:
        memory = na_load_memory(slug)

    style_guide = cfg.get('style_guide', '') if cfg else ''
    sys_rev = (
        f"You are a strict literary editor reviewing a {cfg.get('target_lang','Vietnamese')} translation.\n"
        "Review the translation for:\n"
        "1. Terminology consistency (same terms translated the same way)\n"
        "2. Character name consistency\n"
        "3. Honorific consistency\n"
        "4. Pronoun consistency (đại từ ngôi 3 và xưng hô đối thoại 2 chiều)\n"
        "5. Missing or repeated sentences\n"
        "6. Natural flow and readability\n"
        "7. Any mistranslations based on the glossary provided\n"
        "8. Sentence length & punctuation flow: Recommend lengthening choppy sentences into smooth compound sentences. Reduce excessive commas or dashes (-) that break reading flow.\n"
        "9. Forms of address & age hierarchy: Verify dialogue carefully, especially between younger gong (công) and older shou (thụ). Flag any inverted or inappropriate address.\n"
        "10. Hostile tone restriction: NEVER allow vulgar 'tao - mày' in hostile dialogue; strictly require refined 'ta - ngươi'.\n"
        "Output a structured report in Markdown with section headers. List each issue with line reference and suggested fix."
    )
    mem_str_rev = na_format_memory_for_prompt(memory)
    prompt_rev_parts = []
    if style_guide:
        prompt_rev_parts.append(f"=== STYLE GUIDE & PROJECT RULES ===\n{style_guide}")
    prompt_rev_parts.append(f"=== NOVEL MEMORY ===\n{mem_str_rev}")
    prompt_rev_parts.append(f"=== TRANSLATION TO REVIEW ===\n{clean_trans[:8000]}")
    prompt_rev = "\n\n".join(prompt_rev_parts)

    review_result = generate_with_retry(
        # "gemini-2.5-flash", prompt_rev, sys_rev,
        "gemini-3.5-flash-lite", prompt_rev, sys_rev,
        stat_obj, retries=8, temp=0.1
    )
    if review_result:
        review_path = os.path.join(ch_dir, 'review_report.json')
        na_save_json(review_path, {
            'chapter_id': chapter_id,
            'reviewed_at': now_gmt7().isoformat(),
            'report': review_result
        })
        return review_result
    return None

def na_apply_review_fixes_for_chapter(slug: str, chapter_id: str, cfg: dict = None, memory: dict = None, stat_obj=None) -> str:
    """Revise and fix a translated chapter according to its review_report.json."""
    ch_dir = na_chapter_dir(slug, chapter_id)
    trans_path = os.path.join(ch_dir, 'translation.md')
    review_path = os.path.join(ch_dir, 'review_report.json')
    if not os.path.exists(trans_path) or not os.path.exists(review_path):
        return None

    with open(trans_path, 'r', encoding='utf-8') as _f:
        raw_trans = _f.read()
    import re as _re
    clean_trans = _re.sub(r'^---[\s\S]*?---\s*', '', raw_trans, count=1).strip()
    if not clean_trans:
        return None

    review_data = na_load_json(review_path, {})
    report_text = review_data.get('report', '').strip()
    if not report_text:
        return None

    if not cfg:
        cfg = na_load_config(slug)
    if not memory:
        memory = na_load_memory(slug)

    style_guide = cfg.get('style_guide', '') if cfg else ''
    sys_apply = (
        f"You are an expert literary copyeditor specializing in {cfg.get('target_lang', 'Vietnamese')} translations.\n"
        "Your task is to revise and correct a novel translation strictly addressing the issues identified in the Consistency Review Report.\n"
        "RULES:\n"
        "1. Correct all terminology inconsistencies, character names, honorifics, pronouns, and mistranslations pointed out in the report.\n"
        "2. Strictly align with the Novel Memory & Glossary.\n"
        "3. Maintain natural, fluent prose and keep dialogue and narrative formatting properly separated.\n"
        "4. Lengthen choppy sentences into fluid, engaging prose. Minimize unnecessary commas and dashes (-) that fragment reading flow.\n"
        "5. Correct all misaddressed dialogue, respecting younger gong (công) vs older shou (thụ) dynamics. Replace any 'tao - mày' with 'ta - ngươi'.\n"
        "6. Output ONLY the complete revised translation text. Do NOT include any code block fences (```markdown), intro/outro remarks, or notes."
    )
    mem_rev_str = na_format_memory_for_prompt(memory)
    prompt_apply_parts = []
    if style_guide:
        prompt_apply_parts.append(f"=== STYLE GUIDE & PROJECT RULES ===\n{style_guide}")
    prompt_apply_parts.append(f"=== NOVEL MEMORY & GLOSSARY ===\n{mem_rev_str}")
    prompt_apply_parts.append(f"=== CONSISTENCY REVIEW REPORT ===\n{report_text}")
    prompt_apply_parts.append(f"=== BẢN DỊCH HIỆN TẠI CẦN CHỈNH SỬA ===\n{clean_trans}")
    prompt_apply = "\n\n".join(prompt_apply_parts)

    revised_text = generate_with_retry(
        # "gemini-2.5-flash", prompt_apply, sys_apply,
        "gemini-3.5-flash-lite", prompt_apply, sys_apply,
        stat_obj, retries=8, temp=0.2
    )
    if revised_text:
        revised_text = _re.sub(r'^```(?:markdown)?\s*', '', revised_text.strip(), flags=_re.IGNORECASE)
        revised_text = _re.sub(r'\s*```$', '', revised_text).strip()
        na_save_chapter_as_md(slug, chapter_id, revised_text)

        fix_note = f"\n\n> 🛠️ **Đã tự động sửa bản dịch theo Review này vào lúc {now_gmt7().strftime('%H:%M:%S %d/%m/%Y')}.**"
        updated_report = report_text + fix_note
        review_data['report'] = updated_report
        review_data['applied_at'] = now_gmt7().isoformat()
        na_save_json(review_path, review_data)
        return revised_text
    return None

def na_save_chapter(slug: str, chapter_id: str, title_str: str, raw_text: str, chunk_sz: int = 20) -> dict:
    """Save raw chapter and split into chunk files."""
    ch_dir = na_chapter_dir(slug, chapter_id)
    chunks_dir = os.path.join(ch_dir, 'chunks')
    os.makedirs(chunks_dir, exist_ok=True)

    paras = [p.strip() for p in raw_text.split('\n') if p.strip()]
    n_chunks = (len(paras) + chunk_sz - 1) // chunk_sz if paras else 1

    source_md = f"---\ntitle: {title_str}\n---\n\n{raw_text}"
    with open(os.path.join(ch_dir, 'source.md'), 'w', encoding='utf-8') as _f:
        _f.write(source_md)

    for ci in range(n_chunks):
        s, e = ci * chunk_sz, (ci + 1) * chunk_sz
        chunk_text = '\n'.join(paras[s:e])
        with open(os.path.join(chunks_dir, f'chunk_{ci+1:03d}.md'), 'w', encoding='utf-8') as _f:
            _f.write(f"---\ntitle: {title_str} — Chunk {ci+1}/{n_chunks}\n---\n\n{chunk_text}")

    meta = {
        'chapter_id': chapter_id,
        'title': title_str,
        'imported_at': now_gmt7().isoformat(),
        'n_paragraphs': len(paras),
        'n_chunks': n_chunks,
        'chunk_size': chunk_sz,
    }
    na_save_json(os.path.join(ch_dir, 'meta.json'), meta)
    return meta

def na_safe_parse_json(text: str):
    """Robustly parse JSON output from AI model with automatic repairs."""
    if not text or not text.strip():
        return {}

    import re as _re

    # 1. Extract markdown code block if present
    match = _re.search(r'```(?:json)?\s*([\s\S]*?)```', text, _re.IGNORECASE)
    cleaned = match.group(1).strip() if match else text.strip()

    if not (cleaned.startswith('{') or cleaned.startswith('[')):
        m_obj = _re.search(r'(\{[\s\S]*\}|\[[\s\S]*\])', cleaned)
        if m_obj:
            cleaned = m_obj.group(1).strip()

    # 2. Try standard json.loads
    try:
        return json.loads(cleaned)
    except Exception:
        pass

    # 3. Try json_repair library
    try:
        import json_repair
        repaired = json_repair.repair_json(cleaned, return_objects=True)
        if isinstance(repaired, (dict, list)):
            return repaired
    except Exception:
        pass

    # 4. Fallback trailing comma cleanup
    cleaned_trailing = _re.sub(r',\s*([}\]])', r'\1', cleaned)
    return json.loads(cleaned_trailing)

# =================== TAB 11 RENDERING ===================
if tabs.is_active(11):
    with tabs[11]:
        if not client:
            st.warning("⚠️ Cấu hình API Key trong `.env` trước.")
            st.stop()

        NA_VIEWS = [
            "📁 Projects",
            "📖 Đọc Truyện",
            "📥 Import Chapter",
            "🔬 Analyze",
            "❓ Clarifications",
            "🌐 Translate",
            "📝 Tóm Tắt Truyện",
            "🧠 Memory",
        ]
        active_view = st.session_state.get("na_active_view", NA_VIEWS[0])
        if active_view not in NA_VIEWS:
            active_view = NA_VIEWS[0]
            st.session_state["na_active_view"] = active_view

        is_focus_reader = bool(
            active_view == "📖 Đọc Truyện"
            and st.session_state.get("na_reader_focus_mode", False)
        )

        if st.session_state.pop("na_scroll_to_top", False):
            import streamlit.components.v1 as _na_components
            _na_scroll_ts = int(time.time() * 1000)
            _na_components.html(
                f"""<script>
                (function() {{
                    const _ts = {_na_scroll_ts};
                    try {{
                        const doc = window.parent.document;
                        const targets = [
                            window.parent,
                            doc.documentElement,
                            doc.body,
                            doc.querySelector('[data-testid="stMain"]'),
                            doc.querySelector('section.main'),
                            doc.querySelector('.main'),
                            doc.querySelector('[data-testid="stAppViewContainer"]')
                        ];
                        const doScroll = () => {{
                            targets.forEach(el => {{
                                if (!el) return;
                                try {{
                                    if (typeof el.scrollTo === 'function') el.scrollTo({{ top: 0, behavior: 'instant' }});
                                    if ('scrollTop' in el) el.scrollTop = 0;
                                }} catch(e) {{}}
                            }});
                        }};
                        doScroll();
                        setTimeout(doScroll, 60);
                        setTimeout(doScroll, 180);
                    }} catch(e) {{}}
                }})();
                </script>""",
                height=0,
            )

        if is_focus_reader:
            _f_proj = st.session_state.get("na_project", "")
            _f_cfg = na_load_config(_f_proj) if _f_proj else {}
            _f_title = html_lib.escape(_f_cfg.get("title", _f_proj or "Chưa chọn truyện"))
            _fc1, _fc2, _fc3 = st.columns([1.25, 3.3, 1.45], vertical_alignment="center")
            with _fc1:
                if st.button("← Về Kệ Sách", key="na_focus_back_shelf", use_container_width=True):
                    st.session_state["na_reader_focus_mode"] = False
                    st.session_state["na_active_view"] = NA_VIEWS[0]
                    st.session_state["na_scroll_to_top"] = True
                    st.rerun()
            with _fc2:
                st.markdown(
                    f"<div style='text-align:center;font-family:\"Merriweather\",Georgia,serif;font-weight:700;font-size:1.05rem;color:#2D2A26;'>"
                    f"📖 {_f_title}</div>",
                    unsafe_allow_html=True,
                )
            with _fc3:
                if st.button("⚙️ Hiện Menu Tab", key="na_focus_show_tabs", use_container_width=True):
                    st.session_state["na_reader_focus_mode"] = False
                    st.rerun()
        else:
            st.markdown("""
            <div style='margin-bottom:0.75rem;'>
              <h2 style='margin:0;color:#2D2A26;font-family:"Merriweather",Georgia,serif;font-size:1.55rem;font-weight:700;'>Thư Viện & Studio Dịch Thuật</h2>
              <p style='margin:0.2rem 0 0;color:#6E675F;font-size:0.88rem;'>
                AI dịch tiểu thuyết — Ghi nhớ dài hạn · Human-in-the-loop · Nhất quán xuyên suốt
              </p>
            </div>
            """, unsafe_allow_html=True)
            _na_nav_cols = st.columns(len(NA_VIEWS))
            for _idx_v, _v_name in enumerate(NA_VIEWS):
                with _na_nav_cols[_idx_v]:
                    _is_cur_v = (active_view == _v_name)
                    if st.button(
                        _v_name,
                        key=f"na_top_nav_{_idx_v}",
                        type="primary" if _is_cur_v else "secondary",
                        use_container_width=True,
                    ):
                        st.session_state["na_active_view"] = _v_name
                        st.session_state["na_reader_focus_mode"] = False
                        st.rerun()

        # ── Helper: project selector (persistent) ──
        all_projects = na_list_projects()
        _na_proj_opts = ["(Chưa chọn project)"] + all_projects
        _na_proj_default = 0
        if st.session_state.get('na_project') in all_projects:
            _na_proj_default = _na_proj_opts.index(st.session_state['na_project'])

        # ===================== SUB-TAB 0: PROJECTS (NOVEL LIBRARY HUB) =====================
        if active_view == NA_VIEWS[0]:
            st.markdown("""
            <div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:0.8rem;'>
              <div>
                <h3 style='margin:0;color:#2D2A26;font-size:1.35rem;'>📚 Thư Viện Tiểu Thuyết (Novel Library Hub)</h3>
                <span style='color:#6B7280;font-size:0.88rem;'>Quản lý tất cả dự án dịch thuật, tìm kiếm theo tác giả, theo dõi tiến độ và chuyển nhanh studio</span>
              </div>
            </div>
            """, unsafe_allow_html=True)

            all_summaries = na_get_all_projects_summary(include_archived=True)
            active_summaries = [p for p in all_summaries if not p['is_dropped'] and not p['is_completed']]
            completed_summaries = [p for p in all_summaries if p['is_completed']]
            dropped_summaries = [p for p in all_summaries if p['is_dropped']]

            cur_lib_tab = st.session_state.get('na_lib_tab_mode', 'active')
            if cur_lib_tab not in ['active', 'completed', 'dropped']:
                cur_lib_tab = 'active'

            if cur_lib_tab == 'completed':
                target_list_for_authors = completed_summaries
            elif cur_lib_tab == 'dropped':
                target_list_for_authors = dropped_summaries
            else:
                target_list_for_authors = active_summaries

            unique_authors = na_get_unique_authors(target_list_for_authors)

            total_active_cnt = len(active_summaries)
            total_completed_cnt = len(completed_summaries)
            total_dropped_cnt = len(dropped_summaries)
            total_chapters_cnt = sum(p['n_raw_crawled'] for p in active_summaries)
            total_raw_orig_cnt = sum(p['n_raw_total'] for p in active_summaries if p['n_raw_total'] > 0)
            total_raw_known_projects = sum(1 for p in active_summaries if p['n_raw_total'] > 0)
            total_trans_cnt = sum(p['n_translated'] for p in active_summaries)
            total_authors_cnt = len(unique_authors)

            # --- TOP KPI STRIP (Warm Editorial Studio) ---
            _pct_all = int(total_trans_cnt / total_chapters_cnt * 100) if total_chapters_cnt > 0 else 0
            _raw_orig_kpi = f" · Raw gốc: {total_raw_orig_cnt:,} ({total_raw_known_projects} bộ)" if total_raw_orig_cnt > 0 else ""
            _kr_cnt = sum(1 for _p in active_summaries if 'korean' in _p.get('source_lang', '').lower())
            _cn_cnt = sum(1 for _p in active_summaries if 'chinese' in _p.get('source_lang', '').lower())
            curr_act = st.session_state.get('na_project')
            curr_title = next((p['title'] for p in all_summaries if p['slug'] == curr_act), 'Chưa chọn')
            st.markdown(f"""
            <div class="wes-kpi-grid">
              <div class="wes-kpi-card">
                <div class="wes-kpi-label">📖 Đã Dịch / Đã Cào</div>
                <div class="wes-kpi-val">{total_trans_cnt:,} <span style="font-size:0.95rem;font-weight:500;color:#6E675F;">/ {total_chapters_cnt:,}</span></div>
                <span class="wes-pill wes-pill-teal">{_pct_all}% đã dịch{_raw_orig_kpi}</span>
              </div>
              <div class="wes-kpi-card">
                <div class="wes-kpi-label">📚 Dự Án Đang Theo Dõi</div>
                <div class="wes-kpi-val">{total_active_cnt}</div>
                <span class="wes-pill wes-pill-amber">{_kr_cnt} KR · {_cn_cnt} CN · {total_completed_cnt} Xong</span>
              </div>
              <div class="wes-kpi-card">
                <div class="wes-kpi-label">🎯 Studio Đang Mở</div>
                <div class="wes-kpi-val" style="font-size:1.15rem;line-height:1.4;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{html_lib.escape(curr_title)}</div>
                <span class="wes-pill wes-pill-neutral">{total_dropped_cnt} Drop · {total_authors_cnt} Tác giả</span>
              </div>
            </div>
            """, unsafe_allow_html=True)

            # --- CONTINUE READING QUICK BAR (1-CLICK INTO FOCUS READER) ---
            _na_readable = [p for p in all_summaries if p['n_translated'] > 0]
            if _na_readable:
                _cont_p = next((p for p in _na_readable if p['slug'] == curr_act), _na_readable[0])
                try:
                    from novel_reader_helper import na_list_translated_chapters as _na_list_tr_ch
                except ImportError:
                    from scripts.novel_reader_helper import na_list_translated_chapters as _na_list_tr_ch
                _cont_chs = _na_list_tr_ch(_cont_p['slug'])
                _cont_ch = st.session_state.get(f"na_active_ch_{_cont_p['slug']}")
                if _cont_ch not in _cont_chs and _cont_chs:
                    _cont_ch = _cont_chs[0]
                _cr1, _cr2 = st.columns([3.8, 1.2], vertical_alignment="center")
                with _cr1:
                    st.markdown(
                        f"<div style='background:#FCFBF7;border:1px solid rgba(13,148,136,0.28);border-left:4px solid #0D9488;"
                        f"border-radius:10px;padding:0.6rem 0.95rem;font-size:0.86rem;color:#2D2A26;margin-bottom:0.6rem;'>"
                        f"📖 <strong>Đọc tiếp nhanh:</strong> {html_lib.escape(_cont_p['title'])} "
                        f"<span style='color:#6E675F;'>· {html_lib.escape(_cont_ch or '')} ({_cont_p['n_translated']} chương đã dịch)</span>"
                        f"</div>",
                        unsafe_allow_html=True,
                    )
                with _cr2:
                    if st.button("📖 Đọc tiếp →", key="na_btn_continue_read", type="primary", use_container_width=True):
                        st.session_state["na_project"] = _cont_p["slug"]
                        st.session_state["na_active_view"] = NA_VIEWS[1]
                        st.session_state["na_reader_focus_mode"] = True
                        st.session_state["na_scroll_to_top"] = True
                        st.rerun()

            # --- EXPANDER TẠO PROJECT MỚI ---
            with st.expander("➕ Tạo Project Tiểu Thuyết Mới (Nhấn để mở form)", expanded=False):
                with st.form("na_create_form_modern"):
                    col_cf1, col_cf2 = st.columns([2, 1])
                    with col_cf1:
                        na_title = st.text_input("Tên tiểu thuyết *", placeholder="VD: Thiên Đạo Đồ Thư Quán")
                        na_author = st.text_input("Tác giả / Nguồn *", value="Web Novel / Rin Translation", placeholder="VD: Tên tác giả (Nhất Lạc Nhất Khinh, 52Shuku...)")
                    with col_cf2:
                        _langs_s = ["Chinese", "Korean", "Japanese", "English", "Other"]
                        na_src_lang = st.selectbox("Ngôn ngữ gốc", _langs_s, index=0)
                        na_tgt_lang = st.selectbox("Ngôn ngữ dịch", ["Vietnamese", "English"], index=0)
                    
                    na_desc = st.text_area("Văn án / Tóm tắt truyện (Description)",
                        placeholder="Nhập văn án, tóm tắt nội dung, thiết lập nhân vật... (sẽ tự động xuất thành chương 'Văn Án' ở đầu sách khi đóng gói EPUB)",
                        height=95)
                    
                    col_style1, col_style2 = st.columns(2)
                    with col_style1:
                        preset_genre = st.selectbox("Preset Thể loại (Gợi ý Style Guide):", [
                            "Tự do / Mặc định",
                            "Cổ trang / Tiên hiệp / Huyền huyễn",
                            "Hiện đại / Đô thị / Giới giải trí",
                            "Trọng sinh / Xuyên thư / Hệ thống",
                            "Mạt thế / Vô hạn lưu / Linh dị"
                        ])
                    with col_style2:
                        na_threshold = st.slider("Ngưỡng tự động dịch (%)", min_value=50, max_value=95, value=80, help="Confidence < ngưỡng này sẽ đưa vào Clarification Center")
                    
                    default_style_map = {
                        "Cổ trang / Tiên hiệp / Huyền huyễn": "Dịch văn phong cổ phong trang nhã, bảo tồn âm Hán-Việt cho tên người, chiêu thức, môn phái. Xưng hô chuẩn mực theo thứ bậc sư môn (Vi sư/Đồ nhi, Huynh/Đệ, Trẫm/Khanh).",
                        "Hiện đại / Đô thị / Giới giải trí": "Văn phong hiện đại, tự nhiên, gãy gọn, xưng hô phù hợp bối cảnh công sở hoặc tình cảm (Tôi/Anh/Cậu/Em/Sếp).",
                        "Trọng sinh / Xuyên thư / Hệ thống": "Giữ đúng thuật ngữ hệ thống, ký chủ, nhiệm vụ, chỉ số. Phân biệt rõ giọng nói vô cảm của cơ quan hệ thống và cảm xúc của nhân vật chính.",
                        "Mạt thế / Vô hạn lưu / Linh dị": "Nhịp văn dồn dập, căng thẳng, thuật ngữ phó bản, quái vật, dị năng chuẩn xác.",
                        "Tự do / Mặc định": "Dịch văn xuôi tự nhiên, trung thành nguyên tác 1:1, bảo toàn xưng hô nhất quán theo Memory."
                    }
                    na_style = st.text_area("Style Guide chi tiết:", value=default_style_map.get(preset_genre, ""), height=80)
                    
                    submitted = st.form_submit_button("🚀 Khởi Tạo Dự Án Ngay", type="primary", use_container_width=True)
                    if submitted:
                        if not na_title.strip():
                            st.error("❌ Tên tiểu thuyết không được để trống!")
                        else:
                            slug = na_slugify(na_title)
                            if os.path.exists(na_project_dir(slug)):
                                slug = slug + f"-{int(time.time()) % 10000}"
                            cfg_new = {
                                'title': na_title.strip(),
                                'author': na_author.strip() or "Web Novel / Rin Translation",
                                'description': na_desc.strip(),
                                'slug': slug,
                                'source_lang': na_src_lang,
                                'target_lang': na_tgt_lang,
                                'style_guide': na_style.strip(),
                                'confidence_threshold': na_threshold / 100,
                                'chunk_size': 20,
                                'created_at': now_gmt7().isoformat(),
                                'chapters_count': 0,
                            }
                            na_save_config(slug, cfg_new)
                            na_save_memory(slug, {'characters':[], 'glossary':[], 'timeline':[], 'relationships':[]})
                            st.session_state['na_project'] = slug
                            log_action("Novel Agent", f"Tạo project mới: {na_title}")
                            st.success(f"🎉 Đã khởi tạo thành công project **{na_title}**!")
                            st.rerun()

            st.markdown("<hr style='margin:0.8rem 0;border-color:#E5E7EB;'/>", unsafe_allow_html=True)

            # --- TAB CHỌN: ĐANG THEO DÕI VS ĐÃ ĐỌC XONG VS DROP LIST ---
            col_t_act, col_t_done, col_t_drop = st.columns(3)
            with col_t_act:
                btn_act_type = "primary" if cur_lib_tab == 'active' else "secondary"
                if st.button(f"📚 Đang Theo Dõi ({total_active_cnt})", key="na_btn_mode_active", type=btn_act_type, use_container_width=True):
                    st.session_state['na_lib_tab_mode'] = 'active'
                    st.rerun()
            with col_t_done:
                btn_done_type = "primary" if cur_lib_tab == 'completed' else "secondary"
                if st.button(f"✅ Đã Đọc Xong ({total_completed_cnt})", key="na_btn_mode_completed", type=btn_done_type, use_container_width=True):
                    st.session_state['na_lib_tab_mode'] = 'completed'
                    st.rerun()
            with col_t_drop:
                btn_drop_type = "primary" if cur_lib_tab == 'dropped' else "secondary"
                if st.button(f"📦 Drop List ({total_dropped_cnt})", key="na_btn_mode_dropped", type=btn_drop_type, use_container_width=True):
                    st.session_state['na_lib_tab_mode'] = 'dropped'
                    st.rerun()

            if cur_lib_tab == 'completed':
                st.info("✅ **Danh Sách Đã Đọc Xong:** Những bộ truyện bạn đã hoàn thành đọc. Toàn bộ file nguồn, bản dịch và dữ liệu trong thư mục `src` (`novel_projects/`) vẫn được lưu giữ an toàn 100%. Bạn có thể bấm nút **🔄 Đọc Lại** để chuyển lại về Thư viện chính bất kỳ lúc nào.")
            elif cur_lib_tab == 'dropped':
                st.info("📦 **Drop List:** Danh sách các bộ truyện bạn không còn hứng thú theo dõi. Toàn bộ file nguồn, bản dịch và dữ liệu trong thư mục `src` (`novel_projects/`) vẫn được lưu giữ an toàn 100%. Bạn có thể khôi phục lại bất kỳ lúc nào bằng nút **🔄 Khôi phục**.")

            # --- SEARCH & FILTER TOOLBAR ---
            st.markdown("#### 🔍 Bộ Lọc & Tìm Kiếm Dự Án")
            
            search_query = st.text_input("Tìm kiếm theo tên truyện, tác giả hoặc từ khóa:", 
                                         value=st.session_state.get('na_lib_search', ''),
                                         placeholder="Nhập tên truyện, tên tác giả (VD: Nhất Lạc Nhất Khinh, 52Shuku, Tiên Hiệp...)",
                                         key="na_lib_search_input")

            # Language quick counts for the current tab
            cur_tab_items = completed_summaries if cur_lib_tab == 'completed' else (dropped_summaries if cur_lib_tab == 'dropped' else active_summaries)
            cnt_cn = sum(1 for p in cur_tab_items if (p.get('source_lang') or '').strip().lower() == 'chinese' or bool(p.get('chinese_title')))
            cnt_kr = sum(1 for p in cur_tab_items if (p.get('source_lang') or '').strip().lower() == 'korean' or bool(p.get('korean_title')))
            cnt_all = len(cur_tab_items)
            cnt_other = cnt_all - cnt_cn - cnt_kr
            if cnt_other < 0:
                cnt_other = 0

            # Language quick filter options
            lang_filter_keys = ["all", "chinese", "korean"]
            lang_label_map = {
                "all": f"🌐 Tất cả ({cnt_all})",
                "chinese": f"🇨🇳 Truyện Trung ({cnt_cn})",
                "korean": f"🇰🇷 Truyện Hàn ({cnt_kr})"
            }
            if cnt_other > 0:
                lang_filter_keys.append("other")
                lang_label_map["other"] = f"🌍 Khác ({cnt_other})"

            cur_lang_filter = st.session_state.get('na_filter_lang_code', 'all')
            if cur_lang_filter not in lang_filter_keys:
                cur_lang_filter = 'all'

            st.markdown("**Nguồn gốc & Ngôn ngữ truyện:**")
            sel_lang_code = st.pills(
                "Lọc theo nguồn truyện:",
                options=lang_filter_keys,
                format_func=lambda x: lang_label_map.get(x, x),
                selection_mode="single",
                default=cur_lang_filter,
                key="na_filter_lang_pills",
                label_visibility="collapsed"
            )
            if not sel_lang_code:
                sel_lang_code = 'all'
            st.session_state['na_filter_lang_code'] = sel_lang_code

            # POV quick filter pills (Chủ công / Chủ thụ)
            cnt_cc = sum(1 for p in cur_tab_items if p.get('pov_tag') == 'Chủ công')
            cnt_ct = sum(1 for p in cur_tab_items if p.get('pov_tag') == 'Chủ thụ')
            pov_filter_keys = ["all", "Chủ công", "Chủ thụ"]
            pov_label_map = {
                "all": f"🏷️ Tất cả góc nhìn ({cnt_all})",
                "Chủ công": f"🔵 Chủ công ({cnt_cc})",
                "Chủ thụ": f"🩷 Chủ thụ ({cnt_ct})"
            }
            cur_pov_filter = st.session_state.get('na_filter_pov', 'all')
            if cur_pov_filter not in pov_filter_keys:
                cur_pov_filter = 'all'
            sel_pov_code = st.pills(
                "Lọc theo Chủ công / Chủ thụ:",
                options=pov_filter_keys,
                format_func=lambda x: pov_label_map.get(x, x),
                selection_mode="single",
                default=cur_pov_filter,
                key="na_filter_pov_pills",
                label_visibility="collapsed"
            )
            if not sel_pov_code:
                sel_pov_code = 'all'
            st.session_state['na_filter_pov'] = sel_pov_code

            col_flt1, col_flt2, col_flt3 = st.columns([2.4, 1.4, 1.8])
            
            # Author filter options
            author_options = ["Tất cả tác giả"] + [f"{a} ({cnt})" for a, cnt in unique_authors]
            cur_author_filter = st.session_state.get('na_filter_author', "Tất cả tác giả")
            if cur_author_filter not in author_options:
                cur_author_filter = "Tất cả tác giả"
            
            with col_flt1:
                sel_author = st.selectbox("✍️ Lọc theo Tác giả:", author_options, 
                                          index=author_options.index(cur_author_filter),
                                          key="na_filter_author_widget")
                st.session_state['na_filter_author'] = sel_author

            with col_flt2:
                # Supplementary dropdown for specific language precision
                detailed_lang_options = ["Tất cả ngôn ngữ", "Chinese", "Korean", "English", "Other"]
                sel_lang_dropdown = st.selectbox("🌐 Chi tiết ngôn ngữ:", detailed_lang_options, key="na_filter_lang_detail")

            with col_flt3:
                sort_options = [
                    "🕒 Mới cập nhật (Mới → Cũ)",
                    "🕰️ Cập nhật cũ nhất (Cũ → Mới)",
                    "📅 Ngày đăng (Mới → Cũ)",
                    "📊 Tiến độ dịch (Cao → Thấp)",
                    "🔤 Tên truyện (A → Z)",
                ]
                sel_sort_mode = st.selectbox("↕️ Sắp xếp:", sort_options, key="na_lib_sort_mode")

            # Reset filters button
            has_active_filters = (
                bool(search_query.strip()) or 
                sel_author != "Tất cả tác giả" or 
                sel_lang_code != "all" or 
                sel_pov_code != "all" or
                sel_lang_dropdown != "Tất cả ngôn ngữ"
            )
            if has_active_filters:
                if st.button("🧹 Xóa tất cả bộ lọc (Hiện toàn bộ truyện)", key="na_reset_filters_btn"):
                    st.session_state['na_lib_search'] = ''
                    st.session_state['na_filter_author'] = "Tất cả tác giả"
                    st.session_state['na_filter_lang_code'] = 'all'
                    st.session_state['na_filter_pov'] = 'all'
                    st.session_state['na_filter_lang_detail'] = "Tất cả ngôn ngữ"
                    st.rerun()

            # --- FILTERING LOGIC ---
            if cur_lib_tab == 'completed':
                target_list = completed_summaries
            elif cur_lib_tab == 'dropped':
                target_list = dropped_summaries
            else:
                target_list = active_summaries

            filtered = list(target_list)

            # Search text filter
            if search_query.strip():
                q_low = search_query.strip().lower()
                filtered = [p for p in filtered if (
                    q_low in p['title'].lower() or 
                    q_low in p.get('chinese_title', '').lower() or 
                    q_low in p['author'].lower() or 
                    q_low in p['slug'].lower() or 
                    q_low in p['description'].lower()
                )]

            # Author filter
            if sel_author != "Tất cả tác giả":
                target_author_name = sel_author.rsplit(' (', 1)[0].strip()
                filtered = [p for p in filtered if p['author'].strip().lower() == target_author_name.lower()]

            # Language filter (Pills: Trung / Hàn / Tất cả)
            if sel_lang_code == 'chinese':
                filtered = [p for p in filtered if (p.get('source_lang') or '').strip().lower() == 'chinese' or bool(p.get('chinese_title'))]
            elif sel_lang_code == 'korean':
                filtered = [p for p in filtered if (p.get('source_lang') or '').strip().lower() == 'korean' or bool(p.get('korean_title'))]
            elif sel_lang_code == 'other':
                filtered = [p for p in filtered if (p.get('source_lang') or '').strip().lower() not in ['chinese', 'korean'] and not p.get('chinese_title') and not p.get('korean_title')]

            # Detailed language dropdown filter (nếu người dùng chọn cụ thể trong dropdown)
            if sel_lang_dropdown != "Tất cả ngôn ngữ":
                filtered = [p for p in filtered if (p.get('source_lang') or '').strip().lower() == sel_lang_dropdown.lower()]

            # POV filter (Chủ công / Chủ thụ)
            if sel_pov_code != 'all':
                filtered = [p for p in filtered if p.get('pov_tag') == sel_pov_code]

            # Sort projects (mặc định theo Updated Time từ mới nhất đến cũ nhất)
            if sel_sort_mode == "🕰️ Cập nhật cũ nhất (Cũ → Mới)":
                filtered.sort(key=lambda x: (x.get('last_updated_ts', 0.0), x.get('created_at', '')))
            elif sel_sort_mode == "📅 Ngày đăng (Mới → Cũ)":
                filtered.sort(key=lambda x: (x.get('published_date', ''), x.get('last_updated_ts', 0.0)), reverse=True)
            elif sel_sort_mode == "📊 Tiến độ dịch (Cao → Thấp)":
                filtered.sort(key=lambda x: (x.get('progress_pct', 0), x.get('n_translated', 0), x.get('last_updated_ts', 0.0)), reverse=True)
            elif sel_sort_mode == "🔤 Tên truyện (A → Z)":
                filtered.sort(key=lambda x: x.get('title', '').lower())
            else:
                filtered.sort(key=lambda x: (x.get('last_updated_ts', 0.0), x.get('created_at', '')), reverse=True)

            # View switcher
            col_res_cnt, col_view_sw = st.columns([3, 1])
            with col_res_cnt:
                st.caption(f"Hiển thị **{len(filtered)}** / {len(target_list)} dự án tiểu thuyết")
            with col_view_sw:
                view_mode = st.radio("Chế độ xem:", ["🎴 Thẻ Kệ Sách", "📋 Bảng Danh Sách"], horizontal=True, label_visibility="collapsed", key="na_view_mode_sw")

            # --- RENDER PROJECTS ---
            if not filtered:
                if cur_lib_tab == 'completed' and len(completed_summaries) == 0:
                    st.info("📖 Chưa có bộ truyện nào được đánh dấu là Đã Đọc Xong. Bạn có thể nhấn nút '✨ Đọc Xong' trên thẻ truyện khi đã hoàn thành để chuyển vào đây.")
                elif cur_lib_tab == 'dropped' and len(dropped_summaries) == 0:
                    st.success("🎉 Bạn chưa có bộ truyện nào trong Drop List. Khi bạn không còn hứng thú với một bộ nào đó, hãy nhấn nút '📦 Drop' trên thẻ truyện để ẩn khỏi giao diện chính.")
                else:
                    st.info("🔍 Không tìm thấy tiểu thuyết nào khớp với điều kiện lọc. Hãy thử tìm từ khóa khác hoặc xóa bộ lọc.")
            else:
                if view_mode == "📋 Bảng Danh Sách":
                    # Table View
                    table_rows = []
                    for idx, p in enumerate(filtered):
                        is_active = (st.session_state.get('na_project') == p['slug'])
                        if p['is_completed']:
                            p_status = "✅ Đã đọc xong"
                        elif p['is_dropped']:
                            p_status = "📦 Đã Drop"
                        else:
                            p_status = "🟢 Đang theo dõi"

                        row_data = {
                            "STT": idx + 1,
                            "Tên tiểu thuyết": ("👉 " if is_active else "") + p['title'],
                            "Góc nhìn": ("🔵 Chủ công" if p.get('pov_tag') == 'Chủ công' else ("🩷 Chủ thụ" if p.get('pov_tag') == 'Chủ thụ' else "-")),
                            "Tác giả": p['author'],
                            "Trạng thái": p_status,
                        }
                        if cur_lib_tab == 'dropped':
                            row_data["Lý do drop"] = p.get('drop_reason', '') or '-'
                        row_data.update({
                            "Ngôn ngữ": f"{p['source_lang']} → {p['target_lang']}",
                            "Raw gốc": p['n_raw_total'] if p['n_raw_total'] > 0 else "—",
                            "Raw đã cào": p['n_raw_crawled'],
                            "Đã dịch": p['n_translated'],
                            "Tiến độ": f"{p['progress_pct']}%",
                            "Cập nhật": p.get('last_updated', ''),
                            "Nhân vật": p['n_chars'],
                            "Thuật ngữ": p['n_terms']
                        })
                        table_rows.append(row_data)
                    import pandas as _pd
                    st.dataframe(_pd.DataFrame(table_rows), use_container_width=True, hide_index=True)
                    
                    # Quick select / action
                    col_ts1, col_ts_read, col_ts_va, col_ts2, col_ts3 = st.columns([2.6, 1.1, 1.1, 1.2, 1.0])
                    with col_ts1:
                        if cur_lib_tab == 'completed':
                            lbl_tb = "Chọn dự án để đọc lại / khôi phục:"
                        elif cur_lib_tab == 'dropped':
                            lbl_tb = "Chọn dự án để khôi phục:"
                        else:
                            lbl_tb = "Chọn dự án để mở làm việc:"

                        sel_tb_proj = st.selectbox(lbl_tb, [p['slug'] for p in filtered], 
                                                   format_func=lambda s: next((p['title'] for p in filtered if p['slug'] == s), s),
                                                   key="na_tb_quick_sel")
                    with col_ts_read:
                        sel_tb_obj = next((x for x in filtered if x['slug'] == sel_tb_proj), None)
                        can_read_tb = bool(sel_tb_obj and sel_tb_obj.get('n_translated', 0) > 0)
                        if st.button("📖 Đọc Ngay", key="na_btn_read_tb_proj", type="primary" if can_read_tb else "secondary", disabled=not can_read_tb, use_container_width=True):
                            st.session_state['na_project'] = sel_tb_proj
                            st.session_state['na_active_view'] = NA_VIEWS[1]
                            st.session_state['na_reader_focus_mode'] = True
                            st.session_state['na_scroll_to_top'] = True
                            st.rerun()
                    with col_ts_va:
                        if st.button("📖 Đọc Văn Án", key="na_btn_view_va_tb_proj", help="Mở popup đọc toàn bộ văn án giới thiệu của truyện đang chọn", use_container_width=True):
                            sel_p_obj = next((x for x in filtered if x['slug'] == sel_tb_proj), None)
                            if sel_p_obj:
                                na_show_synopsis_dialog(sel_p_obj)
                    with col_ts2:
                        if cur_lib_tab == 'completed':
                            if st.button("🔄 Đọc Lại Dự Án", key="na_btn_restore_done_tb_proj", type="primary", use_container_width=True):
                                na_set_project_completed(sel_tb_proj, False)
                                st.rerun()
                        elif cur_lib_tab == 'dropped':
                            if st.button("🔄 Khôi Phục Dự Án", key="na_btn_restore_tb_proj", type="primary", use_container_width=True):
                                na_set_project_dropped(sel_tb_proj, False)
                                st.rerun()
                        else:
                            if st.button("🚀 Mở Dự Án Này", key="na_btn_open_tb_proj", type="primary", use_container_width=True):
                                st.session_state['na_project'] = sel_tb_proj
                                st.rerun()
                    with col_ts3:
                        if st.button("📚 Gói Lại EPUB", key="na_btn_repack_tb_proj", use_container_width=True, help="Đóng gói lại toàn bộ các chương đã dịch sang file EPUB"):
                            with st.spinner("Đang đóng gói lại EPUB..."):
                                res_ep = na_export_quick_epub_bytes(sel_tb_proj)
                                if res_ep:
                                    st.session_state[f"na_quick_ep_{sel_tb_proj}"] = res_ep
                                    st.toast("🎉 Đã đóng gói lại EPUB thành công!", icon="📚")
                                    st.rerun()
                                else:
                                    st.warning("Dự án chưa có chương dịch để xuất EPUB")

                else:
                    # Grid Shelf View (Warm Editorial Studio 2:3 Magazine Cards)
                    for row_idx in range(0, len(filtered), 3):
                        cols = st.columns(3)
                        for col_idx in range(3):
                            item_idx = row_idx + col_idx
                            if item_idx < len(filtered):
                                p = filtered[item_idx]
                                with cols[col_idx]:
                                    is_active = (st.session_state.get('na_project') == p['slug'])
                                    pov_tag = p.get('pov_tag', '')
                                    if pov_tag == 'Chủ công':
                                        card_border = "#3B82F6"
                                        pov_badge_html = "<span style='position:absolute;bottom:8px;left:8px;z-index:2;background:rgba(37,99,235,0.92);color:#ffffff;padding:2px 8px;border-radius:999px;font-size:0.68rem;font-weight:700;letter-spacing:0.02em;box-shadow:0 2px 6px rgba(0,0,0,0.22);'>Chủ công</span>"
                                    elif pov_tag == 'Chủ thụ':
                                        card_border = "#EC4899"
                                        pov_badge_html = "<span style='position:absolute;bottom:8px;left:8px;z-index:2;background:rgba(219,39,119,0.92);color:#ffffff;padding:2px 8px;border-radius:999px;font-size:0.68rem;font-weight:700;letter-spacing:0.02em;box-shadow:0 2px 6px rgba(0,0,0,0.22);'>Chủ thụ</span>"
                                    else:
                                        card_border = "#0D9488" if is_active else "rgba(45,42,38,0.10)"
                                        pov_badge_html = ""
                                    card_border_style = f"border:2px solid {card_border};" if (pov_tag or is_active) else f"border-color:{card_border};"
                                    if is_active:
                                        card_border_style += "box-shadow:0 0 0 3px rgba(13,148,136,0.25);"
                                    if cur_lib_tab == 'completed':
                                        badge_top = "<span class='wes-book-status-badge' style='color:#0D9488;'>✓ Đã xong</span>"
                                    elif cur_lib_tab == 'dropped':
                                        badge_top = "<span class='wes-book-status-badge' style='color:#6E675F;'>Drop</span>"
                                    else:
                                        badge_top = "<span class='wes-book-status-badge' style='color:#0D9488;'>● Đang mở</span>" if is_active else ""

                                    prog_pct = p['progress_pct']
                                    prog_bar_color = "#0D9488" if prog_pct >= 50 else "#A6701E"

                                    src_l = p['source_lang']
                                    if 'chinese' in src_l.lower():
                                        lang_code = "CN"
                                        lang_cls = "wes-book-lang-badge wes-book-lang-cn"
                                    elif 'korean' in src_l.lower():
                                        lang_code = "KR"
                                        lang_cls = "wes-book-lang-badge"
                                    elif 'japanese' in src_l.lower():
                                        lang_code = "JA"
                                        lang_cls = "wes-book-lang-badge"
                                    elif 'english' in src_l.lower():
                                        lang_code = "EN"
                                        lang_cls = "wes-book-lang-badge"
                                    else:
                                        lang_code = (src_l[:2] or "VN").upper()
                                        lang_cls = "wes-book-lang-badge"

                                    drop_reason_html = ""
                                    if cur_lib_tab == 'dropped':
                                        d_reason = p.get('drop_reason', '').strip()
                                        if d_reason:
                                            drop_reason_html = f"<div style='margin-top:4px;padding:4px 8px;background:#FFF1F2;color:#BE123C;border-radius:6px;font-size:0.74rem;border:1px solid #FECDD3;'>💭 {html_lib.escape(d_reason)}</div>"

                                    c_url = p.get('cover_url') or ''
                                    if 'jjwxc.net' in c_url.lower():
                                        c_url = ''
                                    if not c_url:
                                        p_dir = na_project_dir(p['slug'])
                                        for ext in ['jpg', 'jpeg', 'png', 'webp']:
                                            loc_c = os.path.join(p_dir, f'cover.{ext}')
                                            if os.path.exists(loc_c):
                                                try:
                                                    with open(loc_c, 'rb') as _cf:
                                                        _b64 = base64.b64encode(_cf.read()).decode('ascii')
                                                    _mime = 'image/png' if ext == 'png' else ('image/webp' if ext == 'webp' else 'image/jpeg')
                                                    c_url = f"data:{_mime};base64,{_b64}"
                                                except Exception:
                                                    c_url = ''
                                                break

                                    safe_title = html_lib.escape(p['title'])
                                    safe_author = html_lib.escape(p['author'])
                                    fallback_cover = (
                                        "<div style='position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center;padding:1rem;text-align:center;"
                                        "background:linear-gradient(155deg,#EFECE6 0%,#E3DDD1 100%);'>"
                                        f"<div style='font-family:\"Merriweather\",Georgia,serif;font-weight:700;font-size:0.92rem;color:#2D2A26;line-height:1.4;'>{safe_title}</div>"
                                        f"<div style='margin-top:6px;font-size:0.72rem;color:#6E675F;'>{safe_author}</div>"
                                        "</div>"
                                    )
                                    if c_url:
                                        cover_inner = f"{fallback_cover}<img src='{c_url}' alt='{safe_title}' style='position:relative;z-index:1;' />"
                                    else:
                                        cover_inner = fallback_cover

                                    pub_date = _na_fmt_date_vn(p.get('published_date') or '')
                                    upd_disp = p.get('last_updated') or ''
                                    date_parts = []
                                    if upd_disp:
                                        date_parts.append(f"🕒 {html_lib.escape(upd_disp)}")
                                    if pub_date:
                                        date_parts.append(f"📅 {html_lib.escape(pub_date)}")
                                    pub_date_html = (
                                        f"<div style='font-size:0.71rem;color:#6E675F;margin-top:2px;display:flex;justify-content:space-between;gap:6px;flex-wrap:wrap;'>"
                                        + "".join(f"<span>{dp}</span>" for dp in date_parts)
                                        + "</div>"
                                    ) if date_parts else ""
                                    raw_total_disp = str(p['n_raw_total']) if p['n_raw_total'] > 0 else "—"
                                    card_html = (
                                        f"<div class='wes-book-card' style='{card_border_style}'>"
                                        f"<div class='wes-book-cover-wrap'>{cover_inner}{badge_top}<span class='{lang_cls}'>{lang_code}</span>{pov_badge_html}</div>"
                                        f"<div class='wes-book-prog-track'><div style='width:{prog_pct}%;background:{prog_bar_color};height:100%;border-radius:999px;'></div></div>"
                                        f"<div class='wes-book-title' title='{safe_title}'>{safe_title}</div>"
                                        f"<div class='wes-book-meta'><span>Gốc: <b>{raw_total_disp}</b> · Cào: <b>{p['n_raw_crawled']}</b> · Dịch: <b>{p['n_translated']}</b></span><span style='font-weight:700;color:{prog_bar_color};'>{prog_pct}%</span></div>"
                                        f"<div style='font-size:0.73rem;color:#6E675F;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;'>✍️ {safe_author}</div>"
                                        f"{pub_date_html}"
                                        f"{drop_reason_html}"
                                        f"</div>"
                                    )
                                    st.markdown(card_html, unsafe_allow_html=True)
                                    
                                    # Card Actions
                                    if cur_lib_tab == 'completed':
                                        c_btn1, c_btn_va, c_btn3, c_btn4 = st.columns([1.6, 1.5, 1.5, 0.8])
                                        with c_btn1:
                                            if st.button("🔄 Đọc Lại", key=f"na_reopen_grid_{p['slug']}", type="primary", help="Khôi phục lại vào Thư viện chính đang theo dõi", use_container_width=True):
                                                na_set_project_completed(p['slug'], False)
                                                st.rerun()
                                        with c_btn_va:
                                            if st.button("📖 Văn Án", key=f"na_va_grid_comp_{p['slug']}", help="Xem toàn bộ văn án giới thiệu của truyện", use_container_width=True):
                                                na_show_synopsis_dialog(p)
                                        with c_btn3:
                                            if st.button("🔍 Tác giả", key=f"na_auth_filter_card_{p['slug']}", help=f"Lọc các truyện của tác giả {p['author']}", use_container_width=True):
                                                matching_opt = next((opt for opt in author_options if opt.startswith(p['author'])), None)
                                                if matching_opt:
                                                    st.session_state['na_filter_author'] = matching_opt
                                                    st.rerun()
                                        with c_btn4:
                                            if st.button("🗑️", key=f"na_del_grid_{p['slug']}", help="Xóa vĩnh viễn dự án này khỏi ổ cứng", use_container_width=True):
                                                st.session_state[f'na_del_confirm_{p["slug"]}'] = True
                                        na_render_bookshelf_epub_widget(p, key_suffix="comp")

                                    elif cur_lib_tab == 'dropped':
                                        c_btn1, c_btn_va, c_btn3, c_btn4 = st.columns([1.6, 1.5, 1.5, 0.8])
                                        with c_btn1:
                                            if st.button("🔄 Khôi Phục", key=f"na_rest_grid_{p['slug']}", type="primary", help="Khôi phục lại vào Thư viện chính đang theo dõi", use_container_width=True):
                                                na_set_project_dropped(p['slug'], False)
                                                st.rerun()
                                        with c_btn_va:
                                            if st.button("📖 Văn Án", key=f"na_va_grid_drop_{p['slug']}", help="Xem toàn bộ văn án giới thiệu của truyện", use_container_width=True):
                                                na_show_synopsis_dialog(p)
                                        with c_btn3:
                                            if st.button("🔍 Tác giả", key=f"na_auth_filter_card_{p['slug']}", help=f"Lọc các truyện của tác giả {p['author']}", use_container_width=True):
                                                matching_opt = next((opt for opt in author_options if opt.startswith(p['author'])), None)
                                                if matching_opt:
                                                    st.session_state['na_filter_author'] = matching_opt
                                                    st.rerun()
                                        with c_btn4:
                                            if st.button("🗑️", key=f"na_del_grid_{p['slug']}", help="Xóa vĩnh viễn dự án này khỏi ổ cứng", use_container_width=True):
                                                st.session_state[f'na_del_confirm_{p["slug"]}'] = True
                                        na_render_bookshelf_epub_widget(p, key_suffix="drop")

                                        with st.expander("💭 Ghi chú / Đổi lý do drop", expanded=False):
                                            dr_input = st.text_input("Lý do drop:", value=p.get('drop_reason', ''), key=f"na_dr_in_{p['slug']}")
                                            pre_c1, pre_c2, pre_c3, pre_c4 = st.columns(4)
                                            with pre_c1:
                                                if st.button("Bút lực đuối", key=f"btn_dr_1_{p['slug']}", use_container_width=True):
                                                    na_set_project_dropped(p['slug'], True, "Bút lực đuối")
                                                    st.rerun()
                                            with pre_c2:
                                                if st.button("Nhân vật toxic", key=f"btn_dr_2_{p['slug']}", use_container_width=True):
                                                    na_set_project_dropped(p['slug'], True, "Thiết lập nhân vật toxic")
                                                    st.rerun()
                                            with pre_c3:
                                                if st.button("Buff lố / dở", key=f"btn_dr_3_{p['slug']}", use_container_width=True):
                                                    na_set_project_dropped(p['slug'], True, "Tình tiết buff lố / sạn")
                                                    st.rerun()
                                            with pre_c4:
                                                if st.button("Hết hứng thú", key=f"btn_dr_4_{p['slug']}", use_container_width=True):
                                                    na_set_project_dropped(p['slug'], True, "Hết hứng thú")
                                                    st.rerun()
                                            if st.button("💾 Lưu lý do", key=f"btn_dr_save_{p['slug']}", type="secondary", use_container_width=True):
                                                na_set_project_dropped(p['slug'], True, dr_input)
                                                st.rerun()

                                    else:
                                        # Active Projects: Row 1 (Đọc, Mở, Văn Án) + Row 2 (Tác giả, Đọc Xong, Drop, Xóa) + Row 3 (EPUB full-width)
                                        c_top_read, c_top1, c_top_va = st.columns([1, 1, 1])
                                        with c_top_read:
                                            if p['n_translated'] > 0:
                                                if st.button("📖 Đọc", key=f"na_read_grid_{p['slug']}", type="primary", use_container_width=True):
                                                    st.session_state['na_project'] = p['slug']
                                                    st.session_state['na_active_view'] = NA_VIEWS[1]
                                                    st.session_state['na_reader_focus_mode'] = True
                                                    st.session_state['na_scroll_to_top'] = True
                                                    st.rerun()
                                            else:
                                                st.button("📖 Đọc", key=f"na_read_dis_{p['slug']}", disabled=True, help="Chưa có chương đã dịch để đọc", use_container_width=True)
                                        with c_top1:
                                            if not is_active:
                                                if st.button("✅ Mở", key=f"na_open_grid_{p['slug']}", type="secondary", use_container_width=True):
                                                    st.session_state['na_project'] = p['slug']
                                                    st.rerun()
                                            else:
                                                st.button("🎯 Đang mở", key=f"na_act_lbl_{p['slug']}", disabled=True, use_container_width=True)
                                        with c_top_va:
                                            if st.button("📖 Văn Án", key=f"na_va_grid_act_{p['slug']}", help="Xem toàn bộ văn án giới thiệu của truyện", use_container_width=True):
                                                na_show_synopsis_dialog(p)

                                        c_sub1, c_sub2 = st.columns(2)
                                        with c_sub1:
                                            if st.button("🔍 Tác giả", key=f"na_auth_filter_card_{p['slug']}", help=f"Lọc các truyện của tác giả {p['author']}", use_container_width=True):
                                                matching_opt = next((opt for opt in author_options if opt.startswith(p['author'])), None)
                                                if matching_opt:
                                                    st.session_state['na_filter_author'] = matching_opt
                                                    st.rerun()
                                        with c_sub2:
                                            if st.button("✨ Xong", key=f"na_done_btn_{p['slug']}", help="Đánh dấu đã đọc xong (chuyển ngay vào Đã Đọc Xong, giữ nguyên file src)", use_container_width=True):
                                                na_set_project_completed(p['slug'], True)
                                                if st.session_state.get('na_project') == p['slug']:
                                                    del st.session_state['na_project']
                                                st.rerun()
                                        c_sub3, c_sub4 = st.columns(2)
                                        with c_sub3:
                                            if st.button("📦 Drop", key=f"na_drop_btn_{p['slug']}", help="Chuyển ngay vào Drop List (ẩn khỏi giao diện chính, giữ nguyên file src)", use_container_width=True):
                                                na_set_project_dropped(p['slug'], True)
                                                if st.session_state.get('na_project') == p['slug']:
                                                    del st.session_state['na_project']
                                                st.rerun()
                                        with c_sub4:
                                            if st.button("🗑️ Xóa", key=f"na_del_grid_{p['slug']}", help="Xóa dự án này khỏi ổ cứng", use_container_width=True):
                                                st.session_state[f'na_del_confirm_{p["slug"]}'] = True
                                        na_render_bookshelf_epub_widget(p, key_suffix="act")

                                    if st.session_state.get(f'na_del_confirm_{p["slug"]}'):
                                        st.warning(f"Xóa vĩnh viễn dự án **{p['title']}**? Thao tác này không thể hoàn tác!")
                                        cd1, cd2 = st.columns(2)
                                        with cd1:
                                            if st.button("✅ Xóa", key=f"na_del_ok_grid_{p['slug']}", type="primary", use_container_width=True):
                                                import shutil as _shutil
                                                _shutil.rmtree(na_project_dir(p['slug']), ignore_errors=True)
                                                if st.session_state.get('na_project') == p['slug']:
                                                    del st.session_state['na_project']
                                                del st.session_state[f'na_del_confirm_{p["slug"]}']
                                                st.rerun()
                                        with cd2:
                                            if st.button("❌ Hủy", key=f"na_del_canc_grid_{p['slug']}", use_container_width=True):
                                                del st.session_state[f'na_del_confirm_{p["slug"]}']
                                                st.rerun()

            # Show active project banner & edit form
            if st.session_state.get('na_project') in all_projects:
                ap = st.session_state['na_project']
                apcfg = na_load_config(ap)
                st.success(f"🎯 Project đang chọn: **{apcfg.get('title', ap)}** ({apcfg.get('source_lang')} → {apcfg.get('target_lang')})")
                raw_links_map = apcfg.get('raw_links', {})
                if raw_links_map and isinstance(raw_links_map, dict):
                    _labels = {
                        "czbooks_overview": "📖 CZBooks (Mục lục)",
                        "czbooks_first_chapter": "📄 CZBooks (Chương 1)",
                        "jjwxc": "🏛️ Tấn Giang (JJWXC)",
                        "novelupdates": "🌐 NovelUpdates",
                    }
                    link_parts = []
                    for k, v in raw_links_map.items():
                        if v and isinstance(v, str):
                            lbl = _labels.get(k, k.replace('_', ' ').title())
                            link_parts.append(f"[{lbl}]({v})")
                    if link_parts:
                        st.markdown(f"🔗 **Liên kết nguồn:** {' &nbsp;•&nbsp; '.join(link_parts)}")

                with st.expander(f"⚙️ Chỉnh Sửa Thông Tin & Văn Án Project: {apcfg.get('title', ap)}", expanded=False):
                    with st.form(f"na_edit_cfg_form_{ap}"):
                        edit_title = st.text_input("Tên tiểu thuyết:", value=apcfg.get('title', ap))
                        edit_author = st.text_input("Tác giả / Nguồn:", value=apcfg.get('author', 'Web Novel / Rin Translation'))
                        edit_desc = st.text_area("Văn án / Tóm tắt truyện (Description):", value=apcfg.get('description', ''), height=140,
                                                 help="Phần văn án này sẽ được tự động xuất thành chương 'Văn Án' ở đầu sách khi xuất file EPUB.")
                        col_e1, col_e2 = st.columns(2)
                        with col_e1:
                            _langs_s = ["Chinese", "Korean", "Japanese", "English", "Other"]
                            src_idx = _langs_s.index(apcfg.get('source_lang')) if apcfg.get('source_lang') in _langs_s else 0
                            edit_src = st.selectbox("Ngôn ngữ gốc:", _langs_s, index=src_idx)
                        with col_e2:
                            _langs_t = ["Vietnamese", "English"]
                            tgt_idx = _langs_t.index(apcfg.get('target_lang')) if apcfg.get('target_lang') in _langs_t else 0
                            edit_tgt = st.selectbox("Ngôn ngữ dịch:", _langs_t, index=tgt_idx)
                        edit_total_chapters = st.number_input(
                            "Tổng chương raw gốc (total_chapters — để 0 nếu chưa rõ):",
                            min_value=0,
                            step=1,
                            value=int(apcfg.get('total_chapters') or 0)
                        )
                        edit_style = st.text_area("Style Guide:", value=apcfg.get('style_guide', ''), height=80)
                        edit_raw_links_str = st.text_area(
                            "Liên kết nguồn / Raw (JSON dạng key: url):",
                            value=json.dumps(apcfg.get('raw_links', {}), ensure_ascii=False, indent=2) if apcfg.get('raw_links') else "",
                            height=90,
                            help="Lưu các link raw hoặc bản quyền của truyện để tiện mở nhanh."
                        )
                        
                        col_cfg_st1, col_cfg_st2 = st.columns(2)
                        with col_cfg_st1:
                            edit_completed = st.checkbox("✅ Đã Đọc Xong (Ẩn khỏi giao diện chính)", value=bool(apcfg.get('is_completed', False)), help="Nếu tích chọn, dự án sẽ được chuyển vào danh sách Đã Đọc Xong.")
                        with col_cfg_st2:
                            edit_dropped = st.checkbox("📦 Drop List (Ngừng theo dõi)", value=bool(apcfg.get('is_dropped', False)), help="Nếu tích chọn, dự án sẽ được chuyển vào Drop List.")

                        edit_drop_reason = st.text_input("💭 Lý do drop (nếu có):", value=apcfg.get('drop_reason', ''), help="Ghi chú lý do drop bộ truyện này.")

                        btn_save_cfg = st.form_submit_button("💾 Lưu Cập Nhật Thông Tin Project", type="primary", use_container_width=True)
                        if btn_save_cfg:
                            apcfg['title'] = edit_title.strip() or ap
                            apcfg['author'] = edit_author.strip() or "Web Novel / Rin Translation"
                            apcfg['description'] = edit_desc.strip()
                            apcfg['source_lang'] = edit_src
                            apcfg['target_lang'] = edit_tgt
                            if int(edit_total_chapters) > 0:
                                apcfg['total_chapters'] = int(edit_total_chapters)
                            else:
                                apcfg.pop('total_chapters', None)
                            apcfg['style_guide'] = edit_style.strip()
                            apcfg['is_completed'] = edit_completed
                            apcfg['is_dropped'] = edit_dropped
                            apcfg['drop_reason'] = edit_drop_reason.strip()
                            if edit_completed:
                                apcfg['is_dropped'] = False
                            elif edit_dropped:
                                apcfg['is_completed'] = False
                            if edit_raw_links_str.strip():
                                try:
                                    apcfg['raw_links'] = json.loads(edit_raw_links_str.strip())
                                except Exception:
                                    pass
                            na_save_config(ap, apcfg)
                            if (edit_completed or edit_dropped) and st.session_state.get('na_project') == ap:
                                del st.session_state['na_project']
                            st.success("✅ Đã cập nhật thông tin và văn án thành công!")
                            st.rerun()

        # ===================== SUB-TAB: ĐỌC TRUYỆN (FOCUS READER & 1:1 DIFF) =====================
        if active_view == NA_VIEWS[1]:
            _all_projs_inc = na_list_projects(include_dropped=True, include_completed=True)
            _cur_r_proj = st.session_state.get("na_project")
            if _cur_r_proj not in _all_projs_inc:
                if _all_projs_inc:
                    _sel_r = st.selectbox(
                        "Chọn tiểu thuyết để đọc:",
                        _all_projs_inc,
                        format_func=lambda s: na_load_config(s).get("title", s),
                        key="na_reader_pick_proj",
                    )
                    if st.button("📖 Mở Chế Độ Đọc", key="na_reader_open_picked", type="primary"):
                        st.session_state["na_project"] = _sel_r
                        st.session_state["na_reader_focus_mode"] = True
                        st.session_state["na_scroll_to_top"] = True
                        st.rerun()
                else:
                    st.warning("⚠️ Chưa có dự án tiểu thuyết nào. Hãy tạo hoặc chọn project ở tab **📁 Projects** trước.")
            else:
                try:
                    from novel_reader_helper import render_novel_reader_view
                except ImportError:
                    from scripts.novel_reader_helper import render_novel_reader_view
                _r_cfg = na_load_config(_cur_r_proj)
                _r_mem = na_load_memory(_cur_r_proj)
                render_novel_reader_view(_cur_r_proj, _r_cfg, _r_mem)

        # ── Guard: require project selected for other tabs ──
        def _na_require_project():
            p = st.session_state.get('na_project')
            if p not in na_list_projects():
                st.warning("⚠️ Chọn hoặc tạo project ở tab **📁 Projects** trước.")
                return None
            return p

        # ===================== SUB-TAB 1: IMPORT CHAPTER =====================
        if active_view == NA_VIEWS[2]:
            st.markdown("### 📥 Import Chapter (Nhập / Crawl Truyện)")
            na_proj = _na_require_project()
            if na_proj:
                na_cfg = na_load_config(na_proj)
                existing_chs = na_list_chapters(na_proj)
                next_ch_num = len(existing_chs) + 1
                default_ch_id = f"ch_{next_ch_num:03d}"

                raw_links_curr = na_cfg.get('raw_links', {})
                if raw_links_curr and isinstance(raw_links_curr, dict):
                    _labels = {
                        "czbooks_overview": "📖 CZBooks (Mục lục)",
                        "czbooks_first_chapter": "📄 CZBooks (Chương 1)",
                        "jjwxc": "🏛️ Tấn Giang (JJWXC)",
                        "novelupdates": "🌐 NovelUpdates",
                    }
                    quick_links = [f"[{_labels.get(k, k.replace('_', ' ').title())}]({v})" for k, v in raw_links_curr.items() if v and isinstance(v, str)]
                    if quick_links:
                        st.markdown(f"""
                        <div style='background:rgba(13,148,136,0.08);border:1px solid #0D9488;border-radius:8px;padding:0.5rem 0.9rem;margin-bottom:0.8rem;font-size:0.9rem'>
                          🔗 <b>Liên kết raw của project:</b> {' &nbsp;•&nbsp; '.join(quick_links)}
                        </div>
                        """, unsafe_allow_html=True)

                import_src = st.radio("Nguồn văn bản:",
                                      ["🌐 Crawl từ Web URL", "📋 Paste văn bản", "📄 Upload file (.txt / .md)"],
                                      horizontal=True, key="na_imp_src")

                raw_text = ""
                crawled_title = ""

                if import_src == "🌐 Crawl từ Web URL":
                    na_presets = {}
                    if raw_links_curr.get('czbooks_first_chapter'):
                        na_presets["📌 Link Chương 1 (Project)"] = raw_links_curr['czbooks_first_chapter']
                    if raw_links_curr.get('czbooks_overview'):
                        na_presets["📌 Link Mục Lục (Project)"] = raw_links_curr['czbooks_overview']
                    for _rk, _rv in raw_links_curr.items():
                        if _rv and isinstance(_rv, str) and _rk not in ('czbooks_first_chapter', 'czbooks_overview'):
                            na_presets[f"📌 Link {_rk.replace('_', ' ').title()}"] = _rv

                    na_presets.update({
                        "CZBooks": "https://czbooks.net/n/sk4ei1pgock",
                        "Novelib": "https://novelib.com/story/the-green-tea-bottom-differentiated-into-a-top-tier-alpha/",
                        "Cherry Mist": "https://cherrymist.cafe/story/the-unruly-hero-became-younger/",
                        "ZenithTL": "https://zenithtls.com/series/69c05aa00db09eb6934e5625",
                        "Hyacinth Bloom": "https://hyacinthbloom.com/series/earth-heros-retirement-project/",
                        "Mistmint Haven": "https://www.mistminthaven.com/novels/rolling-in-bed-with-the-male-lead",
                        "PIE NOVELS": "https://pienovels.com/novels/ill-raise-the-villain-who-killed-me/",
                        "BL Reads": "https://blreads.tech/story/the-demon-king-has-face-blindness-book/",
                        "KnoxT": "https://knoxt.space/after-marking-the-protagonist-a/",
                        "URL tùy chỉnh": "",
                    })

                    na_crawl_site = st.selectbox(
                        "Website nguồn:",
                        list(na_presets.keys()),
                        key="na_crawl_site"
                    )
                    na_crawl_url = st.text_input(
                        "URL truyện / chương truyện:",
                        value=na_presets[na_crawl_site],
                        key=f"na_url_{na_crawl_site}"
                    )

                    col_na1, col_na2, col_na3 = st.columns([2, 3, 2])
                    with col_na1:
                        btn_na_single = st.button("🔍 Crawl 1 Chương", key="na_crawl_single_btn", use_container_width=True)
                    with col_na2:
                        btn_na_series = st.button("📋 Lấy Danh Sách Series", key="na_crawl_series_btn", use_container_width=True)
                    with col_na3:
                        btn_na_refresh = st.button("🔄 Tải lại (Mới)", key="na_crawl_refresh_btn", use_container_width=True, help="Tải trực tiếp từ web bỏ qua bộ nhớ đệm")

                    if btn_na_single and na_crawl_url:
                        with st.spinner("Đang crawl chương…"):
                            try:
                                res = crawl_chapter(na_crawl_url)
                                st.session_state['na_crawled_text'] = res['full_text']
                                st.session_state['na_crawled_title'] = res['title']
                                st.success(f"✅ Crawl 1 chương thành công! **{res['title']}** – {res['word_count']:,} từ ({len(res['paragraphs'])} đoạn)")
                            except Exception as _ex:
                                st.error(f"❌ Lỗi crawl: {_ex}")

                    if (btn_na_series or btn_na_refresh) and na_crawl_url:
                        force_ref = bool(btn_na_refresh)
                        spin_msg = "Đang tải danh sách series từ web..." if force_ref else "Đang đọc danh sách series (Cache/Web)…"
                        with st.spinner(spin_msg):
                            try:
                                s_data = fetch_series_chapters(na_crawl_url, force_refresh=force_ref)
                                st.session_state['na_series_data'] = s_data
                                cache_tag = " (Web trực tiếp)" if force_ref else " (Bộ nhớ đệm / Disk Cache)"
                                st.success(f"✅ Tìm thấy **{len(s_data['chapters'])}** chương trong series **{s_data['series_title']}**{cache_tag}!")
                            except Exception as _ex:
                                st.error(f"❌ Lỗi tải series: {_ex}")

                    if 'na_crawled_text' in st.session_state:
                        raw_text = st.session_state['na_crawled_text']
                        crawled_title = st.session_state.get('na_crawled_title', '')

                    # Batch import series UI
                    if 'na_series_data' in st.session_state:
                        s_data = st.session_state['na_series_data']
                        st.divider()
                        st.markdown(f"#### 📖 Series: **{s_data['series_title']}** ({len(s_data['chapters'])} chương)")
                        ch_opts = [f"[Ch {c['chapter_number']}] {c['title']}" for c in s_data['chapters']]
                        ch_map = {f"[Ch {c['chapter_number']}] {c['title']}": c for c in s_data['chapters']}

                        b_c1, b_c2, b_c3 = st.columns(3)
                        with b_c1:
                            if st.button("Chọn 5 chương đầu", key="na_sel_top5"):
                                st.session_state['na_sel_batch_widget'] = ch_opts[:5]
                        with b_c2:
                            if st.button("Chọn 10 chương đầu", key="na_sel_top10"):
                                st.session_state['na_sel_batch_widget'] = ch_opts[:10]
                        with b_c3:
                            if st.button("Chọn tất cả chương", key="na_sel_all"):
                                st.session_state['na_sel_batch_widget'] = ch_opts

                        selected_batch_keys = st.multiselect(
                            "Chọn các chương muốn import hàng loạt vào Project:",
                            ch_opts,
                            default=ch_opts[:5] if ch_opts else [],
                            key="na_sel_batch_widget"
                        )

                        if st.button("📥 Import Hàng Loạt Các Chương Đã Chọn Về Project", key="na_batch_import_btn", type="primary", use_container_width=True):
                            if not selected_batch_keys:
                                st.warning("⚠️ Vui lòng chọn ít nhất 1 chương!")
                            else:
                                prog_bar = st.progress(0)
                                status_txt = st.empty()
                                success_cnt = 0
                                chunk_sz = na_cfg.get('chunk_size', 20)

                                for idx, k in enumerate(selected_batch_keys):
                                    ch_info = ch_map[k]
                                    status_txt.text(f"Đang crawl [{idx+1}/{len(selected_batch_keys)}]: {ch_info['title']}…")
                                    try:
                                        c_res = crawl_chapter(ch_info['url'])
                                        ch_num_val = ch_info['chapter_number']
                                        if isinstance(ch_num_val, float):
                                            base_n = int(ch_num_val)
                                            frac_n = str(ch_num_val).split(".")[1]
                                            auto_ch_id = f"ch_{base_n:03d}_{frac_n}"
                                        else:
                                            try:
                                                auto_ch_id = f"ch_{int(ch_num_val):03d}"
                                            except (ValueError, TypeError):
                                                auto_ch_id = f"ch_{str(ch_num_val).replace('.', '_')}"
                                        auto_title = f"Chương {ch_num_val}: {c_res['title']}" if "Ch " not in c_res['title'] and "Chương " not in c_res['title'] else c_res['title']
                                        na_save_chapter(na_proj, auto_ch_id, auto_title, c_res['full_text'], chunk_sz)
                                        success_cnt += 1
                                    except Exception as _ex:
                                        st.error(f"❌ Lỗi import {ch_info['title']}: {_ex}")
                                    prog_bar.progress((idx + 1) / len(selected_batch_keys))

                                status_txt.empty()
                                prog_bar.empty()
                                if success_cnt:
                                    log_action("Novel Agent", f"Batch import {success_cnt} chapters to project {na_proj}")
                                    st.success(f"🎉 Đã import thành công **{success_cnt}** chương vào project **{na_cfg.get('title', na_proj)}**!")
                                    st.rerun()

                elif import_src == "📋 Paste văn bản":
                    raw_text = st.text_area("Dán nội dung chương:", height=300,
                                            key="na_imp_paste",
                                            placeholder="Paste văn bản gốc vào đây...")
                else:
                    upl = st.file_uploader("Chọn file", type=["txt", "md"],
                                           key="na_imp_file")
                    if upl:
                        import re as _re
                        raw_text = upl.read().decode('utf-8', errors='replace')
                        raw_text = _re.sub(r'^---[\s\S]*?---\s*', '', raw_text, count=1).strip()
                        st.success(f"✅ Đọc được {len(raw_text)} ký tự từ `{upl.name}`")

                # Single Chapter Import Form (For Crawled Single, Pasted, or Uploaded)
                if raw_text:
                    st.divider()
                    col_imp1, col_imp2 = st.columns([1, 2])
                    with col_imp1:
                        ch_id_input = st.text_input("Chapter ID", value=default_ch_id,
                                                    help="VD: ch_001, ch_012, prologue")
                        ch_id_input = ch_id_input.strip().replace(' ', '_')
                    with col_imp2:
                        ch_title_input = st.text_input("Tiêu đề chương",
                                                       value=crawled_title or f"Chương {next_ch_num}",
                                                       placeholder="VD: Chương 1 — Khởi Đầu")

                    paras = [p.strip() for p in raw_text.split('\n') if p.strip()]
                    chunk_sz = na_cfg.get('chunk_size', 20)
                    n_chunks = (len(paras) + chunk_sz - 1) // chunk_sz
                    st.info(f"📊 {len(paras)} đoạn văn → {n_chunks} chunks (chunk_size={chunk_sz})")

                    if st.button("💾 Lưu Chapter & Tạo Chunks", type="primary", key="na_imp_save", use_container_width=True):
                        if not ch_id_input:
                            st.error("❌ Chapter ID không được để trống!")
                        else:
                            title_str = ch_title_input.strip() or f"{na_cfg.get('title', na_proj)} — {ch_id_input}"
                            na_save_chapter(na_proj, ch_id_input, title_str, raw_text, chunk_sz)
                            log_action("Novel Agent", f"Import chapter: {ch_id_input} | {len(paras)} đoạn | {n_chunks} chunks")
                            st.success(f"✅ Đã lưu **{ch_id_input}** — {len(paras)} đoạn / {n_chunks} chunks")
                            st.session_state.pop('na_crawled_text', None)
                            st.session_state.pop('na_crawled_title', None)
                            st.rerun()

                # Show existing chapters
                if existing_chs:
                    st.divider()
                    st.markdown("**Chapters đã import:**")
                    for ch in existing_chs:
                        meta = na_load_json(os.path.join(na_chapter_dir(na_proj, ch), 'meta.json'), {})
                        has_analysis = os.path.exists(os.path.join(na_chapter_dir(na_proj, ch), 'analysis.json'))
                        has_trans = os.path.exists(os.path.join(na_chapter_dir(na_proj, ch), 'translation.md'))
                        badges = (" ✅ Phân tích" if has_analysis else "") + (" 🌐 Dịch xong" if has_trans else "")
                        st.markdown(f"- **{ch}** — {meta.get('title', ch)} | {meta.get('n_paragraphs',0)} đoạn | {meta.get('n_chunks',0)} chunks{badges}")

        # ===================== SUB-TAB 2: ANALYZE =====================
        if active_view == NA_VIEWS[3]:
            st.markdown("### 🔬 Context Analyzer")
            st.caption("AI đọc toàn bộ chương để phát hiện nhân vật mới, thuật ngữ, xưng hô, tham chiếu mơ hồ — TRƯỚC khi dịch.")
            na_proj = _na_require_project()
            if na_proj:
                na_cfg = na_load_config(na_proj)
                chapters_av = na_list_chapters(na_proj)
                if not chapters_av:
                    st.info("Chưa có chapter nào. Import chapter trước ở tab **📥 Import Chapter**.")
                else:
                    sel_ch_a = st.selectbox("Chọn chapter:", chapters_av, key="na_ana_ch")
                    ch_dir_a = na_chapter_dir(na_proj, sel_ch_a)
                    source_path_a = os.path.join(ch_dir_a, 'source.md')
                    analysis_path_a = os.path.join(ch_dir_a, 'analysis.json')

                    if not os.path.exists(source_path_a):
                        st.error("❌ Không tìm thấy source.md. Hãy import lại chapter này.")
                    else:
                        # Load source (strip frontmatter)
                        with open(source_path_a, 'r', encoding='utf-8') as _f:
                            src_full = _f.read()
                        import re as _re
                        src_body = _re.sub(r'^---[\s\S]*?---\s*', '', src_full, count=1).strip()

                        existing_analysis = na_load_json(analysis_path_a, None)
                        run_reanalyze = False
                        if existing_analysis:
                            c_stat1, c_stat2, c_stat3 = st.columns([3, 1, 1])
                            with c_stat1:
                                st.success("✅ Đã có kết quả phân tích. Có thể chạy lại để cập nhật.")
                            with c_stat2:
                                if st.button("🔄 Làm Mới (F5)", key="na_ana_refresh_btn", use_container_width=True, help="Làm mới lại dữ liệu trên trang mà không cần bấm F5"):
                                    st.rerun()
                            with c_stat3:
                                run_reanalyze = st.button("⚡ Phân Tích Lại", type="primary", key="na_ana_reanalyze_btn", use_container_width=True, help="Chạy AI phân tích lại chương này để cập nhật tên nhân vật và xưng hô")

                        threshold = na_cfg.get('confidence_threshold', 0.8)
                        st.info(f"Ngưỡng tự động dịch: **{int(threshold*100)}%** — AI sẽ đặt câu hỏi khi confidence < {int(threshold*100)}%")

                        pending_analysis = [
                            ch for ch in chapters_av
                            if not os.path.exists(os.path.join(na_chapter_dir(na_proj, ch), 'analysis.json'))
                        ]

                        if pending_analysis:
                            col_an_lim1, col_an_lim2 = st.columns([3, 1])
                            with col_an_lim1:
                                ana_limit = st.number_input(
                                    "Số chương phân tích mỗi đợt (Batch Chunk Size):",
                                    min_value=1,
                                    max_value=len(pending_analysis),
                                    value=min(10, len(pending_analysis)),
                                    step=1,
                                    key="na_ana_limit_input",
                                    help="Chia nhỏ số chương phân tích trong đợt này"
                                )
                            with col_an_lim2:
                                st.caption(f"Tổng chưa phân tích:\n**{len(pending_analysis)}** chương")
                            analysis_to_run = pending_analysis[:ana_limit]
                        else:
                            analysis_to_run = []

                        col_an1, col_an2 = st.columns([1, 1])
                        with col_an1:
                            single_ana_label = "🔄 Phân Tích Lại Chapter Này" if existing_analysis else "🔬 Phân Tích Chapter Này"
                            run_single_ana = st.button(single_ana_label, type="primary", key="na_run_analysis", use_container_width=True)
                        with col_an2:
                            run_batch_ana = st.button(
                                f"⚡ Batch Analyze: {len(analysis_to_run)}/{len(pending_analysis)} chương",
                                key="na_run_batch_analysis",
                                use_container_width=True,
                                disabled=len(analysis_to_run) == 0,
                                help="Phân tích tự động đợt này"
                            )

                        sys_ana = (
                            f"You are an expert literary analyst and translation consultant for {na_cfg.get('source_lang','English')} to {na_cfg.get('target_lang','Vietnamese')} novel translation.\n"
                            "Your ONLY task is to ANALYZE context, characters, terminology, and forms of address (xưng hô) — DO NOT translate the story text.\n"
                            "MANDATORY GUIDELINES:\n"
                            "1. NEW CHARACTERS (Nhân vật mới) & ĐẠI TỪ NGÔI 3 (3rd-Person Pronoun in Narrative):\n"
                            "   - Detect all newly appearing characters. For Chinese-origin / Pinyin / foreign names, provide Sino-Vietnamese (Hán-Việt) translation in hanviet_name.\n"
                            "   - CRITICAL QUESTION 1 (Tên dịch / Hán-Việt): For EVERY new character, you MUST generate an item in 'ambiguous' with category='name', confidence=0.3. Set question='Xác nhận tên dịch / âm Hán-Việt cho nhân vật [Name]?' and provide 2-4 distinct options in 'options'. NEVER self-decide without asking.\n"
                            "   - CRITICAL QUESTION 2 (Đại từ ngôi 3 trong văn kể): For EVERY new character, you MUST ALSO generate a separate item in 'ambiguous' with category='pronoun', confidence=0.3 to fix their third-person pronoun in narrative (đại từ ngôi 3 trong lời kể). Set original='[Name] (ngôi thứ 3)' and question='Đại từ ngôi 3 trong văn trần thuật cho nhân vật [Name] (hắn, y, anh, cậu, gã, nàng, cô...)?'. Provide 4-6 appropriate pronoun options based on gender/role (e.g. Male: ['hắn', 'y', 'anh', 'cậu', 'gã', 'chàng']; Female: ['cô', 'nàng', 'y', 'ả', 'chị', 'bà ta']).\n"
                            "2. DIALOGUE FORMS OF ADDRESS (BẮT BUỘC HỎI ĐẦY ĐỦ CẢ 2 CHIỀU XƯNG HÔ ĐỐI THOẠI A ↔ B):\n"
                            "   - Xưng hô đối thoại tiếng Việt mang tính đối xứng 2 chiều chặt chẽ: A gọi B là gì (A xưng gì) VÀ B gọi ngược lại A là gì (B xưng gì).\n"
                            "   - TUYỆT ĐỐI KHÔNG ĐƯỢC CHỈ HỎI 1 CHIỀU (A -> B). Với BẤT KỲ cặp nhân vật nào có tương tác, trò chuyện, bạn BẮT BUỘC PHẢI TẠO ĐỦ 2 CÂU HỎI ĐỘC LẬP trong 'ambiguous' (category='relationship', confidence=0.3):\n"
                            "     * CÂU HỎI 1 (Chiều A -> B):\n"
                            "       - original: \"[Tên A] → [Tên B]\"\n"
                            "       - suggested: \"[Tên A] xưng Tôi - gọi [Tên B] là Anh\"\n"
                            "       - question: \"Chiều 1: [Tên A] xưng hô thế nào với [Tên B] (A tự xưng là gì và gọi B là gì khi nói chuyện)?\"\n"
                            "       - options: 3-5 lựa chọn rõ ràng chỉ rõ ngôi xưng và gọi (ví dụ: [\"xưng Tôi - gọi Anh\", \"xưng Tôi - gọi Cậu\", \"xưng Em - gọi Anh\", \"xưng Ta - gọi Ngươi\", \"xưng Tôi - gọi Chi tổng\"])\n"
                            "     * CÂU HỎI 2 (Chiều B -> A - CHIỀU NGƯỢC LẠI):\n"
                            "       - original: \"[Tên B] → [Tên A]\"\n"
                            "       - suggested: \"[Tên B] xưng Tôi - gọi [Tên A] là Cậu\"\n"
                            "       - question: \"Chiều 2: [Tên B] xưng hô thế nào với [Tên A] (B tự xưng là gì và gọi A là gì khi nói chuyện ngược lại)?\"\n"
                            "       - options: 3-5 lựa chọn rõ ràng tương ứng (ví dụ: [\"xưng Tôi - gọi Cậu\", \"xưng Anh - gọi Em\", \"xưng Tôi - gọi Ji thiếu\", \"xưng Ta - gọi Ngươi\"])\n"
                            "   - NGAY CẢ KHI trong chương này mới chỉ có một nhân vật lên tiếng trước (ví dụ chỉ A nói, B chưa kịp đáp lời), bạn VẪN PHẢI TẠO CẢ 2 CÂU HỎI (cả chiều A -> B và B -> A) để người dịch thiết lập sẵn hệ quy chiếu xưng hô 2 chiều cho cả tác phẩm.\n"
                            "   - NEVER assign confidence >= 0.8 to new character names, 3rd-person pronouns, or forms of address. Always force them to low confidence (0.3) so the user can review and approve in Clarification Center.\n"
                            "   - QUY TẮC CHỐNG TRÙNG LẶP: TUYỆT ĐỐI KHÔNG tạo câu hỏi tên, đại từ ngôi 3, hoặc xưng hô cho bất kỳ nhân vật nào ĐÃ CÓ trong danh sách KNOWN CHARACTERS hoặc KNOWN RELATIONSHIPS & ADDRESS. Chỉ hỏi về nhân vật MỚI chưa từng xuất hiện.\n"
                            "3. NEW LOCATIONS & TERMS (Địa danh & Thuật ngữ):\n"
                            "   - Extract locations, skills, factions, items. Provide suggested Vietnamese translation and Sino-Vietnamese (Hán-Việt) if applicable. If uncertain, add to 'ambiguous'. Do not include terms already in KNOWN GLOSSARY.\n"
                            "4. CHAPTER SUMMARY:\n"
                            "   - Provide a concise summary of key plot points in chapter_summary.\n"
                            "Output ONLY valid JSON in this exact schema:\n"
                            "{\"chapter_summary\": \"...\", \"new_characters\": [{\"name\": \"\", \"hanviet_name\": \"\", \"gender\": \"\", \"role\": \"\", \"description\": \"\"}], "
                            "\"new_locations\": [{\"name\": \"\", \"hanviet\": \"\", \"description\": \"\"}], "
                            "\"new_terms\": [{\"original\": \"\", \"suggested\": \"\", \"hanviet\": \"\", \"category\": \"skill|location|item|faction|other\", \"confidence\": 0.0}], "
                            "\"ambiguous\": [{\"id\": \"amb_001\", \"original\": \"\", \"suggested\": \"\", \"confidence\": 0.3, "
                            "\"question\": \"\", \"options\": [], \"category\": \"honorific|pronoun|name|term|relationship\"}]}"
                        )

                        if run_batch_ana and analysis_to_run:
                            log_action("Novel Agent", f"Batch analysis: {len(analysis_to_run)} chapters")
                            ana_status = st.status(f"⚡ Batch phân tích {len(analysis_to_run)}/{len(pending_analysis)} chương...", expanded=True)
                            ana_bar = st.progress(0)
                            for b_idx, b_ch in enumerate(analysis_to_run):
                                ana_status.write(f"📖 [{b_idx+1}/{len(analysis_to_run)}] Đang phân tích `{b_ch}`...")
                                b_ch_dir = na_chapter_dir(na_proj, b_ch)
                                b_chunks_dir = os.path.join(b_ch_dir, 'chunks')
                                b_chunk_files = sorted([f for f in os.listdir(b_chunks_dir) if f.endswith('.md') and '_trans' not in f]) if os.path.exists(b_chunks_dir) else []
                                b_src_text = ""
                                for cf in b_chunk_files:
                                    with open(os.path.join(b_chunks_dir, cf), 'r', encoding='utf-8') as _f:
                                        _raw = _f.read()
                                    import re as _re
                                    b_src_text += _re.sub(r'^---[\s\S]*?---\s*', '', _raw, count=1).strip() + "\n\n"
                                
                                b_mem = na_load_memory(na_proj)
                                b_ex_c = na_format_known_characters_for_analysis(b_mem)
                                b_ex_t = [g.get('original','') for g in b_mem.get('glossary', [])]
                                b_ex_r = [f"{r.get('pair','')}: {r.get('address','')}" for r in b_mem.get('relationships', []) if r.get('pair') and r.get('address')]
                                b_style = na_cfg.get('style_guide', '')
                                b_prompt_ana = (
                                    f"=== STYLE GUIDE ===\n{b_style or 'None'}\n\n"
                                    f"=== KNOWN CHARACTERS (Đã có trong hệ thống - TUYỆT ĐỐI KHÔNG hỏi lại tên/đại từ ngôi 3 của các nhân vật này) ===\n{'; '.join(b_ex_c) or 'None'}\n\n"
                                    f"=== KNOWN RELATIONSHIPS & ADDRESS (Xưng hô 2 chiều đã biết) ===\n{', '.join(b_ex_r) or 'None'}\n\n"
                                    f"=== KNOWN GLOSSARY ===\n{', '.join(b_ex_t) or 'None'}\n\n"
                                    f"=== CHAPTER TEXT ===\n{b_src_text[:12000]}"
                                )
                                # b_raw_ana = generate_with_retry("gemini-2.5-flash", b_prompt_ana, sys_ana, ana_status, retries=8, temp=0.2)
                                b_raw_ana = generate_with_retry("gemini-3.5-flash-lite", b_prompt_ana, sys_ana, ana_status, retries=8, temp=0.2)
                                b_ana_path = os.path.join(b_ch_dir, 'analysis.json')
                                if b_raw_ana:
                                    try:
                                        res_data = na_safe_parse_json(b_raw_ana)
                                        res_data['chapter_id'] = b_ch
                                        res_data['analyzed_at'] = now_gmt7().isoformat()
                                        na_save_json(b_ana_path, res_data)
                                    except Exception as _b_ex:
                                        ana_status.write(f"⚠️ Lỗi parse JSON `{b_ch}`: {_b_ex}")
                                ana_bar.progress((b_idx + 1) / len(analysis_to_run))
                            ana_status.update(label=f"✅ Hoàn tất đợt phân tích {len(analysis_to_run)} chương!", state="complete")
                            # Tự động lan truyền các câu trả lời/định nghĩa đã có trong Memory sang các chapter mới phân tích
                            na_propagate_clarifications_to_all_chapters(na_proj)
                            st.balloons()
                            st.rerun()

                        if run_single_ana or run_reanalyze:
                            memory = na_load_memory(na_proj)
                            existing_chars = na_format_known_characters_for_analysis(memory)
                            existing_terms = [g.get('original','') for g in memory.get('glossary', [])]
                            existing_rels = [f"{r.get('pair','')}: {r.get('address','')}" for r in memory.get('relationships', []) if r.get('pair') and r.get('address')]
                            single_style = na_cfg.get('style_guide', '')
                            prompt_ana = (
                                f"=== STYLE GUIDE ===\n{single_style or 'None'}\n\n"
                                f"=== KNOWN CHARACTERS (Đã có trong hệ thống - TUYỆT ĐỐI KHÔNG hỏi lại tên/đại từ ngôi 3 của các nhân vật này) ===\n{'; '.join(existing_chars) or 'None'}\n\n"
                                f"=== KNOWN RELATIONSHIPS & ADDRESS (Xưng hô 2 chiều đã biết) ===\n{', '.join(existing_rels) or 'None'}\n\n"
                                f"=== KNOWN GLOSSARY ===\n{', '.join(existing_terms) or 'None'}\n\n"
                                f"=== CHAPTER TEXT ===\n{src_body[:12000]}"
                            )

                            ana_status_box = st.status("🔬 AI đang phân tích chương... (10-30 giây)", expanded=True)
                            raw_ana = generate_with_retry(
                                # "gemini-2.5-flash", prompt_ana, sys_ana,
                                "gemini-3.5-flash-lite", prompt_ana, sys_ana,
                                ana_status_box, retries=8, temp=0.2
                            )

                            if raw_ana:
                                try:
                                    analysis_data = na_safe_parse_json(raw_ana)
                                    analysis_data['chapter_id'] = sel_ch_a
                                    analysis_data['analyzed_at'] = now_gmt7().isoformat()
                                    na_save_json(analysis_path_a, analysis_data)
                                    # Tự động kế thừa định nghĩa từ Memory cho chapter vừa phân tích
                                    na_propagate_clarifications_to_all_chapters(na_proj)
                                    ana_status_box.update(label="✅ Phân tích hoàn tất!", state="complete")
                                    log_action("Novel Agent", f"Analysis: {sel_ch_a} | {len(analysis_data.get('ambiguous',[]))} ambiguous")
                                    st.success("✅ Phân tích hoàn tất! Xem kết quả bên dưới.")
                                    st.rerun()
                                except Exception as je:
                                    ana_status_box.update(label="⚠️ Lỗi định dạng JSON!", state="error")
                                    st.error(f"❌ AI không trả về JSON hợp lệ: {je}")
                                    with st.expander("Xem raw output"):
                                        st.code(raw_ana)
                            else:
                                ana_status_box.update(label="❌ Phân tích thất bại!", state="error")
                                st.error("❌ AI không trả về kết quả sau khi thử các model dự phòng. Vui lòng kiểm tra lại API Key hoặc mạng.")

                        # Display existing analysis
                        if existing_analysis:
                            st.divider()
                            st.markdown("#### 📋 Kết quả phân tích")

                            with st.expander(f"📝 Tóm tắt chương", expanded=True):
                                st.markdown(existing_analysis.get('chapter_summary', '_Không có_'))

                            new_chars = existing_analysis.get('new_characters', [])
                            if new_chars:
                                with st.expander(f"🧑 Nhân vật mới ({len(new_chars)})"):
                                    for c in new_chars:
                                        hv_str = f" (Hán-Việt: {c['hanviet_name']})" if c.get('hanviet_name') else ""
                                        st.markdown(f"- **{c.get('name','')}{hv_str}** ({c.get('gender','?')}) — {c.get('role','')} | {c.get('description','')}")

                            new_locs = existing_analysis.get('new_locations', [])
                            if new_locs:
                                with st.expander(f"📍 Địa điểm mới ({len(new_locs)})"):
                                    for loc in new_locs:
                                        hv_str = f" (Hán-Việt: {loc['hanviet']})" if loc.get('hanviet') else ""
                                        st.markdown(f"- **{loc.get('name','')}{hv_str}** — {loc.get('description','')}")

                            new_terms = existing_analysis.get('new_terms', [])
                            if new_terms:
                                with st.expander(f"📖 Thuật ngữ mới ({len(new_terms)})"):
                                    for t in new_terms:
                                        conf = int(t.get('confidence', 0) * 100)
                                        color = '#51cf66' if conf >= 80 else ('#f0a500' if conf >= 60 else '#ff6b6b')
                                        hv_str = f" (Hán-Việt: {t['hanviet']})" if t.get('hanviet') else ""
                                        st.markdown(
                                            f"- `{t.get('original','')}` → **{t.get('suggested','')}{hv_str}** "
                                            f"[{t.get('category','')}] "
                                            f"<span style='color:{color}'>{conf}%</span>",
                                            unsafe_allow_html=True
                                        )

                            ambiguous = existing_analysis.get('ambiguous', [])
                            threshold_pct = int(na_cfg.get('confidence_threshold', 0.8) * 100)
                            memory_ana = na_load_memory(na_proj)
                            all_past_ana = na_load_all_project_clarifications(na_proj, exclude_chapter=sel_ch_a)
                            need_qa = [
                                a for a in ambiguous
                                if not na_is_item_already_resolved(a, memory_ana, all_past_ana)
                            ]
                            if need_qa:
                                with st.expander(f"❓ Cần làm rõ ({len(need_qa)}) — Tên nhân vật, xưng hô & thuật ngữ cần duyệt", expanded=True):
                                    for a in need_qa:
                                        conf = int(a.get('confidence', 0) * 100)
                                        cat_icon = {'honorific': '🎭', 'pronoun': '👤', 'name': '🏷️',
                                                    'term': '📖', 'relationship': '🤝'}.get(a.get('category', ''), '❓')
                                        st.markdown(
                                            f"<span style='color:#f0a500'>⚠️</span> {cat_icon} **{a.get('original','')}** "
                                            f"→ *{a.get('suggested','')}* ({conf}%) — {a.get('category','')}: {a.get('question','')}",
                                            unsafe_allow_html=True
                                        )
                            elif ambiguous:
                                st.success(f"✅ Tất cả {len(ambiguous)} thuật ngữ đã có trong Memory hoặc confidence ≥ {threshold_pct}% — không cần hỏi.")

        # ===================== SUB-TAB 3: CLARIFICATIONS =====================
        if active_view == NA_VIEWS[4]:
            st.markdown("### ❓ Clarification Center")
            na_proj = _na_require_project()
            if na_proj:
                na_cfg = na_load_config(na_proj)
                chapters_av = na_list_chapters(na_proj)
                if not chapters_av:
                    st.info("Chưa có chapter nào.")
                else:
                    col_top_cl1, col_top_cl2 = st.columns([3, 2])
                    with col_top_cl1:
                        st.caption("Trả lời các câu hỏi của AI trước khi dịch. Khi bạn chốt câu trả lời ở một chương, hệ thống sẽ tự động đồng bộ sang tất cả các chương khác.")
                    with col_top_cl2:
                        if st.button("⚡ Lan truyền câu trả lời sang mọi chapter", key="na_btn_force_propagate",
                                     help="Tự động áp dụng tất cả các quyết định xưng hô, tên nhân vật, đại từ từ Memory & các chapter đã chốt sang toàn bộ các chapter đã phân tích."):
                            prop_res = na_propagate_clarifications_to_all_chapters(na_proj)
                            st.success(f"✅ Đã tự động áp dụng cho {prop_res['total_propagated']} câu hỏi trên {len(prop_res['affected_chapters'])} chapter!")
                            st.rerun()

                    sel_ch_q = st.selectbox("Chọn chapter:", chapters_av, key="na_q_ch")
                    analysis_path_q = os.path.join(na_chapter_dir(na_proj, sel_ch_q), 'analysis.json')
                    clar_path_q = os.path.join(na_chapter_dir(na_proj, sel_ch_q), 'clarifications.json')

                    if not os.path.exists(analysis_path_q):
                        st.warning("⚠️ Chưa có kết quả phân tích. Chạy **🔬 Analyze** trước.")
                    else:
                        analysis_q = na_load_json(analysis_path_q, {})
                        clar_q = na_load_json(clar_path_q, {'chapter_id': sel_ch_q, 'questions': [], 'answers': {}})

                        threshold_q = na_cfg.get('confidence_threshold', 0.8)
                        ambiguous_q = analysis_q.get('ambiguous', [])
                        memory_q = na_load_memory(na_proj)
                        all_past_answers = na_load_all_project_clarifications(na_proj, exclude_chapter=sel_ch_q)

                        # Sync questions list from analysis
                        existing_q_ids = {q['id'] for q in clar_q.get('questions', []) if q.get('id')}
                        for a in ambiguous_q:
                            if a.get('id') not in existing_q_ids:
                                clar_q.setdefault('questions', []).append(a)
                                existing_q_ids.add(a.get('id'))

                        # Auto-inherit any resolved items into answers if not manually answered yet
                        existing_answers = clar_q.setdefault('answers', {})
                        auto_applied_count = 0
                        for q in clar_q.get('questions', []):
                            qid = q.get('id')
                            if not qid:
                                continue
                            if qid not in existing_answers or not existing_answers[qid].get('choice'):
                                res = na_get_resolved_answer(q, memory_q, all_past_answers)
                                if res and res.get('choice'):
                                    existing_answers[qid] = {
                                        'choice': res['choice'],
                                        'custom': res.get('custom'),
                                        'auto_propagated': True,
                                        'propagated_from': res.get('source', 'Memory')
                                    }
                                    auto_applied_count += 1

                        if auto_applied_count > 0:
                            clar_q['answers'] = existing_answers
                            na_save_json(clar_path_q, clar_q)
                            st.info(
                                f"🧠 Đã tự động kế thừa câu trả lời cho {auto_applied_count} mục từ Memory hoặc các chapter đã chốt trước đó!"
                            )

                        pending = [
                            q for q in clar_q.get('questions', [])
                            if q['id'] not in existing_answers and not na_is_item_already_resolved(q, memory_q, all_past_answers)
                        ]
                        done = [q for q in clar_q.get('questions', []) if q['id'] in existing_answers]

                        with st.expander("🤝 Quản lý & Bổ sung xưng hô 2 chiều (A ↔ B) vào Memory", expanded=False):
                            st.caption("Xem danh sách hoặc chủ động lưu cặp xưng hô đối thoại 2 chiều mà không cần chờ AI phân tích.")
                            rel_current = memory_q.get('relationships', [])
                            if rel_current:
                                st.markdown("**Các cặp xưng hô đã lưu trong Memory:**")
                                for r in rel_current:
                                    st.markdown(f"- **{r.get('pair', '')}**: `{r.get('address', '')}`")
                                st.markdown("---")

                            col_r1, col_r2 = st.columns(2)
                            with col_r1:
                                char_a = st.text_input("Nhân vật A:", placeholder="Ví dụ: Ji Chenxi / Kỷ Thần Hi", key=f"na_rel_char_a_{sel_ch_q}")
                            with col_r2:
                                char_b = st.text_input("Nhân vật B:", placeholder="Ví dụ: Chi Zhuo / Trì Trác", key=f"na_rel_char_b_{sel_ch_q}")

                            col_r3, col_r4 = st.columns(2)
                            with col_r3:
                                addr_a_to_b = st.text_input(
                                    "Chiều 1 (A xưng hô với B):",
                                    placeholder="Ví dụ: xưng Tôi - gọi Anh (hoặc Tôi - Cậu)",
                                    key=f"na_addr_a_to_b_{sel_ch_q}"
                                )
                            with col_r4:
                                addr_b_to_a = st.text_input(
                                    "Chiều 2 (B xưng hô với A - Ngược lại):",
                                    placeholder="Ví dụ: xưng Tôi - gọi Cậu (hoặc Anh - Em)",
                                    key=f"na_addr_b_to_a_{sel_ch_q}"
                                )

                            if st.button("💾 Lưu cả 2 chiều xưng hô vào Memory", key=f"na_save_rel_pair_{sel_ch_q}"):
                                if char_a.strip() and char_b.strip() and (addr_a_to_b.strip() or addr_b_to_a.strip()):
                                    mem_rel_save = na_load_memory(na_proj)
                                    if addr_a_to_b.strip():
                                        na_merge_relationship_entry(mem_rel_save.setdefault('relationships', []), {
                                            'from': char_a.strip(),
                                            'to': char_b.strip(),
                                            'pair': f"{char_a.strip()} → {char_b.strip()}",
                                            'address': addr_a_to_b.strip()
                                        })
                                        na_merge_glossary_entry(mem_rel_save.setdefault('glossary', []), {
                                            'original': f"{char_a.strip()} → {char_b.strip()}",
                                            'translation': addr_a_to_b.strip(),
                                            'category': 'relationship',
                                            'confidence': 1.0,
                                            'approved': True,
                                            'chapter_first_seen': sel_ch_q
                                        })
                                    if addr_b_to_a.strip():
                                        na_merge_relationship_entry(mem_rel_save.setdefault('relationships', []), {
                                            'from': char_b.strip(),
                                            'to': char_a.strip(),
                                            'pair': f"{char_b.strip()} → {char_a.strip()}",
                                            'address': addr_b_to_a.strip()
                                        })
                                        na_merge_glossary_entry(mem_rel_save.setdefault('glossary', []), {
                                            'original': f"{char_b.strip()} → {char_a.strip()}",
                                            'translation': addr_b_to_a.strip(),
                                            'category': 'relationship',
                                            'confidence': 1.0,
                                            'approved': True,
                                            'chapter_first_seen': sel_ch_q
                                        })
                                    na_save_memory(na_proj, mem_rel_save)
                                    st.success(f"✅ Đã lưu xưng hô 2 chiều giữa `{char_a.strip()}` và `{char_b.strip()}` vào Memory!")
                                    st.rerun()
                                else:
                                    st.warning("⚠️ Vui lòng điền tên 2 nhân vật và ít nhất 1 chiều xưng hô.")

                        if not clar_q.get('questions'):
                            st.success("✅ Không có câu hỏi nào — tất cả nhân vật và thuật ngữ đã được xác nhận. Có thể dịch ngay!")
                        else:
                            # Progress
                            n_total = len(clar_q.get('questions', []))
                            n_done = len(done)
                            st.progress(n_done / n_total if n_total else 1,
                                        f"Đã trả lời: {n_done}/{n_total} câu")

                            if pending:
                                col_hdr1, col_hdr2 = st.columns([3, 2])
                                with col_hdr1:
                                    st.markdown(f"**{len(pending)} câu hỏi chờ trả lời:**")
                                with col_hdr2:
                                    if st.button(f"🤖 Tự quyết tất cả ({len(pending)} câu)", key=f"na_auto_all_{sel_ch_q}",
                                                 help="Đặt nhanh tất cả câu hỏi đang chờ thành 'Tự quyết' (AI tự linh hoạt chọn cách dịch phù hợp nhất theo ngữ cảnh) và lưu ngay"):
                                        new_auto_ans = dict(existing_answers)
                                        mem_to_update = na_load_memory(na_proj)
                                        for q_auto in pending:
                                            qid_a = q_auto['id']
                                            sugg_a = (q_auto.get('suggested') or '').strip()
                                            new_auto_ans[qid_a] = {
                                                'choice': '🤖 Tự quyết',
                                                'custom': None
                                            }
                                            if sugg_a:
                                                q_cat = q_auto.get('category', '')
                                                q_orig = q_auto.get('original', '')
                                                clean_c = na_clean_entity_name(q_orig)
                                                nc_info = next((nc for nc in analysis_q.get('new_characters', []) if nc.get('name') == clean_c or nc.get('hanviet_name') == clean_c or clean_c in nc.get('aliases', [])), None)

                                                if q_cat == 'name':
                                                    c_entry = {
                                                        'name': clean_c or q_orig,
                                                        'hanviet_name': sugg_a,
                                                        'role': nc_info.get('role', 'Approved character') if nc_info else 'Approved character'
                                                    }
                                                    if nc_info:
                                                        if nc_info.get('gender'): c_entry['gender'] = nc_info['gender']
                                                        if nc_info.get('description'): c_entry['notes'] = nc_info['description']
                                                    na_merge_character_entry(mem_to_update.setdefault('characters', []), c_entry)
                                                elif q_cat in ('pronoun', 'relationship', 'honorific'):
                                                    import re as _re
                                                    m_p3 = _re.search(r'^(.*?)\s*\(ngôi(?:\s*thứ)?\s*3\)', q_orig, _re.IGNORECASE) or (q_cat == 'pronoun')
                                                    if m_p3:
                                                        c_target = clean_c or q_orig
                                                        c_entry = {'name': c_target, 'third_person_pronoun': sugg_a}
                                                        if nc_info:
                                                            if nc_info.get('hanviet_name'): c_entry['hanviet_name'] = nc_info['hanviet_name']
                                                            if nc_info.get('gender'): c_entry['gender'] = nc_info['gender']
                                                        na_merge_character_entry(mem_to_update.setdefault('characters', []), c_entry)
                                                    m_rel = _re.search(r'^(.*?)\s*(?:→|->)\s*(.*?)$', q_orig)
                                                    if m_rel or q_cat == 'relationship':
                                                        if m_rel:
                                                            p_from = m_rel.group(1).strip()
                                                            p_to = m_rel.group(2).strip()
                                                            na_merge_relationship_entry(mem_to_update.setdefault('relationships', []), {
                                                                'from': p_from, 'to': p_to, 'pair': f"{p_from} → {p_to}", 'address': sugg_a
                                                            })
                                                        else:
                                                            na_merge_relationship_entry(mem_to_update.setdefault('relationships', []), {
                                                                'pair': q_orig, 'address': sugg_a
                                                            })
                                                    na_merge_glossary_entry(mem_to_update.setdefault('glossary', []), {
                                                        'original': q_orig, 'translation': sugg_a, 'category': 'pronoun' if m_p3 else 'relationship', 'confidence': 0.8, 'approved': True, 'chapter_first_seen': sel_ch_q
                                                    })
                                                elif q_cat in ('term', 'location'):
                                                    na_merge_glossary_entry(mem_to_update.setdefault('glossary', []), {
                                                        'original': q_orig, 'translation': sugg_a, 'category': q_cat, 'confidence': 0.8, 'approved': True, 'chapter_first_seen': sel_ch_q
                                                    })
                                        clar_q['answers'] = new_auto_ans
                                        clar_q['answered_at'] = now_gmt7().isoformat()
                                        na_save_json(clar_path_q, clar_q)
                                        na_save_memory(na_proj, mem_to_update)
                                        prop_res = na_propagate_clarifications_to_all_chapters(na_proj, mem_to_update)
                                        st.success(f"🤖 Đã áp dụng 'Tự quyết' cho {len(pending)} câu hỏi thành công!")
                                        st.rerun()

                                new_answers = dict(existing_answers)

                                for q in pending:
                                    qid = q['id']
                                    conf_pct = int(q.get('confidence', 0) * 100)
                                    color = '#d08400' if conf_pct >= 60 else '#c62828'
                                    cat_icon = {'honorific': '🎭', 'pronoun': '👤', 'name': '🏷️',
                                                'term': '📖', 'relationship': '🤝'}.get(q.get('category', ''), '❓')

                                    char_contexts = na_find_character_context(q, analysis_q, memory_q)
                                    char_badge_html = ""
                                    for cc in char_contexts:
                                        c_name = cc.get('name', '')
                                        c_hv = cc.get('hanviet_name', '')
                                        c_gender = cc.get('gender', 'Chưa rõ')
                                        c_role = cc.get('role', '')
                                        c_desc = cc.get('description', '')
                                        is_new = cc.get('is_new', False)
                                        role_lbl = cc.get('query_role_label', 'Nhân vật')

                                        tag_type = "✨ NHÂN VẬT MỚI" if is_new else "👤 ĐÃ CÓ TRONG MEMORY"
                                        tag_bg = "#0D9488" if is_new else "#4B5563"
                                        
                                        hv_display = f" (Hán-Việt: <b>{c_hv}</b>)" if c_hv and c_hv != c_name else ""
                                        gender_role = []
                                        if c_gender and c_gender != 'Chưa rõ':
                                            gender_role.append(f"Giới tính: <b>{c_gender}</b>")
                                        if c_role:
                                            gender_role.append(f"Vai trò: <b>{c_role}</b>")
                                        gr_text = " · ".join(gender_role)
                                        if gr_text:
                                            gr_text = f"<span style='color:#5c564d;'>({gr_text})</span>"

                                        desc_line = ""
                                        if c_desc:
                                            desc_line = f"<div style='margin-top:4px;color:#374151;font-size:0.86rem;line-height:1.4;'>📝 <b>Mô tả:</b> {c_desc}</div>"

                                        char_badge_html += (
                                            f"<div style='margin:6px 0;padding:8px 12px;background:#F8F7F4;border-left:3px solid {tag_bg};border-radius:4px;font-size:0.9rem;'>"
                                            f"<span style='background:{tag_bg};color:#ffffff;padding:1px 6px;border-radius:3px;font-size:0.75rem;font-weight:600;margin-right:6px;'>{tag_type}</span>"
                                            f"<b>{role_lbl}:</b> <span style='font-size:0.95rem;color:#1F2937;'><b>{c_name}</b></span>{hv_display} {gr_text}"
                                            f"{desc_line}"
                                            f"</div>"
                                        )

                                    with st.container():
                                        st.markdown(
                                            f"<div style='border:1px solid {color};border-radius:10px;"
                                            f"padding:1rem;margin-bottom:0.8rem;background:#EFECE6'>"
                                            f"<div style='display:flex;justify-content:space-between;align-items:center'>"
                                            f"<span style='font-size:0.9rem;color:#5c564d'>{cat_icon} {q.get('category','').upper()}</span>"
                                            f"<span style='color:{color};font-weight:600'>{conf_pct}% confidence</span></div>"
                                            f"<p style='margin:0.5rem 0;font-size:1.1rem;color:#2D2A26'>Gốc / Đối tượng: "
                                            f"<code style='background:#D1CFC7;padding:2px 6px;border-radius:4px'>{q.get('original','')}</code></p>"
                                            f"{char_badge_html}"
                                            f"<p style='margin:0.4rem 0 0;color:#0D9488'>💡 Gợi ý AI: <b>{q.get('suggested','')}</b></p>"
                                            f"<p style='margin:0.3rem 0 0;color:#5c564d;font-size:0.88rem'>❓ {q.get('question','')}</p>"
                                            f"</div>",
                                            unsafe_allow_html=True
                                        )
                                        opts = q.get('options', []) + ["🤖 Tự quyết", "✏️ Nhập tay"]
                                        chosen = st.radio(
                                            "Chọn cách dịch / xưng hô:", opts,
                                            key=f"na_q_{qid}_radio",
                                            horizontal=True,
                                            label_visibility="collapsed"
                                        )
                                        custom_val = ""
                                        if chosen == "✏️ Nhập tay":
                                            custom_val = st.text_input(
                                                "Nhập bản dịch / xưng hô tự chọn:", key=f"na_q_{qid}_custom",
                                                placeholder=f"Nhập cho '{q.get('original','')}'..."
                                            )
                                        elif chosen == "🤖 Tự quyết":
                                            sugg_disp = q.get('suggested', '')
                                            if sugg_disp:
                                                st.caption(f"🤖 AI sẽ tự động quyết định cách dịch phù hợp nhất theo ngữ cảnh (tham khảo gợi ý: **{sugg_disp}**).")
                                            else:
                                                st.caption("🤖 AI sẽ tự động quyết định cách dịch phù hợp nhất theo ngữ cảnh.")

                                        new_answers[qid] = {
                                            'choice': chosen if chosen != "✏️ Nhập tay" else 'Custom',
                                            'custom': custom_val or None
                                        }

                                if st.button("✅ Lưu tất cả câu trả lời", type="primary", key="na_q_submit"):
                                    clar_q['answers'] = new_answers
                                    clar_q['answered_at'] = now_gmt7().isoformat()
                                    na_save_json(clar_path_q, clar_q)

                                    # Đồng bộ câu trả lời đã xác nhận vào Memory dự án
                                    mem_to_update = na_load_memory(na_proj)
                                    for q in clar_q.get('questions', []):
                                        qid = q.get('id', '')
                                        if qid in new_answers:
                                            ans_item = new_answers[qid]
                                            val = ans_item.get('custom') or ans_item.get('choice')
                                            if not val or val == 'Custom':
                                                continue
                                            is_auto = (val == "🤖 Tự quyết" or "Tự quyết" in str(val))
                                            sugg_val = (q.get('suggested') or '').strip()
                                            effective_val = sugg_val if (is_auto and sugg_val) else val
                                            if not effective_val:
                                                continue

                                            q_cat = q.get('category', '')
                                            q_orig = q.get('original', '')
                                            clean_c = na_clean_entity_name(q_orig)
                                            # Lookup context from analysis new_characters
                                            nc_info = next((nc for nc in analysis_q.get('new_characters', []) if nc.get('name') == clean_c or nc.get('hanviet_name') == clean_c or clean_c in nc.get('aliases', [])), None)

                                            if q_cat == 'name':
                                                c_entry = {
                                                    'name': clean_c or q_orig,
                                                    'hanviet_name': effective_val,
                                                    'role': nc_info.get('role', 'Approved character') if nc_info else 'Approved character'
                                                }
                                                if nc_info:
                                                    if nc_info.get('gender'): c_entry['gender'] = nc_info['gender']
                                                    if nc_info.get('description'): c_entry['notes'] = nc_info['description']
                                                na_merge_character_entry(mem_to_update.setdefault('characters', []), c_entry)
                                            elif q_cat in ('pronoun', 'relationship', 'honorific'):
                                                import re as _re
                                                m_p3 = _re.search(r'^(.*?)\s*\(ngôi(?:\s*thứ)?\s*3\)', q_orig, _re.IGNORECASE) or (q_cat == 'pronoun')
                                                if m_p3:
                                                    c_target = clean_c or q_orig
                                                    c_entry = {
                                                        'name': c_target,
                                                        'third_person_pronoun': effective_val,
                                                    }
                                                    if nc_info:
                                                        if nc_info.get('hanviet_name'): c_entry['hanviet_name'] = nc_info['hanviet_name']
                                                        if nc_info.get('gender'): c_entry['gender'] = nc_info['gender']
                                                        if nc_info.get('role'): c_entry['role'] = nc_info['role']
                                                        if nc_info.get('description'): c_entry['notes'] = nc_info['description']
                                                    na_merge_character_entry(mem_to_update.setdefault('characters', []), c_entry)
                                                # Check if directional address: A -> B or A → B
                                                m_rel = _re.search(r'^(.*?)\s*(?:→|->)\s*(.*?)$', q_orig)
                                                if m_rel or q_cat == 'relationship':
                                                    if m_rel:
                                                        p_from = m_rel.group(1).strip()
                                                        p_to = m_rel.group(2).strip()
                                                        na_merge_relationship_entry(mem_to_update.setdefault('relationships', []), {
                                                            'from': p_from,
                                                            'to': p_to,
                                                            'pair': f"{p_from} → {p_to}",
                                                            'address': effective_val
                                                        })
                                                    else:
                                                        na_merge_relationship_entry(mem_to_update.setdefault('relationships', []), {
                                                            'pair': q_orig,
                                                            'address': effective_val
                                                        })
                                                na_merge_glossary_entry(mem_to_update.setdefault('glossary', []), {
                                                    'original': q_orig,
                                                    'translation': effective_val,
                                                    'category': 'pronoun' if m_p3 else 'relationship',
                                                    'confidence': 1.0 if not is_auto else 0.8,
                                                    'approved': True,
                                                    'chapter_first_seen': sel_ch_q
                                                })
                                            elif q_cat in ('term', 'location'):
                                                na_merge_glossary_entry(mem_to_update.setdefault('glossary', []), {
                                                    'original': q_orig,
                                                    'translation': effective_val,
                                                    'category': q_cat,
                                                    'confidence': 1.0 if not is_auto else 0.8,
                                                    'approved': True,
                                                    'chapter_first_seen': sel_ch_q
                                                })
                                    na_save_memory(na_proj, mem_to_update)

                                    # Tự động lan truyền sang tất cả các chapter đã bulk analyze
                                    prop_res = na_propagate_clarifications_to_all_chapters(na_proj, mem_to_update)
                                    n_prop = prop_res.get('total_propagated', 0)
                                    chs_prop = prop_res.get('affected_chapters', [])

                                    log_action("Novel Agent", f"Clarifications: {sel_ch_q} | {len(new_answers)} câu (Đã đồng bộ Memory & Lan truyền {n_prop} câu sang các chapter khác)")
                                    if n_prop > 0:
                                        chs_disp = ', '.join(chs_prop[:5]) + ('...' if len(chs_prop) > 5 else '')
                                        st.success(f"✅ Đã lưu và tự động áp dụng cho {n_prop} câu hỏi ở các chapter tiếp theo ({chs_disp})!")
                                    else:
                                        st.success("✅ Đã lưu câu trả lời và đồng bộ vào Memory của Project!")
                                    st.rerun()

                            if done:
                                with st.expander(f"✅ Đã trả lời ({len(done)} câu)"):
                                    for q in done:
                                        ans = existing_answers[q['id']]
                                        chosen_disp = ans.get('custom') or ans.get('choice', '')
                                        prop_tag = f" _(🧠 {ans.get('propagated_from', 'Tự động kế thừa')})_" if ans.get('auto_propagated') else ""
                                        st.markdown(f"- `{q.get('original','')}` → **{chosen_disp}**{prop_tag}")

        # ===================== SUB-TAB 4: TRANSLATE =====================
        if active_view == NA_VIEWS[5]:
            st.markdown("### 🌐 Translation Engine")
            na_proj = _na_require_project()
            if na_proj:
                na_cfg = na_load_config(na_proj)
                chapters_av = na_list_chapters(na_proj)
                if not chapters_av:
                    st.info("Chưa có chapter nào.")
                else:
                    sel_ch_t = st.selectbox("Chọn chapter:", chapters_av, key="na_t_ch")
                    ch_dir_t = na_chapter_dir(na_proj, sel_ch_t)
                    chunks_dir_t = os.path.join(ch_dir_t, 'chunks')
                    clar_path_t = os.path.join(ch_dir_t, 'clarifications.json')
                    analysis_path_t = os.path.join(ch_dir_t, 'analysis.json')
                    trans_path_t = os.path.join(ch_dir_t, 'translation.md')
                    review_path_t = os.path.join(ch_dir_t, 'review_report.json')

                    # Pre-flight checks
                    has_chunks = os.path.exists(chunks_dir_t) and bool(os.listdir(chunks_dir_t))
                    has_analysis = os.path.exists(analysis_path_t)
                    has_clar = os.path.exists(clar_path_t)
                    has_trans = os.path.exists(trans_path_t)

                    c1pf, c2pf, c3pf = st.columns(3)
                    c1pf.metric("Chunks", "✅" if has_chunks else "❌", "Import OK" if has_chunks else "Cần import")
                    c2pf.metric("Analysis", "✅" if has_analysis else "⚠️", "OK" if has_analysis else "Nên chạy")
                    c3pf.metric("Clarifications", "✅" if has_clar else "⚠️", "OK" if has_clar else "Tùy chọn")

                    if not has_chunks:
                        st.error("❌ Chưa có chunks. Hãy import chapter trước.")
                    else:
                        # Load chunks
                        chunk_files = sorted(os.listdir(chunks_dir_t))
                        n_chunks_t = len(chunk_files)

                        target_model_t = st.selectbox(
                            "Engine / Model dịch:",
                            [
                                # "gemini-2.5-flash",
                                "gemini-3.5-flash-lite",
                                "gemini-3.6-flash",
                                "gemini-3-flash-preview",
                                "gemini-3.1-flash-lite",
                                "gemini-flash-lite-latest",
                                "Google Translate (Free MT - 0 Token)",
                                "Hybrid: Google Translate + AI Refine (Tiết kiệm 80% Token)"
                            ],
                            key="na_t_model"
                        )

                        def _execute_translation_chunk(engine: str, chunk_body_str: str, cfg_dict: dict,
                                                       mem_dict: dict, p_summary: str, a_dict: dict,
                                                       c_dict: dict, p_tail: str, stat_obj):
                            if "Google Translate (Free MT" in engine:
                                return translate_free_google(
                                    chunk_body_str,
                                    src_lang=cfg_dict.get('source_lang', 'auto'),
                                    tgt_lang=cfg_dict.get('target_lang', 'vi')
                                )
                            elif "Hybrid" in engine:
                                draft = translate_free_google(
                                    chunk_body_str,
                                    src_lang=cfg_dict.get('source_lang', 'auto'),
                                    tgt_lang='vi'
                                )
                                mem_str = na_format_memory_for_prompt(mem_dict)
                                ref_prompt = (
                                    f"=== NOVEL MEMORY & GLOSSARY ===\n{mem_str}\n\n"
                                    f"=== BẢN DỊCH THÔ (CẦN BIÊN TẬP LẠI CHO MƯỢT VÀ ĐÚNG GLOSSARY) ===\n{draft}"
                                )
                                sys_ref = (
                                    "You are a master literary editor.\n"
                                    "Polish the raw Vietnamese translation into smooth, natural, high-quality literary Vietnamese.\n"
                                    "Strictly follow the character names and glossary terms provided.\n"
                                    "Output ONLY the final polished Vietnamese text."
                                )
                                # model_ref = "gemini-2.5-flash"
                                model_ref = "gemini-3.5-flash-lite"
                                inv = st.session_state.get('invalid_models', set())
                                if model_ref in inv or (rotator and rotator.is_exhausted(model_ref)):
                                    model_ref = "gemini-3.1-flash-lite"
                                return generate_with_retry(model_ref, ref_prompt, sys_ref, stat_obj, retries=5, temp=0.2)
                            else:
                                model_name = engine.split()[0]
                                inv = st.session_state.get('invalid_models', set())
                                if model_name in inv or (rotator and rotator.is_exhausted(model_name)):
                                    for fb in ["gemini-3.6-flash", "gemini-3-flash-preview", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-flash-lite-latest"]:
                                        if fb not in inv and (not rotator or not rotator.is_exhausted(fb)):
                                            model_name = fb
                                            break
                                p_str = na_build_translation_prompt(cfg_dict, mem_dict, p_summary, a_dict, c_dict, p_tail, chunk_body_str)
                                sys_t = (
                                    f"You are a professional literary translator specializing in {cfg_dict.get('source_lang','Chinese')} to {cfg_dict.get('target_lang','Vietnamese')} novel translation.\n"
                                    "RULES:\n"
                                    "1. Output ONLY the translation. No notes, no commentary, no extra text.\n"
                                    "2. Dialogue (direct speech starting/ending with quotation marks or starting with dashes) and non-dialogue (narratives, descriptions) must NEVER share the same paragraph. Always split them into separate, distinct paragraphs.\n"
                                    "3. Follow all style guide rules, character names, and glossary entries provided.\n"
                                    "4. Apply all user clarification decisions exactly as specified.\n"
                                    "5. DO NOT translate the 'PREVIOUS CONTEXT' section.\n"
                                    "6. Style & Flow: Write smooth, natural Vietnamese."
                                )
                                return generate_with_retry(model_name, p_str, sys_t, stat_obj, retries=5, temp=0.3)

                        if not has_analysis:
                            st.warning("⚠️ Chưa phân tích chương. Context sẽ thiếu chi tiết — nên chạy Analyze trước.")

                        pending_chapters = [
                            ch for ch in chapters_av
                            if not os.path.exists(os.path.join(na_chapter_dir(na_proj, ch), 'translation.md'))
                            and os.path.exists(os.path.join(na_chapter_dir(na_proj, ch), 'chunks'))
                            and bool(os.listdir(os.path.join(na_chapter_dir(na_proj, ch), 'chunks')))
                        ]

                        if pending_chapters:
                            st.markdown("---")
                            col_bl1, col_bl2 = st.columns([3, 1])
                            with col_bl1:
                                batch_limit_trans = st.number_input(
                                    "Số chương dịch mỗi đợt (Batch Chunk Size):",
                                    min_value=1,
                                    max_value=len(pending_chapters),
                                    value=min(10, len(pending_chapters)),
                                    step=1,
                                    key="na_batch_trans_limit",
                                    help="Dịch từng đợt N chương thay vì dịch toàn bộ cùng lúc"
                                )
                            with col_bl2:
                                st.caption(f"Tổng chưa dịch:\n**{len(pending_chapters)}** chương")
                            chapters_to_translate = pending_chapters[:batch_limit_trans]
                        else:
                            chapters_to_translate = []

                        col_t1, col_t2, col_t3 = st.columns([1, 1, 1])
                        with col_t1:
                            run_translate = st.button(
                                f"🌐 Dịch {n_chunks_t} chunks", type="primary",
                                key="na_run_trans", use_container_width=True
                            )
                        with col_t2:
                            if has_trans:
                                st.download_button(
                                    "⬇️ Tải bản dịch (.md)",
                                    open(trans_path_t, 'r', encoding='utf-8').read(),
                                    file_name=f"{sel_ch_t}_translation.md",
                                    mime="text/markdown",
                                    key="na_dl_trans",
                                    use_container_width=True
                                )
                        with col_t3:
                            run_batch = st.button(
                                f"⚡ Batch: Dịch {len(chapters_to_translate)}/{len(pending_chapters)} chương",
                                key="na_run_batch", use_container_width=True,
                                disabled=len(chapters_to_translate) == 0,
                                help="Dịch đợt này theo số chương bạn đã chọn"
                            )

                        if run_batch and chapters_to_translate:
                            log_action("Novel Agent", f"Batch translate: {len(chapters_to_translate)} chapters")
                            memory_batch = na_load_memory(na_proj)
                            batch_status = st.status(
                                f"⚡ Batch dịch {len(chapters_to_translate)}/{len(pending_chapters)} chương...", expanded=True
                            )
                            batch_bar = st.progress(0)
                            for b_idx, b_ch in enumerate(chapters_to_translate):
                                batch_status.write(f"📖 [{b_idx+1}/{len(chapters_to_translate)}] Đang dịch `{b_ch}`...")
                                b_ch_dir = na_chapter_dir(na_proj, b_ch)
                                b_chunks_dir = os.path.join(b_ch_dir, 'chunks')
                                b_chunk_files = sorted([
                                    f for f in os.listdir(b_chunks_dir)
                                    if f.endswith('.md') and '_trans' not in f
                                ])
                                b_analysis = na_load_json(os.path.join(b_ch_dir, 'analysis.json'), {})
                                b_clar = na_load_json(os.path.join(b_ch_dir, 'clarifications.json'),
                                                       {'answers': {}, 'questions': []})
                                b_prev_summary = na_get_prev_chapter_summary(na_proj, b_ch)
                                b_translated = []
                                for ci, cf in enumerate(b_chunk_files):
                                    with open(os.path.join(b_chunks_dir, cf), 'r', encoding='utf-8') as _f:
                                        _raw = _f.read()
                                    import re as _re
                                    _body = _re.sub(r'^---[\s\S]*?---\s*', '', _raw, count=1).strip()
                                    _tail = ''
                                    if b_translated:
                                        _tail_lines = [l for l in b_translated[-1].split('\n') if l.strip()]
                                        _tail = '\n'.join(_tail_lines[-2:])
                                    _res = _execute_translation_chunk(
                                        target_model_t, _body, na_cfg, memory_batch,
                                        b_prev_summary, b_analysis, b_clar, _tail, batch_status
                                    )
                                    _trans_path = os.path.join(b_chunks_dir, cf.replace('.md', '_trans.md'))
                                    with open(_trans_path, 'w', encoding='utf-8') as _f:
                                        _f.write(f"---\ntitle: {b_ch} chunk {ci+1}\n---\n\n{_res}")
                                    b_translated.append(_res)
                                # Merge & save
                                b_merged = '\n\n'.join(b_translated)
                                na_save_chapter_as_md(na_proj, b_ch, b_merged)
                                
                                # Auto save rolling chapter summary for subsequent chapters
                                b_sum = b_analysis.get('chapter_summary', '')
                                if not b_sum and b_merged:
                                    b_sum = f"Summary of {b_ch}: {b_merged[:250]}..."
                                na_save_json(os.path.join(b_ch_dir, 'summary.json'), {
                                    'chapter_id': b_ch,
                                    'summary': b_sum,
                                    'generated_at': now_gmt7().isoformat()
                                })
                                # Auto extract new characters, honorifics/pronouns and glossary into Memory
                                na_auto_update_memory_for_chapter(na_proj, b_ch, b_merged, b_analysis)
                                memory_batch = na_load_memory(na_proj)

                                batch_status.write(f"   ✅ `{b_ch}` xong ({len(b_chunk_files)} chunks) · Đã cập nhật Memory & Xưng hô")
                                batch_bar.progress((b_idx + 1) / len(chapters_to_translate))
                            batch_status.update(label=f"✅ Đã dịch xong đợt {len(chapters_to_translate)} chương & cập nhật Memory!", state="complete")
                            st.balloons()
                            st.rerun()

                        if run_translate:
                            log_action("Novel Agent", f"Translate: {sel_ch_t} | {n_chunks_t} chunks | {target_model_t}")
                            memory_t = na_load_memory(na_proj)
                            analysis_t = na_load_json(analysis_path_t, {}) if has_analysis else {}
                            clar_t = na_load_json(clar_path_t, {'answers': {}, 'questions': []}) if has_clar else {'answers': {}, 'questions': []}
                            prev_summary_t = na_get_prev_chapter_summary(na_proj, sel_ch_t)

                            translated_chunks = []
                            bar_t = st.progress(0, "Chuẩn bị dịch...")
                            status_t = st.status(f"🌐 Đang dịch {n_chunks_t} chunks...", expanded=True)

                            for ci, cf in enumerate(chunk_files):
                                chunk_path = os.path.join(chunks_dir_t, cf)
                                with open(chunk_path, 'r', encoding='utf-8') as _f:
                                    chunk_raw = _f.read()
                                import re as _re
                                chunk_body = _re.sub(r'^---[\s\S]*?---\s*', '', chunk_raw, count=1).strip()

                                prev_tail = ""
                                if translated_chunks:
                                    tail_lines = [l for l in translated_chunks[-1].split('\n') if l.strip()]
                                    prev_tail = '\n'.join(tail_lines[-2:])

                                status_t.write(f"📄 Đang dịch chunk {ci+1}/{n_chunks_t}...")
                                result_t = _execute_translation_chunk(
                                    target_model_t, chunk_body, na_cfg, memory_t,
                                    prev_summary_t, analysis_t, clar_t, prev_tail, status_t
                                )

                                # Save individual chunk translation
                                chunk_trans_path = os.path.join(chunks_dir_t, cf.replace('.md', '_trans.md'))
                                trans_title = f"{sel_ch_t} — Chunk {ci+1}/{n_chunks_t} [TRANSLATED]"
                                with open(chunk_trans_path, 'w', encoding='utf-8') as _f:
                                    _f.write(f"---\ntitle: {trans_title}\n---\n\n{result_t}")

                                translated_chunks.append(result_t)
                                bar_t.progress((ci + 1) / n_chunks_t, text=f"✅ {ci+1}/{n_chunks_t} chunks")

                            # Merge all chunks
                            merged_trans = '\n\n'.join(translated_chunks)
                            out_md_path = na_save_chapter_as_md(na_proj, sel_ch_t, merged_trans)

                            status_t.update(label=f"✅ Dịch xong! Đang chạy Consistency Review...", state="running")

                            # ── Consistency Review agent ──
                            sys_rev = (
                                f"You are a strict literary editor reviewing a {na_cfg.get('target_lang','Vietnamese')} translation.\n"
                                "Review the translation for:\n"
                                "1. Terminology consistency (same terms translated the same way)\n"
                                "2. Character name consistency\n"
                                "3. Honorific consistency\n"
                                "4. Pronoun consistency\n"
                                "5. Missing or repeated sentences\n"
                                "6. Natural flow and readability\n"
                                "7. Any mistranslations based on the glossary provided\n"
                                "Output a structured report in Markdown with section headers. List each issue with line reference and suggested fix."
                            )
                            mem_str_rev = na_format_memory_for_prompt(memory_t)
                            prompt_rev = (
                                f"=== NOVEL MEMORY ===\n{mem_str_rev}\n\n"
                                f"=== TRANSLATION TO REVIEW ===\n{merged_trans[:8000]}"
                            )
                            review_result = generate_with_retry(
                                # "gemini-2.5-flash", prompt_rev, sys_rev,
                                "gemini-3.5-flash-lite", prompt_rev, sys_rev,
                                status_t, retries=3, temp=0.1
                            )
                            if review_result:
                                na_save_json(review_path_t, {
                                    'chapter_id': sel_ch_t,
                                    'reviewed_at': now_gmt7().isoformat(),
                                    'report': review_result
                                })

                            status_t.update(label=f"✅ Hoàn tất!", state="complete")
                            st.session_state[f'na_trans_{sel_ch_t}'] = merged_trans
                            st.session_state[f'na_review_{sel_ch_t}'] = review_result
                            log_action("Novel Agent", f"Trans done: {sel_ch_t}")
                            st.balloons()

                        # ── Display results ──
                        if has_trans or st.session_state.get(f'na_trans_{sel_ch_t}'):
                            st.divider()
                            trans_content = st.session_state.get(f'na_trans_{sel_ch_t}')
                            if not trans_content and has_trans:
                                with open(trans_path_t, 'r', encoding='utf-8') as _f:
                                    trans_content = _f.read()

                            import re as _re
                            clean_trans = _re.sub(r'^---[\s\S]*?---\s*', '', trans_content or '', count=1).strip()

                            with st.expander("📄 Xem & Chỉnh sửa bản dịch", expanded=False):
                                edited_trans = st.text_area(
                                    "Bản dịch:",
                                    value=clean_trans,
                                    height=400,
                                    key=f"na_trans_view_{sel_ch_t}"
                                )
                                if st.button("💾 Lưu chỉnh sửa thủ công", key=f"btn_save_manual_{sel_ch_t}"):
                                    na_save_chapter_as_md(na_proj, sel_ch_t, edited_trans)
                                    st.session_state[f'na_trans_{sel_ch_t}'] = edited_trans
                                    st.success("✅ Đã lưu chỉnh sửa bản dịch thành công!")
                                    st.rerun()

                            # Review report
                            review_data = None
                            if os.path.exists(review_path_t):
                                review_data = na_load_json(review_path_t, {})
                            report_text = review_data.get('report', '') if review_data else st.session_state.get(f'na_review_{sel_ch_t}', '')

                            with st.expander("🔍 Báo cáo Consistency Review & Sửa lỗi", expanded=bool(report_text)):
                                if report_text:
                                    st.markdown(report_text)
                                    st.markdown("---")
                                    col_rev1, col_rev2 = st.columns([2, 1])
                                    with col_rev1:
                                        btn_apply_review = st.button(
                                            "🛠️ Tự động sửa bản dịch theo Review này",
                                            type="primary",
                                            key=f"na_apply_review_{sel_ch_t}",
                                            help="AI sẽ rà soát và chỉnh sửa lại bản dịch để khắc phục tất cả các lỗi được chỉ ra trong báo cáo Consistency Review"
                                        )
                                    with col_rev2:
                                        btn_rerun_review = st.button(
                                            "🔄 Chạy lại Consistency Review",
                                            key=f"na_rerun_review_{sel_ch_t}",
                                            help="Chạy lại kiểm tra tính nhất quán cho bản dịch hiện tại"
                                        )

                                    if btn_apply_review:
                                        with st.spinner("🛠️ AI đang tự động sửa bản dịch theo báo cáo Review..."):
                                            revised_text = na_apply_review_fixes_for_chapter(na_proj, sel_ch_t, na_cfg)
                                            if revised_text:
                                                st.session_state[f'na_trans_{sel_ch_t}'] = revised_text
                                                r_data = na_load_json(review_path_t, {})
                                                st.session_state[f'na_review_{sel_ch_t}'] = r_data.get('report', '')
                                                st.success("✅ Đã tự động cập nhật bản dịch theo các góp ý trong Consistency Review!")
                                                st.rerun()
                                            else:
                                                st.error("❌ Không thể sửa bản dịch lúc này. Vui lòng thử lại.")

                                    if btn_rerun_review:
                                        with st.spinner("🔍 Đang chạy lại Consistency Review..."):
                                            new_rev_result = na_run_consistency_review_for_chapter(na_proj, sel_ch_t, na_cfg)
                                            if new_rev_result:
                                                st.session_state[f'na_review_{sel_ch_t}'] = new_rev_result
                                                st.success("✅ Đã cập nhật Báo cáo Consistency Review mới!")
                                                st.rerun()
                                            else:
                                                st.error("❌ Chạy review thất bại. Vui lòng thử lại.")
                                else:
                                    st.info("Chương này chưa có Báo cáo Consistency Review.")
                                    if st.button("🔍 Chạy Consistency Review ngay", key=f"btn_run_rev_new_{sel_ch_t}"):
                                        with st.spinner("🔍 Đang chạy Consistency Review..."):
                                            new_rev_result = na_run_consistency_review_for_chapter(na_proj, sel_ch_t, na_cfg)
                                            if new_rev_result:
                                                st.session_state[f'na_review_{sel_ch_t}'] = new_rev_result
                                                st.success("✅ Đã tạo Báo cáo Consistency Review thành công!")
                                                st.rerun()
                                            else:
                                                st.error("❌ Chạy review thất bại. Vui lòng thử lại.")

                            # ── Accept & Update Memory ──
                            st.divider()
                            st.markdown("#### 💾 Cập nhật Memory")
                            st.caption("Sau khi review và chỉnh sửa xong, bấm để AI trích xuất thuật ngữ mới và cập nhật bộ nhớ dài hạn của novel.")

                            if st.button("🧠 Accept & Update Memory", type="primary", key="na_update_mem",
                                         help="AI trích xuất thuật ngữ mới và tự động đánh dấu approved để không hỏi lại sau"):
                                memory_upd = na_load_memory(na_proj)
                                analysis_upd = na_load_json(analysis_path_t, {})

                                sys_mem = (
                                    "You are a memory manager for a novel translation project.\n"
                                    "Extract from the analysis and translation:\n"
                                    "1. All new characters with their details (include hanviet_name for Chinese-origin names if applicable)\n"
                                    "2. All new glossary terms with suggested translations (include hanviet for Chinese-origin terms if applicable)\n"
                                    "3. Timeline events (chapter_id, event description)\n"
                                    "Output ONLY valid JSON:\n"
                                    "{\"new_characters\": [{\"name\":\"\",\"hanviet_name\":\"\",\"gender\":\"\",\"aliases\":[],\"speech_style\":\"\",\"honorifics\":\"\",\"notes\":\"\"}],"
                                    "\"new_glossary\": [{\"original\":\"\",\"translation\":\"\",\"hanviet\":\"\",\"category\":\"\",\"confidence\":0.9}],"
                                    "\"new_timeline\": [{\"chapter_id\":\"\",\"event\":\"\"}]}"
                                )
                                prompt_mem = (
                                    f"=== CHAPTER ID ===\n{sel_ch_t}\n\n"
                                    f"=== ANALYSIS ===\n{json.dumps(analysis_upd, ensure_ascii=False)[:4000]}\n\n"
                                    f"=== TRANSLATION SAMPLE ===\n{(trans_content or '')[:3000]}"
                                )

                                with st.spinner("🧠 AI đang cập nhật memory..."):
                                    mem_raw = generate_with_retry(
                                        # "gemini-2.5-flash", prompt_mem, sys_mem,
                                        "gemini-3.5-flash-lite", prompt_mem, sys_mem,
                                        None, retries=3, temp=0.2
                                    )

                                if mem_raw:
                                    try:
                                        new_mem_data = na_safe_parse_json(mem_raw)

                                        # Merge characters
                                        for nc in new_mem_data.get('new_characters', []):
                                            na_merge_character_entry(memory_upd['characters'], nc)

                                        # Merge glossary
                                        for ng in new_mem_data.get('new_glossary', []):
                                            ng['chapter_first_seen'] = sel_ch_t
                                            ng['approved'] = False
                                            na_merge_glossary_entry(memory_upd['glossary'], ng)

                                        # Merge timeline
                                        for ev in new_mem_data.get('new_timeline', []):
                                            memory_upd['timeline'].append(ev)

                                        # Phase 2: Auto-approve new glossary terms for confidence learning
                                        for g in memory_upd['glossary']:
                                            if g.get('chapter_first_seen') == sel_ch_t and not g.get('approved'):
                                                g['approved'] = True  # mark learned

                                        na_save_memory(na_proj, memory_upd)
                                        na_save_json(os.path.join(ch_dir_t, 'memory_synced.json'), {
                                            'chapter_id': sel_ch_t,
                                            'synced_at': now_gmt7().isoformat()
                                        })

                                        # Generate and save chapter summary
                                        summary_text = analysis_upd.get('chapter_summary', '')
                                        na_save_json(os.path.join(ch_dir_t, 'summary.json'), {
                                            'chapter_id': sel_ch_t,
                                            'summary': summary_text,
                                            'generated_at': now_gmt7().isoformat()
                                        })
                                        n_new_c = len(new_mem_data.get('new_characters', []))
                                        n_new_g = len(new_mem_data.get('new_glossary', []))
                                        log_action("Novel Agent", f"Memory update: {sel_ch_t} | +{n_new_c} chars | +{n_new_g} terms")
                                        st.success(f"✅ Memory cập nhật: +{n_new_c} nhân vật, +{n_new_g} thuật ngữ")
                                        st.rerun()
                                    except Exception as je:
                                        st.error(f"❌ Lỗi parse JSON memory: {je}")
                                        with st.expander("Raw output"):
                                            st.code(mem_raw)

                    # ── Batch Consistency Review & Sửa Lỗi Hàng Loạt ──
                    st.divider()
                    st.markdown("#### 🔍 Batch Consistency Review & Sửa Lỗi Bản Dịch Hàng Loạt")
                    st.caption("Kiểm tra tính nhất quán (tên riêng, xưng hô 2 chiều, thuật ngữ) và tự động sửa chữa hàng loạt các chương đã dịch.")

                    b_all_trans_chs = [
                        ch for ch in chapters_av
                        if os.path.exists(os.path.join(na_chapter_dir(na_proj, ch), 'translation.md'))
                    ]

                    if not b_all_trans_chs:
                        st.info("Chưa có chương nào được dịch trong project để chạy Consistency Review.")
                    else:
                        b_no_rev_chs = []
                        b_pending_fix_chs = []
                        b_fixed_chs = []

                        for ch in b_all_trans_chs:
                            r_path = os.path.join(na_chapter_dir(na_proj, ch), 'review_report.json')
                            if not os.path.exists(r_path):
                                b_no_rev_chs.append(ch)
                            else:
                                r_json = na_load_json(r_path, {})
                                if r_json.get('applied_at'):
                                    b_fixed_chs.append(ch)
                                else:
                                    b_pending_fix_chs.append(ch)

                        col_bm1, col_bm2, col_bm3, col_bm4 = st.columns(4)
                        with col_bm1:
                            st.metric("Tổng chương đã dịch", len(b_all_trans_chs))
                        with col_bm2:
                            st.metric("Chưa review", len(b_no_rev_chs))
                        with col_bm3:
                            st.metric("Đã review, chờ sửa", len(b_pending_fix_chs))
                        with col_bm4:
                            st.metric("Đã sửa hoàn tất", len(b_fixed_chs))

                        col_bs1, col_bs2 = st.columns([2, 1])
                        with col_bs1:
                            scope_mode = st.radio(
                                "Phạm vi chạy batch:",
                                [
                                    f"Chưa review ({len(b_no_rev_chs)} chương)",
                                    f"Đã review nhưng chưa sửa ({len(b_pending_fix_chs)} chương)",
                                    f"Tất cả chương đã dịch ({len(b_all_trans_chs)} chương)",
                                    "Tùy chọn danh sách chương"
                                ],
                                index=0 if b_no_rev_chs else (1 if b_pending_fix_chs else 2),
                                horizontal=True,
                                key="na_batch_rev_scope_mode"
                            )

                        if "Chưa review" in scope_mode:
                            selected_candidates = b_no_rev_chs
                        elif "chưa sửa" in scope_mode:
                            selected_candidates = b_pending_fix_chs
                        elif "Tất cả" in scope_mode:
                            selected_candidates = b_all_trans_chs
                        else:
                            selected_candidates = st.multiselect(
                                "Chọn các chương cần xử lý:",
                                b_all_trans_chs,
                                default=b_no_rev_chs if b_no_rev_chs else b_all_trans_chs[:10],
                                key="na_batch_rev_custom_chs"
                            )

                        if selected_candidates:
                            with col_bs2:
                                batch_rev_chunk = st.number_input(
                                    "Số chương mỗi đợt:",
                                    min_value=1,
                                    max_value=max(1, len(selected_candidates)),
                                    value=min(10, len(selected_candidates)),
                                    step=1,
                                    key="na_batch_rev_chunk_size",
                                    help="Chạy batch theo từng đợt để dễ kiểm soát và tránh quá tải API"
                                )
                            final_batch_chs = selected_candidates[:batch_rev_chunk]
                        else:
                            final_batch_chs = []

                        col_ba1, col_ba2, col_ba3 = st.columns(3)
                        with col_ba1:
                            btn_batch_rev = st.button(
                                f"🔍 Batch Review ({len(final_batch_chs)} ch)",
                                key="na_btn_batch_rev",
                                use_container_width=True,
                                disabled=len(final_batch_chs) == 0,
                                help="Chỉ chạy phân tích Consistency Review và lưu báo cáo vào từng chương"
                            )
                        with col_ba2:
                            btn_batch_fix = st.button(
                                f"🛠️ Batch Sửa ({len(final_batch_chs)} ch)",
                                key="na_btn_batch_fix",
                                use_container_width=True,
                                disabled=len(final_batch_chs) == 0,
                                help="Tự động sửa lại bản dịch cho các chương đã có Báo cáo Consistency Review"
                            )
                        with col_ba3:
                            btn_batch_pipeline = st.button(
                                f"⚡ Review & Sửa Luôn ({len(final_batch_chs)} ch)",
                                type="primary",
                                key="na_btn_batch_pipeline",
                                use_container_width=True,
                                disabled=len(final_batch_chs) == 0,
                                help="Quy trình khép kín: Tự động chạy Consistency Review rồi ngay lập tức áp dụng sửa bản dịch"
                            )

                        if btn_batch_rev and final_batch_chs:
                            log_action("Novel Agent", f"Batch Consistency Review: {len(final_batch_chs)} chapters")
                            mem_b = na_load_memory(na_proj)
                            status_rev = st.status(f"🔍 Đang chạy Consistency Review cho {len(final_batch_chs)} chương...", expanded=True)
                            prog_rev = st.progress(0)
                            success_rev = 0
                            for b_idx, b_ch in enumerate(final_batch_chs):
                                status_rev.write(f"🔍 [{b_idx+1}/{len(final_batch_chs)}] Đang review `{b_ch}`...")
                                res = na_run_consistency_review_for_chapter(na_proj, b_ch, na_cfg, mem_b, stat_obj=status_rev)
                                if res:
                                    success_rev += 1
                                    status_rev.write(f"✅ Đã lưu review cho `{b_ch}`")
                                else:
                                    status_rev.write(f"⚠️ Thất bại hoặc bỏ qua `{b_ch}`")
                                prog_rev.progress((b_idx + 1) / len(final_batch_chs))
                            status_rev.update(label=f"✅ Hoàn tất Review: {success_rev}/{len(final_batch_chs)} chương thành công!", state="complete", expanded=False)
                            st.success(f"Hoàn thành Batch Consistency Review: {success_rev}/{len(final_batch_chs)} chương!")
                            st.rerun()

                        if btn_batch_fix and final_batch_chs:
                            log_action("Novel Agent", f"Batch Apply Review Fixes: {len(final_batch_chs)} chapters")
                            mem_b = na_load_memory(na_proj)
                            status_fix = st.status(f"🛠️ Đang tự động sửa bản dịch theo Review cho {len(final_batch_chs)} chương...", expanded=True)
                            prog_fix = st.progress(0)
                            success_fix = 0
                            for b_idx, b_ch in enumerate(final_batch_chs):
                                r_path_check = os.path.join(na_chapter_dir(na_proj, b_ch), 'review_report.json')
                                if not os.path.exists(r_path_check):
                                    status_fix.write(f"⏭️ Bỏ qua `{b_ch}` (Chưa có báo cáo Review)")
                                    continue
                                status_fix.write(f"🛠️ [{b_idx+1}/{len(final_batch_chs)}] Đang sửa bản dịch `{b_ch}`...")
                                res_fix = na_apply_review_fixes_for_chapter(na_proj, b_ch, na_cfg, mem_b, stat_obj=status_fix)
                                if res_fix:
                                    success_fix += 1
                                    status_fix.write(f"✅ Đã cập nhật bản dịch `{b_ch}`")
                                else:
                                    status_fix.write(f"⚠️ Không thể sửa `{b_ch}`")
                                prog_fix.progress((b_idx + 1) / len(final_batch_chs))
                            status_fix.update(label=f"✅ Hoàn tất Sửa lỗi: {success_fix}/{len(final_batch_chs)} chương!", state="complete", expanded=False)
                            st.success(f"Hoàn thành Batch Sửa Theo Review: {success_fix}/{len(final_batch_chs)} chương!")
                            st.rerun()

                        if btn_batch_pipeline and final_batch_chs:
                            log_action("Novel Agent", f"Batch Pipeline (Review & Fix): {len(final_batch_chs)} chapters")
                            mem_b = na_load_memory(na_proj)
                            status_pipe = st.status(f"⚡ Đang chạy quy trình Review & Sửa tự động cho {len(final_batch_chs)} chương...", expanded=True)
                            prog_pipe = st.progress(0)
                            success_pipe = 0
                            for b_idx, b_ch in enumerate(final_batch_chs):
                                status_pipe.write(f"🔍 [{b_idx+1}/{len(final_batch_chs)}] (1/2) Reviewing `{b_ch}`...")
                                rev_res = na_run_consistency_review_for_chapter(na_proj, b_ch, na_cfg, mem_b, stat_obj=status_pipe)
                                if not rev_res:
                                    status_pipe.write(f"⚠️ Thất bại bước Review cho `{b_ch}`, bỏ qua sửa.")
                                    prog_pipe.progress((b_idx + 1) / len(final_batch_chs))
                                    continue

                                status_pipe.write(f"🛠️ [{b_idx+1}/{len(final_batch_chs)}] (2/2) Fixing `{b_ch}` theo Review...")
                                fix_res = na_apply_review_fixes_for_chapter(na_proj, b_ch, na_cfg, mem_b, stat_obj=status_pipe)
                                if fix_res:
                                    success_pipe += 1
                                    status_pipe.write(f"✅ Hoàn tất Review & Sửa cho `{b_ch}`")
                                else:
                                    status_pipe.write(f"⚠️ Lỗi ở bước Sửa bản dịch cho `{b_ch}`")
                                prog_pipe.progress((b_idx + 1) / len(final_batch_chs))
                            status_pipe.update(label=f"✅ Hoàn tất Quy trình: {success_pipe}/{len(final_batch_chs)} chương thành công!", state="complete", expanded=False)
                            st.success(f"Hoàn thành Batch Pipeline Review & Sửa: {success_pipe}/{len(final_batch_chs)} chương!")
                            st.rerun()

                    # ── Export Project to EPUB Direct ──
                    st.divider()
                    st.markdown("#### 📚 Đóng Gói File EPUB Trực Tiếp")
                    na_tr_chs = [
                        ch for ch in chapters_av
                        if os.path.exists(os.path.join(na_chapter_dir(na_proj, ch), 'translation.md'))
                    ]
                    if not na_tr_chs:
                        st.info("Chưa có chương nào được dịch trong project này để xuất EPUB.")
                    else:
                        st.caption(f"Project **{na_cfg.get('title', na_proj)}** hiện có **{len(na_tr_chs)}** chương đã dịch.")

                        col_dep1, col_dep2 = st.columns([1, 1])
                        with col_dep1:
                            na_dir_author = st.text_input("Tác giả / Nguồn (sẽ kèm vào EPUB):", value=na_cfg.get('author', 'Web Novel / Rin Translation'), key=f"na_dir_author_{na_proj}")
                        with col_dep2:
                            na_dir_desc = st.text_area("Văn án / Giới thiệu truyện (kèm vào đầu EPUB):", value=na_cfg.get('description', ''), height=90, key=f"na_dir_desc_{na_proj}",
                                                       help="Văn án này sẽ được tạo thành trang 'Văn Án' riêng biệt ngay trước Chương 1 trong file EPUB.")

                        # Summary options for EPUB Export (Strictly separate from chapter text)
                        na_dir_inc_sum = st.checkbox(
                            "📑 Kèm phần Tóm Tắt vào EPUB (Tách riêng mục độc lập, không xen kẽ vào nội dung chương)",
                            value=True,
                            key=f"na_dir_inc_sum_{na_proj}"
                        )
                        na_dir_inc_story_sum = True
                        na_dir_inc_ch_sum = True
                        na_dir_sum_pos = "Trước các chương (đầu sách)"
                        if na_dir_inc_sum:
                            col_sopt1, col_sopt2, col_sopt3 = st.columns([1, 1, 1])
                            with col_sopt1:
                                na_dir_inc_story_sum = st.checkbox("📖 Kèm tóm tắt cốt truyện", value=True, key=f"na_d_is_{na_proj}")
                            with col_sopt2:
                                na_dir_inc_ch_sum = st.checkbox("📝 Kèm tóm tắt từng chương", value=True, key=f"na_d_ic_{na_proj}")
                            with col_sopt3:
                                na_dir_sum_pos = st.radio("Vị trí phần tóm tắt:", ["Trước các chương (đầu sách)", "Sau các chương (cuối sách)"], key=f"na_d_sp_{na_proj}")

                        if 'na_direct_epub_bytes' not in st.session_state:
                            found_ex = na_find_existing_epub(na_proj, na_cfg.get('title'))
                            if found_ex:
                                existing_epub_path, existing_fname = found_ex
                                try:
                                    with open(existing_epub_path, 'rb') as _f_ex:
                                        _ex_bytes = _f_ex.read()
                                    _ex_info = na_save_and_get_epub_download_info(existing_fname, _ex_bytes)
                                    st.info(f"📁 **Đã có file EPUB đóng gói sẵn**: `{existing_fname}` ({len(_ex_bytes)/(1024*1024):.2f} MB)")
                                    render_epub_download_box(existing_fname, _ex_bytes, _ex_info, key_prefix="na_existing_epub")
                                    st.markdown("<hr style='margin:12px 0; border:none; border-top:1px dashed rgba(0,0,0,0.15);'>", unsafe_allow_html=True)
                                except Exception:
                                    pass

                        if st.button(f"⚡ Đóng Gói {len(na_tr_chs)} Chương Dịch Sang EPUB", key="na_direct_epub_btn", type="primary"):
                            with st.spinner("Đang đóng gói file EPUB..."):
                                try:
                                    from epub_generator import create_epub, parse_translation_md_for_epub

                                    # Save updated author or description to config if modified
                                    if na_dir_author.strip() != na_cfg.get('author', '') or na_dir_desc.strip() != na_cfg.get('description', ''):
                                        na_cfg['author'] = na_dir_author.strip()
                                        na_cfg['description'] = na_dir_desc.strip()
                                        na_save_config(na_proj, na_cfg)

                                    na_crawled_list = []
                                    for ch in na_tr_chs:
                                        ch_dir = na_chapter_dir(na_proj, ch)
                                        tp = os.path.join(ch_dir, 'translation.md')
                                        meta_p = os.path.join(ch_dir, 'meta.json')
                                        na_crawled_list.append(parse_translation_md_for_epub(tp, ch, meta_p))

                                    final_desc = na_dir_desc.strip() or f"Truyện dịch AI bởi Novel Agent. Tổng số chương: {len(na_crawled_list)}."

                                    # Prepare separate summaries
                                    story_sum_val = None
                                    ch_sums_val = []
                                    if na_dir_inc_sum:
                                        if na_dir_inc_story_sum:
                                            story_sum_val = na_get_story_summary(na_proj)
                                        if na_dir_inc_ch_sum:
                                            for ch in na_tr_chs:
                                                s = na_get_chapter_summary(na_proj, ch)
                                                if s:
                                                    meta = na_load_json(os.path.join(na_chapter_dir(na_proj, ch), 'meta.json'), {})
                                                    ch_title = meta.get('title') or f"Chương {ch}"
                                                    ch_sums_val.append({"chapter_id": ch, "title": ch_title, "summary": s})

                                    pos_code = "before_chapters" if "Trước" in na_dir_sum_pos else "after_chapters"

                                    direct_epub_bytes = create_epub(
                                        title=na_cfg.get('title', na_proj),
                                        author=na_dir_author.strip() or "AI Novel Agent / Rin Translation",
                                        chapters=na_crawled_list,
                                        description=final_desc,
                                        language="vi",
                                        story_summary=story_sum_val,
                                        chapter_summaries=ch_sums_val,
                                        summary_position=pos_code,
                                        include_summary=na_dir_inc_summary if 'na_dir_inc_summary' in locals() else na_dir_inc_sum
                                    )
                                    st.session_state['na_direct_epub_bytes'] = direct_epub_bytes
                                    fname = f"{na_slugify(na_cfg.get('title', na_proj))}.epub"
                                    st.session_state['na_direct_epub_filename'] = fname
                                    st.session_state['na_direct_epub_info'] = na_save_and_get_epub_download_info(fname, direct_epub_bytes)
                                    st.success("🎉 Đã đóng gói EPUB thành công (kèm Văn Án & Phần Tóm Tắt Tách Biệt)!")
                                except Exception as _ex_ep:
                                    st.error(f"❌ Lỗi đóng gói EPUB: {_ex_ep}")

                        if 'na_direct_epub_bytes' in st.session_state:
                            nd_bytes = st.session_state['na_direct_epub_bytes']
                            nd_fname = st.session_state.get('na_direct_epub_filename', 'novel.epub')
                            nd_info = st.session_state.get('na_direct_epub_info')
                            render_epub_download_box(nd_fname, nd_bytes, nd_info, key_prefix="na_direct_epub")

        # ===================== SUB-TAB 5: NOVEL SUMMARIES =====================
        if active_view == NA_VIEWS[6]:
            st.markdown("### 📝 Tóm Tắt Truyện & Cốt Truyện (Novel Summarizer)")
            st.caption(
                "Quản lý bản tóm tắt cốt truyện tổng thể và diễn biến từng chương. "
                "Khi xuất file EPUB, các phần tóm tắt này sẽ được đóng gói thành các trang chuyên mục riêng biệt, "
                "hoàn toàn tách rời nội dung chương truyện (không bị xen kẽ vào các đoạn dịch)."
            )
            na_proj = _na_require_project()
            if na_proj:
                na_cfg = na_load_config(na_proj)
                all_chs = na_list_chapters(na_proj)
                tr_chs = [
                    ch for ch in all_chs
                    if os.path.exists(os.path.join(na_chapter_dir(na_proj, ch), 'translation.md'))
                ]
                chs_with_sum = [ch for ch in all_chs if na_get_chapter_summary(na_proj, ch)]

                col_st1, col_st2, col_st3 = st.columns([2, 1, 1])
                with col_st1:
                    sum_model = st.selectbox(
                        "Model AI tóm tắt:",
                        [
                            # "gemini-2.5-flash",
                            "gemini-3.5-flash-lite",
                            "gemini-2.5-pro",
                            "gemini-1.5-flash",
                            "gemini-1.5-pro",
                        ],
                        key=f"na_sum_model_{na_proj}"
                    )
                with col_st2:
                    st.metric("Chương đã dịch", f"{len(tr_chs)} / {len(all_chs)}")
                with col_st3:
                    st.metric("Chương có tóm tắt", f"{len(chs_with_sum)} / {len(all_chs)}")

                st.divider()

                # KHỐI 1: TÓM TẮT TOÀN BỘ CỐT TRUYỆN
                st.markdown("#### 📖 1. Tóm Tắt Toàn Bộ Cốt Truyện (Overall Story Recap)")
                st.caption("Bản tóm tắt tổng quan bối cảnh, sự kiện trọng tâm và bước ngoặt xuyên suốt của truyện. Được đưa thành trang 'Tóm Tắt Cốt Truyện' riêng biệt trong EPUB.")

                curr_story_sum = na_get_story_summary(na_proj)

                col_btn_ss1, col_btn_ss2 = st.columns([2, 3])
                with col_btn_ss1:
                    if st.button("🤖 AI Tự Động Tạo Tóm Tắt Cốt Truyện", key=f"btn_gen_story_sum_{na_proj}", type="primary"):
                        with st.spinner("AI đang phân tích văn án và các chương để tổng hợp cốt truyện..."):
                            try:
                                res_story_sum = na_generate_story_summary(na_proj, model=sum_model)
                                st.success("✅ Đã tạo và lưu Tóm Tắt Toàn Bộ Cốt Truyện thành công!")
                                st.rerun()
                            except Exception as _ex:
                                st.error(f"❌ Lỗi tạo tóm tắt cốt truyện: {_ex}")

                story_sum_input = st.text_area(
                    "Nội dung tóm tắt toàn bộ cốt truyện:",
                    value=curr_story_sum,
                    height=180,
                    placeholder="VD: Nhập hoặc để AI tạo tóm tắt toàn bộ bối cảnh, nhân vật chính và diễn biến câu chuyện...",
                    key=f"na_story_sum_txt_{na_proj}"
                )
                if st.button("💾 Lưu Nội Dung Tóm Tắt Cốt Truyện", key=f"btn_save_story_sum_{na_proj}"):
                    na_save_story_summary(na_proj, story_sum_input)
                    st.success("💾 Đã lưu tóm tắt cốt truyện thành công!")
                    st.rerun()

                st.divider()

                # KHỐI 2: TÓM TẮT DIỄN BIẾN TỪNG CHƯƠNG
                st.markdown("#### 📝 2. Tóm Tắt Diễn Biến Từng Chương")
                st.caption("Tóm tắt ngắn gọn diễn biến từng chương. Khi xuất EPUB, mục này sẽ được tạo thành trang 'Tóm Tắt Các Chương' độc lập.")

                if not all_chs:
                    st.info("Chưa có chương nào trong dự án.")
                else:
                    col_b_sum1, col_b_sum2 = st.columns([3, 2])
                    with col_b_sum1:
                        target_batch_list = tr_chs if tr_chs else all_chs
                        btn_batch_sum = st.button(
                            f"⚡ AI Tự Động Tóm Tắt Tất Cả Các Chương ({len(target_batch_list)} chương)",
                            key=f"btn_batch_sum_{na_proj}"
                        )
                    with col_b_sum2:
                        skip_existing_sum = st.checkbox(
                            "Bỏ qua các chương đã có tóm tắt",
                            value=True,
                            key=f"na_skip_exist_sum_{na_proj}"
                        )

                    if btn_batch_sum:
                        target_chs_to_sum = [
                            ch for ch in target_batch_list
                            if not (skip_existing_sum and na_get_chapter_summary(na_proj, ch))
                        ]
                        if not target_chs_to_sum:
                            st.info("Tất cả các chương đã có tóm tắt!")
                        else:
                            p_bar = st.progress(0)
                            stat_txt = st.empty()
                            cnt_ok = 0
                            for idx_s, ch in enumerate(target_chs_to_sum):
                                stat_txt.text(f"Đang tóm tắt [{idx_s+1}/{len(target_chs_to_sum)}]: {ch}...")
                                try:
                                    na_generate_chapter_summary(na_proj, ch, model=sum_model)
                                    cnt_ok += 1
                                except Exception as _err:
                                    st.warning(f"Lỗi tóm tắt {ch}: {_err}")
                                p_bar.progress((idx_s + 1) / len(target_chs_to_sum))
                            stat_txt.empty()
                            p_bar.empty()
                            st.success(f"🎉 Đã hoàn tất tạo tóm tắt cho **{cnt_ok}** chương!")
                            st.rerun()

                    # Chapter List with Expanders
                    for ch in all_chs:
                        ch_sum = na_get_chapter_summary(na_proj, ch)
                        meta = na_load_json(os.path.join(na_chapter_dir(na_proj, ch), 'meta.json'), {})
                        ch_title = meta.get('title') or ch
                        has_trans = os.path.exists(os.path.join(na_chapter_dir(na_proj, ch), 'translation.md'))

                        icon = "✅" if ch_sum else "⬜"
                        status_label = f"{icon} {ch_title}"
                        if ch_sum:
                            status_label += f" · ({len(ch_sum.split())} từ)"
                        if not has_trans:
                            status_label += " · (Chưa dịch)"

                        with st.expander(status_label, expanded=False):
                            if ch_sum:
                                st.markdown(f"**Nội dung tóm tắt hiện tại:**\n\n{ch_sum}")
                            else:
                                st.caption("Chương này chưa có tóm tắt.")

                            col_e1, col_e2 = st.columns([1, 2])
                            with col_e1:
                                if st.button(f"🤖 Tạo lại tóm tắt", key=f"btn_regen_sum_{ch}_{na_proj}"):
                                    with st.spinner(f"Đang tóm tắt {ch}..."):
                                        try:
                                            new_s = na_generate_chapter_summary(na_proj, ch, model=sum_model)
                                            st.success(f"✅ Đã tóm tắt thành công!")
                                            st.rerun()
                                        except Exception as _ex:
                                            st.error(f"Lỗi: {_ex}")

                            edit_ch_sum = st.text_area(
                                "Chỉnh sửa tóm tắt:",
                                value=ch_sum,
                                height=100,
                                key=f"txt_sum_{ch}_{na_proj}"
                            )
                            if st.button("💾 Lưu Tóm Tắt Chương", key=f"btn_save_ch_sum_{ch}_{na_proj}"):
                                na_save_chapter_summary(na_proj, ch, edit_ch_sum)
                                st.success("Đã lưu!")
                                st.rerun()

                st.divider()

                # KHỐI 3: ĐÓNG GÓI EPUB TRỰC TIẾP
                st.markdown("#### 📚 3. Đóng Gói EPUB Kèm Phần Tóm Tắt Riêng Biệt")
                st.caption(
                    "Xuất file EPUB với các trang tóm tắt riêng biệt. "
                    "Nội dung bản dịch của từng chương được giữ nguyên vẹn 100% không bị chèn hay xen kẽ văn bản tóm tắt."
                )
                if not tr_chs:
                    st.info("Chưa có chương nào đã dịch để xuất EPUB.")
                else:
                    col_ep_a, col_ep_b = st.columns(2)
                    with col_ep_a:
                        sum_epub_author = st.text_input("Tác giả / Nguồn:", value=na_cfg.get('author', 'Web Novel / Rin Translation'), key=f"sum_ep_author_{na_proj}")
                    with col_ep_b:
                        sum_epub_desc = st.text_area("Văn án:", value=na_cfg.get('description', ''), height=70, key=f"sum_ep_desc_{na_proj}")

                    col_ep_opt1, col_ep_opt2, col_ep_opt3 = st.columns(3)
                    with col_ep_opt1:
                        sum_ep_inc_story = st.checkbox("📖 Kèm tóm tắt cốt truyện", value=bool(curr_story_sum), key=f"sep_story_{na_proj}")
                    with col_ep_opt2:
                        sum_ep_inc_chs = st.checkbox("📝 Kèm tóm tắt từng chương", value=bool(chs_with_sum), key=f"sep_chs_{na_proj}")
                    with col_ep_opt3:
                        sum_ep_pos = st.radio("Vị trí tóm tắt trong EPUB:", ["Trước các chương (đầu sách)", "Sau các chương (cuối sách)"], key=f"sep_pos_{na_proj}")

                    if st.button("🚀 Đóng Gói File EPUB Ngay", key=f"btn_make_sum_epub_{na_proj}", type="primary"):
                        with st.spinner("Đang đóng gói file EPUB kèm các phần tóm tắt tách biệt..."):
                            try:
                                from epub_generator import create_epub, parse_translation_md_for_epub
                                epub_ch_list = []
                                for ch in tr_chs:
                                    ch_dir = na_chapter_dir(na_proj, ch)
                                    tp = os.path.join(ch_dir, 'translation.md')
                                    meta_p = os.path.join(ch_dir, 'meta.json')
                                    epub_ch_list.append(parse_translation_md_for_epub(tp, ch, meta_p))

                                s_sum_data = na_get_story_summary(na_proj) if sum_ep_inc_story else None
                                ch_sum_data = []
                                if sum_ep_inc_chs:
                                    for ch in tr_chs:
                                        s = na_get_chapter_summary(na_proj, ch)
                                        if s:
                                            meta = na_load_json(os.path.join(na_chapter_dir(na_proj, ch), 'meta.json'), {})
                                            ch_title = meta.get('title_vi') or meta.get('title') or f"Chương {ch}"
                                            ch_sum_data.append({"chapter_id": ch, "title": ch_title, "summary": s})

                                p_code = "before_chapters" if "Trước" in sum_ep_pos else "after_chapters"

                                ep_bytes = create_epub(
                                    title=na_cfg.get('title', na_proj),
                                    author=sum_epub_author.strip() or "AI Novel Agent / Rin Translation",
                                    chapters=epub_ch_list,
                                    description=sum_epub_desc.strip(),
                                    language="vi",
                                    story_summary=s_sum_data,
                                    chapter_summaries=ch_sum_data,
                                    summary_position=p_code,
                                    include_summary=True
                                )
                                fname = f"{na_slugify(na_cfg.get('title', na_proj))}.epub"
                                st.session_state['na_direct_epub_bytes'] = ep_bytes
                                st.session_state['na_direct_epub_filename'] = fname
                                st.session_state['na_direct_epub_info'] = na_save_and_get_epub_download_info(fname, ep_bytes)
                                st.success("🎉 Đã đóng gói file EPUB thành công!")
                                st.rerun()
                            except Exception as _ex:
                                st.error(f"Lỗi đóng gói: {_ex}")

        # ===================== SUB-TAB 6: MEMORY =====================
        if active_view == NA_VIEWS[7]:
            st.markdown("### 🧠 Novel Memory")
            na_proj = _na_require_project()
            if na_proj:
                na_cfg = na_load_config(na_proj)
                memory_v = na_load_memory(na_proj)

                translated_chs_mem = [
                    ch for ch in na_list_chapters(na_proj)
                    if os.path.exists(os.path.join(na_chapter_dir(na_proj, ch), 'translation.md'))
                ]
                unsynced_chs_mem = [
                    ch for ch in translated_chs_mem
                    if not os.path.exists(os.path.join(na_chapter_dir(na_proj, ch), 'memory_synced.json'))
                ]

                col_sm1, col_sm2 = st.columns([3, 1])
                with col_sm1:
                    force_resync = st.checkbox(
                        "⚡ Bắt buộc quét lại tất cả các chương (Force Re-sync)",
                        key="na_force_resync_mem",
                        help="Bật tùy chọn này để AI quét lại toàn bộ các chương đã dịch nhằm cập nhật tên Hán-Việt & thông tin mới vào Memory"
                    )
                    target_chs_mem = translated_chs_mem if force_resync else unsynced_chs_mem
                    if force_resync:
                        st.caption(f"Project **{na_cfg.get('title', na_proj)}** sẽ quét lại toàn bộ **{len(translated_chs_mem)}** chương đã dịch.")
                    elif unsynced_chs_mem:
                        st.caption(f"Project **{na_cfg.get('title', na_proj)}** có **{len(translated_chs_mem)}** chương đã dịch (**{len(unsynced_chs_mem)}** chưa sync memory).")
                    else:
                        st.caption(f"Project **{na_cfg.get('title', na_proj)}** có **{len(translated_chs_mem)}** chương đã dịch (Tất cả đã sync memory ✅).")
                with col_sm2:
                    if force_resync:
                        sync_btn_label = f"🔥 Force Sync ({len(translated_chs_mem)} chap)"
                    else:
                        sync_btn_label = f"🔄 Sync Memory ({len(unsynced_chs_mem)} chưa sync)" if unsynced_chs_mem else "✅ Đã Sync Hết"

                    if st.button(sync_btn_label, key="na_sync_all_mem_btn", use_container_width=True, disabled=len(target_chs_mem) == 0, help="Quét tự động các chương để nạp Nhân vật, Xưng hô & Tên Hán-Việt vào Memory"):
                        if not target_chs_mem:
                            st.info("Không có chương nào để sync memory!")
                        else:
                            with st.status(f"🧠 Đang quét & nạp Memory từ {len(target_chs_mem)} chương...", expanded=True) as sync_st:
                                sync_bar = st.progress(0)
                                for idx, ch_id in enumerate(target_chs_mem):
                                    sync_st.write(f"📖 [{idx+1}/{len(target_chs_mem)}] Đang quét `{ch_id}`...")
                                    tp = os.path.join(na_chapter_dir(na_proj, ch_id), 'translation.md')
                                    with open(tp, 'r', encoding='utf-8') as _f:
                                        full_md = _f.read()
                                    body = re.sub(r'^---[\s\S]*?---\s*', '', full_md, count=1).strip()
                                    ana_path = os.path.join(na_chapter_dir(na_proj, ch_id), 'analysis.json')
                                    ana_d = na_load_json(ana_path, {})
                                    na_auto_update_memory_for_chapter(na_proj, ch_id, body, ana_d)
                                    sync_bar.progress((idx + 1) / len(target_chs_mem))
                                sync_st.update(label=f"✅ Đã quét & nạp Memory thành công từ {len(target_chs_mem)} chương!", state="complete")
                                st.balloons()
                                st.rerun()

                mem_tabs = st.tabs(["🧑 Nhân vật", "📖 Glossary", "📅 Timeline", "🤝 Ma Trận Xưng Hô & Quan Hệ", "📊 Arc Summary", "⚙️ Cấu hình Project"])

                with mem_tabs[0]:
                    chars = memory_v.get('characters', [])
                    if not chars:
                        st.info("Chưa có nhân vật nào trong memory. Dịch một chapter và bấm 'Accept & Update Memory'.")
                    else:
                        st.caption(f"{len(chars)} nhân vật")
                        import pandas as pd
                        char_df = pd.DataFrame([{
                            'Tên': c.get('name','') if isinstance(c, dict) else str(c),
                            'Tên Hán-Việt': c.get('hanviet_name','') if isinstance(c, dict) else '',
                            'Giới tính': c.get('gender','') if isinstance(c, dict) else '',
                            'Bí danh': ', '.join(c.get('aliases', [])) if isinstance(c, dict) and isinstance(c.get('aliases'), list) else '',
                            'Xưng hô': c.get('honorifics','') if isinstance(c, dict) else '',
                            'Phong cách': c.get('speech_style','') if isinstance(c, dict) else '',
                            'Ghi chú': c.get('notes','') if isinstance(c, dict) else ''
                        } for c in chars])
                        edited_chars = st.data_editor(char_df, use_container_width=True,
                                                       num_rows="dynamic", key="na_mem_chars")
                        if st.button("💾 Lưu Nhân vật", key="na_save_chars"):
                            new_chars = []
                            for _, row in edited_chars.iterrows():
                                new_chars.append({
                                    'name': row['Tên'],
                                    'hanviet_name': str(row.get('Tên Hán-Việt', '')).strip(),
                                    'gender': row['Giới tính'],
                                    'aliases': [a.strip() for a in str(row['Bí danh']).split(',') if a.strip()],
                                    'honorifics': row['Xưng hô'],
                                    'speech_style': row['Phong cách'],
                                    'notes': row['Ghi chú']
                                })
                            memory_v['characters'] = new_chars
                            na_save_memory(na_proj, memory_v)
                            st.success("✅ Đã lưu!")

                with mem_tabs[1]:
                    glossary_v = memory_v.get('glossary', [])
                    if not glossary_v:
                        st.info("Chưa có thuật ngữ nào. Dịch chapter và bấm 'Accept & Update Memory'.")
                    else:
                        st.caption(f"{len(glossary_v)} thuật ngữ")
                        import pandas as pd
                        gl_df = pd.DataFrame([{
                            'Gốc': g.get('original','') if isinstance(g, dict) else str(g),
                            'Dịch': g.get('translation','') if isinstance(g, dict) else '',
                            'Hán-Việt': g.get('hanviet','') if isinstance(g, dict) else '',
                            'Loại': g.get('category','') if isinstance(g, dict) else '',
                            'Confidence': f"{int(g.get('confidence',0)*100)}%" if isinstance(g, dict) else '100%',
                            'Approved': g.get('approved', False) if isinstance(g, dict) else True,
                            'Lần đầu thấy': g.get('chapter_first_seen','') if isinstance(g, dict) else '',
                            'Ghi chú': g.get('notes','') if isinstance(g, dict) else ''
                        } for g in glossary_v])
                        edited_gl = st.data_editor(gl_df, use_container_width=True,
                                                    num_rows="dynamic", key="na_mem_gl")
                        if st.button("💾 Lưu Glossary", key="na_save_gl"):
                            new_gl = []
                            for _, row in edited_gl.iterrows():
                                try:
                                    conf_val = float(str(row['Confidence']).replace('%','').strip()) / 100
                                except Exception:
                                    conf_val = 0.9
                                new_gl.append({
                                    'original': row['Gốc'],
                                    'translation': row['Dịch'],
                                    'hanviet': str(row.get('Hán-Việt', '')).strip(),
                                    'category': row['Loại'],
                                    'confidence': conf_val,
                                    'approved': bool(row['Approved']),
                                    'chapter_first_seen': row['Lần đầu thấy'],
                                    'notes': row['Ghi chú']
                                })
                            memory_v['glossary'] = new_gl
                            na_save_memory(na_proj, memory_v)
                            st.success("✅ Đã lưu!")
                        # Download as MD
                        if st.button("⬇️ Xuất Glossary (.md)", key="na_dl_gl"):
                            lines = ["# Project Glossary\n"]
                            for g in glossary_v:
                                if isinstance(g, dict):
                                    lines.append(f"- {g.get('original','')} → {g.get('translation','')} [{g.get('category','')}]")
                                else:
                                    lines.append(f"- {str(g)}")
                            st.download_button(
                                "Tải về", '\n'.join(lines),
                                f"{na_proj}_glossary.md", "text/markdown",
                                key="na_dl_gl_btn"
                            )

                with mem_tabs[2]:
                    timeline_v = memory_v.get('timeline', [])
                    if not timeline_v:
                        st.info("Chưa có sự kiện nào trong timeline.")
                    else:
                        st.caption(f"{len(timeline_v)} sự kiện")
                        import pandas as pd
                        tl_df = pd.DataFrame([{
                            'Chapter': t.get('chapter_id','') if isinstance(t, dict) else '',
                            'Sự kiện': (t.get('event') or ('; '.join(t.get('events', [])) if isinstance(t.get('events'), list) else t.get('events', '')) or '') if isinstance(t, dict) else str(t)
                        } for t in timeline_v])
                        edited_tl = st.data_editor(tl_df, use_container_width=True,
                                                    num_rows="dynamic", key="na_mem_tl")
                        if st.button("💾 Lưu Timeline", key="na_save_tl"):
                            new_tl = [{'chapter_id': row['Chapter'], 'event': row['Sự kiện']}
                                       for _, row in edited_tl.iterrows()]
                            memory_v['timeline'] = new_tl
                            na_save_memory(na_proj, memory_v)
                            st.success("✅ Đã lưu!")

                # ===================== MEMORY TAB 3: MA TRẬN XƯNG HÔ & QUAN HỆ =====================
                with mem_tabs[3]:
                    st.markdown("""
                    <div style='margin-bottom:0.8rem;'>
                      <h3 style='margin:0;color:#2D2A26;font-size:1.3rem;'>🤝 Ma Trận Xưng Hô Đối Thoại 2 Chiều (Interactive Address Matrix)</h3>
                      <span style='color:#6B7280;font-size:0.88rem;'>
                        Thiết lập và kiểm soát hệ quy chiếu xưng hô 2 chiều (A ↔ B) giữa tất cả nhân vật. Đường chéo chính là Đại từ ngôi 3 trong văn trần thuật.
                      </span>
                    </div>
                    """, unsafe_allow_html=True)

                    mat_data = na_get_address_matrix_data(na_proj)
                    mat_chars = mat_data['characters']
                    mat_matrix = mat_data['matrix']
                    mat_status = mat_data['pair_status']

                    rel_view_mode = st.radio(
                        "Chế độ hiển thị phân hệ xưng hô:",
                        ["🤝 Ma Trận 2 Chiều (NxN)", "⚡ Chỉnh Sửa Nhanh & Preset Cặp", "🕸️ Biểu Đồ Mạng Lưới (Vis.js)", "📄 Dạng Bảng Thô"],
                        horizontal=True,
                        key="na_rel_main_view_mode"
                    )

                    # --- VIEW 1: MA TRẬN 2 CHIỀU (NxN) ---
                    if rel_view_mode == "🤝 Ma Trận 2 Chiều (NxN)":
                        if not mat_chars:
                            st.info("💡 Chưa có nhân vật nào trong Memory. Hãy thêm nhân vật ở tab **🧑 Nhân vật** hoặc chạy phân tích chương ở tab **🔬 Analyze**.")
                        else:
                            total_c = len(mat_chars)
                            n_complete = sum(1 for (k1, k2), s in mat_status.items() if s == 'complete') // 2
                            n_oneway = sum(1 for (k1, k2), s in mat_status.items() if s == 'one_way')

                            col_ms1, col_ms2, col_ms3 = st.columns(3)
                            with col_ms1:
                                st.metric("Số Nhân Vật Ghi Nhận", f"{total_c} nhân vật")
                            with col_ms2:
                                st.metric("Cặp Xưng Hô 2 Chiều Đầy Đủ", f"{n_complete} cặp 🟢", help="Cả 2 nhân vật đều đã có quy chuẩn xưng hô 2 chiều qua lại")
                            with col_ms3:
                                st.metric("Cặp Thiếu 1 Chiều", f"{n_oneway} chiều 🟡", help="Mới chỉ có 1 chiều (A gọi B nhưng chưa có B gọi A)")

                            char_display_options = [c['key_name'] for c in mat_chars]
                            default_selected_chars = char_display_options[:min(8, len(char_display_options))]

                            col_f_mat1, col_f_mat2 = st.columns([3, 1])
                            with col_f_mat1:
                                selected_mat_chars = st.multiselect(
                                    "Chọn các nhân vật hiển thị trong ma trận (Tối đa 10 nhân vật để bảng vừa mắt):",
                                    char_display_options,
                                    default=default_selected_chars,
                                    key="na_mat_char_filter"
                                )
                            with col_f_mat2:
                                if st.button("Chọn 8 nhân vật đầu", key="na_btn_reset_mat_sel"):
                                    st.session_state['na_mat_char_filter'] = default_selected_chars
                                    st.rerun()

                            active_chars = [c for c in mat_chars if c['key_name'] in selected_mat_chars]

                            if not active_chars:
                                st.warning("Vui lòng chọn ít nhất 1 nhân vật để xem ma trận.")
                            else:
                                table_html = """
                                <div style='overflow-x:auto;margin-top:0.6rem;margin-bottom:1.2rem;border:1px solid #E5E7EB;border-radius:10px;box-shadow:0 1px 3px rgba(0,0,0,0.04);'>
                                <table style='width:100%;border-collapse:collapse;font-size:0.86rem;font-family:sans-serif;'>
                                  <thead>
                                    <tr style='background:#F8FAFC;border-bottom:2px solid #CBD5E1;'>
                                      <th style='padding:10px 12px;text-align:left;color:#475569;font-weight:700;border-right:2px solid #CBD5E1;min-width:160px;'>
                                        Người xưng (A) \\<br/>Người nghe (B)
                                      </th>
                                """
                                for c in active_chars:
                                    role_snip = f"<br/><span style='font-size:0.75rem;font-weight:normal;color:#64748B;'>{c['role'][:16]}</span>" if c.get('role') else ""
                                    table_html += f"""
                                      <th style='padding:10px 12px;text-align:center;color:#1E293B;font-weight:700;border-right:1px solid #E2E8F0;min-width:140px;'>
                                        {c['key_name']}{role_snip}
                                      </th>
                                    """
                                table_html += """
                                    </tr>
                                  </thead>
                                  <tbody>
                                """

                                for r_idx, c1 in enumerate(active_chars):
                                    k1 = c1['key_name']
                                    gender_snip = f"<br/><span style='font-size:0.75rem;color:#64748B;'>({c1['gender']})</span>" if c1.get('gender') else ""
                                    table_html += f"""
                                    <tr style='border-bottom:1px solid #E2E8F0;background:{'#FAFAFA' if r_idx % 2 == 1 else '#FFFFFF'};'>
                                      <td style='padding:9px 12px;font-weight:700;color:#1E293B;border-right:2px solid #CBD5E1;'>
                                        {k1}{gender_snip}
                                      </td>
                                    """
                                    for c2 in active_chars:
                                        k2 = c2['key_name']
                                        if k1 == k2:
                                            pron = c1['pronoun']
                                            table_html += f"""
                                              <td style='padding:8px 10px;text-align:center;background:#F1F5F9;border-right:1px solid #E2E8F0;'>
                                                <span style='font-size:0.75rem;color:#64748B;display:block;'>👤 Ngôi 3 văn kể</span>
                                                <b style='color:#0F172A;font-size:0.95rem;background:#E2E8F0;padding:2px 8px;border-radius:4px;'>{pron}</b>
                                              </td>
                                            """
                                        else:
                                            addr = mat_matrix.get(k1, {}).get(k2, '')
                                            status = mat_status.get((k1, k2), 'empty')
                                            
                                            if status == 'complete':
                                                bg = "#ECFDF5"
                                                b_color = "#10B981"
                                                txt_color = "#065F46"
                                                badge_html = f"<div style='background:{bg};border:1px solid {b_color};border-radius:6px;padding:4px 6px;'><span style='color:{txt_color};font-weight:600;'>🟢 {addr}</span></div>"
                                            elif status == 'one_way':
                                                if addr:
                                                    bg = "#FFFBEB"
                                                    b_color = "#F59E0B"
                                                    txt_color = "#92400E"
                                                    badge_html = f"<div style='background:{bg};border:1px solid {b_color};border-radius:6px;padding:4px 6px;'><span style='color:{txt_color};font-weight:600;'>🟡 {addr}</span><br/><span style='font-size:0.72rem;color:#B45309;'>⚠️ Thiếu chiều về</span></div>"
                                                else:
                                                    reverse_addr = mat_matrix.get(k2, {}).get(k1, '')
                                                    bg = "#FEF2F2"
                                                    b_color = "#FCA5A5"
                                                    badge_html = f"<div style='background:{bg};border:1px dashed {b_color};border-radius:6px;padding:4px 6px;'><span style='font-size:0.75rem;color:#991B1B;'>Chưa đặt chiều này</span><br/><span style='font-size:0.72rem;color:#64748B;'>(Chiều về: {reverse_addr})</span></div>"
                                            else:
                                                badge_html = "<span style='color:#9CA3AF;font-size:0.8rem;'>⚪ Chưa đặt</span>"

                                            table_html += f"""
                                              <td style='padding:8px 10px;text-align:center;border-right:1px solid #E2E8F0;'>
                                                {badge_html}
                                              </td>
                                            """
                                    table_html += "</tr>"

                                table_html += """
                                  </tbody>
                                </table>
                                </div>
                                """
                                clean_table_html = "\n".join(line.strip() for line in table_html.splitlines())
                                st.markdown(clean_table_html, unsafe_allow_html=True)

                                legend_html = (
                                    "<div style='font-size:0.82rem;color:#6B7280;margin-bottom:0.8rem;'>"
                                    "<b>Chú thích màu:</b> "
                                    "<span style='background:#ECFDF5;border:1px solid #10B981;color:#065F46;padding:2px 8px;border-radius:4px;font-weight:600;margin-right:8px;'>🟢 Đã chốt đủ 2 chiều</span>"
                                    "<span style='background:#FFFBEB;border:1px solid #F59E0B;color:#92400E;padding:2px 8px;border-radius:4px;font-weight:600;margin-right:8px;'>🟡 Mới có 1 chiều (Cần bổ sung)</span>"
                                    "<span style='background:#F1F5F9;color:#334155;padding:2px 8px;border-radius:4px;margin-right:8px;'>👤 Đường chéo: Đại từ ngôi 3 văn kể</span>"
                                    "</div>"
                                )
                                st.markdown(legend_html, unsafe_allow_html=True)

                    # --- VIEW 2: CHỈNH SỬA NHANH & PRESET CẶP ---
                    elif rel_view_mode == "⚡ Chỉnh Sửa Nhanh & Preset Cặp":
                        st.markdown("#### ⚡ Thiết Lập Cặp Xưng Hô 2 Chiều & Presets Thể Loại")
                        st.caption("Chọn 2 nhân vật, áp dụng nhanh mẫu xưng hô phổ biến theo thể loại tiểu thuyết và lưu đồng bộ tức thì.")

                        if len(mat_chars) < 2:
                            st.warning("Cần ít nhất 2 nhân vật trong Memory để thiết lập cặp xưng hô.")
                        else:
                            char_names_all = [c['key_name'] for c in mat_chars]
                            
                            col_sel1, col_sel2 = st.columns(2)
                            with col_sel1:
                                p_char_a = st.selectbox("Nhân vật A:", char_names_all, index=0, key="na_mat_pair_a")
                            with col_sel2:
                                p_char_b = st.selectbox("Nhân vật B:", char_names_all, index=min(1, len(char_names_all)-1), key="na_mat_pair_b")

                            if p_char_a == p_char_b:
                                st.warning("Vui lòng chọn 2 nhân vật khác nhau!")
                            else:
                                curr_a_to_b = mat_matrix.get(p_char_a, {}).get(p_char_b, '')
                                curr_b_to_a = mat_matrix.get(p_char_b, {}).get(p_char_a, '')

                                st.info(f"📍 **Trạng thái hiện tại:** [{p_char_a} → {p_char_b}: `{curr_a_to_b or 'Chưa đặt'}`] &nbsp;•&nbsp; [{p_char_b} → {p_char_a}: `{curr_b_to_a or 'Chưa đặt'}`]")

                                st.markdown("**Chọn nhanh Preset thể loại (1-Click điền mẫu):**")
                                pr_cols = st.columns(6)
                                with pr_cols[0]:
                                    if st.button("🏢 Công Sở", key="na_pr_office", use_container_width=True, help="Tôi - Anh ⟷ Tôi - Cậu"):
                                        st.session_state['na_inp_a_to_b'] = "xưng Tôi - gọi Anh"
                                        st.session_state['na_inp_b_to_a'] = "xưng Tôi - gọi Cậu"
                                with pr_cols[1]:
                                    if st.button("💑 Cặp Đôi", key="na_pr_couple", use_container_width=True, help="Anh - Em ⟷ Em - Anh"):
                                        st.session_state['na_inp_a_to_b'] = "xưng Anh - gọi Em"
                                        st.session_state['na_inp_b_to_a'] = "xưng Em - gọi Anh"
                                with pr_cols[2]:
                                    if st.button("⚔️ Huynh Đệ", key="na_pr_brothers", use_container_width=True, help="Huynh - Đệ ⟷ Đệ - Huynh"):
                                        st.session_state['na_inp_a_to_b'] = "xưng Huynh - gọi Đệ"
                                        st.session_state['na_inp_b_to_a'] = "xưng Đệ - gọi Huynh"
                                with pr_cols[3]:
                                    if st.button("📜 Sư Đồ", key="na_pr_master", use_container_width=True, help="Vi sư - Đồ nhi ⟷ Đồ nhi - Sư phụ"):
                                        st.session_state['na_inp_a_to_b'] = "xưng Vi sư - gọi Đồ nhi"
                                        st.session_state['na_inp_b_to_a'] = "xưng Đồ nhi - gọi Sư phụ"
                                with pr_cols[4]:
                                    if st.button("👑 Quân Thần", key="na_pr_monarch", use_container_width=True, help="Trẫm - Khanh ⟷ Vi thần - Hoàng thượng"):
                                        st.session_state['na_inp_a_to_b'] = "xưng Trẫm - gọi Khanh"
                                        st.session_state['na_inp_b_to_a'] = "xưng Vi thần - gọi Hoàng thượng"
                                with pr_cols[5]:
                                    if st.button("🤜 Đối Đầu", key="na_pr_rival", use_container_width=True, help="Ta - Ngươi ⟷ Ta - Ngươi"):
                                        st.session_state['na_inp_a_to_b'] = "xưng Ta - gọi Ngươi"
                                        st.session_state['na_inp_b_to_a'] = "xưng Ta - gọi Ngươi"

                                col_inp1, col_inp2 = st.columns(2)
                                with col_inp1:
                                    val_a_to_b = st.text_input(
                                        f"Chiều 1: {p_char_a} xưng hô với {p_char_b}:",
                                        value=st.session_state.get('na_inp_a_to_b', curr_a_to_b),
                                        placeholder="VD: xưng Tôi - gọi Anh (hoặc Tôi - Cậu)",
                                        key="na_inp_a_to_b"
                                    )
                                with col_inp2:
                                    val_b_to_a = st.text_input(
                                        f"Chiều 2: {p_char_b} xưng hô ngược lại với {p_char_a}:",
                                        value=st.session_state.get('na_inp_b_to_a', curr_b_to_a),
                                        placeholder="VD: xưng Tôi - gọi Cậu (hoặc Em - Anh)",
                                        key="na_inp_b_to_a"
                                    )

                                if st.button("💾 Lưu Cả 2 Chiều Vào Memory Dự Án", type="primary", use_container_width=True, key="na_btn_save_matrix_pair"):
                                    if val_a_to_b.strip() or val_b_to_a.strip():
                                        na_save_address_matrix_entry(na_proj, p_char_a, p_char_b, val_a_to_b, val_b_to_a)
                                        log_action("Novel Agent", f"Cập nhật ma trận xưng hô: [{p_char_a} ↔ {p_char_b}]")
                                        st.success(f"🎉 Đã lưu quy chuẩn xưng hô 2 chiều cho cặp **{p_char_a} ↔ {p_char_b}** thành công!")
                                        st.rerun()
                                    else:
                                        st.warning("Vui lòng nhập ít nhất 1 chiều xưng hô!")

                    # --- VIEW 3: BIỂU ĐỒ MẠNG LƯỚI (VIS.JS & GRAPHVIZ) ---
                    elif rel_view_mode == "🕸️ Biểu Đồ Mạng Lưới (Vis.js)":
                        st.markdown("#### 🕸️ Sơ Đồ Mạng Lưới Quan Hệ Nhân Vật")
                        saved_rels = memory_v.get('relationships', [])
                        if not saved_rels:
                            st.info("Chưa có quan hệ nào được lưu. Hãy thiết lập ở tab Ma Trận hoặc Chỉnh Sửa Nhanh.")
                        else:
                            st.caption("💡 *Kéo thả các nút nhân vật, cuộn chuột để Zoom in/out.*")
                            vis_nodes_dict = {}
                            vis_edges_list = []

                            for r in saved_rels:
                                a = str(r.get('Nhân vật A') or r.get('from', '')).strip()
                                b = str(r.get('Nhân vật B') or r.get('to', '')).strip()
                                lbl = str(r.get('Quan hệ') or r.get('address', '')).strip()
                                if a and b:
                                    for n in [a, b]:
                                        if n not in vis_nodes_dict:
                                            vis_nodes_dict[n] = {
                                                'id': n,
                                                'label': n,
                                                'shape': 'box',
                                                'margin': 10,
                                                'shadow': True,
                                                'color': {'background': '#F8FAFC', 'border': '#0D9488', 'highlight': {'background': '#CCFBF1', 'border': '#0F766E'}},
                                                'font': {'color': '#1E293B', 'size': 14, 'face': 'sans-serif', 'bold': True}
                                            }
                                    vis_edges_list.append({
                                        'from': a,
                                        'to': b,
                                        'label': lbl,
                                        'arrows': 'to',
                                        'color': {'color': '#64748B', 'highlight': '#0D9488'},
                                        'font': {'size': 11, 'align': 'horizontal', 'background': '#FFFFFF'},
                                        'smooth': {'type': 'curvedCW', 'roundness': 0.2}
                                    })

                            import json as _json
                            vis_nodes_json = _json.dumps(list(vis_nodes_dict.values()), ensure_ascii=False)
                            vis_edges_json = _json.dumps(vis_edges_list, ensure_ascii=False)

                            vis_html = f"""
                            <!DOCTYPE html>
                            <html>
                            <head>
                              <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
                              <style type="text/css">
                                #mynetwork {{
                                  width: 100%;
                                  height: 500px;
                                  border: 1px solid #CBD5E1;
                                  border-radius: 12px;
                                  background-color: #F8FAFC;
                                }}
                              </style>
                            </head>
                            <body>
                              <div id="mynetwork"></div>
                              <script type="text/javascript">
                                var nodes = new vis.DataSet({vis_nodes_json});
                                var edges = new vis.DataSet({vis_edges_json});
                                var container = document.getElementById('mynetwork');
                                var data = {{ nodes: nodes, edges: edges }};
                                var options = {{
                                  interaction: {{ hover: true, tooltipDelay: 200, zoomView: true }},
                                  physics: {{
                                    solver: 'forceAtlas2Based',
                                    forceAtlas2Based: {{
                                      gravitationalConstant: -60,
                                      centralGravity: 0.01,
                                      springLength: 130,
                                      springConstant: 0.08
                                    }},
                                    stabilization: {{ iterations: 150 }}
                                  }}
                                }};
                                var network = new vis.Network(container, data, options);
                              </script>
                            </body>
                            </html>
                            """
                            import streamlit.components.v1 as components
                            components.html(vis_html, height=520)

                    # --- VIEW 4: DẠNG BẢNG THÔ ---
                    elif rel_view_mode == "📄 Dạng Bảng Thô":
                        st.markdown("#### 📄 Dữ Liệu Quan Hệ Dạng Bảng Thô")
                        rels_raw = memory_v.get('relationships', [])
                        import pandas as _pd
                        rel_table_data = []
                        for r in rels_raw:
                            rel_table_data.append({
                                'Nhân vật A / From': r.get('Nhân vật A') or r.get('from', ''),
                                'Quan hệ / Xưng hô': r.get('Quan hệ') or r.get('address', ''),
                                'Nhân vật B / To': r.get('Nhân vật B') or r.get('to', ''),
                                'Ghi chú': r.get('Ghi chú') or r.get('pair', '')
                            })
                        rel_df = _pd.DataFrame(rel_table_data if rel_table_data else [], columns=['Nhân vật A / From', 'Quan hệ / Xưng hô', 'Nhân vật B / To', 'Ghi chú'])
                        edited_rel_raw = st.data_editor(rel_df, use_container_width=True, num_rows="dynamic", key="na_mem_rel_raw_editor")
                        if st.button("💾 Lưu Dữ Liệu Bảng Thô", key="na_save_raw_rel_btn"):
                            new_rels = []
                            for _, row in edited_rel_raw.iterrows():
                                if str(row.get('Nhân vật A / From', '')).strip() and str(row.get('Nhân vật B / To', '')).strip():
                                    new_rels.append({
                                        'from': str(row['Nhân vật A / From']).strip(),
                                        'to': str(row['Nhân vật B / To']).strip(),
                                        'pair': f"{str(row['Nhân vật A / From']).strip()} → {str(row['Nhân vật B / To']).strip()}",
                                        'address': str(row['Quan hệ / Xưng hô']).strip(),
                                        'notes': str(row.get('Ghi chú', '')).strip()
                                    })
                            memory_v['relationships'] = new_rels
                            na_save_memory(na_proj, memory_v)
                            st.success("✅ Đã lưu thành công dữ liệu bảng thô!")
                            st.rerun()

                # ===================== MEMORY TAB 4: ARC SUMMARY =====================
                with mem_tabs[4]:
                    st.markdown("### 📊 Arc Summary Generator")
                    st.caption(
                        "Tạo tóm tắt cho nhiều chương liên tiếp (Arc/Volume). "
                        "Giúp AI trong các chương sau có ngữ cảnh tổng quan mà không cần nạp từng chương."
                    )
                    chapters_arc = na_list_chapters(na_proj)
                    arcs_path = os.path.join(na_project_dir(na_proj), 'memory', 'arcs.json')
                    existing_arcs = na_load_json(arcs_path, [])

                    if not chapters_arc:
                        st.info("Chưa có chapter nào.")
                    else:
                        col_arc1, col_arc2 = st.columns(2)
                        with col_arc1:
                            arc_name = st.text_input("Tên Arc/Volume",
                                                      placeholder="VD: Volume 1 — Khởi Đầu",
                                                      key="na_arc_name")
                        with col_arc2:
                            chapters_with_summary = [
                                ch for ch in chapters_arc
                                if os.path.exists(os.path.join(na_chapter_dir(na_proj, ch), 'summary.json'))
                            ]
                            arc_chapters = st.multiselect(
                                "Chọn các chương thuộc Arc:",
                                chapters_arc,
                                default=chapters_with_summary,
                                key="na_arc_chs"
                            )

                        if st.button("📊 Tạo Arc Summary", type="primary", key="na_gen_arc",
                                      disabled=not arc_name or not arc_chapters):
                            # Gather chapter summaries
                            ch_summaries = []
                            for ch in arc_chapters:
                                s = na_load_json(
                                    os.path.join(na_chapter_dir(na_proj, ch), 'summary.json'), {}
                                )
                                if s.get('summary'):
                                    ch_summaries.append(f"**{ch}**: {s['summary']}")
                                else:
                                    ch_summaries.append(f"**{ch}**: (chưa có summary)")

                            if not any('summary' in s for s in
                                       [na_load_json(os.path.join(na_chapter_dir(na_proj, ch), 'summary.json'), {})
                                        for ch in arc_chapters]):
                                st.warning(
                                    "⚠️ Chưa có chapter summary nào. "
                                    "Dịch chapter và bấm 'Accept & Update Memory' để tạo summary."
                                )
                            else:
                                sys_arc = (
                                    "You are a novel editor creating an arc summary for a novel translation project.\n"
                                    "Based on the provided chapter summaries, write a comprehensive arc summary that:\n"
                                    "1. Covers the main plot points and events\n"
                                    "2. Highlights character development\n"
                                    "3. Notes important relationships and changes\n"
                                    "4. Summarizes the overall arc theme and progression\n"
                                    "Write in a clear, structured format. Be thorough but concise."
                                )
                                prompt_arc = (
                                    f"=== ARC NAME ===\n{arc_name}\n\n"
                                    f"=== CHAPTER SUMMARIES ===\n" +
                                    "\n\n".join(ch_summaries)
                                )
                                with st.spinner("📊 AI đang tạo Arc Summary..."):
                                    arc_result = generate_with_retry(
                                        # "gemini-2.5-flash", prompt_arc, sys_arc,
                                        "gemini-3.5-flash-lite", prompt_arc, sys_arc,
                                        None, retries=3, temp=0.2
                                    )
                                if arc_result:
                                    new_arc = {
                                        'name': arc_name,
                                        'chapters': arc_chapters,
                                        'summary': arc_result,
                                        'generated_at': now_gmt7().isoformat()
                                    }
                                    # Update or append
                                    arc_idx = next(
                                        (i for i, a in enumerate(existing_arcs) if a['name'] == arc_name),
                                        None
                                    )
                                    if arc_idx is not None:
                                        existing_arcs[arc_idx] = new_arc
                                    else:
                                        existing_arcs.append(new_arc)
                                    na_save_json(arcs_path, existing_arcs)
                                    log_action("Novel Agent",
                                               f"Arc summary: {arc_name} | {len(arc_chapters)} chapters")
                                    st.success(f"✅ Đã tạo Arc Summary cho **{arc_name}**!")
                                    st.rerun()

                        # Display existing arcs
                        if existing_arcs:
                            st.divider()
                            st.markdown("**Arcs đã tạo:**")
                            for arc in existing_arcs:
                                with st.expander(
                                    f"📊 {arc['name']} ({len(arc.get('chapters',[]))} chương)",
                                    expanded=False
                                ):
                                    st.caption(
                                        f"Chương: {', '.join(arc.get('chapters',[]))} | "
                                        f"Tạo lúc: {arc.get('generated_at','')[:16]}"
                                    )
                                    st.markdown(arc.get('summary',''))
                                    c_dl_arc, c_del_arc = st.columns([3, 1])
                                    with c_dl_arc:
                                        arc_md = (
                                            f"---\ntitle: {arc['name']}\n"
                                            f"chapters: {', '.join(arc.get('chapters',[]))}\n---\n\n"
                                            + arc.get('summary', '')
                                        )
                                        st.download_button(
                                            "⬇️ Tải Arc (.md)", arc_md,
                                            f"{na_slugify(arc['name'])}_arc_summary.md",
                                            "text/markdown",
                                            key=f"na_dl_arc_{arc['name']}"
                                        )
                                    with c_del_arc:
                                        if st.button("🗑️", key=f"na_del_arc_{arc['name']}",
                                                      help="Xóa arc này"):
                                            existing_arcs = [a for a in existing_arcs
                                                              if a['name'] != arc['name']]
                                            na_save_json(arcs_path, existing_arcs)
                                            st.rerun()

                # ===================== MEMORY TAB 5: PROJECT CONFIG =====================
                with mem_tabs[5]:
                    st.markdown("**Cấu hình project hiện tại:**")
                    st.json(na_cfg)
                    st.divider()
                    st.markdown("**Chỉnh sửa Style Guide:**")
                    new_style = st.text_area("Style Guide:", na_cfg.get('style_guide',''),
                                              height=200, key="na_cfg_style")
                    new_thresh = st.slider("Ngưỡng confidence (%)",
                                           50, 95,
                                           int(na_cfg.get('confidence_threshold', 0.8) * 100),
                                           key="na_cfg_thresh")
                    new_chunk = st.slider("Chunk size (đoạn/chunk)",
                                           5, 50,
                                           na_cfg.get('chunk_size', 20),
                                           5, key="na_cfg_chunk")

                    # Phase 2: Stats panel
                    st.divider()
                    st.markdown("**📈 Thống kê project:**")
                    all_chs_cfg = na_list_chapters(na_proj)
                    mem_cfg = na_load_memory(na_proj)
                    translated_chs = sum(
                        1 for ch in all_chs_cfg
                        if os.path.exists(os.path.join(na_chapter_dir(na_proj, ch), 'translation.md'))
                    )
                    approved_terms = sum(1 for g in mem_cfg.get('glossary', []) if g.get('approved'))
                    c_s1, c_s2, c_s3, c_s4 = st.columns(4)
                    c_s1.metric("📖 Chapters", len(all_chs_cfg))
                    c_s2.metric("🌐 Đã dịch", translated_chs)
                    c_s3.metric("🧑 Nhân vật", len(mem_cfg.get('characters', [])))
                    c_s4.metric("📚 Thuật ngữ", f"{approved_terms}/{len(mem_cfg.get('glossary', []))} ✅")

                    if st.button("💾 Lưu cấu hình", key="na_save_cfg"):
                        na_cfg['style_guide'] = new_style
                        na_cfg['confidence_threshold'] = new_thresh / 100
                        na_cfg['chunk_size'] = new_chunk
                        na_save_config(na_proj, na_cfg)
                        st.success("✅ Đã lưu cấu hình project!")
                        st.rerun()

                        na_cfg['chunk_size'] = new_chunk
                        na_save_config(na_proj, na_cfg)
                        st.success("✅ Đã lưu cấu hình project!")
                        st.rerun()

    # =================== TAB 10: QC DIFF REVIEW ===================
    # ================================================================
if tabs.is_active(10):
    with tabs[10]:
        if not client:
            st.warning("⚠️ Cấu hình API Key trong `.env` trước.")
            st.stop()

        # ── Helper: word-level inline diff ──
        def qcd_render_word_diff(original: str, suggested: str) -> str:
            """Render word-level inline diff as HTML with red/green highlights."""
            import difflib as _dl
            import html as _html
            orig_words = original.split()
            sugg_words = suggested.split()
            sm = _dl.SequenceMatcher(None, orig_words, sugg_words)
            parts = []
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op == 'equal':
                    parts.append(_html.escape(' '.join(orig_words[i1:i2])))
                elif op == 'delete':
                    parts.append(f"<span class='qcd-diff-del'>{_html.escape(' '.join(orig_words[i1:i2]))}</span>")
                elif op == 'insert':
                    parts.append(f"<span class='qcd-diff-add'>{_html.escape(' '.join(sugg_words[j1:j2]))}</span>")
                elif op == 'replace':
                    parts.append(f"<span class='qcd-diff-del'>{_html.escape(' '.join(orig_words[i1:i2]))}</span>")
                    parts.append(f"<span class='qcd-diff-add'>{_html.escape(' '.join(sugg_words[j1:j2]))}</span>")
            return ' '.join(parts)

        # ── Helper: category badge ──
        def qcd_badge(category: str) -> str:
            import html as _html
            cat_labels = {
                'name': '🏷️ Tên', 'glossary': '📖 Glossary', 'honorific': '🎭 Xưng hô',
                'pronoun': '👤 Đại từ', 'typo': '✏️ Typo', 'grammar': '📝 Ngữ pháp',
                'spacing': '⬜ Khoảng cách', 'punctuation': '❗ Dấu câu',
                'consistency': '🔄 Nhất quán', 'needs_manual_review': '⚠️ Cần kiểm tra thủ công',
            }
            label = cat_labels.get(category, f'❓ {category}')
            safe_cls = _html.escape(category.lower().replace(' ', '_'))
            return f"<span class='qcd-badge qcd-badge-{safe_cls}'>{label}</span>"

        # ── Helper: confidence color ──
        def qcd_conf_color(conf: int) -> str:
            if conf >= 90: return '#2e7d32'
            if conf >= 70: return '#a6701e'
            return '#c62828'

        def qcd_save_session(data: dict):
            os.makedirs(PATHS['qc_diff_dir'], exist_ok=True)
            # Preserve text inputs in session data
            if 'vi_text' not in data:
                data['vi_text'] = st.session_state.get('qcd_vi_input', '')
            if 'kr_text' not in data:
                data['kr_text'] = st.session_state.get('qcd_kr_input', '')
            if 'en_text' not in data:
                data['en_text'] = st.session_state.get('qcd_en_input', '')

            ts = now_gmt7().strftime('%Y%m%d_%H%M%S')
            path = os.path.join(PATHS['qc_diff_dir'], f'session_{ts}.json')
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            # Also save as latest
            latest = os.path.join(PATHS['qc_diff_dir'], 'latest_session.json')
            with open(latest, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return path

        def qcd_load_latest_session() -> dict:
            latest = os.path.join(PATHS['qc_diff_dir'], 'latest_session.json')
            if os.path.exists(latest):
                with open(latest, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {}

        def qcd_add_to_glossary(speaker: str, target: str, term: str) -> bool:
            glossary_path = PATHS['glossary']
            if not os.path.exists(glossary_path):
                return False
            with open(glossary_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        
            import re
            # Match: "- [speaker] goi [target] la:" case-insensitive, ignoring accents in "goi" and "la"
            pattern_str = rf"-\s+{re.escape(speaker)}\s+goi\s+{re.escape(target)}\s+la:"
            pattern = re.compile(pattern_str, re.IGNORECASE)
        
            found_idx = -1
            for i, line in enumerate(lines):
                if pattern.search(line):
                    found_idx = i
                    break
                
            if found_idx == -1:
                return False
            
            # Find the end of this block
            end_idx = found_idx
            for j in range(found_idx + 1, len(lines)):
                next_line = lines[j].strip()
                if next_line.startswith('-') or next_line.startswith('#') or not next_line:
                    break
                end_idx = j
            
            # Check if term already exists in this block
            term_clean = term.strip().lower()
            for k in range(found_idx, end_idx + 1):
                line_clean = lines[k].replace('"', '').strip().lower()
                if line_clean == term_clean or line_clean.endswith(f" {term_clean}"):
                    return True
                
            # Modify the last line of the block to remove the closing quote
            last_line = lines[end_idx].rstrip('\r\n')
            if last_line.endswith('"'):
                lines[end_idx] = last_line[:-1] + '\n'
            else:
                lines[end_idx] = last_line + '\n'
            
            # Append the new term with the closing quote
            lines.insert(end_idx + 1, f"{term}\"\n")
        
            # Save back
            with open(glossary_path, 'w', encoding='utf-8') as f:
                f.writelines(lines)
            return True

        def qcd_extract_discard_action(reason: str, original_text: str) -> dict:
            """Use Gemini to check if the discarded warning is about a name/term/calling rule
            not being in the allowed list, and extract the details to update the glossary.
            """
            sys_extract = (
                "You are an expert NLP parser. Analyze the given error reason from a QC report.\n"
                "If the reason is about a nickname, name, or term not being in the allowed list for a specific speaker and target, "
                "extract the Speaker Name, Target Name, and the Term being used.\n"
                "Return a JSON object with: 'update_required' (bool), 'speaker' (string), 'target' (string), 'term' (string).\n"
                "Names should be standard characters from the glossary (e.g. 'Yoo Myungwoo', 'Han Yoojin', 'Park Yerim', 'Sung Hyunjae', 'Noah Rugir', 'Liette Rugir', 'Song Taewon', 'Moon Hyuna', 'Kang Soyoung').\n"
                "If it is not a glossary list violation, return {'update_required': false}.\n"
                "Output ONLY valid JSON. No markdown."
            )
            prompt = f"Reason: {reason}\nOriginal Text: {original_text}"
            # raw = generate_with_retry(model='gemini-2.5-flash', contents=prompt, system_instruction=sys_extract, temp=0.0)
            raw = generate_with_retry(model='gemini-3.5-flash-lite', contents=prompt, system_instruction=sys_extract, temp=0.0)
            if raw and raw.strip():
                import re
                json_match = re.search(r'```(?:json)?\s*([\s\S]*?)```', raw)
                json_str = json_match.group(1) if json_match else raw.strip()
                try:
                    return json.loads(json_str)
                except Exception:
                    pass
            return {'update_required': False}

        # ── Header ──
        st.markdown("""
        <div style='background:linear-gradient(135deg,#0D9488 0%,#0B7A70 100%);
             border:1px solid #D1CFC7;color:#ffffff;border-radius:12px;padding:1.2rem 1.6rem;margin-bottom:1rem'>
          <h2 style='margin:0;color:#ffffff;font-size:1.5rem'>🔎 QC Diff Review</h2>
          <p style='margin:0.3rem 0 0;color:rgba(255,255,255,0.85);font-size:0.9rem'>
            AI tạo bản sửa tối thiểu (minimal patch) · Duyệt từng đoạn · Batch approve · Học từ reviewer
          </p>
        </div>
        """, unsafe_allow_html=True)

        # ── Load previous session into session_state if not already loaded ──
        if 'qcd_suggestions' not in st.session_state:
            prev_session = qcd_load_latest_session()
            if prev_session.get('suggestions'):
                st.session_state['qcd_suggestions'] = prev_session['suggestions']
                st.session_state['qcd_accepted_rules'] = prev_session.get('accepted_rules', [])
                st.session_state['qcd_vi_paragraphs'] = prev_session.get('vi_paragraphs', [])
                st.session_state['qcd_metadata'] = prev_session.get('metadata', {})
                if 'vi_text' in prev_session:
                    st.session_state['qcd_vi_input'] = prev_session['vi_text']
                if 'kr_text' in prev_session:
                    st.session_state['qcd_kr_input'] = prev_session['kr_text']
                if 'en_text' in prev_session:
                    st.session_state['qcd_en_input'] = prev_session['en_text']

        # ── Input Section ──
        st.markdown("#### 📥 Dữ liệu QC Diff")

        # Quick action buttons for input
        col_in_btn1, col_in_btn2 = st.columns([1, 3])
        with col_in_btn1:
            if st.button("📂 Nạp file hệ thống", key="qcd_load_files_btn", help="Nạp nội dung từ các file vi_final.txt, kor.txt, eng.txt"):
                st.session_state['qcd_vi_input'] = load_file(PATHS['output']) or load_file(PATHS['vi_qc'])
                st.session_state['qcd_kr_input'] = load_file(PATHS['kor_trans']) or load_file(PATHS['kor_qc'])
                st.session_state['qcd_en_input'] = load_file(PATHS['eng_trans']) or load_file(PATHS['eng_qc'])
                st.success("✅ Đã nạp dữ liệu từ file hệ thống!")
                st.rerun()

        qcd_vi = st.text_area("Bản dịch Tiếng Việt:", height=200, key="qcd_vi_input",
                               placeholder="Dán toàn bộ bản dịch tiếng Việt cần QC vào đây...")
        qcd_c1, qcd_c2 = st.columns(2)
        with qcd_c1:
            qcd_kr = st.text_area("Tiếng Hàn (source):", height=180, key="qcd_kr_input")
        with qcd_c2:
            qcd_en = st.text_area("Tiếng Anh (tùy chọn):", height=180, key="qcd_en_input")

        # ── Settings ──
        qcd_s1, qcd_s2, qcd_s3 = st.columns([1, 1, 1])
        with qcd_s1:
            qcd_auto_threshold = st.slider(
                "Auto-approve threshold (%)", 90, 100, 97, 1, key="qcd_auto_thresh",
                help="Tự động approve các sửa lỗi Typo/Spacing có confidence ≥ ngưỡng này"
            )
        with qcd_s2:
            qcd_chunk_size = st.slider(
                "Đoạn văn / chunk", 10, 40, 20, 5, key="qcd_chunk_sz",
                help="Số đoạn văn gửi cho AI mỗi lần. Nhỏ hơn = chính xác hơn nhưng chậm hơn."
            )
        with qcd_s3:
            qcd_model = st.selectbox(
                "🤖 AI Model (QC):",
                [
                    # "gemini-2.5-flash",
                    "gemini-3.5-flash-lite",
                    "gemini-3.1-flash-lite",
                ],
                index=0,
                key="qcd_model_sel",
                help="gemini-3.5-flash-lite có nhiều quota và tốc độ phản hồi nhanh."
            )

        # ══════════════════════════════════════════════════════════════
        # RUN QC DIFF
        # ══════════════════════════════════════════════════════════════
        if st.button("🔬 Chạy QC Diff", type="primary", key="qcd_run_btn"):
            if not qcd_vi.strip():
                st.error("❌ Thiếu bản dịch VI!")
                st.stop()
            if not qcd_kr.strip() and not qcd_en.strip():
                st.error("❌ Cần ít nhất KR hoặc EN source!")
                st.stop()

            glossary = load_file(PATHS['glossary'])
            notes = load_file(PATHS['notes'])

            vi_paragraphs = [p.strip() for p in qcd_vi.split('\n') if p.strip()]
            kr_text = qcd_kr.strip()
            en_text = qcd_en.strip()

            n_paras = len(vi_paragraphs)
            chunk_sz = qcd_chunk_size
            n_chunks = (n_paras + chunk_sz - 1) // chunk_sz

            target_model = qcd_model
            log_action("QC Diff", f"VI: {n_paras} đoạn | {n_chunks} chunks | Model: {target_model}")

            all_suggestions = []
            bar = st.progress(0, "Chuẩn bị...")
            status = st.status(f"🔬 QC Diff — {n_chunks} chunks", expanded=True)

            sys_prompt = (
                "You are a strict QC editor for Vietnamese novel translation. "
                "Compare the Vietnamese translation against Korean/English sources and the glossary.\n\n"
                "CRITICAL RULES:\n"
                "1. NEVER rewrite an entire paragraph. Only propose MINIMAL, TARGETED edits.\n"
                "2. Only fix: glossary violations, character names, pronouns, typos, spacing, grammar, honorific consistency, terminology, punctuation.\n"
                "3. Preserve sentence order and punctuation unless incorrect.\n"
                "4. If >30% of a paragraph needs changing, set category to 'needs_manual_review' and leave suggested_text same as original.\n"
                "5. Keep all suffixes (-ie, -ah, -ya, -ssi, -nim, -gun) if present in source.\n"
                "6. Do NOT add speaker tags not present in source.\n"
                "7. Output ONLY a valid JSON array. No markdown fences, no explanation.\n\n"
                "OUTPUT FORMAT — JSON array of objects, one per paragraph that has issues. Skip correct paragraphs.\n"
                "[\n"
                "  {\n"
                '    "paragraph_idx": 1,\n'
                '    "original_text": "exact original text",\n'
                '    "suggested_text": "text with minimal fixes applied",\n'
                '    "category": "name|glossary|honorific|pronoun|typo|grammar|spacing|punctuation|consistency|needs_manual_review",\n'
                '    "confidence": 96,\n'
                '    "reason": "Brief explanation referencing glossary/source"\n'
                "  }\n"
                "]\n"
                "If no issues found, return an empty array: []"
            )

            for ci in range(n_chunks):
                s, e = ci * chunk_sz, min((ci + 1) * chunk_sz, n_paras)
                bar.progress(ci / n_chunks, f"Chunk {ci+1}/{n_chunks}...")
                status.write(f"📋 Chunk {ci+1}/{n_chunks} — đoạn {s+1}~{e}")

                # Build numbered VI chunk
                vi_chunk_numbered = ""
                for idx in range(s, e):
                    vi_chunk_numbered += f"{idx+1}: {vi_paragraphs[idx]}\n"

                # KR/EN chunks (best-effort line alignment)
                kr_lines = kr_text.split('\n') if kr_text else []
                en_lines = en_text.split('\n') if en_text else []
                kr_chunk = '\n'.join(kr_lines[s:e]) if kr_lines else "(không có)"
                en_ref = ""
                if en_lines:
                    en_ref = f"\n==== EN ====\n{chr(10).join(en_lines[s:e])}\n"

                user_prompt = (
                    f"==== GLOSSARY ====\n{glossary[:3000]}\n\n"
                    f"==== NOTES ====\n{notes[:1500]}\n\n"
                    f"==== KR ====\n{kr_chunk}\n"
                    f"{en_ref}\n"
                    f"==== VI (with paragraph numbers) ====\n{vi_chunk_numbered}"
                )

                raw = generate_with_retry(target_model, user_prompt, sys_prompt, status, retries=3, temp=0.2)

                if raw and raw.strip():
                    import re as _re
                    # Strip markdown fences if present
                    json_match = _re.search(r'```(?:json)?\s*([\s\S]*?)```', raw)
                    json_str = json_match.group(1) if json_match else raw.strip()
                    # Remove trailing commas
                    json_str = _re.sub(r',\s*([}\]])', r'\1', json_str)
                    try:
                        chunk_suggestions = json.loads(json_str)
                        if isinstance(chunk_suggestions, list):
                            for sug in chunk_suggestions:
                                sug['id'] = f"sug_{len(all_suggestions)+1:04d}"
                                sug['status'] = 'pending'
                                sug['reviewer_edit'] = None
                                # Ensure confidence is int
                                sug['confidence'] = int(sug.get('confidence', 80))
                                all_suggestions.append(sug)
                            status.write(f"  ⚠️ {len(chunk_suggestions)} sửa lỗi ở chunk {ci+1}")
                        else:
                            status.write(f"  ⚠️ Chunk {ci+1}: AI trả về không phải array")
                    except json.JSONDecodeError:
                        status.write(f"  ❌ Chunk {ci+1}: Lỗi parse JSON")
                        # Store raw for debugging
                        all_suggestions.append({
                            'id': f"sug_err_{ci}", 'paragraph_idx': s+1,
                            'original_text': f'[Parse error chunk {ci+1}]',
                            'suggested_text': raw[:500], 'category': 'needs_manual_review',
                            'confidence': 0, 'reason': 'JSON parse error from AI',
                            'status': 'pending', 'reviewer_edit': None
                        })
                else:
                    status.write(f"  ✅ Chunk {ci+1} — không có lỗi")

                time.sleep(1)

            bar.progress(1.0, "✅ QC Diff hoàn tất!")
            status.update(label=f"✅ Xong — {len(all_suggestions)} sửa lỗi", state="complete")

            # Auto-approve high-confidence typo/spacing fixes
            auto_count = 0
            for sug in all_suggestions:
                if (sug['confidence'] >= qcd_auto_threshold
                        and sug.get('category', '') in ('typo', 'spacing', 'punctuation')
                        and sug['status'] == 'pending'):
                    sug['status'] = 'approved'
                    auto_count += 1
            if auto_count:
                st.info(f"🤖 Tự động approve {auto_count} sửa lỗi typo/spacing/punctuation (confidence ≥ {qcd_auto_threshold}%)")

            # Save to session state
            st.session_state['qcd_suggestions'] = all_suggestions
            st.session_state['qcd_accepted_rules'] = []
            st.session_state['qcd_vi_paragraphs'] = vi_paragraphs
            st.session_state['qcd_metadata'] = {
                'created_at': now_gmt7().isoformat(),
                'n_paragraphs': n_paras,
                'model': target_model,
            }

            # Save session to file
            qcd_save_session({
                'metadata': st.session_state['qcd_metadata'],
                'suggestions': all_suggestions,
                'accepted_rules': [],
                'vi_paragraphs': vi_paragraphs,
            })
            st.rerun()

        # ══════════════════════════════════════════════════════════════
        # DISPLAY RESULTS
        # ══════════════════════════════════════════════════════════════
        if st.session_state.get('qcd_suggestions') is not None and len(st.session_state.get('qcd_suggestions', [])) > 0:
            suggestions = st.session_state['qcd_suggestions']
            accepted_rules = st.session_state.get('qcd_accepted_rules', [])
            vi_paragraphs = st.session_state.get('qcd_vi_paragraphs', [])
            meta = st.session_state.get('qcd_metadata', {})

            # ── Statistics Dashboard ──
            st.divider()
            st.markdown("#### 📊 Tổng quan QC Diff")

            total = len(suggestions)
            n_pending = sum(1 for s in suggestions if s['status'] == 'pending')
            n_approved = sum(1 for s in suggestions if s['status'] == 'approved')
            n_discarded = sum(1 for s in suggestions if s['status'] == 'discarded')
            n_edited = sum(1 for s in suggestions if s['status'] == 'edited')
            n_manual = sum(1 for s in suggestions if s.get('category') == 'needs_manual_review')

            mc1, mc2, mc3, mc4, mc5 = st.columns(5)
            mc1.metric("📝 Tổng sửa", total)
            mc2.metric("⏳ Chờ duyệt", n_pending)
            mc3.metric("✅ Đã duyệt", n_approved)
            mc4.metric("❌ Bỏ qua", n_discarded)
            mc5.metric("✏️ Sửa tay", n_edited)

            # Category breakdown
            cat_counts = {}
            for s in suggestions:
                cat = s.get('category', 'other')
                cat_counts[cat] = cat_counts.get(cat, 0) + 1
            if cat_counts:
                with st.expander("📂 Phân loại chi tiết"):
                    cat_cols = st.columns(min(len(cat_counts), 5))
                    for i, (cat, cnt) in enumerate(sorted(cat_counts.items(), key=lambda x: -x[1])):
                        cat_labels = {
                            'name': '🏷️ Tên', 'glossary': '📖 Glossary', 'honorific': '🎭 Xưng hô',
                            'pronoun': '👤 Đại từ', 'typo': '✏️ Typo', 'grammar': '📝 Ngữ pháp',
                            'spacing': '⬜ Spacing', 'punctuation': '❗ Dấu câu',
                            'consistency': '🔄 Nhất quán', 'needs_manual_review': '⚠️ Manual',
                        }
                        cat_cols[i % len(cat_cols)].metric(cat_labels.get(cat, cat), cnt)

            # Progress bar
            if total > 0:
                reviewed = n_approved + n_discarded + n_edited
                st.progress(reviewed / total, f"Đã duyệt: {reviewed}/{total} ({reviewed*100//total}%)")

            # ── Filters ──
            st.divider()
            fc1, fc2, fc3 = st.columns(3)
            with fc1:
                filter_status = st.multiselect(
                    "Lọc theo trạng thái:",
                    ["pending", "approved", "discarded", "edited", "needs_manual_review"],
                    default=["pending"],
                    key="qcd_filter_status",
                    format_func=lambda x: {'pending': '⏳ Chờ duyệt', 'approved': '✅ Đã duyệt',
                                            'discarded': '❌ Bỏ qua', 'edited': '✏️ Sửa tay',
                                            'needs_manual_review': '⚠️ Cần kiểm tra'}.get(x, x)
                )
            with fc2:
                all_cats = sorted(set(s.get('category', 'other') for s in suggestions))
                filter_cats = st.multiselect(
                    "Lọc theo loại:",
                    all_cats,
                    default=[],
                    key="qcd_filter_cats",
                    format_func=lambda x: {
                        'name': '🏷️ Tên', 'glossary': '📖 Glossary', 'honorific': '🎭 Xưng hô',
                        'pronoun': '👤 Đại từ', 'typo': '✏️ Typo', 'grammar': '📝 Ngữ pháp',
                        'spacing': '⬜ Spacing', 'punctuation': '❗ Dấu câu',
                        'consistency': '🔄 Nhất quán', 'needs_manual_review': '⚠️ Manual',
                    }.get(x, x)
                )
            with fc3:
                filter_conf_min = st.slider("Confidence tối thiểu:", 0, 100, 0, 5, key="qcd_filter_conf")

            # Apply filters
            filtered = suggestions
            if filter_status:
                filtered = [s for s in filtered if s['status'] in filter_status
                            or (s.get('category') == 'needs_manual_review' and 'needs_manual_review' in filter_status)]
            if filter_cats:
                filtered = [s for s in filtered if s.get('category', 'other') in filter_cats]
            if filter_conf_min > 0:
                filtered = [s for s in filtered if s.get('confidence', 0) >= filter_conf_min]

            st.caption(f"Hiển thị {len(filtered)}/{total} sửa lỗi")

            # ── Batch Operations ──
            batch_c1, batch_c2, batch_c3 = st.columns(3)
            with batch_c1:
                if st.button("✅ Approve tất cả đang hiển thị", key="qcd_batch_approve"):
                    for s in filtered:
                        if s['status'] == 'pending':
                            s['status'] = 'approved'
                            # Create accepted rule
                            if s.get('original_text') != s.get('suggested_text'):
                                accepted_rules.append({
                                    'id': f"rule_{len(accepted_rules)+1:04d}",
                                    'type': s.get('category', 'other'),
                                    'source': s.get('original_text', ''),
                                    'target': s.get('suggested_text', ''),
                                    'created_from_paragraph': s.get('paragraph_idx', 0),
                                    'created_at': now_gmt7().isoformat(),
                                })
                    st.session_state['qcd_accepted_rules'] = accepted_rules
                    qcd_save_session({
                        'metadata': meta, 'suggestions': suggestions,
                        'accepted_rules': accepted_rules, 'vi_paragraphs': vi_paragraphs,
                    })
                    st.rerun()
            with batch_c2:
                if st.button("❌ Discard tất cả đang hiển thị", key="qcd_batch_discard"):
                    for s in filtered:
                        if s['status'] == 'pending':
                            s['status'] = 'discarded'
                    qcd_save_session({
                        'metadata': meta, 'suggestions': suggestions,
                        'accepted_rules': accepted_rules, 'vi_paragraphs': vi_paragraphs,
                    })
                    st.rerun()
            with batch_c3:
                if st.button("🔄 Reset tất cả về Pending", key="qcd_batch_reset"):
                    for s in suggestions:
                        s['status'] = 'pending'
                        s['reviewer_edit'] = None
                    st.session_state['qcd_accepted_rules'] = []
                    qcd_save_session({
                        'metadata': meta, 'suggestions': suggestions,
                        'accepted_rules': [], 'vi_paragraphs': vi_paragraphs,
                    })
                    st.rerun()

            # ── Review Cards ──
            st.divider()
            st.markdown(f"#### 📋 Duyệt sửa lỗi ({len(filtered)})")

            for si, sug in enumerate(filtered):
                sug_id = sug['id']
                status_val = sug['status']
                category = sug.get('category', 'other')
                confidence = sug.get('confidence', 0)
                conf_color = qcd_conf_color(confidence)
                para_idx = sug.get('paragraph_idx', '?')
                original = sug.get('original_text', '')
                suggested = sug.get('suggested_text', '')
                reason = sug.get('reason', '')

                # Card CSS class
                card_class = {
                    'approved': 'qcd-card-approved', 'discarded': 'qcd-card-discarded',
                    'edited': 'qcd-card-edited',
                }.get(status_val, '')
                if category == 'needs_manual_review':
                    card_class = 'qcd-card-manual'

                # Status icon
                status_icon = {
                    'pending': '⏳', 'approved': '✅', 'discarded': '❌', 'edited': '✏️'
                }.get(status_val, '❓')

                # Render inline diff
                if category == 'needs_manual_review':
                    diff_html = f"<em style='color:#d08400'>⚠️ Đoạn này cần kiểm tra thủ công — thay đổi quá 30%</em>"
                elif original == suggested:
                    diff_html = f"<em style='color:#5c564d'>Không có thay đổi</em>"
                else:
                    diff_html = qcd_render_word_diff(original, suggested)

                st.markdown(f"""
                <div class='qcd-card {card_class}'>
                  <div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem'>
                    <span style='font-weight:600;color:#2D2A26'>Đoạn {para_idx} {status_icon}</span>
                    <div>
                      {qcd_badge(category)}
                      <span style='margin-left:8px;color:{conf_color};font-weight:600;font-size:13px'>{confidence}%</span>
                    </div>
                  </div>
                  <div style='font-size:0.92rem;line-height:1.7;color:#2D2A26;margin-bottom:0.3rem'>
                    {diff_html}
                  </div>
                  <div style='font-size:0.8rem;color:#5c564d;margin-top:0.4rem'>
                    💡 {reason}
                  </div>
                </div>
                """, unsafe_allow_html=True)

                # Action buttons (only for pending items)
                if status_val == 'pending':
                    btn_cols = st.columns([1, 1, 1, 3])
                    with btn_cols[0]:
                        if st.button("✅", key=f"qcd_appr_{sug_id}", help="Approve",
                                     use_container_width=True):
                            sug['status'] = 'approved'
                            # Create accepted rule
                            if original != suggested:
                                accepted_rules.append({
                                    'id': f"rule_{len(accepted_rules)+1:04d}",
                                    'type': category,
                                    'source': original,
                                    'target': suggested,
                                    'created_from_paragraph': para_idx,
                                    'created_at': now_gmt7().isoformat(),
                                })
                                st.session_state['qcd_accepted_rules'] = accepted_rules
                            qcd_save_session({
                                'metadata': meta, 'suggestions': suggestions,
                                'accepted_rules': accepted_rules, 'vi_paragraphs': vi_paragraphs,
                            })
                            st.rerun()
                    with btn_cols[1]:
                        if st.button("❌", key=f"qcd_disc_{sug_id}", help="Discard",
                                     use_container_width=True):
                            sug['status'] = 'discarded'
                            qcd_save_session({
                                'metadata': meta, 'suggestions': suggestions,
                                'accepted_rules': accepted_rules, 'vi_paragraphs': vi_paragraphs,
                            })
                            st.rerun()
                    with btn_cols[2]:
                        if st.button("✏️", key=f"qcd_edit_toggle_{sug_id}", help="Sửa tay",
                                     use_container_width=True):
                            st.session_state[f'qcd_editing_{sug_id}'] = True

                    # Manual edit input
                    if st.session_state.get(f'qcd_editing_{sug_id}'):
                        edit_val = st.text_area(
                            f"Sửa đoạn {para_idx}:",
                            value=suggested,
                            height=80,
                            key=f"qcd_edit_val_{sug_id}"
                        )
                        ec1, ec2 = st.columns(2)
                        with ec1:
                            if st.button("💾 Lưu sửa", key=f"qcd_edit_save_{sug_id}",
                                         type="primary", use_container_width=True):
                                sug['status'] = 'edited'
                                sug['reviewer_edit'] = edit_val
                                # Create rule from manual edit (learning from reviewer)
                                accepted_rules.append({
                                    'id': f"rule_{len(accepted_rules)+1:04d}",
                                    'type': category,
                                    'source': original,
                                    'target': edit_val,
                                    'created_from_paragraph': para_idx,
                                    'reviewer_override': True,
                                    'created_at': now_gmt7().isoformat(),
                                })
                                st.session_state['qcd_accepted_rules'] = accepted_rules
                                del st.session_state[f'qcd_editing_{sug_id}']
                                qcd_save_session({
                                    'metadata': meta, 'suggestions': suggestions,
                                    'accepted_rules': accepted_rules, 'vi_paragraphs': vi_paragraphs,
                                })
                                st.rerun()
                        with ec2:
                            if st.button("❌ Hủy", key=f"qcd_edit_cancel_{sug_id}",
                                         use_container_width=True):
                                del st.session_state[f'qcd_editing_{sug_id}']
                                st.rerun()

                # Batch apply option for approved items
                elif status_val == 'approved' and original != suggested:
                    # Check if there are other paragraphs with the same original text pattern
                    same_pattern_count = sum(
                        1 for s2 in suggestions
                        if s2['id'] != sug_id
                        and s2['status'] == 'pending'
                        and s2.get('original_text', '') != s2.get('suggested_text', '')
                        and original in s2.get('original_text', '')
                    )
                    if same_pattern_count > 0:
                        if st.button(
                            f"🔄 Áp dụng cho {same_pattern_count} đoạn tương tự",
                            key=f"qcd_batch_{sug_id}",
                            help="Approve tất cả các đoạn có cùng lỗi"
                        ):
                            for s2 in suggestions:
                                if (s2['id'] != sug_id
                                        and s2['status'] == 'pending'
                                        and original in s2.get('original_text', '')):
                                    s2['status'] = 'approved'
                            qcd_save_session({
                                'metadata': meta, 'suggestions': suggestions,
                                'accepted_rules': accepted_rules, 'vi_paragraphs': vi_paragraphs,
                            })
                            st.rerun()

            # ── Accepted Rules ──
            if accepted_rules:
                st.divider()
                with st.expander(f"📋 Quy tắc đã học ({len(accepted_rules)})", expanded=False):
                    for rule in accepted_rules:
                        override_badge = " 👤" if rule.get('reviewer_override') else ""
                        cat_labels = {
                            'name': '🏷️', 'glossary': '📖', 'honorific': '🎭',
                            'pronoun': '👤', 'typo': '✏️', 'grammar': '📝',
                        }
                        icon = cat_labels.get(rule.get('type', ''), '❓')
                        st.markdown(
                            f"- {icon} `{rule.get('source', '')[:50]}` → "
                            f"**{rule.get('target', '')[:50]}** "
                            f"(đoạn {rule.get('created_from_paragraph', '?')}){override_badge}"
                        )

                    # ── Apply & Export ──
            st.divider()
            st.markdown("#### 📥 Áp dụng & Xuất bản dịch đã sửa")

            if st.button("📥 Tạo bản dịch đã sửa", type="primary", key="qcd_apply_btn"):
                if not vi_paragraphs:
                    st.error("❌ Không có dữ liệu bản dịch gốc!")
                else:
                    corrected = list(vi_paragraphs)  # copy

                    # Apply approved and edited suggestions
                    applied_count = 0
                    for sug in suggestions:
                        if sug['status'] in ('approved', 'edited'):
                            pidx = sug.get('paragraph_idx', 0)
                            if 1 <= pidx <= len(corrected):
                                if sug['status'] == 'edited' and sug.get('reviewer_edit'):
                                    corrected[pidx - 1] = sug['reviewer_edit']
                                elif sug.get('suggested_text') and sug['original_text'] != sug['suggested_text']:
                                    corrected[pidx - 1] = sug['suggested_text']
                                applied_count += 1

                    # Also apply approved sync candidates
                    sync_cands = st.session_state.get('qcd_sync_candidates', [])
                    for sc in sync_cands:
                        if sc.get('status') == 'approved':
                            pidx = sc.get('paragraph_idx', 0)
                            if 1 <= pidx <= len(corrected):
                                corrected[pidx - 1] = sc.get('new_text', corrected[pidx - 1])
                                applied_count += 1

                    corrected_text = '\n'.join(corrected)
                    st.session_state['qcd_corrected'] = corrected_text
                    st.success(f"✅ Đã áp dụng {applied_count} sửa lỗi (bao gồm sync)!")

            if st.session_state.get('qcd_corrected'):
                st.text_area("Bản dịch đã sửa:", value=st.session_state['qcd_corrected'],
                             height=300, key="qcd_corrected_area")
                c_d1, c_d2 = st.columns(2)
                with c_d1:
                    st.download_button(
                        "⬇ Tải xuống bản sửa (.txt)",
                        data=st.session_state.get('qcd_corrected_area', st.session_state['qcd_corrected']),
                        file_name=f"vi_qc_corrected_{now_gmt7().strftime('%Y%m%d_%H%M')}.txt",
                        mime="text/plain",
                        key="qcd_download",
                        use_container_width=True
                    )
                with c_d2:
                    if st.button("💾 Lưu đè vào vi_final.txt", key="qcd_save_to_final", type="primary", use_container_width=True):
                        final_text = st.session_state.get('qcd_corrected_area', st.session_state['qcd_corrected'])
                        # Backup old vi_final.txt if exists
                        if os.path.exists(PATHS['output']):
                            import shutil
                            shutil.copy(PATHS['output'], PATHS['output_prev'])
                        save_file(PATHS['output'], final_text)
                        st.success("💾 Đã lưu đè vào `output/vi_final.txt`! (Bản cũ đã lưu tại `vi_previous.txt`)")

            # ══════════════════════════════════════════════════════════════
            # PHASE 3: CHAPTER SYNCHRONIZATION
            # ══════════════════════════════════════════════════════════════
            if accepted_rules:
                st.divider()
                st.markdown("""
                <div style='background:linear-gradient(135deg,#e0f2f1 0%,#b2dfdb 100%);
                     border:1px solid #0D9488;border-radius:12px;padding:1rem 1.4rem;margin-bottom:1rem'>
                  <h4 style='margin:0;color:#0B7A70;font-size:1.2rem'>🔄 Chapter Synchronization</h4>
                  <p style='margin:0.3rem 0 0;color:#5c564d;font-size:0.85rem'>
                    Áp dụng các quy tắc đã duyệt vào toàn bộ chương — phát hiện xung đột, xem trước trước khi sửa
                  </p>
                </div>
                """, unsafe_allow_html=True)

                # Helper: find all occurrences in paragraphs using accepted rules
                def qcd_find_sync_candidates(paragraphs, rules, existing_suggestions):
                    import re as _re
                    candidates = []
                    # Build set of paragraph indices that have already been reviewed
                    reviewed_para_indices = set()
                    for s in existing_suggestions:
                        if s.get('status') in ('approved', 'edited', 'discarded'):
                            reviewed_para_indices.add(s.get('paragraph_idx', 0))

                    # Build set of paragraph indices with approved suggestions (for conflict detection)
                    approved_para_indices = set()
                    for s in existing_suggestions:
                        if s.get('status') in ('approved', 'edited'):
                            approved_para_indices.add(s.get('paragraph_idx', 0))

                    for rule in rules:
                        source = rule.get('source', '')
                        target = rule.get('target', '')
                        rule_type = rule.get('type', 'other')
                        if not source or not target or source == target:
                            continue

                        # Extract the key diff pattern from rule
                        # For short rules (single word/phrase), search directly
                        # For full paragraph rules, use word-level extraction
                        import difflib as _dl
                        src_words = source.split()
                        tgt_words = target.split()
                        sm = _dl.SequenceMatcher(None, src_words, tgt_words)

                        # Extract changed word pairs
                        change_pairs = []
                        for op, i1, i2, j1, j2 in sm.get_opcodes():
                            if op in ('replace', 'delete', 'insert'):
                                old_frag = ' '.join(src_words[i1:i2]) if i1 < i2 else ''
                                new_frag = ' '.join(tgt_words[j1:j2]) if j1 < j2 else ''
                                if old_frag:  # Only search for fragments that exist
                                    change_pairs.append((old_frag, new_frag))

                        if not change_pairs:
                            continue

                        for pidx, para in enumerate(paragraphs, 1):
                            # Skip the paragraph that created this rule
                            if pidx == rule.get('created_from_paragraph', -1):
                                continue

                            for old_frag, new_frag in change_pairs:
                                # Case-insensitive search with word boundary boundaries
                                left_boundary = r'\b' if old_frag[0].isalnum() else ''
                                right_boundary = r'\b' if old_frag[-1].isalnum() else ''
                                pattern = _re.compile(left_boundary + _re.escape(old_frag) + right_boundary, _re.IGNORECASE)
                            
                                if pattern.search(para):
                                    new_text = pattern.sub(new_frag, para)
                                    if new_text != para:
                                        # Check for conflict
                                        conflict = pidx in approved_para_indices
                                        # Confidence: higher if exact case match
                                        conf = 95 if old_frag in para else 85

                                        cand_id = f"sync_{len(candidates)+1:04d}"
                                        candidates.append({
                                            'id': cand_id,
                                            'paragraph_idx': pidx,
                                            'matched_rule': rule['id'],
                                            'rule_type': rule_type,
                                            'old_fragment': old_frag,
                                            'new_fragment': new_frag,
                                            'old_text': para,
                                            'new_text': new_text,
                                            'confidence': conf,
                                            'conflict': conflict,
                                            'status': 'pending',
                                        })

                    # Deduplicate by paragraph_idx + old_fragment
                    seen = set()
                    deduped = []
                    for c in candidates:
                        key = (c['paragraph_idx'], c['old_fragment'])
                        if key not in seen:
                            seen.add(key)
                            deduped.append(c)

                    return deduped

                # Run sync button
                if st.button("🔄 Quét Synchronization", type="primary", key="qcd_run_sync",
                             help="Tìm tất cả đoạn trong chương có cùng lỗi với các quy tắc đã duyệt"):
                    sync_candidates = qcd_find_sync_candidates(vi_paragraphs, accepted_rules, suggestions)
                    st.session_state['qcd_sync_candidates'] = sync_candidates

                    # Save to session
                    session_data = {
                        'metadata': meta, 'suggestions': suggestions,
                        'accepted_rules': accepted_rules, 'vi_paragraphs': vi_paragraphs,
                        'sync_candidates': sync_candidates,
                        'revisions': st.session_state.get('qcd_revisions', []),
                    }
                    qcd_save_session(session_data)

                    if sync_candidates:
                        st.success(f"🔍 Tìm thấy **{len(sync_candidates)}** đoạn cần đồng bộ!")
                    else:
                        st.info("✅ Không tìm thấy đoạn nào cần đồng bộ thêm.")
                    st.rerun()

                # Display sync candidates
                sync_candidates = st.session_state.get('qcd_sync_candidates', [])
                if sync_candidates:
                    n_sync_total = len(sync_candidates)
                    n_sync_pending = sum(1 for c in sync_candidates if c['status'] == 'pending')
                    n_sync_approved = sum(1 for c in sync_candidates if c['status'] == 'approved')
                    n_sync_skipped = sum(1 for c in sync_candidates if c['status'] == 'skipped')
                    n_sync_conflict = sum(1 for c in sync_candidates if c.get('conflict'))

                    sc1, sc2, sc3, sc4 = st.columns(4)
                    sc1.metric("🔍 Tìm thấy", n_sync_total)
                    sc2.metric("⏳ Chờ duyệt", n_sync_pending)
                    sc3.metric("✅ Đã duyệt", n_sync_approved)
                    sc4.metric("⚠️ Xung đột", n_sync_conflict)

                    if n_sync_total > 0:
                        st.progress(
                            (n_sync_approved + n_sync_skipped) / n_sync_total,
                            f"Đồng bộ: {n_sync_approved + n_sync_skipped}/{n_sync_total}"
                        )

                    # Sync filter
                    sync_fc1, sync_fc2 = st.columns(2)
                    with sync_fc1:
                        sync_filter_status = st.multiselect(
                            "Lọc sync:",
                            ["pending", "approved", "skipped"],
                            default=["pending"],
                            key="qcd_sync_filter",
                            format_func=lambda x: {'pending': '⏳ Chờ', 'approved': '✅ Đã duyệt',
                                                    'skipped': '⏭️ Bỏ qua'}.get(x, x)
                        )
                    with sync_fc2:
                        sync_show_conflicts = st.checkbox("Chỉ hiện xung đột", key="qcd_sync_conflicts_only")

                    filtered_sync = sync_candidates
                    if sync_filter_status:
                        filtered_sync = [c for c in filtered_sync if c['status'] in sync_filter_status]
                    if sync_show_conflicts:
                        filtered_sync = [c for c in filtered_sync if c.get('conflict')]

                    # Batch sync operations
                    sync_bc1, sync_bc2 = st.columns(2)
                    with sync_bc1:
                        if st.button("✅ Approve tất cả (không xung đột)", key="qcd_sync_batch_approve"):
                            rev_batch = []
                            for c in sync_candidates:
                                if c['status'] == 'pending' and not c.get('conflict'):
                                    c['status'] = 'approved'
                                    rev_batch.append({
                                        'action': 'sync_approve',
                                        'candidate_id': c['id'],
                                        'paragraph_idx': c['paragraph_idx'],
                                        'old_text': c['old_text'],
                                        'new_text': c['new_text'],
                                        'timestamp': now_gmt7().isoformat(),
                                    })
                            if rev_batch:
                                revisions = st.session_state.get('qcd_revisions', [])
                                revisions.extend(rev_batch)
                                st.session_state['qcd_revisions'] = revisions
                            qcd_save_session({
                                'metadata': meta, 'suggestions': suggestions,
                                'accepted_rules': accepted_rules, 'vi_paragraphs': vi_paragraphs,
                                'sync_candidates': sync_candidates,
                                'revisions': st.session_state.get('qcd_revisions', []),
                            })
                            st.rerun()
                    with sync_bc2:
                        if st.button("⏭️ Bỏ qua tất cả đang hiển thị", key="qcd_sync_batch_skip"):
                            for c in filtered_sync:
                                if c['status'] == 'pending':
                                    c['status'] = 'skipped'
                            qcd_save_session({
                                'metadata': meta, 'suggestions': suggestions,
                                'accepted_rules': accepted_rules, 'vi_paragraphs': vi_paragraphs,
                                'sync_candidates': sync_candidates,
                                'revisions': st.session_state.get('qcd_revisions', []),
                            })
                            st.rerun()

                    # Sync candidate cards
                    st.markdown(f"##### 🔄 Preview đồng bộ ({len(filtered_sync)})")

                    for sci, sc in enumerate(filtered_sync):
                        sc_id = sc['id']
                        sc_status = sc['status']
                        sc_conflict = sc.get('conflict', False)
                        sc_pidx = sc['paragraph_idx']
                        sc_conf = sc.get('confidence', 85)
                        sc_rule_type = sc.get('rule_type', 'other')

                        # Card border color
                        if sc_conflict:
                            sc_border = '#d08400'
                            sc_bg = 'rgba(208,132,0,0.04)'
                        elif sc_status == 'approved':
                            sc_border = '#2e7d32'
                            sc_bg = 'rgba(46,125,50,0.04)'
                        elif sc_status == 'skipped':
                            sc_border = '#D1CFC7'
                            sc_bg = 'rgba(140,130,115,0.04)'
                        else:
                            sc_border = '#0D9488'
                            sc_bg = '#F8F6F0'

                        sc_status_icon = {'pending': '⏳', 'approved': '✅', 'skipped': '⏭️'}.get(sc_status, '❓')
                        conflict_badge = " <span style='color:#d08400;font-weight:600;font-size:11px'>⚠️ XUNG ĐỘT — đoạn đã được duyệt trước</span>" if sc_conflict else ""

                        # Inline diff for the change
                        sc_diff = qcd_render_word_diff(sc['old_text'], sc['new_text'])

                        st.markdown(f"""
                        <div style='border:1px solid {sc_border};border-radius:10px;padding:0.8rem 1rem;
                             margin-bottom:0.6rem;background:{sc_bg}'>
                          <div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:0.4rem'>
                            <span style='font-weight:600;color:#2D2A26'>Đoạn {sc_pidx} {sc_status_icon}</span>
                            <div>
                              {qcd_badge(sc_rule_type)}
                              <span style='margin-left:6px;color:{qcd_conf_color(sc_conf)};font-weight:600;font-size:12px'>{sc_conf}%</span>
                            </div>
                          </div>
                          {conflict_badge}
                          <div style='font-size:0.88rem;line-height:1.6;color:#2D2A26;margin:0.3rem 0'>
                            {sc_diff}
                          </div>
                          <div style='font-size:0.78rem;color:#8c8273'>
                            Quy tắc: <code>{sc.get('old_fragment','')}</code> → <code>{sc.get('new_fragment','')}</code>
                          </div>
                        </div>
                        """, unsafe_allow_html=True)

                        if sc_status == 'pending':
                            sc_btn1, sc_btn2, sc_btn3 = st.columns([1, 1, 4])
                            with sc_btn1:
                                btn_label = "✅ Approve" if not sc_conflict else "✅ Override"
                                if st.button(btn_label, key=f"qcd_sync_appr_{sc_id}",
                                             use_container_width=True):
                                    sc['status'] = 'approved'
                                    # Record revision
                                    revisions = st.session_state.get('qcd_revisions', [])
                                    revisions.append({
                                        'action': 'sync_approve',
                                        'candidate_id': sc_id,
                                        'paragraph_idx': sc_pidx,
                                        'old_text': sc['old_text'],
                                        'new_text': sc['new_text'],
                                        'conflict_override': sc_conflict,
                                        'timestamp': now_gmt7().isoformat(),
                                    })
                                    st.session_state['qcd_revisions'] = revisions
                                    qcd_save_session({
                                        'metadata': meta, 'suggestions': suggestions,
                                        'accepted_rules': accepted_rules, 'vi_paragraphs': vi_paragraphs,
                                        'sync_candidates': sync_candidates,
                                        'revisions': revisions,
                                    })
                                    st.rerun()
                            with sc_btn2:
                                if st.button("⏭️ Bỏ qua", key=f"qcd_sync_skip_{sc_id}",
                                             use_container_width=True):
                                    sc['status'] = 'skipped'
                                    qcd_save_session({
                                        'metadata': meta, 'suggestions': suggestions,
                                        'accepted_rules': accepted_rules, 'vi_paragraphs': vi_paragraphs,
                                        'sync_candidates': sync_candidates,
                                        'revisions': st.session_state.get('qcd_revisions', []),
                                    })
                                    st.rerun()

            # ══════════════════════════════════════════════════════════════
            # PHASE 4: UNDO / REVISION HISTORY
            # ══════════════════════════════════════════════════════════════
            revisions = st.session_state.get('qcd_revisions', [])
            if revisions or any(s['status'] != 'pending' for s in suggestions):
                st.divider()
                st.markdown("""
                <div style='background:linear-gradient(135deg,#f3e5f5 0%,#e1bee7 100%);
                     border:1px solid #8a3ba8;border-radius:12px;padding:1rem 1.4rem;margin-bottom:1rem'>
                  <h4 style='margin:0;color:#8a3ba8;font-size:1.2rem'>⏪ Revision History & Undo</h4>
                  <p style='margin:0.3rem 0 0;color:#5c564d;font-size:0.85rem'>
                    Mỗi hành động được lưu lại — có thể hoàn tác từng bước
                  </p>
                </div>
                """, unsafe_allow_html=True)

                # Build revision list from all actions
                all_revisions = list(revisions)

                # Also build revisions from suggestion status changes (if not already tracked)
                for sug in suggestions:
                    if sug['status'] in ('approved', 'discarded', 'edited'):
                        # Check if this suggestion already has a revision entry
                        existing_rev_ids = {r.get('suggestion_id') for r in all_revisions if r.get('suggestion_id')}
                        if sug['id'] not in existing_rev_ids:
                            rev_entry = {
                                'action': f"qc_{sug['status']}",
                                'suggestion_id': sug['id'],
                                'paragraph_idx': sug.get('paragraph_idx', '?'),
                                'old_text': sug.get('original_text', '')[:60],
                                'new_text': (sug.get('reviewer_edit') or sug.get('suggested_text', ''))[:60],
                                'category': sug.get('category', ''),
                                'timestamp': meta.get('created_at', ''),
                            }
                            all_revisions.append(rev_entry)

                n_revisions = len(all_revisions)

                with st.expander(f"📜 Lịch sử thay đổi ({n_revisions} hành động)", expanded=False):
                    if not all_revisions:
                        st.info("Chưa có hành động nào.")
                    else:
                        # Show in reverse chronological order
                        for ri, rev in enumerate(reversed(all_revisions)):
                            rev_idx = n_revisions - ri
                            action = rev.get('action', '?')
                            action_labels = {
                                'qc_approved': '✅ Approve', 'qc_discarded': '❌ Discard',
                                'qc_edited': '✏️ Edit', 'sync_approve': '🔄 Sync Approve',
                                'undo': '⏪ Undo',
                            }
                            action_label = action_labels.get(action, action)
                            pidx = rev.get('paragraph_idx', '?')
                            old_snip = rev.get('old_text', '')[:40]
                            new_snip = rev.get('new_text', '')[:40]
                            ts = rev.get('timestamp', '')[:19]
                            conflict_tag = " ⚠️" if rev.get('conflict_override') else ""

                            st.markdown(
                                f"**#{rev_idx}** {action_label}{conflict_tag} — "
                                f"Đoạn {pidx} — "
                                f"`{old_snip}` → `{new_snip}` "
                                f"<span style='color:#8c8273;font-size:11px'>{ts}</span>",
                                unsafe_allow_html=True
                            )

                            # Undo button for each revision (only for non-undo actions)
                            if action != 'undo':
                                if st.button(f"⏪ Undo", key=f"qcd_undo_{ri}_{rev_idx}",
                                             help=f"Hoàn tác hành động #{rev_idx}"):
                                    # Find the suggestion or sync candidate and revert
                                    undone = False

                                    # Undo QC suggestion
                                    sug_id = rev.get('suggestion_id')
                                    if sug_id:
                                        for sug in suggestions:
                                            if sug['id'] == sug_id:
                                                sug['status'] = 'pending'
                                                sug['reviewer_edit'] = None
                                                undone = True
                                                break
                                        # Also remove the corresponding accepted rule
                                        st.session_state['qcd_accepted_rules'] = [
                                            r for r in accepted_rules
                                            if r.get('created_from_paragraph') != rev.get('paragraph_idx')
                                            or r.get('type') != rev.get('category')
                                        ]
                                        accepted_rules = st.session_state['qcd_accepted_rules']

                                    # Undo sync candidate
                                    cand_id = rev.get('candidate_id')
                                    if cand_id:
                                        for sc in st.session_state.get('qcd_sync_candidates', []):
                                            if sc['id'] == cand_id:
                                                sc['status'] = 'pending'
                                                undone = True
                                                break

                                    if undone:
                                        # Record undo as a revision
                                        revisions_updated = st.session_state.get('qcd_revisions', [])
                                        revisions_updated.append({
                                            'action': 'undo',
                                            'undone_revision': rev_idx,
                                            'paragraph_idx': pidx,
                                            'old_text': new_snip,
                                            'new_text': old_snip,
                                            'timestamp': now_gmt7().isoformat(),
                                        })
                                        st.session_state['qcd_revisions'] = revisions_updated

                                        qcd_save_session({
                                            'metadata': meta, 'suggestions': suggestions,
                                            'accepted_rules': accepted_rules,
                                            'vi_paragraphs': vi_paragraphs,
                                            'sync_candidates': st.session_state.get('qcd_sync_candidates', []),
                                            'revisions': revisions_updated,
                                        })
                                        st.success(f"⏪ Đã hoàn tác hành động #{rev_idx}!")
                                        st.rerun()
                                    else:
                                        st.warning("Không tìm thấy mục để hoàn tác.")

            # ── Clear session ──
            st.divider()
            if st.button("🗑️ Xóa session QC Diff hiện tại", key="qcd_clear"):
                latest = os.path.join(PATHS['qc_diff_dir'], 'latest_session.json')
                if os.path.exists(latest):
                    try:
                        os.remove(latest)
                    except Exception:
                        pass
                for k in list(st.session_state.keys()):
                    if k.startswith('qcd_'):
                        del st.session_state[k]
                st.rerun()

    # ============================================================
    # TAB 12 – 🎧 AUDIO CONVERTER
    # ============================================================
if tabs.is_active(12):
    with tabs[12]:
        import sys as _sys
        _audio_mod_dir = os.path.join(BASE_DIR, 'scripts')
        if _audio_mod_dir not in _sys.path:
            _sys.path.insert(0, _audio_mod_dir)

        try:
            from audio.db          import init_db, upsert_project, create_project, update_project_source_url, update_project_pronunciation_map, save_chapter, save_chapter_summary, list_projects, list_chapters, get_playback_state, get_latest_listened_chapter, get_latest_listened_all_projects, delete_chapter, delete_chapters, delete_project
            from audio.tts_engine  import synthesize_text, synthesize_sample, prepare_text_for_speech, VOICE_NAMES, VOICES
            from audio.crawler     import crawl_chapter, fetch_series_chapters, _fetch_zenith_chapter_by_id_or_slug
            from audio.r2_uploader import upload_mp3, delete_mp3, ensure_playable_url
            from audio.summarizer  import estimate_tokens, summarize_chapter, summary_source_hash
            from epub_generator    import create_epub
            _audio_imports_ok = True
        except ImportError as _e:
            _audio_imports_ok = False
            _audio_import_err = str(_e)

        render_editorial_page_header(
            "🎧 Audio Converter & EPUB Studio",
            "Crawl chương truyện → Google Cloud TTS → Cloudflare R2 → Nghe mọi lúc & đóng gói Ebook .EPUB.",
            badge="● Audio Studio",
            badge_tone="teal",
        )

        if not _audio_imports_ok:
            st.error(f"❌ Không load được module Audio: `{_audio_import_err}`")
            st.info("Chạy: `pip install beautifulsoup4 httpx boto3 sqlalchemy` rồi restart app.")
        else:
        # Init DB (create tables if needed)
            try:
                init_db()
            except Exception as _dbe:
                st.warning(f"⚠️ Không thể khởi tạo Audio DB: {_dbe}")

        # ── Helper: slugify ──────────────────────────────────────────────
        def _slugify(text: str) -> str:
            import re as _re
            s = text.lower().strip()
            s = _re.sub(r'[^\w\s-]', '', s)
            s = _re.sub(r'[\s_]+', '-', s)
            return s[:80]

        # ── Helper: estimate MP3 duration (bytes / ~16kBps CBR 128kbps) ──
        def _estimate_duration(mp3_bytes: bytes) -> float:
            return round(len(mp3_bytes) / 16000, 1)

        def _fmt_duration(secs: float) -> str:
            m, s = divmod(int(secs), 60)
            return f"{m}:{s:02d}"

        # ── Sub-tabs ─────────────────────────────────────────────────────
        aud_sub = st.tabs(["🌐 Crawl & Generate Audio", "📚 Crawl & Export EPUB", "📻 Playlist & Player", "🗂️ Manage Projects", "📝 Chapter Summaries"])

        # ╔══════════════════════════════════════════════════════════════╗
        # ║  SUB-TAB 0 – CRAWL & GENERATE                              ║
        # ╚══════════════════════════════════════════════════════════════╝
        with aud_sub[0]:
            st.markdown("### 🌐 Crawl & Generate Audio")

            # ── Source selection ─────────────────────────────────────────
            src_type = st.radio(
                "Nguồn văn bản:",
                ["🌐 Web URL (Crawl)", "✍️ Dán văn bản", "🤖 Novel Agent (Translated)"],
                horizontal=True,
                key="aud_src_type",
            )

            crawl_text  = ""
            crawl_title = ""
            crawl_url   = ""
            na_proj_slug = ""
            selected_web_chapter_ids = None

            if src_type == "🌐 Web URL (Crawl)":
                crawl_site = st.selectbox(
                    "Website:",
                    ["CZBooks", "Novelib", "Cherry Mist", "ZenithTL", "Hyacinth Bloom", "Mistmint Haven", "PIE NOVELS", "BL Reads", "KnoxT", "URL tùy chỉnh"],
                    key="aud_crawl_site",
                )
                crawl_presets = {
                    "CZBooks": "https://czbooks.net/n/sk4ei1pgock",
                    "Novelib": "https://novelib.com/story/the-green-tea-bottom-differentiated-into-a-top-tier-alpha/",
                    "Cherry Mist": "https://cherrymist.cafe/story/the-unruly-hero-became-younger/",
                    "ZenithTL": "https://zenithtls.com/series/69c05aa00db09eb6934e5625",
                    "Hyacinth Bloom": "https://hyacinthbloom.com/series/earth-heros-retirement-project/",
                    "Mistmint Haven": "https://www.mistminthaven.com/novels/rolling-in-bed-with-the-male-lead",
                    "PIE NOVELS": "https://pienovels.com/novels/ill-raise-the-villain-who-killed-me/",
                    "BL Reads": "https://blreads.tech/story/the-demon-king-has-face-blindness-book/",
                    "KnoxT": "https://knoxt.space/after-marking-the-protagonist-a/",
                    "URL tùy chỉnh": "",
                }
                crawl_url = st.text_input(
                    "URL truyện / chương truyện:",
                    value=crawl_presets[crawl_site],
                    key=f"aud_crawl_url_{crawl_site}",
                )

                col_b1, col_b2 = st.columns(2)
                with col_b1:
                    btn_single = st.button("🔍 Crawl 1 Chương", key="aud_preview_crawl", use_container_width=True)
                with col_b2:
                    btn_series = st.button("📋 Lấy Danh Sách Chương", key="aud_fetch_series_list", use_container_width=True)

                if btn_single:
                    with st.spinner("Đang crawl nội dung chương…"):
                        try:
                            result = crawl_chapter(crawl_url)
                            st.session_state['aud_crawl_result'] = result
                            st.session_state.pop('aud_series_data', None)
                            st.session_state.pop('aud_crawled_chapters_list', None)
                            st.session_state.pop('aud_crawled_chapter_ids', None)
                            st.session_state.pop('aud_sel_chapters_multiselect', None)
                            st.session_state.pop('aud_chapter_list_source_url', None)
                            st.success(f"✅ Crawl thành công! **{result['title']}** – {result['word_count']:,} từ")
                        except Exception as _ce:
                            st.error(f"❌ Crawl thất bại: {_ce}")

                if btn_series:
                    with st.spinner("Đang tải danh sách chương từ series…"):
                        try:
                            series_data = fetch_series_chapters(crawl_url)
                            chapter_list_source_url = crawl_url.strip()
                            series_data['source_url'] = chapter_list_source_url
                            st.session_state['aud_series_data'] = series_data
                            st.session_state['aud_chapter_list_source_url'] = chapter_list_source_url
                            st.session_state.pop('aud_crawl_result', None)
                            st.session_state.pop('aud_crawled_chapters_list', None)
                            st.session_state.pop('aud_crawled_chapter_ids', None)
                            st.session_state.pop('aud_sel_chapters_multiselect', None)
                            st.success(f"✅ Tìm thấy **{len(series_data['chapters'])}** chương trong series **{series_data['series_title']}**!")
                        except Exception as _se:
                            st.error(f"❌ Lấy danh sách chương thất bại: {_se}")

                # Render Chapter Selection UI if series data is loaded
                if 'aud_series_data' in st.session_state:
                    s_data = st.session_state['aud_series_data']
                    st.markdown(f"#### 📖 Series: **{s_data['series_title']}** ({len(s_data['chapters'])} chương)")

                    ch_options = [
                        f"[Ch {c['chapter_number']}] {c['title']}" + (" (Locked)" if c.get('price', 0) > 0 else "")
                        for c in s_data['chapters']
                    ]
                    ch_mapping = {
                        f"[Ch {c['chapter_number']}] {c['title']}" + (" (Locked)" if c.get('price', 0) > 0 else ""): c
                        for c in s_data['chapters']
                    }

                    sel_col1, sel_col2, sel_col3 = st.columns(3)
                    with sel_col1:
                        if st.button("Chọn 5 chương đầu", key="aud_sel_top5"):
                            # Update the widget's own state. A separate key leaves the
                            # multiselect stuck on its previous value after reruns.
                            st.session_state['aud_sel_chapters_multiselect'] = ch_options[:5]
                    with sel_col2:
                        if st.button("Chọn 10 chương đầu", key="aud_sel_top10"):
                            st.session_state['aud_sel_chapters_multiselect'] = ch_options[:10]
                    with sel_col3:
                        if st.button("Chọn tất cả chương", key="aud_sel_all"):
                            st.session_state['aud_sel_chapters_multiselect'] = ch_options

                    default_sel = ch_options[:3] if ch_options else []

                    selected_keys = st.multiselect(
                        "Chọn các chương muốn crawl text để tạo audio:",
                        ch_options,
                        default=default_sel,
                        key="aud_sel_chapters_multiselect",
                    )
                    selected_web_chapter_ids = [ch_mapping[k]['id'] for k in selected_keys]

                    if st.button("📥 Crawl Nội Dung Các Chương Đã Chọn", key="aud_crawl_selected_chs_btn", type="primary"):
                        if not selected_keys:
                            st.warning("⚠️ Vui lòng chọn ít nhất 1 chương!")
                        else:
                            crawled_list = []
                            failed_crawls = []
                            prog_bar = st.progress(0)
                            status_txt = st.empty()

                            for idx, k in enumerate(selected_keys):
                                ch_info = ch_mapping[k]
                                status_txt.text(f"Đang crawl [{idx+1}/{len(selected_keys)}]: {ch_info['title']}…")
                                try:
                                    c_res = crawl_chapter(ch_info['url'])
                                    crawled_list.append({
                                        'id': ch_info['id'],
                                        'chapter_number': ch_info['chapter_number'],
                                        'title': f"Ch {ch_info['chapter_number']} - {c_res['title']}" if "Ch " not in c_res['title'] else c_res['title'],
                                        'full_text': c_res['full_text'],
                                        'word_count': c_res['word_count'],
                                        'url': ch_info['url'],
                                    })
                                except Exception as _e:
                                    failed_crawls.append(ch_info['title'])
                                    st.error(f"❌ Lỗi crawl {ch_info['title']}: {str(_e)[:200]}")
                                prog_bar.progress((idx + 1) / len(selected_keys))

                            status_txt.empty()
                            prog_bar.empty()
                            if crawled_list:
                                st.session_state['aud_crawled_chapters_list'] = crawled_list
                                st.session_state['aud_crawled_chapter_ids'] = [
                                    item['id'] for item in crawled_list
                                ]
                                st.success(f"🎉 Đã crawl thành công **{len(crawled_list)}/{len(selected_keys)}** chương!")
                            if failed_crawls:
                                st.error(f"⚠️ **Crawl thất bại {len(failed_crawls)} chương**: {', '.join(failed_crawls)}. Các chương này CHƯA được thêm vào danh sách tạo audio.")

                if 'aud_crawled_chapters_list' in st.session_state:
                    c_list = st.session_state['aud_crawled_chapters_list']
                    total_words = sum(item['word_count'] for item in c_list)
                    st.markdown(f"### 📦 Đã sẵn sàng {len(c_list)} chương ({total_words:,} từ)")
                    for item in c_list:
                        with st.expander(f"📄 {item['title']} ({item['word_count']:,} từ)", expanded=False):
                            st.text(item['full_text'][:1000] + ("…" if len(item['full_text']) > 1000 else ""))

                elif 'aud_crawl_result' in st.session_state:
                    r = st.session_state['aud_crawl_result']
                    crawl_title = r['title']
                    crawl_text  = r['full_text']
                    crawl_url   = r['url']
                    with st.expander(f"📄 Preview: {crawl_title} ({r['word_count']:,} từ)", expanded=False):
                        st.text(crawl_text[:1500] + ("…" if len(crawl_text) > 1500 else ""))

            elif src_type == "✍️ Dán văn bản":
                crawl_title = st.text_input(
                    "Tên chương / tiêu đề audio:",
                    placeholder="Ví dụ: Earth Hero’s Retirement Project 123",
                    key="aud_paste_title",
                ).strip()
                crawl_text = st.text_area(
                    "Dán nội dung cần chuyển thành audio:",
                    height=300,
                    placeholder="Dán văn bản vào đây…",
                    key="aud_paste_text",
                ).strip()
                if crawl_text:
                    st.caption(f"📝 {len(crawl_text.split()):,} từ")

            else:  # Novel Agent
                na_all_proj = na_list_projects()
                if not na_all_proj:
                    st.warning("⚠️ Chưa có Novel Agent project nào. Tạo project ở tab 🤖 Novel Agent trước.")
                else:
                    na_proj_slug = st.selectbox("Chọn project:", na_all_proj, key="aud_na_proj")
                    if na_proj_slug:
                        na_cfg      = na_load_config(na_proj_slug)
                        na_chapters = na_list_chapters(na_proj_slug)
                        na_chapters_with_trans = [
                            ch for ch in na_chapters
                            if os.path.exists(os.path.join(na_chapter_dir(na_proj_slug, ch), 'translation.md'))
                        ]
                        if not na_chapters_with_trans:
                            st.info("Chưa có chương nào được dịch trong project này.")
                        else:
                            sel_chs = st.multiselect(
                                "Chọn chương muốn convert sang audio:",
                                na_chapters_with_trans,
                                key="aud_na_sel_chapters",
                            )
                            if sel_chs:
                                # Read selected chapter translation
                                all_texts = []
                                for ch in sel_chs:
                                    tp = os.path.join(na_chapter_dir(na_proj_slug, ch), 'translation.md')
                                    with open(tp, 'r', encoding='utf-8') as _f:
                                        all_texts.append((ch, _f.read()))
                                st.session_state['aud_na_texts'] = all_texts
                                st.success(f"✅ Đã load {len(sel_chs)} chương từ **{na_cfg.get('title', na_proj_slug)}**")
                            else:
                                # Do not synthesize a stale selection from a previous
                                # project or an earlier multiselect value.
                                st.session_state.pop('aud_na_texts', None)

            st.divider()

            # ── TTS Settings ─────────────────────────────────────────────
            st.markdown("#### ⚙️ Cài đặt Giọng đọc (Google Cloud TTS)")

            col_v, col_r, col_p = st.columns([3, 1, 1])
            with col_v:
                aud_voice = st.selectbox("Giọng đọc:", VOICE_NAMES, index=0, key="aud_voice_sel")
            with col_r:
                aud_rate  = st.slider("Tốc độ:", 0.5, 2.0, 1.0, 0.05, key="aud_rate")
            with col_p:
                aud_pitch = st.slider("Cao độ:", -10.0, 10.0, 0.0, 0.5, key="aud_pitch")

            lang_code, google_voice_name, edge_voice_name = VOICES[aud_voice]
            active_voice_name = google_voice_name or edge_voice_name
        
            # ── Pronunciation Mapping Expander ───────────────────────────
            with st.expander("🗣️ Sửa Phát Âm Tên Nhân Vật Hàn Quốc (Pronunciation Map)", expanded=False):
                enhance_expressive_speech = st.checkbox(
                    "Diễn cảm tiếng thở gấp và lời nói lắp",
                    value=True,
                    key="aud_enhance_expressive_speech",
                    help=(
                        "Chuyển các cue như *gasp*, (gasps) thành tiếng cảm thán và "
                        "đọc W-wait / I-I-I thành lời lặp có khoảng nghỉ tự nhiên."
                    ),
                )
                use_korean_rules = st.checkbox(
                    "Tự động tối ưu các âm tiết tiếng Hàn dễ đọc sai (Hyun→Hyeon, Cheon→Chun, Seong→Sung, Eun→Un...)",
                    value=True,
                    key="aud_use_korean_rules",
                )
                st.caption("Bảng thay thế phát âm tên riêng (Mỗi dòng một cặp: `TênGốc => CáchĐọcĐúng`):")

                # ── Determine default map text (per-project if Novel Agent or Audio Project) ──
                _is_na = src_type == "🤖 Novel Agent (Translated)" and na_proj_slug
                _aud_projs = list_projects() if not _is_na else []
                _aud_map_proj = None

                if _is_na:
                    # 1) Try loading saved pronunciation map for Novel Agent project
                    _saved_map = na_load_pronunciation_map(na_proj_slug)
                    if _saved_map:
                        default_map_text = _saved_map
                        _map_is_new = False
                    else:
                        # 2) First-time: seed from character memory
                        _map_is_new = True
                        default_map_text = ""
                        try:
                            mem = na_load_memory(na_proj_slug)
                            chars = mem.get("characters", [])
                            if chars:
                                _seed_lines = [f"{c.get('name','')} => {c.get('name','')}" for c in chars if c.get('name')]
                                if _seed_lines:
                                    default_map_text = "\n".join(_seed_lines)
                        except Exception:
                            pass
                        if not default_map_text:
                            default_map_text = "Hyunjae => Hyeon-jae\nTaewon => Tae-won\nCheon => Chun\nAhin => Ah-hin"
                    _map_widget_key = f"aud_custom_name_map_raw_na_{na_proj_slug}"
                elif _aud_projs:
                    _selected_proj_idx = st.selectbox(
                        "Lưu / tải Pronunciation Map cho Audio Project:",
                        range(len(_aud_projs)),
                        format_func=lambda i: f"📂 {_aud_projs[i].title}" + (" (Đã lưu map)" if _aud_projs[i].pronunciation_map else " (Chưa có map)"),
                        key="aud_map_proj_selector",
                    )
                    _aud_map_proj = _aud_projs[_selected_proj_idx]
                    _saved_map = _aud_map_proj.pronunciation_map
                    _map_is_new = not bool(_saved_map)
                    default_map_text = _saved_map if _saved_map else "Hyunjae => Hyeon-jae\nTaewon => Tae-won\nCheon => Chun\nAhin => Ah-hin"
                    _map_widget_key = f"aud_custom_name_map_raw_ap_{_aud_map_proj.id}"
                else:
                    default_map_text = "Hyunjae => Hyeon-jae\nTaewon => Tae-won\nCheon => Chun\nAhin => Ah-hin"
                    _map_is_new = False
                    _map_widget_key = "aud_custom_name_map_raw"

                if _is_na and _map_is_new:
                    st.info("💡 Chưa có pronunciation map cho project này. Đã seed từ danh sách nhân vật — chỉnh sửa rồi nhấn **Lưu** để lưu lại.")
                elif not _is_na and _aud_map_proj and _map_is_new:
                    st.info(f"💡 Chưa có pronunciation map riêng cho Audio Project **{_aud_map_proj.title}**. Chỉnh sửa rồi nhấn **Lưu** để lưu lại.")

                custom_name_map_raw = st.text_area(
                    "Định dạng: `TênGốc => CáchĐọcPhátÂm`",
                    value=default_map_text,
                    height=150,
                    key=_map_widget_key,
                )

                if _is_na:
                    _proj_label = na_load_config(na_proj_slug).get('title', na_proj_slug)
                    _save_col, _status_col = st.columns([2, 3])
                    with _save_col:
                        if st.button(
                            "💾 Lưu pronunciation map",
                            key=f"aud_save_pron_map_{na_proj_slug}",
                            use_container_width=True,
                        ):
                            na_save_pronunciation_map(na_proj_slug, custom_name_map_raw)
                            st.success(f"✅ Đã lưu pronunciation map cho **{_proj_label}**")
                    with _status_col:
                        if not _map_is_new:
                            st.caption(f"📂 Map đã lưu · project: **{_proj_label}**")
                elif _aud_map_proj:
                    _save_col, _status_col = st.columns([2, 3])
                    with _save_col:
                        if st.button(
                            "💾 Lưu pronunciation map",
                            key=f"aud_save_pron_map_ap_{_aud_map_proj.id}",
                            use_container_width=True,
                        ):
                            update_project_pronunciation_map(_aud_map_proj.id, custom_name_map_raw)
                            st.success(f"✅ Đã lưu pronunciation map cho Audio Project **{_aud_map_proj.title}**")
                            st.rerun()
                    with _status_col:
                        if not _map_is_new:
                            st.caption(f"📂 Map đã lưu · Audio Project: **{_aud_map_proj.title}**")

            def _parse_custom_name_map(raw_text: str) -> dict[str, str]:
                mapping = {}
                if not raw_text:
                    return mapping
                for line in raw_text.splitlines():
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    parts = None
                    for sep in ["=>", "->", ":"]:
                        if sep in line:
                            parts = line.split(sep, 1)
                            break
                    if parts and len(parts) == 2:
                        k, v = parts[0].strip(), parts[1].strip()
                        if k and v:
                            mapping[k] = v
                return mapping

            custom_name_map = _parse_custom_name_map(custom_name_map_raw)

            # Let users audition the exact names/phrases they are tuning instead of
            # relying only on the generic voice sample below.
            _pronunciation_seed = ", ".join(list(custom_name_map)[:4])
            if _pronunciation_seed and not _pronunciation_seed.endswith((".", "!", "?")):
                _pronunciation_seed += "."
            _pronunciation_test_key = f"{_map_widget_key}_pronunciation_test"
            _pronunciation_result_key = f"{_map_widget_key}_pronunciation_result"
            with st.container(border=True):
                st.markdown("##### 🎧 Kiểm tra phát âm")
                st.caption(
                    "Nhập tên hoặc một câu ngắn để nghe với pronunciation map và cài đặt giọng hiện tại."
                )
                pronunciation_test_text = st.text_input(
                    "Nội dung cần nghe thử:",
                    value=_pronunciation_seed,
                    placeholder="Ví dụ: Hyunjae gọi điện cho Taewon." if lang_code.startswith("vi") else "Ví dụ: Hyunjae called Taewon.",
                    key=_pronunciation_test_key,
                ).strip()

                if pronunciation_test_text:
                    pronunciation_processed_text = prepare_text_for_speech(
                        pronunciation_test_text,
                        language_code=lang_code,
                        custom_map=custom_name_map,
                        use_default_korean=use_korean_rules,
                        enhance_expressive_speech=enhance_expressive_speech,
                    )
                    st.caption("TTS sẽ đọc:")
                    st.code(pronunciation_processed_text, language=None)

                if st.button(
                    "🔊 Nghe thử phát âm",
                    key=f"{_pronunciation_test_key}_button",
                    use_container_width=True,
                    disabled=not bool(pronunciation_test_text),
                ):
                    with st.spinner("Đang tạo bản nghe thử phát âm..."):
                        try:
                            pronunciation_audio = synthesize_sample(
                                voice_label=aud_voice,
                                sample_text=pronunciation_test_text,
                                speaking_rate=aud_rate,
                                pitch=aud_pitch,
                                custom_map=custom_name_map,
                                use_default_korean=use_korean_rules,
                                enhance_expressive_speech=enhance_expressive_speech,
                            )
                            st.session_state[_pronunciation_result_key] = {
                                "audio": pronunciation_audio,
                                "source": pronunciation_test_text,
                                "processed": pronunciation_processed_text,
                            }
                        except Exception as _pte:
                            st.error(f"❌ Lỗi thử phát âm: {_pte}")

                pronunciation_result = st.session_state.get(_pronunciation_result_key)
                if pronunciation_result:
                    st.audio(pronunciation_result["audio"], format="audio/mp3")
                    if pronunciation_result["source"] != pronunciation_test_text:
                        st.caption(
                            f"Bản audio phía trên được tạo từ: {pronunciation_result['source']}"
                        )

            c_info, c_test = st.columns([3, 2])
            with c_info:
                st.caption(f"🎤 Model: `{active_voice_name}` · Rate: `{aud_rate}x` · Pitch: `{aud_pitch:+.1f}st`")
            with c_test:
                if st.button("🔊 Nghe thử giọng (Voice Test)", key="aud_test_voice_btn", use_container_width=True):
                    with st.spinner("Đang tạo sample voice..."):
                        try:
                            sample_bytes = synthesize_sample(
                                voice_label=aud_voice,
                                speaking_rate=aud_rate,
                                pitch=aud_pitch,
                                custom_map=custom_name_map,
                                use_default_korean=use_korean_rules,
                                enhance_expressive_speech=enhance_expressive_speech,
                            )
                            st.session_state["aud_sample_audio"] = sample_bytes
                        except Exception as _ste:
                            st.error(f"❌ Lỗi thử giọng: {_ste}")

            if "aud_sample_audio" in st.session_state:
                st.markdown("**🔊 Bản nghe thử (Voice Sample Preview):**")
                st.audio(st.session_state["aud_sample_audio"], format="audio/mp3")

            st.divider()

            # ── Audio project destination ────────────────────────────────
            if src_type == "🌐 Web URL (Crawl)":
                if 'aud_series_data' in st.session_state:
                    default_proj_title = st.session_state['aud_series_data'].get('series_title') or (crawl_title or "Crawled Series")
                else:
                    default_proj_title = crawl_title or "Untitled Crawl"
            elif src_type == "✍️ Dán văn bản":
                default_proj_title = crawl_title or "Pasted Audio"
            else:
                na_cfg_t = na_load_config(na_proj_slug) if na_proj_slug else {}
                default_proj_title = na_cfg_t.get('title', na_proj_slug or "Novel Agent")

            save_projects = list_projects()
            save_modes = ["➕ Tạo project mới"]
            if save_projects:
                save_modes.append("📂 Lưu vào project có sẵn")
            save_mode = st.radio(
                "Lưu audio vào:",
                save_modes,
                horizontal=True,
                key="aud_save_mode",
            )
            selected_save_project = None
            proj_title_input = default_proj_title
            if save_mode == "📂 Lưu vào project có sẵn":
                selected_save_project = st.selectbox(
                    "Chọn Audio Project:",
                    save_projects,
                    format_func=lambda p: f"{p.title} ({len(list_chapters(p.id))} audio)",
                    key="aud_existing_project",
                )
                if selected_save_project:
                    st.caption(f"Audio mới sẽ được thêm vào **{selected_save_project.title}**.")
            else:
                proj_title_input = st.text_input(
                    "Tên Project Audio:",
                    value=default_proj_title,
                    key="aud_proj_title",
                )

            with st.expander("📝 AI Chapter Summary", expanded=False):
                aud_generate_summaries = st.checkbox(
                    "Tạo summary và lưu vào DB cho từng chapter",
                    value=True,
                    key="aud_generate_summaries",
                )
                sum_col1, sum_col2 = st.columns(2)
                with sum_col1:
                    aud_summary_model = st.selectbox(
                        "Model:",
                        [
                            "gemini-3.1-flash-lite",
                            "gemini-3.5-flash-lite",
                            # "gemini-2.5-flash",
                        ],
                        key="aud_summary_model",
                    )
                with sum_col2:
                    aud_summary_language = st.selectbox(
                        "Ngôn ngữ summary:",
                        ["Tiếng Việt", "English"],
                        key="aud_summary_language",
                    )
                st.caption("Chapter ngắn dùng 1 AI call; chapter dài tự chia phần và hợp nhất. Hash nội dung giúp tránh tạo lại summary không cần thiết.")

            # ── Generate button ──────────────────────────────────────────
            can_generate = False
            if src_type == "🌐 Web URL (Crawl)":
                crawled_chapters = st.session_state.get('aud_crawled_chapters_list')
                crawled_ids = st.session_state.get('aud_crawled_chapter_ids')
                selection_matches_crawl = (
                    selected_web_chapter_ids is None
                    or crawled_ids == selected_web_chapter_ids
                )
                if crawled_chapters and not selection_matches_crawl:
                    st.warning("⚠️ Danh sách chương đã chọn đã thay đổi. Hãy crawl lại các chương đã chọn trước khi synthesize.")
                if (crawled_chapters and selection_matches_crawl) or crawl_text.strip():
                    can_generate = True
            elif src_type == "✍️ Dán văn bản" and crawl_text.strip():
                can_generate = True
            elif src_type == "🤖 Novel Agent (Translated)" and st.session_state.get('aud_na_texts'):
                can_generate = True

            if st.button("🎙️ Synthesize & Upload to R2", disabled=not can_generate,
                         type="primary", key="aud_gen_btn", use_container_width=True):

                # Determine source_type value
                db_src_type = {
                    "🌐 Web URL (Crawl)": "web_crawler",
                    "✍️ Dán văn bản": "pasted_text",
                    "🤖 Novel Agent (Translated)": "novel_agent",
                }[src_type]
                # Save only the URL explicitly used by "Lấy Danh Sách Chương".
                # A single crawled chapter URL is not a project-level source URL.
                db_src_url = (
                    st.session_state.get('aud_chapter_list_source_url')
                    if db_src_type == "web_crawler"
                    else None
                )

                if selected_save_project is not None:
                    proj = selected_save_project
                    if db_src_url:
                        try:
                            proj = update_project_source_url(proj.id, db_src_url)
                        except Exception as _dbe:
                            st.error(f"DB error khi lưu URL danh sách chương: {_dbe}")
                            st.stop()
                    proj_slug = proj.project_slug
                else:
                    try:
                        proj = create_project(
                            title=proj_title_input or "Audio Project",
                            source_type=db_src_type,
                            source_url=db_src_url,
                        )
                        proj_slug = proj.project_slug
                    except Exception as _dbe:
                        st.error(f"DB error khi tạo project: {_dbe}")
                        st.stop()

                if custom_name_map_raw and proj:
                    try:
                        update_project_pronunciation_map(proj.id, custom_name_map_raw)
                    except Exception:
                        pass

                # Build list of (chapter_slug, chapter_title, text)
                if db_src_type == "web_crawler":
                    if st.session_state.get('aud_crawled_chapters_list'):
                        tasks = [
                            (_slugify(item['title']), item['title'], item['full_text'])
                            for item in st.session_state['aud_crawled_chapters_list']
                        ]
                    else:
                        tasks = [(_slugify(crawl_title or "chapter-1"), crawl_title or "Chapter 1", crawl_text)]
                elif db_src_type == "pasted_text":
                    tasks = [(_slugify(crawl_title or "chapter-1"), crawl_title or "Chapter 1", crawl_text)]
                else:
                    tasks = [
                        (_slugify(ch_id), ch_id.replace('_', ' ').title(), text)
                        for ch_id, text in st.session_state.get('aud_na_texts', [])
                    ]

                existing_chapters = list_chapters(proj.id)
                existing_by_slug = {ch.chapter_slug: ch for ch in existing_chapters}
                existing_by_title_slug = {_slugify(ch.title): ch for ch in existing_chapters}
                existing_by_num = {ch.chapter_number: ch for ch in existing_chapters}

                next_chapter_number = max((ch.chapter_number for ch in existing_chapters), default=0) + 1
                allocated_slugs = set(existing_by_slug.keys())

                unique_tasks = []
                for raw_slug, ch_title, ch_text in tasks:
                    base_slug = raw_slug or "chapter"
                    matched_ch = None

                    if base_slug in existing_by_slug:
                        matched_ch = existing_by_slug[base_slug]
                    elif _slugify(ch_title) in existing_by_title_slug:
                        matched_ch = existing_by_title_slug[_slugify(ch_title)]
                    else:
                        num_match = _re.search(r'(?:ch(?:apter)?\.?\s*|#\s*)(\d+)', ch_title, _re.IGNORECASE)
                        if num_match:
                            ch_num = int(num_match.group(1))
                            if ch_num in existing_by_num:
                                matched_ch = existing_by_num[ch_num]

                    if matched_ch:
                        target_slug = matched_ch.chapter_slug
                        target_num = matched_ch.chapter_number
                    else:
                        target_slug = base_slug
                        suffix = 2
                        while target_slug in allocated_slugs:
                            target_slug = f"{base_slug}-{suffix}"
                            suffix += 1
                        target_num = next_chapter_number
                        next_chapter_number += 1

                    allocated_slugs.add(target_slug)
                    unique_tasks.append((target_slug, target_num, ch_title, ch_text))
                tasks = unique_tasks

                total_tasks = len(tasks)
                prog_bar = st.progress(0, text="Bắt đầu synthesis…")
                completed_tasks = 0
                failed_tasks = []
                summary_completed = 0
                summary_failed = []

                for idx, (ch_slug, ch_number, ch_title, ch_text) in enumerate(tasks):
                    prog_bar.progress(min(1.0, idx / total_tasks), text=f"🔊 Synthesizing: {ch_title}…")
                    try:
                        mp3_bytes = synthesize_text(
                            text=ch_text,
                            voice_label=aud_voice,
                            speaking_rate=aud_rate,
                            pitch=aud_pitch,
                            custom_map=custom_name_map,
                            use_default_korean=use_korean_rules,
                            enhance_expressive_speech=enhance_expressive_speech,
                        )
                    except Exception as _te:
                        st.error(f"❌ TTS thất bại cho `{ch_title}`: {_te}")
                        failed_tasks.append(ch_title)
                        continue

                    prog_bar.progress(min(1.0, (idx + 0.6) / total_tasks), text=f"☁️ Uploading to R2: {ch_title}…")
                    try:
                        audio_url = upload_mp3(mp3_bytes, proj_slug, ch_slug)
                    except Exception as _r2e:
                        st.error(f"❌ Upload R2 thất bại cho `{ch_title}`: {_r2e}")
                        failed_tasks.append(ch_title)
                        continue

                    duration = _estimate_duration(mp3_bytes)
                    chapter_summary = None
                    chapter_summary_hash = None
                    if aud_generate_summaries:
                        prog_bar.progress(min(1.0, (idx + 0.8) / total_tasks), text=f"📝 Summarizing: {ch_title}…")
                        try:
                            chapter_summary_hash = summary_source_hash(ch_text)

                            def _summary_generate(prompt, max_tokens):
                                return generate_with_retry(
                                    aud_summary_model,
                                    prompt,
                                    "You are a precise novel chapter summarizer. Return only the requested summary.",
                                    status_w=st,
                                    retries=5,
                                    temp=0.2,
                                    max_output_tokens=max_tokens,
                                )

                            chapter_summary, _summary_stats = summarize_chapter(
                                ch_text,
                                ch_title,
                                _summary_generate,
                                language=aud_summary_language,
                            )
                            summary_completed += 1
                        except Exception as _sum_error:
                            summary_failed.append(ch_title)
                            st.warning(f"⚠️ Không tạo được summary cho `{ch_title}`: {_sum_error}")
                    try:
                        save_chapter(
                            project_id=proj.id,
                            chapter_number=ch_number,
                            chapter_slug=ch_slug,
                            title=ch_title,
                            audio_url=audio_url,
                            duration_seconds=duration,
                            text_content=ch_text,
                            voice_label=aud_voice,
                            word_count=len(ch_text.split()),
                            summary_text=chapter_summary,
                            summary_model=aud_summary_model if chapter_summary else None,
                            summary_source_hash=chapter_summary_hash if chapter_summary else None,
                        )
                    except Exception as _se:
                        st.error(f"❌ Không lưu được metadata cho `{ch_title}`: {_se}")
                        failed_tasks.append(ch_title)
                        continue

                    completed_tasks += 1
                    prog_bar.progress(min(1.0, (idx + 1) / total_tasks), text=f"✅ Xong: {ch_title}")

                if failed_tasks:
                    prog_bar.progress(1.0, text=f"⚠️ Hoàn thành {completed_tasks}/{total_tasks} chương")
                    st.warning(
                        f"Đã tạo **{completed_tasks}/{total_tasks}** chương. "
                        f"Thất bại: {', '.join(failed_tasks)}."
                    )
                else:
                    prog_bar.progress(1.0, text="✅ Hoàn thành tất cả!")
                    st.success(f"🎉 Đã tạo audio cho **{completed_tasks}** chương và lưu lên Cloudflare R2!")
                    if aud_generate_summaries:
                        st.success(f"📝 Đã tạo và lưu **{summary_completed}/{total_tasks}** chapter summaries vào DB.")
                        if summary_failed:
                            st.warning(f"Summary thất bại: {', '.join(summary_failed)}. Có thể tạo lại trong tab **📝 Chapter Summaries**.")
                    st.info("👉 Chuyển sang tab **📻 Playlist & Player** để nghe.")
                    # Keep the complete input batch and selection in session state.
                    # This lets the user continue from the successful conversion
                    # without having to crawl, paste, or select the chapters again.

        # ╔══════════════════════════════════════════════════════════════╗
        # ║  SUB-TAB 1 – CRAWL & EXPORT EPUB                           ║
        # ╚══════════════════════════════════════════════════════════════╝
        with aud_sub[1]:
            render_section_header(
                "📚 Crawl Web & Chuyển Sang EPUB",
                "Trích xuất nội dung từ các trang web truyện (Cherry Mist, ZenithTL, Hyacinth Bloom, Mistmint Haven, PIE NOVELS...) và đóng gói thành Ebook chuẩn .EPUB",
                right_badge="EPUB Builder",
            )

            epub_src_type = st.radio(
                "Nguồn dữ liệu EPUB:",
                ["🌐 Crawl từ Web URL", "🤖 Từ Novel Agent (Bản Dịch AI)", "🗂️ Từ Audio Project trong DB", "✍️ Dán văn bản thủ công"],
                horizontal=True,
                key="epub_src_type"
            )

            if epub_src_type == "🌐 Crawl từ Web URL":
                epub_crawl_site = st.selectbox(
                    "Website nguồn:",
                    ["CZBooks", "Novelib", "Cherry Mist", "ZenithTL", "Hyacinth Bloom", "Mistmint Haven", "PIE NOVELS", "URL tùy chỉnh"],
                    key="epub_crawl_site"
                )
                epub_presets = {
                    "CZBooks": "https://czbooks.net/n/sk4ei1pgock",
                    "Novelib": "https://novelib.com/story/the-green-tea-bottom-differentiated-into-a-top-tier-alpha/",
                    "Cherry Mist": "https://cherrymist.cafe/story/the-unruly-hero-became-younger/",
                    "ZenithTL": "https://zenithtls.com/series/69c05aa00db09eb6934e5625",
                    "Hyacinth Bloom": "https://hyacinthbloom.com/series/earth-heros-retirement-project/",
                    "Mistmint Haven": "https://www.mistminthaven.com/novels/rolling-in-bed-with-the-male-lead",
                    "PIE NOVELS": "https://pienovels.com/novels/ill-raise-the-villain-who-killed-me/",
                    "URL tùy chỉnh": "",
                }
                epub_crawl_url = st.text_input(
                    "URL truyện / chương truyện:",
                    value=epub_presets[epub_crawl_site],
                    key=f"epub_url_{epub_crawl_site}"
                )

                col_ep1, col_ep2, col_ep3 = st.columns([2, 3, 2])
                with col_ep1:
                    btn_epub_single = st.button("🔍 Crawl 1 Chương", key="epub_single_btn", use_container_width=True)
                with col_ep2:
                    btn_epub_series = st.button("📋 Lấy Danh Sách Series", key="epub_series_btn", use_container_width=True)
                with col_ep3:
                    btn_epub_refresh = st.button("🔄 Tải lại (Mới)", key="epub_series_refresh_btn", use_container_width=True, help="Tải trực tiếp từ web bỏ qua bộ nhớ đệm")

                if btn_epub_single and epub_crawl_url:
                    with st.spinner("Đang crawl nội dung chương…"):
                        try:
                            res = crawl_chapter(epub_crawl_url)
                            st.session_state['epub_crawled_chapters'] = [{
                                'title': res['title'],
                                'paragraphs': res['paragraphs'],
                                'full_text': res['full_text'],
                                'word_count': res['word_count']
                            }]
                            st.session_state['epub_suggested_title'] = res['title']
                            st.success(f"✅ Crawl 1 chương thành công! **{res['title']}** – {res['word_count']:,} từ")
                        except Exception as _ex:
                            st.error(f"❌ Lỗi crawl chương: {_ex}")

                if (btn_epub_series or btn_epub_refresh) and epub_crawl_url:
                    force_ref = bool(btn_epub_refresh)
                    spin_msg = "Đang tải danh sách series từ web..." if force_ref else "Đang đọc danh sách series (Cache/Web)…"
                    with st.spinner(spin_msg):
                        try:
                            s_data = fetch_series_chapters(epub_crawl_url, force_refresh=force_ref)
                            st.session_state['epub_series_data'] = s_data
                            st.session_state['epub_suggested_title'] = s_data['series_title']
                            cache_tag = " (Web trực tiếp)" if force_ref else " (Bộ nhớ đệm / Disk Cache)"
                            st.success(f"✅ Tìm thấy **{len(s_data['chapters'])}** chương trong series **{s_data['series_title']}**{cache_tag}!")
                        except Exception as _ex:
                            st.error(f"❌ Lỗi lấy danh sách series: {_ex}")

                if 'epub_series_data' in st.session_state:
                    s_data = st.session_state['epub_series_data']
                    st.markdown(f"#### 📖 Series: **{s_data['series_title']}** ({len(s_data['chapters'])} chương)")
                    ch_opts = [f"[Ch {c['chapter_number']}] {c['title']}" for c in s_data['chapters']]
                    ch_map = {f"[Ch {c['chapter_number']}] {c['title']}": c for c in s_data['chapters']}

                    sc1, sc2, sc3 = st.columns(3)
                    with sc1:
                        if st.button("Chọn 10 chương đầu", key="epub_sel_top10"):
                            st.session_state['epub_sel_chs_widget'] = ch_opts[:10]
                    with sc2:
                        if st.button("Chọn 50 chương đầu", key="epub_sel_top50"):
                            st.session_state['epub_sel_chs_widget'] = ch_opts[:50]
                    with sc3:
                        if st.button("Chọn tất cả chương", key="epub_sel_all"):
                            st.session_state['epub_sel_chs_widget'] = ch_opts

                    selected_keys = st.multiselect(
                        "Chọn các chương muốn crawl và xuất sang EPUB:",
                        ch_opts,
                        default=ch_opts[:10] if ch_opts else [],
                        key="epub_sel_chs_widget"
                    )

                    if st.button("📥 Crawl Nội Dung Các Chương Đã Chọn", key="epub_crawl_sel_btn", type="primary", use_container_width=True):
                        if not selected_keys:
                            st.warning("⚠️ Vui lòng chọn ít nhất 1 chương!")
                        else:
                            crawled_list = []
                            prog_bar = st.progress(0)
                            status_txt = st.empty()
                            for idx, k in enumerate(selected_keys):
                                ch_info = ch_map[k]
                                status_txt.text(f"Đang crawl [{idx+1}/{len(selected_keys)}]: {ch_info['title']}…")
                                try:
                                    c_res = crawl_chapter(ch_info['url'])
                                    ch_display_title = c_res['title']
                                    if f"Ch {ch_info['chapter_number']}" not in ch_display_title and f"Chương {ch_info['chapter_number']}" not in ch_display_title:
                                        ch_display_title = f"Chương {ch_info['chapter_number']}: {c_res['title']}"
                                    crawled_list.append({
                                        'title': ch_display_title,
                                        'paragraphs': c_res['paragraphs'],
                                        'full_text': c_res['full_text'],
                                        'word_count': c_res['word_count']
                                    })
                                except Exception as _ex:
                                    st.error(f"❌ Lỗi crawl {ch_info['title']}: {_ex}")
                                prog_bar.progress((idx + 1) / len(selected_keys))
                            status_txt.empty()
                            prog_bar.empty()
                            if crawled_list:
                                st.session_state['epub_crawled_chapters'] = crawled_list
                                st.success(f"🎉 Đã crawl thành công **{len(crawled_list)}** chương để tạo EPUB!")

            elif epub_src_type == "🤖 Từ Novel Agent (Bản Dịch AI)":
                na_all_proj = na_list_projects()
                if not na_all_proj:
                    st.info("Chưa có Novel Agent project nào. Bạn có thể dịch truyện ở tab **🤖 Novel Agent**.")
                else:
                    sel_na_slug = st.selectbox(
                        "Chọn Novel Agent Project nguồn:",
                        na_all_proj,
                        key="epub_na_proj_select"
                    )
                    if sel_na_slug:
                        na_cfg = na_load_config(sel_na_slug)
                        na_chs = na_list_chapters(sel_na_slug)
                        translated_chs = [
                            ch for ch in na_chs
                            if os.path.exists(os.path.join(na_chapter_dir(sel_na_slug, ch), 'translation.md'))
                        ]
                        if not translated_chs:
                            st.warning(f"Project **{na_cfg.get('title', sel_na_slug)}** chưa có chương nào được dịch.")
                        else:
                            st.markdown(f"#### 📖 Project: **{na_cfg.get('title', sel_na_slug)}** ({len(translated_chs)} chương đã dịch)")

                            sc1, sc2, sc3 = st.columns(3)
                            with sc1:
                                if st.button("Chọn 10 chương đầu", key="epub_na_sel_10"):
                                    st.session_state['epub_na_sel_chs_widget'] = translated_chs[:10]
                            with sc2:
                                if st.button("Chọn 50 chương đầu", key="epub_na_sel_50"):
                                    st.session_state['epub_na_sel_chs_widget'] = translated_chs[:50]
                            with sc3:
                                if st.button("Chọn tất cả chương", key="epub_na_sel_all"):
                                    st.session_state['epub_na_sel_chs_widget'] = translated_chs

                            sel_translated_chs = st.multiselect(
                                "Chọn các chương đã dịch để xuất sang EPUB:",
                                translated_chs,
                                default=st.session_state.get('epub_na_sel_chs_widget', translated_chs),
                                key="epub_na_sel_chs_widget"
                            )

                            if st.button("📥 Nạp Các Chương Dịch Để Xuất EPUB", key="epub_load_na_btn", type="primary", use_container_width=True):
                                if not sel_translated_chs:
                                    st.warning("⚠️ Vui lòng chọn ít nhất 1 chương!")
                                else:
                                    from epub_generator import parse_translation_md_for_epub
                                    crawled_list = []
                                    for ch in sel_translated_chs:
                                        ch_dir = na_chapter_dir(sel_na_slug, ch)
                                        tp = os.path.join(ch_dir, 'translation.md')
                                        meta_p = os.path.join(ch_dir, 'meta.json')
                                        crawled_list.append(parse_translation_md_for_epub(tp, ch, meta_p))
                                    st.session_state['epub_crawled_chapters'] = crawled_list
                                    st.session_state['epub_suggested_title'] = na_cfg.get('title', sel_na_slug)
                                    st.success(f"✅ Đã nạp thành công **{len(crawled_list)}** chương bản dịch từ **{na_cfg.get('title', sel_na_slug)}**!")

            elif epub_src_type == "🗂️ Từ Audio Project trong DB":
                all_projs = list_projects()
                if not all_projs:
                    st.info("Chưa có project nào trong Database.")
                else:
                    sel_p_idx = st.selectbox(
                        "Chọn project nguồn:",
                        range(len(all_projs)),
                        format_func=lambda i: f"{all_projs[i].title} ({len(list_chapters(all_projs[i].id))} chương)",
                        key="epub_db_proj_idx"
                    )
                    sel_p = all_projs[sel_p_idx]
                    p_chapters = list_chapters(sel_p.id)

                    if st.button(f"🔄 Nạp {len(p_chapters)} Chương Từ Project **{sel_p.title}**", key="epub_load_proj_btn", use_container_width=True):
                        crawled_list = []
                        for ch in p_chapters:
                            if ch.text_content:
                                paragraphs = [p.strip() for p in ch.text_content.split("\n\n") if p.strip()]
                                crawled_list.append({
                                    'title': ch.title,
                                    'paragraphs': paragraphs,
                                    'full_text': ch.text_content,
                                    'word_count': ch.word_count or len(ch.text_content.split())
                                })
                        st.session_state['epub_crawled_chapters'] = crawled_list
                        st.session_state['epub_suggested_title'] = sel_p.title
                        st.success(f"✅ Đã nạp **{len(crawled_list)}** chương từ project **{sel_p.title}**!")

            else: # Manual text input
                manual_title = st.text_input("Tiêu đề chương:", value="Chương 1", key="epub_man_title")
                manual_text = st.text_area("Nội dung chương:", height=250, key="epub_man_text")
                if st.button("➕ Thêm Chương Vào Danh Sách EPUB", key="epub_add_man_btn"):
                    if manual_text.strip():
                        paras = [p.strip() for p in manual_text.split("\n\n") if p.strip()]
                        cur = st.session_state.get('epub_crawled_chapters', [])
                        cur.append({
                            'title': manual_title.strip(),
                            'paragraphs': paras,
                            'full_text': manual_text,
                            'word_count': len(manual_text.split())
                        })
                        st.session_state['epub_crawled_chapters'] = cur
                        st.success(f"✅ Đã thêm '{manual_title}'! Tổng cộng {len(cur)} chương.")

            # ── METADATA & EPUB GENERATION SECTION ──
            if 'epub_crawled_chapters' in st.session_state and st.session_state['epub_crawled_chapters']:
                chs = st.session_state['epub_crawled_chapters']
                total_words = sum(c.get('word_count', 0) for c in chs)

                st.divider()
                st.markdown(f"### ⚙️ Cấu Hình & Đóng Gói File EPUB ({len(chs)} chương · {total_words:,} từ)")

                col_m1, col_m2 = st.columns(2)
                with col_m1:
                    book_title = st.text_input("Tên Sách (Book Title):", value=st.session_state.get('epub_suggested_title', 'Web Novel'), key="epub_meta_title")
                    book_author = st.text_input("Tác Giả / Nguồn (Author):", value="Web Novel / Rin Translation", key="epub_meta_author")
                    book_lang = st.selectbox("Ngôn ngữ sách:", ["vi", "en", "kr", "zh"], index=0, key="epub_meta_lang")
                with col_m2:
                    book_desc = st.text_area("Mô tả / Tóm tắt sách (Description):", value="", height=110, key="epub_meta_desc")
                    cover_file = st.file_uploader("Ảnh bìa (Cover Image - tùy chọn):", type=["jpg", "jpeg", "png", "webp"], key="epub_cover_file")

                cover_bytes = None
                cover_fname = "cover.jpg"
                if cover_file is not None:
                    cover_bytes = cover_file.getvalue()
                    cover_fname = cover_file.name

                if st.button("⚡ Đóng Gói Tạo File EPUB", key="epub_build_btn", type="primary", use_container_width=True):
                    with st.spinner("Đang tạo stylesheet, TOC và đóng gói EPUB..."):
                        try:
                            from epub_generator import create_epub
                            epub_bytes = create_epub(
                                title=book_title,
                                author=book_author,
                                chapters=chs,
                                description=book_desc,
                                language=book_lang,
                                cover_bytes=cover_bytes,
                                cover_filename=cover_fname
                            )
                            st.session_state['epub_ready_bytes'] = epub_bytes
                            eb_fname = f"{_slugify(book_title)}.epub"
                            st.session_state['epub_ready_filename'] = eb_fname
                            st.session_state['epub_ready_info'] = na_save_and_get_epub_download_info(eb_fname, epub_bytes)
                            st.success("🎉 Đã đóng gói thành công file EPUB!")
                        except Exception as _e:
                            st.error(f"❌ Lỗi đóng gói EPUB: {_e}")

                if 'epub_ready_bytes' in st.session_state:
                    eb_bytes = st.session_state['epub_ready_bytes']
                    eb_name = st.session_state.get('epub_ready_filename', 'book.epub')
                    eb_info = st.session_state.get('epub_ready_info')
                    size_mb = len(eb_bytes) / (1024 * 1024)

                    st.info(f"📊 **Thông tin File EPUB**: Dung lượng: **{size_mb:.2f} MB** | Số chương: **{len(chs)}** | Tổng từ: **{total_words:,}**")
                    if eb_info:
                        render_epub_download_box(eb_name, eb_bytes, eb_info, key_prefix="epub_audio_tab")
                    else:
                        st.download_button(
                            label=f"📥 Tải Về Máy {eb_name} ({size_mb:.2f} MB)",
                            data=eb_bytes,
                            file_name=eb_name,
                            mime="application/epub+zip",
                            type="primary",
                            use_container_width=True,
                            key="epub_download_btn"
                        )

            # ── Kho File EPUB đã xuất trên hệ thống ──
            output_epub_dir = os.path.join(BASE_DIR, 'output', 'epub')
            if os.path.exists(output_epub_dir):
                all_epubs = [f for f in os.listdir(output_epub_dir) if f.lower().endswith('.epub')]
                if all_epubs:
                    st.divider()
                    with st.expander(f"📁 Kho File EPUB Đã Xuất Trên Hệ Thống ({len(all_epubs)} files) - Bấm Để Tải Hoặc Lấy Link", expanded=False):
                        st.caption("Toàn bộ các file EPUB đã được tạo và lưu trữ trên máy chủ. Bạn có thể tải ngay hoặc sao chép link tải trực tiếp:")
                        for idx, ep_file in enumerate(sorted(all_epubs, key=lambda x: os.path.getmtime(os.path.join(output_epub_dir, x)), reverse=True)):
                            ep_p = os.path.join(output_epub_dir, ep_file)
                            ep_sz = os.path.getsize(ep_p) / (1024 * 1024)
                            ep_mtime = datetime.fromtimestamp(os.path.getmtime(ep_p)).strftime("%d/%m/%Y %H:%M")
                            ep_info_item = na_save_and_get_epub_download_info(ep_file)
                            
                            c_f1, c_f2, c_f3, c_f4, c_f5, c_f6 = st.columns([3.5, 1.3, 1.0, 1.1, 1.3, 1.2])
                            sync_item_path = os.path.join(BASE_DIR, 'output', 'epub_sync', ep_file)
                            is_synced = os.path.exists(sync_item_path)
                            with c_f1:
                                sync_badge = " · ✅ Đã Sync" if is_synced else ""
                                st.markdown(f"📖 **{ep_file}** ({ep_sz:.2f} MB){sync_badge}")
                                st.caption(f"🕒 {ep_mtime} | 🔗 Link: [{ep_info_item['lan_url']}]({ep_info_item['lan_url']})")
                            with c_f2:
                                if st.button(
                                    "🔄 Sync lại" if is_synced else "📤 Sync",
                                    key=f"sync_stored_ep_{idx}",
                                    use_container_width=True,
                                    help="Chép sang output/epub_sync cho Syncthing"
                                ):
                                    na_push_epub_to_sync(ep_file)
                                    st.toast(f"✅ Đã đẩy {ep_file} vào thư mục Sync!")
                                    st.rerun()
                            with c_f3:
                                if st.button(
                                    "📶 BT",
                                    key=f"bt_stored_ep_{idx}",
                                    use_container_width=True,
                                    help="Gửi file EPUB qua Bluetooth (fsquirt)"
                                ):
                                    ok_bt, msg_bt = na_send_epub_bluetooth(ep_file)
                                    if ok_bt:
                                        st.toast(f"📶 Đã mở Bluetooth gửi: {ep_file}", icon="📶")
                                    else:
                                        st.error(f"❌ Lỗi Bluetooth: {msg_bt}")
                            with c_f4:
                                if st.button(
                                    "📲 ADB",
                                    key=f"adb_stored_ep_{idx}",
                                    use_container_width=True,
                                    help="Đẩy thẳng EPUB sang máy đọc sách qua ADB"
                                ):
                                    ok_adb, msg_adb = na_send_epub_adb(ep_file)
                                    if ok_adb:
                                        st.toast(f"📲 {msg_adb}", icon="📲")
                                    else:
                                        st.error(f"❌ ADB: {msg_adb}")
                            with c_f5:
                                with open(ep_p, 'rb') as _ff:
                                    st.download_button(
                                        "⬇️ Lưu máy",
                                        data=_ff.read(),
                                        file_name=ep_file,
                                        mime="application/epub+zip",
                                        key=f"dl_stored_ep_{idx}",
                                        use_container_width=True
                                    )
                            with c_f6:
                                st.link_button("🔗 Link Tải", url=ep_info_item['lan_url'], use_container_width=True)
                            st.markdown("<hr style='margin:4px 0 8px 0; border:none; border-top:1px dashed rgba(0,0,0,0.1);'>", unsafe_allow_html=True)

        # ╔══════════════════════════════════════════════════════════════╗
        # ║  SUB-TAB 2 – PLAYLIST & PLAYER                             ║
        # ╚══════════════════════════════════════════════════════════════╝
        with aud_sub[2]:
            st.markdown("### 📻 Audio Playlist & Player")

            all_audio_projects = list_projects()
            if not all_audio_projects:
                st.info("Chưa có audio project nào. Tạo project ở tab **🌐 Crawl & Generate** trước.")
            else:
                latest_map = get_latest_listened_all_projects()
                proj_labels = []
                for p in all_audio_projects:
                    if p.id in latest_map:
                        num, title, pos = latest_map[p.id]
                        proj_labels.append(f"{p.title} ({p.source_type}) ── 🎧 Đã nghe: #{num} - {title}")
                    else:
                        proj_labels.append(f"{p.title} ({p.source_type})")

                sel_proj_idx = st.selectbox(
                    "Chọn project:",
                    range(len(all_audio_projects)),
                    format_func=lambda i: proj_labels[i],
                    key="aud_player_proj",
                )
                sel_proj = all_audio_projects[sel_proj_idx]
                chapters = list_chapters(sel_proj.id)

                if not chapters:
                    st.info("Project này chưa có chương nào.")
                else:
                    # ── Chapter selection & latest listened record ───────
                    latest_ch, latest_pos = get_latest_listened_chapter(sel_proj.id)
                    default_ch_idx = 0
                    if latest_ch:
                        for idx, c in enumerate(chapters):
                            if c.id == latest_ch.id:
                                default_ch_idx = idx
                                break

                    ch_labels = [f"#{ch.chapter_number} – {ch.title}" for ch in chapters]
                    sel_ch_key = f"aud_sel_chapter_{sel_proj.id}"
                    sel_ch_idx = st.selectbox(
                        "Bắt đầu từ chương:",
                        range(len(chapters)),
                        index=default_ch_idx,
                        format_func=lambda i: ch_labels[i],
                        key=sel_ch_key,
                    )

                    active_ch = chapters[sel_ch_idx]
                    curr_pos = latest_pos if (latest_ch and latest_ch.id == active_ch.id) else 0.0

                    if latest_ch:
                        pos_m = int(latest_pos // 60)
                        pos_s = int(latest_pos % 60)
                        pos_str = f"{pos_m}:{pos_s:02d}" if latest_pos > 2 else "Đầu chương"
                        st.info(f"🎧 **Lần nghe gần nhất của project này:** Chương #{latest_ch.chapter_number} – **{latest_ch.title}** (Vị trí: `{pos_str}`)")

                    # ── Build playlist JSON for JS ────────────────────────
                    import json as _json
                    _ch_playlist = []
                    for _ch in chapters:
                        _ch_url = ensure_playable_url(_ch.audio_url, sel_proj.project_slug, _ch.chapter_slug)
                        _ch_resume = get_playback_state(_ch.id)
                        _ch_playlist.append({
                            "idx":      chapters.index(_ch),
                            "id":       _ch.id,
                            "title":    _ch.title,
                            "url":      _ch_url or "",
                            "duration": _ch.duration_seconds,
                            "words":    _ch.word_count,
                            "voice":    _ch.voice_label or "—",
                            "resume":   _ch_resume,
                            "num":      _ch.chapter_number,
                        })
                    _playlist_json = _json.dumps(_ch_playlist)
                    _proj_title_js = sel_proj.title.replace("'", "\\'")


                    # ── Unified Player + Playlist component ──────────────
                    player_html = f"""<!DOCTYPE html>
    <html><head><meta charset="utf-8"><style>
    *{{box-sizing:border-box;margin:0;padding:0}}
    body{{font-family:'Inter',-apple-system,BlinkMacSystemFont,sans-serif;background:transparent;color:#2D2A26;padding:2px}}
    .player-card{{background:#FCFBF7;border:1px solid rgba(45,42,38,0.12);border-radius:14px;padding:1.15rem 1.35rem 1rem;margin-bottom:.9rem;box-shadow:0 2px 10px rgba(45,42,38,0.06)}}
    .now-label{{font-size:.66rem;letter-spacing:.1em;text-transform:uppercase;color:#0D9488;font-weight:700;margin-bottom:.25rem}}
    .np-title{{font-family:'Merriweather',Georgia,serif;font-size:1.02rem;font-weight:700;color:#2D2A26;margin-bottom:.15rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
    .np-meta{{font-size:.74rem;color:#6E675F;margin-bottom:.75rem}}
    audio{{width:100%;border-radius:8px;outline:none;margin-bottom:.6rem;accent-color:#0D9488}}
    .controls{{display:flex;gap:.4rem;flex-wrap:wrap;align-items:center}}
    .btn{{background:#EFECE6;border:1px solid rgba(45,42,38,0.14);border-radius:8px;color:#2D2A26;font-weight:500;padding:.3rem .75rem;cursor:pointer;font-size:.76rem;transition:all .15s;white-space:nowrap}}
    .btn:hover{{background:rgba(13,148,136,0.10);border-color:#0D9488;color:#0F766E}}
    .btn:disabled{{opacity:.35;cursor:not-allowed}}
    .autoplay-wrap{{margin-left:auto;display:flex;align-items:center;gap:.35rem;font-size:.75rem;color:#6E675F;cursor:pointer;user-select:none}}
    .autoplay-wrap input{{accent-color:#0D9488;cursor:pointer}}
    .section-label{{font-size:.66rem;letter-spacing:.1em;text-transform:uppercase;color:#6E675F;font-weight:700;margin:.5rem 0 .35rem}}
    .playlist{{display:flex;flex-direction:column;gap:.32rem}}
    .pl-item{{display:flex;align-items:center;gap:.6rem;padding:.48rem .75rem;border-radius:10px;background:#FCFBF7;border:1px solid rgba(45,42,38,0.10);transition:background .13s,border-color .13s}}
    .pl-item:hover{{background:#EFECE6;border-color:rgba(13,148,136,0.35)}}
    .pl-item.active{{background:rgba(13,148,136,0.10);border-color:#0D9488}}
    .pl-play{{display:inline-flex;align-items:center;justify-content:center;width:1.8rem;height:1.8rem;flex:0 0 1.8rem;border:1px solid rgba(13,148,136,0.35);border-radius:999px;background:#FCFBF7;color:#0D9488;font-size:.78rem;cursor:pointer;transition:background .13s,color .13s,border-color .13s}}
    .pl-play:hover{{background:#0D9488;color:#fff;border-color:#0D9488}}
    .pl-play:focus-visible{{outline:2px solid #0D9488;outline-offset:2px}}
    .pl-item.active .pl-play{{background:#0D9488;color:#fff;border-color:#0D9488}}
    .pl-info{{flex:1;min-width:0}}
    .pl-name{{font-size:.8rem;font-weight:600;color:#2D2A26;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
    .pl-sub{{font-size:.68rem;color:#6E675F;margin-top:.03rem}}
    .pl-dl{{font-size:.68rem;background:rgba(13,148,136,0.10);color:#0F766E;border-radius:6px;padding:.12rem .45rem;white-space:nowrap;text-decoration:none;font-weight:600}}
    .pl-dl:hover{{background:rgba(13,148,136,0.20)}}
    </style></head><body>
    <div class="player-card">
      <div class="now-label">▶ NOW PLAYING</div>
      <div class="np-title" id="np-title">—</div>
      <div class="np-meta" id="np-meta">—</div>
      <audio id="aud" controls preload="auto"></audio>
      <div class="controls">
        <button class="btn" onclick="seek(-15)">⏮ -15s</button>
        <button class="btn" id="btn-prev" onclick="playPrev()">⏪ Prev</button>
        <button class="btn" id="btn-next" onclick="playNext()">Next ⏩</button>
        <button class="btn" onclick="seek(30)">+30s ⏭</button>
        <button class="btn" id="btn-speed" onclick="cycleSpeed()">🐇 1.0×</button>
        <a class="btn" id="btn-dl" href="#" target="_blank" download>⬇ MP3</a>
        <label class="autoplay-wrap"><input type="checkbox" id="chk-auto" checked> Auto-next</label>
      </div>
    </div>
    <div class="section-label">📋 Playlist — {_proj_title_js}</div>
    <div class="playlist" id="playlist"></div>
    <script>
    (function(){{
      var PL={_playlist_json};
      var cur={sel_ch_idx};
      var aud=document.getElementById('aud');
      function fmt(s){{s=Math.round(s||0);var m=Math.floor(s/60),r=s%60;return m+':'+(r<10?'0':'')+r;}}
      function syncPlayButtons(){{
        document.querySelectorAll('.pl-item').forEach(function(el,i){{
          el.classList.toggle('active',i===cur);
          var button=el.querySelector('.pl-play');
          var isPlaying=i===cur&&!aud.paused;
          button.textContent=isPlaying?'❚❚':'▶';
          button.setAttribute('aria-label',(isPlaying?'Pause ':'Play ')+PL[i].title);
        }});
      }}
      function loadTrack(idx,play){{
        if(idx<0||idx>=PL.length)return;
        cur=idx;
        var ch=PL[idx];
        document.getElementById('np-title').textContent='#'+ch.num+' '+ch.title;
        document.getElementById('np-meta').textContent='🎤 '+ch.voice+'  ·  ⏱ '+fmt(ch.duration)+'  ·  📝 '+ch.words.toLocaleString()+' từ'+(ch.resume>2?'  ·  ▶ Resume: '+fmt(ch.resume):'');
        document.getElementById('btn-dl').href=ch.url||'#';
        aud.src=ch.url;aud.load();
        if(ch.resume>2){{aud.addEventListener('loadedmetadata',function h(){{aud.currentTime=ch.resume;aud.removeEventListener('loadedmetadata',h);}});}}
        if(play){{aud.play().catch(function(){{}});}}
        document.getElementById('btn-prev').disabled=(idx===0);
        document.getElementById('btn-next').disabled=(idx===PL.length-1);
        syncPlayButtons();
      }}
      function playPrev(){{if(cur>0)loadTrack(cur-1,true);}}
      function playNext(){{if(cur<PL.length-1)loadTrack(cur+1,true);}}
      function seek(s){{aud.currentTime=Math.max(0,aud.currentTime+s);}}
      var speeds=[0.75,1.0,1.25,1.5,1.75,2.0],si=1;
      function cycleSpeed(){{si=(si+1)%speeds.length;aud.playbackRate=speeds[si];document.getElementById('btn-speed').textContent='🐇 '+speeds[si]+'×';}}
      aud.addEventListener('play',syncPlayButtons);
      aud.addEventListener('pause',syncPlayButtons);
      aud.addEventListener('ended',function(){{if(document.getElementById('chk-auto').checked)playNext();}});
      var pl=document.getElementById('playlist');
      PL.forEach(function(ch,i){{
        var el=document.createElement('div');
        el.className='pl-item';
        el.innerHTML='<button type="button" class="pl-play">▶</button>'
          +'<div class="pl-info"><div class="pl-name">#'+ch.num+' '+ch.title+'</div>'
          +'<div class="pl-sub">⏱ '+fmt(ch.duration)+' · 📝 '+ch.words.toLocaleString()+' từ'+(ch.resume>2?' · ▶ '+fmt(ch.resume):'')+' </div></div>'
          +(ch.url?'<a class="pl-dl" href="'+ch.url+'" target="_blank" download onclick="event.stopPropagation()">⬇</a>':'');
        el.querySelector('.pl-play').setAttribute('aria-label','Play '+ch.title);
        el.querySelector('.pl-play').addEventListener('click',function(){{
          if(cur===i&&!aud.paused){{aud.pause();}}
          else if(cur===i&&aud.src){{aud.play().catch(function(){{}});}}
          else{{loadTrack(i,true);}}
        }});
        pl.appendChild(el);
      }});
      loadTrack(cur,false);
    }})();
    </script>
    </body></html>"""
                    # Expand to the complete playlist instead of nesting a scrolling list.
                    _player_h = 310 + len(chapters) * 58
                    from audio.player_component import render_audio_player
                    # Playback progress is persisted by the component in browser
                    # storage. It deliberately sends no component-value events, so
                    # listening never triggers a Streamlit rerun/loading cycle.
                    render_audio_player(
                        playlist=_ch_playlist,
                        initial_index=sel_ch_idx,
                        project_title=sel_proj.title,
                        project_id=sel_proj.id,
                    )



        # ╔══════════════════════════════════════════════════════════════╗
        # ║  SUB-TAB 3 – MANAGE PROJECTS                               ║
        # ╚══════════════════════════════════════════════════════════════╝
        with aud_sub[3]:
            st.markdown("### 🗂️ Quản lý Audio Projects")
            bulk_delete_notice = st.session_state.pop("aud_bulk_delete_notice", None)
            if bulk_delete_notice:
                st.success(bulk_delete_notice)
            bulk_delete_warning = st.session_state.pop("aud_bulk_delete_warning", None)
            if bulk_delete_warning:
                st.warning(bulk_delete_warning)

            # ── Create New Project Form ───────────────────────────────────
            with st.expander("➕ Tạo Audio Project Mới", expanded=False):
                with st.form("aud_create_proj_form", clear_on_submit=True):
                    new_proj_title = st.text_input(
                        "Tên project:",
                        placeholder="Ví dụ: Earth Hero's Retirement Project",
                        key="aud_new_proj_title_input",
                    )
                    new_proj_type = st.selectbox(
                        "Loại nguồn:",
                        ["web_crawler", "pasted_text", "novel_agent"],
                        key="aud_new_proj_type_input",
                    )
                    new_proj_url = st.text_input(
                        "Source URL (tùy chọn):",
                        placeholder="https://...",
                        key="aud_new_proj_url_input",
                    )
                    submitted_new = st.form_submit_button(
                        "🚀 Tạo Project", type="primary", use_container_width=True
                    )
                if submitted_new:
                    if not new_proj_title.strip():
                        st.warning("⚠️ Vui lòng nhập tên project.")
                    else:
                        try:
                            _new_proj = create_project(
                                title=new_proj_title.strip(),
                                source_type=new_proj_type,
                                source_url=new_proj_url.strip() or None,
                            )
                            st.success(f"✅ Đã tạo project **{_new_proj.title}** (slug: `{_new_proj.project_slug}`)")
                            st.rerun()
                        except Exception as _cpe:
                            st.error(f"❌ Lỗi tạo project: {_cpe}")

            st.divider()

            mgr_projects = list_projects()
            if not mgr_projects:
                st.info("Chưa có audio project nào.")
            else:
                mgr_latest_map = get_latest_listened_all_projects()
                for proj in mgr_projects:
                    proj_chapters = list_chapters(proj.id)
                    total_dur = sum(ch.duration_seconds for ch in proj_chapters)
                    with st.expander(
                        f"{'🌐' if proj.source_type == 'web_crawler' else '🤖'} "
                        f"**{proj.title}** – {len(proj_chapters)} chương · {_fmt_duration(total_dur)}",
                        expanded=False
                    ):
                        col_info, col_del = st.columns([4, 1])
                        with col_info:
                            st.caption(f"Slug: `{proj.project_slug}` · Type: `{proj.source_type}`")
                            if proj.source_url:
                                st.caption(f"URL: {proj.source_url}")
                            st.caption(f"Tạo lúc: {proj.created_at.strftime('%d/%m/%Y %H:%M') if proj.created_at else '—'}")
                            if proj.id in mgr_latest_map:
                                num, title, pos = mgr_latest_map[proj.id]
                                pos_m, pos_s = int(pos // 60), int(pos % 60)
                                pos_str = f"{pos_m}:{pos_s:02d}" if pos > 2 else "Đầu chương"
                                st.caption(f"🎧 Lần nghe gần nhất: **Chương #{num} – {title}** (`{pos_str}`)")

                        with st.expander("🗣️ Sửa phát âm tên nhân vật (Pronunciation Map)", expanded=False):
                            proj_map_text = st.text_area(
                                "Quy tắc thay thế phát âm (`TênGốc => CáchĐọcPhátÂm`):",
                                value=proj.pronunciation_map or "",
                                height=120,
                                key=f"mgr_pron_map_{proj.id}",
                            )
                            if st.button("💾 Lưu pronunciation map", key=f"mgr_save_pron_map_{proj.id}"):
                                update_project_pronunciation_map(proj.id, proj_map_text)
                                st.success(f"✅ Đã lưu pronunciation map cho **{proj.title}**")
                                st.rerun()

                        with col_del:
                            if st.button("🗑️ Xóa project", key=f"aud_del_proj_{proj.id}",
                                         type="secondary", use_container_width=True):
                                st.session_state[f'aud_del_proj_confirm_{proj.id}'] = True

                        if st.session_state.get(f'aud_del_proj_confirm_{proj.id}'):
                            st.warning("⚠️ Xác nhận xóa project và toàn bộ chapters?")
                            c1, c2 = st.columns(2)
                            with c1:
                                if st.button("✅ Xác nhận xóa", key=f"aud_del_proj_ok_{proj.id}",
                                             type="primary"):
                                    for ch in proj_chapters:
                                        try:
                                            delete_mp3(proj.project_slug, ch.chapter_slug)
                                        except Exception:
                                            pass
                                    delete_project(proj.id)
                                    st.session_state.pop(f'aud_del_proj_confirm_{proj.id}', None)
                                    st.success("Đã xóa project!")
                                    st.rerun()
                            with c2:
                                if st.button("❌ Huỷ", key=f"aud_del_proj_cancel_{proj.id}"):
                                    st.session_state.pop(f'aud_del_proj_confirm_{proj.id}', None)
                                    st.rerun()

                        if proj_chapters:
                            st.markdown("**Xóa nhiều chapters:**")
                            bulk_select_key = f"aud_bulk_chapters_{proj.id}"
                            bulk_chapter_ids = [ch.id for ch in proj_chapters]
                            bulk_chapter_map = {ch.id: ch for ch in proj_chapters}
                            bulk_col1, bulk_col2 = st.columns(2)
                            with bulk_col1:
                                if st.button("Chọn tất cả", key=f"aud_bulk_select_all_{proj.id}", use_container_width=True):
                                    st.session_state[bulk_select_key] = bulk_chapter_ids
                            with bulk_col2:
                                if st.button("Bỏ chọn", key=f"aud_bulk_clear_{proj.id}", use_container_width=True):
                                    st.session_state[bulk_select_key] = []

                            selected_bulk_ids = st.multiselect(
                                "Chọn chapters cần xóa:",
                                bulk_chapter_ids,
                                default=[],
                                format_func=lambda chapter_id: (
                                    f"#{bulk_chapter_map[chapter_id].chapter_number} — "
                                    f"{bulk_chapter_map[chapter_id].title}"
                                ),
                                key=bulk_select_key,
                            )
                            confirm_bulk_key = f"aud_bulk_delete_confirm_{proj.id}"
                            if st.button(
                                f"🗑️ Xóa {len(selected_bulk_ids)} chapters đã chọn",
                                key=f"aud_bulk_delete_{proj.id}",
                                disabled=not selected_bulk_ids,
                                use_container_width=True,
                            ):
                                st.session_state[confirm_bulk_key] = list(selected_bulk_ids)

                            pending_bulk_ids = st.session_state.get(confirm_bulk_key, [])
                            if pending_bulk_ids:
                                pending_bulk_ids = [
                                    chapter_id for chapter_id in pending_bulk_ids
                                    if chapter_id in bulk_chapter_map
                                ]
                                st.warning(
                                    f"⚠️ Xác nhận xóa vĩnh viễn **{len(pending_bulk_ids)} chapters** "
                                    f"khỏi project **{proj.title}** và Cloudflare R2?"
                                )
                                confirm_col1, confirm_col2 = st.columns(2)
                                with confirm_col1:
                                    if st.button(
                                        "✅ Xác nhận xóa chapters",
                                        key=f"aud_bulk_delete_ok_{proj.id}",
                                        type="primary",
                                        use_container_width=True,
                                    ):
                                        r2_delete_failures = []
                                        for chapter_id in pending_bulk_ids:
                                            chapter = bulk_chapter_map[chapter_id]
                                            try:
                                                delete_mp3(proj.project_slug, chapter.chapter_slug)
                                            except Exception as r2_delete_error:
                                                r2_delete_failures.append(
                                                    f"{chapter.title}: {str(r2_delete_error)[:100]}"
                                                )
                                        try:
                                            deleted_count = delete_chapters(proj.id, pending_bulk_ids)
                                            st.session_state.pop(confirm_bulk_key, None)
                                            st.session_state.pop(bulk_select_key, None)
                                            st.session_state["aud_bulk_delete_notice"] = (
                                                f"Đã xóa {deleted_count} chapters khỏi project {proj.title}."
                                            )
                                            if r2_delete_failures:
                                                st.session_state["aud_bulk_delete_warning"] = (
                                                    "Metadata DB đã xóa nhưng một số file R2 không xóa được: "
                                                    + "; ".join(r2_delete_failures)
                                                )
                                            st.rerun()
                                        except Exception as bulk_delete_error:
                                            st.error(f"Không thể xóa chapters trong DB: {bulk_delete_error}")
                                with confirm_col2:
                                    if st.button(
                                        "❌ Hủy",
                                        key=f"aud_bulk_delete_cancel_{proj.id}",
                                        use_container_width=True,
                                    ):
                                        st.session_state.pop(confirm_bulk_key, None)
                                        st.rerun()

                            st.divider()
                            st.markdown("**Chapters:**")
                            for ch in proj_chapters:
                                c_title, c_url, c_del = st.columns([4, 3, 1])
                                with c_title:
                                    st.markdown(f"**#{ch.chapter_number}** {ch.title} · _{_fmt_duration(ch.duration_seconds)}_")
                                with c_url:
                                    if ch.audio_url:
                                        st.markdown(f"[🔗 R2 URL]({ch.audio_url})")
                                with c_del:
                                    if st.button("🗑️", key=f"aud_del_ch_{ch.id}",
                                                 help="Xóa chapter này"):
                                        try:
                                            delete_mp3(proj.project_slug, ch.chapter_slug)
                                        except Exception:
                                            pass
                                        delete_chapter(ch.id)
                                        st.rerun()

        # ── SUB-TAB 4 – CHAPTER SUMMARIES ───────────────────────────────
        with aud_sub[4]:
            st.markdown("### 📝 AI Chapter Summaries")
            st.caption("Chọn nhiều chapter trong một project để tạo hoặc cập nhật summary. Nội dung và metadata được lưu trực tiếp trong DB.")

            summary_projects = list_projects()
            if not summary_projects:
                st.info("Chưa có Audio Project nào.")
            else:
                summary_project = st.selectbox(
                    "Chọn project:",
                    summary_projects,
                    format_func=lambda p: p.title,
                    key="aud_summary_project",
                )
                project_chapters = list_chapters(summary_project.id)
                if not project_chapters:
                    st.info("Project này chưa có chapter nào.")
                else:
                    chapter_by_id = {ch.id: ch for ch in project_chapters}
                    all_summary_ids = [ch.id for ch in project_chapters]
                    missing_summary_ids = [
                        ch.id for ch in project_chapters
                        if not ch.summary_text or ch.summary_source_hash != summary_source_hash(ch.text_content or "")
                    ]
                    summary_selection_key = f"aud_summary_chapters_{summary_project.id}"

                    pick_col1, pick_col2, pick_col3 = st.columns(3)
                    with pick_col1:
                        if st.button("Chọn 5 chapter thiếu", key=f"aud_sum_pick5_{summary_project.id}", use_container_width=True):
                            st.session_state[summary_selection_key] = missing_summary_ids[:5]
                    with pick_col2:
                        if st.button("Chọn tất cả chapter thiếu", key=f"aud_sum_pick_missing_{summary_project.id}", use_container_width=True):
                            st.session_state[summary_selection_key] = missing_summary_ids
                    with pick_col3:
                        if st.button("Chọn tất cả", key=f"aud_sum_pick_all_{summary_project.id}", use_container_width=True):
                            st.session_state[summary_selection_key] = all_summary_ids

                    selected_summary_ids = st.multiselect(
                        "Chapters cần summary:",
                        all_summary_ids,
                        default=missing_summary_ids[:5],
                        format_func=lambda chapter_id: (
                            f"{'✅' if chapter_by_id[chapter_id].summary_text else '⬜'} "
                            f"#{chapter_by_id[chapter_id].chapter_number} — {chapter_by_id[chapter_id].title}"
                        ),
                        key=summary_selection_key,
                    )

                    option_col1, option_col2, option_col3 = st.columns([2, 2, 1])
                    with option_col1:
                        batch_summary_model = st.selectbox(
                            "Model:",
                            [
                                "gemini-3.1-flash-lite",
                                "gemini-3.5-flash-lite",
                                # "gemini-2.5-flash",
                            ],
                            key="aud_batch_summary_model",
                        )
                    with option_col2:
                        batch_summary_language = st.selectbox(
                            "Ngôn ngữ:",
                            ["Tiếng Việt", "English"],
                            key="aud_batch_summary_language",
                        )
                    with option_col3:
                        force_summary = st.checkbox("Tạo lại", value=False, key="aud_force_summary")

                    estimated_batch_tokens = sum(
                        estimate_tokens(chapter_by_id[chapter_id].text_content or "")
                        for chapter_id in selected_summary_ids
                    )
                    st.caption(f"Ước tính input: ~{estimated_batch_tokens:,} tokens cho {len(selected_summary_ids)} chapter. Chapter không đổi sẽ được bỏ qua trừ khi bật **Tạo lại**.")

                    if st.button(
                        "✨ Generate & Save Summaries",
                        type="primary",
                        use_container_width=True,
                        disabled=not selected_summary_ids,
                        key="aud_batch_generate_summaries",
                    ):
                        if not rotator:
                            st.error("Chưa cấu hình GEMINI_API_KEY để tạo summary.")
                        else:
                            summary_progress = st.progress(0, text="Bắt đầu tạo summary…")
                            generated_count = 0
                            skipped_count = 0
                            failed_summaries = []
                            total_selected = len(selected_summary_ids)

                            for summary_index, chapter_id in enumerate(selected_summary_ids):
                                chapter = chapter_by_id[chapter_id]
                                chapter_text = chapter.text_content or ""
                                summary_progress.progress(
                                    summary_index / total_selected,
                                    text=f"📝 [{summary_index + 1}/{total_selected}] {chapter.title}",
                                )
                                if not chapter_text.strip():
                                    failed_summaries.append(f"{chapter.title} (không có text)")
                                    continue

                                source_hash = summary_source_hash(chapter_text)
                                if (
                                    not force_summary
                                    and chapter.summary_text
                                    and chapter.summary_source_hash == source_hash
                                ):
                                    skipped_count += 1
                                    continue

                                try:
                                    def _batch_summary_generate(prompt, max_tokens):
                                        return generate_with_retry(
                                            batch_summary_model,
                                            prompt,
                                            "You are a precise novel chapter summarizer. Return only the requested summary.",
                                            status_w=st,
                                            retries=5,
                                            temp=0.2,
                                            max_output_tokens=max_tokens,
                                        )

                                    summary_result, _batch_stats = summarize_chapter(
                                        chapter_text,
                                        chapter.title,
                                        _batch_summary_generate,
                                        language=batch_summary_language,
                                    )
                                    save_chapter_summary(
                                        chapter.id,
                                        summary_result,
                                        batch_summary_model,
                                        source_hash,
                                    )
                                    generated_count += 1
                                except Exception as summary_error:
                                    failed_summaries.append(f"{chapter.title} ({str(summary_error)[:120]})")

                            summary_progress.progress(1.0, text="✅ Hoàn tất chapter summaries")
                            st.success(f"Đã lưu **{generated_count}** summary; bỏ qua **{skipped_count}** chapter không đổi.")
                            if failed_summaries:
                                st.warning("Không thể tạo: " + "; ".join(failed_summaries))
                            project_chapters = list_chapters(summary_project.id)

                    st.divider()
                    st.markdown("#### Summaries đã lưu")
                    for chapter in project_chapters:
                        status_icon = "✅" if chapter.summary_text else "⬜"
                        with st.expander(
                            f"{status_icon} #{chapter.chapter_number} — {chapter.title}",
                            expanded=False,
                        ):
                            if chapter.summary_text:
                                st.markdown(chapter.summary_text)
                                summary_time = chapter.summarized_at.strftime('%d/%m/%Y %H:%M') if chapter.summarized_at else "—"
                                st.caption(f"Model: `{chapter.summary_model or '—'}` · Cập nhật: {summary_time}")
                            else:
                                st.caption("Chưa có summary.")

    # =================== TAB 13: ĐĂNG WORDPRESS ===================
if tabs.is_active(13):
    with tabs[13]:
        render_editorial_page_header(
            "🌐 Đăng Bài Lên WordPress",
            "Chuẩn hóa nội dung từ Notepad++, giữ nguyên gạch đầu dòng -, tách đoạn <p>, bọc chú thích [1], [2] và gắn category / thumbnail tự động.",
            badge="● lazyhowlteam.com",
            badge_tone="teal",
        )

        def format_chapter_for_wordpress(
            raw_text: str,
            custom_title: str = "",
            trans_name: str = "",
            beta_name: str = ""
        ):
            """
            Chuẩn hóa text chương từ Notepad++ sang HTML WordPress:
            - Nhận diện hoặc dùng tiêu đề chương tùy chỉnh
            - Nhận diện Trans & Beta thành <p><em>Trans: ...<br>Beta: ...</em></p>
            - Giữ nguyên dấu gạch đầu dòng '-' cho lời thoại (không tự chuyển sang bullet list)
            - Tách mỗi đoạn thành 1 thẻ <p>
            - Nhận diện các chú thích [1], [2] và gom thành khối Footnotes chuẩn cuối bài
            """
            if not raw_text or not raw_text.strip():
                return "", "", {"title": "", "trans": "", "beta": "", "footnotes_count": 0, "paragraphs_count": 0}

            lines = raw_text.strip().splitlines()
            title = custom_title.strip()
        
            extracted_trans = trans_name.strip()
            extracted_beta = beta_name.strip()
        
            start_idx = 0
        
            # 1. Tự động nhận diện tiêu đề từ dòng đầu tiên nếu chưa nhập
            if not title and len(lines) > 0:
                first_line = lines[0].strip()
                if re.match(r'^(Chương|Chapter|\d+|Hồi)\s*\d*', first_line, re.IGNORECASE):
                    title = first_line
                    start_idx = 1

            # 2. Tự động nhận diện Trans / Beta ở các dòng đầu
            i = start_idx
            while i < len(lines):
                line = lines[i].strip()
                if not line:
                    i += 1
                    continue
            
                m_trans = re.match(r'^(?:Trans|Translator|Dịch|Dịch giả)\s*:\s*(.+)$', line, re.IGNORECASE)
                if m_trans and not extracted_trans:
                    extracted_trans = m_trans.group(1).strip()
                    i += 1
                    continue
                
                m_beta = re.match(r'^(?:Beta|Editor|Edit|Biên tập)\s*:\s*(.+)$', line, re.IGNORECASE)
                if m_beta and not extracted_beta:
                    extracted_beta = m_beta.group(1).strip()
                    i += 1
                    continue
                
                m_comb = re.match(r'^Trans\s*:\s*(.+?)\s*[-|–/]\s*Beta\s*:\s*(.+)$', line, re.IGNORECASE)
                if m_comb and not extracted_trans and not extracted_beta:
                    extracted_trans = m_comb.group(1).strip()
                    extracted_beta = m_comb.group(2).strip()
                    i += 1
                    continue

                break

            remaining_lines = lines[i:]
        
            # 3. Phân tách chú thích (Footnotes) ở cuối bài
            footnote_defs = {}
            fn_section = False
            temp_body = []
        
            for l in remaining_lines:
                trimmed = l.strip()
                if not trimmed:
                    continue
                
                # Dấu hiệu bắt đầu khu vực chú thích
                if re.match(r'^(?:Chú thích|Ghi chú|Footnotes|Notes?)\s*:\s*$', trimmed, re.IGNORECASE):
                    fn_section = True
                    continue
                
                m_fn = re.match(r'^(?:\[(\d+)\]|(\d+)\.)\s*(.+)$', trimmed)
                if m_fn and (fn_section or len(temp_body) > 10):
                    fn_num = int(m_fn.group(1) or m_fn.group(2))
                    fn_text = m_fn.group(3).strip()
                    footnote_defs[fn_num] = fn_text
                    fn_section = True
                    continue
                
                if fn_section:
                    if footnote_defs:
                        last_k = max(footnote_defs.keys())
                        footnote_defs[last_k] += " " + trimmed
                    continue
                
                temp_body.append(trimmed)

            # 4. Tạo các khối HTML
            html_parts = []
        
            # Header Trans & Beta
            header_items = []
            if extracted_trans:
                header_items.append(f"Trans: {html_lib.escape(extracted_trans, quote=False)}")
            if extracted_beta:
                header_items.append(f"Beta: {html_lib.escape(extracted_beta, quote=False)}")
            
            if header_items:
                html_parts.append(f'<p><em>{"<br>".join(header_items)}</em></p>')
            
            # Thân bài
            for p in temp_body:
                escaped_p = html_lib.escape(p, quote=False)
            
                # Gắn link vào các thẻ [1], [2] trong đoạn văn
                def replace_fn_ref(match):
                    num = match.group(1)
                    return f'<sup class="fn"><a href="#fn-{num}" id="fnref-{num}">[{num}]</a></sup>'
                
                escaped_p = re.sub(r'\[(\d+)\]', replace_fn_ref, escaped_p)
                html_parts.append(f"<p>{escaped_p}</p>")
            
            # 5. Khối chú thích cuối bài (nếu có)
            if footnote_defs:
                html_parts.append("<hr />")
                html_parts.append("<p><strong>Chú thích:</strong></p>")
                html_parts.append('<ol class="wp-block-footnotes">')
                for k in sorted(footnote_defs.keys()):
                    fn_content = html_lib.escape(footnote_defs[k], quote=False)
                    html_parts.append(f'  <li id="fn-{k}">{fn_content} <a href="#fnref-{k}" aria-label="Quay lại đoạn văn">↩</a></li>')
                html_parts.append("</ol>")
            
            final_html = "\n\n".join(html_parts)
            meta = {
                "title": title,
                "trans": extracted_trans,
                "beta": extracted_beta,
                "footnotes_count": len(footnote_defs),
                "paragraphs_count": len(temp_body),
                "paragraphs": temp_body
            }
            return title, final_html, meta

        def generate_facebook_post(
            chapter_title: str,
            trans_name: str = "",
            beta_name: str = "",
            paragraphs: list = None,
            post_link: str = ""
        ) -> str:
            """Tự động tạo nội dung bài đăng Facebook theo đúng mẫu chuẩn của Howl Team."""
            # Trích xuất số chương hoặc khoảng chương (vd: 325 hoặc 325-327)
            m_chap = re.search(r'(?:chương|chap|chapter)?\s*(\d+(?:\s*[-–]\s*\d+)?)', chapter_title, re.IGNORECASE)
            if m_chap:
                chap_num_str = m_chap.group(1).replace(' ', '')
                header_line = f"S-Classes That I Raised chương {chap_num_str}:"
            elif chapter_title.strip():
                header_line = f"S-Classes That I Raised {chapter_title.strip()}:"
            else:
                header_line = "S-Classes That I Raised chương mới:"

            link_display = post_link if post_link else "https://lazyhowlteam.com/ (Link chương sau khi đăng)"

            caption = (
                f"{header_line}\n"
                f"{link_display}\n"
                f"________________________________________\n"
                f"Bản dịch thuộc về Howl Team. Vui lòng không reup dưới mọi hình thức. (¬_¬)"
            )
            return caption

        def wp_get_auth_header(username, app_password):
            clean_pwd = app_password.replace(" ", "").strip()
            credentials = f"{username.strip()}:{clean_pwd}"
            token = base64.b64encode(credentials.encode("utf-8")).decode("utf-8")
            return {"Authorization": f"Basic {token}"}

        def wp_test_connection(site_url, username, app_password):
            api_url = f"{site_url.rstrip('/')}/wp-json/wp/v2/users/me"
            headers = wp_get_auth_header(username, app_password)
            try:
                res = requests.get(api_url, headers=headers, timeout=10)
                if res.status_code == 200:
                    user_info = res.json()
                    return True, f"Kết nối thành công! Đăng nhập với tài khoản: **{user_info.get('name', username)}** (ID: {user_info.get('id')})"
                else:
                    return False, f"Lỗi xác thực ({res.status_code}): {res.text[:200]}"
            except Exception as e:
                return False, f"Lỗi kết nối tới {site_url}: {str(e)}"

        def wp_publish_post(site_url, username, app_password, title, html_content, category_id=2, featured_media_id=2930, status="publish"):
            api_url = f"{site_url.rstrip('/')}/wp-json/wp/v2/posts"
            headers = wp_get_auth_header(username, app_password)
            headers["Content-Type"] = "application/json"
        
            payload = {
                "title": title,
                "content": html_content,
                "status": status,
            }
            if category_id:
                try:
                    payload["categories"] = [int(category_id)]
                except Exception:
                    pass
            if featured_media_id:
                try:
                    payload["featured_media"] = int(featured_media_id)
                except Exception:
                    pass

            res = requests.post(api_url, json=payload, headers=headers, timeout=20)
            return res

        # --- CẤU HÌNH KẾT NỐI WORDPRESS ---
        env_site_url = get_env("WP_SITE_URL", "https://lazyhowlteam.com")
        env_username = get_env("WP_USERNAME", "thuynhungp24@gmail.com")
        env_app_pass = get_env("WP_APP_PASSWORD", "")

        with st.expander("⚙️ Cấu Hình Kết Nối WordPress", expanded=not bool(env_app_pass)):
            col_c1, col_c2 = st.columns([1, 1])
            with col_c1:
                wp_site = st.text_input("🌐 Website URL:", value=env_site_url, key="wp_input_site")
                wp_user = st.text_input("👤 Username / Email:", value=env_username, key="wp_input_user")
            with col_c2:
                wp_pass = st.text_input(
                    "🔑 Application Password:", 
                    value=env_app_pass, 
                    type="password", 
                    help="Vào WP Admin > Hồ sơ (Users > Profile) > Application Passwords để tạo mật khẩu ứng dụng", 
                    key="wp_input_pass"
                )
                col_id1, col_id2 = st.columns(2)
                with col_id1:
                    wp_cat_id = st.number_input("🏷️ Category ID (S-class):", value=2, min_value=1, key="wp_input_cat")
                with col_id2:
                    wp_media_id = st.number_input("🖼️ Thumbnail Media ID:", value=2930, min_value=0, key="wp_input_media")

            c_btn1, c_btn2 = st.columns([1, 2])
            with c_btn1:
                if st.button("🔌 Kiểm tra kết nối", key="wp_test_btn", use_container_width=True):
                    if not wp_pass:
                        st.warning("⚠️ Vui lòng nhập Application Password trước khi kiểm tra.")
                    else:
                        with st.spinner("Đang kiểm tra kết nối tới WordPress..."):
                            is_ok, msg = wp_test_connection(wp_site, wp_user, wp_pass)
                            if is_ok:
                                st.success(f"✅ {msg}")
                            else:
                                st.error(f"❌ {msg}")
            with c_btn2:
                if st.button("💾 Lưu mật khẩu vào file .env", key="wp_save_env_btn", help="Lưu thông tin đăng nhập để không phải nhập lại mỗi lần mở app"):
                    dotenv_path = os.path.join(BASE_DIR, '.env')
                    env_content = load_file(dotenv_path)
                    lines = env_content.splitlines()
                    new_lines = []
                    keys_updated = {"WP_SITE_URL": False, "WP_USERNAME": False, "WP_APP_PASSWORD": False}
                    for l in lines:
                        if l.startswith("WP_SITE_URL="):
                            new_lines.append(f"WP_SITE_URL={wp_site}")
                            keys_updated["WP_SITE_URL"] = True
                        elif l.startswith("WP_USERNAME="):
                            new_lines.append(f"WP_USERNAME={wp_user}")
                            keys_updated["WP_USERNAME"] = True
                        elif l.startswith("WP_APP_PASSWORD="):
                            new_lines.append(f"WP_APP_PASSWORD={wp_pass}")
                            keys_updated["WP_APP_PASSWORD"] = True
                        else:
                            new_lines.append(l)
                    if not keys_updated["WP_SITE_URL"]: new_lines.append(f"WP_SITE_URL={wp_site}")
                    if not keys_updated["WP_USERNAME"]: new_lines.append(f"WP_USERNAME={wp_user}")
                    if not keys_updated["WP_APP_PASSWORD"]: new_lines.append(f"WP_APP_PASSWORD={wp_pass}")
                    save_file(dotenv_path, "\n".join(new_lines) + "\n")
                    st.success("✅ Đã lưu cấu hình vào `.env`!")

        st.divider()

        # --- NHẬP VĂN BẢN CHƯƠNG ---
        st.markdown("#### 📥 Nhập Nội Dung Chương Truyện (Copy từ Notepad++)")
    
        col_opt1, col_opt2 = st.columns([3, 1])
        with col_opt1:
            st.caption("Dán nguyên văn file text từ Notepad++ vào ô dưới đây. Hệ thống sẽ tự lọc tiêu đề, Trans, Beta, tách đoạn và gom chú thích.")
        with col_opt2:
            # Tùy chọn nạp nhanh từ vi_final.txt nếu có
            if st.button("📂 Nạp từ vi_final.txt", key="wp_load_vifinal_btn", use_container_width=True, help="Tự động lấy bản dịch từ tab Dịch thuật"):
                current_vifinal = load_file(PATHS.get('output', ''))
                if current_vifinal:
                    st.session_state["wp_raw_text_input"] = current_vifinal
                    st.success("✅ Đã nạp nội dung từ vi_final.txt")
                    st.rerun()
                else:
                    st.info("Chưa có file vi_final.txt trong output.")

        raw_text = st.text_area(
            "Nội dung từ Notepad++:",
            value=st.session_state.get("wp_raw_text_input", ""),
            height=320,
            placeholder="Chương 326: Anh em giao chiến (6)\nTrans: Y.Chi\nBeta: Myfamilytwo\n\n\"Em đang làm gì vậy?!\"\n\nTôi cố gắng chạy đến...\n\n- Chết tiệt [1], Hát Ru...\n\nChú thích:\n[1] Giải thích...",
            key="wp_raw_text_area"
        )
        st.session_state["wp_raw_text_input"] = raw_text

        # Xử lý format tức thời
        parsed_title, parsed_html, parsed_meta = format_chapter_for_wordpress(raw_text)

        # CÁC TRƯỜNG THÔNG TIN TÙY CHỈNH
        col_t1, col_t2, col_t3 = st.columns([2, 1, 1])
        with col_t1:
            post_title = st.text_input("📝 Tiêu đề bài viết:", value=parsed_meta.get("title", ""), placeholder="Chương 326: Tên chương", key="wp_post_title")
        with col_t2:
            post_trans = st.text_input("Trans:", value=parsed_meta.get("trans", ""), placeholder="Y.Chi", key="wp_post_trans")
        with col_t3:
            post_beta = st.text_input("Beta:", value=parsed_meta.get("beta", ""), placeholder="Myfamilytwo", key="wp_post_beta")

        # Tạo lại HTML theo thông tin tùy chỉnh nếu người dùng sửa ô tiêu đề/trans/beta
        final_title, final_html, final_meta = format_chapter_for_wordpress(
            raw_text,
            custom_title=post_title,
            trans_name=post_trans,
            beta_name=post_beta
        )

        # Hiển thị thống kê
        st.markdown(
            f"📊 **Thống kê:** `{final_meta.get('paragraphs_count', 0)}` đoạn văn | "
            f"`{final_meta.get('footnotes_count', 0)}` chú thích (footnotes) | "
            f"Trans: `{final_meta.get('trans') or '—'}` | Beta: `{final_meta.get('beta') or '—'}`"
        )

        # Tạo nội dung Facebook post sẵn sàng
        fb_preview_caption = generate_facebook_post(
            chapter_title=final_title,
            trans_name=final_meta.get("trans", ""),
            beta_name=final_meta.get("beta", ""),
            paragraphs=final_meta.get("paragraphs", []),
            post_link=""
        )

        # --- TAB XEM TRƯỚC (PREVIEW) ---
        pv_tab1, pv_tab2, pv_tab3 = st.tabs([
            "👁️ Xem trước giao diện Web (Preview)",
            "📢 Bài đăng Facebook (Copy 1-Click)",
            "📄 Mã nguồn HTML sẽ gửi lên WordPress"
        ])
    
        with pv_tab1:
            if final_html:
                st.caption("📖 Giao diện đọc truyện chuẩn web `lazyhowlteam.com` (Nền sáng)")
                st.markdown(
                    f"""
                    <div style="background-color: #ffffff; color: #1a202c; border: 1px solid #e2e8f0; border-radius: 12px; padding: 32px 36px; box-shadow: 0 4px 14px rgba(0,0,0,0.06); font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; line-height: 1.85; margin-bottom: 15px;">
                        <h2 style="margin-top: 0; margin-bottom: 16px; color: #0f172a; font-size: 22px; font-weight: 700; border-bottom: 2px solid #e2e8f0; padding-bottom: 12px;">
                            {final_title or '(Chưa có tiêu đề)'}
                        </h2>
                        <div class="wp-reading-preview" style="font-size: 16px; color: #24292f;">
                            <style>
                                .wp-reading-preview p {{ margin-bottom: 1.25em !important; color: #24292f !important; line-height: 1.85 !important; }}
                                .wp-reading-preview em {{ color: #64748b !important; font-style: italic; }}
                                .wp-reading-preview a {{ color: #0284c7 !important; text-decoration: none; }}
                                .wp-reading-preview a:hover {{ text-decoration: underline; }}
                                .wp-reading-preview hr {{ border: none; border-top: 1px solid #e2e8f0; margin: 24px 0; }}
                                .wp-reading-preview .wp-block-footnotes {{ font-size: 14.5px; color: #64748b !important; padding-left: 20px; }}
                                .wp-reading-preview .wp-block-footnotes li {{ margin-bottom: 6px; color: #64748b !important; }}
                            </style>
                            {final_html}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            else:
                st.info("Chưa có nội dung để xem trước. Hãy dán bài viết vào ô phía trên.")

        with pv_tab2:
            if final_title or final_html:
                st.caption("✨ Tự động tạo caption Facebook bắt mắt kèm teaser thoại hay & bộ hashtag chuẩn:")
                st.text_area(
                    "📋 Nội dung bài đăng Facebook (có thể sửa trực tiếp):",
                    value=fb_preview_caption,
                    height=260,
                    key="wp_fb_preview_caption_area"
                )
                col_fb1, col_fb2 = st.columns([3, 1])
                with col_fb1:
                    st.info("💡 Mẹo: Khi bấm đăng bài lên WordPress thành công, link thật của bài viết trên web sẽ tự động được cập nhật vào caption này.")
                with col_fb2:
                    st.markdown("[🔗 **Mở Facebook**](https://www.facebook.com)")
            else:
                st.info("Chưa có nội dung để tạo bài đăng Facebook. Hãy dán bài viết vào ô phía trên.")

        with pv_tab3:
            if final_html:
                st.code(final_html, language="html")
            else:
                st.caption("Chưa có mã HTML.")

        st.divider()

        # --- ĐĂNG BÀI LÊN WORDPRESS ---
        col_act1, col_act2 = st.columns([1, 2])
        with col_act1:
            post_status = st.radio(
                "Trạng thái xuất bản:",
                ["publish", "draft"],
                format_func=lambda x: "🟢 Đăng công khai ngay (Publish)" if x == "publish" else "🟡 Lưu bản nháp (Draft)",
                horizontal=True,
                key="wp_post_status"
            )

        with col_act2:
            st.write("")
            st.write("")
            publish_btn = st.button("🚀 Xuất bản bài viết lên WordPress", type="primary", use_container_width=True, key="wp_submit_publish")

        if publish_btn:
            effective_pass = wp_pass or env_app_pass
            if not effective_pass:
                st.error("❌ Vui lòng nhập Application Password trong phần Cấu Hình Kết Nối trước khi đăng bài!")
            elif not final_title.strip():
                st.error("❌ Vui lòng nhập Tiêu đề bài viết!")
            elif not final_html.strip():
                st.error("❌ Nội dung bài viết đang trống!")
            else:
                with st.spinner(f"Đang gửi bài viết '{final_title}' lên {wp_site}..."):
                    try:
                        resp = wp_publish_post(
                            site_url=wp_site,
                            username=wp_user,
                            app_password=effective_pass,
                            title=final_title,
                            html_content=final_html,
                            category_id=wp_cat_id,
                            featured_media_id=wp_media_id,
                            status=post_status
                        )
                        if resp.status_code in [200, 201]:
                            res_data = resp.json()
                            post_link = res_data.get("link", "")
                            post_id = res_data.get("id", "")
                            status_text = "công khai" if post_status == "publish" else "bản nháp"
                        
                            log_action("WordPress", f"Đăng thành công bài '{final_title}' (ID: {post_id}, status: {post_status})")
                        
                            st.balloons()
                            st.success(f"🎉 **Đăng bài thành công ({status_text})!** (ID: `{post_id}`)")
                            if post_link:
                                st.markdown(f"👉 **Xem bài viết trực tiếp tại:** [{post_link}]({post_link})")
                        
                            # Khung bài đăng Facebook sẵn link thật
                            st.markdown("#### 📢 Bài Đăng Facebook Đã Cập Nhật Link Web")
                            fb_final_caption = generate_facebook_post(
                                chapter_title=final_title,
                                trans_name=final_meta.get("trans", ""),
                                beta_name=final_meta.get("beta", ""),
                                paragraphs=final_meta.get("paragraphs", []),
                                post_link=post_link
                            )
                            st.text_area(
                                "📋 Copy bài đăng Facebook dưới đây:",
                                value=fb_final_caption,
                                height=240,
                                key="wp_fb_success_caption"
                            )
                            st.markdown("[🚀 **Mở Facebook để dán và đăng ngay**](https://www.facebook.com)")
                        else:
                            st.error(f"❌ Lỗi đăng bài từ WordPress ({resp.status_code}):")
                            st.code(resp.text)
                    except Exception as ex:
                        st.error(f"❌ Lỗi kết nối khi gửi bài: {str(ex)}")


    # ============================================================
    # =================== TAB 14: NOVEL WORKFLOW =================
    # ============================================================
if tabs.is_active(14):
    with tabs[14]:
        render_editorial_page_header(
            "📖 Novel Workflow SOP",
            "Quy trình Dịch & QC Tiểu Thuyết 1:1 liền mạch · Công cụ chuẩn xác tích hợp theo từng bước · Đồng bộ Long-term Memory.",
            badge="● 1:1 Pipeline",
            badge_tone="teal",
        )

        def _nw_get_input_files(subfolder=None):
            files = []
            if subfolder:
                roots = [os.path.join(BASE_DIR, 'input', subfolder)]
            else:
                roots = [os.path.join(BASE_DIR, 'input', 'trans'), os.path.join(BASE_DIR, 'input', 'qc'), os.path.join(BASE_DIR, 'input')]
            for root in roots:
                if os.path.exists(root):
                    for dirpath, _, filenames in os.walk(root):
                        for f in sorted(filenames):
                            if f.endswith(('.txt', '.md')) and not f.startswith('.'):
                                rel = os.path.relpath(os.path.join(dirpath, f), BASE_DIR).replace('\\', '/')
                                if rel not in files:
                                    files.append(rel)
            return files

        def _nw_get_output_dir(input_rel_path: str, default_sub: str = 'trans') -> str:
            """
            Xác định thư mục output tương ứng với file input.
            Ví dụ:
              input/trans/354-kr.md -> output/trans
              input/qc/338-vi.md   -> output/qc
              input/trans/bo_a/354.md -> output/trans/bo_a
              nếu không có subfolder con -> output/trans hoặc output/qc
            """
            if input_rel_path and not input_rel_path.startswith('('):
                norm = os.path.normpath(input_rel_path).replace('\\', '/')
                parts = norm.split('/')
                if len(parts) > 1 and parts[0] == 'input':
                    sub_dir = '/'.join(parts[1:-1])
                    if sub_dir:
                        return os.path.join(BASE_DIR, 'output', *sub_dir.split('/'))
            return os.path.join(BASE_DIR, 'output', default_sub)

        def _nw_split_paras(text):
            if not text:
                return []
            return [p.strip() for p in text.split('\n') if p.strip()]

        def _nw_parse_novel_file(text):
            if not text:
                return {"headers": [], "body": [], "footers": [], "has_dense_spacing": False, "normalized_text": ""}
            import re as _re
            raw_lines = text.splitlines()
            non_empty = [l.strip() for l in raw_lines if l.strip()]
        
            blank_line_count = sum(1 for l in raw_lines if not l.strip())
            has_dense_spacing = (blank_line_count < len(non_empty) * 0.4) and len(non_empty) > 10

            headers = []
            header_indices = set()
            for idx in range(min(8, len(non_empty))):
                l = non_empty[idx]
                if _re.match(r'^(Trans|Beta|Edit|Editor|Dịch|Nguồn|Tác giả|Author)\s*[:\-]', l, _re.I):
                    headers.append(l)
                    header_indices.add(idx)

            content_lines = [l for idx, l in enumerate(non_empty) if idx not in header_indices]

            footers = []
            end_idx = len(content_lines)
            while end_idx > 0:
                l = content_lines[end_idx - 1]
                if _re.match(r'^\[\d+\]\s+', l):
                    footers.insert(0, l)
                    end_idx -= 1
                else:
                    break

            body = content_lines[:end_idx]
        
            parts = []
            if headers:
                parts.append("\n".join(headers))
            parts.extend(body)
            if footers:
                parts.append("\n".join(footers))
            normalized_text = "\n\n".join(parts) + "\n"

            return {
                "headers": headers,
                "body": body,
                "footers": footers,
                "has_dense_spacing": has_dense_spacing,
                "normalized_text": normalized_text
            }

        def _nw_clean_vi(result_text):
            if not result_text:
                return ""
            import re as _re
            lines = result_text.splitlines()
            clean = []
            for l in lines:
                s = l.strip()
                if s.startswith('KR:') or s.startswith('EN:'):
                    continue
                clean.append(l)
            res = '\n'.join(clean)
            res = _re.sub(r'\n{3,}', '\n\n', res).strip()
            return res

        def _nw_extract_chap_num(filename: str) -> str:
            if not filename or filename.startswith("("):
                return "1"
            base = os.path.basename(filename)
            m = re.search(r'(\d+)', base)
            return m.group(1) if m else "1"

        def _nw_render_side_by_side(raw_paras, vi_paras, height=520):
            import html as _html
            raw_len = len(raw_paras)
            vi_len = len(vi_paras)
            max_len = max(raw_len, vi_len)
            if max_len == 0:
                st.info("Chưa có nội dung để đối chiếu.")
                return

            rows = []
            for idx in range(max_len):
                r = raw_paras[idx] if idx < raw_len else None
                v = vi_paras[idx] if idx < vi_len else None
                line_num = idx + 1

                if r is not None:
                    r_cell = f'<span class="diff-num">[{line_num}]</span> {_html.escape(r)}'
                    r_cls = ""
                else:
                    r_cell = f'<span class="diff-num">[-]</span> <span class="diff-missing">(Không có đoạn gốc tương ứng)</span>'
                    r_cls = " diff-missing"

                if v is not None:
                    v_cell = f'<span class="diff-num">[{line_num}]</span> {_html.escape(v)}'
                    v_cls = ""
                else:
                    v_cell = f'<span class="diff-num">[-]</span> <span class="diff-missing">(Thiếu đoạn dịch tương ứng)</span>'
                    v_cls = " diff-missing"

                rows.append(f'<tr><td class="{r_cls}">{r_cell}</td><td class="{v_cls}">{v_cell}</td></tr>')

            table_body = "".join(rows)

            css = (
                "<style>"
                ".diff-table { width: 100%; border-collapse: collapse; font-size: 0.88rem; line-height: 1.55; }"
                ".diff-table th { position: sticky; top: 0; background-color: #1E293B; color: #F8FAFC; padding: 10px 14px; border-bottom: 2px solid #334155; text-align: left; font-weight: 600; z-index: 5; }"
                ".diff-table td { padding: 8px 14px; vertical-align: top; border-bottom: 1px solid rgba(128, 128, 128, 0.2); width: 50%; word-break: break-word; }"
                ".diff-table tr:nth-child(even) td { background-color: rgba(128, 128, 128, 0.04); }"
                ".diff-table tr:hover td { background-color: rgba(79, 70, 229, 0.12) !important; }"
                ".diff-num { font-weight: 700; color: #6366F1; margin-right: 6px; user-select: none; display: inline-block; min-width: 32px; }"
                ".diff-missing { color: #DC2626 !important; font-style: italic; background-color: rgba(239, 68, 68, 0.08) !important; }"
                "</style>"
            )

            html_code = (
                css
                + f'<div style="max-height:{height}px;overflow-y:auto;border:1px solid rgba(128,128,128,0.25);border-radius:8px;">'
                + '<table class="diff-table">'
                + '<thead><tr>'
                + f'<th style="width:50%;">📖 Bản gốc ({raw_len} đoạn)</th>'
                + f'<th style="width:50%;">🇻🇳 Bản dịch ({vi_len} đoạn)</th>'
                + '</tr></thead>'
                + f'<tbody>{table_body}</tbody>'
                + '</table></div>'
            )
            st.markdown(html_code, unsafe_allow_html=True)

        char_mem_path = os.path.join(BASE_DIR, 'memory', 'characters.md')
        time_mem_path = os.path.join(BASE_DIR, 'memory', 'timeline_summary.md')

        nw_tabs = st.tabs([
            "🅰️ Luồng 1: Tự Dịch (Trans)",
            "🅱️ Luồng 2: QC Lead",
            "🧠 Quản Lý Memory Tổng Thể"
        ])

        # ============================================================
        # ==================== LUỒNG 1: TỰ DỊCH ======================
        # ============================================================
        with nw_tabs[0]:
            st.markdown("### 🅰️ Luồng 1: Tự Dịch Từ Raw (Dành Cho Dịch Giả)")
            st.caption("Quy trình 5 bước tích hợp công cụ chuẩn: Nạp Raw ➔ Lập QA ➔ Dịch ➔ Ghép Xen Kẽ 1:1 bằng Tool ➔ Trau chuốt Notepad++ ➔ Lọc sạch & Cập nhật Memory.")

            # --- BƯỚC 1 ---
            st.markdown("#### 🔹 Bước 1: Nạp Raw & Đối Chiếu Bộ Nhớ Dài Hạn")
            in_files_1 = _nw_get_input_files('trans')
            c_raw1, c_raw2 = st.columns([4, 1], vertical_alignment="bottom")
            with c_raw1:
                sel_raw_1 = st.selectbox("Chọn file raw trong thư mục input/trans/:", in_files_1 or ["(Chưa có file trong input/trans/)"], key="nw_raw_sel_1")
            with c_raw2:
                if st.button("🔄 Tải lại", key="nw_refresh_1", use_container_width=True, help="Quét lại thư mục input/trans để nạp lại danh sách file"):
                    st.rerun()

            # Tự động đồng bộ và reset các bước tiếp theo khi đổi file raw ở Bước 1
            if "nw_prev_raw_1" not in st.session_state:
                st.session_state["nw_prev_raw_1"] = sel_raw_1
            elif st.session_state["nw_prev_raw_1"] != sel_raw_1:
                st.session_state["nw_prev_raw_1"] = sel_raw_1
                new_chap_1 = _nw_extract_chap_num(sel_raw_1)
                new_base_1 = os.path.basename(sel_raw_1).rsplit('.', 1)[0] if sel_raw_1 and sel_raw_1 != "(Chưa có file trong input/trans/)" else "ten_file"
                new_ch_tag_1 = f"Chap {new_base_1.replace('chap_', '').replace('ch_', '').replace('-kr', '').replace('-en', '').replace('-vi', '')}" if new_base_1 and new_base_1 != "ten_file" else "Chap X"

                # 1. Cập nhật Số Chap cho Bước 2
                st.session_state["nw_chap_num_1"] = new_chap_1
                # 2. Xóa ghi chú QA Bước 2
                st.session_state["nw_qa_notes_1"] = ""
                # 3. Reset bảng Glossary editor Bước 2
                import pandas as pd
                st.session_state["nw_gl_last_chap_1"] = new_chap_1
                st.session_state["nw_gl_editor_df_1"] = pd.DataFrame([
                    {"Chap": new_chap_1, "Tiếng Hàn": "", "Tiếng Anh": "", "Dịch": "", "Phân loại": "Địa điểm", "Chọn": True},
                    {"Chap": new_chap_1, "Tiếng Hàn": "", "Tiếng Anh": "", "Dịch": "", "Phân loại": "Tên nhân vật", "Chọn": True},
                    {"Chap": new_chap_1, "Tiếng Hàn": "", "Tiếng Anh": "", "Dịch": "", "Phân loại": "Thuật ngữ", "Chọn": True},
                ])
                # 4. Reset ô nhập bản dịch Bước 3 & footnote
                st.session_state["nw_l1_trans_input"] = ""
                st.session_state["nw_l1_footer"] = ""
                # 5. Reset bản dịch sạch Bước 5
                st.session_state["nw_l1_clean_res"] = ""
                st.session_state.pop("nw_l1_clean_view", None)
                # 6. Reset form Timeline thủ công Bước 5
                st.session_state["nw_ch_tag_1_manual"] = new_ch_tag_1
                st.session_state["nw_ch_loc_1_manual"] = ""
                st.session_state["nw_ch_plot_1_manual"] = ""
                st.session_state["nw_ch_sta_1_manual"] = ""

            raw_text_1 = ""
            raw_paras_1 = []
            if sel_raw_1 and sel_raw_1 != "(Chưa có file trong input/trans/)":
                full_r1 = os.path.join(BASE_DIR, sel_raw_1)
                if os.path.exists(full_r1):
                    raw_text_1 = load_file(full_r1)
                    raw_paras_1 = _nw_split_paras(raw_text_1)
                    st.caption(f"📊 Đã nạp `{sel_raw_1}` — Tổng cộng: **{len(raw_paras_1)}** đoạn văn.")

            with st.expander("👁️ Xem trước Hồ Sơ Nhân Vật từ memory/characters.md", expanded=False):
                if os.path.exists(char_mem_path):
                    st.markdown(load_file(char_mem_path))
                else:
                    st.info("Chưa có file `memory/characters.md`.")

            prompt_1_1 = f"""Tôi vừa nạp file raw ở [{sel_raw_1}].
    Hãy đọc file raw, đối chiếu với [glossary/glossary.md] và [memory/characters.md] để xuất:
    1. BẢNG A: Cặp nhân vật và đề xuất xưng hô đối thoại trong ngữ cảnh chương.
    2. BẢNG B: Các glossary/thuật ngữ mới (tên nhân vật mới, địa danh, kỹ năng, quái vật) kèm phân loại và phương án dịch đề xuất.
    (LƯU Ý: Chỉ xuất 2 bảng QA, CHƯA dịch toàn văn cho đến khi tôi duyệt)."""

            st.session_state["nw_p11"] = prompt_1_1
            st.text_area("📋 Prompt Lệnh 1.1 (Copy dán vào Chat IDE):", value=prompt_1_1, height=135, key="nw_p11")

            st.divider()

            # --- BƯỚC 2 ---
            st.markdown("#### 🔹 Bước 2: Chốt QA & AI Dịch Toàn Văn")

            default_chap_1 = _nw_extract_chap_num(sel_raw_1)
            c_qachap1, c_qachap2 = st.columns([1, 2])
            with c_qachap1:
                chap_num_1 = st.text_input("🔢 Chọn / Nhập Số Chap (cập nhật Glossary):", value=default_chap_1, key="nw_chap_num_1", help="Nhập số chương (ví dụ: 80, 347) để ghi nhận vào cột Chap của Google Sheets.")
            with c_qachap2:
                st.caption("💡 Số chap này sẽ tự động ghép vào Prompt Lệnh 1.2 và bảng cập nhật Glossary bên dưới.")

            qa_notes_1 = st.text_area("Nhập ghi chú duyệt QA của bạn:", placeholder="VD: Duyệt toàn bộ đề xuất của AI. Hwang Rim dịch là Hoàng Lâm...", height=80, key="nw_qa_notes_1")
        
            base_name_1 = os.path.basename(sel_raw_1).rsplit('.', 1)[0] if sel_raw_1 and sel_raw_1 != "(Chưa có file trong input/trans/)" else "ten_file"
            prompt_1_2 = f"""Tôi chốt QA như sau: {qa_notes_1 or '[GHI CHÚ DUYỆT CỦA BẠN]'}
    1. Tự động đẩy các thuật ngữ mới đã duyệt lên Google Sheet 'Thuật ngữ chi tiết' (với cột Chap = '{chap_num_1}') và cập nhật [glossary/glossary.md] (bảo vệ tuyệt đối các dòng đã Chốt=TRUE).
    2. Dịch toàn văn theo nguyên tắc BẢO TOÀN 1:1 (ZERO ADDITION, ZERO OMISSION) và xuất bản dịch tiếng Việt để tôi ghép nối."""

            st.session_state["nw_p12"] = prompt_1_2
            st.text_area("📋 Prompt Lệnh 1.2 (Copy dán vào Chat IDE):", value=prompt_1_2, height=135, key="nw_p12")

            # --- BẢNG CẬP NHẬT GLOSSARY TRỰC TIẾP TRÊN WEB INTERFACE ---
            with st.expander(f"📚 Bảng Cập Nhật Glossary Cho Chap {chap_num_1} (Nhập & Đẩy Lên Google Sheet Trực Tiếp)", expanded=True):
                st.caption("Xem, chỉnh sửa hoặc thêm thuật ngữ mới cho chương này để đẩy lên Google Sheets và cập nhật file local `glossary/glossary.md`.")
            
                import pandas as pd
                if "nw_gl_editor_df_1" not in st.session_state:
                    st.session_state["nw_gl_editor_df_1"] = pd.DataFrame([
                        {"Chap": chap_num_1, "Tiếng Hàn": "", "Tiếng Anh": "", "Dịch": "", "Phân loại": "Địa điểm", "Chọn": True},
                        {"Chap": chap_num_1, "Tiếng Hàn": "", "Tiếng Anh": "", "Dịch": "", "Phân loại": "Tên nhân vật", "Chọn": True},
                        {"Chap": chap_num_1, "Tiếng Hàn": "", "Tiếng Anh": "", "Dịch": "", "Phân loại": "Thuật ngữ", "Chọn": True},
                    ])

                if "nw_gl_last_chap_1" not in st.session_state or st.session_state["nw_gl_last_chap_1"] != chap_num_1:
                    st.session_state["nw_gl_last_chap_1"] = chap_num_1
                    if not st.session_state["nw_gl_editor_df_1"].empty:
                        st.session_state["nw_gl_editor_df_1"]["Chap"] = chap_num_1

                edited_df_1 = st.data_editor(
                    st.session_state["nw_gl_editor_df_1"],
                    column_config={
                        "Chap": st.column_config.TextColumn("Chap", width="small", required=True),
                        "Tiếng Hàn": st.column_config.TextColumn("Tiếng Hàn", width="medium"),
                        "Tiếng Anh": st.column_config.TextColumn("Tiếng Anh", width="medium"),
                        "Dịch": st.column_config.TextColumn("Dịch Tiếng Việt", width="medium"),
                        "Phân loại": st.column_config.SelectboxColumn(
                            "Phân loại",
                            options=['Tên nhân vật', 'Tên ma thú', 'Tên title/skill', 'Tên vật phẩm', 'Địa điểm', 'Thuật ngữ'],
                            width="medium",
                            required=True
                        ),
                        "Chọn": st.column_config.CheckboxColumn("Chọn", default=True, width="small")
                    },
                    num_rows="dynamic",
                    use_container_width=True,
                    key="nw_gl_table_1"
                )

                if st.button("🚀 Đẩy Thuật Ngữ Lên Google Sheet & Sync Local", type="primary", key="nw_gl_push_btn_1"):
                    items_to_push = []
                    for _, r in edited_df_1.iterrows():
                        kr = str(r.get("Tiếng Hàn", "")).strip() if pd.notna(r.get("Tiếng Hàn")) else ""
                        en = str(r.get("Tiếng Anh", "")).strip() if pd.notna(r.get("Tiếng Anh")) else ""
                        vn = str(r.get("Dịch", "")).strip() if pd.notna(r.get("Dịch")) else ""
                        c_val = str(r.get("Chap", chap_num_1)).strip() if pd.notna(r.get("Chap")) else chap_num_1
                        cat = str(r.get("Phân loại", "Thuật ngữ")).strip() if pd.notna(r.get("Phân loại")) else "Thuật ngữ"
                        chose = bool(r.get("Chọn", True)) if pd.notna(r.get("Chọn")) else False
                    
                        if chose and (kr or vn):
                            items_to_push.append({
                                "chap": c_val,
                                "korean": kr,
                                "english": en,
                                "vietnamese": vn,
                                "category": cat,
                                "note": ""
                            })
                
                    if not items_to_push:
                        st.warning("⚠️ Không có dòng thuật ngữ nào được chọn (hoặc tất cả đều để trống Tiếng Hàn và Dịch).")
                    else:
                        try:
                            from scripts.update_glossary import append_terms_to_sheet
                            with st.spinner(f"Đang đẩy {len(items_to_push)} thuật ngữ lên Google Sheets..."):
                                n_inserted, skipped_list = append_terms_to_sheet(items_to_push, is_qc_flow=False, auto_sync_local=True)
                            if n_inserted > 0:
                                st.success(f"🎉 Đã thêm thành công **{n_inserted}** thuật ngữ mới vào Chap {chap_num_1} trên Google Sheet & local `glossary/glossary.md`!")
                            else:
                                st.info("ℹ️ Các thuật ngữ đã chọn đã tồn tại hoặc đã được chốt từ trước.")
                            if skipped_list:
                                with st.expander("Chi tiết các dòng bị bỏ qua / đã tồn tại:"):
                                    for sk in skipped_list:
                                        st.write(f"- {sk}")
                        except Exception as ex_push:
                            st.error(f"❌ Lỗi khi cập nhật Glossary: {ex_push}")

            st.divider()

            # --- BƯỚC 3 (INTEGRATED TOOL) ---
            st.markdown("#### ⚡ Bước 3: Ghép File Xen Kẽ 1:1 Bằng Tool Chuẩn (Loại Bỏ Lỗi AI)")
            st.caption("Dùng thuật toán Python ghép cặp `KR: ...` và câu dịch 1:1, tự động kiểm tra assert độ dài để tuyệt đối không bị rớt dòng.")

            l1_trans_text = st.text_area("Dán toàn văn bản dịch tiếng Việt của AI vừa dịch vào đây:", height=180, key="nw_l1_trans_input", placeholder="Dán các đoạn văn tiếng Việt của AI vào đây...")
            l1_footer = st.text_input("Ghi chú chân trang (tùy chọn):", placeholder="VD: --- \n[1] Quân đội nhà Đường: Thành ngữ chỉ quân đội vô kỷ luật...", key="nw_l1_footer")

            if l1_trans_text:
                v_p1 = _nw_split_paras(l1_trans_text)
                c_st1, c_st2 = st.columns(2)
                c_st1.metric("Số đoạn Bản Gốc (KR)", f"{len(raw_paras_1)} đoạn")
                c_st2.metric("Số đoạn Bản Dịch (VI)", f"{len(v_p1)} đoạn")
                if len(raw_paras_1) != len(v_p1) and len(raw_paras_1) > 0:
                    st.warning(f"⚠️ Chênh lệch {abs(len(raw_paras_1) - len(v_p1))} đoạn văn! Hãy kiểm tra xem AI có gộp hoặc bỏ sót đoạn nào không.")

            out_dir_1 = _nw_get_output_dir(sel_raw_1, default_sub='trans')
            rel_out_dir_1 = os.path.relpath(out_dir_1, BASE_DIR).replace('\\', '/')
            out_path_1 = os.path.join(out_dir_1, f'result_{base_name_1}.txt')
            rel_out_path_1 = os.path.relpath(out_path_1, BASE_DIR).replace('\\', '/')
            clean_path_1 = os.path.join(out_dir_1, f'clean_{base_name_1}.txt')
            rel_clean_path_1 = os.path.relpath(clean_path_1, BASE_DIR).replace('\\', '/')

            if st.button(f"🚀 Ghép File Xen Kẽ 1:1 & Lưu {rel_out_dir_1}/", type="primary", key="nw_l1_btn_merge"):
                v_list1 = _nw_split_paras(l1_trans_text)
                if not raw_paras_1:
                    st.error("❌ Chưa nạp được nội dung Bản gốc từ Bước 1!")
                elif not v_list1:
                    st.error("❌ Chưa dán nội dung Bản dịch tiếng Việt!")
                elif len(raw_paras_1) != len(v_list1):
                    st.error(f"❌ Lệch số đoạn: Bản gốc có {len(raw_paras_1)} đoạn, Bản dịch có {len(v_list1)} đoạn! Không thể ghép 1:1.")
                else:
                    lines_out = []
                    for k, v in zip(raw_paras_1, v_list1):
                        lines_out.append(f"KR: {k}")
                        lines_out.append(v)
                        lines_out.append("")
                    out_content_1 = "\n".join(lines_out).rstrip() + ("\n\n" + l1_footer.strip() if l1_footer.strip() else "") + "\n"
                
                    os.makedirs(out_dir_1, exist_ok=True)
                    save_file(out_path_1, out_content_1)
                    log_action("Novel Workflow", f"Ghép 1:1 thành công file {rel_out_path_1}")
                    st.success(f"🎉 Đã ghép chuẩn 100% {len(raw_paras_1)} cặp đoạn vào `{rel_out_path_1}`!")
                    st.download_button("⬇️ Tải file xen kẽ (.txt)", out_content_1, file_name=f"result_{base_name_1}.txt", mime="text/plain", key="nw_dl_l1")

            st.divider()

            # --- BƯỚC 4 ---
            st.markdown("#### 🔹 Bước 4: Mở Notepad++ Tự Tay Trau Chuốt")
            st.info(f"📂 Hãy mở file `{rel_out_path_1}` bằng **Notepad++** (mắt nhìn dòng `KR:` ở trên, tay sửa câu dịch ở dưới). Sửa xong nhấn `Ctrl + S` để lưu.")

            st.divider()

            # --- BƯỚC 5 (INTEGRATED TOOL & MEMORY UPDATE) ---
            st.markdown("#### ✂️ Bước 5: Lọc Tiếng Việt Sạch & Cập Nhật Dòng Thời Gian")
            st.caption("Sau khi lưu file trong Notepad++, lọc lấy tiếng Việt sạch để đăng WordPress và ghi nhận tóm tắt vào Memory.")

            c_cl1, c_cl2 = st.columns([1, 1])
            with c_cl1:
                if st.button("✂️ Lọc Tiếng Việt Sạch Tức Thì", type="primary", key="nw_l1_run_clean"):
                    target_f1 = out_path_1
                    if not os.path.exists(target_f1):
                        legacy_f1 = os.path.join(BASE_DIR, 'output', f'result_{base_name_1}.txt')
                        if os.path.exists(legacy_f1):
                            target_f1 = legacy_f1
                    if os.path.exists(target_f1):
                        c_txt = load_file(target_f1)
                        clean_res1 = _nw_clean_vi(c_txt)
                        st.session_state['nw_l1_clean_res'] = clean_res1
                        os.makedirs(out_dir_1, exist_ok=True)
                        save_file(clean_path_1, clean_res1)
                        st.success(f"✅ Đã trích xuất sạch {len(_nw_split_paras(clean_res1))} đoạn tiếng Việt và lưu tại `{rel_clean_path_1}`!")
                    else:
                        st.warning(f"⚠️ Chưa tìm thấy file `{rel_out_path_1}`. Hãy thực hiện Bước 3 trước.")

            if st.session_state.get('nw_l1_clean_res'):
                st.text_area("📄 Bản dịch sạch (Sẵn sàng nạp sang tab Đăng WordPress):", value=st.session_state['nw_l1_clean_res'], height=220, key="nw_l1_clean_view")
                st.download_button("⬇️ Tải bản dịch sạch (.txt)", st.session_state['nw_l1_clean_res'], file_name=f"clean_{base_name_1}.txt", mime="text/plain", key="nw_dl_clean_l1")

            st.markdown("##### 💾 Cập nhật Dòng Thời Gian (Memory Timeline) Bằng AI")
            st.caption("AI trong Chat IDE sẽ tự động đọc bản dịch chương này, tóm tắt diễn biến cốt lõi và tự ghi trực tiếp vào `memory/timeline_summary.md`.")
        
            ch_tag_1_val = f"Chap {base_name_1.replace('chap_', '').replace('ch_', '').replace('-kr', '').replace('-en', '').replace('-vi', '')}" if base_name_1 and base_name_1 != "ten_file" else "Chap X"
            prompt_mem_1 = f"""Dựa vào nội dung bản dịch chương [{sel_raw_1}], hãy đọc và tự động tóm tắt rồi nối tiếp (append) vào cuối file [memory/timeline_summary.md] theo đúng cấu trúc chuẩn sau:

    ### [{ch_tag_1_val}]
    - **Địa điểm & Bối cảnh:** [Vị trí, không gian diễn ra các sự kiện chính]
    - **Diễn biến chính:** [Tóm tắt 2-3 câu ngắn gọn diễn biến cốt lõi chương này]
    - **Trạng thái nhân vật:** [Tình trạng sức khỏe, tâm lý, đồ đạc hoặc đồng hành quan trọng]

    (LƯU Ý: Tự ghi/nối tiếp vào cuối file memory/timeline_summary.md, tuyệt đối không ghi đè làm mất nội dung các chương trước)."""

            st.session_state["nw_p51"] = prompt_mem_1
            st.text_area("📋 Prompt Lệnh 5.1 (Copy dán vào Chat IDE để AI tự ghi Memory):", value=prompt_mem_1, height=165, key="nw_p51")

            with st.expander("🛠️ Hoặc Tự Nhập / Chỉnh Sửa Thủ Công (Nếu Muốn)", expanded=False):
                with st.form("nw_l1_mem_form"):
                    c_m1, c_m2 = st.columns([1, 2])
                    with c_m1:
                        ch_tag_1 = st.text_input("Mã chương:", value=ch_tag_1_val, key="nw_ch_tag_1_manual")
                        ch_loc_1 = st.text_input("Địa điểm & Bối cảnh:", placeholder="VD: Bể bơi huấn luyện thú", key="nw_ch_loc_1_manual")
                    with c_m2:
                        ch_plot_1 = st.text_area("Diễn biến chính (2-3 câu):", placeholder="VD: Yoojin gặp Thợ săn cấp S Hwang Rim. Yoojin phát hiện âm mưu bắt sống Yoohyun làm con tin...", height=80, key="nw_ch_plot_1_manual")
                        ch_sta_1 = st.text_input("Trạng thái nhân vật:", placeholder="VD: Chân Yoojin gãy đang chống nạng; Yoohyun sắp tới ứng cứu...", key="nw_ch_sta_1_manual")
                    submit_mem_1 = st.form_submit_button("💾 Lưu Vào memory/timeline_summary.md", type="secondary")
                    if submit_mem_1:
                        if not ch_plot_1.strip():
                            st.error("❌ Chưa nhập diễn biến chính!")
                        else:
                            entry = f"\n\n### [{ch_tag_1}]\n- **Địa điểm & Bối cảnh:** {ch_loc_1.strip()}\n- **Diễn biến chính:** {ch_plot_1.strip()}\n- **Trạng thái nhân vật:** {ch_sta_1.strip()}"
                            os.makedirs(os.path.dirname(time_mem_path), exist_ok=True)
                            with open(time_mem_path, 'a', encoding='utf-8') as _mf:
                                _mf.write(entry)
                            log_action("Novel Workflow", f"Cập nhật timeline_summary.md [{ch_tag_1}]")
                            st.success(f"✅ Đã ghi nhận thành công `[{ch_tag_1}]` vào `memory/timeline_summary.md`!")

        # ============================================================
        # ==================== LUỒNG 2: QC LEAD ======================
        # ============================================================
        with nw_tabs[1]:
            st.markdown("### 🅱️ Luồng 2: QC Lead Biên Tập Bài Thành Viên")
            st.caption("Quy trình 5 bước tích hợp công cụ chuẩn: Nạp bài ➔ Đo đếm lệch đoạn ➔ AI Audit Đa Tầng ➔ Lead duyệt sửa & ghép xen kẽ bằng Tool ➔ Trau chuốt Notepad++ ➔ Lọc sạch & Cập nhật Memory.")

            # --- BƯỚC 1 (INTEGRATED TOOL & PRE-CHECK) ---
            st.markdown("#### 🔹 Bước 1: Nạp Bài & Kiểm Tra Độ Lệch Đoạn Bằng Tool")
            in_files_2 = _nw_get_input_files()
            c2_1, c2_2, c2_btn = st.columns([5, 5, 1.5], vertical_alignment="bottom")
            with c2_1:
                sel_raw_2 = st.selectbox("1. Bản gốc (KR/EN):", in_files_2 or ["(Chưa có file raw)"], key="nw_raw_sel_2")
            with c2_2:
                sel_vi_2 = st.selectbox("2. Bản dịch của Trans:", in_files_2 or ["(Chưa có file trans)"], key="nw_vi_sel_2")
            with c2_btn:
                if st.button("🔄 Tải lại", key="nw_refresh_2", use_container_width=True, help="Quét lại thư mục input để nạp lại danh sách file"):
                    st.rerun()

            # Tự động đồng bộ và reset các bước tiếp theo khi đổi file ở Bước 1
            if "nw_prev_raw_2" not in st.session_state:
                st.session_state["nw_prev_raw_2"] = sel_raw_2
                st.session_state["nw_prev_vi_2"] = sel_vi_2
            elif st.session_state["nw_prev_raw_2"] != sel_raw_2 or st.session_state["nw_prev_vi_2"] != sel_vi_2:
                st.session_state["nw_prev_raw_2"] = sel_raw_2
                st.session_state["nw_prev_vi_2"] = sel_vi_2
            
                chosen_file_2 = sel_vi_2 if (sel_vi_2 and sel_vi_2 != "(Chưa có file trans)") else (sel_raw_2 if (sel_raw_2 and sel_raw_2 != "(Chưa có file raw)") else "ten_file")
                new_chap_2 = _nw_extract_chap_num(chosen_file_2)
                new_base_2 = os.path.basename(chosen_file_2).rsplit('.', 1)[0]
                new_qc_ch_tag = f"Chap {new_base_2.replace('chap_', '').replace('ch_', '').replace('-kr', '').replace('-en', '').replace('-vi', '')}" if new_base_2 != "ten_file" else "Chap X"

                st.session_state["nw_chap_num_2"] = new_chap_2
                st.session_state["nw_lead_notes_2"] = ""
                st.session_state["nw_l2_patched_input"] = ""
                st.session_state["nw_l2_clean_res"] = ""
                st.session_state.pop("nw_l2_clean_view", None)
                st.session_state["nw_qc_ch_tag"] = new_qc_ch_tag
                st.session_state["nw_qc_ch_loc"] = ""
                st.session_state["nw_qc_ch_plot"] = ""
                st.session_state["nw_qc_ch_sta"] = ""

            raw_parsed = {"headers": [], "body": [], "footers": [], "has_dense_spacing": False, "normalized_text": ""}
            vi_parsed = {"headers": [], "body": [], "footers": [], "has_dense_spacing": False, "normalized_text": ""}
        
            if sel_raw_2 and sel_raw_2 != "(Chưa có file raw)":
                full_r2 = os.path.join(BASE_DIR, sel_raw_2)
                if os.path.exists(full_r2):
                    raw_parsed = _nw_parse_novel_file(load_file(full_r2))
            if sel_vi_2 and sel_vi_2 != "(Chưa có file trans)":
                full_v2 = os.path.join(BASE_DIR, sel_vi_2)
                if os.path.exists(full_v2):
                    vi_parsed = _nw_parse_novel_file(load_file(full_v2))

            raw_paras_2 = raw_parsed["body"]
            vi_paras_2 = vi_parsed["body"]
            raw_p2_count = len(raw_paras_2)
            vi_p2_count = len(vi_paras_2)

            # Thông báo nhận diện Header / Footnotes tự động
            if vi_parsed["headers"]:
                st.info(f"💡 **Tự động bóc tách Header**: `{', '.join(vi_parsed['headers'])}` ➔ Đã loại trừ khỏi nội dung truyện để không bị lệch pha số đoạn.")
            if raw_parsed["footers"] or vi_parsed["footers"]:
                n_ft = len(raw_parsed["footers"]) or len(vi_parsed["footers"])
                st.caption(f"📌 Đã bóc tách **{n_ft}** chú thích cuối bài `[1], [2]...` sang chân trang.")

            # Cảnh báo và nút chuẩn hóa cách dòng nếu file đang dính liền
            if vi_parsed["has_dense_spacing"]:
                c_dn1, c_dn2 = st.columns([3, 1])
                with c_dn1:
                    st.warning(f"⚠️ Bản dịch `{sel_vi_2}` đang có các đoạn văn dính liền kề (chưa có dòng trống `\\n\\n`). Khuyên dùng định dạng cách dòng để dễ đối chiếu.")
                with c_dn2:
                    if st.button("🪄 Chuẩn Hóa Cách Dòng", key="nw_btn_normalize_vi", type="primary"):
                        save_file(full_v2, vi_parsed["normalized_text"])
                        log_action("Novel Workflow", f"Chuẩn hóa cách dòng file {sel_vi_2}")
                        st.success("✅ Đã chuẩn hóa cách dòng thành công!")
                        st.rerun()

            m1, m2, m3 = st.columns(3)
            m1.metric("Số đoạn Bản gốc (Nội dung)", f"{raw_p2_count} đoạn")
            m2.metric("Số đoạn Bản dịch (Nội dung)", f"{vi_p2_count} đoạn")
            if raw_p2_count > 0 and vi_p2_count > 0:
                if raw_p2_count == vi_p2_count:
                    m3.metric("Khớp 1:1", "✅ Chuẩn 100%", "Không lệch đoạn")
                    with st.expander("🔍 Xem bảng đối chiếu Side-by-Side (Khớp 100%)", expanded=False):
                        _nw_render_side_by_side(raw_paras_2, vi_paras_2, height=520)
                else:
                    diff_cnt = abs(raw_p2_count - vi_p2_count)
                    m3.metric("Khớp 1:1", f"⚠️ Lệch {diff_cnt} đoạn", "Cần đối chiếu tìm điểm lệch", delta_color="inverse")
                    with st.expander(f"🔍 Bảng Đối Chiếu Từng Dòng Side-by-Side (Đang lệch {diff_cnt} đoạn)", expanded=True):
                        st.caption(f"💡 Cuộn bảng bên dưới để đối chiếu từng dòng giữa Bản gốc (**{raw_p2_count}** đoạn) và Bản dịch (**{vi_p2_count}** đoạn) nhằm xác định chính xác đoạn bị gộp hoặc dịch sót.")
                        _nw_render_side_by_side(raw_paras_2, vi_paras_2, height=520)

            with st.expander("👁️ Xem Bối Cảnh Lịch Sử & Xưng Hô (Memory)", expanded=False):
                t_mem1, t_mem2 = st.tabs(["Hồ sơ nhân vật", "Dòng thời gian gần nhất"])
                with t_mem1:
                    st.markdown(load_file(char_mem_path) if os.path.exists(char_mem_path) else "_Chưa có_")
                with t_mem2:
                    st.markdown(load_file(time_mem_path) if os.path.exists(time_mem_path) else "_Chưa có_")

            st.divider()

            # --- BƯỚC 2 ---
            st.markdown("#### 🔹 Bước 2: Lệnh 2.1 — AI QC Audit Đa Tầng")
            st.caption("AI Gemini 3.8 Flash quét 5 tiêu chí: Nghĩa gốc, Sót/Thừa, Character Drift, Timeline Conflict, Glossary Chốt.")

            prompt_2_1 = f"""Tôi là QC Lead đang kiểm duyệt bài nộp của thành viên dịch trong nhóm.
    Dưới đây là các tài liệu đối chiếu:
    - Bản gốc (KR/EN): [{sel_raw_2}]
    - Bản dịch của thành viên: [{sel_vi_2}]
    - Từ điển thuật ngữ chuẩn: [glossary/glossary.md]
    - Hồ sơ nhân vật & xưng hô lịch sử: [memory/characters.md]
    - Bối cảnh & tóm tắt các chap trước: [memory/timeline_summary.md]

    Hãy đối chiếu chi tiết từng câu của bản dịch với bản gốc và các tài liệu trên để lập BÁO CÁO QC:

    1. ĐÁNH GIÁ TỔNG QUAN:
       - Điểm đánh giá chất lượng dịch (thang điểm 10).
       - Nhận xét ưu điểm & các lỗi thường gặp của thành viên.

    2. BẢNG PHÁT HIỆN LỖI CHI TIẾT THEO TỪNG ĐOẠN:
       - Lỗi Nghiêm Trọng: Dịch sai nghĩa gốc, dịch thiếu câu/ý (Omission), tự ý phóng tác/thêm thắt (Addition).
       - Lỗi Lệch Nhân Vật & Xưng Hô (Character Drift): Nhảy xưng hô lệch so với hồ sơ trong [memory/characters.md] hoặc đổi đại từ ngôi 3 không nhất quán.
       - Lỗi Mâu Thuẫn Diễn Biến (Timeline / State Conflict): Dịch sai ngữ cảnh, trái ngược với trạng thái nhân vật / thương tích / địa điểm được tóm tắt trong [memory/timeline_summary.md].
       - Lỗi Quy Ước: Sai lệch thuật ngữ so với các dòng đã Chốt=TRUE trong Google Sheet / Glossary.
       - Gợi ý Diễn Đạt: Câu văn thô, lạm dụng cấu trúc bị động (bị/được/bởi).
       - ⚠️ QUY TẮC HẬU TỐ TIẾNG HÀN (BẤT DI BẤT DỊCH): Tuyệt đối KHÔNG bắt lỗi việc trans giữ hậu tố thân mật tiếng Hàn như `-ie`, `-ah`, `-yah` (ví dụ: `Yoohyun-ie`, `Yerim-ie`, `Yoojin-ie`, `Peace-ie`, `Yoohyun-ah`, `Yerim-ah`, `Peace-ah`...). Chấp nhận cả ở lời thoại và văn trần thuật ngôi 3/độc thoại. CẤM gán nhãn các hậu tố này là "lỗi hành văn", "lạm dụng hậu tố", hay "thừa thãi".
       * Format bảng: [Đoạn số] | [Câu gốc KR/EN] | [Câu trans dịch] | [Vấn đề phát hiện] | [Đề xuất sửa tối thiểu (Minimal Patch)]

    3. DANH SÁCH THUẬT NGỮ & NHÂN VẬT MỚI:
       - Thuật ngữ mới đề xuất thêm vào Glossary.
       - Nhân vật mới hoặc bước tiến quan hệ mới cần ghi nhận vào Memory.

    (CHỈ XUẤT BÁO CÁO VÀ BẢNG LỖI, CHƯA XUẤT TOÀN VĂN)."""

            st.session_state["nw_p21"] = prompt_2_1
            st.text_area("📋 Prompt Lệnh 2.1 (Copy dán vào Chat IDE):", value=prompt_2_1, height=200, key="nw_p21")

            st.divider()

            # --- BƯỚC 3 (INTEGRATED MERGER TOOL) ---
            st.markdown("#### ⚡ Bước 3: Lead Duyệt Sửa & Ghép File Xen Kẽ result_qc Bằng Tool")
            st.caption("Sau khi xem bảng lỗi của AI, Lead nhập ghi chú duyệt. Bạn có thể để AI patch hoặc dùng Tool bên dưới để ghép xen kẽ ngay lập tức.")

            default_chap_2 = _nw_extract_chap_num(sel_vi_2 or sel_raw_2)
            c_qcchap1, c_qcchap2 = st.columns([1, 2])
            with c_qcchap1:
                chap_num_2 = st.text_input("🔢 Chọn / Nhập Số Chap (cập nhật Glossary & Memory):", value=default_chap_2, key="nw_chap_num_2", help="Nhập số chương (ví dụ: 80, 347) để ghi nhận vào cột Chap của Google Sheets.")
            with c_qcchap2:
                st.caption("💡 Số chap này sẽ được ghép trực tiếp vào Prompt Lệnh 2.2 để AI ghi nhận Chap chuẩn.")

            lead_notes_2 = st.text_area("Ghi chú duyệt của Lead:", placeholder="VD: Duyệt toàn bộ đề xuất của AI. Đoạn 14 giữ nguyên của trans, đoạn 20 sửa theo ý tôi...", height=80, key="nw_lead_notes_2")
            base_name_2 = os.path.basename(sel_vi_2).rsplit('.', 1)[0] if sel_vi_2 and sel_vi_2 != "(Chưa có file trans)" else "ten_file"

            prompt_2_2 = f"""Tôi duyệt các đề xuất sửa sau: {lead_notes_2 or '[GHI CHÚ DUYỆT CỦA LEAD]'}

    1. CẬP NHẬT GLOSSARY:
       - Tự động đẩy thuật ngữ mới được duyệt lên Google Sheet với cột Chap = '{chap_num_2}' và cập nhật [glossary/glossary.md] (bảo vệ tuyệt đối các dòng đã Chốt=TRUE).

    2. CẬP NHẬT BỘ NHỚ DÀI HẠN (LONG-TERM MEMORY):
       - Nếu có nhân vật mới hoặc mối quan hệ xưng hô mới được xác nhận: Bổ sung dòng mới vào bảng [memory/characters.md].
       - Tóm tắt 2-3 câu ngắn gọn về diễn biến cốt lõi chương này (ai làm gì, đang ở đâu, trạng thái ra sao) và nối tiếp vào cuối file [memory/timeline_summary.md] (ghi rõ [Chap {chap_num_2}]).

    3. SINH BẢN DỊCH TIẾNG VIỆT ĐÃ SỬA (PATCHED TRANSLATION):
       - Áp dụng các sửa đổi đã duyệt vào bản dịch của trans và xuất bản dịch tiếng Việt hoàn chỉnh để tôi ghép file xen kẽ."""

            st.session_state["nw_p22"] = prompt_2_2
            st.text_area("📋 Prompt Lệnh 2.2 (Copy dán vào Chat IDE):", value=prompt_2_2, height=175, key="nw_p22")

            chosen_file_2 = sel_vi_2 if (sel_vi_2 and sel_vi_2 != "(Chưa có file trans)") else (sel_raw_2 if (sel_raw_2 and sel_raw_2 != "(Chưa có file raw)") else "ten_file")
            out_dir_2 = _nw_get_output_dir(chosen_file_2, default_sub='qc')
            rel_out_dir_2 = os.path.relpath(out_dir_2, BASE_DIR).replace('\\', '/')
            out_path_2 = os.path.join(out_dir_2, f'result_qc_{base_name_2}.txt')
            rel_out_path_2 = os.path.relpath(out_path_2, BASE_DIR).replace('\\', '/')
            clean_path_2 = os.path.join(out_dir_2, f'clean_qc_{base_name_2}.txt')
            rel_clean_path_2 = os.path.relpath(clean_path_2, BASE_DIR).replace('\\', '/')

            st.markdown(f"##### 🛠️ Ghép Nhanh File Xen Kẽ {rel_out_path_2} Bằng Tool")
            l2_patched_trans = st.text_area("Dán nội dung bản dịch tiếng Việt sau khi AI đã patch (hoặc bài dịch của trans nếu sửa ít):", height=150, key="nw_l2_patched_input", placeholder="Dán bản dịch tiếng Việt vào đây...")
        
            if st.button(f"🚀 Ghép File Xen Kẽ result_qc 1:1 & Lưu {rel_out_dir_2}/", type="primary", key="nw_l2_btn_merge"):
                parsed_patched = _nw_parse_novel_file(l2_patched_trans)
                v_list2 = parsed_patched["body"]
                if not raw_paras_2:
                    st.error("❌ Chưa nạp được nội dung Bản gốc từ Bước 1!")
                elif not v_list2:
                    st.error("❌ Chưa dán nội dung Bản dịch tiếng Việt!")
                elif len(raw_paras_2) != len(v_list2):
                    st.error(f"❌ Lệch số đoạn nội dung: Bản gốc có {len(raw_paras_2)} đoạn, Bản dịch có {len(v_list2)} đoạn! (Lệch {abs(len(raw_paras_2)-len(v_list2))} đoạn)")
                else:
                    lines_qc = []
                    for k, v in zip(raw_paras_2, v_list2):
                        lines_qc.append(f"KR: {k}")
                        lines_qc.append(v)
                        lines_qc.append("")
                
                    header_prefix = ""
                    act_headers = parsed_patched["headers"] or vi_parsed["headers"]
                    if act_headers:
                        header_prefix = "\n".join(act_headers) + "\n\n"

                    footer_suffix = ""
                    act_footers = parsed_patched["footers"] or raw_parsed["footers"] or vi_parsed["footers"]
                    if act_footers:
                        footer_suffix = "\n\n---\n" + "\n".join(act_footers)

                    out_content_2 = header_prefix + "\n".join(lines_qc).rstrip() + footer_suffix + "\n"
                    os.makedirs(out_dir_2, exist_ok=True)
                    save_file(out_path_2, out_content_2)
                    log_action("Novel Workflow", f"QC Lead ghép 1:1 thành công {rel_out_path_2}")
                    st.success(f"🎉 Đã ghép thành công file `{rel_out_path_2}` với {len(raw_paras_2)} cặp đoạn 1:1!")
                    st.download_button("⬇️ Tải file xen kẽ result_qc (.txt)", out_content_2, file_name=f"result_qc_{base_name_2}.txt", mime="text/plain", key="nw_dl_qc_2")

            st.divider()

            # --- BƯỚC 4 ---
            st.markdown("#### 🔹 Bước 4: Lead Mở Notepad++ Tự Tay Biên Tập")
            st.info(f"📂 Hãy mở file `{rel_out_path_2}` bằng **Notepad++**. Tự tay trau chuốt từng câu chữ theo đúng giọng văn mong muốn, sau đó nhấn `Ctrl + S` để lưu.")

            st.divider()

            # --- BƯỚC 5 (INTEGRATED TOOL & LONG-TERM MEMORY UPDATE) ---
            st.markdown("#### ✂️ Bước 5: Lọc Tiếng Việt Sạch & Cập Nhật Long-Term Memory")
            st.caption("Trích xuất bản dịch sạch từ file result_qc vừa sửa để đăng web, đồng thời lưu trữ bộ nhớ dài hạn cho các chương kế tiếp.")

            if st.button("✂️ Lọc Lấy Bản Dịch Sạch Từ file result_qc", type="primary", key="nw_l2_run_clean"):
                target_f2 = out_path_2
                if not os.path.exists(target_f2):
                    legacy_f2 = os.path.join(BASE_DIR, 'output', f'result_qc_{base_name_2}.txt')
                    if os.path.exists(legacy_f2):
                        target_f2 = legacy_f2
                if os.path.exists(target_f2):
                    c_txt2 = load_file(target_f2)
                    clean_res2 = _nw_clean_vi(c_txt2)
                    st.session_state['nw_l2_clean_res'] = clean_res2
                    os.makedirs(out_dir_2, exist_ok=True)
                    save_file(clean_path_2, clean_res2)
                    st.success(f"✅ Đã trích xuất sạch {len(_nw_split_paras(clean_res2))} đoạn tiếng Việt và lưu tại `{rel_clean_path_2}`!")
                else:
                    st.warning(f"⚠️ Chưa tìm thấy file `{rel_out_path_2}` trên máy.")

            if st.session_state.get('nw_l2_clean_res'):
                st.text_area("📄 Bản dịch sạch chuẩn bị đăng:", value=st.session_state['nw_l2_clean_res'], height=220, key="nw_l2_clean_view")
                st.download_button("⬇️ Tải bản dịch sạch (.txt)", st.session_state['nw_l2_clean_res'], file_name=f"clean_qc_{base_name_2}.txt", mime="text/plain", key="nw_dl_clean_l2")

            st.markdown("##### 💾 Cập nhật Long-Term Memory Chương Này")
            mem_f_tab1, mem_f_tab2 = st.tabs(["1. Ghi nhận Dòng Thời Gian (Timeline)", "2. Bổ sung Nhân Vật Mới (Characters)"])
        
            with mem_f_tab1:
                st.markdown("###### 🤖 Yêu cầu AI tự động tóm tắt & cập nhật Memory Timeline")
                st.caption("Copy prompt bên dưới dán vào Chat IDE để AI tự đọc bài QC và ghi nhận vào `memory/timeline_summary.md`.")
                qc_ch_tag_val = f"Chap {base_name_2.replace('chap_', '').replace('ch_', '').replace('-kr', '').replace('-en', '').replace('-vi', '')}" if base_name_2 and base_name_2 != "ten_file" else "Chap X"
                prompt_mem_2 = f"""Dựa vào bản dịch đã QC của [{sel_vi_2}], hãy đọc và tự động tóm tắt rồi nối tiếp (append) vào cuối file [memory/timeline_summary.md] theo đúng cấu trúc chuẩn sau:

    ### [{qc_ch_tag_val}]
    - **Địa điểm & Bối cảnh:** [Vị trí, không gian diễn ra các sự kiện chính]
    - **Diễn biến chính:** [Tóm tắt 2-3 câu ngắn gọn diễn biến cốt lõi chương này]
    - **Trạng thái nhân vật:** [Tình trạng sức khỏe, tâm lý, đồ đạc hoặc đồng hành quan trọng]

    (LƯU Ý: Tự ghi/nối tiếp vào cuối file memory/timeline_summary.md, tuyệt đối không ghi đè làm mất nội dung các chương trước)."""

                st.session_state["nw_p52_qc"] = prompt_mem_2
                st.text_area("📋 Prompt Lệnh AI (Copy dán vào Chat IDE để AI tự cập nhật):", value=prompt_mem_2, height=165, key="nw_p52_qc")

                with st.expander("🛠️ Hoặc Tự Nhập / Chỉnh Sửa Thủ Công (Nếu Muốn)", expanded=False):
                    with st.form("nw_l2_time_form"):
                        ct1, ct2 = st.columns([1, 2])
                        with ct1:
                            qc_ch_tag = st.text_input("Mã chương:", value=qc_ch_tag_val, key="nw_qc_ch_tag")
                            qc_ch_loc = st.text_input("Địa điểm & Bối cảnh:", placeholder="VD: Sảnh chính Hội Haeyeon", key="nw_qc_ch_loc")
                        with ct2:
                            qc_ch_plot = st.text_area("Diễn biến chính (2-3 câu):", placeholder="VD: Sung Hyunjae đến gặp Yoojin bàn về việc cứu viện...", height=80, key="nw_qc_ch_plot")
                            qc_ch_sta = st.text_input("Trạng thái nhân vật:", placeholder="VD: Yoojin đã hồi phục thể lực; Hyunjae nắm tình hình", key="nw_qc_ch_sta")
                        sub_time_2 = st.form_submit_button("💾 Nối vào memory/timeline_summary.md", type="secondary")
                        if sub_time_2:
                            if not qc_ch_plot.strip():
                                st.error("❌ Chưa nhập diễn biến chính!")
                            else:
                                entry2 = f"\n\n### [{qc_ch_tag}]\n- **Địa điểm & Bối cảnh:** {qc_ch_loc.strip()}\n- **Diễn biến chính:** {qc_ch_plot.strip()}\n- **Trạng thái nhân vật:** {qc_ch_sta.strip()}"
                                os.makedirs(os.path.dirname(time_mem_path), exist_ok=True)
                                with open(time_mem_path, 'a', encoding='utf-8') as _mf:
                                    _mf.write(entry2)
                                log_action("Novel Workflow", f"QC Lead cập nhật timeline [{qc_ch_tag}]")
                                st.success(f"✅ Đã ghi nhận `[{qc_ch_tag}]` vào `memory/timeline_summary.md`!")

            with mem_f_tab2:
                with st.form("nw_l2_char_form"):
                    cc1, cc2, cc3 = st.columns(3)
                    with cc1:
                        new_c_kr = st.text_input("Tên gốc (KR/EN):", placeholder="VD: 황림")
                        new_c_vi = st.text_input("Tên dịch tiếng Việt:", placeholder="VD: Hoàng Lâm")
                    with cc2:
                        new_c_gender = st.selectbox("Giới tính:", ["Nam", "Nữ", "Khác", "Không rõ"])
                        new_c_pronoun = st.text_input("Đại từ ngôi 3:", value="anh / cậu / cô / hắn")
                    with cc3:
                        new_c_role = st.text_input("Vai trò / Tổ chức:", placeholder="VD: Thợ săn cấp S Trung Quốc")
                        new_c_speech = st.text_input("Xưng hô / Phong cách thoại:", placeholder="VD: Gọi Yoojin là 'cậu'")
                    new_c_notes = st.text_input("Ghi chú quan trọng:", placeholder="VD: Tính tình ôn hòa hơn Sở Hoa Vân")
                    sub_char_2 = st.form_submit_button("💾 Thêm Nhân Vật Vào memory/characters.md", type="secondary")
                    if sub_char_2:
                        if not new_c_kr.strip() or not new_c_vi.strip():
                            st.error("❌ Cần nhập Tên gốc và Tên dịch tiếng Việt!")
                        else:
                            row = f"| **{new_c_kr.strip()}** | **{new_c_vi.strip()}** | {new_c_gender} | {new_c_role.strip()} | {new_c_speech.strip()} | `{new_c_pronoun.strip()}` | {new_c_notes.strip()} |\n"
                            os.makedirs(os.path.dirname(char_mem_path), exist_ok=True)
                            with open(char_mem_path, 'a', encoding='utf-8') as _cf:
                                _cf.write(row)
                            log_action("Novel Workflow", f"QC Lead thêm nhân vật mới: {new_c_vi}")
                            st.success(f"✅ Đã thêm **{new_c_vi}** vào `memory/characters.md`!")

        # ============================================================
        # =================== TAB 3: QUẢN LÝ MEMORY ===================
        # ============================================================
        with nw_tabs[2]:
            st.markdown("### 🧠 Quản Lý Memory Toàn Thể")
            st.caption("Xem, chỉnh sửa hoặc phục hồi toàn bộ nội dung của hai tệp bộ nhớ dài hạn.")

            mem_all1, mem_all2 = st.tabs(["🧑 Hồ Sơ Nhân Vật (characters.md)", "📅 Dòng Thời Gian (timeline_summary.md)"])

            with mem_all1:
                char_full_c = load_file(char_mem_path) if os.path.exists(char_mem_path) else ""
                char_all_edit = st.text_area("Toàn bộ nội dung characters.md:", value=char_full_c, height=450, key="nw_all_char_edit")
                if st.button("💾 Lưu characters.md", type="primary", key="nw_btn_save_all_char"):
                    save_file(char_mem_path, char_all_edit)
                    log_action("Novel Workflow", "Lưu toàn thể characters.md")
                    st.success("✅ Đã lưu thành công `memory/characters.md`!")

            with mem_all2:
                time_full_c = load_file(time_mem_path) if os.path.exists(time_mem_path) else ""
                time_all_edit = st.text_area("Toàn bộ nội dung timeline_summary.md:", value=time_full_c, height=450, key="nw_all_time_edit")
                if st.button("💾 Lưu timeline_summary.md", type="primary", key="nw_btn_save_all_time"):
                    save_file(time_mem_path, time_all_edit)
                    log_action("Novel Workflow", "Lưu toàn thể timeline_summary.md")
                    st.success("✅ Đã lưu thành công `memory/timeline_summary.md`!")

# =================== TAB 15: DEADLINE & TIẾN ĐỘ ===================
if tabs.is_active(15):
    with tabs[15]:
        render_deadline_dashboard()

# =================== TAB 16: GHÉP XEN KẼ SONG NGỮ ===================
if tabs.is_active(16):
    with tabs[16]:
        render_interleaved_merger_tool()

# =================== TAB 17: NỘP FILE LÊN DRIVE ===================
if tabs.is_active(17):
    with tabs[17]:
        render_drive_uploader_tool()

# =================== TAB 18: XÓA RAW ===================
if tabs.is_active(18):
    with tabs[18]:
        render_clean_raw_tool()

# =================== TAB 19: MONETIZE NOVEL ===================
if tabs.is_active(19):
    with tabs[19]:
        try:
            from monetize_helper import render_monetize_novel_hub
        except ImportError:
            from scripts.monetize_helper import render_monetize_novel_hub
        render_monetize_novel_hub()

# =================== TAB 20: RIDI DECRYPTOR ===================
if tabs.is_active(20):
    with tabs[20]:
        try:
            from ridi_decrypt_helper import render_ridi_decryptor_hub
        except ImportError:
            from scripts.ridi_decrypt_helper import render_ridi_decryptor_hub
        render_ridi_decryptor_hub()

# =================== TAB 21: PSD DIFF UPDATER ===================
if tabs.is_active(21):
    with tabs[21]:
        try:
            from psd_diff_helper import render_psd_diff_hub
        except ImportError:
            from scripts.psd_diff_helper import render_psd_diff_hub
        render_psd_diff_hub()







