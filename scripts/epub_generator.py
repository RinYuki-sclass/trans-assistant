"""
📚 epub_generator.py - Convert Crawled Web Novel Chapters to Standard EPUB Files
"""

import io
import uuid
import re
from typing import List, Dict, Optional, Union
from ebooklib import epub


DEFAULT_CSS = """
@namespace epub "http://www.idpf.org/2007/ops";
body {
    font-family: "Georgia", "Times New Roman", serif;
    line-height: 1.6;
    margin: 5%;
    padding: 0;
    color: #111111;
    background-color: #ffffff;
}
h1, h2, h3 {
    font-family: "Helvetica Neue", "Segoe UI", Arial, sans-serif;
    text-align: center;
    margin-top: 1.8em;
    margin-bottom: 1em;
    font-weight: bold;
    color: #2c3e50;
    line-height: 1.3;
}
h1.book-title {
    font-size: 2.2em;
    margin-top: 30%;
    margin-bottom: 0.5em;
}
p.author-name {
    text-align: center;
    font-size: 1.2em;
    font-style: italic;
    color: #555555;
    margin-bottom: 2em;
}
p {
    text-indent: 1.5em;
    margin-top: 0;
    margin-bottom: 0.6em;
    text-align: justify;
}
p.no-indent {
    text-indent: 0;
}
blockquote {
    margin: 1em 2em;
    font-style: italic;
    color: #444444;
}
hr.sigil_split {
    border: none;
    border-top: 1px solid #cccccc;
    margin: 2em auto;
    width: 50%;
}
.summary-box {
    background-color: #f8fafc;
    border-left: 4px solid #2563eb;
    padding: 1em 1.2em;
    margin: 1.2em 0 1.6em 0;
    border-radius: 6px;
}
.summary-title {
    font-size: 1.15em;
    font-weight: bold;
    color: #1e3a8a;
    margin-top: 0.5em;
    margin-bottom: 0.5em;
    text-align: left;
}
.summary-text {
    text-indent: 1.5em;
    margin-bottom: 0.6em;
    line-height: 1.6;
    color: #1f2937;
}
.summary-header {
    text-align: center;
    color: #1d4ed8;
    margin-top: 1.5em;
    margin-bottom: 0.5em;
}
nav ol {
    list-style-type: none;
    padding-left: 0;
    margin: 0.4em 0;
}
nav ol li {
    margin-bottom: 0.45em;
}
"""

