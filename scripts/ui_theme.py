"""
Warm Editorial Studio — Design System & Navigation Helpers for Trans-Tool.
Preserves the Warm Paper & Deep Teal palette (#F8F6F0, #EFECE6, #2D2A26, #0D9488, #a6701e).
"""

import streamlit as st


# ============================================================
# WORKSPACE NAVIGATION CLUSTERS
# ============================================================
RIN_NAV_CLUSTERS = [
    (
        "TIỂU THUYẾT",
        [
            ("Novel Workflow", "📖 Novel Workflow", "novel_workflow"),
            ("Novel Agent", "🤖 Novel Agent", "novel_agent"),
            ("Monetize Novel", "💰 Monetize Novel", "monetize"),
            ("Đăng WordPress", "🌐 Đăng WordPress", "wordpress"),
        ],
    ),
    (
        "TRUYỆN TRANH",
        [
            ("Truyện Tranh", "🎨 Truyện Tranh", "manhwa"),
            ("PSD Diff Updater", "🧩 PSD Diff Updater", "psd_diff"),
            ("Cắt Ảnh", "✂️ Cắt Ảnh", "crop"),
            ("Reformat Script", "📋 Reformat Script", "reformat"),
        ],
    ),
    (
        "XUẤT BẢN & TIỆN ÍCH",
        [
            ("Audio Converter", "🎧 Audio Converter", "audio"),
            ("Ridi Decryptor", "🔓 Ridi Decryptor", "ridi_decrypt"),
            ("Ghép Song Ngữ", "🔀 Ghép Xen Kẽ Song Ngữ", "merger"),
            ("Xóa Raw", "🧹 Xóa Raw", "clean_raw"),
        ],
    ),
    (
        "QUẢN LÝ & HỆ THỐNG",
        [
            ("Howl Team Tracker", "🦉 Howl Team Tracker", "tracker"),
            ("Hướng Dẫn", "🏠 Hướng Dẫn Rin Tool", "guide"),
        ],
    ),
]

HOWL_NAV_CLUSTERS = [
    (
        "HOWL TEAM PORTAL",
        [
            ("Hướng Dẫn Howl", "🏠 Hướng Dẫn Howl", "guide"),
            ("Tiến Độ & Deadline", "⏰ Báo Cáo & Quản Lý Tiến Độ", "deadline"),
            ("Nộp File Drive", "📤 Nộp File Lên Drive", "drive"),
            ("Ghép Song Ngữ", "🔀 Ghép Xen Kẽ Song Ngữ", "merger"),
            ("Xóa Raw", "🧹 Xóa Raw", "clean_raw"),
        ],
    ),
]

_WES_SIDEBAR_SVGS = {
    "novel_workflow": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.85' stroke-linecap='round' stroke-linejoin='round'><path d='M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20'/><path d='M8 7h6'/><path d='M8 11h8'/></svg>",
    "novel_agent": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.85' stroke-linecap='round' stroke-linejoin='round'><path d='M12 8V4H8'/><rect width='16' height='12' x='4' y='8' rx='2'/><path d='M2 14h2'/><path d='M20 14h2'/><path d='M15 13v2'/><path d='M9 13v2'/></svg>",
    "monetize": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.85' stroke-linecap='round' stroke-linejoin='round'><circle cx='12' cy='12' r='10'/><path d='M16 8h-6a2 2 0 1 0 0 4h4a2 2 0 1 1 0 4H8'/><path d='M12 18V6'/></svg>",
    "wordpress": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.85' stroke-linecap='round' stroke-linejoin='round'><circle cx='12' cy='12' r='10'/><path d='M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20'/><path d='M2 12h20'/></svg>",
    "manhwa": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.85' stroke-linecap='round' stroke-linejoin='round'><rect width='18' height='18' x='3' y='3' rx='2' ry='2'/><circle cx='9' cy='9' r='2'/><path d='m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21'/></svg>",
    "psd_diff": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.85' stroke-linecap='round' stroke-linejoin='round'><path d='M12 3v18'/><path d='M3 7h6'/><path d='M3 12h6'/><path d='M3 17h4'/><path d='M15 7h6'/><path d='M15 12h6'/><path d='M15 17h6'/></svg>",
    "crop": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.85' stroke-linecap='round' stroke-linejoin='round'><path d='M6 2v14a2 2 0 0 0 2 2h14'/><path d='M18 22V8a2 2 0 0 0-2-2H2'/></svg>",
    "reformat": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.85' stroke-linecap='round' stroke-linejoin='round'><path d='M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z'/><path d='M14 2v4a2 2 0 0 0 2 2h4'/><path d='M10 9H8'/><path d='M16 13H8'/><path d='M16 17H8'/></svg>",
    "audio": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.85' stroke-linecap='round' stroke-linejoin='round'><polygon points='11 5 6 9 2 9 2 15 6 15 11 19 11 5'/><path d='M15.54 8.46a5 5 0 0 1 0 7.07'/><path d='M19.07 4.93a10 10 0 0 1 0 14.14'/></svg>",
    "merger": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.85' stroke-linecap='round' stroke-linejoin='round'><rect width='7' height='7' x='3' y='3' rx='1'/><rect width='7' height='7' x='14' y='3' rx='1'/><rect width='7' height='7' x='14' y='14' rx='1'/><rect width='7' height='7' x='3' y='14' rx='1'/></svg>",
    "clean_raw": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.85' stroke-linecap='round' stroke-linejoin='round'><path d='M3 6h18'/><path d='M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6'/><path d='M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2'/><line x1='10' x2='10' y1='11' y2='17'/><line x1='14' x2='14' y1='11' y2='17'/></svg>",
    "tracker": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.85' stroke-linecap='round' stroke-linejoin='round'><path d='M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2'/><circle cx='9' cy='7' r='4'/><path d='M22 21v-2a4 4 0 0 0-3-3.87'/><path d='M16 3.13a4 4 0 0 1 0 7.75'/></svg>",
    "guide": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.85' stroke-linecap='round' stroke-linejoin='round'><circle cx='12' cy='12' r='10'/><path d='M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3'/><path d='M12 17h.01'/></svg>",
    "deadline": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.85' stroke-linecap='round' stroke-linejoin='round'><circle cx='12' cy='12' r='10'/><polyline points='12 6 12 12 16 14'/></svg>",
    "drive": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.85' stroke-linecap='round' stroke-linejoin='round'><path d='M4 14.899A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.5 8.242'/><path d='M12 12v9'/><path d='m16 16-4-4-4 4'/></svg>",
    "ridi_decrypt": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.85' stroke-linecap='round' stroke-linejoin='round'><rect width='18' height='11' x='3' y='11' rx='2' ry='2'/><path d='M7 11V7a5 5 0 0 1 9.9-1'/></svg>",
}


