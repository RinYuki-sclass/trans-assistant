"""
Ridibooks DRM Decryptor & EPUB Extractor Web UI Helper.
Integrates Ridibooks Desktop (v4 & v11) decryption and EPUB-to-Markdown extraction
into the Trans-Tool Streamlit interface.
"""

import base64
import binascii
import hashlib
import io
import json
import os
import re
import zipfile
from typing import Any, Dict, List, Optional, Tuple

import streamlit as st
from Cryptodome.Cipher import AES
from Cryptodome.Util.Padding import pad, unpad

try:
    import keyring
except ImportError:
    keyring = None

try:
    import ebooklib
    from ebooklib import epub
    from bs4 import BeautifulSoup
    HAS_EPUB_LIBS = True
except ImportError:
    HAS_EPUB_LIBS = False


DEFAULT_RIDIBOOKS_PATH = os.path.join(os.getenv("APPDATA", ""), "Ridibooks")
WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_OUTPUT_DIR = os.path.join(WORKSPACE_ROOT, "output", "ridi_decrypted")
TITLE_CACHE_PATH = os.path.join(WORKSPACE_ROOT, "data", "ridi_title_cache.json")


def load_title_cache() -> Dict[str, str]:
    if os.path.exists(TITLE_CACHE_PATH):
        try:
            with open(TITLE_CACHE_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                return {str(k): str(v) for k, v in data.items()}
        except Exception:
            pass
    return {}


def save_title_cache(cache: Dict[str, str]) -> None:
    os.makedirs(os.path.dirname(TITLE_CACHE_PATH), exist_ok=True)
    with open(TITLE_CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)


def fetch_ridi_titles_online(book_ids: List[str]) -> Tuple[Dict[str, str], int]:
    """
    Fetch Korean titles from ridibooks.com/books/<id> using cloudscraper (bypasses Cloudflare)
    and persist them in data/ridi_title_cache.json.
    Returns (updated_cache, newly_fetched_count).
    """
    cache = load_title_cache()
    missing = [bid for bid in book_ids if bid not in cache]
    if not missing:
        return cache, 0

    try:
        import cloudscraper
        scraper = cloudscraper.create_scraper()
    except Exception:
        scraper = None

    fetched = 0
    for bid in missing:
        url = f"https://ridibooks.com/books/{bid}"
        html = ""
        try:
            if scraper is not None:
                resp = scraper.get(url, timeout=10)
                if resp.status_code == 200:
                    html = resp.text
            else:
                import httpx
                resp = httpx.get(url, follow_redirects=True, timeout=10)
                if resp.status_code == 200:
                    html = resp.text
        except Exception:
            continue

        if not html:
            continue

        title_text = ""
        if HAS_EPUB_LIBS:
            soup = BeautifulSoup(html, "html.parser")
            if soup.title and soup.title.string:
                title_text = soup.title.string.strip()
        else:
            m = re.search(r"<title[^>]*>(.*?)</title>", html, re.S)
            if m:
                title_text = m.group(1).strip()

        title_text = re.sub(r"\s*[-|]\s*리디\s*$", "", title_text).strip()
        if title_text and "Just a moment" not in title_text:
            cache[bid] = title_text
            fetched += 1

    if fetched > 0:
        save_title_cache(cache)
    return cache, fetched


# ============================================================
# 1. AUTO-DETECTION & LOG PARSING
# ============================================================

def get_usernames_from_os(ridi_path: str = DEFAULT_RIDIBOOKS_PATH) -> List[str]:
    """Return list of Ridibooks usernames found in datastores/user."""
    user_path = os.path.join(ridi_path, "datastores", "user")
    if not os.path.exists(user_path):
        return []
    return sorted(
        d for d in os.listdir(user_path)
        if os.path.isdir(os.path.join(user_path, d))
    )


def get_secret_key_from_os(ridi_path: str = DEFAULT_RIDIBOOKS_PATH) -> Tuple[Optional[str], str]:
    """
    Detect Secret Key / Device ID from Windows Credential Manager or Ridibooks Logs.
    Returns (key_str, source_description).
    """
    if keyring is not None:
        try:
            encoded_pwd = keyring.get_password("com.ridi.books", "global")
            if encoded_pwd:
                decoded = base64.b64decode(encoded_pwd).decode("utf-8")
                return decoded, "Windows Credential Manager (com.ridi.books)"
        except Exception:
            pass

    log_paths = [
        os.path.join(ridi_path, "Logs"),
        os.path.join(ridi_path, "Logs", "Logs"),
    ]
    for log_path in log_paths:
        if not os.path.exists(log_path):
            continue
        files = [
            os.path.join(log_path, f)
            for f in os.listdir(log_path)
            if f.endswith(".log")
        ]
        files.sort(key=os.path.getmtime, reverse=True)
        for file_path in files:
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    f.seek(0, os.SEEK_END)
                    f_size = f.tell()
                    f.seek(max(0, f_size - 1024 * 1024))
                    content = f.read()
                match = re.search(r'"deviceId":"([a-f0-9-]{36})"', content)
                if match:
                    return match.group(1), f"App Log ({os.path.basename(file_path)})"
                secret_match = re.search(r'>>>> RIDI SECRET KEY:\s*([a-f0-9-]{36})', content)
                if secret_match:
                    return secret_match.group(1), f"App Log Secret ({os.path.basename(file_path)})"
            except Exception:
                continue

    return None, "Không tự động tìm thấy"


def normalize_secret_key(raw_input: str) -> str:
    """Decode base64 Credential Manager value if pasted, otherwise strip whitespace."""
    val = (raw_input or "").strip()
    if len(val) > 36:
        try:
            decoded = base64.b64decode(val).decode("utf-8").strip()
            if len(decoded) == 36:
                return decoded
        except Exception:
            pass
    return val


def refine_device_id_from_settings(
    secret_key: str,
    ridi_path: str = DEFAULT_RIDIBOOKS_PATH,
) -> Tuple[str, Optional[str]]:
    """
    Decrypt datastores/global/Settings (v4) to extract the actual deviceId used for books.
    Returns (final_device_id, note_message).
    """
    if len(secret_key) != 36:
        return secret_key, None

    settings_path = os.path.join(ridi_path, "datastores", "global", "Settings")
    if not os.path.exists(settings_path):
        return secret_key, f"Không thấy file Settings tại {settings_path}"

    try:
        with open(settings_path, "rb") as f:
            s_data = f.read()

        s_key_candidates = [secret_key.encode("utf-8")]
        if len(secret_key.encode("utf-8")) % 16 != 0:
            s_key_candidates.append(pad(secret_key.encode("utf-8"), 16)[:32])

        for sk in s_key_candidates:
            try:
                aes_key = sk[:32] if len(sk) >= 32 else sk[:16]
                s_aes = AES.new(aes_key, AES.MODE_ECB)
                s_plaintext = s_aes.decrypt(s_data[256:])
                last_brace = s_plaintext.rfind(b"}")
                if last_brace != -1:
                    s_json = json.loads(s_plaintext[: last_brace + 1])
                    real_device_id = None
                    if "data" in s_json and "device" in s_json["data"]:
                        real_device_id = s_json["data"]["device"].get("deviceId")
                    elif "device" in s_json:
                        real_device_id = s_json["device"].get("deviceId")
                    if real_device_id:
                        return real_device_id, "Đã trích xuất Device ID thực tế từ Settings"
            except Exception:
                continue

        return secret_key, "Tìm thấy Settings nhưng không giải mã được bằng key hiện tại"
    except Exception as e:
        return secret_key, f"Lỗi đọc Settings: {e}"


def parse_ridi_debug_log() -> Tuple[Dict[str, str], str]:
    """
    Parse ~/ridi_debug.log to extract {book_id: book_key} and return (map, raw_tail).
    """
    log_path = os.path.join(os.path.expanduser("~"), "ridi_debug.log")
    book_keys: Dict[str, str] = {}
    if not os.path.exists(log_path):
        return book_keys, ""

    try:
        with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        for match in re.finditer(r"BOOK ID:\s*(\S+)\s*\|\s*BOOK KEY:\s*([a-f0-9A-Za-z]{16,32})", content):
            book_keys[match.group(1)] = match.group(2)
        lines = content.splitlines()
        tail = "\n".join(lines[-80:]) if len(lines) > 80 else content
        return book_keys, tail
    except Exception:
        return book_keys, ""


def scan_app_logs_for_keys(ridi_path: str = DEFAULT_RIDIBOOKS_PATH) -> List[Dict[str, str]]:
    """Scan Ridibooks app logs for deviceId / RIDI SECRET KEY entries."""
    findings: List[Dict[str, str]] = []
    log_paths = [
        os.path.join(ridi_path, "Logs"),
        os.path.join(ridi_path, "Logs", "Logs"),
    ]
    seen = set()
    for log_path in log_paths:
        if not os.path.exists(log_path):
            continue
        files = [os.path.join(log_path, f) for f in os.listdir(log_path) if f.endswith(".log")]
        files.sort(key=os.path.getmtime, reverse=True)
        for fp in files[:10]:
            try:
                with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                    f.seek(0, os.SEEK_END)
                    size = f.tell()
                    f.seek(max(0, size - 1024 * 1024))
                    content = f.read()
                for m in re.finditer(r'"deviceId":"([a-f0-9-]{36})"', content):
                    val = m.group(1)
                    if ("deviceId", val) not in seen:
                        seen.add(("deviceId", val))
                        findings.append({"type": "deviceId", "value": val, "file": os.path.basename(fp)})
                for m in re.finditer(r'>>>> RIDI SECRET KEY:\s*([a-f0-9-]{36})', content):
                    val = m.group(1)
                    if ("secret", val) not in seen:
                        seen.add(("secret", val))
                        findings.append({"type": "RIDI SECRET KEY", "value": val, "file": os.path.basename(fp)})
            except Exception:
                continue
    return findings


# ============================================================
# 2. DATABASE & BOOK DECRYPTION
# ============================================================

def decrypt_book_database(
    book_db_path: str,
    device_id: str,
    username: str,
) -> Tuple[Optional[Dict[str, Any]], int, str]:
    """
    Decrypt Ridibooks 'book' database.
    Returns (json_dict_or_none, db_version, status_message).
    """
    if not os.path.exists(book_db_path):
        return None, -1, f"Không tìm thấy database tại {book_db_path}"

    try:
        with open(book_db_path, "rb") as f:
            data = f.read()

        db_version = int.from_bytes(data[4:8], byteorder="big")
        user_candidates = [username, username.replace("_", "")]
        keys_to_try = [
            device_id.encode("utf-8"),
            device_id.encode("utf-8")[:16],
        ]
        for u in user_candidates:
            key_str = f"book-{u}"
            sha1_hex = hashlib.sha1(key_str.encode()).hexdigest()
            keys_to_try.append(sha1_hex[2:18].encode("utf-8"))
        keys_to_try.append(b"dkdlfeksdkanzlsksjgdjdiwl")

        for candidate in keys_to_try:
            key = candidate
            if len(key) % 16 != 0:
                key = pad(key, 16)
            if len(key) > 32:
                key = key[:32]
            elif 24 < len(key) < 32:
                key = key[:24]
            elif 16 < len(key) < 24:
                key = key[:16]

            try:
                aes = AES.new(key, AES.MODE_ECB)
                plaintext = aes.decrypt(data[256:])
                if b'{"' in plaintext[:50] or b"downloaded" in plaintext[:500]:
                    last_brace = plaintext.rfind(b"}")
                    if last_brace != -1:
                        return json.loads(plaintext[: last_brace + 1]), db_version, "OK"
            except Exception:
                continue

        return None, db_version, "Không giải mã được database `book` (sẽ dùng tên thư mục/ID)."
    except Exception as e:
        return None, -1, f"Lỗi đọc database: {e}"


def validate_filename(title: str) -> str:
    for ch in '<>:"/\\|?*':
        title = title.replace(ch, "")
    return title.strip() or "untitled"


def scan_ridi_library(
    ridi_path: str,
    username: str,
    device_id: str,
    out_dir: str,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Scan Ridibooks library for all downloaded books and merge with DB metadata & log keys.
    """
    book_db_path = os.path.join(ridi_path, "datastores", "user", username, "book")
    jsondict, db_version, db_msg = decrypt_book_database(book_db_path, device_id, username)

    id_to_meta: Dict[str, Dict[str, Any]] = {}
    if jsondict:
        for value in jsondict.get("downloaded", {}).values():
            id_to_meta[str(value["id"])] = value

    debug_keys, _ = parse_ridi_debug_log()
    title_cache = load_title_cache()
    library_root = os.path.join(ridi_path, "library", username)
    if not os.path.exists(library_root):
        return [], {"db_version": db_version, "db_msg": db_msg, "library_exists": False}

    found_ids = sorted(
        d for d in os.listdir(library_root)
        if os.path.isdir(os.path.join(library_root, d))
    )

    books: List[Dict[str, Any]] = []
    for bid in found_ids:
        book_dir = os.path.join(library_root, bid)
        from_cache = False
        if bid in id_to_meta:
            meta = id_to_meta[bid]
            title = meta.get("title", {}).get("main") or f"Unknown_Book_{bid}"
            fmt = meta.get("format", "epub")
        else:
            if bid in title_cache:
                title = title_cache[bid]
                from_cache = True
            else:
                title = f"Unknown_Book_{bid}"
            if os.path.exists(os.path.join(book_dir, f"{bid}.pdf")):
                fmt = "pdf"
            elif os.path.exists(os.path.join(book_dir, f"{bid}.zip")):
                fmt = "zip"
            else:
                fmt = "epub"

        if fmt == "bom":
            fmt = "zip"

        dat_file = os.path.join(book_dir, f"{bid}.dat")
        enc_file = os.path.join(book_dir, f"{bid}.{fmt}")
        is_v11 = False
        content_dir = os.path.join(book_dir, "content")

        if not os.path.exists(enc_file):
            if fmt == "epub":
                v11_file = os.path.join(book_dir, f"{bid}.v11.epub")
                if os.path.exists(v11_file):
                    enc_file = v11_file
                    is_v11 = True
                elif os.path.exists(content_dir):
                    enc_file = content_dir
                    is_v11 = True

            if not os.path.exists(enc_file) and bid not in id_to_meta:
                for ext in ("pdf", "epub", "zip"):
                    test_file = os.path.join(book_dir, f"{bid}.{ext}")
                    if os.path.exists(test_file):
                        enc_file = test_file
                        fmt = ext
                        break

        safe_name = f"{validate_filename(title)} ({bid})" if from_cache else validate_filename(title)
        clean_title_out = (
            os.path.join(out_dir, validate_filename(title))
            if fmt == "zip"
            else os.path.join(out_dir, f"{validate_filename(title)}.{fmt}")
        )
        expected_out = (
            os.path.join(out_dir, safe_name)
            if fmt == "zip"
            else os.path.join(out_dir, f"{safe_name}.{fmt}")
        )
        already_dec = os.path.exists(expected_out) or os.path.exists(clean_title_out)

        books.append({
            "id": bid,
            "title": title,
            "safe_name": safe_name,
            "format": fmt,
            "is_v11": is_v11,
            "has_dat": os.path.exists(dat_file),
            "has_log_key": bid in debug_keys,
            "has_source": os.path.exists(enc_file),
            "dat_file": dat_file,
            "enc_file": enc_file,
            "out_path": clean_title_out if os.path.exists(clean_title_out) else expected_out,
            "already_decrypted": already_dec,
        })

    info = {
        "db_version": db_version,
        "db_msg": db_msg,
        "library_exists": True,
        "library_root": library_root,
        "db_matched": sum(1 for b in books if not b["title"].startswith("Unknown_Book_")),
    }
    return books, info


def extract_book_key(
    device_id_slice: str,
    dat_file: str,
    fmt: str,
    book_id: str,
    debug_keys: Optional[Dict[str, str]] = None,
) -> Tuple[Optional[bytes], str]:
    """Extract 16-byte book key from ridi_debug.log or .dat file."""
    if debug_keys and book_id in debug_keys:
        return debug_keys[book_id].encode("utf-8"), "ridi_debug.log"

    if not os.path.exists(dat_file):
        return None, f"Thiếu file {os.path.basename(dat_file)}"

    try:
        with open(dat_file, "rb") as f:
            iv = f.read(16)
            ciphertext = f.read()

        aes = AES.new(device_id_slice.encode("utf-8"), AES.MODE_CBC, bytes(iv))
        try:
            decrypted_bytes = unpad(aes.decrypt(ciphertext), 16)
        except Exception:
            decrypted_bytes = aes.decrypt(ciphertext)

        try:
            result = decrypted_bytes.decode("utf-8").encode("utf-8")
        except Exception:
            result = decrypted_bytes

        offset = 2 if fmt == "zip" else 68
        book_key = result[offset: offset + 16]
        if len(book_key) != 16:
            return None, f"Key giải mã từ .dat có độ dài không hợp lệ ({len(book_key)} bytes)"
        return book_key, ".dat"
    except Exception as e:
        return None, f"Lỗi giải mã .dat: {e}"


def _decrypt_cbc_file(key: bytes, encrypted_file: str, out_file: str) -> None:
    with open(encrypted_file, "rb") as infile:
        iv = infile.read(16)
        ciphertext = infile.read()

    aes = AES.new(key, AES.MODE_CBC, bytes(iv))
    try:
        plaintext = unpad(aes.decrypt(ciphertext), 16)
    except Exception:
        plaintext = aes.decrypt(ciphertext)

    with open(out_file, "wb") as outfile:
        outfile.write(plaintext)


def _extract_epub_dc_title(epub_path: str) -> Optional[str]:
    """Read DC:title metadata from a decrypted EPUB file."""
    if not HAS_EPUB_LIBS or not os.path.isfile(epub_path):
        return None
    try:
        book = epub.read_epub(epub_path)
        titles = book.get_metadata("DC", "title")
        if titles and titles[0] and titles[0][0]:
            return str(titles[0][0]).strip()
    except Exception:
        pass
    return None


def _finalize_epub_title_and_rename(
    out_file: str,
    book_id: str,
    out_dir: str,
) -> Tuple[str, Optional[str]]:
    """
    After decrypting an EPUB, read its internal DC:title (which includes volume number
    like '1권', '2권', '외전' even for 19+ books), update title cache, and rename the file.
    """
    dc_title = _extract_epub_dc_title(out_file)
    if not dc_title:
        return out_file, None

    cache = load_title_cache()
    cache[book_id] = dc_title
    save_title_cache(cache)

    new_name = f"{validate_filename(dc_title)}.epub"
    new_path = os.path.join(out_dir, new_name)
    if os.path.abspath(new_path) != os.path.abspath(out_file):
        if os.path.exists(new_path):
            new_path = os.path.join(out_dir, f"{validate_filename(dc_title)} ({book_id}).epub")
        try:
            os.replace(out_file, new_path)
            return new_path, dc_title
        except Exception:
            pass
    return out_file, dc_title


def decrypt_single_book(
    book: Dict[str, Any],
    device_id: str,
    out_dir: str,
    debug_keys: Optional[Dict[str, str]] = None,
) -> Tuple[bool, str, Optional[str]]:
    """
    Decrypt one book entry into out_dir.
    Returns (success, message, output_path).
    """
    os.makedirs(out_dir, exist_ok=True)
    key, key_src = extract_book_key(
        device_id[2:18],
        book["dat_file"],
        book["format"],
        book["id"],
        debug_keys=debug_keys,
    )
    if key is None:
        return False, key_src, None

    if not book["has_source"]:
        return False, f"Không tìm thấy file nguồn ({book['enc_file']})", None

    fmt = book["format"]
    safe_name = book["safe_name"]
    enc_file = book["enc_file"]

    try:
        if fmt == "zip":
            unzip_path = os.path.join(os.path.dirname(enc_file), book["id"])
            comic_out_dir = os.path.join(out_dir, safe_name)
            os.makedirs(comic_out_dir, exist_ok=True)

            with zipfile.ZipFile(enc_file, "r") as zip_ref:
                zip_ref.extractall(unzip_path)

            page_count = 0
            for entry in os.scandir(unzip_path):
                if entry.name == "zzzzzzzzzz":
                    os.remove(entry.path)
                    continue
                if entry.is_file():
                    _decrypt_cbc_file(key, entry.path, os.path.join(comic_out_dir, entry.name))
                    os.remove(entry.path)
                    page_count += 1
            if os.path.exists(unzip_path) and not os.listdir(unzip_path):
                os.rmdir(unzip_path)

            return True, f"Giải mã {page_count} trang truyện (key: {key_src})", comic_out_dir

        out_file = os.path.join(out_dir, f"{safe_name}.{fmt}")
        if book["is_v11"]:
            if os.path.isfile(enc_file):
                with zipfile.ZipFile(enc_file, "r") as zin, zipfile.ZipFile(out_file, "w") as zout:
                    for item in zin.infolist():
                        data = zin.read(item.filename)
                        if not item.is_dir() and len(data) > 16:
                            iv = data[:16]
                            ciphertext = data[16:]
                            aes = AES.new(key, AES.MODE_CBC, iv)
                            try:
                                plaintext = unpad(aes.decrypt(ciphertext), 16)
                            except Exception:
                                plaintext = aes.decrypt(ciphertext)
                            zout.writestr(item, plaintext)
                        else:
                            zout.writestr(item, data)
            else:
                with zipfile.ZipFile(out_file, "w") as zout:
                    for root, _, files in os.walk(enc_file):
                        for file in files:
                            if file == ".v11":
                                continue
                            file_path = os.path.join(root, file)
                            arcname = os.path.relpath(file_path, enc_file)
                            with open(file_path, "rb") as f:
                                data = f.read()
                            if len(data) > 16 and not (file.endswith(".html") or file.endswith(".xhtml")):
                                iv = data[:16]
                                ciphertext = data[16:]
                                aes = AES.new(key, AES.MODE_CBC, iv)
                                try:
                                    plaintext = unpad(aes.decrypt(ciphertext), 16)
                                except Exception:
                                    plaintext = aes.decrypt(ciphertext)
                                zout.writestr(arcname, plaintext)
                            else:
                                zout.writestr(arcname, data)
            out_file, dc_title = _finalize_epub_title_and_rename(out_file, book["id"], out_dir)
            title_note = f" → {dc_title}" if dc_title else ""
            return True, f"Giải mã v11 thành công (key: {key_src}){title_note}", out_file

        _decrypt_cbc_file(key, enc_file, out_file)
        if fmt == "epub":
            if not zipfile.is_zipfile(out_file):
                try:
                    os.remove(out_file)
                except OSError:
                    pass
                return (
                    False,
                    f"Key từ {key_src} không giải mã được EPUB (sai Device ID hoặc cần mở đọc 1 lần trong Ridibooks Desktop để lấy key vào ridi_debug.log).",
                    None,
                )
            out_file, dc_title = _finalize_epub_title_and_rename(out_file, book["id"], out_dir)
            title_note = f" → {dc_title}" if dc_title else ""
        else:
            title_note = ""
        return True, f"Giải mã thành công (key: {key_src}){title_note}", out_file

    except Exception as e:
        return False, f"Lỗi giải mã: {e}", None


# ============================================================
# 3. EPUB TO MARKDOWN EXTRACTOR
# ============================================================

def html_to_clean_md(html_content: bytes | str) -> str:
    """Convert EPUB chapter HTML/XHTML to clean Markdown with \\n\\n paragraph spacing."""
    soup = BeautifulSoup(html_content, "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()

    for h in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"]):
        level = int(h.name[1])
        h.replace_with(f"\n{'#' * level} {h.get_text().strip()}\n\n")

    for p in soup.find_all("p"):
        txt = p.get_text().strip()
        if txt:
            p.replace_with(f"{txt}\n\n")
        else:
            p.decompose()

    for br in soup.find_all("br"):
        br.replace_with("\n")

    text = soup.get_text()
    text = re.sub(r"[\u200b-\u200d\u2060-\u2064\ufeff]", "", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_epub_chapters(epub_source: str | bytes) -> List[Dict[str, str]]:
    """Read an EPUB file path or bytes in spine reading order and return list of {index, name, title, content}."""
    if not HAS_EPUB_LIBS:
        raise RuntimeError("Thiếu thư viện EbookLib hoặc beautifulsoup4.")

    if isinstance(epub_source, bytes):
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix=".epub") as tmp:
            tmp.write(epub_source)
            tmp_path = tmp.name
        try:
            book = epub.read_epub(tmp_path)
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
    else:
        book = epub.read_epub(epub_source)

    ordered_items = []
    seen_ids = set()
    for spine_entry in getattr(book, "spine", []):
        item_id = spine_entry[0] if isinstance(spine_entry, tuple) else spine_entry
        item = book.get_item_with_id(item_id)
        if item is not None and item.get_type() == ebooklib.ITEM_DOCUMENT:
            ordered_items.append(item)
            seen_ids.add(item.get_id())

    for item in book.get_items():
        if item.get_type() == ebooklib.ITEM_DOCUMENT and item.get_id() not in seen_ids:
            ordered_items.append(item)

    chapters: List[Dict[str, str]] = []
    idx = 0
    for item in ordered_items:
        md_text = html_to_clean_md(item.get_content())
        if not md_text:
            continue
        idx += 1
        first_line = md_text.splitlines()[0].lstrip("#").strip() if md_text else f"Chapter {idx}"
        chapters.append({
            "index": idx,
            "name": item.get_name(),
            "title": first_line[:80],
            "content": md_text,
        })
    return chapters


# ============================================================
# 4. STREAMLIT UI RENDERER
# ============================================================

def render_ridi_decryptor_hub():
    """Render the Ridi Decryptor & EPUB Extractor tab in Streamlit."""
    try:
        from ui_theme import render_editorial_page_header, render_kpi_strip
        render_editorial_page_header(
            "🔓 Ridibooks DRM Decryptor & EPUB Extractor",
            "Tự động nhận diện Device ID, giải mã sách EPUB/PDF/Comic từ ứng dụng Ridibooks Desktop và tách chương ra Markdown ngay trên trình duyệt.",
            badge="● Local Windows",
            badge_tone="teal",
            meta_text="v4 & v11",
        )
    except Exception:
        st.header("🔓 Ridibooks DRM Decryptor & EPUB Extractor")

    if os.name != "nt":
        st.warning("⚠️ Tính năng giải mã Ridibooks Desktop được thiết kế để chạy local trên Windows.")

    tab_decrypt, tab_epub_md, tab_logs = st.tabs([
        "🔓 Giải mã Thư viện Ridi",
        "📄 Tách Chương EPUB → Markdown",
        "🪵 Soi Log & Key (ridi_debug.log)",
    ])

    # --------------------------------------------------------
    # SUB-TAB 1: DECRYPT LIBRARY
    # --------------------------------------------------------
    with tab_decrypt:
        ridi_path = st.text_input(
            "Thư mục dữ liệu Ridibooks:",
            value=st.session_state.get("ridi_app_path", DEFAULT_RIDIBOOKS_PATH),
            key="ridi_app_path_input",
        )
        st.session_state["ridi_app_path"] = ridi_path

        usernames = get_usernames_from_os(ridi_path)
        auto_secret, secret_src = get_secret_key_from_os(ridi_path)

        c1, c2 = st.columns([1, 2])
        with c1:
            if usernames:
                selected_user = st.selectbox("👤 Username Ridibooks:", usernames, key="ridi_user_sel")
            else:
                selected_user = st.text_input("👤 Username Ridibooks (nhập tay):", value="", key="ridi_user_manual")

        with c2:
            out_dir = st.text_input(
                "📁 Thư mục lưu file sau giải mã:",
                value=st.session_state.get("ridi_out_dir", DEFAULT_OUTPUT_DIR),
                key="ridi_out_dir_input",
            )
            st.session_state["ridi_out_dir"] = out_dir

        with st.expander("🔑 Cấu hình Secret Key / Device ID (Tự động nhận diện)", expanded=(auto_secret is None)):
            if auto_secret:
                st.success(f"Đã tự động tìm thấy key từ **{secret_src}**: `{auto_secret}`")
            else:
                st.warning("Chưa tự động lấy được Secret Key từ Credential Manager hoặc Logs. Bạn có thể dán Secret Key hoặc chuỗi Base64 vào bên dưới.")

            manual_key = st.text_input(
                "Secret Key / Device ID (có thể dán Base64 từ Credential Manager):",
                value=st.session_state.get("ridi_manual_key", auto_secret or ""),
                key="ridi_secret_key_input",
            )
            st.session_state["ridi_manual_key"] = manual_key

        effective_secret = normalize_secret_key(manual_key or auto_secret or "")
        final_device_id, settings_note = refine_device_id_from_settings(effective_secret, ridi_path)

        if len(final_device_id) == 36:
            st.caption(f"🆔 Device ID sử dụng: `{final_device_id}`" + (f" — {settings_note}" if settings_note else ""))
        elif effective_secret:
            st.error(f"Device ID chưa đúng định dạng UUID 36 ký tự (`xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`). Hiện tại: `{effective_secret}`")

        col_scan, col_titles, col_refresh = st.columns([1.2, 1.2, 1])
        with col_scan:
            do_scan = st.button("🔍 Quét Thư Viện Ridibooks", type="primary", use_container_width=True, key="ridi_btn_scan")
        with col_titles:
            do_fetch_titles = st.button("🏷️ Lấy tên sách (Ridibooks)", use_container_width=True, key="ridi_btn_fetch_titles")
        with col_refresh:
            if st.button("📂 Mở thư mục Output", use_container_width=True, key="ridi_btn_open_out"):
                os.makedirs(out_dir, exist_ok=True)
                os.startfile(out_dir)

        if do_fetch_titles:
            current_books = st.session_state.get("ridi_scanned_books", [])
            if not current_books and selected_user and len(final_device_id) == 36:
                current_books, info = scan_ridi_library(ridi_path, selected_user, final_device_id, out_dir)
            ids_to_fetch = [b["id"] for b in current_books if b["title"].startswith("Unknown_Book_")]
            if not ids_to_fetch:
                st.info("Tất cả sách đã có tên (hoặc hãy bấm Quét Thư Viện trước).")
            else:
                with st.spinner(f"Đang tra tên {len(ids_to_fetch)} sách từ ridibooks.com..."):
                    _, n_fetched = fetch_ridi_titles_online(ids_to_fetch)
                if selected_user and len(final_device_id) == 36:
                    books_new, info_new = scan_ridi_library(ridi_path, selected_user, final_device_id, out_dir)
                    st.session_state["ridi_scanned_books"] = books_new
                    st.session_state["ridi_scan_info"] = info_new
                st.success(f"✅ Đã lấy thêm tên cho **{n_fetched}** sách từ Ridibooks.com!")

        if do_scan or "ridi_scanned_books" in st.session_state:
            if do_scan:
                if not selected_user:
                    st.error("Vui lòng chọn hoặc nhập Username Ridibooks.")
                elif len(final_device_id) != 36:
                    st.error("Chưa có Device ID hợp lệ (36 ký tự).")
                else:
                    books, info = scan_ridi_library(ridi_path, selected_user, final_device_id, out_dir)
                    st.session_state["ridi_scanned_books"] = books
                    st.session_state["ridi_scan_info"] = info

            books = st.session_state.get("ridi_scanned_books", [])
            info = st.session_state.get("ridi_scan_info", {})

            if info and not info.get("library_exists", True):
                st.error(f"Không tìm thấy thư mục library cho user `{selected_user}`.")
            elif books:
                try:
                    render_kpi_strip([
                        {"icon": "📚", "label": "Tổng sách tải về", "value": str(len(books)), "pill": f"DB v{info.get('db_version', '?')}", "tone": "teal"},
                        {"icon": "🏷️", "label": "Khớp tên từ DB", "value": f"{info.get('db_matched', 0)}/{len(books)}", "pill": info.get("db_msg", ""), "tone": "amber"},
                        {"icon": "✅", "label": "Đã giải mã sẵn", "value": str(sum(1 for b in books if b["already_decrypted"])), "pill": "Trong Output", "tone": "green"},
                    ])
                except Exception:
                    st.info(f"Tìm thấy {len(books)} cuốn sách (DB v{info.get('db_version', '?')}: {info.get('db_msg', '')}).")

                filter_q = st.text_input("🔎 Lọc nhanh theo tên hoặc Book ID:", value="", key="ridi_filter_q").strip().lower()
                filtered_books = [
                    b for b in books
                    if not filter_q or filter_q in b["title"].lower() or filter_q in b["id"].lower()
                ]

                sel_col1, sel_col2, _ = st.columns([1, 1, 3])
                with sel_col1:
                    if st.button("☑️ Chọn tất cả", key="ridi_sel_all", use_container_width=True):
                        for b in filtered_books:
                            st.session_state[f"ridi_chk_{b['id']}"] = True
                with sel_col2:
                    if st.button("⬜ Bỏ chọn", key="ridi_desel_all", use_container_width=True):
                        for b in filtered_books:
                            st.session_state[f"ridi_chk_{b['id']}"] = False

                selected_books: List[Dict[str, Any]] = []
                for b in filtered_books:
                    fmt_badge = f"{b['format'].upper()}{' v11' if b['is_v11'] else ''}"
                    key_badge = "🪵 Log Key" if b["has_log_key"] else ("🔑 .dat" if b["has_dat"] else "❌ Thiếu .dat")
                    done_badge = "✅ Đã có file" if b["already_decrypted"] else "⏳ Chưa giải mã"
                    label = f"**{b['title']}** (`{b['id']}`) · `{fmt_badge}` · {key_badge} · {done_badge}"
                    checked = st.checkbox(label, key=f"ridi_chk_{b['id']}")
                    if checked:
                        selected_books.append(b)

                if st.button(
                    f"🔓 Giải mã {len(selected_books)} cuốn đã chọn",
                    type="primary",
                    disabled=(len(selected_books) == 0),
                    key="ridi_btn_decrypt_selected",
                ):
                    debug_keys, _ = parse_ridi_debug_log()
                    prog = st.progress(0)
                    results = []
                    for idx, b in enumerate(selected_books):
                        ok, msg, out_path = decrypt_single_book(b, final_device_id, out_dir, debug_keys=debug_keys)
                        results.append((b["title"], b["id"], ok, msg, out_path))
                        prog.progress((idx + 1) / len(selected_books))

                    st.session_state["ridi_last_results"] = results
                    # Refresh scanned state
                    books_new, info_new = scan_ridi_library(ridi_path, selected_user, final_device_id, out_dir)
                    st.session_state["ridi_scanned_books"] = books_new
                    st.session_state["ridi_scan_info"] = info_new

                if st.session_state.get("ridi_last_results"):
                    st.subheader("📋 Kết quả giải mã gần nhất")
                    for title, bid, ok, msg, out_path in st.session_state["ridi_last_results"]:
                        if ok:
                            col_msg, col_dl = st.columns([3, 1])
                            with col_msg:
                                st.success(f"**{title}** (`{bid}`): {msg}")
                            with col_dl:
                                if out_path and os.path.isfile(out_path):
                                    with open(out_path, "rb") as f:
                                        st.download_button(
                                            "⬇️ Tải file",
                                            data=f.read(),
                                            file_name=os.path.basename(out_path),
                                            key=f"ridi_dl_{bid}_{os.path.basename(out_path)}",
                                            use_container_width=True,
                                        )
                        else:
                            st.error(f"**{title}** (`{bid}`): {msg}")

    # --------------------------------------------------------
    # SUB-TAB 2: EPUB TO MARKDOWN
    # --------------------------------------------------------
    with tab_epub_md:
        if not HAS_EPUB_LIBS:
            st.error("Thiếu `EbookLib` hoặc `beautifulsoup4`. Hãy cài đặt trước khi dùng tính năng này.")
        else:
            out_dir = st.session_state.get("ridi_out_dir", DEFAULT_OUTPUT_DIR)
            epub_files = []
            if os.path.exists(out_dir):
                epub_files = sorted(
                    f for f in os.listdir(out_dir)
                    if f.lower().endswith(".epub")
                )

            src_mode = st.radio(
                "Chọn nguồn EPUB:",
                ["📂 Từ thư mục Output đã giải mã", "📤 Upload file EPUB"],
                horizontal=True,
                key="ridi_epub_src_mode",
            )

            epub_data: Optional[str | bytes] = None
            epub_name = "book"
            if src_mode.startswith("📂"):
                if epub_files:
                    chosen_epub = st.selectbox("Chọn file EPUB:", epub_files, key="ridi_epub_sel")
                    epub_data = os.path.join(out_dir, chosen_epub)
                    epub_name = os.path.splitext(chosen_epub)[0]
                else:
                    st.info(f"Chưa có file `.epub` nào trong `{out_dir}`.")
            else:
                up = st.file_uploader("Upload file EPUB sạch DRM:", type=["epub"], key="ridi_epub_upload")
                if up is not None:
                    epub_data = up.getvalue()
                    epub_name = os.path.splitext(up.name)[0]

            if epub_data and st.button("📖 Đọc & Tách Chương EPUB", type="primary", key="ridi_btn_parse_epub"):
                with st.spinner("Đang bóc tách các chương từ EPUB..."):
                    try:
                        chapters = extract_epub_chapters(epub_data)
                        st.session_state["ridi_parsed_chapters"] = chapters
                        st.session_state["ridi_parsed_epub_name"] = epub_name
                    except Exception as e:
                        st.error(f"Lỗi đọc EPUB: {e}")

            parsed_chapters = st.session_state.get("ridi_parsed_chapters", [])
            if parsed_chapters:
                st.success(f"Đã bóc tách **{len(parsed_chapters)} chương** có nội dung từ `{st.session_state.get('ridi_parsed_epub_name', '')}`.")

                preview_titles = [f"{c['index']:03d} - {c['title']}" for c in parsed_chapters]
                sel_preview = st.selectbox("👁️ Xem trước chương:", preview_titles, key="ridi_preview_ch")
                sel_idx = preview_titles.index(sel_preview)
                st.text_area(
                    "Nội dung Markdown:",
                    value=parsed_chapters[sel_idx]["content"],
                    height=260,
                    key="ridi_preview_md_area",
                )

                ex1, ex2 = st.columns(2)
                with ex1:
                    zip_buf = io.BytesIO()
                    with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
                        for c in parsed_chapters:
                            zf.writestr(f"{c['index']:03d}.md", c["content"].encode("utf-8"))
                    st.download_button(
                        "⬇️ Tải toàn bộ Markdown (.zip)",
                        data=zip_buf.getvalue(),
                        file_name=f"{st.session_state.get('ridi_parsed_epub_name', 'epub')}_md.zip",
                        mime="application/zip",
                        use_container_width=True,
                    )

                with ex2:
                    target_slug = st.text_input(
                        "Slug project trong `novel_projects/` (nếu muốn nạp raw):",
                        value="",
                        placeholder="vd: ten-truyen-cua-ban",
                        key="ridi_target_novel_slug",
                    ).strip()
                    if st.button("📥 Lưu vào `novel_projects/<slug>/chapters/`", disabled=(not target_slug), use_container_width=True, key="ridi_btn_save_novel"):
                        ch_root = os.path.join(WORKSPACE_ROOT, "novel_projects", target_slug, "chapters")
                        os.makedirs(ch_root, exist_ok=True)
                        for c in parsed_chapters:
                            ch_dir = os.path.join(ch_root, f"ch_{c['index']:03d}")
                            os.makedirs(ch_dir, exist_ok=True)
                            with open(os.path.join(ch_dir, "source.md"), "w", encoding="utf-8") as f:
                                f.write(c["content"])
                        st.success(f"✅ Đã lưu {len(parsed_chapters)} chương vào `novel_projects/{target_slug}/chapters/`!")

    # --------------------------------------------------------
    # SUB-TAB 3: LOG & KEY VIEWER
    # --------------------------------------------------------
    with tab_logs:
        st.subheader("🪵 Dữ liệu trích xuất từ `~/ridi_debug.log`")
        debug_keys, log_tail = parse_ridi_debug_log()
        if debug_keys:
            st.success(f"Tìm thấy **{len(debug_keys)} Book Key** trong `~/ridi_debug.log`:")
            st.dataframe(
                [{"Book ID": k, "Book Key": v} for k, v in debug_keys.items()],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("Chưa có dữ liệu trong `~/ridi_debug.log` (hoặc file chưa tồn tại).")

        if log_tail:
            with st.expander("Xem 80 dòng cuối của ridi_debug.log", expanded=False):
                st.code(log_tail, language="text")

        st.divider()
        st.subheader("🔍 Quét nhanh App Logs của Ridibooks")
        ridi_path_log = st.session_state.get("ridi_app_path", DEFAULT_RIDIBOOKS_PATH)
        app_findings = scan_app_logs_for_keys(ridi_path_log)
        if app_findings:
            st.dataframe(app_findings, use_container_width=True, hide_index=True)
        else:
            st.info(f"Không tìm thấy `deviceId` hay `RIDI SECRET KEY` trong `{ridi_path_log}\\Logs`.")