def create_epub(
    title: str,
    author: str = "Unknown / Web Novel",
    chapters: Optional[List[Dict[str, Union[str, List[str]]]]] = None,
    description: str = "",
    language: str = "vi",
    cover_bytes: Optional[bytes] = None,
    cover_filename: str = "cover.jpg",
    custom_css: Optional[str] = None,
    story_summary: Optional[str] = None,
    chapter_summaries: Optional[List[Dict[str, str]]] = None,
    summary_position: str = "before_chapters",
    include_summary: bool = True
) -> bytes:
    """
    Generate an EPUB 3 ebook file in memory from a list of chapters.

    :param title: Title of the book
    :param author: Author or translator name
    :param chapters: List of chapter dicts containing:
                     {"title": "...", "paragraphs": ["p1", "p2", ...]} or {"title": "...", "full_text": "..."}
    :param description: Summary/description of the book
    :param language: Language code ('vi', 'en', etc.)
    :param cover_bytes: Raw bytes of cover image (JPEG/PNG)
    :param cover_filename: File name of cover image
    :param custom_css: Custom CSS string to replace default stylesheet
    :param story_summary: Optional overall novel story summary / recap
    :param chapter_summaries: Optional list of {"title": "...", "summary": "..."} dicts for chapter-by-chapter summaries
    :param summary_position: "before_chapters" (default) or "after_chapters" - keeps summary strictly separated from chapter text
    :param include_summary: Whether to include the separate summary section in EPUB
    :return: Raw EPUB file bytes
    """
    if chapters is None:
        chapters = []

    book = epub.EpubBook()

    # Metadata
    book_id = f"urn:uuid:{uuid.uuid4()}"
    book.set_identifier(book_id)
    book.set_title(title)
    book.set_language(language)
    book.add_author(author)

    if description:
        book.add_metadata("DC", "description", description)

    # Stylesheet
    style_content = custom_css if custom_css else DEFAULT_CSS
    nav_css = epub.EpubItem(
        uid="style_css",
        file_name="style/style.css",
        media_type="text/css",
        content=style_content.encode("utf-8")
    )
    book.add_item(nav_css)

    # Cover Page
    if cover_bytes:
        book.set_cover(cover_filename, cover_bytes)

    # Title Page
    title_html = f"""
    <!DOCTYPE html>
    <html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
    <head>
        <title>{_escape_html(title)}</title>
        <link rel="stylesheet" href="style/style.css" type="text/css"/>
    </head>
    <body>
        <div style="text-align: center; padding-top: 20%;">
            <h1 class="book-title">{_escape_html(title)}</h1>
            <p class="author-name">Tác giả / Nguồn: {_escape_html(author)}</p>
        </div>
    </body>
    </html>
    """
    title_page = epub.EpubHtml(
        title="Title Page",
        file_name="title_page.xhtml",
        lang=language
    )
    title_page.content = title_html
    title_page.add_item(nav_css)
    book.add_item(title_page)

    epub_chapters = []
    spine_items = [title_page, "nav"]

    # Description / Văn Án Page (if provided)
    if description and description.strip():
        desc_lines = [p.strip() for p in description.strip().split('\n') if p.strip()]
        desc_html_body = ["<h2>Văn Án / Giới Thiệu</h2>"]
        for dl in desc_lines:
            desc_html_body.append(f"<p>{_escape_html(dl)}</p>")

        desc_content = f"""
        <!DOCTYPE html>
        <html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
        <head>
            <title>Văn Án</title>
            <link rel="stylesheet" href="style/style.css" type="text/css"/>
        </head>
        <body>
            {''.join(desc_html_body)}
        </body>
        </html>
        """
        desc_page = epub.EpubHtml(
            title="Văn Án",
            file_name="description.xhtml",
            lang=language
        )
        desc_page.content = desc_content
        desc_page.add_item(nav_css)
        book.add_item(desc_page)
        epub_chapters.append(desc_page)
        spine_items.append(desc_page)

    # Build Separate Summary Pages (Strictly isolated from novel chapter text)
    summary_pages = []
    if include_summary:
        # 1. Overall Story Summary page
        if story_summary and story_summary.strip():
            sum_lines = [p.strip() for p in story_summary.strip().split('\n') if p.strip()]
            sum_html_parts = [
                '<h2 class="summary-header">📖 Tóm Tắt Toàn Bộ Cốt Truyện</h2>',
                '<div class="summary-box">'
            ]
            for sl in sum_lines:
                sum_html_parts.append(f'<p class="summary-text">{_escape_html(sl)}</p>')
            sum_html_parts.append('</div>')

            story_sum_content = f"""
            <!DOCTYPE html>
            <html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
            <head>
                <title>Tóm Tắt Cốt Truyện</title>
                <link rel="stylesheet" href="style/style.css" type="text/css"/>
            </head>
            <body>
                {''.join(sum_html_parts)}
            </body>
            </html>
            """
            story_sum_page = epub.EpubHtml(
                title="Tóm Tắt Cốt Truyện",
                file_name="story_summary.xhtml",
                lang=language
            )
            story_sum_page.content = story_sum_content
            story_sum_page.add_item(nav_css)
            book.add_item(story_sum_page)
            summary_pages.append(story_sum_page)

        # 2. Chapter-by-chapter summaries page
        if chapter_summaries and len(chapter_summaries) > 0:
            ch_sum_parts = [
                '<h2 class="summary-header">📝 Tóm Tắt Diễn Biến Từng Chương</h2>',
                '<p class="author-name">Bảng tóm tắt nhanh nội dung các chương truyện</p>'
            ]
            has_valid_ch_sum = False
            for c_item in chapter_summaries:
                c_title = c_item.get("title") or c_item.get("chapter_id") or "Chương"
                c_text = c_item.get("summary") or ""
                if not c_text.strip():
                    continue
                has_valid_ch_sum = True
                ch_sum_parts.append('<div class="summary-box">')
                ch_sum_parts.append(f'<h3 class="summary-title">{_escape_html(c_title)}</h3>')
                for p in c_text.strip().split('\n'):
                    if p.strip():
                        ch_sum_parts.append(f'<p class="summary-text">{_escape_html(p.strip())}</p>')
                ch_sum_parts.append('</div>')

            if has_valid_ch_sum:
                ch_sum_content = f"""
                <!DOCTYPE html>
                <html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
                <head>
                    <title>Tóm Tắt Các Chương</title>
                    <link rel="stylesheet" href="style/style.css" type="text/css"/>
                </head>
                <body>
                    {''.join(ch_sum_parts)}
                </body>
                </html>
                """
                ch_sum_page = epub.EpubHtml(
                    title="Tóm Tắt Các Chương",
                    file_name="chapter_summaries.xhtml",
                    lang=language
                )
                ch_sum_page.content = ch_sum_content
                ch_sum_page.add_item(nav_css)
                book.add_item(ch_sum_page)
                summary_pages.append(ch_sum_page)

    # If position is 'before_chapters', insert summary pages right before chapter 1
    if summary_pages and summary_position == "before_chapters":
        for sp in summary_pages:
            epub_chapters.append(sp)
            spine_items.append(sp)

    # Process Chapters (Clean, pristine novel translation text - NEVER interleaved with summary)
    for idx, ch in enumerate(chapters, start=1):
        ch_title = ch.get("title", f"Chương {idx}")
        paragraphs = ch.get("paragraphs")
        full_text = ch.get("full_text")

        if not paragraphs and full_text:
            paragraphs = [p.strip() for p in full_text.split("\n\n") if p.strip()]

        if not paragraphs:
            paragraphs = []

        # Convert paragraphs to XHTML <p> tags
        body_html_parts = []
        body_html_parts.append(f"<h2>{_escape_html(ch_title)}</h2>")

        for p in paragraphs:
            clean_p = _escape_html(p)
            body_html_parts.append(f"<p>{clean_p}</p>")

        ch_content = f"""
        <!DOCTYPE html>
        <html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
        <head>
            <title>{_escape_html(ch_title)}</title>
            <link rel="stylesheet" href="style/style.css" type="text/css"/>
        </head>
        <body>
            {''.join(body_html_parts)}
        </body>
        </html>
        """

        filename = f"chap_{idx:04d}.xhtml"
        epub_ch = epub.EpubHtml(
            title=ch_title,
            file_name=filename,
            lang=language
        )
        epub_ch.content = ch_content
        epub_ch.add_item(nav_css)
        book.add_item(epub_ch)

        epub_chapters.append(epub_ch)
        spine_items.append(epub_ch)

    # If position is 'after_chapters', insert summary pages at the end of the book
    if summary_pages and summary_position == "after_chapters":
        for sp in summary_pages:
            epub_chapters.append(sp)
            spine_items.append(sp)

    # Table of Contents
    book.toc = tuple(epub_chapters)

    # Add default NCX and Nav files
    book.add_item(epub.EpubNcx())
    nav_item = epub.EpubNav()
    nav_item.add_item(nav_css)
    book.add_item(nav_item)

    book.spine = spine_items

    # Write EPUB to bytes buffer
    out_buffer = io.BytesIO()
    epub.write_epub(out_buffer, book, {})
    out_buffer.seek(0)
    return out_buffer.getvalue()