def _wes_sidebar_icon_css() -> str:
    """Generate CSS ::before mask rules for monochrome outline sidebar icons."""
    from urllib.parse import quote
    rules = [
        """
        section[data-testid="stSidebar"] [class*="st-key-wes_nav_"] button {
            gap: 0.58rem !important;
        }
        section[data-testid="stSidebar"] [class*="st-key-wes_nav_"] button::before {
            content: "";
            display: inline-block;
            width: 17px;
            height: 17px;
            flex-shrink: 0;
            background-color: var(--wes-muted);
            -webkit-mask-repeat: no-repeat;
            mask-repeat: no-repeat;
            -webkit-mask-position: center;
            mask-position: center;
            -webkit-mask-size: contain;
            mask-size: contain;
            transition: background-color 0.15s ease;
        }
        section[data-testid="stSidebar"] [class*="st-key-wes_nav_"] button:hover::before {
            background-color: var(--wes-ink);
        }
        section[data-testid="stSidebar"] [class*="st-key-wes_nav_active_"] button::before {
            background-color: var(--wes-teal-hover) !important;
        }
        """
    ]
    for icon_id, svg in _WES_SIDEBAR_SVGS.items():
        uri = f"url(\"data:image/svg+xml,{quote(svg)}\")"
        rules.append(
            f'section[data-testid="stSidebar"] [class*="st-key-wes_nav_"][class*="_{icon_id}"] button::before '
            f'{{ -webkit-mask-image: {uri}; mask-image: {uri}; }}'
        )
    return "\n".join(rules)


def get_cluster_for_item(item_name: str, is_rin_mode: bool) -> str:
    clusters = RIN_NAV_CLUSTERS if is_rin_mode else HOWL_NAV_CLUSTERS
    for cluster_title, items in clusters:
        for _, target, _ in items:
            if target == item_name:
                return cluster_title
    return "Workspace"


