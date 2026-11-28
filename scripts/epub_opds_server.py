"""
EPUB HTTP & OPDS 1.2 Catalog Server for E-Readers (KOReader, Boox, Kobo, Kindle).
Serves `output/epub` over LAN with:
- `/opds` (Atom XML OPDS 1.2 acquisition feed + OpenSearch `/opds/opensearch.xml`)
- `/` (High-contrast E-Ink friendly HTML library page)
- `/cover/<filename>` (Extracted cover image from EPUB)
- `/<filename>.epub` (Direct EPUB download with UTF-8 Content-Disposition)
"""

import os
import sys
import html
import time
import zipfile
import threading
import http.server
import socketserver
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple


# Thread-safe metadata cache: filename -> (mtime, size, meta_dict)
_META_CACHE: Dict[str, Tuple[float, int, Dict]] = {}
_META_LOCK = threading.Lock()


def _format_size(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def _prettify_filename(filename: str) -> str:
    base = filename[:-5] if filename.lower().endswith(".epub") else filename
    return base.replace("-", " ").replace("_", " ").strip().title()


def _find_opf_path(zf: zipfile.ZipFile) -> Optional[str]:
    try:
        container_bytes = zf.read("META-INF/container.xml")
        root = ET.fromstring(container_bytes)
        for elem in root.iter():
            if elem.tag.endswith("rootfile"):
                full_path = elem.attrib.get("full-path")
                if full_path:
                    return full_path
    except Exception:
        pass
    for name in zf.namelist():
        if name.lower().endswith(".opf"):
            return name
    return None


def _extract_epub_metadata(filepath: str, filename: str) -> Dict:
    """Extract title, author, description, and internal cover path from an EPUB file."""
    st = os.stat(filepath)
    mtime = st.st_mtime
    size = st.st_size

    with _META_LOCK:
        cached = _META_CACHE.get(filename)
        if cached and cached[0] == mtime and cached[1] == size:
            return cached[2]

    meta = {
        "filename": filename,
        "title": _prettify_filename(filename),
        "author": "Trans-Tool",
        "description": "",
        "cover_zip_path": None,
        "cover_mime": "image/jpeg",
        "mtime": mtime,
        "size": size,
    }

    try:
        with zipfile.ZipFile(filepath, "r") as zf:
            opf_path = _find_opf_path(zf)
            if opf_path:
                opf_dir = os.path.dirname(opf_path)
                opf_root = ET.fromstring(zf.read(opf_path))

                cover_id = None
                manifest_items: Dict[str, Tuple[str, str, str]] = {}

                for elem in opf_root.iter():
                    tag = elem.tag.split("}")[-1].lower()
                    text = (elem.text or "").strip()
                    if tag == "title" and text:
                        meta["title"] = text
                    elif tag == "creator" and text and meta["author"] == "Trans-Tool":
                        meta["author"] = text
                    elif tag == "description" and text and not meta["description"]:
                        meta["description"] = text
                    elif tag == "meta" and elem.attrib.get("name") == "cover":
                        cover_id = elem.attrib.get("content")
                    elif tag == "item":
                        item_id = elem.attrib.get("id", "")
                        href = elem.attrib.get("href", "")
                        mtype = elem.attrib.get("media-type", "")
                        props = elem.attrib.get("properties", "")
                        if item_id or href:
                            manifest_items[item_id] = (href, mtype, props)

                chosen_href = None
                chosen_mime = "image/jpeg"

                # 1. EPUB 3 properties="cover-image"
                for href, mtype, props in manifest_items.values():
                    if "cover-image" in props.split() and mtype.startswith("image/"):
                        chosen_href = href
                        chosen_mime = mtype
                        break

                # 2. EPUB 2 <meta name="cover" content="...">
                if not chosen_href and cover_id and cover_id in manifest_items:
                    href, mtype, _ = manifest_items[cover_id]
                    if mtype.startswith("image/"):
                        chosen_href = href
                        chosen_mime = mtype

                # 3. Fallback: manifest item with "cover" in id or href
                if not chosen_href:
                    for item_id, (href, mtype, _) in manifest_items.items():
                        if mtype.startswith("image/") and (
                            "cover" in item_id.lower() or "cover" in href.lower()
                        ):
                            chosen_href = href
                            chosen_mime = mtype
                            break

                if chosen_href:
                    decoded_href = urllib.parse.unquote(chosen_href)
                    zip_path = (
                        f"{opf_dir}/{decoded_href}" if opf_dir else decoded_href
                    ).lstrip("/")
                    if zip_path in zf.namelist():
                        meta["cover_zip_path"] = zip_path
                        meta["cover_mime"] = chosen_mime
    except Exception:
        pass

    with _META_LOCK:
        _META_CACHE[filename] = (mtime, size, meta)
    return meta


def list_epub_catalog(output_dir: str, query: str = "") -> List[Dict]:
    """Scan output_dir for .epub files, sorted newest first, optionally filtered by query."""
    if not os.path.exists(output_dir):
        return []
    entries = []
    q = (query or "").strip().lower()
    for fname in os.listdir(output_dir):
        if not fname.lower().endswith(".epub"):
            continue
        fpath = os.path.join(output_dir, fname)
        if not os.path.isfile(fpath):
            continue
        meta = _extract_epub_metadata(fpath, fname)
        if q:
            haystack = f"{meta['title']} {meta['author']} {fname}".lower()
            if q not in haystack:
                continue
        entries.append(meta)

    entries.sort(key=lambda x: x["mtime"], reverse=True)
    return entries


def build_opds_feed(output_dir: str, base_url: str = "", query: str = "") -> str:
    """Generate OPDS 1.2 Atom XML feed for KOReader & OPDS clients."""
    books = list_epub_catalog(output_dir, query=query)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    feed_title = (
        f"Thư viện EPUB - Tìm: {query}" if query else "Thư viện EPUB (Trans-Tool)"
    )

    lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        '<feed xmlns="http://www.w3.org/2005/Atom"',
        '      xmlns:dc="http://purl.org/dc/terms/"',
        '      xmlns:opds="http://opds-spec.org/2010/catalog">',
        f"  <id>urn:trans-tool:opds:root</id>",
        f"  <title>{html.escape(feed_title)}</title>",
        f"  <updated>{now_iso}</updated>",
        f"  <author><name>Trans-Tool</name></author>",
        f'  <link rel="self" href="{html.escape(base_url)}/opds" type="application/atom+xml;profile=opds-catalog;kind=acquisition"/>',
        f'  <link rel="start" href="{html.escape(base_url)}/opds" type="application/atom+xml;profile=opds-catalog;kind=acquisition"/>',
        f'  <link rel="search" href="{html.escape(base_url)}/opds/opensearch.xml" type="application/opensearchdescription+xml"/>',
    ]

    for book in books:
        enc_name = urllib.parse.quote(book["filename"])
        dl_href = f"{base_url}/{enc_name}"
        updated_iso = datetime.fromtimestamp(book["mtime"], tz=timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        )
        updated_vn = datetime.fromtimestamp(book["mtime"]).strftime("%d/%m/%Y %H:%M")
        summary_parts = [f"Dung lượng: {_format_size(book['size'])}", f"Cập nhật: {updated_vn}"]
        if book["description"]:
            desc_short = book["description"][:280].replace("\n", " ").strip()
            summary_parts.append(desc_short)
        summary_text = " | ".join(summary_parts)

        lines.append("  <entry>")
        lines.append(f"    <id>urn:trans-tool:epub:{html.escape(enc_name)}</id>")
        lines.append(f"    <title>{html.escape(book['title'])}</title>")
        lines.append(f"    <updated>{updated_iso}</updated>")
        lines.append(f"    <author><name>{html.escape(book['author'])}</name></author>")
        lines.append(f'    <summary type="text">{html.escape(summary_text)}</summary>')
        lines.append(
            f'    <link rel="http://opds-spec.org/acquisition" '
            f'href="{html.escape(dl_href)}" '
            f'type="application/epub+zip" '
            f'length="{book["size"]}"/>'
        )
        if book["cover_zip_path"]:
            cover_href = f"{base_url}/cover/{enc_name}"
            mime = html.escape(book["cover_mime"])
            lines.append(
                f'    <link rel="http://opds-spec.org/image" href="{html.escape(cover_href)}" type="{mime}"/>'
            )
            lines.append(
                f'    <link rel="http://opds-spec.org/image/thumbnail" href="{html.escape(cover_href)}" type="{mime}"/>'
            )
        lines.append("  </entry>")

    lines.append("</feed>")
    return "\n".join(lines)