def _escape_html(text: str) -> str:
    """Escape special HTML characters safely."""
    if not text:
        return ""
    return (
        text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&#39;")
    )


def _lookup_toc_title_vi(tp: str, ch: str) -> Optional[str]:
    """Look up a Vietnamese chapter title from project chapters_index.json or TOC.md."""
    import json
    import os

    # Expected layout: <project_dir>/chapters/<ch>/translation.md
    project_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(tp))))
    index_path = os.path.join(project_dir, "chapters_index.json")
    if os.path.exists(index_path):
        try:
            with open(index_path, "r", encoding="utf-8") as f:
                idx_data = json.load(f)
            entry = idx_data.get(ch)
            if isinstance(entry, dict):
                t_vi = (entry.get("title_vi") or "").strip()
                if t_vi:
                    return t_vi
        except Exception:
            pass

    toc_path = os.path.join(project_dir, "TOC.md")
    if os.path.exists(toc_path):
        try:
            with open(toc_path, "r", encoding="utf-8") as f:
                for line in f:
                    if f"`{ch}`" not in line:
                        continue
                    cols = [c.strip() for c in line.strip().strip("|").split("|")]
                    if len(cols) >= 3:
                        raw_title = re.sub(r'^\[([^\]]+)\]\([^)]+\)$', r'\1', cols[2]).strip()
                        if raw_title:
                            return raw_title
        except Exception:
            pass
    return None


def parse_translation_md_for_epub(
    tp: str,
    ch: str,
    meta_path: Optional[str] = None
) -> Dict[str, Union[str, List[str], int]]:
    """Parse a chapter's translation.md into an EPUB chapter dict with clean title and body."""
    import json
    import os

    with open(tp, "r", encoding="utf-8") as f:
        full_md = f.read()

    ch_title = None
    t_match = re.search(r'^---\s*\ntitle:\s*(.*?)\n---', full_md, re.MULTILINE)
    if t_match:
        ch_title = t_match.group(1).strip().strip('"\'')

    body = re.sub(r'^---[\s\S]*?---\s*', '', full_md, count=1).strip()

    # Extract leading Markdown heading (# Chương 1: ...) and strip it from body
    heading_match = re.match(r'^#+\s+(.+?)(?:\r?\n)+', body)
    if heading_match:
        if not ch_title:
            ch_title = heading_match.group(1).strip()
        body = body[heading_match.end():].strip()

    if not ch_title and meta_path and os.path.exists(meta_path):
        try:
            with open(meta_path, "r", encoding="utf-8") as mf:
                meta = json.load(mf)
            ch_title = (meta.get("title_vi") or "").strip() or None
            if not ch_title:
                ch_title = _lookup_toc_title_vi(tp, ch) or (meta.get("title") or "").strip() or None
        except Exception:
            pass

    if not ch_title:
        ch_title = _lookup_toc_title_vi(tp, ch)

    if not ch_title:
        num_match = re.match(r'^ch_0*(\d+)$', str(ch).strip(), re.IGNORECASE)
        ch_title = f"Chương {int(num_match.group(1))}" if num_match else f"Chương {ch}"

    paras = [p.strip() for p in body.split("\n\n") if p.strip()]
    return {
        "title": ch_title,
        "paragraphs": paras,
        "full_text": body,
        "word_count": len(body.split()),
    }