def inject_editorial_theme():
    """Inject Warm Editorial Studio CSS on top of Streamlit's Warm Paper theme."""
    st.markdown(
        """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&family=Merriweather:ital,wght@0,400;0,700;1,400&display=swap');

    :root {
        --wes-bg: #F8F6F0;
        --wes-surface: #EFECE6;
        --wes-card: #FCFBF7;
        --wes-ink: #2D2A26;
        --wes-muted: #6E675F;
        --wes-teal: #0D9488;
        --wes-teal-hover: #0F766E;
        --wes-teal-soft: rgba(13, 148, 136, 0.10);
        --wes-amber: #A6701E;
        --wes-amber-soft: rgba(166, 112, 30, 0.12);
        --wes-border: rgba(45, 42, 38, 0.10);
        --wes-shadow: 0 1px 3px rgba(45, 42, 38, 0.05), 0 4px 14px rgba(45, 42, 38, 0.03);
    }

    /* Chặn triệt để popup Clear Cache */
    [data-testid="stClearCacheDialog"],
    div[role="dialog"]:has([data-testid="stClearCacheDialog"]) {
        display: none !important;
        visibility: hidden !important;
        pointer-events: none !important;
    }

    .stApp {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: var(--wes-ink);
        background-color: var(--wes-bg);
    }

    /* Main container spacing */
    .main .block-container {
        padding-top: 1.25rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1440px;
        overflow: visible !important;
    }

    /* Sidebar Rail */
    section[data-testid="stSidebar"] {
        background-color: var(--wes-surface) !important;
        border-right: 1px solid var(--wes-border) !important;
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 1rem !important;
    }
    .wes-brand {
        display: flex;
        align-items: center;
        gap: 0.55rem;
        padding: 0.25rem 0.25rem 0.75rem 0.25rem;
        border-bottom: 1px solid var(--wes-border);
        margin-bottom: 0.75rem;
    }
    .wes-brand-title {
        font-family: 'Merriweather', Georgia, serif;
        font-weight: 700;
        font-size: 1.08rem;
        color: var(--wes-ink);
        letter-spacing: -0.01em;
    }
    .wes-brand-sub {
        font-size: 0.72rem;
        color: var(--wes-muted);
        display: block;
        margin-top: 1px;
    }
    .wes-nav-group-label {
        font-size: 0.68rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--wes-muted);
        margin: 0.85rem 0 0.3rem 0;
        padding-left: calc(0.65rem + 3px);
    }

    /* Sidebar nav buttons */
    section[data-testid="stSidebar"] [class*="st-key-wes_nav_"] button {
        display: flex !important;
        justify-content: flex-start !important;
        align-items: center !important;
        text-align: left !important;
        width: 100% !important;
        background: transparent !important;
        border: none !important;
        border-left: 3px solid transparent !important;
        color: var(--wes-ink) !important;
        font-weight: 500 !important;
        font-size: 0.87rem !important;
        padding: 0.42rem 0.65rem !important;
        border-radius: 8px !important;
        box-shadow: none !important;
        transition: background-color 0.15s ease, color 0.15s ease !important;
    }
    section[data-testid="stSidebar"] [class*="st-key-wes_nav_"] button > div,
    section[data-testid="stSidebar"] [class*="st-key-wes_nav_"] button p {
        width: 100% !important;
        text-align: left !important;
        justify-content: flex-start !important;
        margin: 0 !important;
    }
    section[data-testid="stSidebar"] [class*="st-key-wes_nav_"] button:hover {
        background: rgba(45, 42, 38, 0.05) !important;
    }
    section[data-testid="stSidebar"] [class*="st-key-wes_nav_active_"] button,
    section[data-testid="stSidebar"] [class*="st-key-wes_nav_active_"] button:hover {
        background: var(--wes-teal-soft) !important;
        color: var(--wes-teal-hover) !important;
        font-weight: 600 !important;
        border-left: 3px solid var(--wes-teal) !important;
    }

    /* Slim Editorial Top Bar */
    .wes-topbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 0.75rem;
        background: var(--wes-card);
        border: 1px solid var(--wes-border);
        border-radius: 12px;
        padding: 0.65rem 1.1rem;
        margin-bottom: 1.1rem;
        box-shadow: var(--wes-shadow);
    }
    .wes-breadcrumb {
        display: flex;
        align-items: center;
        gap: 0.45rem;
        font-size: 0.88rem;
        color: var(--wes-muted);
    }
    .wes-breadcrumb strong {
        color: var(--wes-ink);
        font-weight: 600;
        font-size: 0.96rem;
    }
    .wes-topbar-meta {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        flex-wrap: wrap;
    }
    .wes-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.22rem 0.65rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .wes-pill-teal {
        background: var(--wes-teal-soft);
        color: var(--wes-teal-hover);
    }
    .wes-pill-amber {
        background: var(--wes-amber-soft);
        color: var(--wes-amber);
    }
    .wes-pill-neutral {
        background: var(--wes-surface);
        color: var(--wes-muted);
    }

    /* Legacy .app-header compatibility (compact editorial style) */
    .app-header {
        background: linear-gradient(135deg, #0D9488 0%, #0B7A70 100%);
        padding: 1.1rem 1.5rem;
        border-radius: 12px;
        margin-bottom: 1.1rem;
        color: #ffffff;
    }
    .app-header h1 { margin: 0; font-size: 1.45rem; font-weight: 700; }
    .app-header p { margin: 0.25rem 0 0; opacity: 0.9; font-size: 0.9rem; }

    /* Unified Button Hierarchy */
    .stButton > button,
    [data-testid="stDownloadButton"] > button,
    [data-testid="stLinkButton"] > a,
    [data-testid="stPopover"] > button {
        border-radius: 8px !important;
        font-weight: 500 !important;
        font-size: 0.82rem !important;
        white-space: nowrap !important;
        transition: all 0.15s ease !important;
    }
    .stButton > button[kind="primary"] {
        background-color: var(--wes-teal) !important;
        border-color: var(--wes-teal) !important;
        color: #ffffff !important;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: var(--wes-teal-hover) !important;
        border-color: var(--wes-teal-hover) !important;
    }
    .stButton > button[kind="secondary"],
    [data-testid="stDownloadButton"] > button,
    [data-testid="stLinkButton"] > a,
    [data-testid="stPopover"] > button {
        background-color: var(--wes-card) !important;
        border: 1px solid rgba(45, 42, 38, 0.15) !important;
        color: var(--wes-ink) !important;
    }
    .stButton > button[kind="secondary"]:hover,
    [data-testid="stDownloadButton"] > button:hover,
    [data-testid="stLinkButton"] > a:hover,
    [data-testid="stPopover"] > button:hover {
        background-color: var(--wes-surface) !important;
        border-color: var(--wes-teal) !important;
        color: var(--wes-teal-hover) !important;
    }

    /* Elevated Cards & Containers */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: var(--wes-card);
        border: 1px solid var(--wes-border) !important;
        border-radius: 12px !important;
        box-shadow: var(--wes-shadow);
    }

    /* Diff & Code */
    .diff-container {
        font-family: 'JetBrains Mono', 'Consolas', monospace;
        font-size: 13px;
        line-height: 1.6;
        border-radius: 10px;
        overflow: hidden;
        border: 1px solid var(--wes-border);
        max-height: 600px;
        overflow-y: auto;
        background: var(--wes-card);
    }
    .diff-add { background: rgba(46,125,50,0.08); color: #2e7d32; padding: 3px 12px; border-left: 3px solid #2e7d32; }
    .diff-del { background: rgba(198,40,40,0.08); color: #c62828; padding: 3px 12px; border-left: 3px solid #c62828; }
    .diff-info { background: var(--wes-teal-soft); color: var(--wes-teal); padding: 3px 12px; font-weight: 600; }
    .diff-ctx { color: #5c564d; padding: 3px 12px; }

    .glossary-box {
        background: var(--wes-surface);
        border: 1px solid var(--wes-border);
        border-radius: 10px;
        padding: 1rem;
        max-height: 500px;
        overflow-y: auto;
    }

    /* Side-by-side Novel Reading & Comparison */
    .sbs-wrap {
        max-height: 680px;
        overflow-y: auto;
        border-radius: 12px;
        border: 1px solid var(--wes-border);
        background: var(--wes-card);
        box-shadow: var(--wes-shadow);
    }
    .sbs-table {
        width: 100%;
        border-collapse: collapse;
        font-family: 'Merriweather', Georgia, serif;
        font-size: 14.5px;
        line-height: 1.85;
    }
    .sbs-table th {
        background: var(--wes-teal);
        color: #ffffff;
        font-family: 'Inter', sans-serif;
        font-size: 0.84rem;
        padding: 10px 14px;
        text-align: left;
        position: sticky;
        top: 0;
        z-index: 1;
    }
    .sbs-table td {
        padding: 10px 16px;
        border-bottom: 1px solid var(--wes-border);
        vertical-align: top;
        word-wrap: break-word;
    }
    .sbs-table tr:hover td { background: rgba(13, 148, 136, 0.06); }
    .sbs-num {
        font-family: 'JetBrains Mono', monospace;
        color: #8c8273;
        font-size: 12px;
        text-align: center;
        min-width: 36px;
        user-select: none;
    }
    .sbs-src { color: #5c564d; max-width: 45%; }
    .sbs-vi { color: var(--wes-ink); max-width: 45%; }
    .sbs-empty { color: #8c8273; font-style: italic; }
    .term-hl {
        background-color: var(--wes-amber-soft);
        color: var(--wes-amber);
        border-bottom: 1px dashed var(--wes-amber);
        border-radius: 2px;
        padding: 0 2px;
        cursor: help;
        transition: background-color 0.2s;
    }

    /* Sticky Manhwa Logic */
    [data-testid="stMainBlockContainer"],
    [data-testid="stHorizontalBlock"],
    [data-testid="stColumn"],
    [data-testid="stVerticalBlock"],
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stElementContainer"],
    [data-testid="stLayoutWrapper"],
    [data-baseweb="tabs"],
    [data-baseweb="tab-panel"] {
        overflow: visible !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.sticky-anchor) {
        align-items: stretch !important;
        overflow: visible !important;
    }
    div[data-testid="stColumn"]:has(.sticky-anchor) {
        height: auto !important;
        align-self: stretch !important;
        overflow: visible !important;
    }
    div[data-testid="stColumn"]:has(.sticky-anchor) > div:not([data-testid="stVerticalBlock"]) {
        height: auto !important;
        overflow: visible !important;
    }
    div[data-testid="stColumn"]:has(.sticky-anchor) > [data-testid="stVerticalBlock"],
    div[data-testid="stColumn"]:has(.sticky-anchor) > div > [data-testid="stVerticalBlock"],
    div[data-testid="stColumn"]:has(.sticky-anchor) > [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] {
        position: -webkit-sticky !important;
        position: sticky !important;
        top: 72px !important;
        z-index: 999;
        background: var(--wes-card);
        padding: 16px;
        border-radius: 12px;
        box-shadow: var(--wes-shadow);
        border: 1px solid var(--wes-border);
        height: auto !important;
        max-height: calc(100vh - 92px) !important;
        overflow-y: auto !important;
        width: 100% !important;
    }
    div[role="dialog"] [data-testid="stVerticalBlock"] {
        overflow-y: auto !important;
    }

    /* Disable Streamlit Stale Dimming */
    [data-testid="stApp"] [data-stale="true"],
    [data-stale="true"],
    iframe {
        opacity: 1 !important;
        filter: none !important;
        transition: none !important;
    }

    /* QC Diff Review cards */
    .qcd-card {
        border: 1px solid var(--wes-border);
        border-radius: 12px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.8rem;
        background: var(--wes-card);
        box-shadow: var(--wes-shadow);
        transition: border-color 0.2s;
    }
    .qcd-card:hover { border-color: var(--wes-teal); }
    .qcd-card-approved { border-color: #2e7d32; background: rgba(46,125,50,0.04); }
    .qcd-card-discarded { border-color: #c62828; background: rgba(198,40,40,0.04); opacity: 0.6; }
    .qcd-card-edited { border-color: #a6701e; background: rgba(166,112,30,0.04); }
    .qcd-card-manual { border-color: #d08400; background: rgba(208,132,0,0.06); }
    .qcd-diff-del { background: rgba(198,40,40,0.12); color: #c62828; text-decoration: line-through; padding: 1px 3px; border-radius: 3px; }
    .qcd-diff-add { background: rgba(46,125,50,0.12); color: #2e7d32; padding: 1px 3px; border-radius: 3px; font-weight: 500; }
    .qcd-badge {
        display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 11px;
        font-weight: 600; letter-spacing: 0.3px;
    }
    .qcd-badge-name { background: rgba(30,136,229,0.15); color: #1e88e5; }
    .qcd-badge-glossary { background: rgba(92,86,77,0.15); color: #5c564d; }
    .qcd-badge-honorific { background: rgba(166,112,30,0.15); color: #a6701e; }
    .qcd-badge-pronoun { background: rgba(138,59,168,0.15); color: #8a3ba8; }
    .qcd-badge-typo { background: rgba(198,40,40,0.15); color: #c62828; }
    .qcd-badge-grammar { background: rgba(46,125,50,0.15); color: #2e7d32; }
    .qcd-badge-spacing { background: rgba(140,130,115,0.15); color: #8c8273; }
    .qcd-badge-punctuation { background: rgba(216,67,21,0.15); color: #d84315; }
    .qcd-badge-consistency { background: rgba(13,148,136,0.15); color: #0D9488; }
    .qcd-badge-needs_manual_review { background: rgba(208,132,0,0.2); color: #d08400; }

    /* KPI Strip & Magazine Bookshelf Cards */
    .wes-kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
        gap: 0.9rem;
        margin-bottom: 1.25rem;
    }
    .wes-kpi-card {
        background: var(--wes-card);
        border: 1px solid var(--wes-border);
        border-radius: 12px;
        padding: 0.95rem 1.15rem;
        box-shadow: var(--wes-shadow);
    }
    .wes-kpi-label {
        font-size: 0.8rem;
        font-weight: 500;
        color: var(--wes-muted);
        margin-bottom: 0.35rem;
        display: flex;
        align-items: center;
        gap: 0.4rem;
    }
    .wes-kpi-val {
        font-size: 1.65rem;
        font-weight: 700;
        color: var(--wes-ink);
        line-height: 1.15;
        margin-bottom: 0.45rem;
    }
    .wes-pill-green {
        background: rgba(46, 125, 50, 0.11);
        color: #2e7d32;
    }

    /* Editorial Page Header & Section Cards */
    .wes-page-header {
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 0.85rem;
        background: var(--wes-card);
        border: 1px solid var(--wes-border);
        border-radius: 14px;
        padding: 1.15rem 1.35rem;
        margin-bottom: 1.1rem;
        box-shadow: var(--wes-shadow);
    }
    .wes-page-title {
        font-family: 'Merriweather', Georgia, serif;
        font-size: 1.35rem;
        font-weight: 700;
        color: var(--wes-ink);
        margin: 0;
        line-height: 1.3;
    }
    .wes-page-sub {
        font-size: 0.87rem;
        color: var(--wes-muted);
        margin: 0.3rem 0 0 0;
        line-height: 1.5;
    }
    .wes-page-header-right {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        flex-wrap: wrap;
    }
    .wes-section-head {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin: 0.35rem 0 0.75rem 0;
    }
    .wes-section-title {
        font-family: 'Merriweather', Georgia, serif;
        font-size: 1.15rem;
        font-weight: 700;
        color: var(--wes-ink);
        margin: 0;
    }
    .wes-section-sub {
        font-size: 0.82rem;
        color: var(--wes-muted);
    }
    .wes-guide-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 0.9rem;
        margin-bottom: 1rem;
    }
    .wes-editorial-card {
        background: var(--wes-card);
        border: 1px solid var(--wes-border);
        border-radius: 12px;
        padding: 1rem 1.15rem;
        box-shadow: var(--wes-shadow);
    }
    .wes-editorial-card h4 {
        font-family: 'Merriweather', Georgia, serif;
        font-size: 0.98rem;
        font-weight: 700;
        color: var(--wes-ink);
        margin: 0 0 0.55rem 0;
        display: flex;
        align-items: center;
        gap: 0.45rem;
    }
    .wes-editorial-card ul {
        margin: 0;
        padding-left: 1.15rem;
        color: var(--wes-muted);
        font-size: 0.85rem;
        line-height: 1.65;
    }
    .wes-editorial-card li strong {
        color: var(--wes-ink);
    }
    .wes-sidebar-footer {
        display: flex;
        align-items: center;
        gap: 0.55rem;
        padding: 0.65rem 0.4rem 0.2rem 0.4rem;
        margin-top: 0.65rem;
        border-top: 1px solid var(--wes-border);
        font-size: 0.8rem;
        font-weight: 600;
        color: var(--wes-ink);
    }
    .wes-sidebar-avatar {
        width: 26px;
        height: 26px;
        border-radius: 999px;
        background: var(--wes-teal-soft);
        color: var(--wes-teal-hover);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 0.82rem;
        flex-shrink: 0;
    }

    /* Editorial Tabs, Expanders, Inputs & File Uploader */
    [data-baseweb="tab-list"] {
        gap: 0.35rem !important;
        border-bottom: 1px solid var(--wes-border) !important;
        padding-bottom: 0.25rem !important;
    }
    [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0 !important;
        padding: 0.45rem 0.85rem !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
        color: var(--wes-muted) !important;
        background: transparent !important;
    }
    [data-baseweb="tab"][aria-selected="true"] {
        color: var(--wes-teal-hover) !important;
        font-weight: 600 !important;
        background: var(--wes-teal-soft) !important;
    }
    [data-testid="stExpander"] {
        background: var(--wes-card) !important;
        border: 1px solid var(--wes-border) !important;
        border-radius: 12px !important;
        box-shadow: var(--wes-shadow) !important;
    }
    [data-testid="stFileUploader"] section {
        background: var(--wes-card) !important;
        border: 1.5px dashed rgba(13, 148, 136, 0.35) !important;
        border-radius: 12px !important;
    }
    [data-testid="stMetric"] {
        background: var(--wes-card);
        border: 1px solid var(--wes-border);
        border-radius: 12px;
        padding: 0.75rem 0.95rem;
        box-shadow: var(--wes-shadow);
    }
    .wes-book-card {
        background: var(--wes-card);
        border: 1px solid var(--wes-border);
        border-radius: 14px;
        padding: 0.75rem;
        margin-bottom: 0.55rem;
        box-shadow: var(--wes-shadow);
        transition: transform 0.15s ease, border-color 0.15s ease;
    }
    .wes-book-card:hover {
        border-color: rgba(13, 148, 136, 0.35);
    }
    .wes-book-cover-wrap {
        position: relative;
        width: 100%;
        aspect-ratio: 2 / 3;
        max-height: 245px;
        border-radius: 10px;
        overflow: hidden;
        background: linear-gradient(145deg, #EFECE6 0%, #E2DDD3 100%);
        border: 1px solid var(--wes-border);
        margin-bottom: 0.6rem;
    }
    .wes-book-cover-wrap img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
    }
    .wes-book-lang-badge {
        position: absolute;
        top: 8px;
        right: 8px;
        background: rgba(13, 148, 136, 0.92);
        color: #ffffff;
        padding: 2px 8px;
        border-radius: 999px;
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.03em;
        box-shadow: 0 2px 6px rgba(0,0,0,0.18);
    }
    .wes-book-lang-cn {
        background: rgba(166, 112, 30, 0.92);
    }
    .wes-book-status-badge {
        position: absolute;
        top: 8px;
        left: 8px;
        background: rgba(252, 251, 247, 0.94);
        color: var(--wes-ink);
        padding: 2px 7px;
        border-radius: 999px;
        font-size: 0.68rem;
        font-weight: 600;
        box-shadow: 0 2px 6px rgba(0,0,0,0.12);
    }
    .wes-book-prog-track {
        width: 100%;
        height: 4px;
        background: var(--wes-surface);
        border-radius: 999px;
        overflow: hidden;
        margin-bottom: 0.55rem;
    }
    .wes-book-title {
        font-family: 'Merriweather', Georgia, serif;
        font-size: 0.96rem;
        font-weight: 700;
        color: var(--wes-ink);
        line-height: 1.35;
        margin-bottom: 0.25rem;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
        min-height: 2.6em;
    }
    .wes-book-meta {
        font-size: 0.76rem;
        color: var(--wes-muted);
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 6px;
    }

    /* Desktop vs Mobile EPUB Action Bar */
    [class*="st-key-wes_desktop_"] .stButton > button,
    [class*="st-key-wes_desktop_"] [data-testid="stDownloadButton"] > button,
    [class*="st-key-wes_desktop_"] [data-testid="stLinkButton"] > a {
        white-space: nowrap !important;
        padding: 0.28rem 0.35rem !important;
        font-size: 0.76rem !important;
        min-height: 2.0rem !important;
    }
    @media (max-width: 768px) {
        .wes-kpi-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 0.6rem;
        }
        .wes-guide-grid {
            grid-template-columns: 1fr;
            gap: 0.7rem;
        }
        .wes-page-header {
            padding: 0.9rem 1rem;
        }
        .wes-page-title {
            font-size: 1.15rem;
        }
        [class*="st-key-wes_desktop_"] {
            display: none !important;
        }
        .main .block-container {
            padding-left: 0.75rem !important;
            padding-right: 0.75rem !important;
            padding-top: 0.75rem !important;
        }
        .wes-topbar {
            padding: 0.55rem 0.75rem;
        }
        div[data-testid="stColumn"]:has(.sticky-anchor) [data-testid="stVerticalBlock"] {
            position: static !important;
        }
    }
    @media (min-width: 769px) {
        [class*="st-key-wes_mobile_"] {
            display: none !important;
        }
    }

    /* Floating Jump-to-Top Button */
    #wes-jump-to-top {
        position: fixed;
        right: 24px;
        bottom: 24px;
        z-index: 99999;
        width: 42px;
        height: 42px;
        border-radius: 999px;
        border: 1px solid rgba(13, 148, 136, 0.28);
        background: rgba(252, 251, 247, 0.94);
        color: var(--wes-teal, #0D9488);
        box-shadow: 0 4px 14px rgba(45, 42, 38, 0.14), 0 1px 3px rgba(45, 42, 38, 0.08);
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
        opacity: 0;
        visibility: hidden;
        transform: translateY(10px);
        transition: opacity 0.2s ease, transform 0.2s ease, visibility 0.2s ease,
                    background-color 0.18s ease, color 0.18s ease, border-color 0.18s ease,
                    box-shadow 0.18s ease;
        padding: 0;
        outline: none;
    }
    #wes-jump-to-top.is-visible {
        opacity: 1;
        visibility: visible;
        transform: translateY(0);
    }
    #wes-jump-to-top:hover {
        background: var(--wes-teal, #0D9488);
        color: #FFFFFF;
        border-color: var(--wes-teal, #0D9488);
        box-shadow: 0 6px 18px rgba(13, 148, 136, 0.30);
        transform: translateY(-2px);
    }
    #wes-jump-to-top:active {
        transform: translateY(0) scale(0.96);
    }
    #wes-jump-to-top svg {
        width: 19px;
        height: 19px;
        stroke: currentColor;
        stroke-width: 2.2;
        fill: none;
        stroke-linecap: round;
        stroke-linejoin: round;
    }
    @media (max-width: 768px) {
        #wes-jump-to-top {
            right: 16px;
            bottom: 18px;
            width: 40px;
            height: 40px;
        }
    }
</style>
        """,
        unsafe_allow_html=True,
    )
    _inject_jump_to_top_button()


