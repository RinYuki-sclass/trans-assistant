"""
Haitang (海棠耽美 · 完本) BL Series Tracker Server
- Cào toàn bộ danh sách truyện Đam Mỹ Hải Đường Đã Hoàn từ https://www.haitangsoshu.org/category/finish/5/
- Hỗ trợ tìm kiếm & nhập thêm truyện trực tiếp từ haitangsoshu.org theo từ khóa (VD: 主攻, ABO, 吐泡泡...)
- Hỗ trợ lọc Local tức thì:
  + Ẩn truyện BG lạc mục (tự động nhận diện truyện ngôn tình bị web xếp nhầm vào mục Đam Mỹ)
  + Chỉ hiện Chủ Công (主攻)
  + Chỉ hiện Cao H / R-18 (高H / 肉文 / 双性 / NP)
  + Chỉ hiện Xuyên Thư (穿书)
  + Ẩn Khoái Xuyên (快穿)
  + Lọc theo Tag thể loại (ABO, 双性, NP, 1V1, 强制爱, 生子, 虫族, 年下, 骨科...)
- Tự động chuẩn hóa chữ pinyin né kiểm duyệt (rou/ai/xing/qing/shen...) trước khi dịch Hán-Việt & Tiếng Việt / Tiếng Anh.
"""
import os
import sys
import re
import json
import time
import sqlite3
import threading
import asyncio
import subprocess
from typing import Dict, List, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bs4 import BeautifulSoup
from curl_cffi import requests as cf_requests
from starlette.applications import Starlette
from starlette.responses import JSONResponse, FileResponse
from starlette.routing import Route, Mount
from starlette.staticfiles import StaticFiles
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware
import uvicorn

from jjwxc_hanviet import (
    to_hanviet,
    to_smart_title_vi,
    translate_tag,
    detect_is_quick_trans,
)
from free_translator import translate_free_google

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
STATIC_DIR = os.path.join(BASE_DIR, "static", "haitang_tracker")
DB_PATH = os.path.join(DATA_DIR, "haitang_tracker.db")
USER_DATA_JSON_PATH = os.path.join(DATA_DIR, "haitang_user_data.json")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(STATIC_DIR, exist_ok=True)

DEFAULT_HAITANG_URL = "http://136.243.15.95:2323/sort/4/1/"
SITE_ORIGIN = "http://136.243.15.95:2323"
SENHUANG_ORIGIN = "http://136.243.15.95:2323"
SENHUANG_DANMEI_URL = "http://136.243.15.95:2323/sort/4/1/"

db_lock = threading.Lock()

sync_state = {
    "is_syncing": False,
    "mode": "",
    "current_page": 0,
    "total_pages": 0,
    "message": "Sẵn sàng",
    "last_sync_at": 0,
    "last_new_count": 0,
    "error": None,
}

IMPERSONATE_PROFILES = ["chrome124", "chrome120", "edge101", "safari17_0", "chrome116"]
_profile_idx = 0

# Chuẩn hóa các từ pinyin né kiểm duyệt phổ biến trên haitangsoshu.org
PINYIN_FIX_PAIRS = [
    ("营养ye", "营养液"),
    ("nei容", "内容"),
    ("可ai", "可爱"),
    ("恋ai", "恋爱"),
    ("爱qing", "爱情"),
    ("亲qing", "亲情"),
    ("感qing", "感情"),
    ("事qing", "事情"),
    ("剧qing", "剧情"),
    ("心qing", "心情"),
    ("表qing", "表情"),
    ("激qing", "激情"),
    ("色qing", "色情"),
    ("动qing", "动情"),
    ("发qing", "发情"),
    ("调qing", "调情"),
    ("欲wang", "欲望"),
    ("性yu", "性欲"),
    ("情yu", "情欲"),
    ("之yu", "之欲"),
    ("双xing", "双性"),
    ("单xing", "单性"),
    ("xing别", "性别"),
    ("xing爱", "性爱"),
    ("xing格", "性格"),
    ("男xing", "男性"),
    ("女xing", "女性"),
    ("zigong", "子宫"),
    ("shen体", "身体"),
    ("shen份", "身份"),
    ("shen着", "身着"),
    ("缠shen", "缠身"),
    ("本shen", "本身"),
    ("全shen", "全身"),
    ("下shen", "下身"),
    ("起shen", "起身"),
    ("转shen", "转身"),
    ("知dao", "知道"),
    ("霸dao", "霸道"),
    ("味dao", "味道"),
    ("难dao", "难道"),
    ("傲jiao", "傲娇"),
    ("撒jiao", "撒娇"),
    ("嘴ying", "嘴硬"),
    ("心ruan", "心软"),
    ("jiaoruan", "娇软"),
    ("笨dan", "笨蛋"),
    ("彩dan", "彩蛋"),
    ("混dan", "混蛋"),
    ("ri常", "日常"),
    ("三ri", "三日"),
    ("每ri", "每日"),
    ("今ri", "今日"),
    ("慢re", "慢热"),
    ("火re", "火热"),
    ("炽re", "炽热"),
    ("zhong族", "种族"),
    ("刀子jing", "刀子精"),
    ("dingliu", "顶流"),
    ("披tou", "披头"),
    ("踏ru", "踏入"),
    ("进ru", "进入"),
    ("深ru", "深入"),
    ("插ru", "插入"),
    ("yin梦", "淫梦"),
    ("yin靡", "淫靡"),
    ("yin荡", "淫荡"),
    ("除mo", "除魔"),
    ("zuo坏事", "做坏事"),
    ("zuo爱", "做爱"),
    ("rou文", "肉文"),
    ("rou欲", "肉欲"),
    ("rou棒", "肉棒"),
    ("rou体", "肉体"),
    ("吃rou", "吃肉"),
    ("大rou", "大肉"),
    ("纯rou", "纯肉"),
    ("高rou", "高肉"),
    ("炖rou", "炖肉"),
    ("rou香", "肉香"),
    ("rou要", "肉要"),
    ("堆积chu", "堆积处"),
    ("深chu", "深处"),
    ("相chu", "相处"),
    ("一家三kou", "一家三口"),
    ("kou交", "口交"),
    ("强制ai", "强制爱"),
]

# Từ điển tag đặc thù Hải Đường Đam Mỹ
HAITANG_TAG_RULES = [
    ("主攻", ["主攻", "总攻", "攻视角", "攻控", "美攻", "强攻", "弱攻", "渣攻", "直男攻", "年下攻", "疯批攻"]),
    ("主受", ["主受", "总受", "受视角", "受控", "双性受", "美人受", "双xing受", "娇软受"]),
    ("高H", ["高h", "高H", "肉文", "rou文", "纯肉", "炖肉", "高辣", "调教", "产乳", "触手", "道具", "口交", "kou交", "肉棒", "rou棒", "（h）", "(h)", "（H）", "(H)", " h)", " H)", " h）", " H）"]),
    ("ABO", ["abo", "ABO", "alpha", "Alpha", "omega", "Omega", "信息素", "腺体", "发情期", "易感期", "标记"]),
    ("双A", ["双a", "双A", "aa恋", "AA恋", "Alpha怎么可能爱上Alpha"]),
    ("双性", ["双性", "双xing", "双性受", "双性人", "双性生子"]),
    ("NP", ["np", "NP", "多人", "一攻多受", "一受多攻", "总受", "总攻", "3p", "3P", "4p", "4P", "多攻一受", "多受一攻", "买股"]),
    ("1V1", ["1v1", "1V1", "双洁", "SC", "sc"]),
    ("强制爱", ["强制爱", "强制", "囚禁", "监禁", "黑化", "小黑屋", "强取豪夺"]),
    ("生子", ["生子", "怀孕", "揣崽", "生崽", "带球跑", "生殖腔", "子宫", "zigong", "产乳", "孕期"]),
    ("穿书", ["穿书", "穿成", "穿进", "穿越进", "炮灰", "反派", "原著", "原书", "主角攻", "主角受", "龙傲天"]),
    ("快穿", ["快穿", "各个世界", "位面", "小世界", "攻略系统"]),
    ("系统", ["系统", "绑定系统", "任务"]),
    ("年下", ["年下", "年下攻"]),
    ("年上", ["年上", "年上攻", "爹系"]),
    ("骨科", ["骨科", "伪骨科", "亲兄弟", "父子", "兄弟年下", "兄弟年上"]),
    ("师徒", ["师徒", "师尊", "徒弟"]),
    ("虫族", ["虫族", "雄虫", "雌虫", "军雌", "雌君"]),
    ("人外", ["人外", "触手", "兽人", "怪物", "魅魔", "魔物", "鬼攻", "龙族"]),
    ("星际", ["星际", "机甲", "帝国", "联邦", "哨兵", "向导", "哨向"]),
    ("古代", ["古代", "朝堂", "皇子", "皇帝", "王爷", "将军", "宫廷", "修仙", "仙侠", "武侠", "江湖", "哥儿"]),
    ("现代", ["现代", "都市", "校园", "娱乐圈", "豪门", "总裁", "竹马", "职场"]),
    ("西幻", ["西幻", "魔法", "骑士", "圣子", "教廷", "魔王", "勇者"]),
    ("末世", ["末世", "丧尸", "异能", "废土"]),
    ("追妻火葬场", ["火葬场", "追妻", "追夫", "渣攻贱受", "破镜重圆"]),
    ("无限流", ["无限流", "副本", "规则怪谈", "逃生"]),
]

EXTRA_TAG_VI = {
    "主攻": "Chủ Công",
    "主受": "Chủ Thụ",
    "高H": "Cao H / 18+",
    "ABO": "ABO",
    "双A": "Song A (AA)",
    "双性": "Song Tính",
    "NP": "NP / Nhiều người",
    "1V1": "1v1",
    "强制爱": "Cưỡng Chế Ái",
    "生子": "Sinh Tử",
    "穿书": "Xuyên Thư",
    "快穿": "Khoái Xuyên",
    "系统": "Hệ Thống",
    "年下": "Niên Hạ",
    "年上": "Niên Thượng",
    "骨科": "Loạn Luân / Cốt Khoa",
    "师徒": "Sư Đồ",
    "虫族": "Trùng Tộc",
    "人外": "Nhân Ngoại / Quái Vật",
    "星际": "Tinh Tế",
    "古代": "Cổ Đại / Tu Tiên",
    "现代": "Hiện Đại",
    "西幻": "Tây Huyễn",
    "末世": "Mạt Thế",
    "追妻火葬场": "Truy Thê Hỏa Táng Tràng",
    "无限流": "Vô Hạn Lưu",
}

BL_POSITIVE_SIGNALS = [
    "主攻", "主受", "总攻", "总受", "耽美", "纯爱", "BL", "B L", "bl",
    "双男主", "双性", "双xing", "双A", "双a", "AA恋", "男男",
    "攻×", "攻x", "攻X", "受×", "受x", "受X", "×受", "x受", "X受", "×攻", "x攻", "X攻",
    "受受", "老攻", "哥儿", "雄虫", "雌虫", "雌君", "师尊攻", "师尊受",
    "美人受", "渣攻", "年下攻", "年上攻", "强攻", "弱攻", "健气受", "病娇攻",
    "直男攻", "直A", "攻控", "受控", "互攻", "无CP", "无ＣＰ", "搞男人",
]