def build_opensearch_xml(base_url: str = "") -> str:
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<OpenSearchDescription xmlns="http://a9.com/-/spec/opensearch/1.1/">\n'
        "  <ShortName>Trans-Tool EPUB</ShortName>\n"
        "  <Description>Tìm kiếm sách EPUB trong thư viện</Description>\n"
        f'  <Url type="application/atom+xml" template="{html.escape(base_url)}/opds?q={{searchTerms}}"/>\n'
        "</OpenSearchDescription>\n"
    )


def build_eink_html(output_dir: str, host_header: str = "", query: str = "") -> str:
    """Generate a high-contrast, zero-JS HTML library page optimized for E-Ink browsers."""
    books = list_epub_catalog(output_dir, query=query)
    opds_url = f"http://{host_header}/opds" if host_header else "/opds"

    items_html = []
    for book in books:
        enc_name = urllib.parse.quote(book["filename"])
        updated_vn = datetime.fromtimestamp(book["mtime"]).strftime("%d/%m %H:%M")
        items_html.append(
            f"""
            <div class="book">
              <div class="info">
                <div class="title">{html.escape(book['title'])}</div>
                <div class="meta">{html.escape(book['author'])} &middot; {_format_size(book['size'])} &middot; {updated_vn}</div>
              </div>
              <a class="btn" href="/{enc_name}">Tải EPUB</a>
            </div>"""
        )

    if not items_html:
        items_html.append('<p class="empty">Không tìm thấy file EPUB nào.</p>')

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Thư Viện EPUB (E-Ink)</title>
  <style>
    body {{ font-family: sans-serif; background: #fff; color: #000; margin: 0; padding: 14px; line-height: 1.4; }}
    h1 {{ font-size: 20px; margin: 0 0 8px 0; border-bottom: 2px solid #000; padding-bottom: 6px; }}
    .opds-box {{ border: 1px solid #000; padding: 8px 10px; margin-bottom: 12px; font-size: 14px; }}
    .opds-box code {{ font-weight: bold; word-break: break-all; }}
    form {{ display: flex; gap: 6px; margin-bottom: 14px; }}
    input[type="text"] {{ flex: 1; font-size: 16px; padding: 8px; border: 2px solid #000; background: #fff; color: #000; }}
    button {{ font-size: 16px; padding: 8px 14px; border: 2px solid #000; background: #000; color: #fff; font-weight: bold; cursor: pointer; }}
    .book {{ display: flex; justify-content: space-between; align-items: center; gap: 10px; border-bottom: 1px solid #444; padding: 10px 0; }}
    .info {{ flex: 1; min-width: 0; }}
    .title {{ font-size: 17px; font-weight: bold; word-wrap: break-word; }}
    .meta {{ font-size: 13px; color: #222; margin-top: 2px; }}
    .btn {{ display: inline-block; padding: 9px 14px; border: 2px solid #000; background: #fff; color: #000; text-decoration: none; font-weight: bold; font-size: 15px; white-space: nowrap; }}
    .empty {{ font-size: 16px; padding: 20px 0; }}
  </style>
</head>
<body>
  <h1>Thư Viện EPUB ({len(books)} cuốn)</h1>
  <div class="opds-box">
    <b>KOReader OPDS:</b> <code>{html.escape(opds_url)}</code>
  </div>
  <form method="get" action="/">
    <input type="text" name="q" value="{html.escape(query)}" placeholder="Tìm tên truyện...">
    <button type="submit">Tìm</button>
  </form>
  {''.join(items_html)}
</body>
</html>"""


def create_epub_handler(output_dir: str):
    class EpubOPDSRequestHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=output_dir, **kwargs)

        def _send_bytes(self, status: int, content_type: str, data: bytes, extra_headers: Optional[Dict[str, str]] = None):
            self.send_response(status)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            if extra_headers:
                for k, v in extra_headers.items():
                    self.send_header(k, v)
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path
            qs = urllib.parse.parse_qs(parsed.query)
            query = qs.get("q", [""])[0]
            host_header = self.headers.get("Host", "")
            base_url = f"http://{host_header}" if host_header else ""

            if path in ("/opds", "/opds/", "/opds.xml"):
                xml_str = build_opds_feed(output_dir, base_url=base_url, query=query)
                self._send_bytes(
                    200,
                    "application/atom+xml;profile=opds-catalog;kind=acquisition;charset=utf-8",
                    xml_str.encode("utf-8"),
                )
                return

            if path == "/opds/opensearch.xml":
                xml_str = build_opensearch_xml(base_url=base_url)
                self._send_bytes(
                    200,
                    "application/opensearchdescription+xml;charset=utf-8",
                    xml_str.encode("utf-8"),
                )
                return

            if path.startswith("/cover/"):
                fname = urllib.parse.unquote(path[len("/cover/"):])
                safe_name = os.path.basename(fname)
                fpath = os.path.join(output_dir, safe_name)
                if os.path.isfile(fpath):
                    meta = _extract_epub_metadata(fpath, safe_name)
                    zip_path = meta.get("cover_zip_path")
                    if zip_path:
                        try:
                            with zipfile.ZipFile(fpath, "r") as zf:
                                img_bytes = zf.read(zip_path)
                            self._send_bytes(
                                200,
                                meta.get("cover_mime", "image/jpeg"),
                                img_bytes,
                                {"Cache-Control": "public, max-age=86400"},
                            )
                            return
                        except Exception:
                            pass
                self._send_bytes(404, "text/plain; charset=utf-8", b"Cover not found")
                return

            if path in ("/", "/index.html"):
                page = build_eink_html(output_dir, host_header=host_header, query=query)
                self._send_bytes(200, "text/html; charset=utf-8", page.encode("utf-8"))
                return

            super().do_GET()

        def end_headers(self):
            self.send_header("Access-Control-Allow-Origin", "*")
            clean_path = self.path.split("?")[0]
            if clean_path.lower().endswith(".epub"):
                self.send_header("Content-Type", "application/epub+zip")
                fname = urllib.parse.unquote(os.path.basename(clean_path))
                ascii_fname = (
                    urllib.parse.quote(fname.encode("ascii", "ignore").decode())
                    or "novel.epub"
                )
                encoded_utf8_fname = urllib.parse.quote(fname)
                self.send_header(
                    "Content-Disposition",
                    f'attachment; filename="{ascii_fname}"; filename*=UTF-8\'\'{encoded_utf8_fname}',
                )
            super().end_headers()

        def log_message(self, format, *args):
            pass

    return EpubOPDSRequestHandler


def start_epub_opds_server(output_dir: str, ports: Optional[List[int]] = None) -> int:
    """Start background HTTP + OPDS server on the first available port."""
    os.makedirs(output_dir, exist_ok=True)
    handler_cls = create_epub_handler(output_dir)
    for port in (ports or [8088, 8089, 8090, 8502]):
        try:
            socketserver.ThreadingTCPServer.allow_reuse_address = True
            server = socketserver.ThreadingTCPServer(("0.0.0.0", port), handler_cls)
            server.daemon_threads = True
            t = threading.Thread(target=server.serve_forever, daemon=True)
            t.start()
            return port
        except Exception:
            continue
    return 8088


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    epub_dir = os.path.join(base_dir, "output", "epub")
    port = start_epub_opds_server(epub_dir)
    print(f"EPUB & OPDS Server running at http://0.0.0.0:{port}/ (OPDS: /opds)")
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        sys.exit(0)