def _inject_jump_to_top_button():
    """Inject a floating bottom-right Jump-to-Top button into the parent Streamlit document."""
    import streamlit.components.v1 as components

    components.html(
        """
        <script>
        (function() {
            try {
                // Hide the zero-height iframe wrapper so it causes no layout gap.
                const frame = window.frameElement;
                if (frame) {
                    const container = frame.closest('[data-testid="stElementContainer"], .element-container');
                    if (container) {
                        container.style.display = 'none';
                    }
                }

                const win = window.parent;
                const doc = win.document;

                const getScrollTargets = () => [
                    win,
                    doc.documentElement,
                    doc.body,
                    doc.querySelector('[data-testid="stMain"]'),
                    doc.querySelector('section.main'),
                    doc.querySelector('.main'),
                    doc.querySelector('[data-testid="stAppViewContainer"]'),
                ].filter(Boolean);

                const getMaxScrollTop = () => {
                    let maxTop = 0;
                    getScrollTargets().forEach((el) => {
                        const top = el === win ? (win.scrollY || win.pageYOffset || 0) : (el.scrollTop || 0);
                        if (top > maxTop) maxTop = top;
                    });
                    return maxTop;
                };

                let btn = doc.getElementById('wes-jump-to-top');
                if (!btn) {
                    btn = doc.createElement('button');
                    btn.id = 'wes-jump-to-top';
                    btn.type = 'button';
                    btn.title = 'Lên đầu trang';
                    btn.setAttribute('aria-label', 'Lên đầu trang');
                    btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5"/><path d="m5 12 7-7 7 7"/></svg>';
                    btn.addEventListener('click', () => {
                        getScrollTargets().forEach((el) => {
                            try {
                                if (typeof el.scrollTo === 'function') {
                                    el.scrollTo({ top: 0, behavior: 'smooth' });
                                }
                            } catch (e) {}
                        });
                    });
                    doc.body.appendChild(btn);
                }

                const toggleVisibility = () => {
                    const targetBtn = doc.getElementById('wes-jump-to-top');
                    if (!targetBtn) return;
                    if (getMaxScrollTop() > 160) {
                        targetBtn.classList.add('is-visible');
                    } else {
                        targetBtn.classList.remove('is-visible');
                    }
                };

                // Use capture phase on document to catch scroll events from any Streamlit container,
                // including dynamically mounted ones.
                if (!win.__wesJumpTopCaptureBound) {
                    win.__wesJumpTopCaptureBound = true;
                    doc.addEventListener('scroll', toggleVisibility, { passive: true, capture: true });
                    win.addEventListener('resize', toggleVisibility, { passive: true });
                }

                // Also keep direct listeners as backup on known scroll targets.
                getScrollTargets().forEach((el) => {
                    if (!el.__wesJumpTopListener) {
                        el.__wesJumpTopListener = true;
                        el.addEventListener('scroll', toggleVisibility, { passive: true });
                    }
                });

                toggleVisibility();
                setTimeout(toggleVisibility, 250);
            } catch (e) {}
        })();
        </script>
        """,
        height=0,
    )