BG_STRONG_SIGNALS = [
    "父女", "兄妹", "姐弟", "母子", "姐夫", "小姨子", "乖乖女", "男女主",
    "姐姐", "妹妹", "妈妈", "阿姨", "师娘", "女修", "女皇", "公主", "皇后", "妃子",
    "拉拉", "百合", "GL", "gl", "女尊", "GB", "gb", "女攻", "扶她",
    "女主", "女孩", "少女", "闺蜜", "婆婆",
    "夫君", "嫁给", "表妹", "师妹", "师姐", "千金", "女配", "恶毒女配",
    "真千金", "假千金", "兽夫", "雌性", "小娇妻", "霸总娇妻", "BG", "言情",
    "她大概", "她心里", "她觉得", "她看着", "她被", "她的", "让她", "把她", "将她", "抱着她",
]


def deobfuscate_haitang_pinyin(text: str) -> str:
    if not text:
        return ""
    res = text
    for bad, good in PINYIN_FIX_PAIRS:
        if bad in res:
            res = res.replace(bad, good)
    return res


def detect_haitang_tags(title_cn: str, desc_cn: str) -> List[str]:
    clean_text = deobfuscate_haitang_pinyin(f"{title_cn or ''}\n{desc_cn or ''}")
    lower_text = clean_text.lower()
    tags = []
    for tag_name, keywords in HAITANG_TAG_RULES:
        for kw in keywords:
            if kw in clean_text or kw.lower() in lower_text:
                tags.append(tag_name)
                break
    return tags


EXTRA_TAG_EN = {
    "主攻": "Seme MC (主攻)",
    "主受": "Uke MC (主受)",
    "高H": "High H / Smut",
    "ABO": "ABO",
    "双A": "Alpha x Alpha",
    "双性": "Intersex",
    "NP": "NP / Poly",
    "1V1": "1v1",
    "强制爱": "Forced Love",
    "生子": "Mpreg",
    "穿书": "Transmigration",
    "快穿": "Quick Trans",
    "系统": "System",
    "年下": "Younger Top",
    "年上": "Older Top",
    "骨科": "Incest",
    "师徒": "Master-Disciple",
    "虫族": "Zerg",
    "人外": "Non-Human",
    "星际": "Interstellar",
    "古代": "Historical",
    "现代": "Modern",
    "西幻": "Western Fantasy",
    "末世": "Apocalypse",
    "追妻火葬场": "Crematorium",
    "无限流": "Unlimited Flow",
}

def translate_haitang_tag_en(tag_cn: str) -> str:
    return EXTRA_TAG_EN.get(tag_cn, tag_cn)


def translate_haitang_tag(tag_cn: str) -> str:
    if tag_cn in EXTRA_TAG_VI:
        return EXTRA_TAG_VI[tag_cn]
    return translate_tag(tag_cn)


FANFIC_INDICATORS = [
    "同人", "二创", "衍生", "衍耽", "综漫", "综英美", "综武侠", "综影视", "综恐", "综游",
    "[综", "【综", "（综", "(综",
    "哈利波特", "霍格沃茨", "霍格华滋", "斯内普", "德拉科", "马尔福", "伏地魔", "Hp—", "[HP", "【HP", "(HP",
    "咒回", "咒术回战", "五条悟", "夏油杰", "虎杖悠仁", "伏黑惠", "两面宿傩",
    "文野", "文豪野犬", "太宰治", "中原中也", "芥川龙之介",
    "名柯", "柯南", "安室透", "赤井秀一", "松田阵平", "萩原研二", "降谷零",
    "原神", "崩铁", "崩坏", "星穹铁道", "提瓦特", "枫丹", "魈离", "钟离", "散兵",
    "火影", "鸣人", "佐助", "卡卡西", "宇智波", "晓组织",
    "海贼王", "路飞", "索隆", "艾斯", "香克斯",
    "漫威", "复联", "超英", "蝙蝠侠", "哥谭", "蜘蛛侠", "钢铁侠", "美国队长", "洛基", "灭霸",
    "家教", "家庭教师", "彭格列", "沢田纲吉", "云雀恭弥", "里包恩", "六道骸",
    "网王", "网球王子", "迹部景吾", "幸村精市", "手冢国光", "立海大", "冰帝",
    "排球少年", "小排球", "及川彻", "影山飞雄", "黑尾铁朗", "孤爪研磨", "乌野",
    "鬼灭", "鬼灭之刃", "炼狱杏寿郎", "富冈义勇",
    "全职高手", "叶修", "喻文州", "黄少天", "周泽楷", "王杰希", "韩文清",
    "盗笔", "盗墓笔记", "张起灵", "吴邪", "黑瞎子", "解雨臣", "瓶邪",
    "剑三", "剑网3", "第五人格", "明日方舟", "凹凸世界", "刀剑乱舞", "黑子的篮球", "黑篮", "全职猎人", "西索", "库洛洛", "伊尔迷",
    "进击的巨人", "利威尔",
    "魔道祖师", "魏无羡", "蓝忘机", "忘羡", "天官赐福", "花城", "谢怜", "人渣反派", "渣反", "洛冰河", "沈清秋",
    "蓝色监狱", "洁世一", "凪诚士郎", "我的英雄学院", "我英",
    "韩娱", "BTS", "EXO", "NCT", "SEVENTEEN", "Stray Kids",
]


def detect_is_fanfic(title_cn: str, desc_cn: str = "") -> bool:
    combined = f"{title_cn or ''}\n{desc_cn or ''}"
    for kw in FANFIC_INDICATORS:
        if kw in combined:
            return True
    return False


def detect_is_bg_suspect(title_cn: str, desc_cn: str) -> bool:
    """Phát hiện truyện BG (Ngôn tình) bị haitangsoshu.org xếp nhầm vào mục 海棠耽美."""
    combined = deobfuscate_haitang_pinyin(f"{title_cn or ''}\n{desc_cn or ''}")
    for sig in BL_POSITIVE_SIGNALS:
        if sig in combined:
            return False
    bg_hits = 0
    for sig in BG_STRONG_SIGNALS:
        if sig in combined:
            bg_hits += 1
    if bg_hits >= 1:
        # Nếu có "她" xuất hiện >= 2 lần hoặc dính trực tiếp từ khóa BG/GL/GB mạnh
        if any(k in combined for k in ("父女", "兄妹", "姐弟", "母子", "姐夫", "小姨子", "乖乖女", "男女主", "姐姐", "妹妹", "妈妈", "阿姨", "师娘", "女修", "拉拉", "百合", "GL", "gl", "女尊", "GB", "gb", "女攻", "扶她", "女主", "女孩", "少女", "兽夫", "雌性", "言情", "BG", "千金", "女配")):
            return True
        if combined.count("她") >= 2:
            return True
    return False


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=30.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db_lock:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS haitang_series (
                book_id TEXT PRIMARY KEY,
                fixed_order INTEGER,
                title_cn TEXT,
                title_hv TEXT,
                title_vi TEXT,
                author_cn TEXT,
                author_hv TEXT,
                status_badge TEXT DEFAULT '完结',
                url TEXT,
                read_url TEXT,
                catalog_url TEXT,
                category_name TEXT DEFAULT '海棠耽美',
                pub_date TEXT DEFAULT '',
                latest_chapter TEXT DEFAULT '',
                chapter_count INTEGER DEFAULT 0,
                tags_cn_json TEXT DEFAULT '[]',
                tags_vi_json TEXT DEFAULT '[]',
                short_desc_cn TEXT DEFAULT '',
                short_desc_hv TEXT DEFAULT '',
                full_desc_cn TEXT DEFAULT '',
                full_desc_hv TEXT DEFAULT '',
                full_desc_vi TEXT DEFAULT '',
                full_desc_en TEXT DEFAULT '',
                detail_fetched INTEGER DEFAULT 0,
                is_zhugong INTEGER DEFAULT 0,
                is_high_h INTEGER DEFAULT 0,
                is_chuanshu INTEGER DEFAULT 0,
                is_quick_trans INTEGER DEFAULT 0,
                is_bg_suspect INTEGER DEFAULT 0,
                status TEXT DEFAULT 'unread',
                is_new INTEGER DEFAULT 0,
                first_seen_at INTEGER,
                updated_at INTEGER
            )
        """)
        cur.execute("CREATE INDEX IF NOT EXISTS idx_ht_fixed_order ON haitang_series(fixed_order)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_ht_status ON haitang_series(status)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_ht_zg ON haitang_series(is_zhugong)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_ht_hh ON haitang_series(is_high_h)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_ht_cs ON haitang_series(is_chuanshu)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_ht_bg ON haitang_series(is_bg_suspect)")
        for col_sql in (
            "ALTER TABLE haitang_series ADD COLUMN title_en TEXT DEFAULT ''",
            "ALTER TABLE haitang_series ADD COLUMN short_desc_en TEXT DEFAULT ''",
            "ALTER TABLE haitang_series ADD COLUMN tags_en_json TEXT DEFAULT '[]'",
            "ALTER TABLE haitang_series ADD COLUMN en_trans_status TEXT DEFAULT 'unknown'",
            "ALTER TABLE haitang_series ADD COLUMN en_trans_url TEXT DEFAULT ''",
            "ALTER TABLE haitang_series ADD COLUMN en_trans_note TEXT DEFAULT ''",
            "ALTER TABLE haitang_series ADD COLUMN is_fanfic INTEGER DEFAULT 0",
        ):
            try:
                cur.execute(col_sql)
            except sqlite3.OperationalError:
                pass

        cur.execute("""
            CREATE TABLE IF NOT EXISTS haitang_settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)

        defaults = {
            "target_url": DEFAULT_HAITANG_URL,
            "initial_sync_done": "0",
            "last_sync_at": "0",
            "bookmarked_order": "0",
            "only_zhugong": "0",
            "only_high_h": "0",
            "only_chuanshu": "0",
            "hide_quick_trans": "0",
            "hide_bg": "1",
            "hide_fanfic": "1",
            "excluded_tags": "[]",
        }
        for k, v in defaults.items():
            cur.execute("INSERT OR IGNORE INTO haitang_settings (key, value) VALUES (?, ?)", (k, v))

        conn.commit()
        conn.close()
    sync_user_data_from_json()
    dump_user_data_to_json()