def render_sidebar_navigation(is_rin_mode: bool, valid_items: list[str]) -> str:
    """Render grouped editorial Sidebar Rail and return the active menu item."""
    clusters = RIN_NAV_CLUSTERS if is_rin_mode else HOWL_NAV_CLUSTERS
    default_item = "📖 Novel Workflow" if is_rin_mode else "🏠 Hướng Dẫn Howl"
    if default_item not in valid_items and valid_items:
        default_item = valid_items[0]

    active_item = st.session_state.get("active_nav_item", default_item)
    if active_item not in valid_items:
        active_item = default_item
        st.session_state["active_nav_item"] = active_item

    sub_brand = "Warm Editorial Studio" if is_rin_mode else "Howl Team Portal"
    st.markdown(
        f'<style>{_wes_sidebar_icon_css()}</style>'
        f'<div class="wes-brand">'
        f'<span style="display:inline-flex;align-items:center;justify-content:center;color:#0D9488;flex-shrink:0;">'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>'
        f'</span>'
        f'<div><div class="wes-brand-title">Trans-Assistant</div>'
        f'<span class="wes-brand-sub">{sub_brand}</span></div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    for cluster_title, items in clusters:
        st.markdown(f'<div class="wes-nav-group-label">{cluster_title}</div>', unsafe_allow_html=True)
        for label, target, icon_id in items:
            if target not in valid_items:
                continue
            is_active = (active_item == target)
            key_prefix = "wes_nav_active_" if is_active else "wes_nav_"
            if st.button(label, key=f"{key_prefix}{icon_id}", use_container_width=True):
                st.session_state["active_nav_item"] = target
                st.rerun()

    studio_name = "Howl Translation Studio" if is_rin_mode else "Howl Team Portal"
    studio_icon = "📖" if is_rin_mode else "🦉"
    st.markdown(
        f"""
        <div class="wes-sidebar-footer">
            <span class="wes-sidebar-avatar">{studio_icon}</span>
            <span>{studio_name}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    return st.session_state.get("active_nav_item", default_item)


def render_editorial_page_header(
    title: str,
    subtitle: str = "",
    badge: str = "",
    badge_tone: str = "teal",
    meta_text: str = "",
):
    """Render a Warm Editorial Studio page header card (no heavy gradients)."""
    tone_cls = {
        "teal": "wes-pill-teal",
        "amber": "wes-pill-amber",
        "green": "wes-pill-green",
        "neutral": "wes-pill-neutral",
    }.get(badge_tone, "wes-pill-teal")
    right_parts = []
    if badge:
        right_parts.append(f'<span class="wes-pill {tone_cls}">{badge}</span>')
    if meta_text:
        right_parts.append(f'<span class="wes-pill wes-pill-neutral">{meta_text}</span>')
    right_html = (
        f'<div class="wes-page-header-right">{"".join(right_parts)}</div>'
        if right_parts
        else ""
    )
    sub_html = f'<p class="wes-page-sub">{subtitle}</p>' if subtitle else ""
    st.markdown(
        f"""
        <div class="wes-page-header">
            <div>
                <h2 class="wes-page-title">{title}</h2>
                {sub_html}
            </div>
            {right_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_strip(items: list[dict]):
    """Render a Warm Editorial Studio KPI strip.

    Each item: {label, value, icon?, pill?, tone? ('teal'|'amber'|'green'|'neutral')}
    """
    cards = []
    for it in items:
        icon = it.get("icon", "")
        label = it.get("label", "")
        value = it.get("value", "")
        pill = it.get("pill", "")
        tone = it.get("tone", "neutral")
        tone_cls = {
            "teal": "wes-pill-teal",
            "amber": "wes-pill-amber",
            "green": "wes-pill-green",
            "neutral": "wes-pill-neutral",
        }.get(tone, "wes-pill-neutral")
        icon_html = f"<span>{icon}</span>" if icon else ""
        pill_html = f'<span class="wes-pill {tone_cls}">{pill}</span>' if pill else ""
        cards.append(
            f'<div class="wes-kpi-card">'
            f'<div class="wes-kpi-label">{icon_html}<span>{label}</span></div>'
            f'<div class="wes-kpi-val">{value}</div>'
            f'{pill_html}'
            f'</div>'
        )
    st.markdown(f'<div class="wes-kpi-grid">{"".join(cards)}</div>', unsafe_allow_html=True)


def render_section_header(title: str, subtitle: str = "", right_badge: str = ""):
    """Render an editorial serif section heading."""
    sub_html = f'<span class="wes-section-sub">{subtitle}</span>' if subtitle else ""
    right_html = f'<span class="wes-pill wes-pill-teal">{right_badge}</span>' if right_badge else ""
    st.markdown(
        f"""
        <div class="wes-section-head">
            <div>
                <h3 class="wes-section-title">{title}</h3>
                {sub_html}
            </div>
            {right_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_slim_topbar(active_item: str, is_rin_mode: bool, right_badge: str = "Studio Ready"):
    """Render a compact editorial top bar with breadcrumb and status pill."""
    cluster = get_cluster_for_item(active_item, is_rin_mode)
    mode_label = "Rin Workspace" if is_rin_mode else "Howl Portal"
    st.markdown(
        f"""
        <div class="wes-topbar">
            <div class="wes-breadcrumb">
                <span>{cluster}</span>
                <span>/</span>
                <strong>{active_item}</strong>
            </div>
            <div class="wes-topbar-meta">
                <span class="wes-pill wes-pill-teal">● {right_badge}</span>
                <span class="wes-pill wes-pill-neutral">{mode_label}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