def dump_user_data_to_json():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT book_id, status, updated_at FROM haitang_series WHERE status != 'unread' AND status != ''")
        statuses = {}
        for r in cur.fetchall():
            statuses[str(r["book_id"])] = {
                "status": r["status"],
                "updated_at": r["updated_at"] or 0,
            }
        cur.execute("SELECT value FROM haitang_settings WHERE key = 'bookmarked_order'")
        brow = cur.fetchone()
        bookmarked_order = int(brow["value"]) if brow and brow["value"] else 0
        conn.close()

        data = {
            "bookmarked_order": bookmarked_order,
            "statuses": statuses,
            "exported_at": int(time.time()),
        }
        temp_file = USER_DATA_JSON_PATH + ".tmp"
        with open(temp_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        if os.path.exists(USER_DATA_JSON_PATH):
            try:
                os.replace(temp_file, USER_DATA_JSON_PATH)
            except OSError:
                os.remove(USER_DATA_JSON_PATH)
                os.replace(temp_file, USER_DATA_JSON_PATH)
        else:
            os.replace(temp_file, USER_DATA_JSON_PATH)
    except Exception as e:
        print(f"[haitang dump_user_data_to_json] Lỗi: {e}")


def sync_user_data_from_json():
    if not os.path.exists(USER_DATA_JSON_PATH):
        return
    try:
        with open(USER_DATA_JSON_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        statuses = data.get("statuses") or {}
        bookmarked_order = int(data.get("bookmarked_order") or 0)

        with db_lock:
            conn = get_db_connection()
            cur = conn.cursor()
            for bid, sinfo in statuses.items():
                if isinstance(sinfo, dict):
                    st = sinfo.get("status")
                    up = sinfo.get("updated_at") or int(time.time())
                else:
                    st = str(sinfo)
                    up = int(time.time())
                if st in ("read", "blacklist", "bookmark", "unread"):
                    cur.execute(
                        "UPDATE haitang_series SET status = ?, is_new = 0, updated_at = ? WHERE book_id = ?",
                        (st, up, str(bid)),
                    )
            if bookmarked_order > 0:
                cur.execute(
                    "INSERT OR REPLACE INTO haitang_settings (key, value) VALUES ('bookmarked_order', ?)",
                    (str(bookmarked_order),),
                )
            conn.commit()
            conn.close()
    except Exception as e:
        print(f"[haitang sync_user_data_from_json] Lỗi: {e}")


def get_setting(key: str, default: str = "") -> str:
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT value FROM haitang_settings WHERE key = ?", (key,))
    row = cur.fetchone()
    conn.close()
    return row["value"] if row else default


def set_setting(key: str, value: str):
    with db_lock:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("INSERT OR REPLACE INTO haitang_settings (key, value) VALUES (?, ?)", (key, str(value)))
        conn.commit()
        conn.close()


def normalize_url(href: str) -> str:
    if not href:
        return ""
    if href.startswith("http://") or href.startswith("https://"):
        return href
    if href.startswith("//"):
        return "https:" + href
    if href.startswith("/"):
        return SITE_ORIGIN + href
    return SITE_ORIGIN + "/" + href


def build_haitang_page_url(base_url: str, page: int) -> str:
    base = base_url.rstrip("/")
    if base.endswith(".html"):
        base = base.rsplit("/", 1)[0]
    if page <= 1:
        return f"{base}/"
    return f"{base}/{page}.html"


def parse_haitang_unit(unit) -> Optional[Dict]:
    a_el = unit.select_one("a.title")
    if not a_el:
        return None
    raw_title = a_el.get_text(strip=True)
    url = normalize_url((a_el.get("href") or "").strip())
    if not url or "/book/" not in url:
        return None

    m_id = re.search(r"/book/(\d+)", url)
    if not m_id:
        return None
    book_id = f"ht_{m_id.group(1)}"
    catalog_url = f"{SITE_ORIGIN}/book/{m_id.group(1)}/catalog/"

    ps = unit.find_all("p")
    author_cn = "Khuyết Danh"
    short_desc_raw = ""
    pub_date = ""

    if len(ps) >= 2:
        p_author = ps[1].get_text(" ", strip=True)
        m_au = re.search(r"作者\s*[：:]\s*(.+)", p_author)
        if m_au:
            author_cn = m_au.group(1).strip()
    if len(ps) >= 3:
        short_desc_raw = ps[2].get_text(" ", strip=True)
    if len(ps) >= 4:
        p_dt = ps[3].get_text(" ", strip=True)
        m_dt = re.search(r"(\d{4}-\d{2}-\d{2}(?:\s+\d{2}:\d{2})?)", p_dt)
        if m_dt:
            pub_date = m_dt.group(1).strip()

    # Nhiều tên trên haitangsoshu có dạng "Tên truyện_Tác giả【完结+番外】"
    status_badge = "完结"
    m_badge = re.search(r"【([^】]*(?:完结|番外|完本)[^】]*)】", raw_title)
    if m_badge:
        status_badge = m_badge.group(1).strip()
        clean_heading = re.sub(r"【[^】]*(?:完结|番外|完本)[^】]*】", "", raw_title).strip()
    else:
        clean_heading = raw_title.strip()

    if "_" in clean_heading:
        parts = clean_heading.rsplit("_", 1)
        title_cn = parts[0].strip()
        if parts[1].strip() and (author_cn == "Khuyết Danh" or len(author_cn) <= 1):
            author_cn = parts[1].strip()
    else:
        title_cn = clean_heading

    # Nếu tên tác giả trong p[1] bị cắt còn 1 chữ, thử trích từ short_desc_raw ("作者：xxx")
    if len(author_cn) <= 1 and short_desc_raw:
        m_desc_au = re.search(r"作者[：:]\s*([^\s【《\n]{1,20})", short_desc_raw)
        if m_desc_au:
            author_cn = m_desc_au.group(1).strip()

    title_clean = deobfuscate_haitang_pinyin(title_cn)
    short_desc_clean = deobfuscate_haitang_pinyin(short_desc_raw)

    tags_cn = detect_haitang_tags(title_clean, short_desc_clean)
    tags_vi = [translate_haitang_tag(t) for t in tags_cn]
    tags_en = [translate_haitang_tag_en(t) for t in tags_cn]

    is_zg = 1 if "主攻" in tags_cn else 0
    is_hh = 1 if ("高H" in tags_cn or "双性" in tags_cn or "NP" in tags_cn) else 0
    is_cs = 1 if "穿书" in tags_cn else 0
    is_qt = 1 if ("快穿" in tags_cn or detect_is_quick_trans(title_clean, tags_cn, short_desc_clean)) else 0
    is_bg = 1 if detect_is_bg_suspect(title_clean, short_desc_clean) else 0
    is_ff = 1 if detect_is_fanfic(title_clean, short_desc_clean) else 0

    return {
        "book_id": book_id,
        "title_cn": title_clean,
        "title_hv": to_hanviet(title_clean),
        "title_vi": to_smart_title_vi(title_clean),
        "author_cn": author_cn,
        "author_hv": to_hanviet(author_cn),
        "status_badge": status_badge,
        "url": url,
        "read_url": url,
        "catalog_url": catalog_url,
        "category_name": "海棠耽美",
        "pub_date": pub_date,
        "tags_cn_json": json.dumps(tags_cn, ensure_ascii=False),
        "tags_vi_json": json.dumps(tags_vi, ensure_ascii=False),
        "tags_en_json": json.dumps(tags_en, ensure_ascii=False),
        "short_desc_cn": short_desc_clean,
        "short_desc_hv": to_hanviet(short_desc_clean) if short_desc_clean else "",
        "is_zhugong": is_zg,
        "is_high_h": is_hh,
        "is_chuanshu": is_cs,
        "is_quick_trans": is_qt,
        "is_bg_suspect": is_bg,
        "is_fanfic": is_ff,
    }


def fetch_haitang_list_page(url: str, retries: int = 4) -> Tuple[List[Dict], int]:
    global _profile_idx
    last_err = None
    for attempt in range(retries):
        profile = IMPERSONATE_PROFILES[_profile_idx % len(IMPERSONATE_PROFILES)]
        _profile_idx += 1
        try:
            resp = cf_requests.get(url, impersonate=profile, timeout=20)
            if resp.status_code != 200:
                last_err = f"HTTP {resp.status_code}"
                time.sleep(1.2 * (attempt + 1))
                continue

            html_text = resp.content.decode("utf-8", errors="replace")
            soup = BeautifulSoup(html_text, "lxml")

            max_page = 1
            for a in soup.select("a[href*='/category/']"):
                href = a.get("href", "")
                m_pg = re.search(r"/(\d+)\.html$", href)
                if m_pg:
                    max_page = max(max_page, int(m_pg.group(1)))

            items = []
            for unit in soup.select(".CGsectionTwo-right-content-unit"):
                parsed = parse_haitang_unit(unit)
                if parsed:
                    items.append(parsed)

            return items, max_page
        except Exception as e:
            last_err = str(e)
            time.sleep(1.2 * (attempt + 1))
    raise RuntimeError(f"Không thể tải trang haitangsoshu {url}: {last_err}")


def build_senhuang_page_url(page: int) -> str:
    return f"{SENHUANG_ORIGIN}/sort/4/{max(1, page)}/"


def parse_senhuang_li(li) -> Optional[Dict]:
    a_title = li.select_one("a[href*='/book/'] h2")
    a_link = a_title.parent if a_title else li.select_one("a[href*='/book/']")
    if not a_link:
        return None
    href = (a_link.get("href") or "").strip()
    m_id = re.search(r"/book/(\d+)", href)
    if not m_id:
        return None
    num_id = m_id.group(1)
    book_id = f"sh_{num_id}"
    url = f"{SENHUANG_ORIGIN}/book/{num_id}/"

    title_cn = (a_title.get_text(strip=True) if a_title else a_link.get_text(strip=True)).strip()
    if not title_cn:
        return None

    full_span = li.select_one("span.full")
    full_txt = full_span.get_text(strip=True) if full_span else ""
    status_badge = "全本" if "全本" in full_txt else "连载"

    desc_el = li.select_one("p.indent")
    short_desc_raw = desc_el.get_text(" ", strip=True) if desc_el else ""

    au_el = li.select_one(".li_bottom a")
    author_cn = au_el.get_text(strip=True).strip() if au_el else "Khuyết Danh"
    if not author_cn:
        author_cn = "Khuyết Danh"

    dt_el = li.select_one(".li_bottom em.blue")
    words_el = li.select_one(".li_bottom em.orange")
    pub_date = dt_el.get_text(strip=True) if dt_el else ""
    if words_el and words_el.get_text(strip=True):
        pub_date = f"{pub_date} ({words_el.get_text(strip=True)})".strip()

    title_clean = deobfuscate_haitang_pinyin(title_cn)
    short_desc_clean = deobfuscate_haitang_pinyin(short_desc_raw)

    tags_cn = detect_haitang_tags(title_clean, short_desc_clean)
    tags_vi = [translate_haitang_tag(t) for t in tags_cn]
    tags_en = [translate_haitang_tag_en(t) for t in tags_cn]

    is_zg = 1 if "主攻" in tags_cn else 0
    is_hh = 1 if ("高H" in tags_cn or "双性" in tags_cn or "NP" in tags_cn) else 0
    is_cs = 1 if "穿书" in tags_cn else 0
    is_qt = 1 if ("快穿" in tags_cn or detect_is_quick_trans(title_clean, tags_cn, short_desc_clean)) else 0
    is_bg = 1 if detect_is_bg_suspect(title_clean, short_desc_clean) else 0
    is_ff = 1 if detect_is_fanfic(title_clean, short_desc_clean) else 0

    return {
        "book_id": book_id,
        "title_cn": title_clean,
        "title_hv": to_hanviet(title_clean),
        "title_vi": to_smart_title_vi(title_clean),
        "author_cn": author_cn,
        "author_hv": to_hanviet(author_cn),
        "status_badge": status_badge,
        "url": url,
        "read_url": url,
        "catalog_url": url,
        "category_name": "森煌耽美",
        "pub_date": pub_date,
        "tags_cn_json": json.dumps(tags_cn, ensure_ascii=False),
        "tags_vi_json": json.dumps(tags_vi, ensure_ascii=False),
        "tags_en_json": json.dumps(tags_en, ensure_ascii=False),
        "short_desc_cn": short_desc_clean,
        "short_desc_hv": to_hanviet(short_desc_clean) if short_desc_clean else "",
        "is_zhugong": is_zg,
        "is_high_h": is_hh,
        "is_chuanshu": is_cs,
        "is_quick_trans": is_qt,
        "is_bg_suspect": is_bg,
        "is_fanfic": is_ff,
    }


def fetch_senhuang_list_page(url: str, retries: int = 4) -> Tuple[List[Dict], int]:
    global _profile_idx
    last_err = None
    for attempt in range(retries):
        profile = IMPERSONATE_PROFILES[_profile_idx % len(IMPERSONATE_PROFILES)]
        _profile_idx += 1
        try:
            resp = cf_requests.get(url, impersonate=profile, timeout=20)
            if resp.status_code != 200:
                last_err = f"HTTP {resp.status_code}"
                time.sleep(1.0 * (attempt + 1))
                continue

            soup = BeautifulSoup(resp.content.decode("utf-8", errors="replace"), "lxml")
            max_page = 1
            for a in soup.select("a[href*='/sort/4/']"):
                m_pg = re.search(r"/sort/4/(\d+)/?$", a.get("href", ""))
                if m_pg:
                    max_page = max(max_page, int(m_pg.group(1)))

            items = []
            for li in soup.select("ul.flex > li"):
                parsed = parse_senhuang_li(li)
                if parsed:
                    items.append(parsed)
            return items, max_page
        except Exception as e:
            last_err = str(e)
            time.sleep(1.0 * (attempt + 1))
    raise RuntimeError(f"Cannot fetch Senhuang page {url}: {last_err}")


def fetch_haitang_remote_search(keyword: str) -> List[Dict]:
    global _profile_idx
    profile = IMPERSONATE_PROFILES[_profile_idx % len(IMPERSONATE_PROFILES)]
    _profile_idx += 1
    resp = cf_requests.post(
        f"{SITE_ORIGIN}/search/",
        data={"keyword": keyword},
        impersonate=profile,
        timeout=20,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"Lỗi tìm kiếm trên haitangsoshu: HTTP {resp.status_code}")
    soup = BeautifulSoup(resp.content.decode("utf-8", errors="replace"), "lxml")
    items = []
    # Trang search có thể dùng .CGsectionTwo-right-content-unit hoặc list link /book/
    units = soup.select(".CGsectionTwo-right-content-unit")
    if units:
        for u in units:
            parsed = parse_haitang_unit(u)
            if parsed:
                items.append(parsed)
    else:
        seen = set()
        for a in soup.select("a[href*='/book/']"):
            href = normalize_url(a.get("href", ""))
            m_id = re.search(r"/book/(\d+)", href)
            title_raw = a.get_text(strip=True)
            if not m_id or not title_raw or href in seen:
                continue
            seen.add(href)
            book_id = f"ht_{m_id.group(1)}"
            title_clean = deobfuscate_haitang_pinyin(title_raw)
            tags_cn = detect_haitang_tags(title_clean, "")
            tags_vi = [translate_haitang_tag(t) for t in tags_cn]
            items.append({
                "book_id": book_id,
                "title_cn": title_clean,
                "title_hv": to_hanviet(title_clean),
                "title_vi": to_smart_title_vi(title_clean),
                "author_cn": "Khuyết Danh",
                "author_hv": "Khuyết Danh",
                "status_badge": "完结",
                "url": f"{SITE_ORIGIN}/book/{m_id.group(1)}/",
                "read_url": f"{SITE_ORIGIN}/book/{m_id.group(1)}/",
                "catalog_url": f"{SITE_ORIGIN}/book/{m_id.group(1)}/catalog/",
                "category_name": "海棠耽美",
                "pub_date": "",
                "tags_cn_json": json.dumps(tags_cn, ensure_ascii=False),
                "tags_vi_json": json.dumps(tags_vi, ensure_ascii=False),
                "tags_en_json": json.dumps([translate_haitang_tag_en(t) for t in tags_cn], ensure_ascii=False),
                "short_desc_cn": "",
                "short_desc_hv": "",
                "is_zhugong": 1 if "主攻" in tags_cn else 0,
                "is_high_h": 1 if ("高H" in tags_cn or "双性" in tags_cn or "NP" in tags_cn) else 0,
                "is_chuanshu": 1 if "穿书" in tags_cn else 0,
                "is_quick_trans": 1 if "快穿" in tags_cn else 0,
                "is_bg_suspect": 1 if detect_is_bg_suspect(title_clean, "") else 0,
            })
    return items


def batch_translate_titles_en(titles_cn: List[str]) -> List[str]:
    """Dịch nhanh danh sách tên truyện (tối đa ~20 tên/lần) sang tiếng Anh bằng 1 lần gọi free_translator."""
    if not titles_cn:
        return []
    cleaned = [re.sub(r"[\r\n]+", " ", (t or "").strip()) for t in titles_cn]
    joined = "\n".join(cleaned)
    try:
        res = translate_free_google(joined, "zh-CN", "en")
        if res:
            lines = [ln.strip() for ln in res.splitlines()]
            if len(lines) == len(cleaned):
                return lines
    except Exception:
        pass
    # Fallback dịch từng tên nếu số dòng không khớp
    out = []
    for t in cleaned:
        try:
            r = translate_free_google(t, "zh-CN", "en")
            out.append(r.strip() if r else "")
        except Exception:
            out.append("")
    return out


def upsert_haitang_batch(items: List[Dict], mark_as_new: bool = False) -> List[Dict]:
    now = int(time.time())
    new_items = []
    # Dịch sẵn title_en cho những item chưa có title_en (nhóm 20 bộ/request ~0.4s)
    missing_idx = [i for i, it in enumerate(items) if not (it.get("title_en") or "").strip()]
    if missing_idx:
        en_list = batch_translate_titles_en([items[i]["title_cn"] for i in missing_idx])
        for idx_pos, en_val in zip(missing_idx, en_list):
            if en_val and not is_untranslated_text(en_val):
                items[idx_pos]["title_en"] = en_val

    with db_lock:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT COALESCE(MAX(fixed_order), 0) as max_ord FROM haitang_series")
        max_order = cur.fetchone()["max_ord"] or 0

        cur.execute("SELECT book_id, detail_fetched, title_en, title_cn FROM haitang_series")
        existing_map = {}
        existing_titles = set()
        for r in cur.fetchall():
            existing_map[r["book_id"]] = (r["detail_fetched"], r["title_en"] or "")
            if r["title_cn"]:
                existing_titles.add(r["title_cn"].strip())

        for item in items:
            bid = item["book_id"]
            if bid in existing_map:
                det_flag, old_title_en = existing_map[bid]
                new_title_en = item.get("title_en") or old_title_en
                if det_flag == 0:
                    cur.execute("""
                        UPDATE haitang_series SET
                            title_cn = ?, title_en = ?, title_hv = ?, title_vi = ?,
                            author_cn = ?, author_hv = ?, status_badge = ?,
                            pub_date = ?, short_desc_cn = ?, short_desc_hv = ?,
                            tags_cn_json = ?, tags_vi_json = ?, tags_en_json = ?,
                            is_zhugong = ?, is_high_h = ?, is_chuanshu = ?,
                            is_quick_trans = ?, is_bg_suspect = ?, is_fanfic = ?,
                            updated_at = ?
                        WHERE book_id = ?
                    """, (
                        item["title_cn"], new_title_en, item["title_hv"], item["title_vi"],
                        item["author_cn"], item["author_hv"], item["status_badge"],
                        item["pub_date"], item["short_desc_cn"], item["short_desc_hv"],
                        item["tags_cn_json"], item["tags_vi_json"], item.get("tags_en_json", "[]"),
                        item["is_zhugong"], item["is_high_h"], item["is_chuanshu"],
                        item["is_quick_trans"], item["is_bg_suspect"], item.get("is_fanfic", 0),
                        now, bid,
                    ))
                elif not old_title_en and new_title_en:
                    cur.execute("UPDATE haitang_series SET title_en = ? WHERE book_id = ?", (new_title_en, bid))
            else:
                if (item.get("title_cn") or "").strip() in existing_titles:
                    continue
                existing_titles.add((item.get("title_cn") or "").strip())
                max_order += 1
                existing_map[bid] = (0, item.get("title_en") or "")
                is_new_val = 1 if mark_as_new else 0
                cur.execute("""
                    INSERT INTO haitang_series (
                        book_id, fixed_order, title_cn, title_en, title_hv, title_vi,
                        author_cn, author_hv, status_badge, url, read_url, catalog_url,
                        category_name, pub_date, tags_cn_json, tags_vi_json, tags_en_json,
                        short_desc_cn, short_desc_hv,
                        is_zhugong, is_high_h, is_chuanshu, is_quick_trans, is_bg_suspect, is_fanfic,
                        status, is_new, first_seen_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'unread', ?, ?, ?)
                """, (
                    bid, max_order, item["title_cn"], item.get("title_en") or "", item["title_hv"], item["title_vi"],
                    item["author_cn"], item["author_hv"], item["status_badge"],
                    item["url"], item["read_url"], item["catalog_url"],
                    item["category_name"], item["pub_date"],
                    item["tags_cn_json"], item["tags_vi_json"], item.get("tags_en_json", "[]"),
                    item["short_desc_cn"], item["short_desc_hv"],
                    item["is_zhugong"], item["is_high_h"], item["is_chuanshu"],
                    item["is_quick_trans"], item["is_bg_suspect"], item.get("is_fanfic", 0),
                    is_new_val, now, now,
                ))
                item_copy = dict(item)
                item_copy["fixed_order"] = max_order
                new_items.append(item_copy)

        conn.commit()
        conn.close()
    return new_items


def run_senhuang_sync(max_pages: int = 30):
    if sync_state["is_syncing"]:
        return

    sync_state["is_syncing"] = True
    sync_state["error"] = None
    sync_state["mode"] = "senhuang"
    try:
        sync_state["current_page"] = 1
        sync_state["message"] = "Loading page 1 of Senhuang Completed Danmei (136.243.15.95)..."
        first_items, detected_max_page = fetch_senhuang_list_page(build_senhuang_page_url(1))
        pages_to_scan = min(detected_max_page, max_pages)
        sync_state["total_pages"] = pages_to_scan

        total_added = 0
        added = upsert_haitang_batch(first_items, mark_as_new=True)
        total_added += len(added)

        for pg in range(2, pages_to_scan + 1):
            sync_state["current_page"] = pg
            sync_state["message"] = f"Syncing Senhuang Completed BL: Page {pg}/{pages_to_scan} (+{total_added} new)..."
            items, _ = fetch_senhuang_list_page(build_senhuang_page_url(pg))
            if not items:
                break
            added_pg = upsert_haitang_batch(items, mark_as_new=True)
            total_added += len(added_pg)
            time.sleep(0.25)

        now = int(time.time())
        set_setting("last_sync_at", str(now))
        sync_state["last_sync_at"] = now
        sync_state["last_new_count"] = total_added
        sync_state["message"] = f"Completed Senhuang sync ({pages_to_scan} pages, +{total_added} new novels)."
    except Exception as e:
        sync_state["error"] = str(e)
        sync_state["message"] = f"Senhuang sync error: {e}"
    finally:
        sync_state["is_syncing"] = False


def run_haitang_sync(max_pages: int = 150, mode: str = "full"):
    if sync_state["is_syncing"]:
        return

    sync_state["is_syncing"] = True
    sync_state["error"] = None
    is_initial = get_setting("initial_sync_done", "0") == "0"
    sync_state["mode"] = "initial" if is_initial else mode

    try:
        sync_state["current_page"] = 1
        sync_state["message"] = "Loading page 1 of Senhuang Danmei (136.243.15.95/sort/4/)..."
        first_items, detected_max_page = fetch_senhuang_list_page(build_senhuang_page_url(1))
        pages_to_scan = min(detected_max_page, max_pages) if (is_initial or mode == "full") else min(5, detected_max_page)
        sync_state["total_pages"] = pages_to_scan

        total_added = 0
        added = upsert_haitang_batch(first_items, mark_as_new=(not is_initial))
        total_added += len(added)

        for pg in range(2, pages_to_scan + 1):
            sync_state["current_page"] = pg
            sync_state["message"] = f"Syncing Senhuang Danmei: Page {pg}/{pages_to_scan} (+{total_added} new)..."
            items, _ = fetch_senhuang_list_page(build_senhuang_page_url(pg))
            if not items:
                break
            added_pg = upsert_haitang_batch(items, mark_as_new=(not is_initial))
            total_added += len(added_pg)
            time.sleep(0.2)

        now = int(time.time())
        set_setting("initial_sync_done", "1")
        set_setting("last_sync_at", str(now))
        sync_state["last_sync_at"] = now
        sync_state["last_new_count"] = total_added
        sync_state["message"] = f"Completed syncing {pages_to_scan} pages ({total_added} new novels)."
    except Exception as e:
        sync_state["error"] = str(e)
        sync_state["message"] = f"Sync error: {e}"
    finally:
        sync_state["is_syncing"] = False


def is_untranslated_text(text: Optional[str]) -> bool:
    if not text or not text.strip():
        return True
    cn_chars = re.findall(r"[\u4e00-\u9fff]", text)
    return len(cn_chars) >= 5


def fetch_and_cache_haitang_detail(book_id: str, translate_vi: bool = True, force: bool = False) -> Optional[Dict]:
    """
    Lấy chi tiết từ trang truyện (/book/<id>/) và mục lục (/book/<id>/catalog/):
    - Toàn bộ Văn án đầy đủ (p.BGsectionTwo-bottom), đã chuẩn hóa chữ pinyin né kiểm duyệt
    - Tác giả chuẩn, chương mới nhất, ngày cập nhật, link đọc chương 1
    - Tổng số chương từ trang catalog/
    - Tự động gán lại đầy đủ tag & dịch Văn án sang Tiếng Việt + Tiếng Anh
    """
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM haitang_series WHERE book_id = ?", (book_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None

    item = dict(row)
    if item.get("detail_fetched") == 1 and item.get("full_desc_cn") and not force:
        need_title_en = is_untranslated_text(item.get("title_en"))
        need_en = is_untranslated_text(item.get("full_desc_en"))
        need_vi = translate_vi and is_untranslated_text(item.get("full_desc_vi"))
        if need_title_en or need_en or need_vi:
            with ThreadPoolExecutor(max_workers=3) as pool:
                f_ten = pool.submit(translate_free_google, item["title_cn"], "zh-CN", "en") if need_title_en else None
                f_en = pool.submit(translate_free_google, item["full_desc_cn"], "zh-CN", "en") if need_en else None
                f_vi = pool.submit(translate_free_google, item["full_desc_cn"], "zh-CN", "vi") if need_vi else None
                ten_text = f_ten.result() if f_ten else item.get("title_en", "")
                en_text = f_en.result() if f_en else item.get("full_desc_en", "")
                vi_text = f_vi.result() if f_vi else item.get("full_desc_vi", "")

            updates, params = [], []
            if need_title_en and ten_text and not is_untranslated_text(ten_text):
                updates.append("title_en = ?")
                params.append(ten_text.strip())
                item["title_en"] = ten_text.strip()
            if need_en and en_text and not is_untranslated_text(en_text):
                updates.append("full_desc_en = ?")
                params.append(en_text)
                updates.append("short_desc_en = ?")
                params.append(en_text)
                item["full_desc_en"] = en_text
                item["short_desc_en"] = en_text
            if need_vi and vi_text and not is_untranslated_text(vi_text):
                updates.append("full_desc_vi = ?")
                params.append(vi_text)
                item["full_desc_vi"] = vi_text
            if updates:
                params.append(book_id)
                with db_lock:
                    conn = get_db_connection()
                    conn.execute(f"UPDATE haitang_series SET {', '.join(updates)} WHERE book_id = ?", tuple(params))
                    conn.commit()
                    conn.close()
        return item

    url_main = item["url"]
    catalog_url = item.get("catalog_url") or (url_main.rstrip("/") + "/catalog/")
    full_desc_cn = item.get("short_desc_cn") or ""
    author_cn = item.get("author_cn") or "Khuyết Danh"
    latest_chapter = item.get("latest_chapter") or ""
    pub_date = item.get("pub_date") or ""
    read_url = item.get("read_url") or url_main
    chapter_count = item.get("chapter_count") or 0

    # 1. Fetch book main page (handle both haitangsoshu 'ht_' and senhuang 'sh_')
    if book_id.startswith("sh_"):
        num_id = book_id.replace("sh_", "")
        try:
            r_main = cf_requests.get(url_main, impersonate="chrome124", timeout=15)
            if r_main.status_code == 200:
                s_main = BeautifulSoup(r_main.content.decode("utf-8", errors="replace"), "lxml")
                meta_desc = s_main.select_one("meta[name='description']")
                if meta_desc and meta_desc.get("content"):
                    cand_desc = deobfuscate_haitang_pinyin(meta_desc.get("content").strip())
                    if len(cand_desc) >= len(full_desc_cn):
                        full_desc_cn = cand_desc
                # Collect unique chapter links sorted by numeric id
                ch_map = {}
                for a in s_main.select(f"a[href*='/read/{num_id}/']"):
                    href = a.get("href", "")
                    m_ch = re.search(rf"/read/{num_id}/(\d+)\.html$", href)
                    if m_ch:
                        ch_map[int(m_ch.group(1))] = f"{SENHUANG_ORIGIN}{href}" if href.startswith("/") else href
                if ch_map:
                    sorted_ids = sorted(ch_map.keys())
                    chapter_count = len(sorted_ids)
                    read_url = ch_map[sorted_ids[0]]
        except Exception:
            pass
    else:
        try:
            r_main = cf_requests.get(url_main, impersonate="chrome124", timeout=15)
            if r_main.status_code == 200:
                s_main = BeautifulSoup(r_main.content.decode("utf-8", errors="replace"), "lxml")
                top_el = s_main.select_one(".BGsectionOne-top")
                if top_el:
                    top_txt = top_el.get_text("\n", strip=True)
                    m_au = re.search(r"作者[：:]\s*([^\n]+)", top_txt)
                    if m_au and m_au.group(1).strip():
                        author_cn = m_au.group(1).strip()
                    m_dt = re.search(r"更新时间[：:]\s*(\d{4}-\d{2}-\d{2}(?:\s+\d{2}:\d{2})?)", top_txt)
                    if m_dt:
                        pub_date = m_dt.group(1).strip()
                    m_lat = re.search(r"最新章节[：:]\s*([^\n]+)", top_txt)
                    if m_lat:
                        latest_chapter = deobfuscate_haitang_pinyin(m_lat.group(1).strip())

                # Link đọc chương 1
                for a in s_main.select(".BGsectionOne-bottom a, a"):
                    if "立即阅读" in a.get_text(strip=True):
                        href = normalize_url(a.get("href", ""))
                        if href:
                            read_url = href
                        break

                # Full synopsis
                sec2 = s_main.select_one(".BGsectionTwo-bottom")
                if sec2:
                    for br in sec2.find_all("br"):
                        br.replace_with("\n")
                    raw_desc = sec2.get_text("\n", strip=False)
                    lines = [ln.strip() for ln in raw_desc.splitlines() if ln.strip()]
                    if lines:
                        full_desc_cn = deobfuscate_haitang_pinyin("\n".join(lines))
        except Exception:
            pass

        # 2. Fetch catalog page for chapter count
        try:
            r_cat = cf_requests.get(catalog_url, impersonate="chrome124", timeout=15)
            if r_cat.status_code == 200:
                s_cat = BeautifulSoup(r_cat.content.decode("utf-8", errors="replace"), "lxml")
                num_id = book_id.replace("ht_", "")
                ch_links = [
                    a for a in s_cat.select(f"a[href*='/book/{num_id}/']")
                    if re.search(rf"/book/{num_id}/\d+\.html$", a.get("href", ""))
                ]
                if ch_links:
                    chapter_count = len(ch_links)
                    if read_url == url_main:
                        read_url = normalize_url(ch_links[0].get("href", ""))
        except Exception:
            pass

        # 3. Nếu văn án trên trang giới thiệu bị haitangsoshu cắt cụt (< 180 ký tự),
        # thử đọc phần đầu Chương 1 (read_url) để lấy trọn vẹn phần 文案 / 简介 trước 正文 / 第1章
        if len(full_desc_cn or "") < 180 and read_url and re.search(r"/book/\d+/\d+\.html$", read_url):
            try:
                r_ch1 = cf_requests.get(read_url, impersonate="chrome124", timeout=15)
                if r_ch1.status_code == 200:
                    s_ch1 = BeautifulSoup(r_ch1.content.decode("utf-8", errors="replace"), "lxml")
                    body_el = s_ch1.select_one("#content, .content, .RBGsectionThree-content, .read-content, article")
                    if body_el:
                        for br in body_el.find_all("br"):
                            br.replace_with("\n")
                        ch1_lines = [ln.strip() for ln in body_el.get_text("\n", strip=False).splitlines() if ln.strip()]
                        ch1_joined = "\n".join(ch1_lines[:45])
                        # Chỉ lấy nếu đầu Chương 1 thực sự chứa Văn án (文案 / 简介 / 内容标签 / 立意)
                        if any(k in ch1_joined[:300] for k in ("文案", "简介", "内容标签", "容标签", "搜索关键字", "一句话简介")):
                            ch1_pat = re.compile(r"^(?:第\s*[1一]\s*[章回节]|正文|Chapter\s*1|01\.|1\.)")
                            intro_buf = []
                            for idx_l, ln in enumerate(ch1_lines[:50]):
                                if idx_l > 2 and ch1_pat.match(ln):
                                    break
                                intro_buf.append(ln)
                                if "立意：" in ln or "立意:" in ln or "推奖章" in ln:
                                    break
                            cand = deobfuscate_haitang_pinyin("\n".join(intro_buf).strip())
                            if len(cand) > len(full_desc_cn or "") + 30:
                                full_desc_cn = cand[:2200]
            except Exception:
                pass

    tags_cn = detect_haitang_tags(item["title_cn"], full_desc_cn)
    tags_vi = [translate_haitang_tag(t) for t in tags_cn]
    tags_en = [translate_haitang_tag_en(t) for t in tags_cn]
    is_zg = 1 if "主攻" in tags_cn else 0
    is_hh = 1 if ("高H" in tags_cn or "双性" in tags_cn or "NP" in tags_cn) else 0
    is_cs = 1 if "穿书" in tags_cn else 0
    is_qt = 1 if ("快穿" in tags_cn or detect_is_quick_trans(item["title_cn"], tags_cn, full_desc_cn)) else 0
    is_bg = 1 if detect_is_bg_suspect(item["title_cn"], full_desc_cn) else 0

    full_desc_hv = to_hanviet(full_desc_cn) if full_desc_cn else ""
    author_hv = to_hanviet(author_cn)

    title_en = item.get("title_en") or ""
    full_desc_vi = item.get("full_desc_vi") or ""
    full_desc_en = item.get("full_desc_en") or ""
    short_desc_en = item.get("short_desc_en") or ""

    need_title_en = force or is_untranslated_text(title_en)
    need_en = (force or is_untranslated_text(full_desc_en)) and bool(full_desc_cn)
    need_vi = translate_vi and (force or is_untranslated_text(full_desc_vi)) and bool(full_desc_cn)

    if need_title_en or need_en or need_vi:
        with ThreadPoolExecutor(max_workers=3) as pool:
            f_ten = pool.submit(translate_free_google, item["title_cn"], "zh-CN", "en") if need_title_en else None
            f_en = pool.submit(translate_free_google, full_desc_cn, "zh-CN", "en") if need_en else None
            f_vi = pool.submit(translate_free_google, full_desc_cn, "zh-CN", "vi") if need_vi else None
            if f_ten:
                res_ten = f_ten.result()
                if res_ten and not is_untranslated_text(res_ten):
                    title_en = res_ten.strip()
            if f_en:
                res_en = f_en.result()
                if res_en and not is_untranslated_text(res_en):
                    full_desc_en = res_en
                    short_desc_en = res_en
            if f_vi:
                res_vi = f_vi.result()
                if res_vi and not is_untranslated_text(res_vi):
                    full_desc_vi = res_vi

    with db_lock:
        conn = get_db_connection()
        conn.execute("""
            UPDATE haitang_series SET
                title_en = ?,
                author_cn = ?, author_hv = ?,
                pub_date = ?, latest_chapter = ?,
                read_url = ?, chapter_count = ?,
                tags_cn_json = ?, tags_vi_json = ?, tags_en_json = ?,
                short_desc_en = ?,
                full_desc_cn = ?, full_desc_hv = ?,
                full_desc_vi = ?, full_desc_en = ?,
                is_zhugong = ?, is_high_h = ?,
                is_chuanshu = ?, is_quick_trans = ?,
                is_bg_suspect = ?, detail_fetched = 1,
                updated_at = ?
            WHERE book_id = ?
        """, (
            title_en,
            author_cn, author_hv,
            pub_date, latest_chapter,
            read_url, chapter_count,
            json.dumps(tags_cn, ensure_ascii=False),
            json.dumps(tags_vi, ensure_ascii=False),
            json.dumps(tags_en, ensure_ascii=False),
            short_desc_en,
            full_desc_cn, full_desc_hv,
            full_desc_vi, full_desc_en,
            is_zg, is_hh, is_cs, is_qt, is_bg,
            int(time.time()), book_id,
        ))
        conn.commit()
        conn.close()

    conn = get_db_connection()
    updated = dict(conn.execute("SELECT * FROM haitang_series WHERE book_id = ?", (book_id,)).fetchone())
    conn.close()
    return updated


def execute_git_sync(action: str) -> Tuple[bool, str]:
    try:
        if action == "push":
            dump_user_data_to_json()
            files_to_stage = [
                "scripts/haitang_tracker_server.py",
                "static/haitang_tracker/index.html",
                "CHAY_HAITANG_TRACKER.bat",
                "data/haitang_tracker.db",
                "data/haitang_user_data.json",
            ]
            existing_files = [f for f in files_to_stage if os.path.exists(os.path.join(BASE_DIR, f))]
            subprocess.run(["git", "add"] + existing_files, cwd=BASE_DIR, check=True)
            diff_res = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=BASE_DIR)
            if diff_res.returncode != 0:
                subprocess.run(
                    ["git", "commit", "-m", "sync: cập nhật dữ liệu Haitang Tracker qua Web UI"],
                    cwd=BASE_DIR,
                    check=True,
                )
            push_res = subprocess.run(
                ["git", "push", "origin", "main"],
                cwd=BASE_DIR,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            if push_res.returncode != 0:
                subprocess.run(["git", "pull", "--rebase", "origin", "main"], cwd=BASE_DIR, check=True)
                subprocess.run(["git", "push", "origin", "main"], cwd=BASE_DIR, check=True)
            return True, "Đã ĐẨY dữ liệu Haitang Tracker lên GitHub thành công!"
        elif action == "pull":
            pull_res = subprocess.run(
                ["git", "pull", "origin", "main"],
                cwd=BASE_DIR,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            if pull_res.returncode != 0:
                return False, f"Lỗi kéo từ GitHub: {pull_res.stderr or pull_res.stdout}"
            sync_user_data_from_json()
            return True, "Đã KÉO và đồng bộ dữ liệu Haitang Tracker từ GitHub!"
        return False, "Hành động không hợp lệ."
    except Exception as e:
        return False, str(e)


EN_TL_DOMAINS = (
    "novelupdates.com",
    "foxaholic.com",
    "chrysanthemumgarden.com",
    "cgtranslations.me",
    "dummy-novels.com",
    "dummynovels.com",
    "exiledrebelsscanlations.com",
    "blackbox-tl.com",
    "betwixtedbutterfly.com",
    "secondlifetranslations.com",
    "kktranslates.home.blog",
    "knoxt.space",
    "peachblossomcodex.com",
    "isotls.com",
    "shubaow",
    "wattpad.com",
    "archiveofourown.org",
    "webnovel.com",
    "novelbin",
    "readnovelfull",
    "boxnovel",
    "lightnovelpub",
    "wordpress.com",
    "carrd.co",
)


def extract_core_cn_title(title_cn: str) -> str:
    t = (title_cn or "").strip()
    t = re.sub(r"【[^】]*】", "", t)
    t = re.sub(r"\[[^\]]*\]", "", t)
    t = re.sub(r"〔[^〕]*〕", "", t)
    tag_pat = (
        r"H|h|肉|高H|NP|np|ABO|1v1|1V1|主攻|主受|总攻|總攻|总受|總受|"
        r"双性|雙性|生子|穿书|穿書|快穿|完结|完結|番外|调教|調教|"
        r"校园|校園|父女|现代|現代|古代|末世|系统|系統|兽人|獸人|人外"
    )
    t = re.sub(rf"（[^）]*(?:{tag_pat})[^）]*）", "", t)
    t = re.sub(rf"\([^)]*(?:{tag_pat})[^)]*\)", "", t)
    t = t.strip(" _-《》[]()（）")
    return t or (title_cn or "").strip()


def _search_novelupdates_direct(core_title: str, profile: str) -> Optional[Tuple[str, str, str]]:
    """Tra trực tiếp trên NovelUpdates Series Finder (hỗ trợ cả truyện 18+ / 18.foxaholic)."""
    try:
        resp = cf_requests.get(
            "https://www.novelupdates.com/series-finder/",
            params={"sf": "1", "sh": core_title},
            impersonate=profile,
            timeout=15,
        )
        if resp.status_code != 200:
            return None
        soup = BeautifulSoup(resp.content.decode("utf-8", errors="replace"), "lxml")
        for a_el in soup.select(".search_title a"):
            href = (a_el.get("href") or "").strip()
            r_title = a_el.get_text(" ", strip=True)
            if href and "/series/" in href:
                return "translated", href, f"[NU] {r_title}"[:140]
    except Exception:
        return None
    return None


def check_en_translation_remote(title_cn: str) -> Tuple[str, str, str]:
    """
    Dò xem truyện đã có bản dịch tiếng Anh trên NovelUpdates / Foxaholic / ChrysanthemumGarden... hay chưa.
    Ưu tiên tra trực tiếp NovelUpdates Series Finder (tránh bị Bing lọc truyện 18+),
    sau đó mới fallback sang Bing Search.
    Trả về: (en_trans_status, en_trans_url, en_trans_note)
    """
    core_title = extract_core_cn_title(title_cn)
    if not core_title or len(core_title) < 2:
        return "unknown", "", "Title too short to check"

    global _profile_idx
    profile = IMPERSONATE_PROFILES[_profile_idx % len(IMPERSONATE_PROFILES)]
    _profile_idx += 1

    # 1. Direct NovelUpdates Series Finder (bắt chuẩn các bộ 18.foxaholic / H nặng mà Bing hay ẩn)
    nu_hit = _search_novelupdates_direct(core_title, profile)
    if nu_hit:
        return nu_hit

    # 2. Fallback Bing Search cho các trang ngoài NU (chỉ nhận kết quả khớp domain dịch EN)
    query = f'"{core_title}" (novelupdates OR foxaholic)'
    try:
        resp = cf_requests.get(
            "https://www.bing.com/search",
            params={"q": query},
            impersonate=profile,
            timeout=15,
        )
        if resp.status_code != 200:
            return "unknown", "", f"Search HTTP {resp.status_code}"

        soup = BeautifulSoup(resp.content.decode("utf-8", errors="replace"), "lxml")
        results = soup.select("li.b_algo")
        for res in results[:8]:
            a_el = res.select_one("h2 a")
            if not a_el:
                continue
            r_title = a_el.get_text(" ", strip=True)
            href = (a_el.get("href") or "").strip()
            cite_el = res.select_one("cite")
            cite_txt = cite_el.get_text(" ", strip=True) if cite_el else ""

            check_target = f"{href} {cite_txt}".lower()
            if any(dom in check_target for dom in EN_TL_DOMAINS):
                if any(bad in check_target for bad in ("/stag/", "/genre/", "/tag/", "series-finder")):
                    continue
                return "translated", href, r_title[:140]

        return "untranslated", "", "No EN translation found on NovelUpdates"
    except Exception as e:
        return "unknown", "", f"Check error: {str(e)[:80]}"


async def api_haitang_check_en(request):
    body = await request.json()
    book_ids = [str(x).strip() for x in (body.get("book_ids") or []) if str(x).strip()][:25]
    force = bool(body.get("force", False))
    if not book_ids:
        return JSONResponse({"ok": True, "items": {}})

    def _run_checks():
        conn = get_db_connection()
        cur = conn.cursor()
        placeholders = ",".join("?" for _ in book_ids)
        rows = cur.execute(
            f"SELECT book_id, title_cn, en_trans_status, en_trans_url, en_trans_note FROM haitang_series WHERE book_id IN ({placeholders})",
            tuple(book_ids),
        ).fetchall()
        conn.close()

        results = {}
        for r in rows:
            bid = r["book_id"]
            if not force and r["en_trans_status"] in ("translated", "untranslated"):
                results[bid] = {
                    "en_trans_status": r["en_trans_status"],
                    "en_trans_url": r["en_trans_url"] or "",
                    "en_trans_note": r["en_trans_note"] or "",
                }
                continue

            st, url, note = check_en_translation_remote(r["title_cn"])
            with db_lock:
                c2 = get_db_connection()
                c2.execute(
                    "UPDATE haitang_series SET en_trans_status = ?, en_trans_url = ?, en_trans_note = ?, updated_at = ? WHERE book_id = ?",
                    (st, url, note, int(time.time()), bid),
                )
                c2.commit()
                c2.close()
            results[bid] = {
                "en_trans_status": st,
                "en_trans_url": url,
                "en_trans_note": note,
            }
            time.sleep(0.55)
        return results

    results = await asyncio.to_thread(_run_checks)
    return JSONResponse({"ok": True, "items": results})


async def api_haitang_update_en_status(request):
    body = await request.json()
    book_id = str(body.get("book_id") or "").strip()
    en_status = str(body.get("en_trans_status") or "").strip()
    en_url = str(body.get("en_trans_url") or "").strip()
    if not book_id or en_status not in ("unknown", "untranslated", "translated"):
        return JSONResponse({"error": "Invalid parameters"}, status_code=400)

    note = "Manually marked" if en_status != "unknown" else ""
    with db_lock:
        conn = get_db_connection()
        conn.execute(
            "UPDATE haitang_series SET en_trans_status = ?, en_trans_url = COALESCE(NULLIF(?, ''), en_trans_url), en_trans_note = ?, updated_at = ? WHERE book_id = ?",
            (en_status, en_url, note, int(time.time()), book_id),
        )
        conn.commit()
        conn.close()
    return JSONResponse({"ok": True, "book_id": book_id, "en_trans_status": en_status})


# ==============================================================================
# API ENDPOINTS
# ==============================================================================

async def api_haitang_list_series(request):
    qp = request.query_params
    tab = qp.get("tab", "unread")
    page = max(1, int(qp.get("page", "1") or "1"))
    per_page = max(5, min(100, int(qp.get("per_page", "25") or "25")))
    search = qp.get("q", "").strip()
    tag_filter = qp.get("tag", "").strip()
    en_filter = qp.get("en_filter", "").strip()
    sort_by = qp.get("sort", "fixed_asc")

    def _toggle(param_name: str, setting_key: str, default_val: str) -> bool:
        val = qp.get(param_name)
        if val is not None:
            res = val == "1"
            set_setting(setting_key, "1" if res else "0")
            return res
        return get_setting(setting_key, default_val) == "1"

    only_zg = _toggle("only_zg", "only_zhugong", "0")
    only_hh = _toggle("only_hh", "only_high_h", "0")
    only_cs = _toggle("only_cs", "only_chuanshu", "0")
    only_full = _toggle("only_full", "only_full", "0")
    hide_qt = _toggle("hide_qt", "hide_quick_trans", "0")
    hide_bg = _toggle("hide_bg", "hide_bg", "1")
    hide_ff = _toggle("hide_ff", "hide_fanfic", "1")

    excluded_tags_raw = get_setting("excluded_tags", "[]")
    try:
        excluded_tags = json.loads(excluded_tags_raw)
    except Exception:
        excluded_tags = []

    local_filter_clauses = []
    local_filter_params = []

    if only_zg:
        local_filter_clauses.append("is_zhugong = 1")
    if only_hh:
        local_filter_clauses.append("is_high_h = 1")
    if only_cs:
        local_filter_clauses.append("is_chuanshu = 1")
    if only_full:
        local_filter_clauses.append("status_badge = '全本'")
    if hide_qt:
        local_filter_clauses.append("is_quick_trans = 0")
    if hide_bg:
        local_filter_clauses.append("is_bg_suspect = 0")
    if hide_ff:
        local_filter_clauses.append("is_fanfic = 0")
    if excluded_tags:
        for ex_tag in excluded_tags:
            local_filter_clauses.append("tags_cn_json NOT LIKE ? AND tags_vi_json NOT LIKE ?")
            local_filter_params.extend([f'%"{ex_tag}"%', f'%"{ex_tag}"%'])

    where_clauses = []
    params = []

    if tab == "unread":
        where_clauses.append("status = 'unread'")
    elif tab == "new":
        where_clauses.append("is_new = 1 AND status != 'blacklist'")
    elif tab == "read":
        where_clauses.append("status = 'read'")
    elif tab == "blacklist":
        where_clauses.append("status = 'blacklist'")
    elif tab == "bookmark":
        where_clauses.append("status = 'bookmark'")

    if tab in ("unread", "new", "all"):
        where_clauses.extend(local_filter_clauses)
        params.extend(local_filter_params)

    if search:
        where_clauses.append(
            "(title_cn LIKE ? OR title_en LIKE ? OR title_hv LIKE ? OR title_vi LIKE ? "
            "OR author_cn LIKE ? OR author_hv LIKE ? "
            "OR short_desc_cn LIKE ? OR short_desc_en LIKE ? OR full_desc_cn LIKE ? OR full_desc_en LIKE ?)"
        )
        like_q = f"%{search}%"
        params.extend([like_q] * 10)

    if tag_filter:
        where_clauses.append("(tags_cn_json LIKE ? OR tags_en_json LIKE ? OR tags_vi_json LIKE ?)")
        params.extend([f'%"{tag_filter}"%', f'%"{tag_filter}"%', f'%"{tag_filter}"%'])

    if en_filter == "untranslated":
        where_clauses.append("en_trans_status = 'untranslated'")
    elif en_filter == "not_translated":
        where_clauses.append("(en_trans_status IS NULL OR en_trans_status != 'translated')")
    elif en_filter == "translated":
        where_clauses.append("en_trans_status = 'translated'")
    elif en_filter == "unknown":
        where_clauses.append("(en_trans_status IS NULL OR en_trans_status = '' OR en_trans_status = 'unknown')")

    where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

    order_map = {
        "fixed_asc": "fixed_order ASC",
        "fixed_desc": "fixed_order DESC",
        "chapters_desc": "chapter_count DESC, fixed_order ASC",
        "pub_desc": "pub_date DESC, fixed_order ASC",
    }
    order_sql = order_map.get(sort_by, "fixed_order ASC")

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(f"SELECT COUNT(*) as total FROM haitang_series {where_sql}", params)
    total_filtered = cur.fetchone()["total"]

    offset = (page - 1) * per_page
    cur.execute(
        f"SELECT * FROM haitang_series {where_sql} ORDER BY {order_sql} LIMIT ? OFFSET ?",
        params + [per_page, offset],
    )
    rows = [dict(r) for r in cur.fetchall()]
    for r in rows:
        try:
            r["tags_cn"] = json.loads(r.get("tags_cn_json") or "[]")
            r["tags_vi"] = json.loads(r.get("tags_vi_json") or "[]")
            t_en = json.loads(r.get("tags_en_json") or "[]")
            r["tags_en"] = t_en if t_en else [translate_haitang_tag_en(t) for t in r["tags_cn"]]
        except Exception:
            r["tags_cn"] = []
            r["tags_vi"] = []
            r["tags_en"] = []

    lf_sql = (" AND " + " AND ".join(local_filter_clauses)) if local_filter_clauses else ""
    cur.execute(f"SELECT COUNT(*) as c FROM haitang_series WHERE status = 'unread' {lf_sql}", local_filter_params)
    unread_count = cur.fetchone()["c"]

    cur.execute("""
        SELECT
            SUM(CASE WHEN status = 'read' THEN 1 ELSE 0 END) as read_count,
            SUM(CASE WHEN status = 'blacklist' THEN 1 ELSE 0 END) as blacklist_count,
            SUM(CASE WHEN status = 'bookmark' THEN 1 ELSE 0 END) as bookmark_count,
            SUM(CASE WHEN is_zhugong = 1 AND is_bg_suspect = 0 THEN 1 ELSE 0 END) as zg_total,
            SUM(CASE WHEN is_high_h = 1 AND is_bg_suspect = 0 THEN 1 ELSE 0 END) as hh_total,
            SUM(CASE WHEN is_chuanshu = 1 AND is_bg_suspect = 0 THEN 1 ELSE 0 END) as cs_total,
            SUM(CASE WHEN is_bg_suspect = 1 THEN 1 ELSE 0 END) as bg_total,
            SUM(CASE WHEN en_trans_status = 'untranslated' AND is_bg_suspect = 0 THEN 1 ELSE 0 END) as untranslated_total,
            SUM(CASE WHEN en_trans_status = 'translated' AND is_bg_suspect = 0 THEN 1 ELSE 0 END) as translated_total,
            COUNT(*) as all_raw_count
        FROM haitang_series
    """)
    stat_row = dict(cur.fetchone())
    conn.close()

    total_pages = max(1, (total_filtered + per_page - 1) // per_page)
    return JSONResponse({
        "items": rows,
        "page": page,
        "per_page": per_page,
        "total_items": total_filtered,
        "total_pages": total_pages,
        "counts": {
            "unread": unread_count or 0,
            "read": stat_row.get("read_count") or 0,
            "blacklist": stat_row.get("blacklist_count") or 0,
            "bookmark": stat_row.get("bookmark_count") or 0,
            "all_raw": stat_row.get("all_raw_count") or 0,
            "zg_total": stat_row.get("zg_total") or 0,
            "hh_total": stat_row.get("hh_total") or 0,
            "cs_total": stat_row.get("cs_total") or 0,
            "bg_total": stat_row.get("bg_total") or 0,
            "untranslated_total": stat_row.get("untranslated_total") or 0,
            "translated_total": stat_row.get("translated_total") or 0,
        },
        "filters": {
            "only_zhugong": only_zg,
            "only_high_h": only_hh,
            "only_chuanshu": only_cs,
            "only_full": only_full,
            "hide_quick_trans": hide_qt,
            "hide_bg": hide_bg,
            "hide_fanfic": hide_ff,
            "excluded_tags": excluded_tags,
        },
        "sync_state": sync_state,
        "bookmarked_order": int(get_setting("bookmarked_order", "0") or "0"),
    })


async def api_haitang_detail(request):
    book_id = request.query_params.get("book_id", "").strip()
    translate_vi = request.query_params.get("tr", "1") == "1"
    force = request.query_params.get("force", "0") == "1"
    if not book_id:
        return JSONResponse({"error": "Thiếu book_id"}, status_code=400)
    try:
        item = await asyncio.to_thread(fetch_and_cache_haitang_detail, book_id, translate_vi, force)
        if not item:
            return JSONResponse({"error": "Không tìm thấy truyện"}, status_code=404)
        item["tags_cn"] = json.loads(item.get("tags_cn_json") or "[]")
        item["tags_vi"] = json.loads(item.get("tags_vi_json") or "[]")
        t_en = json.loads(item.get("tags_en_json") or "[]")
        item["tags_en"] = t_en if t_en else [translate_haitang_tag_en(t) for t in item["tags_cn"]]
        return JSONResponse({"ok": True, "item": item})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


async def api_haitang_batch_meta(request):
    body = await request.json()
    book_ids = [str(x).strip() for x in (body.get("book_ids") or []) if str(x).strip()][:25]
    if not book_ids:
        return JSONResponse({"ok": True, "items": {}})

    def _run_batch():
        def _fetch_one(bid: str):
            try:
                return bid, fetch_and_cache_haitang_detail(bid, translate_vi=False)
            except Exception:
                return bid, None

        results = {}
        with ThreadPoolExecutor(max_workers=5) as pool:
            for bid, item in pool.map(_fetch_one, book_ids):
                if item:
                    t_cn = json.loads(item.get("tags_cn_json") or "[]")
                    t_en = json.loads(item.get("tags_en_json") or "[]")
                    results[bid] = {
                        "book_id": bid,
                        "title_en": item.get("title_en") or "",
                        "short_desc_en": item.get("full_desc_en") or item.get("short_desc_en") or "",
                        "full_desc_en": item.get("full_desc_en") or "",
                        "author_cn": item.get("author_cn") or "",
                        "author_hv": item.get("author_hv") or "",
                        "pub_date": item.get("pub_date") or "",
                        "latest_chapter": item.get("latest_chapter") or "",
                        "read_url": item.get("read_url") or item.get("url") or "",
                        "chapter_count": item.get("chapter_count") or 0,
                        "tags_cn": t_cn,
                        "tags_vi": json.loads(item.get("tags_vi_json") or "[]"),
                        "tags_en": t_en if t_en else [translate_haitang_tag_en(t) for t in t_cn],
                        "is_zhugong": item.get("is_zhugong") or 0,
                        "is_high_h": item.get("is_high_h") or 0,
                        "is_chuanshu": item.get("is_chuanshu") or 0,
                        "is_quick_trans": item.get("is_quick_trans") or 0,
                        "is_bg_suspect": item.get("is_bg_suspect") or 0,
                    }
        return results

    results = await asyncio.to_thread(_run_batch)
    return JSONResponse({"ok": True, "items": results})


async def api_haitang_update_status(request):
    body = await request.json()
    book_id = str(body.get("book_id") or "").strip()
    new_status = body.get("status")
    if not book_id or new_status not in ("unread", "read", "blacklist", "bookmark"):
        return JSONResponse({"error": "Tham số không hợp lệ"}, status_code=400)

    with db_lock:
        conn = get_db_connection()
        conn.execute(
            "UPDATE haitang_series SET status = ?, is_new = 0, updated_at = ? WHERE book_id = ?",
            (new_status, int(time.time()), book_id),
        )
        conn.commit()
        conn.close()
    dump_user_data_to_json()
    return JSONResponse({"ok": True, "book_id": book_id, "status": new_status})


async def api_haitang_bookmark(request):
    body = await request.json()
    fixed_order = int(body.get("fixed_order", 0) or 0)
    set_setting("bookmarked_order", str(fixed_order))
    dump_user_data_to_json()
    return JSONResponse({"ok": True, "bookmarked_order": fixed_order})


async def api_haitang_jump_bookmark(request):
    qp = request.query_params
    per_page = max(5, min(100, int(qp.get("per_page", "25") or "25")))
    bookmarked_order = int(get_setting("bookmarked_order", "0") or "0")
    if bookmarked_order <= 0:
        return JSONResponse({"ok": False, "message": "Chưa có vị trí nào được đánh dấu."})

    clauses = ["status = 'unread'", "fixed_order <= ?"]
    if get_setting("only_zhugong", "0") == "1":
        clauses.append("is_zhugong = 1")
    if get_setting("only_high_h", "0") == "1":
        clauses.append("is_high_h = 1")
    if get_setting("only_chuanshu", "0") == "1":
        clauses.append("is_chuanshu = 1")
    if get_setting("hide_quick_trans", "0") == "1":
        clauses.append("is_quick_trans = 0")
    if get_setting("hide_bg", "1") == "1":
        clauses.append("is_bg_suspect = 0")

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(*) as pos FROM haitang_series WHERE {' AND '.join(clauses)}", (bookmarked_order,))
    pos = cur.fetchone()["pos"] or 1
    conn.close()
    target_page = max(1, (pos + per_page - 1) // per_page)
    return JSONResponse({"ok": True, "bookmarked_order": bookmarked_order, "target_page": target_page})


async def api_haitang_trigger_sync(request):
    try:
        body = await request.json()
    except Exception:
        body = {}
    mode = body.get("mode", "full")
    max_pages = int(body.get("max_pages", 100) or 100)
    if sync_state["is_syncing"]:
        return JSONResponse({"ok": False, "message": "Sync already in progress..."}, status_code=409)

    if mode == "senhuang":
        threading.Thread(
            target=run_senhuang_sync,
            kwargs={"max_pages": max_pages},
            daemon=True,
        ).start()
        return JSONResponse({"ok": True, "mode": mode})

    threading.Thread(
        target=run_haitang_sync,
        kwargs={"max_pages": max_pages, "mode": mode},
        daemon=True,
    ).start()
    return JSONResponse({"ok": True, "mode": mode})


async def api_haitang_remote_search(request):
    try:
        body = await request.json()
    except Exception:
        body = {}
    keyword = str(body.get("keyword") or "").strip()
    if not keyword:
        return JSONResponse({"ok": False, "error": "Vui lòng nhập từ khóa tiếng Trung (VD: 主攻, ABO, 吐泡泡...)"}, status_code=400)
    try:
        items = await asyncio.to_thread(fetch_haitang_remote_search, keyword)
        added = upsert_haitang_batch(items, mark_as_new=True)
        return JSONResponse({
            "ok": True,
            "keyword": keyword,
            "found": len(items),
            "added": len(added),
            "message": f"Tìm thấy {len(items)} bộ cho '{keyword}', đã thêm mới {len(added)} bộ vào kho!",
        })
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=500)


async def api_haitang_sync_status(request):
    return JSONResponse({
        "sync_state": sync_state,
        "last_sync_at": int(get_setting("last_sync_at", "0") or "0"),
        "target_url": get_setting("target_url", DEFAULT_HAITANG_URL),
    })


async def api_haitang_settings(request):
    if request.method == "GET":
        return JSONResponse({
            "target_url": get_setting("target_url", DEFAULT_HAITANG_URL),
            "excluded_tags": json.loads(get_setting("excluded_tags", "[]") or "[]"),
            "only_zhugong": get_setting("only_zhugong", "0") == "1",
            "only_high_h": get_setting("only_high_h", "0") == "1",
            "only_chuanshu": get_setting("only_chuanshu", "0") == "1",
            "hide_quick_trans": get_setting("hide_quick_trans", "0") == "1",
            "hide_bg": get_setting("hide_bg", "1") == "1",
            "bookmarked_order": int(get_setting("bookmarked_order", "0") or "0"),
        })
    body = await request.json()
    if "target_url" in body and body["target_url"].strip():
        set_setting("target_url", body["target_url"].strip())
    if "excluded_tags" in body and isinstance(body["excluded_tags"], list):
        set_setting("excluded_tags", json.dumps(body["excluded_tags"], ensure_ascii=False))
    return JSONResponse({"ok": True})


async def api_haitang_git_sync(request):
    try:
        body = await request.json()
    except Exception:
        body = {}
    action = body.get("action", "push")
    ok, msg = await asyncio.to_thread(execute_git_sync, action)
    return JSONResponse({"ok": ok, "message": msg}, status_code=200 if ok else 500)


async def haitang_index_page(request):
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


async def haitang_manifest(request):
    return FileResponse(
        os.path.join(STATIC_DIR, "manifest.json"),
        media_type="application/manifest+json",
    )


async def haitang_apple_icon(request):
    return FileResponse(
        os.path.join(STATIC_DIR, "apple-touch-icon.png"),
        media_type="image/png",
    )


def get_local_lan_ip() -> str:
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def start_background_sync_if_needed():
    if get_setting("initial_sync_done", "0") == "0":
        threading.Thread(
            target=run_haitang_sync,
            kwargs={"max_pages": 100, "mode": "full"},
            daemon=True,
        ).start()


init_db()

routes = [
    Route("/", haitang_index_page),
    Route("/haitang", haitang_index_page),
    Route("/manifest.json", haitang_manifest),
    Route("/apple-touch-icon.png", haitang_apple_icon),
    Route("/apple-touch-icon-precomposed.png", haitang_apple_icon),
    Route("/api/haitang/series", api_haitang_list_series, methods=["GET"]),
    Route("/api/haitang/detail", api_haitang_detail, methods=["GET"]),
    Route("/api/haitang/batch-meta", api_haitang_batch_meta, methods=["POST"]),
    Route("/api/haitang/check-en", api_haitang_check_en, methods=["POST"]),
    Route("/api/haitang/en-status", api_haitang_update_en_status, methods=["POST"]),
    Route("/api/haitang/status", api_haitang_update_status, methods=["POST"]),
    Route("/api/haitang/bookmark", api_haitang_bookmark, methods=["POST"]),
    Route("/api/haitang/jump-bookmark", api_haitang_jump_bookmark, methods=["GET"]),
    Route("/api/haitang/sync", api_haitang_trigger_sync, methods=["POST"]),
    Route("/api/haitang/remote-search", api_haitang_remote_search, methods=["POST"]),
    Route("/api/haitang/sync-status", api_haitang_sync_status, methods=["GET"]),
    Route("/api/haitang/settings", api_haitang_settings, methods=["GET", "POST"]),
    Route("/api/haitang/git-sync", api_haitang_git_sync, methods=["POST"]),
    Mount("/static/haitang", StaticFiles(directory=STATIC_DIR), name="static_haitang"),
]

app = Starlette(
    debug=False,
    routes=routes,
    middleware=[Middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])],
)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", type=str, default=os.environ.get("HAITANG_HOST", "0.0.0.0"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("HAITANG_PORT", 8689)))
    args = parser.parse_args()
    start_background_sync_if_needed()
    lan_ip = get_local_lan_ip()
    print(f"🌺 Haitang BL Tracker (PC):     http://localhost:{args.port}")
    print(f"📱 Haitang BL Tracker (iPhone): http://{lan_ip}:{args.port}")
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")
