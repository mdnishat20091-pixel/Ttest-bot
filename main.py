import requests, time, json, os, sqlite3, uuid, threading, random, re, html, copy
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urljoin
import secrets
try:
    from flask import Flask, request, jsonify
except ImportError:  # Reseller API stays OFF if Flask is not installed
    Flask = request = jsonify = None

# ═══════════════════════ CONFIG ═══════════════════════
TOKEN = os.environ.get("BOT_TOKEN", "8880142216:AAGu5sY7f9KjMtJfZ5Bhdp0bvF5VpBXBx3U")
BASE_URL = f"https://api.telegram.org/bot{TOKEN}"
FILE_URL = f"https://api.telegram.org/file/bot{TOKEN}/"
OWNER_ID = 6286208795
BOT_USERNAME = "@Bkgjgsubot"
DATA_DIR = os.environ.get("DATA_DIR", ".")  # set to the Railway Volume mount path (e.g. /data) to keep data across deploys
try:
    os.makedirs(DATA_DIR, exist_ok=True)
except Exception:
    pass
DB_FILE = os.path.join(DATA_DIR, "bot_data.json")
SQLITE_FILE = os.path.join(DATA_DIR, "bot_data.db")
USERS_LIST_FILE = os.path.join(DATA_DIR, "users_list.json")

PEM = {
    "ok": '<tg-emoji emoji-id="5352694861990501856">✅</tg-emoji>',
    "no": '<tg-emoji emoji-id="5420130255174145507">❌</tg-emoji>',
    "warn": '<tg-emoji emoji-id="5336944168944047463">⚠️</tg-emoji>',
    "admin": '<tg-emoji emoji-id="5353032893096567467">📊</tg-emoji>',
    "user": '<tg-emoji emoji-id="5352861489541714456">👤</tg-emoji>',
    "file": '<tg-emoji emoji-id="5352721946054268944">📁</tg-emoji>',
    "rocket": '<tg-emoji emoji-id="5352597830089347330">🚀</tg-emoji>',
    "graph": '<tg-emoji emoji-id="5352877703043258544">📊</tg-emoji>',
    "money": '<tg-emoji emoji-id="5348469219761626211">💸</tg-emoji>',
    "msg": '<tg-emoji emoji-id="5337302974806922068">💬</tg-emoji>',
    "gear": '<tg-emoji emoji-id="5420155432272438703">⚙️</tg-emoji>',
    "link": '<tg-emoji emoji-id="5420517437885943844">🔗</tg-emoji>',
    "upload": '<tg-emoji emoji-id="5353001161878182134">📤</tg-emoji>',
    "lock": '<tg-emoji emoji-id="5353022963132174959">🔐</tg-emoji>',
    "phone": '<tg-emoji emoji-id="5337132498965010628">📱</tg-emoji>',
    "num": '<tg-emoji emoji-id="5352862640592949843">🔢</tg-emoji>',
    "pin": '<tg-emoji emoji-id="5352922460897452503">📍</tg-emoji>',
    "star": '<tg-emoji emoji-id="5352552689983067014">✨</tg-emoji>',
    "hi": '<tg-emoji emoji-id="5353027129250453493">👋</tg-emoji>',
}

GLOBAL_BODY_EMOJIS = {
    "➖": "5870818207383686839", "🚫": "5334807341109908955", "😒": "5334763399299506604",
    "🖥": "5334880948259427772", "🌐": "5334590977837403844", "🌟": "5337102391244263212",
    "🕓": "5336983442125001376", "⌛": "5337172996211648018", "💬": "5337302974806922068",
    "🔐": "5337255927735163754", "🍏": "5337132498965010628", "❔": "5336850036145823599",
    "⚠️": "5336944168944047463", "🔥": "5337267511261960341", "💸": "5348469219761626211",
    "📊": "5353032893096567467", "🔢": "5352862640592949843", "👤": "5352861489541714456",
    "📁": "5352721946054268944", "🚀": "5352597830089347330", "💎": "5352838545826420397",
    "📍": "5352922460897452503", "👋": "5353027129250453493", "✅": "5352694861990501856",
    "1️⃣": "5352651766288652742", "2️⃣": "5355186458418257716", "3️⃣": "5352867219028091093",
    "4️⃣": "5352566657216714037", "5️⃣": "5353086880835474989", "6️⃣": "5354859211975071385",
    "7️⃣": "5352859127309707652", "8️⃣": "5352957533600389988", "9️⃣": "5353060913463204207",
    "🔤": "5352727417842606016", "📣": "5352980533150259581", "📤": "5353001161878182134",
    "✨": "5352552689983067014", "🔹": "5352638632278660622", "🎙": "5355102594886833928",
    "💴": "5352985330628730418", "📅": "5352585194295564660", "📴": "5352974971167611327",
    "✏️": "5395444784611480792", "📱": "5337132498965010628", "🔗": "5420517437885943844",
    "❌": "5420130255174145507", "⚙️": "5420155432272438703", "🫂": "5420145051336485498",
    "➕": "5420323438508155202", "🗑": "5422557736330106570", "🎁": "5420396762189831222",
    "➤": "5420618897898381296", "🏢": "5420156334215565595", "💳": "5190899075968441286",
    "📝": "5192739271886282680", "🛡": "5190447043545438788", "🤝": "5192805934073685937",
    "💰": "5190576863226933563", "👀": "5190645917711114179", "🕹": "5193100774988617665",
    "🟢": "5192812028632274956", "🧪": "5190781475468915802", "🎨": "5190751148704833975",
    "📂": "5257969839313526622", "🌍": "5780471598922337683", "📌": "5318986077455795572",
    "📢": "5789428375261023681", "🆔": "5352862640592949843", "📈": "5352877703043258544",
    "🔔": "5352980533150259581", "🏦": "5348469219761626211", "🧾": "5192739271886282680",
    "🔍": "5463352748751753567", "🔑": "5197288647275071607",
}

DEFAULT_CUSTOM_MESSAGES = {
    "start": {"text": "╔════════════════════╗\n      🌟 <b>WELCOME</b> 🌟\n╚════════════════════╝\n\n👋 <b>Welcome to our Number & OTP Service!</b>\n\n🚀 Fast access to available numbers\n📩 Reliable OTP receiving system\n🛡️ Simple & secure user experience\n\n━━━━━━━━━━━━━━━━━━━━\n✨ <i>Choose an option below to get started.</i>\n━━━━━━━━━━━━━━━━━━━━", "buttons": []},
    "get_number": {"text": f"{PEM['pin']} Select a service:", "buttons": []},
    "select_country": {"text": "📌 Select a country for {service}:", "buttons": []},
    "search_number": {"text": "🔍 <b>SEARCH NUMBER</b>\n\nEnter 3-9 digits to search for a number.", "buttons": []},
    "traffic": {"text": f"{PEM['graph']} <b>Traffic Overview</b>", "buttons": []},
    "withdrawal": {"text": "💸 <b>CASH OUT</b>\n\n💰 Balance: {bal}৳\n📩 Total OTPs: {total_otp}\n\n🔐 Minimum: {min_w}৳\n\n━━━━━━━━━━━━━━━━━━━━\n⚡ Choose your payment method below.", "buttons": []},
    "support": {"text": f"{PEM['msg']} Contact us for any help:", "buttons": []},
}

# ═══════════════════════ SQLITE ═══════════════════════
_db_local = threading.local()
_db_lock = threading.RLock()
_user_cache = {}
_USER_CACHE_MAX = 2000
_ban_cache = {}


def _conn():
    if not hasattr(_db_local, "conn"):
        _db_local.conn = sqlite3.connect(SQLITE_FILE, check_same_thread=False, timeout=30)
        _db_local.conn.row_factory = sqlite3.Row
        _db_local.conn.execute("PRAGMA journal_mode=WAL")
        _db_local.conn.execute("PRAGMA synchronous=NORMAL")
    return _db_local.conn


def init_db():
    with _db_lock:
        c = _conn()
        c.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                balance REAL NOT NULL DEFAULT 0.0,
                total_otps INTEGER NOT NULL DEFAULT 0,
                banned INTEGER NOT NULL DEFAULT 0,
                verified INTEGER NOT NULL DEFAULT 0,
                display_name TEXT,
                username TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE INDEX IF NOT EXISTS idx_users_banned ON users(banned);
        """)
        c.commit()


def get_user(user_id):
    uid = int(user_id)
    if uid in _user_cache:
        return _user_cache[uid]
    with _db_lock:
        row = _conn().execute("SELECT * FROM users WHERE user_id = ?", (uid,)).fetchone()
        if row:
            data = dict(row)
            data["banned"] = bool(data["banned"])
            data["verified"] = bool(data["verified"])
        else:
            _conn().execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (uid,))
            _conn().commit()
            data = {"user_id": uid, "balance": 0.0, "total_otps": 0, "banned": False,
                    "verified": False, "display_name": None, "username": None}
        if len(_user_cache) > _USER_CACHE_MAX:
            _user_cache.pop(next(iter(_user_cache)), None)
        _user_cache[uid] = data
        return data


def update_balance(user_id, amount):
    uid = int(user_id)
    with _db_lock:
        c = _conn()
        cur = c.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (float(amount), uid))
        if cur.rowcount == 0:
            c.execute("INSERT INTO users (user_id, balance) VALUES (?, ?)", (uid, float(amount)))
        c.commit()
        if uid in _user_cache:
            _user_cache[uid]["balance"] = _user_cache[uid].get("balance", 0.0) + float(amount)


def increment_field(user_id, field, amount=1):
    if field not in ("total_otps",):
        raise ValueError(f"Invalid field: {field}")
    uid = int(user_id)
    with _db_lock:
        c = _conn()
        cur = c.execute(f"UPDATE users SET {field} = {field} + ? WHERE user_id = ?", (amount, uid))
        if cur.rowcount == 0:
            c.execute("INSERT INTO users (user_id) VALUES (?)", (uid,))
            c.execute(f"UPDATE users SET {field} = {field} + ? WHERE user_id = ?", (amount, uid))
        c.commit()
        if uid in _user_cache:
            _user_cache[uid][field] = _user_cache[uid].get(field, 0) + amount


def is_user_banned_db(user_id):
    uid = int(user_id)
    if uid in _ban_cache and time.time() - _ban_cache[uid]["time"] < 60:
        return _ban_cache[uid]["banned"]
    with _db_lock:
        row = _conn().execute("SELECT banned FROM users WHERE user_id = ?", (uid,)).fetchone()
        banned = bool(row["banned"]) if row else False
    if len(_ban_cache) > _USER_CACHE_MAX:
        _ban_cache.pop(next(iter(_ban_cache)), None)
    _ban_cache[uid] = {"banned": banned, "time": time.time()}
    return banned


def set_user_banned(user_id, banned):
    uid = int(user_id)
    with _db_lock:
        c = _conn()
        cur = c.execute("UPDATE users SET banned = ? WHERE user_id = ?", (1 if banned else 0, uid))
        if cur.rowcount == 0:
            c.execute("INSERT INTO users (user_id, banned) VALUES (?, ?)", (uid, 1 if banned else 0))
        c.commit()
    _ban_cache[uid] = {"banned": banned, "time": time.time()}
    if uid in _user_cache:
        _user_cache[uid]["banned"] = banned


def cache_profile(user_id, name, username):
    uid = int(user_id)
    with _db_lock:
        c = _conn()
        cur = c.execute("UPDATE users SET display_name = ?, username = ? WHERE user_id = ?", (name, username, uid))
        if cur.rowcount == 0:
            c.execute("INSERT INTO users (user_id, display_name, username) VALUES (?, ?, ?)", (uid, name, username))
        c.commit()
        if uid in _user_cache:
            _user_cache[uid]["display_name"] = name
            _user_cache[uid]["username"] = username


def get_all_user_ids():
    with _db_lock:
        return [r["user_id"] for r in _conn().execute("SELECT user_id FROM users").fetchall()]


def import_from_dump(json_path):
    if not os.path.exists(json_path):
        return 0
    with open(json_path) as f:
        data = json.load(f)
    count = 0
    with _db_lock:
        c = _conn()
        for u in data:
            uid = u.get("user_id")
            if not uid:
                continue
            c.execute("""INSERT OR IGNORE INTO users
                (user_id, balance, total_otps, banned, verified, display_name, username)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (int(uid), float(u.get("balance", 0.0)), int(u.get("total_otps", 0)),
                 1 if u.get("banned") else 0, 1 if u.get("verified") else 0,
                 u.get("display_name"), u.get("username")))
            count += 1
        c.commit()
    os.rename(json_path, json_path + ".imported")
    return count


init_db()

# ═══════════════════════ SETTINGS ═══════════════════════
bot_settings = {
    "admins": [OWNER_ID],
    "panels": [],
    "fw_groups": [],
    "otp_link": "https://t.me/your_otp_group",
    "withdraw_on": True,
    "min_withdraw": 30.0,
    "otp_reward": 0.1,
    "cooldown": 10,
    "num_req": 3,
    "num_share": 1,
    "support_link": "https://t.me/your_support",
    "w_methods": ["bKash", "Nagad"],
    "w_group": "",
    "fj_on": False,
    "fj_channels": [],
    "stex_keys": [],
    "voltx_keys": [],
    "zenex_keys": [],
    "search_countries": [],
    "stex_services": {},
    "voltx_services": {},
    "zenex_services": {},
    "stex_auto": False,
    "voltx_auto": False,
    "zenex_auto": False,
    "voltx_search_countries": [],
    "zenex_search_countries": [],
    "hadi_keys": [],
    "hadi_auto": False,
    "hadi_ranges": {},
    "hadi_manual_ranges": {},
    "hadi_api_on": True,
    "fxr_keys": [],
    "fxr_auto": False,
    "fxr_ranges": {},
    "fxr_manual_ranges": {},
    "reseller_keys": {},
    "reseller_range_rewards": {},
    "premium_flags": {
        "1": {"char": "🇺🇸", "iso": "US", "name": "United States", "id": "5913463998522592692"},
        "880": {"char": "🇧🇩", "iso": "BD", "name": "Bangladesh", "id": "5911365056594973179"},
        "91": {"char": "🇮🇳", "iso": "IN", "name": "India", "id": "5913754823643107921"},
        "92": {"char": "🇵🇰", "iso": "PK", "name": "Pakistan", "id": "5913705895375672082"},
        "44": {"char": "🇬🇧", "iso": "GB", "name": "United Kingdom", "id": "5913443365499703513"},
    },
    "premium_apps": {
        "FACEBOOK": {"char": "🚫", "id": "5334807341109908955", "name": "Facebook"},
        "WHATSAPP": {"char": "🚫", "id": "5334759662677957452", "name": "WhatsApp"},
    },
    "custom_messages": copy.deepcopy(DEFAULT_CUSTOM_MESSAGES),
}

number_batches = {}
used_numbers_list = []
stex_assigned_numbers = {}
voltx_assigned_numbers = {}
zenex_assigned_numbers = {}
hadi_assigned_numbers = {}  # request_id(str) -> {"owner","number","key_idx","time"}
fxr_assigned_numbers = {}  # Fast X Reseller: request_id(str) -> {"owner","number","key_idx","time"}
api_otp_inbox = {}  # request_id(str) -> {"otp","number","service","message","time"} — filled for owner == "api:<key>"
assigned_number_rates = {}
assigned_number_services = {}  # clean_number -> service name (for traffic display)

STEX_BASE_URL = "https://api.2oo9.cloud/MXS47FLFX0U/tness/@public/api"
VOLTX_BASE_URL = "https://api.2oo9.cloud/MXS47FLFX0U/tnevs/@public/api"
ZENEX_BASE_URL = "https://api.zenexnetwork.com"
HADI_BASE_URL = "https://mknetworkbd.com/api/v3/public"
FXR_BASE_URL = "https://nishat-x-fast-production.up.railway.app/api/v1"  # Reseller API of the mabin.py bot

total_uploaded_stats = 0
total_assigned_stats = 0
processed_otps = OrderedDict()
recent_traffic = []
panel_sessions = {}
user_active_sessions = {}
user_states = {}
temp_data = {}
user_cooldowns = {}
pending_withdrawals = {}
all_known_users = set()


# ═══════════════════════ PERSISTENCE ═══════════════════════
_save_lock = threading.Lock()
_save_dirty = threading.Event()


def mark_dirty():
    _save_dirty.set()


def load_db():
    global bot_settings, number_batches, used_numbers_list, total_uploaded_stats
    global total_assigned_stats, recent_traffic, stex_assigned_numbers
    global voltx_assigned_numbers, zenex_assigned_numbers, hadi_assigned_numbers, fxr_assigned_numbers
    global processed_otps, assigned_number_rates, assigned_number_services
    if not os.path.exists(DB_FILE):
        return
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        for key, val in data.get("bot_settings", {}).items():
            if key == "custom_messages":
                for mk_key, mv in val.items():
                    bot_settings["custom_messages"][mk_key] = mv
            else:
                bot_settings[key] = val
        for mk_key, mv in DEFAULT_CUSTOM_MESSAGES.items():
            bot_settings["custom_messages"].setdefault(mk_key, mv)
        number_batches = data.get("number_batches", {})
        used_numbers_list = data.get("used_numbers_list", [])
        total_uploaded_stats = data.get("total_uploaded_stats", 0)
        total_assigned_stats = data.get("total_assigned_stats", 0)
        recent_traffic = data.get("recent_traffic", [])
        stex_assigned_numbers = data.get("stex_assigned_numbers", {})
        voltx_assigned_numbers = data.get("voltx_assigned_numbers", {})
        zenex_assigned_numbers = data.get("zenex_assigned_numbers", {})
        hadi_assigned_numbers = data.get("hadi_assigned_numbers", {})
        fxr_assigned_numbers = data.get("fxr_assigned_numbers", {})
        processed_otps = OrderedDict((x, None) for x in data.get("processed_otps", []))
        assigned_number_rates = data.get("assigned_number_rates", {})
        assigned_number_services = data.get("assigned_number_services", {})
    except Exception as e:
        print(f"❌ load_db: {e}")


def save_local_db():
    with _save_lock:
        try:
            local_data = {
                "bot_settings": bot_settings,
                "number_batches": number_batches,
                "used_numbers_list": used_numbers_list,
                "total_uploaded_stats": total_uploaded_stats,
                "total_assigned_stats": total_assigned_stats,
                "recent_traffic": recent_traffic[-500:],
                "stex_assigned_numbers": stex_assigned_numbers,
                "voltx_assigned_numbers": voltx_assigned_numbers,
                "zenex_assigned_numbers": zenex_assigned_numbers,
                "hadi_assigned_numbers": hadi_assigned_numbers,
                "fxr_assigned_numbers": fxr_assigned_numbers,
                "processed_otps": list(processed_otps.keys())[-5000:],
                "assigned_number_rates": assigned_number_rates,
                "assigned_number_services": assigned_number_services,
            }
            tmp = DB_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(local_data, f, indent=2)
            os.replace(tmp, DB_FILE)
        except Exception as e:
            print(f"❌ save_local_db: {e}")


def save_db():
    save_local_db()


def _saver_thread():
    while True:
        _save_dirty.wait()
        time.sleep(2)
        _save_dirty.clear()
        save_local_db()


threading.Thread(target=_saver_thread, daemon=True).start()
load_db()

# ═══════════════════════ TELEGRAM API ═══════════════════════
tg_session = requests.Session()


def api_call(method, payload=None):
    try:
        return tg_session.post(f"{BASE_URL}/{method}", json=payload, timeout=15).json()
    except Exception:
        return {}


def get_updates(offset):
    try:
        r = tg_session.get(f"{BASE_URL}/getUpdates",
                           params={"timeout": 50, "offset": offset}, timeout=60)
        return r.json()
    except Exception:
        return {}


def _trunc(text, limit=4000):
    return text if len(text) <= limit else text[:limit - 3] + "..."


def send_message(chat_id, text, reply_markup=None, parse_mode="HTML"):
    payload = {"chat_id": chat_id, "text": _trunc(text), "parse_mode": parse_mode,
               "disable_web_page_preview": True}
    if reply_markup: payload["reply_markup"] = reply_markup
    return api_call("sendMessage", payload)


def edit_message(chat_id, message_id, text, reply_markup=None, parse_mode="HTML"):
    payload = {"chat_id": chat_id, "message_id": message_id, "text": _trunc(text),
               "parse_mode": parse_mode, "disable_web_page_preview": True}
    if reply_markup: payload["reply_markup"] = reply_markup
    r = api_call("editMessageText", payload)
    if not r.get("ok") and "not modified" in str(r.get("description", "")):
        return {"ok": True}
    return r


def delete_message(chat_id, message_id):
    return api_call("deleteMessage", {"chat_id": chat_id, "message_id": message_id})


def answer_callback(callback_id, text="", show_alert=False):
    if callback_id == "internal":
        return
    api_call("answerCallbackQuery", {"callback_query_id": callback_id, "text": text, "show_alert": show_alert})


def send_document(chat_id, filename, content):
    try:
        requests.post(f"{BASE_URL}/sendDocument", data={'chat_id': chat_id},
                      files={'document': (filename, content)}, timeout=30)
    except Exception:
        pass


# ═══════════════════════ HELPERS ═══════════════════════
def render_body_text(text):
    if not text: return str(text)
    parts = re.split(r'(<tg-emoji.*?</tg-emoji>)', str(text))
    for i in range(len(parts)):
        if not parts[i].startswith('<tg-emoji'):
            for normal_emj, prem_id in GLOBAL_BODY_EMOJIS.items():
                if normal_emj in parts[i]:
                    parts[i] = parts[i].replace(normal_emj, f'<tg-emoji emoji-id="{prem_id}">{normal_emj}</tg-emoji>')
    return "".join(parts)


def extract_premium_html(msg):
    text = msg.get("text", msg.get("caption", ""))
    entities = msg.get("entities", msg.get("caption_entities", []))
    if not entities: return text
    try:
        b_text = text.encode('utf-16-le')
        c_entities = sorted([e for e in entities if e.get("type") == "custom_emoji"],
                            key=lambda x: x["offset"], reverse=True)
        for ent in c_entities:
            offset, length, eid = ent["offset"] * 2, ent["length"] * 2, ent["custom_emoji_id"]
            emoji_char = b_text[offset:offset + length].decode('utf-16-le')
            b_text = b_text[:offset] + f'<tg-emoji emoji-id="{eid}">{emoji_char}</tg-emoji>'.encode('utf-16-le') + b_text[offset + length:]
        return b_text.decode('utf-16-le')
    except Exception:
        return text


def get_flag_info_from_num(num):
    clean = num.replace("+", "").replace(" ", "")
    sorted_codes = sorted(bot_settings.get("premium_flags", {}).keys(), key=len, reverse=True)
    for code in sorted_codes:
        if clean.startswith(code):
            d = bot_settings["premium_flags"][code]
            return d["char"], d.get("iso", "XX"), d.get("id")
    return "🌍", "XX", None


def get_flag_and_code(num):
    char, iso, _ = get_flag_info_from_num(num)
    return char, iso


def get_flag_info_html(num_or_iso, return_full_name=False):
    if len(num_or_iso) == 2:
        for code, data in bot_settings.get("premium_flags", {}).items():
            if data.get("iso") == num_or_iso:
                if return_full_name: return data.get("name", num_or_iso)
                eid, char = data.get("id"), data.get("char")
                return f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>' if eid else char
        return num_or_iso if return_full_name else "🌍"
    char, _, eid = get_flag_info_from_num(num_or_iso)
    if return_full_name:
        clean = num_or_iso.replace("+", "").replace(" ", "")
        for code, data in bot_settings.get("premium_flags", {}).items():
            if clean.startswith(code): return data.get("name", num_or_iso)
        return num_or_iso
    return f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>' if eid else char


def get_flag_emoji_id(iso):
    for _, data in bot_settings.get("premium_flags", {}).items():
        if data.get("iso") == iso:
            return data.get("id", "5780471598922337683")
    return "5780471598922337683"


def mask_number(num):
    clean = num.replace("+", "").replace(" ", "")
    if len(clean) > 6: return f"{clean[:3]}******{clean[-3:]}"
    if len(clean) > 2: return f"{clean[:1]}******{clean[-1:]}"
    return clean


SERVICE_SMS_KEYWORDS = {
    "whatsapp": ["whatsapp", "whatsa", "whatsap", "whats", "واتساب", "واتساپ", "واٹس ایپ", "व्हाट्सएप", "হোয়াটসঅ্যাপ", "ватсап"],
    "facebook": ["facebook", "fb", "meta", "fbook", "فيسبوك", "فيس بوك"],
    "instagram": ["instagram", "insta", "ig", "انستغرام", "انستقرام"],
    "telegram": ["telegram", "tg", "tele", "t.me", "تيليجرام", "تليجرام"],
    "tiktok": ["tiktok", "tik tok", "تيك توك"],
    "snapchat": ["snapchat", "snap", "سناب شات"],
    "twitter": ["twitter", "x.com", "تويتر"],
    "discord": ["discord", "ديسكورد"],
    "viber": ["viber", "فايبر"],
    "line": ["line", "لاين"],
    "wechat": ["wechat", "وي تشات"],
    "signal": ["signal", "سيجنال"],
    "linkedin": ["linkedin", "لينكد إن"],
    "imo": ["imo", "ايمو"],
    "kakaotalk": ["kakao", "كاكاو"],
    "qq": ["qq", "tencent qq"],
    "vk": ["vk", "vkontakte"],
    "google": ["google", "gmail", "youtube", "google voice", "جوجل", "غوغل"],
    "microsoft": ["microsoft", "outlook", "live.com", "hotmail"],
    "apple": ["apple", "icloud", "itunes", "apple id"],
    "yahoo": ["yahoo", "ymail"],
    "protonmail": ["proton", "protonmail"],
    "binance": ["binance", "bnb"],
    "coinbase": ["coinbase"],
    "okx": ["okx", "okex"],
    "kucoin": ["kucoin"],
    "bybit": ["bybit"],
    "huobi": ["huobi", "htx"],
    "mexc": ["mexc"],
    "trustwallet": ["trust wallet", "trustwallet"],
    "bkash": ["bkash", "b-kash"],
    "nagad": ["nagad"],
    "rocket": ["rocket", "dutch bangla"],
    "upay": ["upay"],
    "paypal": ["paypal", "pay pal"],
    "paytm": ["paytm"],
    "cashapp": ["cash app", "cashapp"],
    "wise": ["wise", "transferwise"],
    "amazon": ["amazon", "amzn"],
    "ebay": ["ebay"],
    "aliexpress": ["aliexpress", "ali express"],
    "alibaba": ["alibaba"],
    "daraz": ["daraz"],
    "foodpanda": ["foodpanda", "food panda"],
    "uber": ["uber", "uber eats"],
    "pathao": ["pathao", "pathao ride"],
    "netflix": ["netflix"],
    "spotify": ["spotify"],
    "steam": ["steam", "steam guard"],
    "epicgames": ["epic games", "epicgames"],
    "roblox": ["roblox"],
    "riotgames": ["riot", "valorant", "league of legends"],
    "garena": ["garena", "free fire", "freefire"],
    "playstation": ["playstation", "psn"],
    "1xbet": ["1xbet", "1x bet"],
    "melbet": ["melbet"],
    "linebet": ["linebet"],
    "bet365": ["bet365"],
    "megapari": ["megapari"],
    "tinder": ["tinder"],
    "bumble": ["bumble"],
    "badoo": ["badoo"],
}


def detect_service(text):
    t = str(text).lower()
    for service_key, keywords in SERVICE_SMS_KEYWORDS.items():
        for kw in keywords:
            if kw in t:
                return service_key.upper()
    return None


def get_service_info_html(service_text, msg_text=""):
    s = str(service_text).upper().strip()
    m = str(msg_text).lower().strip()
    apps = bot_settings.get("premium_apps", {})
    detected_service = s
    if m:
        for service_key, keywords in SERVICE_SMS_KEYWORDS.items():
            if any(kw in m for kw in keywords):
                detected_service = service_key.upper()
                break
    clean_s = re.sub(r'[^\w\s]', '', detected_service).strip()
    for app_name, data in apps.items():
        if app_name == detected_service or app_name == clean_s or app_name in detected_service or detected_service in app_name:
            return data.get("name", app_name.title()), data.get("char", "📱")
    if len(detected_service) > 20:
        return "SMS", "💬"
    return detected_service.title() if detected_service else "SMS", "📱"


def parse_chat_id(text):
    text = text.strip()
    if text.startswith("-") and text[1:].isdigit():
        return text
    if "t.me/" in text:
        username = text.split("/")[-1]
        if username: return username if username.startswith("@") else "@" + username
    if text.startswith("@"): return text
    return "@" + text


def is_admin(user_id):
    return user_id in bot_settings["admins"] or user_id == OWNER_ID


def check_force_join(user_id):
    if not bot_settings["fj_on"] or not bot_settings["fj_channels"]: return True
    if is_admin(user_id): return True
    for ch in list(bot_settings["fj_channels"]):
        res = api_call("getChatMember", {"chat_id": ch, "user_id": user_id})
        if not res.get("ok"):
            continue  # fail-open on API error
        if res["result"]["status"] in ["left", "kicked"]:
            return False
    return True


def send_force_join_msg(chat_id):
    kb = []
    for ch in bot_settings["fj_channels"]:
        url = f"https://t.me/{ch.replace('@', '')}" if ch.startswith("@") else ch
        kb.append([{"text": "Join Channel", "icon_custom_emoji_id": "5789428375261023681", "url": url, "style": "primary"}])
    kb.append([{"text": "Check Joined", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "check_fj", "style": "success"}])
    send_message(chat_id, render_body_text(f"{PEM['warn']} <b>Please join our channels to use the bot!</b>"),
                 reply_markup={"inline_keyboard": kb})


def is_user_banned(user_id):
    if is_admin(user_id): return False
    return is_user_banned_db(user_id)


def register_user_local(uid):
    get_user(uid)
    uid_str = str(uid)
    if uid_str not in all_known_users:
        all_known_users.add(uid_str)


def sync_users_list():
    global all_known_users
    try:
        if os.path.exists(USERS_LIST_FILE):
            with open(USERS_LIST_FILE, "r") as f:
                all_known_users = set(json.load(f))
        all_known_users.update(str(uid) for uid in get_all_user_ids())
        with open(USERS_LIST_FILE, "w") as f:
            json.dump(list(all_known_users), f)
    except Exception:
        pass


threading.Thread(target=sync_users_list, daemon=True).start()


def broadcast_copymessage(from_chat_id, msg_id):
    success, failed = 0, 0
    users = list(all_known_users)

    def _send(uid):
        try:
            r = tg_session.post(f"{BASE_URL}/copyMessage",
                                json={"chat_id": uid, "from_chat_id": from_chat_id, "message_id": msg_id},
                                timeout=5).json()
            return r.get("ok")
        except Exception:
            return False

    with ThreadPoolExecutor(max_workers=6) as pool:
        for ok in pool.map(_send, users):
            if ok: success += 1
            else: failed += 1
    send_message(from_chat_id, render_body_text(
        f"📢 <b>Broadcast Completed!</b>\n✅ Success: {success}\n❌ Failed: {failed}\n👥 Total: {len(users)}"))


def expire_previous_number(user_id):
    sd = user_active_sessions.pop(user_id, None)
    if not sd: return
    for num in sd.get("nums", []):
        clean = str(num).replace("+", "").replace(" ", "").strip()
        for d in (stex_assigned_numbers, voltx_assigned_numbers, zenex_assigned_numbers):
            d.pop(clean, None)
        assigned_number_rates.pop(clean, None)
        assigned_number_rates.pop(f"+{clean}", None)
        assigned_number_services.pop(clean, None)
        for _rid in [r for r, v in hadi_assigned_numbers.items() if str(v.get("number")) == str(clean)]:
            del hadi_assigned_numbers[_rid]
        for _rid in [r for r, v in fxr_assigned_numbers.items() if str(v.get("number")) == str(clean)]:
            del fxr_assigned_numbers[_rid]


def generate_emoji_txt(mode):
    lines = []
    if mode == "flags":
        for code, data in bot_settings.get("premium_flags", {}).items():
            if data.get("char") and data.get("id"):
                lines.append(f"{data['char']} ({code}) ({data.get('iso','XX')}) {data.get('name','')} "
                             f"{{'emoji': '{data['char']}', 'id': '{data['id']}'}}")
    else:
        for name, data in bot_settings.get("premium_apps", {}).items():
            if data.get("char") and data.get("id"):
                lines.append(f"{data['char']} {data.get('name', name)} "
                             f"{{'emoji': '{data['char']}', 'id': '{data['id']}'}}")
    return "\n".join(lines).encode('utf-8') if lines else None


def extract_otp_code(text):
    clean = re.sub(r'[\u200B-\u200D\uFEFF]', '', str(text))
    m = re.search(r'(\d{3}[-\s]+\d{3})|(\d{2}[-\s]+\d{2}[-\s]+\d{2})', clean)
    if m: return m.group(0).replace(" ", "")
    kw = re.search(r'(?:code|otp|pin|verification|auth|কোড|رمز)\s*(?:is|:|-|=)?\s*([a-z0-9]{4,10})', clean, re.I)
    if kw and kw.group(1).isdigit(): return kw.group(1)
    rev = re.search(r'([a-z0-9]{4,10})\s*(?:is your|is the|কোড)', clean, re.I)
    if rev and rev.group(1).isdigit(): return rev.group(1)
    g = re.search(r'G-(\d{6})', clean, re.I)
    if g: return g.group(1)
    dm = re.findall(r'(?<!\d)\d{4,8}(?!\d)', clean)
    return dm[0] if dm else None


def add_recent_traffic(item):
    recent_traffic.append(item)
    if len(recent_traffic) > 500:
        del recent_traffic[:100]


# ═══════════════════════ PANEL PARSER ═══════════════════════
def parse_panel_response(response_text, p_config=None):
    results = []
    p_type = p_config.get("type", "API Panel") if p_config else "API Panel"
    n_col_name = p_config.get("num_col_name", "number").lower() if p_config else "number"
    m_col_name = p_config.get("msg_col_name", "message").lower() if p_config else "message"
    n_idx = int(p_config.get("num_col_idx", 1)) - 1 if p_config and p_config.get("num_col_idx") is not None else 0
    m_idx = int(p_config.get("msg_col_idx", 2)) - 1 if p_config and p_config.get("msg_col_idx") is not None else 1

    if p_type == "Auto Captcha Panel":
        try:
            soup = BeautifulSoup(response_text, 'html.parser')
            for table in soup.find_all('table'):
                rows = table.find_all('tr')
                if not rows: continue
                final_n, final_m = n_idx, m_idx
                for i, cell in enumerate(rows[0].find_all(['th', 'td'])):
                    c_text = cell.get_text(strip=True).lower()
                    if n_col_name in c_text: final_n = i
                    if m_col_name in c_text: final_m = i
                for row in rows:
                    cols = row.find_all(['td', 'th'])
                    if all(c.name == 'th' for c in cols): continue
                    if len(cols) > max(final_n, final_m):
                        num = re.sub(r'\D', '', cols[final_n].get_text(separator=" ", strip=True))
                        msg = cols[final_m].get_text(separator=" ", strip=True)
                        if 5 <= len(num) <= 18:
                            otp = extract_otp_code(msg)
                            if otp and len(msg) > 4:
                                results.append({"number": num, "message": msg, "otp": otp})
        except Exception:
            pass
    else:
        try:
            data = json.loads(response_text)
            temp = []

            def process_item(item):
                pot_nums, pot_msg, values = [], None, []
                if isinstance(item, dict):
                    lk = {str(k).lower(): v for k, v in item.items()}
                    for k in ["number", "num", "phone", "msisdn", "sender"]:
                        if k in lk:
                            cv = re.sub(r'\D', '', str(lk[k]))
                            if 5 <= len(cv) <= 18 and cv not in pot_nums:
                                pot_nums.append(cv)
                    for k in ["message", "msg", "sms", "content", "text"]:
                        if k in lk and len(str(lk[k])) > 4:
                            pot_msg = str(lk[k]); break
                    values = list(item.values())
                elif isinstance(item, list):
                    values = item
                for v in values:
                    if isinstance(v, (dict, list)) or v is None: continue
                    vs = str(v).strip()
                    cv = re.sub(r'\D', '', vs)
                    if 7 <= len(cv) <= 18 and not re.search(r'[a-zA-Z]', vs):
                        if not re.search(r'\d{4}[-/]\d{2}[-/]\d{2}', vs) and "." not in vs:
                            if cv not in pot_nums: pot_nums.append(cv)
                    if len(vs) > 4 and not vs.isdigit() and extract_otp_code(vs):
                        if pot_msg is None or len(vs) > len(pot_msg): pot_msg = vs
                if pot_nums and pot_msg:
                    otp = extract_otp_code(pot_msg)
                    if otp: temp.append({"number": pot_nums[0], "message": pot_msg, "otp": otp})

            def traverse(node):
                if isinstance(node, list):
                    if node and not isinstance(node[0], (dict, list)): process_item(node)
                    for ch in node:
                        if isinstance(ch, (dict, list)): traverse(ch)
                elif isinstance(node, dict):
                    process_item(node)
                    for v in node.values():
                        if isinstance(v, (dict, list)): traverse(v)

            traverse(data)
            seen = set()
            for r in temp:
                uid = f"{r['number']}_{r['otp']}"
                if uid not in seen:
                    seen.add(uid); results.append(r)
        except Exception:
            pass
    return results


def attempt_auto_login(p, idx):
    login_url = p.get("login_url", "").strip()
    if not login_url.startswith("http"): login_url = "http://" + login_url
    if not login_url.lower().endswith('/login') and not login_url.lower().endswith('.php'):
        login_url = f"{login_url.rstrip('/')}/login"
    session = requests.Session()
    session.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'})
    try:
        res = session.get(login_url, timeout=15)
        soup = BeautifulSoup(res.text, 'html.parser')
        cm = re.search(r'(\d+\s*[\+\-\*]\s*\d+)\s*[=\?:]', res.text)
        if not cm: cm = re.search(r'what is\s*(\d+\s*[\+\-\*]\s*\d+)', res.text, re.I)
        captcha_text = cm.group(1) if cm else "0 + 0"
        m2 = re.search(r'(\d+)\s*([\+\-\*])\s*(\d+)', captcha_text)
        answer = "0"
        if m2:
            a, op, b = int(m2.group(1)), m2.group(2), int(m2.group(3))
            answer = str(a + b if op == '+' else a - b if op == '-' else a * b)
        form = soup.find("form")
        if not form:
            p["login_status"] = "❌ No login form"
            return False
        action = form.get("action")
        post_url = urljoin(login_url, action) if action else login_url
        form_data = {h.get("name"): h.get("value", "") for h in form.find_all("input", type="hidden") if h.get("name")}
        user_in = form.find("input", {"name": re.compile(r"user|email|id", re.I)}) or form.find("input", {"type": "text"})
        pass_in = form.find("input", {"type": "password"})
        cap_in = form.find("input", {"name": re.compile(r"ans|captcha|ver|code", re.I)})
        form_data[user_in.get("name") if user_in else "username"] = p.get("username", "")
        form_data[pass_in.get("name") if pass_in else "password"] = p.get("password", "")
        if cap_in: form_data[cap_in.get("name")] = answer
        login_req = session.post(post_url, data=form_data, allow_redirects=True, timeout=15)
        msg_link = p.get("msg_link", "").strip()
        if not msg_link.startswith("http") and msg_link != "": msg_link = "http://" + msg_link
        check_url = msg_link if msg_link else f"{login_url.split('/login')[0]}/client/SMSCDRStats"
        check_res = session.get(check_url, timeout=10)
        low = (login_req.text + check_res.text).lower()
        if any(w in low for w in ["logout", "sms reports", "dashboard", "cdrs"]):
            panel_sessions[idx] = session
            p["login_status"] = "✅ Active"
            return True
        p["login_status"] = f"❌ Login failed (math: {captcha_text}={answer})"
        return False
    except Exception as e:
        p["login_status"] = f"❌ {str(e)[:30]}"
        return False


def fetch_cpt_panel_cdrs(p, session, check_url):
    res = session.get(check_url, timeout=15)
    if any(x in res.text.lower() for x in ["sign in to your account", "please sign in", "welcome back!"]):
        raise Exception("Session expired")
    soup = BeautifulSoup(res.text, 'html.parser')
    s_ajax = ""
    for sc in soup.find_all("script"):
        m = re.search(r'sAjaxSource":\s*"([^"]+)"', sc.string or "")
        if m: s_ajax = m.group(1); break
    results = []
    n_col = p.get("num_col_name", "number").lower()
    m_col = p.get("msg_col_name", "message").lower()
    n_idx = int(p.get("num_col_idx", 1)) - 1 if p.get("num_col_idx") is not None else 0
    m_idx = int(p.get("msg_col_idx", 2)) - 1 if p.get("msg_col_idx") is not None else 1
    if s_ajax:
        base = p.get("login_url", "").split("/client")[0].split("/login")[0].strip()
        if not base.startswith("http"): base = "http://" + base
        if s_ajax.startswith("http"): full = s_ajax
        elif s_ajax.startswith("/"): full = f"{base}{s_ajax}"
        else: full = f"{check_url[:check_url.rfind('/')]}/{s_ajax}"
        if "iDisplayLength" not in full:
            full += ("&" if "?" in full else "?") + "sEcho=1&iColumns=7&iDisplayStart=0&iDisplayLength=10000&sSearch=&iSortingCols=1&iSortCol_0=0&sSortDir_0=desc"
        data = session.get(full, headers={"Referer": check_url, "X-Requested-With": "XMLHttpRequest"}, timeout=15).json()
        for row in data.get("aaData", []):
            if not isinstance(row, list) or len(row) < max(n_idx, m_idx) + 1: continue
            num = re.sub(r'\D', '', str(row[n_idx]))
            msg = row[m_idx]
            if 5 <= len(num) <= 18:
                otp = extract_otp_code(msg)
                if otp and len(str(msg)) > 4:
                    results.append({"number": num, "message": msg, "otp": otp})
    else:
        for table in soup.find_all('table'):
            rows = table.find_all('tr')
            if not rows: continue
            fn, fm = n_idx, m_idx
            for i, cell in enumerate(rows[0].find_all(['th', 'td'])):
                ct = cell.get_text(strip=True).lower()
                if n_col in ct: fn = i
                if m_col in ct: fm = i
            for row in rows:
                cols = row.find_all(['td', 'th'])
                if all(c.name == 'th' for c in cols): continue
                if len(cols) > max(fn, fm):
                    num = re.sub(r'\D', '', cols[fn].get_text(separator=" ", strip=True))
                    msg = cols[fm].get_text(separator=" ", strip=True)
                    if 5 <= len(num) <= 18:
                        otp = extract_otp_code(msg)
                        if otp and len(msg) > 4:
                            results.append({"number": num, "message": msg, "otp": otp})
    return results, res.text


# ═══════════════════════ PANEL MONITOR ═══════════════════════
def _deliver_otp(num, msg_text, otp, provider, service_hint=None, assigned_map=None):
    uid_key = f"{provider}_{num}_{otp}"
    if uid_key in processed_otps: return False
    processed_otps[uid_key] = None
    if len(processed_otps) > 5000:
        processed_otps.popitem(last=False)

    clean = str(num).replace("+", "").replace(" ", "").replace("-", "").strip()
    hint = service_hint or assigned_number_services.get(clean) or assigned_number_services.get(f"+{clean}")
    app_full, _ = get_service_info_html(hint or "", msg_text)
    char, iso = get_flag_and_code(num)
    now = time.time()
    add_recent_traffic({"provider": provider, "service": app_full, "iso": iso,
                        "country": get_flag_info_html(iso, return_full_name=True),
                        "flag": char, "number": num, "time": now})
    mark_dirty()

    display_num = f"+{num}" if not str(num).startswith("+") else str(num)
    masked = mask_number(display_num)
    display_msg = render_body_text(
        f"<b>KRX মানেই কোপ</b>\n\n{get_flag_info_html(display_num)} <b>Number</b> : {html.escape(masked)}\n\n"
        f"🔐 <b>Code</b> : {html.escape(otp)}\n\n"
        f"<blockquote>{html.escape(msg_text.strip())}</blockquote>"
    )
    for fw in list(bot_settings.get("fw_groups", [])):
        kb = [[{"text": otp, "icon_custom_emoji_id": "5296369303661067030",
                "copy_text": {"text": otp}, "style": "success"}]]
        row = []
        for i, btn in enumerate(fw.get("buttons", [])):
            b = {"text": btn["text"], "url": btn["url"], "style": ["danger", "success", "primary"][i % 3]}
            if "icon_custom_emoji_id" in btn: b["icon_custom_emoji_id"] = btn["icon_custom_emoji_id"]
            row.append(b)
            if len(row) == 2: kb.append(row); row = []
        if row: kb.append(row)
        send_message(fw["chat_id"], display_msg, reply_markup={"inline_keyboard": kb})

    # Find owner
    owner = None
    for uid, sd in list(user_active_sessions.items()):
        for an in sd.get("nums", []):
            ac = str(an).replace("+", "").replace(" ", "").replace("-", "").strip()
            if ac == clean or (len(ac) >= 8 and ac.endswith(clean[-8:])) or (len(clean) >= 8 and clean.endswith(ac[-8:])):
                owner = uid; break
        if owner: break
    if not owner and assigned_map:
        for n, uid in list(assigned_map.items()):
            cn = str(n).replace("+", "").replace(" ", "").strip()
            if cn == clean or (len(cn) >= 8 and cn.endswith(clean[-8:])) or (len(clean) >= 8 and clean.endswith(cn[-8:])):
                owner = uid; break
    if not owner: return True

    inbox = render_body_text(
        f"🌍 <b>Country</b> : {get_flag_info_html(iso, return_full_name=True)} ({iso})\n"
        f"📱 <b>Number</b> : <code>{html.escape(display_num)}</code>\n"
        f"🛠 <b>Service</b> : {html.escape(app_full)}\n"
        f"🔐 <b>OTP</b> : <code>{html.escape(otp)}</code>"
    )
    kb = [[{"text": otp, "icon_custom_emoji_id": "5353022963132174959",
            "copy_text": {"text": otp}, "style": "success"}]]
    reward = float(assigned_number_rates.get(clean, assigned_number_rates.get(display_num,
                   bot_settings.get("otp_reward", 0.0))))
    if reward > 0:
        update_balance(owner, reward)
        kb.append([{"text": f"Added {reward} tk", "icon_custom_emoji_id": "5420396762189831222",
                    "callback_data": "ignore", "style": "primary"}])
    send_message(owner, inbox, reply_markup={"inline_keyboard": kb})
    increment_field(owner, "total_otps", 1)
    return True


def panel_monitor_thread():
    while True:
        try:
            for idx, p in enumerate(list(bot_settings.get("panels", []))):
                try:
                    if p.get("status") != "ON": continue
                    parsed_data = []
                    if p.get("type") == "Auto Captcha Panel":
                        sess = panel_sessions.get(idx)
                        if not sess:
                            now = time.time()
                            if now - p.get("last_login_attempt", 0) < 30: continue
                            p["last_login_attempt"] = now
                            if not attempt_auto_login(p, idx):
                                mark_dirty(); continue
                            sess = panel_sessions.get(idx)
                        try:
                            parsed_data, _ = fetch_cpt_panel_cdrs(p, sess, p["msg_link"])
                            p["login_status"] = "✅ Active"
                        except Exception:
                            p["login_status"] = "❌ Session expired"
                            panel_sessions.pop(idx, None); mark_dirty(); continue
                    elif p.get("api_url") or p.get("full_api_url"):
                        urls = []
                        full = p.get("full_api_url", "").strip()
                        url = p.get("api_url", "").strip()
                        token = p.get("token", "").strip()
                        if full: urls.append(full)
                        elif url:
                            if "{token}" in url or "{key}" in url:
                                urls.append(url.replace("{token}", token).replace("{key}", token))
                            elif "token=" in url or "key=" in url:
                                urls.append(url)
                            else:
                                sep = '&' if '?' in url else '?'
                                urls.append(f"{url}{sep}token={token}")
                                urls.append(f"{url}{sep}key={token}&start=0")
                        for u in urls:
                            try:
                                r = requests.get(u, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
                                parsed_data = parse_panel_response(r.text, p)
                                if parsed_data: break
                            except Exception:
                                continue
                    if not parsed_data: continue
                    limit = p.get("records", 0)
                    if limit > 0: parsed_data = parsed_data[:limit]
                    for item in parsed_data:
                        _deliver_otp(item["number"], item["message"], item["otp"],
                                     p.get("name", "Panel"),
                                     service_hint=p.get("name"))
                except Exception as e:
                    print(f"[panel {idx}] {e}")
        except Exception as e:
            print(f"[panel_monitor] {e}")
        time.sleep(5)


# ═══════════════════════ AUTO RANGE ═══════════════════════
def auto_fetch_ranges(provider):
    if provider == "stex":
        base, hdr_key = STEX_BASE_URL, "mauthapi"
        keys = list(bot_settings.get("stex_keys", []))
    elif provider == "voltx":
        base, hdr_key = VOLTX_BASE_URL, "mauthapi"
        keys = list(bot_settings.get("voltx_keys", []))
    elif provider == "zenex":
        base, hdr_key = ZENEX_BASE_URL, "mapikey"
        keys = list(bot_settings.get("zenex_keys", []))
    else:
        return None
    if not keys: return None

    for k in keys:
        for endpoint in ["/access_list", "/getnum/ranges", "/ranges", "/getranges"]:
            try:
                r = requests.get(f"{base}{endpoint}", headers={hdr_key: k}, timeout=15)
                j = r.json()
                if j.get("meta", {}).get("code") != 200: continue
                data = j.get("data")
                if not data: continue
                normalized = {}
                if isinstance(data, list):
                    for item in data:
                        if not isinstance(item, dict): continue
                        svc = str(item.get("service", item.get("sid", "UNKNOWN"))).upper()
                        cnt = str(item.get("country", "UNKNOWN"))
                        rng = str(item.get("range", ""))
                        if not rng: continue
                        normalized.setdefault(svc, {}).setdefault(cnt, []).append(rng)
                elif isinstance(data, dict):
                    for svc, countries in data.items():
                        if isinstance(countries, dict) and countries:
                            normalized[svc.upper()] = countries
                if normalized:
                    return normalized
            except Exception:
                continue
    return None


def auto_range_thread():
    last = {"stex": 0, "voltx": 0, "zenex": 0}
    while True:
        try:
            now = time.time()
            for prov, toggle in [("stex", "stex_auto"), ("voltx", "voltx_auto"), ("zenex", "zenex_auto")]:
                if not bot_settings.get(toggle, False): continue
                if now - last[prov] < 300: continue
                result = auto_fetch_ranges(prov)
                if result:
                    bot_settings[f"{prov}_services"] = result
                    mark_dirty()
                    print(f"[auto_range] {prov}: {len(result)} services")
                last[prov] = now
        except Exception as e:
            print(f"[auto_range] {e}")
        time.sleep(30)


# ═══════════════════════ TRAFFIC UI ═══════════════════════
def build_traffic_ui():
    now = time.time()
    recent_traffic[:] = [t for t in recent_traffic if now - t.get("time", 0) <= 300]
    groups = {}
    for item in recent_traffic:
        provider = item.get("provider", "Unknown")
        service = item.get("service", "SMS")
        if service in ("Message", "Unknown", ""): service = "SMS"
        key = (provider, service)
        if key not in groups:
            groups[key] = {"latest": 0, "countries": {}, "count": 0}
        g = groups[key]
        g["latest"] = max(g["latest"], item.get("time", 0))
        g["count"] += 1
        iso = item.get("iso", "XX")
        g["countries"][iso] = item.get("country") or get_flag_info_html(iso, return_full_name=True)

    txt = "📊 <b>LIVE TRAFFIC • LAST 5 MIN</b>\n\n"
    if not groups:
        txt += "🕊️ <i>No traffic in the last 5 minutes.</i>"
    else:
        total = 0
        for (provider, service), info in sorted(groups.items(), key=lambda x: x[1]["latest"], reverse=True):
            elapsed = int(now - info["latest"])
            ago = f"{elapsed}s" if elapsed < 60 else f"{elapsed // 60}m"
            srv_full, _ = get_service_info_html(service)
            txt += f"<b>{provider} {srv_full}</b> — {ago} ago ({info['count']})\n"
            for iso, cname in info["countries"].items():
                txt += f"  {get_flag_info_html(iso)} {cname}\n"
            txt += "\n"
            total += info["count"]
        txt += f"<b>Total: {total} OTPs</b>"
    kb = [[{"text": "🔄 REFRESH", "callback_data": "refresh_traffic", "style": "primary"}],
          [{"text": "🟢 CLOSE", "callback_data": "close_msg", "style": "danger"}]]
    return render_body_text(txt), {"inline_keyboard": kb}


# ═══════════════════════ KEYBOARDS ═══════════════════════
def get_cancel_kb():
    return {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176",
                                  "callback_data": "cancel_state", "style": "danger"}]]}


def main_menu(user_id):
    kb = [
        [{"text": "LIVE NUMBERS", "icon_custom_emoji_id": "6260354097405234006", "style": "primary"},
         {"text": "LIVE TRAFFIC", "icon_custom_emoji_id": "5451882707875276247", "style": "success"}],
        [{"text": "CASH OUT", "icon_custom_emoji_id": "5332455502917949981", "style": "danger"},
         {"text": "SUPPORT CENTER", "icon_custom_emoji_id": "5832352677849205948", "style": "primary"}],
    ]
    if is_admin(user_id):
        kb.append([{"text": "Admin Panel", "icon_custom_emoji_id": "5420155432272438703", "style": "danger"}])
    return {"keyboard": kb, "resize_keyboard": True}


def get_admin_text():
    total_files = len(number_batches)
    available_nums = sum(len(b["numbers"]) for b in number_batches.values())
    return render_body_text(
        f"{PEM['admin']} <b>ADMIN CONTROL PANEL</b> {PEM['admin']}\n━━━━━━━━━━━━━━━━━━\n\n"
        f"{PEM['graph']} <b>DATABASE OVERVIEW</b>\n— — — — — — — — — —\n"
        f"{PEM['user']} Users      » {len(all_known_users)}\n"
        f"{PEM['file']} Files      » {total_files}\n"
        f"{PEM['num']} Numbers    » {total_uploaded_stats}\n"
        f"{PEM['ok']} Assigned   » {total_assigned_stats}\n"
        f"{PEM['rocket']} Available  » {available_nums}"
    )


def admin_panel_keyboard():
    return {"inline_keyboard": [
        [{"text": "Upload Number", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "upload_num", "style": "primary"},
         {"text": "Delete files", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "delete_files", "style": "danger"}],
        [{"text": "Broadcast", "icon_custom_emoji_id": "5789428375261023681", "callback_data": "broadcast_msg", "style": "success"},
         {"text": "System", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "system_settings", "style": "primary"}],
        [{"text": "Used number", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "show_used", "style": "success"},
         {"text": "Unused number", "icon_custom_emoji_id": "5352597830089347330", "callback_data": "show_unused", "style": "success"}],
        [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]
    ]}


def system_settings_keyboard():
    return {"inline_keyboard": [
        [{"text": "StexSMS Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "stex_control", "style": "success"},
         {"text": "Voltx Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "voltx_control", "style": "primary"}],
        [{"text": "Zenex Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "zenex_control", "style": "success"}],
        [{"text": "Fast X Deo Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "hadi_control", "style": "primary"}],
        [{"text": "Fast X Reseller", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "fxr_control", "style": "primary"}],
        [{"text": "Reseller API", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "reseller_control", "style": "success"}],
        [{"text": "Force Join System", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "manage_fj", "style": "primary"},
         {"text": "Admin Management", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "manage_admins", "style": "danger"}],
        [{"text": "OTP Group", "icon_custom_emoji_id": "5190447043545438788", "callback_data": "manage_otp_groups", "style": "danger"},
         {"text": "User Management", "icon_custom_emoji_id": "5193063022226086560", "callback_data": "user_management", "style": "primary"}],
        [{"text": "Panel MANAGEMENT", "icon_custom_emoji_id": "5336879280578138635", "callback_data": "manage_panels", "style": "danger"},
         {"text": "XEO Control", "icon_custom_emoji_id": "5193100774988617665", "callback_data": "dxa_control", "style": "primary"}],
        [{"text": "Premium Emoji", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "manage_emojis", "style": "success"},
         {"text": "Menu Design", "icon_custom_emoji_id": "5190751148704833975", "callback_data": "menu_design_list", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
    ]}


def get_user_management_text():
    return render_body_text(
        f"➖➖➖➖➖➖➖➖\n《 👋 USER VIEW 》\n➖➖➖➖➖➖➖➖\n"
        f"🫂 TOTAL USERS: {len(all_known_users)}\n"
        f"⌛ UPDATED: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )


def user_management_keyboard():
    return {"inline_keyboard": [
        [{"text": "Manage Balance", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "um_manage_balance", "style": "primary"},
         {"text": "Ban/Unban User", "icon_custom_emoji_id": "5334807341109908955", "callback_data": "um_ban_unban", "style": "danger"}],
        [{"text": "User Profile", "icon_custom_emoji_id": "5352861489541714456", "callback_data": "um_user_profile", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}


def menu_design_list_keyboard():
    return {"inline_keyboard": [
        [{"text": "Edit /start Menu", "icon_custom_emoji_id": "5395444784611480792", "callback_data": "md_edit_start", "style": "primary"}],
        [{"text": "Edit GET NUMBER", "icon_custom_emoji_id": "5337132498965010628", "callback_data": "md_edit_get_number", "style": "success"},
         {"text": "Edit Search Number", "icon_custom_emoji_id": "5190645917711114179", "callback_data": "md_edit_search_number", "style": "success"}],
        [{"text": "Edit TRAFFIC", "icon_custom_emoji_id": "5353032893096567467", "callback_data": "md_edit_traffic", "style": "primary"},
         {"text": "Edit WITHDRAWAL", "icon_custom_emoji_id": "5352585194295564660", "callback_data": "md_edit_withdrawal", "style": "danger"}],
        [{"text": "Edit SUPPORT", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "md_edit_support", "style": "danger"}],
        [{"text": "Reset Defaults", "icon_custom_emoji_id": "5192812028632274956", "callback_data": "md_reset_defaults", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}


def menu_edit_options_keyboard(key):
    return {"inline_keyboard": [
        [{"text": "Edit Body (Text)", "icon_custom_emoji_id": "5395444784611480792", "callback_data": f"md_text_{key}", "style": "primary"}],
        [{"text": "Edit Inline Buttons", "icon_custom_emoji_id": "5420155432272438703", "callback_data": f"md_btns_{key}", "style": "success"}],
        [{"text": "Back to Menus", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "menu_design_list", "style": "danger"}]
    ]}


def menu_buttons_list_keyboard(key):
    kb = []
    for idx, btn in enumerate(bot_settings["custom_messages"].get(key, {}).get("buttons", [])):
        kb.append([{"text": f"Del: {btn['text']}", "icon_custom_emoji_id": "5420130255174145507",
                    "callback_data": f"md_delbtn_{key}_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Inline Button", "icon_custom_emoji_id": "5420323438508155202",
                "callback_data": f"md_addbtn_{key}", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176",
                "callback_data": f"md_edit_{key}", "style": "primary"}])
    return {"inline_keyboard": kb}


def emoji_settings_keyboard():
    return {"inline_keyboard": [
        [{"text": "Upload Flags (TXT)", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "up_flags_txt", "style": "primary"},
         {"text": "Download Flags", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_flags_txt", "style": "success"}],
        [{"text": "Upload Services (TXT)", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "up_apps_txt", "style": "primary"},
         {"text": "Download Services", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_apps_txt", "style": "success"}],
        [{"text": "Delete All Flags", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "del_all_flags", "style": "danger"},
         {"text": "Add Single Emoji", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_single_emoji", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}


def fj_settings_keyboard():
    s = 'ON' if bot_settings['fj_on'] else 'OFF'
    icon = "5352694861990501856" if bot_settings['fj_on'] else "5318840353510408444"
    kb = [[{"text": f"STATUS: {s}", "icon_custom_emoji_id": icon, "callback_data": "toggle_fj", "style": "primary"}]]
    for idx, ch in enumerate(bot_settings["fj_channels"]):
        kb.append([{"text": f"Delete: {ch}", "icon_custom_emoji_id": "5420130255174145507",
                    "callback_data": f"del_fj_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Channel", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_fj", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}])
    return {"inline_keyboard": kb}


def admin_settings_keyboard():
    kb = []
    for idx, adm in enumerate(bot_settings["admins"]):
        txt = f"Owner: {adm}" if adm == OWNER_ID else f"Delete: {adm}"
        ic = "5353032893096567467" if adm == OWNER_ID else "5420130255174145507"
        cb = "ignore" if adm == OWNER_ID else f"del_adm_{idx}"
        kb.append([{"text": txt, "icon_custom_emoji_id": ic, "callback_data": cb,
                    "style": "danger" if adm != OWNER_ID else "primary"}])
    kb.append([{"text": "Add Admin", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_adm", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}])
    return {"inline_keyboard": kb}


def otp_groups_list_keyboard():
    kb = [[{"text": "Edit OTP Button Link", "icon_custom_emoji_id": "5420517437885943844",
            "callback_data": "edit_otp_link", "style": "primary"}]]
    for idx, fg in enumerate(bot_settings["fw_groups"]):
        kb.append([{"text": f"Group: {fg['chat_id']}", "icon_custom_emoji_id": "5193063022226086560",
                    "callback_data": f"manage_fw_{idx}", "style": "primary"}])
    kb.append([{"text": "Add Forward Group", "icon_custom_emoji_id": "5420323438508155202",
                "callback_data": "add_fw", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176",
                "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}


def specific_fw_group_keyboard(idx):
    kb = []
    for b_idx, btn in enumerate(bot_settings["fw_groups"][idx].get("buttons", [])):
        kb.append([{"text": f"Del: {btn['text']}", "icon_custom_emoji_id": "5420130255174145507",
                    "callback_data": f"del_fwbtn_{idx}_{b_idx}", "style": "danger"}])
    kb.append([{"text": "Add Inline Button", "icon_custom_emoji_id": "5420323438508155202",
                "callback_data": f"add_fwbtn_{idx}", "style": "success"}])
    kb.append([{"text": "Delete Entire Group", "icon_custom_emoji_id": "5422557736330106570",
                "callback_data": f"del_fw_{idx}", "style": "danger"}])
    kb.append([{"text": "Back to Groups", "icon_custom_emoji_id": "5267490665117275176",
                "callback_data": "manage_otp_groups", "style": "primary"}])
    return {"inline_keyboard": kb}


def stex_control_keyboard():
    a = "ON" if bot_settings.get("stex_auto", False) else "OFF"
    ai = "5352694861990501856" if a == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add Stex Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_stex_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_stex_keys", "style": "danger"}],
        [{"text": "Manage Stex Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_stex_srv", "style": "success"}],
        [{"text": f"Auto Range: {a}", "icon_custom_emoji_id": ai, "callback_data": "toggle_stex_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "stex_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}


def voltx_control_keyboard():
    a = "ON" if bot_settings.get("voltx_auto", False) else "OFF"
    ai = "5352694861990501856" if a == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add Voltx Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_voltx_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_voltx_keys", "style": "danger"}],
        [{"text": "Manage Voltx Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_voltx_srv", "style": "success"}],
        [{"text": f"Auto Range: {a}", "icon_custom_emoji_id": ai, "callback_data": "toggle_voltx_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "voltx_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}


def zenex_control_keyboard():
    a = "ON" if bot_settings.get("zenex_auto", False) else "OFF"
    ai = "5352694861990501856" if a == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add Zenex Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_zenex_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_zenex_keys", "style": "danger"}],
        [{"text": "Manage Zenex Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_zenex_srv", "style": "success"}],
        [{"text": f"Auto Range: {a}", "icon_custom_emoji_id": ai, "callback_data": "toggle_zenex_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "zenex_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}


def dxa_control_keyboard():
    w = "ON" if bot_settings["withdraw_on"] else "OFF"
    sup = "ON" if bot_settings.get("support_link") else "OFF"
    grp = "ON" if bot_settings.get("w_group") else "OFF"
    return {"inline_keyboard": [
        [{"text": f"WITHDRAW: {w}", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "dxa_toggle_w", "style": "primary"}],
        [{"text": f"MIN WITHDRAW: {bot_settings['min_withdraw']}", "icon_custom_emoji_id": "5352877703043258544", "callback_data": "dxa_min_w", "style": "success"},
         {"text": f"OTP REWARD: {bot_settings['otp_reward']}", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "dxa_otp_r", "style": "primary"}],
        [{"text": f"COOLDOWN: {bot_settings['cooldown']}s", "icon_custom_emoji_id": "5337172996211648018", "callback_data": "dxa_cool", "style": "primary"},
         {"text": f"NUM/REQ: {bot_settings['num_req']}", "icon_custom_emoji_id": "5337132498965010628", "callback_data": "dxa_num_req", "style": "success"}],
        [{"text": f"NUM/SHARE: {bot_settings['num_share']}", "icon_custom_emoji_id": "5352862640592949843", "callback_data": "dxa_num_share", "style": "primary"},
         {"text": f"SUPPORT LINK: {sup}", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "dxa_sup_link", "style": "success"}],
        [{"text": "W. METHODS", "icon_custom_emoji_id": "5190899075968441286", "callback_data": "manage_w_methods", "style": "primary"},
         {"text": f"W. GROUP: {grp}", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "dxa_w_group", "style": "success"}],
        [{"text": "BACK", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}


def w_methods_keyboard():
    kb = []
    for idx, m in enumerate(bot_settings["w_methods"]):
        kb.append([{"text": f"Delete: {m}", "icon_custom_emoji_id": "5420130255174145507",
                    "callback_data": f"del_wm_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Method", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_wm", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "dxa_control", "style": "primary"}])
    return {"inline_keyboard": kb}


def typed_panels_list_keyboard(p_type):
    kb = []
    for idx, p in enumerate(bot_settings["panels"]):
        if p.get("type", "API Panel") != p_type: continue
        a_txt = f"Turn OFF {p['name']}" if p['status'] == 'ON' else f"Turn ON {p['name']}"
        ai = "5318840353510408444" if p['status'] == 'ON' else "5192812028632274956"
        kb.append([
            {"text": a_txt, "icon_custom_emoji_id": ai, "callback_data": f"tog_pnl_{idx}",
             "style": "danger" if p['status'] == 'ON' else "success"},
            {"text": f"{p['name']}", "icon_custom_emoji_id": "5420155432272438703",
             "callback_data": f"conf_pnl_{idx}", "style": "primary"}
        ])
    add_cb = "add_api_panel" if p_type == "API Panel" else "add_cpt_panel"
    kb.append([{"text": "Add New Provider", "icon_custom_emoji_id": "5420323438508155202", "callback_data": add_cb, "style": "success"}])
    kb.append([{"text": "Delete Provider", "icon_custom_emoji_id": "5336944168944047463",
                "callback_data": f"list_del_{'api' if p_type=='API Panel' else 'cpt'}", "style": "danger"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_panels", "style": "primary"}])
    return {"inline_keyboard": kb}


def panel_config_keyboard(idx):
    p = bot_settings["panels"][idx]
    kb = []
    a_txt = "Turn OFF" if p['status'] == 'ON' else "Turn ON"
    ai = "5318840353510408444" if p['status'] == 'ON' else "5192812028632274956"
    kb.append([{"text": a_txt, "icon_custom_emoji_id": ai, "callback_data": f"tog_pnl_{idx}",
                "style": "danger" if p['status'] == 'ON' else "success"}])
    if p["type"] != "Auto Captcha Panel":
        rc = "All (Unlimited)" if p.get('records', 0) == 0 else str(p.get('records'))
        kb.append([{"text": "Set API URL", "icon_custom_emoji_id": "5420517437885943844", "callback_data": f"set_p_api_{idx}", "style": "primary"}])
        kb.append([{"text": "Set Token", "icon_custom_emoji_id": "5353022963132174959", "callback_data": f"set_p_tok_{idx}", "style": "primary"}])
        kb.append([{"text": "🌐 Full API (URL+Token)", "icon_custom_emoji_id": "5420517437885943844", "callback_data": f"set_p_fapi_{idx}", "style": "primary"}])
        kb.append([{"text": f"Set Records: {rc}", "icon_custom_emoji_id": "5192739271886282680", "callback_data": f"set_p_rec_{idx}", "style": "primary"}])
    kb.append([{"text": "Test Connection", "icon_custom_emoji_id": "5352694861990501856", "callback_data": f"test_p_conn_{idx}", "style": "success"}])
    back = "manage_api_panels" if p.get("type", "API Panel") == "API Panel" else "manage_cpt_panels"
    kb.append([{"text": "Back to Providers", "icon_custom_emoji_id": "5267490665117275176", "callback_data": back, "style": "danger"}])
    return {"inline_keyboard": kb}


# ═══════════════════════ HADI (MK Network API v3) ═══════════════════════
def hadi_control_keyboard():
    auto_status = "ON" if bot_settings.get("hadi_auto", False) else "OFF"
    auto_emoji = "5352694861990501856" if auto_status == "ON" else "5420130255174145507"
    api_on = bot_settings.get("hadi_api_on", True)
    api_status = "ON" if api_on else "OFF"
    api_emoji = "5352694861990501856" if api_on else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add Fast X Deo Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_hadi_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_hadi_keys", "style": "danger"}],
        [{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_hadi_range", "style": "success"},
         {"text": "View/Del Ranges", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_hadi_ranges", "style": "danger"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_hadi_auto", "style": "primary"},
         {"text": "Sync Now", "icon_custom_emoji_id": "5465368548702446780", "callback_data": "hadi_sync_now", "style": "primary"}],
        [{"text": f"API Number: {api_status}", "icon_custom_emoji_id": api_emoji, "callback_data": "hadi_api_toggle", "style": "primary"},
         {"text": "Debug API", "icon_custom_emoji_id": "5305517382138112561", "callback_data": "hadi_debug", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def hadi_control_text():
    auto_total = sum(len(v) for v in (bot_settings.get("hadi_ranges") or {}).values())
    man_total = sum(len(v) for v in (bot_settings.get("hadi_manual_ranges") or {}).values())
    all_r = hadi_get_all_ranges()
    lines = [
        "💠 <b>Fast X Deo Control Panel</b>\n",
        f"Total API Keys: {len(bot_settings.get('hadi_keys', []))}",
        f"Countries: {len(all_r)} | Auto Ranges: {auto_total} | Manual: {man_total}",
        f"API Number: {'ON' if bot_settings.get('hadi_api_on', True) else 'OFF'}",
    ]
    if hadi_last_sync["time"]:
        t = datetime.fromtimestamp(hadi_last_sync["time"]).strftime("%H:%M:%S")
        lines.append(f"Last Sync: {t} ({hadi_last_sync['count']} ranges)")
        if hadi_last_sync["error"]:
            lines.append(f"Sync Error: {html.escape(hadi_last_sync['error'])}")
    if hadi_last_error["msg"]:
        lines.append(f"Last API Error: {html.escape(hadi_last_error['msg'])}")
    lines.append("\nManage your Fast X Deo (MK Network) API Keys and Ranges below:")
    return render_body_text("\n".join(lines))


HADI_RANGE_RE = re.compile(r"^\+?(\d{3,15})([Xx]*)$")
HADI_RANGE_KEYS = ("range", "ranges", "range_id", "prefix", "pattern", "number_range", "range_name")
HADI_COUNTRY_KEYS = ("country", "country_name", "countryName", "country_iso", "iso")
HADI_GENERIC_KEYS = ("data", "results", "items", "list", "access_list", "meta", "countries", "services")

hadi_last_error = {"msg": "", "time": 0}
hadi_last_sync = {"time": 0, "count": 0, "error": ""}
hadi_busy = set()
hadi_busy_lock = threading.Lock()


def hadi_log_error(msg):
    hadi_last_error["msg"] = str(msg)[:300]
    hadi_last_error["time"] = time.time()
    print(f"⚠️ [FAST X DEO] {msg}")


def hadi_norm_range(val):
    # "7697xxx" / "+7697XXX" / 7697 -> "7697XXX" / "7697". Returns None if it is not a range.
    s = str(val).strip().replace(" ", "")
    m = HADI_RANGE_RE.match(s)
    if not m:
        return None
    return m.group(1) + m.group(2).upper()


def hadi_country_for(digits, hint=None):
    if hint:
        h = str(hint).strip()
        if len(h) == 2 and h.isalpha():
            name = get_flag_info_html(h.upper(), return_full_name=True)
            return str(name).title() if name else h.upper()
        if h:
            return h.title()
    name = get_flag_info_html(digits, return_full_name=True)
    if not name or str(name).replace("+", "") == digits:
        return f"+{digits[:3]}"
    return str(name).title()


def _hadi_add_range(found, r, country):
    digits = re.sub(r"\D", "", r)
    name = hadi_country_for(digits, country)
    lst = found.setdefault(name, [])
    if r not in lst:
        lst.append(r)


def hadi_extract_ranges(obj, found, country_hint=None, in_range_key=False):
    # Tolerant parser: works with list/dict/nested/{country: [ranges]}/{range: {...}} shapes.
    if isinstance(obj, dict):
        country = country_hint
        for ck in HADI_COUNTRY_KEYS:
            v = obj.get(ck)
            if isinstance(v, str) and v.strip():
                country = v.strip()
                break
        for k, v in obj.items():
            ks = str(k)
            if ks in HADI_RANGE_KEYS:
                hadi_extract_ranges(v, found, country, in_range_key=True)
                continue
            r_key = hadi_norm_range(ks)
            if r_key:
                c2 = country
                if isinstance(v, dict):
                    for ck in HADI_COUNTRY_KEYS:
                        if isinstance(v.get(ck), str) and v.get(ck).strip():
                            c2 = v[ck].strip()
                            break
                _hadi_add_range(found, r_key, c2)
            if isinstance(v, (dict, list)):
                hint = country
                if ks not in HADI_GENERIC_KEYS and not r_key and ks not in HADI_COUNTRY_KEYS:
                    if isinstance(v, list) and v and all(isinstance(x, (str, int)) and not isinstance(x, bool) for x in v):
                        hint = ks
                hadi_extract_ranges(v, found, hint)
    elif isinstance(obj, list):
        for it in obj:
            if isinstance(it, bool):
                continue
            if isinstance(it, str) or (in_range_key and isinstance(it, int)):
                r = hadi_norm_range(it)
                if r:
                    _hadi_add_range(found, r, country_hint)
            elif isinstance(it, (dict, list)):
                hadi_extract_ranges(it, found, country_hint, in_range_key)
    elif isinstance(obj, (str, int)) and in_range_key and not isinstance(obj, bool):
        r = hadi_norm_range(obj)
        if r:
            _hadi_add_range(found, r, country_hint)


def hadi_get_all_ranges():
    # auto (access_list) + manual (admin added) ranges merged: {country: [ranges]}
    merged = {}
    for src in (bot_settings.get("hadi_ranges") or {}, bot_settings.get("hadi_manual_ranges") or {}):
        for c, lst in src.items():
            for r in (lst or []):
                if r not in merged.setdefault(c, []):
                    merged[c].append(r)
    return {c: l for c, l in merged.items() if l}


def hadi_sync_ranges():
    keys = list(bot_settings.get("hadi_keys", []))
    found = {}
    errors = []
    for idx, api_key in enumerate(keys):
        try:
            res = requests.get(f"{HADI_BASE_URL}/access_list", params={"limit": 500},
                               headers={"mknetwork-key": api_key}, timeout=20)
            try:
                resp = res.json()
            except ValueError:
                errors.append(f"key{idx+1}: HTTP {res.status_code} (not JSON)")
                continue
            if isinstance(resp, dict):
                meta = resp.get("meta") or {}
                code = str(meta.get("code", res.status_code))
                if code != "200":
                    errors.append(f"key{idx+1}: {code} {meta.get('message') or meta.get('msg') or resp.get('message') or ''}".strip())
                    continue
                hadi_extract_ranges(resp.get("data", resp), found)
            else:
                hadi_extract_ranges(resp, found)
        except Exception as e:
            errors.append(f"key{idx+1}: {type(e).__name__}")
    total = sum(len(v) for v in found.values())
    if keys and not found and not errors:
        errors.append("No range found in access_list response (use Debug API)")
    err_text = "; ".join(errors)[:300]
    hadi_last_sync.update({"time": time.time(), "count": total, "error": err_text})
    if err_text:
        hadi_log_error(f"access_list: {err_text}")
    if found and found != bot_settings.get("hadi_ranges"):
        bot_settings["hadi_ranges"] = found
        save_local_db()
    return total, err_text


def hadi_range_updater():
    while True:
        try:
            if bot_settings.get("hadi_auto", False) and bot_settings.get("hadi_keys"):
                hadi_sync_ranges()
        except Exception as e:
            hadi_log_error(f"range updater: {e}")
        time.sleep(120)


def hadi_fetch_number(range_list, deadline, exclude=None):
    # Try ranges x keys until one gives a number. Returns ((request_id, number, key_idx), "") or (None, error)
    exclude = exclude or set()
    keys = list(bot_settings.get("hadi_keys", []))
    if not keys:
        return None, "No Fast X Deo API key"
    if not range_list:
        return None, "No range"
    last_err = "Unknown error"
    bad_keys = set()
    for rng in range_list:
        for k_idx, api_key in enumerate(keys):
            if k_idx in bad_keys:
                continue
            if time.time() > deadline:
                return None, last_err
            for attempt in range(2):
                try:
                    headers = {"mknetwork-key": api_key, "Content-Type": "application/json"}
                    res = requests.post(f"{HADI_BASE_URL}/getnum/number", json={"range": rng}, headers=headers, timeout=12)
                    try:
                        resp = res.json()
                    except ValueError:
                        last_err = f"[{rng}] HTTP {res.status_code} (not JSON)"
                        hadi_log_error(last_err)
                        break
                    if not isinstance(resp, dict):
                        last_err = f"[{rng}] unexpected response"
                        hadi_log_error(last_err)
                        break
                    meta = resp.get("meta") or {}
                    code = str(meta.get("code", res.status_code))
                    d = resp.get("data") or {}
                    if not isinstance(d, dict):
                        d = {}
                    rid = d.get("request_id") if d.get("request_id") is not None else d.get("id")
                    num = re.sub(r"\D", "", str(d.get("full_number") or d.get("number") or ""))
                    if code == "200" and rid is not None and num:
                        if num in exclude:
                            last_err = f"[{rng}] duplicate number"
                            break
                        return (str(rid), num, k_idx), ""
                    msg = meta.get("message") or meta.get("msg") or resp.get("message") or resp.get("error") or ""
                    last_err = f"[{rng}] {code} {msg}".strip()
                    hadi_log_error(last_err)
                    if code in ("401", "403"):
                        bad_keys.add(k_idx)
                        break
                    if code == "429" and attempt == 0:
                        time.sleep(1.5)
                        continue
                    break
                except Exception as e:
                    last_err = f"[{rng}] {type(e).__name__}"
                    hadi_log_error(f"{last_err}: {e}")
                    if attempt == 0:
                        continue
    return None, last_err


def hadi_api_candidates(digits, raw=""):
    # Range strings to try for a member typed prefix like 7697 / 7697XXX
    cands = []
    exact = []
    for lst in hadi_get_all_ranges().values():
        for r in lst:
            if re.sub(r"\D", "", r).startswith(digits):
                exact.append(r)
    random.shuffle(exact)
    cands.extend(exact[:5])
    if raw and "X" in raw:
        cands.append(raw)
    cands.append(digits + "XXX")
    cands.append(digits)
    out = []
    for c in cands:
        if c not in out:
            out.append(c)
    return out[:8]


def hadi_fail(call, chat_id, msg_id, text, retry_cb=None):
    if call and call.get("id") and call.get("id") != "internal":
        answer_callback(call["id"], text[:190], show_alert=True)
        return
    kb = []
    if retry_cb:
        kb.append([{"text": "Try Again", "icon_custom_emoji_id": "5465368548702446780", "callback_data": retry_cb, "style": "danger"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_services", "style": "primary"}])
    if msg_id:
        edit_message(chat_id, msg_id, render_body_text(text), reply_markup={"inline_keyboard": kb})
    else:
        send_message(chat_id, render_body_text(text), reply_markup={"inline_keyboard": kb})


def hadi_send_numbers_ui(chat_id, msg_id, nums, again_cb, change_cb, change_text, label="Fast X Deo Number"):
    kb = [[{"text": label, "icon_custom_emoji_id": "5337132498965010628", "callback_data": "ignore", "style": "primary"}]]
    flags_db = bot_settings.get("premium_flags", {})
    country_emoji_html = ""
    for num in nums:
        char_flag, iso = get_flag_and_code(num)
        display_num = f"+{num}"
        flag_emoji_id = "5780471598922337683"
        for flag_code, flag_data in flags_db.items():
            if iso == flag_data.get("iso"):
                if "id" in flag_data:
                    flag_emoji_id = flag_data["id"]
                    country_emoji_html = f'<tg-emoji emoji-id="{flag_emoji_id}">{flag_data["char"]}</tg-emoji>'
                break
        if not country_emoji_html:
            country_emoji_html = char_flag
        kb.append([{"text": f"{display_num}", "icon_custom_emoji_id": flag_emoji_id, "copy_text": {"text": display_num}, "style": "success"}])
    kb.append([{"text": "Change Number", "icon_custom_emoji_id": "5465368548702446780", "callback_data": again_cb, "style": "danger"}])
    kb.append([{"text": change_text, "icon_custom_emoji_id": "5305517382138112561", "callback_data": change_cb, "style": "danger"}])
    kb.append([{"text": "OTP Group", "icon_custom_emoji_id": "5190447043545438788", "url": bot_settings["otp_link"], "style": "primary"}])
    text_numbers = render_body_text(f"{country_emoji_html} NEW NUMBER\n")
    sent_id = None
    if msg_id:
        res = edit_message(chat_id, msg_id, text_numbers, reply_markup={"inline_keyboard": kb})
        if res and res.get("ok"):
            sent_id = msg_id
    if sent_id is None:
        res = send_message(chat_id, text_numbers, reply_markup={"inline_keyboard": kb})
        if res and "result" in res:
            sent_id = res["result"]["message_id"]
    if sent_id is not None:
        user_active_sessions[chat_id] = {"msg_id": sent_id, "nums": nums}


def hadi_deliver(call, chat_id, msg_id, range_list, again_cb, change_cb, change_text, shuffle=True):
    global total_assigned_stats
    now = time.time()
    cd = bot_settings.get("cooldown", 10)
    wait = cd - (now - user_cooldowns.get(chat_id, 0))
    if wait > 0:
        hadi_fail(call, chat_id, msg_id, f"⌛ Please wait {int(wait) + 1}s.", again_cb)
        return
    with hadi_busy_lock:
        if chat_id in hadi_busy:
            if call and call.get("id") and call.get("id") != "internal":
                answer_callback(call["id"], "⌛ Please wait...", show_alert=False)
            return
        hadi_busy.add(chat_id)
    try:
        if not bot_settings.get("hadi_keys") or not range_list:
            hadi_fail(call, chat_id, msg_id, "❌ Fast X Deo Number out of stock or range missing!", again_cb)
            return
        try:
            req_count = max(1, int(bot_settings.get("num_req", 1)))
        except Exception:
            req_count = 1
        deadline = time.time() + 35
        got = []
        last_err = ""
        for _ in range(req_count):
            rl = list(range_list)
            if shuffle:
                random.shuffle(rl)
                rl = rl[:6]
            item, err = hadi_fetch_number(rl, deadline, exclude={g[1] for g in got})
            if not item:
                last_err = err
                break
            got.append(item)
        if not got:
            msg = "❌ No number available right now! Try again."
            if is_admin(chat_id) and last_err:
                msg += f"\n{last_err}"
            hadi_fail(call, chat_id, msg_id, msg, again_cb)
            return
        # success: expire the old number first, then register the new ones
        expire_previous_number(chat_id)
        t_now = time.time()
        nums = []
        for rid, num, k_idx in got:
            hadi_assigned_numbers[rid] = {"owner": chat_id, "number": num, "key_idx": k_idx, "time": t_now}
            assigned_number_rates[num] = float(bot_settings.get("otp_reward", 0.0))
            total_assigned_stats += 1
            nums.append(num)
        user_cooldowns[chat_id] = t_now
        save_db()
        if call and call.get("id") and call.get("id") != "internal":
            answer_callback(call["id"])
        hadi_send_numbers_ui(chat_id, msg_id, nums, again_cb, change_cb, change_text)
    finally:
        with hadi_busy_lock:
            hadi_busy.discard(chat_id)


def hadi_sms_listener():
    while True:
        try:
            now = time.time()
            keys = bot_settings.get("hadi_keys", [])
            # মেয়াদ শেষ (১৫ মিনিটের বেশি) ট্র্যাকিং পরিষ্কার
            _rsl_changed = False
            for rid in [r for r, v in hadi_assigned_numbers.items() if now - v.get("time", now) > 960]:
                if reseller_count_failed(hadi_assigned_numbers.pop(rid, None)):
                    _rsl_changed = True
            if _rsl_changed:
                save_local_db()
            by_key = {}
            for rid, v in list(hadi_assigned_numbers.items()):
                by_key.setdefault(v.get("key_idx", 0), []).append(rid)
            for k_idx, rids in by_key.items():
                if not (0 <= k_idx < len(keys)): continue
                for i in range(0, len(rids), 100):
                    batch_ids = rids[i:i+100]
                    try:
                        headers = {"mknetwork-key": keys[k_idx], "Content-Type": "application/json"}
                        res = requests.post(f"{HADI_BASE_URL}/check/status", json={"request_ids": [int(x) if str(x).isdigit() else x for x in batch_ids]}, headers=headers, timeout=10)
                        resp = res.json()
                        if str((resp.get("meta") or {}).get("code")) != "200":
                            hadi_log_error(f"check/status: {(resp.get('meta') or {}).get('code')} {(resp.get('meta') or {}).get('message', '')}")
                            continue
                        for item in (resp.get("data") or {}).get("results", []):
                            rid = str(item.get("request_id"))
                            if item.get("status") in ("expired", "not_found"):
                                if reseller_count_failed(hadi_assigned_numbers.pop(rid, None)):
                                    save_local_db()
                                continue
                            owner = (hadi_assigned_numbers.get(rid) or {}).get("owner")
                            num = str(item.get("number", "")).replace("+", "")
                            for m in item.get("messages", []) or []:
                                sms_id = str(m.get("sms_id", ""))
                                unique_id = f"HADI_{rid}_{sms_id}"
                                if not sms_id or unique_id in processed_otps: continue
                                processed_otps[unique_id] = None
                                if len(processed_otps) > 5000: processed_otps.popitem(last=False)
                                msg_text = str(m.get("full_sms", ""))
                                otp = str(m.get("otp_code") or "") or extract_otp_code(msg_text) or "CODE"
                                app_name = detect_service(msg_text) or "Fast X Deo Service"
                                if isinstance(owner, str) and owner.startswith("api:"):
                                    # Reseller API number: OTP groups + traffic only, the OTP itself goes to the API inbox
                                    _deliver_otp(num, msg_text, otp, "Fast X Deo", service_hint=app_name)
                                    app_full_name = get_service_info_html(app_name, msg_text)[0]
                                    api_otp_inbox[rid] = {"otp": otp, "number": f"+{num}", "service": app_full_name, "message": msg_text, "time": time.time()}
                                    _rsl_a = hadi_assigned_numbers.get(rid)
                                    if _rsl_a and not _rsl_a.get("ok"):
                                        _rsl_a["ok"] = True
                                        reseller_on_success(owner, rid, num or _rsl_a.get("number", ""))
                                else:
                                    _deliver_otp(num, msg_text, otp, "Fast X Deo", service_hint=app_name,
                                                 assigned_map={num: owner} if owner else None)
                    except Exception:
                        pass
        except Exception:
            pass
        time.sleep(4)


# ═══════════════════════ FAST X RESELLER (Reseller API of the mabin.py bot) ═══════════════════════
# Separate provider. Endpoints (key goes as a parameter, not a header):
#   GET  /access_list?key=KEY                  -> data = {country: [ranges]}
#   POST /getnum/number   (key, range)         -> data = {request_id, full_number}
#   GET  /check/status?key=KEY&request_id=ID   -> data.status waiting|received, data.messages[{sms_id, otp_code, full_sms, service}]
#   GET  /balance?key=KEY                      -> data = {name, balance, used}
fxr_last_error = {"msg": "", "time": 0}
fxr_last_sync = {"time": 0, "count": 0, "error": ""}
fxr_busy = set()
fxr_busy_lock = threading.Lock()


def fxr_log_error(msg):
    fxr_last_error["msg"] = str(msg)[:300]
    fxr_last_error["time"] = time.time()
    print(f"⚠️ [FAST X RESELLER] {msg}")


def fxr_control_keyboard():
    auto_status = "ON" if bot_settings.get("fxr_auto", False) else "OFF"
    auto_emoji = "5352694861990501856" if auto_status == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add Reseller Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_fxr_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_fxr_keys", "style": "danger"}],
        [{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_fxr_range", "style": "success"},
         {"text": "View/Del Ranges", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_fxr_ranges", "style": "danger"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_fxr_auto", "style": "primary"},
         {"text": "Sync Now", "icon_custom_emoji_id": "5465368548702446780", "callback_data": "fxr_sync_now", "style": "primary"}],
        [{"text": "Debug API", "icon_custom_emoji_id": "5305517382138112561", "callback_data": "fxr_debug", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}


def fxr_control_text():
    auto_total = sum(len(v) for v in (bot_settings.get("fxr_ranges") or {}).values())
    man_total = sum(len(v) for v in (bot_settings.get("fxr_manual_ranges") or {}).values())
    all_r = fxr_get_all_ranges()
    lines = [
        "💠 <b>Fast X Reseller Control Panel</b>\n",
        f"URL: {html.escape(FXR_BASE_URL)}",
        f"Total API Keys: {len(bot_settings.get('fxr_keys', []))}",
        f"Countries: {len(all_r)} | Auto Ranges: {auto_total} | Manual: {man_total}",
    ]
    if fxr_last_sync["time"]:
        t = datetime.fromtimestamp(fxr_last_sync["time"]).strftime("%H:%M:%S")
        lines.append(f"Last Sync: {t} ({fxr_last_sync['count']} ranges)")
        if fxr_last_sync["error"]:
            lines.append(f"Sync Error: {html.escape(fxr_last_sync['error'])}")
    if fxr_last_error["msg"]:
        lines.append(f"Last API Error: {html.escape(fxr_last_error['msg'])}")
    lines.append("\nManage your Fast X Reseller API Keys and Ranges below:")
    return render_body_text("\n".join(lines))


def fxr_get_all_ranges():
    # auto (access_list) + manual (admin added) ranges merged: {country: [ranges]}
    merged = {}
    for src in (bot_settings.get("fxr_ranges") or {}, bot_settings.get("fxr_manual_ranges") or {}):
        for c, lst in src.items():
            for r in (lst or []):
                if r not in merged.setdefault(c, []):
                    merged[c].append(r)
    return {c: l for c, l in merged.items() if l}


def fxr_sync_ranges():
    keys = list(bot_settings.get("fxr_keys", []))
    found = {}
    errors = []
    for idx, api_key in enumerate(keys):
        try:
            res = requests.get(f"{FXR_BASE_URL}/access_list", params={"key": api_key}, timeout=20)
            try:
                resp = res.json()
            except ValueError:
                errors.append(f"key{idx+1}: HTTP {res.status_code} (not JSON)")
                continue
            if isinstance(resp, dict):
                meta = resp.get("meta") or {}
                code = str(meta.get("code", res.status_code))
                if code != "200":
                    errors.append(f"key{idx+1}: {code} {meta.get('message') or meta.get('msg') or resp.get('message') or ''}".strip())
                    continue
                hadi_extract_ranges(resp.get("data", resp), found)
            else:
                hadi_extract_ranges(resp, found)
        except Exception as e:
            errors.append(f"key{idx+1}: {type(e).__name__}")
    total = sum(len(v) for v in found.values())
    if keys and not found and not errors:
        errors.append("No range found in access_list response (use Debug API)")
    err_text = "; ".join(errors)[:300]
    fxr_last_sync.update({"time": time.time(), "count": total, "error": err_text})
    if err_text:
        fxr_log_error(f"access_list: {err_text}")
    if found and found != bot_settings.get("fxr_ranges"):
        bot_settings["fxr_ranges"] = found
        save_local_db()
    return total, err_text


def fxr_range_updater():
    while True:
        try:
            if bot_settings.get("fxr_auto", False) and bot_settings.get("fxr_keys"):
                fxr_sync_ranges()
        except Exception as e:
            fxr_log_error(f"range updater: {e}")
        time.sleep(120)


def fxr_fetch_number(range_list, deadline, exclude=None):
    # Try ranges x keys until one gives a number. Returns ((request_id, number, key_idx), "") or (None, error)
    exclude = exclude or set()
    keys = list(bot_settings.get("fxr_keys", []))
    if not keys:
        return None, "No Fast X Reseller API key"
    if not range_list:
        return None, "No range"
    last_err = "Unknown error"
    bad_keys = set()
    for rng in range_list:
        for k_idx, api_key in enumerate(keys):
            if k_idx in bad_keys:
                continue
            if time.time() > deadline:
                return None, last_err
            try:
                tmo = max(5, min(30, deadline - time.time()))
                res = requests.post(f"{FXR_BASE_URL}/getnum/number", data={"key": api_key, "range": rng}, timeout=tmo)
                try:
                    resp = res.json()
                except ValueError:
                    last_err = f"[{rng}] HTTP {res.status_code} (not JSON)"
                    fxr_log_error(last_err)
                    continue
                if not isinstance(resp, dict):
                    last_err = f"[{rng}] unexpected response"
                    fxr_log_error(last_err)
                    continue
                meta = resp.get("meta") or {}
                code = str(meta.get("code", res.status_code))
                d = resp.get("data") or {}
                if not isinstance(d, dict):
                    d = {}
                rid = d.get("request_id") if d.get("request_id") is not None else d.get("id")
                num = re.sub(r"\D", "", str(d.get("full_number") or d.get("number") or ""))
                if code == "200" and rid is not None and num:
                    if num in exclude:
                        last_err = f"[{rng}] duplicate number"
                        continue
                    return (str(rid), num, k_idx), ""
                msg = meta.get("message") or meta.get("msg") or resp.get("message") or resp.get("error") or ""
                last_err = f"[{rng}] {code} {msg}".strip()
                fxr_log_error(last_err)
                if code in ("401", "403", "429"):
                    bad_keys.add(k_idx)
            except Exception as e:
                last_err = f"[{rng}] {type(e).__name__}"
                fxr_log_error(f"{last_err}: {e}")
    return None, last_err


def fxr_deliver(call, chat_id, msg_id, range_list, again_cb, change_cb, change_text, shuffle=True):
    global total_assigned_stats
    now = time.time()
    cd = bot_settings.get("cooldown", 10)
    wait = cd - (now - user_cooldowns.get(chat_id, 0))
    if wait > 0:
        hadi_fail(call, chat_id, msg_id, f"⌛ Please wait {int(wait) + 1}s.", again_cb)
        return
    with fxr_busy_lock:
        if chat_id in fxr_busy:
            if call and call.get("id") and call.get("id") != "internal":
                answer_callback(call["id"], "⌛ Please wait...", show_alert=False)
            return
        fxr_busy.add(chat_id)
    try:
        if not bot_settings.get("fxr_keys") or not range_list:
            hadi_fail(call, chat_id, msg_id, "❌ Fast X Reseller Number out of stock or range missing!", again_cb)
            return
        try:
            req_count = max(1, int(bot_settings.get("num_req", 1)))
        except Exception:
            req_count = 1
        deadline = time.time() + 35
        got = []
        last_err = ""
        for _ in range(req_count):
            rl = list(range_list)
            if shuffle:
                random.shuffle(rl)
                rl = rl[:6]
            item, err = fxr_fetch_number(rl, deadline, exclude={g[1] for g in got})
            if not item:
                last_err = err
                break
            got.append(item)
        if not got:
            msg = "❌ No number available right now! Try again."
            if is_admin(chat_id) and last_err:
                msg += f"\n{last_err}"
            hadi_fail(call, chat_id, msg_id, msg, again_cb)
            return
        # success: expire the old number first, then register the new ones
        expire_previous_number(chat_id)
        t_now = time.time()
        nums = []
        for rid, num, k_idx in got:
            fxr_assigned_numbers[rid] = {"owner": chat_id, "number": num, "key_idx": k_idx, "time": t_now}
            assigned_number_rates[num] = float(bot_settings.get("otp_reward", 0.0))
            total_assigned_stats += 1
            nums.append(num)
        user_cooldowns[chat_id] = t_now
        save_db()
        if call and call.get("id") and call.get("id") != "internal":
            answer_callback(call["id"])
        hadi_send_numbers_ui(chat_id, msg_id, nums, again_cb, change_cb, change_text, label="Fast X Reseller Number")
    finally:
        with fxr_busy_lock:
            fxr_busy.discard(chat_id)


def _fxr_check_one(rid, rec, keys):
    k_idx = rec.get("key_idx", 0)
    if not (0 <= k_idx < len(keys)):
        return rid, None
    try:
        res = requests.get(f"{FXR_BASE_URL}/check/status", params={"key": keys[k_idx], "request_id": rid}, timeout=10)
        return rid, res.json()
    except Exception:
        return rid, None


def fxr_sms_listener():
    while True:
        try:
            now = time.time()
            keys = list(bot_settings.get("fxr_keys", []))
            # numbers older than 16 minutes: stop tracking
            for rid in [r for r, v in list(fxr_assigned_numbers.items()) if now - v.get("time", now) > 960]:
                fxr_assigned_numbers.pop(rid, None)
            items = list(fxr_assigned_numbers.items())
            if items and keys:
                with ThreadPoolExecutor(max_workers=8) as pool:
                    results = list(pool.map(lambda kv: _fxr_check_one(kv[0], kv[1], keys), items))
                for rid, resp in results:
                    try:
                        if not isinstance(resp, dict):
                            continue
                        meta = resp.get("meta") or {}
                        code = str(meta.get("code"))
                        if code == "404":  # unknown / expired on the reseller side
                            fxr_assigned_numbers.pop(rid, None)
                            continue
                        if code != "200":
                            fxr_log_error(f"check/status: {code} {meta.get('message', '')}")
                            continue
                        d = resp.get("data") or {}
                        if d.get("status") != "received":
                            continue
                        rec = fxr_assigned_numbers.get(rid) or {}
                        owner = rec.get("owner")
                        num = str(rec.get("number", "")).replace("+", "")
                        for m in d.get("messages") or []:
                            msg_text = str(m.get("full_sms", ""))
                            otp = str(m.get("otp_code") or "") or extract_otp_code(msg_text) or "CODE"
                            unique_id = f"FXR_{rid}_{m.get('sms_id', '')}_{otp}"
                            if unique_id in processed_otps:
                                continue
                            processed_otps[unique_id] = None
                            if len(processed_otps) > 5000:
                                processed_otps.popitem(last=False)
                            app_name = detect_service(msg_text) or "Fast X Reseller Service"
                            _deliver_otp(num, msg_text, otp, "Fast X Reseller", service_hint=app_name,
                                         assigned_map={num: owner} if owner else None)
                    except Exception as e:
                        fxr_log_error(f"listener item {rid}: {type(e).__name__}: {e}")
        except Exception as e:
            fxr_log_error(f"listener: {type(e).__name__}: {e}")
        time.sleep(4)


# ═══════════════════════ RESELLER API (my bot acts as a panel for other bots — Fast X Deo) ═══════════════════════

def reseller_find_key(raw_key):
    rk = bot_settings.get("reseller_keys", {})
    info = rk.get(raw_key)
    if not info or not info.get("active", True):
        return None
    exp = info.get("expires_at")
    if exp and time.time() > exp:
        return None
    return info

def reseller_log_event(info, request_id, number, otp=None):
    log = info.setdefault("log", [])
    log.insert(0, {"time": time.time(), "request_id": request_id, "number": number, "otp": otp})
    del log[50:]

def reseller_log_set_otp(info, request_id, otp):
    for row in info.get("log", []):
        if row.get("request_id") == request_id:
            row["otp"] = otp
            return

def reseller_api_error(code, message, http=200):
    return jsonify({"meta": {"code": str(code), "message": message}}), http

def reseller_find_by_kid(kid):
    for key, info in bot_settings.get("reseller_keys", {}).items():
        if info.get("kid") == kid:
            return key, info
    return None, None

def reseller_stats(info):
    st = info.setdefault("stats", {})
    st.setdefault("total", 0)
    st.setdefault("success", 0)
    st.setdefault("failed", 0)
    st.setdefault("earned", 0.0)
    st.setdefault("ranges", {})
    return st

def reseller_range_stat(info, label):
    st = reseller_stats(info)
    rs = st["ranges"].setdefault(label, {"total": 0, "success": 0, "failed": 0, "earned": 0.0})
    return rs

def reseller_reward_for(number):
    digits = re.sub(r"\D", "", str(number))
    best_len, best_amt = -1, 0.0
    for rng, amt in (bot_settings.get("reseller_range_rewards") or {}).items():
        r = re.sub(r"\D", "", str(rng))
        if r and digits.startswith(r) and len(r) > best_len:
            try:
                best_amt = float(amt)
            except (TypeError, ValueError):
                continue
            best_len = len(r)
    return best_amt

def reseller_stats_text(info):
    st = reseller_stats(info)
    pending = max(0, st["total"] - st["success"] - st["failed"])
    lines = [f"📊 <b>Stats — {html.escape(info.get('name', 'Key'))}</b>\n",
             f"📦 Total numbers: {st['total']}",
             f"✅ Success: {st['success']}",
             f"❌ Failed: {st['failed']}",
             f"⏳ Waiting: {pending}",
             f"💰 Earned: {st['earned']} tk\n",
             "<b>By range:</b>"]
    rngs = sorted(st["ranges"].items(), key=lambda kv: kv[1].get("total", 0), reverse=True)
    if not rngs:
        lines.append("No data yet.")
    for label, rs in rngs[:20]:
        lines.append(f"• <code>{html.escape(str(label))}</code> — 📦{rs.get('total', 0)} ✅{rs.get('success', 0)} ❌{rs.get('failed', 0)} 💰{rs.get('earned', 0.0)}")
    if len(rngs) > 20:
        lines.append(f"… and {len(rngs) - 20} more range(s)")
    return "\n".join(lines)

def reseller_allstats_text():
    rk = bot_settings.get("reseller_keys", {})
    if not rk:
        return "📊 <b>All Stats</b>\n\nNo reseller keys yet."
    rows = sorted(rk.values(), key=lambda i: reseller_stats(i)["total"], reverse=True)
    t = s = f = 0
    earned = 0.0
    lines = ["📊 <b>All Reseller Stats</b>\n"]
    for info in rows:
        st = reseller_stats(info)
        t += st["total"]; s += st["success"]; f += st["failed"]; earned += st["earned"]
    lines.append(f"📦 Total: {t} | ✅ Success: {s} | ❌ Failed: {f} | 💰 Earned: {round(earned, 4)} tk\n")
    for info in rows[:40]:
        st = reseller_stats(info)
        lines.append(f"• <b>{html.escape(info.get('name', 'Key'))}</b> — 📦{st['total']} ✅{st['success']} ❌{st['failed']} 💰{st['earned']}")
    if len(rows) > 40:
        lines.append(f"… and {len(rows) - 40} more key(s)")
    return "\n".join(lines)

def reseller_log_text(info):
    log = info.get("log", [])
    if not log:
        return render_body_text("📋 <b>No usage yet for this key.</b>")
    lines = [f"📋 <b>Last {len(log)} requests:</b>\n"]
    for row in log[:20]:
        t = datetime.fromtimestamp(row["time"]).strftime("%d %b %H:%M")
        otp = row.get("otp") or "—"
        lines.append(f"• {t} | {html.escape(str(row['number']))} | OTP: {html.escape(str(otp))}")
    return render_body_text("\n".join(lines))

def reseller_rr_text():
    rr = bot_settings.get("reseller_range_rewards") or {}
    lines = ["💰 <b>Range Rewards</b>\n",
             "Reward (tk) added to the key owner's bot balance when an OTP is successful.\n"]
    if rr:
        for r, a in sorted(rr.items()):
            lines.append(f"• <code>{html.escape(str(r))}</code> → {a} tk")
    else:
        lines.append("No rewards set (reward = 0).")
    return "\n".join(lines)

def reseller_rr_keyboard():
    rr = bot_settings.get("reseller_range_rewards") or {}
    kb = [[{"text": "Set Reward", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "rsl_rr_set", "style": "success"}]]
    for r in sorted(rr.keys()):
        kb.append([{"text": f"🗑 {r}", "callback_data": f"rsl_rr_del_{r}", "style": "danger"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "reseller_control", "style": "primary"}])
    return {"inline_keyboard": kb}

def reseller_limits_text(info):
    pm = int(info.get("limit_min", 0) or 0)
    pd = int(info.get("limit_day", 0) or 0)
    return f"{pm if pm else 'no limit'}/min, {pd if pd else 'no limit'}/day"


def reseller_limit_error(info):
    now = time.time()
    pm = int(info.get("limit_min", 0) or 0)
    pd = int(info.get("limit_day", 0) or 0)
    if pm > 0:
        ts = [t for t in (info.get("_ts") or []) if now - t < 60]
        info["_ts"] = ts
        if len(ts) >= pm:
            return f"Rate limit: max {pm} numbers per minute"
    if pd > 0:
        dd = info.get("_day") or {}
        if dd.get("d") != _rsl_today():
            dd = {"d": _rsl_today(), "n": 0}
            info["_day"] = dd
        if dd.get("n", 0) >= pd:
            return f"Daily limit reached: max {pd} numbers per day"
    return None


def reseller_limit_hit(info):
    now = time.time()
    ts = [t for t in (info.get("_ts") or []) if now - t < 60]
    ts.append(now)
    info["_ts"] = ts
    dd = info.get("_day") or {}
    if dd.get("d") != _rsl_today():
        dd = {"d": _rsl_today(), "n": 0}
    dd["n"] = dd.get("n", 0) + 1
    info["_day"] = dd


def _rsl_today():
    return datetime.now().strftime("%Y-%m-%d")


def reseller_public_url():
    return os.environ.get("RESELLER_PUBLIC_URL", "https://nishat-x-fast-production.up.railway.app")


def reseller_show(chat_id, m_id, text, kb=None):
    if m_id:
        edit_message(chat_id, m_id, text, reply_markup=kb)
    else:
        send_message(chat_id, text, reply_markup=kb)


def reseller_count_failed(assign):
    # Called when a number assigned to a reseller key expires without OTP. Returns True if a counter changed.
    if not assign or assign.get("ok"):
        return False
    owner = assign.get("owner")
    if not (isinstance(owner, str) and owner.startswith("api:")):
        return False
    info = bot_settings.get("reseller_keys", {}).get(owner[4:])
    if not info:
        return False
    reseller_stats(info)["failed"] += 1
    reseller_range_stat(info, assign.get("range_label", "?"))["failed"] += 1
    return True


def reseller_credit_owner(uid, reward):
    # Pays the reseller key owner's bot balance. Returns the credited amount.
    try:
        reward = float(reward or 0)
    except (TypeError, ValueError):
        reward = 0.0
    if reward > 0:
        try:
            update_balance(uid, reward)
        except Exception as e:
            print(f"❌ reseller credit {uid}: {e}")
            return 0.0
    try:
        increment_field(uid, "total_otps", 1)
    except Exception:
        pass
    if reward > 0:
        send_message(uid, render_body_text(f"💰 +{round(reward, 4)} tk added"))
        return round(reward, 4)
    return 0.0


def reseller_on_success(owner, rid, num):
    # Called once per request_id when its first OTP arrives: count success + add reward to the owner's bot balance.
    info = bot_settings.get("reseller_keys", {}).get(str(owner)[4:])
    if not info:
        return
    _rec = hadi_assigned_numbers.get(rid) or {}
    label = _rec.get("range_label", "?")
    st = reseller_stats(info)
    rs = reseller_range_stat(info, label)
    st["success"] += 1
    rs["success"] += 1
    amt = reseller_reward_for(num)
    uid = info.get("owner_id")
    if uid:
        credited = reseller_credit_owner(int(uid), amt)
        if credited > 0:
            st["earned"] = round(st.get("earned", 0.0) + credited, 4)
            rs["earned"] = round(rs.get("earned", 0.0) + credited, 4)
    save_local_db()


def reseller_finish_assign(info, rid, num, range_label):
    info["used"] = int(info.get("used", 0)) + 1
    reseller_stats(info)["total"] += 1
    reseller_range_stat(info, range_label)["total"] += 1
    reseller_limit_hit(info)
    reseller_log_event(info, rid, f"+{num}")
    save_db()
    return jsonify({"meta": {"code": "200"}, "data": {"request_id": rid, "full_number": f"+{num}"}})


# ---------- Reseller API routes ----------
flask_app = Flask(__name__) if Flask is not None else None


def reseller_root():
    return jsonify({"status": "ok", "service": "Reseller API"})


def reseller_access_list():
    key = request.args.get("key", "")
    info = reseller_find_key(key)
    if not info:
        return reseller_api_error(401, "Invalid or inactive API key")
    allowed = info.get("ranges")  # None = all ranges allowed
    all_r = {}
    for c, lst in hadi_get_all_ranges().items():
        all_r[c] = list(lst)
    if allowed:
        all_r = {c: [r for r in lst if r in allowed] for c, lst in all_r.items()}
        all_r = {c: l for c, l in all_r.items() if l}
    return jsonify({"meta": {"code": "200"}, "data": all_r})


def reseller_get_number():
    key = request.values.get("key", "")
    rng = request.values.get("range", "")
    info = reseller_find_key(key)
    if not info:
        return reseller_api_error(401, "Invalid or inactive API key")
    digits = re.sub(r"\D", "", rng)
    if len(digits) < 2:
        return reseller_api_error(400, "Missing or invalid 'range' parameter")
    lim_err = reseller_limit_error(info)
    if lim_err:
        return reseller_api_error(429, lim_err)
    allowed = info.get("ranges")
    deadline = time.time() + 25
    candidates = hadi_api_candidates(digits, rng)
    if allowed:
        candidates = [c for c in candidates if c in allowed] or [r for r in allowed if r.startswith(digits)]
        if not candidates:
            return reseller_api_error(403, "Range not allowed for this key")
    item, err = hadi_fetch_number(candidates, deadline)
    if item:
        rid, num, k_idx = item
        range_label = hadi_norm_range(rng) or digits
        hadi_assigned_numbers[rid] = {"owner": f"api:{key}", "number": num, "key_idx": k_idx, "time": time.time(), "range_label": range_label}
        return reseller_finish_assign(info, rid, num, range_label)
    return reseller_api_error(404, err or "No number available")


def reseller_check_status():
    key = request.args.get("key", "")
    rid = request.args.get("request_id", "")
    info = reseller_find_key(key)
    if not info:
        return reseller_api_error(401, "Invalid or inactive API key")
    assign = hadi_assigned_numbers.get(rid)
    if not assign or assign.get("owner") != f"api:{key}":
        return reseller_api_error(404, "Unknown request_id for this key")
    hit = api_otp_inbox.get(rid)
    if not hit:
        return jsonify({"meta": {"code": "200"}, "data": {"status": "waiting", "messages": []}})
    reseller_log_set_otp(info, rid, hit["otp"])
    save_db()
    return jsonify({"meta": {"code": "200"}, "data": {
        "status": "received",
        "messages": [{"sms_id": rid, "otp_code": hit["otp"], "full_sms": hit["message"], "service": hit["service"]}]
    }})


def reseller_balance():
    key = request.args.get("key", "")
    info = reseller_find_key(key)
    if not info:
        return reseller_api_error(401, "Invalid or inactive API key")
    bal = info.get("balance", 0.0)
    owner_uid = info.get("owner_id")
    if owner_uid:
        try:
            bal = get_user(int(owner_uid)).get("balance", 0.0)
        except Exception:
            pass
    return jsonify({"meta": {"code": "200"}, "data": {
        "name": info.get("name", ""), "balance": bal, "used": info.get("used", 0)
    }})


if flask_app is not None:
    flask_app.add_url_rule("/", "reseller_root", reseller_root, methods=["GET"])
    flask_app.add_url_rule("/api/v1/access_list", "reseller_access_list", reseller_access_list, methods=["GET"])
    flask_app.add_url_rule("/api/v1/getnum/number", "reseller_get_number", reseller_get_number, methods=["GET", "POST"])
    flask_app.add_url_rule("/api/v1/check/status", "reseller_check_status", reseller_check_status, methods=["GET"])
    flask_app.add_url_rule("/api/v1/balance", "reseller_balance", reseller_balance, methods=["GET"])


def run_reseller_api():
    if flask_app is None:
        print("⚠️ Flask is not installed: Reseller API is OFF (pip install flask)")
        return
    port = int(os.environ.get("PORT", 8080))
    flask_app.run(host="0.0.0.0", port=port)


# ---------- Reseller admin panel ----------
def reseller_control_text():
    rk = bot_settings.get("reseller_keys", {})
    active = sum(1 for v in rk.values() if v.get("active", True))
    lines = [
        "🌐 <b>Reseller API Panel</b>\n",
        f"Public URL: <code>{html.escape(reseller_public_url())}</code>",
        f"Total Keys: {len(rk)} | Active: {active}",
        "\nOther bots can connect using these endpoints:",
        "• GET /api/v1/access_list?key=XXXX",
        "• GET /api/v1/getnum/number?key=XXXX&range=XXXX",
        "• GET /api/v1/check/status?key=XXXX&request_id=XXXX",
        "• GET /api/v1/balance?key=XXXX",
    ]
    return render_body_text("\n".join(lines))


def reseller_control_keyboard():
    return {"inline_keyboard": [
        [{"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "reseller_view_keys", "style": "danger"}],
        [{"text": "Range Rewards", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "rsl_rr", "style": "success"},
         {"text": "All Stats", "icon_custom_emoji_id": "5352877703043258544", "callback_data": "rsl_allstats", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}


def reseller_key_detail_text(key, info):
    status = "ON 🟢" if info.get("active", True) else "OFF 🔴"
    exp = info.get("expires_at")
    exp_txt = datetime.fromtimestamp(exp).strftime("%d %b %Y") if exp else "Never"
    ranges = info.get("ranges")
    ranges_txt = ", ".join(ranges) if ranges else "All ranges"
    st = reseller_stats(info)
    owner = info.get("owner_id")
    lines = [
        f"🔑 <b>{html.escape(info.get('name','Key'))}</b>\n",
        f"API Key: <code>{key}</code>",
        f"Status: {status}",
        f"Owner User ID: {('<code>' + str(owner) + '</code>') if owner else 'Not set (no rewards)'}",
    ]
    if info.get("tg_username"):
        lines.append(f"Telegram: {html.escape(str(info.get('tg_username')))}")
    if info.get("contact"):
        lines.append(f"Contact: {html.escape(str(info.get('contact')))}")
    lines += [
        f"Numbers: {st['total']} | ✅ {st['success']} | ❌ {st['failed']}",
        f"Earned: {st['earned']} tk",
        f"Limits: {reseller_limits_text(info)}",
        f"Expires: {exp_txt}",
        f"Allowed Ranges: {html.escape(ranges_txt)}",
    ]
    return render_body_text("\n".join(lines))


def reseller_key_detail_kb(kid, info):
    status_txt = "Disable" if info.get("active", True) else "Enable"
    return {"inline_keyboard": [
        [{"text": "🆔 Set Owner ID", "callback_data": f"rsl_owner_{kid}", "style": "primary"},
         {"text": "🌍 Set Ranges", "callback_data": f"reseller_ranges_{kid}", "style": "primary"}],
        [{"text": "⏳ Set Expiry", "callback_data": f"reseller_expiry_{kid}", "style": "primary"},
         {"text": "📊 Stats", "callback_data": f"rsl_stats_{kid}", "style": "success"}],
        [{"text": "📋 View Log", "callback_data": f"reseller_log_{kid}", "style": "success"},
         {"text": "⏱ Set Limits", "callback_data": f"rsl_lim_{kid}", "style": "primary"}],
        [{"text": status_txt, "callback_data": f"reseller_toggle_{kid}", "style": "primary"},
         {"text": "Delete Key", "callback_data": f"reseller_del_{kid}", "style": "danger"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "reseller_view_keys", "style": "primary"}]
    ]}


def _provider_has_service(provider, service):
    su = service.upper()
    if provider in ("zenex", "voltx", "stex"):
        return su in bot_settings.get(f"{provider}_services", {}) and bool(bot_settings[f"{provider}_services"][su])
    return False


def show_get_number_menu(chat_id, msg_id=None):
    def _out(text, kb=None):
        markup = {"inline_keyboard": kb} if kb is not None else None
        if msg_id:
            edit_message(chat_id, msg_id, text, reply_markup=markup)
        else:
            send_message(chat_id, text, reply_markup=markup)
    all_services = set()
    for d in ("stex_services", "voltx_services", "zenex_services"):
        for s in bot_settings.get(d, {}):
            if s.strip() and bot_settings[d][s]: all_services.add(s)
    if not all_services and not bot_settings.get("hadi_keys") and not bot_settings.get("fxr_keys"):
        _out(render_body_text("❌ No services available right now. Please try again later."))
        return
    kb = []
    for svc in sorted(all_services):
        for prov in ["zenex", "voltx", "stex"]:
            if _provider_has_service(prov, svc):
                label = prov.capitalize()
                kb.append([{"text": f"{svc.title()} ({label})", "callback_data": f"gn_{svc.lower()}_{prov}", "style": "primary"}])
    if bot_settings.get("hadi_keys"):
        kb.append([{"text": "Fast X Deo Number", "icon_custom_emoji_id": "5337132498965010628", "callback_data": "hadi_menu", "style": "success"}])
        if bot_settings.get("hadi_api_on", True):
            kb.append([{"text": "API Number", "icon_custom_emoji_id": "5337132498965010628", "callback_data": "hadi_api_menu", "style": "success"}])
    if bot_settings.get("fxr_keys"):
        kb.append([{"text": "Fast X Reseller Number", "icon_custom_emoji_id": "5337132498965010628", "callback_data": "fxr_menu", "style": "success"}])
    kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
    cm = bot_settings["custom_messages"].get("get_number", {})
    _out(render_body_text(cm.get("text", f"{PEM['pin']} Select a service:")), kb)


# ═══════════════════════ HANDLE MESSAGE ═══════════════════════
def handle_message(msg):
    global total_uploaded_stats
    chat_id = msg["chat"]["id"]
    if msg["chat"].get("type", "private") != "private": return
    text = msg.get("text", "")
    register_user_local(chat_id)
    try:
        p = msg.get("from", {})
        name = " ".join(x for x in [p.get("first_name", ""), p.get("last_name", "")] if x).strip() or "User"
        cache_profile(chat_id, name, (p.get("username") or "").lstrip("@"))
    except Exception:
        pass

    if is_user_banned(chat_id):
        send_message(chat_id, render_body_text("🚫 <b>You are banned from using this bot!</b>"))
        return

    if not check_force_join(chat_id):
        send_force_join_msg(chat_id)
        return

    MAIN_CMDS = ["LIVE NUMBERS", "LIVE TRAFFIC", "CASH OUT", "SUPPORT CENTER", "Admin Panel"]
    is_main = text in MAIN_CMDS or text.startswith("/start")
    if is_main:
        user_states.pop(chat_id, None)
        temp_data.pop(chat_id, None)

    if text in ["LIVE NUMBERS", "GET NUMBER"]:
        show_get_number_menu(chat_id); return
    if text in ["LIVE TRAFFIC", "TRAFFIC"]:
        txt, kb = build_traffic_ui()
        send_message(chat_id, txt, reply_markup=kb); return
    if text in ["CASH OUT", "WITHDRAWAL"]:
        user = get_user(chat_id)
        if not bot_settings["withdraw_on"]:
            send_message(chat_id, render_body_text("❌ Withdrawal is currently disabled.")); return
        cm = bot_settings["custom_messages"].get("withdrawal", {})
        txt = (cm.get("text", "CASH OUT")
               .replace("{bal}", f"{user.get('balance', 0):.2f}")
               .replace("{total_otp}", str(user.get("total_otps", 0)))
               .replace("{min_w}", str(bot_settings["min_withdraw"])))
        kb = [[{"text": m, "callback_data": f"sel_wm_{m}", "style": "primary"}] for m in bot_settings["w_methods"]]
        kb.append([{"text": "Close", "callback_data": "close_msg", "style": "danger"}])
        send_message(chat_id, render_body_text(txt), reply_markup={"inline_keyboard": kb}); return
    if text in ["SUPPORT CENTER", "SUPPORT"]:
        cm = bot_settings["custom_messages"].get("support", {})
        link = bot_settings.get("support_link", "")
        kb = [[{"text": "Contact Support", "url": link, "style": "primary"}]] if link else None
        send_message(chat_id, render_body_text(cm.get("text", "Support")), reply_markup={"inline_keyboard": kb} if kb else None); return
    if text == "Admin Panel" and is_admin(chat_id):
        send_message(chat_id, get_admin_text(), reply_markup=admin_panel_keyboard()); return

    # ── State machine ──
    if chat_id in user_states and not is_main:
        state = user_states[chat_id]
        td = temp_data.get(chat_id, {})

        def clear_state():
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)

        # Fast X Deo
        if state == "wait_for_add_hadi_key" and text:
            if not is_admin(chat_id):
                del user_states[chat_id]
                return
            if "hadi_keys" not in bot_settings: bot_settings["hadi_keys"] = []
            bot_settings["hadi_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Fast X Deo API Key Added! Total Keys: {len(bot_settings.get('hadi_keys', []))}"), reply_markup=hadi_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        if state == "wait_for_hadi_range" and text:
            if not is_admin(chat_id):
                del user_states[chat_id]
                return
            man = bot_settings.setdefault("hadi_manual_ranges", {})
            added = 0
            for tok in re.split(r"[\s,;]+", text.strip()):
                r = hadi_norm_range(tok)
                if not r: continue
                name = hadi_country_for(re.sub(r"\D", "", r))
                lst = man.setdefault(name, [])
                if r not in lst:
                    lst.append(r)
                    added += 1
            save_db()
            delete_message(chat_id, msg["message_id"])
            m_id = temp_data.get(chat_id, {}).get("msg_id")
            del user_states[chat_id]
            temp_data.pop(chat_id, None)
            if m_id:
                edit_message(chat_id, m_id, render_body_text(f"✅ Added {added} range(s)!\n\n") + hadi_control_text(), reply_markup=hadi_control_keyboard())
            else:
                send_message(chat_id, hadi_control_text(), reply_markup=hadi_control_keyboard())
            return

        if state == "wait_for_hadi_api_prefix" and text:
            raw = text.strip().replace("+", "").replace(" ", "").upper()
            m = re.match(r"^(\d{3,12})X*$", raw)
            if not m:
                send_message(chat_id, render_body_text("❌ Send 3 to 12 digits like <code>7697</code> or <code>7697XXX</code>"))
                return
            digits = m.group(1)
            t_msg = temp_data.get(chat_id, {}).get("msg_id")
            del user_states[chat_id]
            temp_data.pop(chat_id, None)
            delete_message(chat_id, msg["message_id"])
            if not bot_settings.get("hadi_keys") or not bot_settings.get("hadi_api_on", True):
                hadi_fail(None, chat_id, t_msg, "❌ API Number is not available right now!")
                return
            wait_txt = render_body_text("⌛ <i>Processing... Finding Number...</i>")
            if t_msg:
                edit_message(chat_id, t_msg, wait_txt)
            else:
                wm = send_message(chat_id, wait_txt)
                t_msg = wm.get("result", {}).get("message_id") if wm else None
            hadi_deliver(None, chat_id, t_msg, hadi_api_candidates(digits, raw), f"hadi_a_{digits}", "hadi_api_menu", "Change Range", shuffle=False)
            return

        # Fast X Reseller
        if state == "wait_for_add_fxr_key" and text:
            if not is_admin(chat_id):
                del user_states[chat_id]
                return
            if "fxr_keys" not in bot_settings: bot_settings["fxr_keys"] = []
            bot_settings["fxr_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Fast X Reseller API Key Added! Total Keys: {len(bot_settings.get('fxr_keys', []))}"), reply_markup=fxr_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        if state == "wait_for_fxr_range" and text:
            if not is_admin(chat_id):
                del user_states[chat_id]
                return
            man = bot_settings.setdefault("fxr_manual_ranges", {})
            added = 0
            for tok in re.split(r"[\s,;]+", text.strip()):
                r = hadi_norm_range(tok)
                if not r: continue
                name = hadi_country_for(re.sub(r"\D", "", r))
                lst = man.setdefault(name, [])
                if r not in lst:
                    lst.append(r)
                    added += 1
            save_db()
            delete_message(chat_id, msg["message_id"])
            m_id = temp_data.get(chat_id, {}).get("msg_id")
            del user_states[chat_id]
            temp_data.pop(chat_id, None)
            if m_id:
                edit_message(chat_id, m_id, render_body_text(f"✅ Added {added} range(s)!\n\n") + fxr_control_text(), reply_markup=fxr_control_keyboard())
            else:
                send_message(chat_id, fxr_control_text(), reply_markup=fxr_control_keyboard())
            return

        if state == "wait_reseller_limits" and text:
            if not is_admin(chat_id):
                del user_states[chat_id]
                return
            delete_message(chat_id, msg["message_id"])
            m_id = temp_data.get(chat_id, {}).get("msg_id")
            kid = temp_data.get(chat_id, {}).get("kid")
            parts = text.split()
            if len(parts) != 2 or not all(x.isdigit() for x in parts):
                reseller_show(chat_id, m_id, render_body_text("❌ Send two numbers: <code>per_minute per_day</code> (0 = no limit). Example: <code>10 500</code>"), get_cancel_kb())
                return
            key, info = reseller_find_by_kid(kid) if kid else (None, None)
            del user_states[chat_id]
            temp_data.pop(chat_id, None)
            if info:
                info["limit_min"] = int(parts[0])
                info["limit_day"] = int(parts[1])
                save_db()
                reseller_show(chat_id, m_id, reseller_key_detail_text(key, info), reseller_key_detail_kb(kid, info))
            return

        if state == "wait_reseller_owner_set" and text:
            if not is_admin(chat_id):
                del user_states[chat_id]
                return
            delete_message(chat_id, msg["message_id"])
            m_id = temp_data.get(chat_id, {}).get("msg_id")
            kid = temp_data.get(chat_id, {}).get("kid")
            uid_txt = text.strip()
            key, info = reseller_find_by_kid(kid) if kid else (None, None)
            if not uid_txt.isdigit():
                reseller_show(chat_id, m_id, render_body_text("❌ Invalid User ID. Send numbers only:"), get_cancel_kb())
                return
            del user_states[chat_id]
            temp_data.pop(chat_id, None)
            if info:
                info["owner_id"] = int(uid_txt)
                save_db()
                reseller_show(chat_id, m_id, reseller_key_detail_text(key, info), reseller_key_detail_kb(kid, info))
            return

        if state == "wait_reseller_range_reward" and text:
            if not is_admin(chat_id):
                del user_states[chat_id]
                return
            delete_message(chat_id, msg["message_id"])
            m_id = temp_data.get(chat_id, {}).get("msg_id")
            del user_states[chat_id]
            temp_data.pop(chat_id, None)
            rr = bot_settings.setdefault("reseller_range_rewards", {})
            done_n, bad_n = 0, 0
            for line in text.splitlines():
                line = line.strip()
                if not line:
                    continue
                parts = line.split()
                m_rng = re.fullmatch(r"\+?(\d{2,15})[Xx]*", parts[0]) if len(parts) == 2 else None
                try:
                    amt = float(parts[1]) if len(parts) == 2 else None
                except ValueError:
                    amt = None
                if not m_rng or amt is None or amt < 0:
                    bad_n += 1
                    continue
                if amt == 0:
                    rr.pop(m_rng.group(1), None)
                else:
                    rr[m_rng.group(1)] = round(amt, 4)
                done_n += 1
            if done_n:
                save_db()
            note = f"⚠️ Skipped {bad_n} invalid line(s).\n\n" if bad_n else ""
            reseller_show(chat_id, m_id, render_body_text(note + reseller_rr_text()), reseller_rr_keyboard())
            return

        if state == "wait_reseller_ranges" and text:
            if not is_admin(chat_id):
                del user_states[chat_id]
                return
            delete_message(chat_id, msg["message_id"])
            m_id = temp_data.get(chat_id, {}).get("msg_id")
            kid = temp_data.get(chat_id, {}).get("kid")
            del user_states[chat_id]
            temp_data.pop(chat_id, None)
            key, info = reseller_find_by_kid(kid) if kid else (None, None)
            if info:
                if text.strip().lower() == "all":
                    info["ranges"] = None
                else:
                    rngs = [hadi_norm_range(t) for t in re.split(r"[\s,;]+", text.strip())]
                    rngs = [r for r in rngs if r]
                    info["ranges"] = rngs or None
                save_db()
            if m_id and info:
                edit_message(chat_id, m_id, reseller_key_detail_text(key, info), reply_markup=reseller_key_detail_kb(kid, info))
            return

        if state == "wait_reseller_expiry" and text:
            if not is_admin(chat_id):
                del user_states[chat_id]
                return
            delete_message(chat_id, msg["message_id"])
            m_id = temp_data.get(chat_id, {}).get("msg_id")
            kid = temp_data.get(chat_id, {}).get("kid")
            del user_states[chat_id]
            temp_data.pop(chat_id, None)
            key, info = reseller_find_by_kid(kid) if kid else (None, None)
            if info:
                t = text.strip().lower()
                if t == "never":
                    info["expires_at"] = None
                    save_db()
                else:
                    try:
                        days = max(1, int(t))
                        info["expires_at"] = time.time() + days * 86400
                        save_db()
                    except ValueError:
                        pass
            if m_id and info:
                edit_message(chat_id, m_id, reseller_key_detail_text(key, info), reply_markup=reseller_key_detail_kb(kid, info))
            return

        # User management
        if state == "wait_for_um_bal_uid" and text:
            if not text.strip().isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID"), reply_markup=get_cancel_kb()); return
            tgt = int(text.strip()); d = get_user(tgt)
            td["target_uid"] = tgt; temp_data[chat_id] = td
            user_states[chat_id] = "wait_for_um_bal_amt"
            send_message(chat_id, render_body_text(f"✅ User found!\n💰 Balance: {d.get('balance', 0):.2f}৳\n\nSend amount (e.g. 50 or -50):"), reply_markup=get_cancel_kb()); return
        if state == "wait_for_um_bal_amt" and text:
            try:
                amt = float(text.strip()); tgt = td["target_uid"]
                update_balance(tgt, amt)
                send_message(chat_id, render_body_text(f"✅ Balance updated for {tgt}"), reply_markup=main_menu(chat_id))
                send_message(tgt, render_body_text(f"🔔 Balance adjusted: <b>{amt:+.2f}৳</b> by Admin"))
                clear_state()
            except Exception:
                send_message(chat_id, render_body_text("❌ Invalid amount"), reply_markup=get_cancel_kb())
            return
        if state == "wait_for_um_ban_uid" and text:
            if not text.strip().isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID"), reply_markup=get_cancel_kb()); return
            tgt = int(text.strip()); u = get_user(tgt)
            new = not u.get("banned", False)
            set_user_banned(tgt, new)
            send_message(chat_id, render_body_text(f"✅ User {tgt} {'BANNED 🚫' if new else 'UNBANNED ✅'}"), reply_markup=main_menu(chat_id))
            clear_state(); return
        if state == "wait_for_um_prof_uid" and text:
            if not text.strip().isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID"), reply_markup=get_cancel_kb()); return
            tgt = int(text.strip()); d = get_user(tgt)
            prof = (f"➖➖➖➖➖➖➖➖\n👤 <b>USER PROFILE</b>\n➖➖➖➖➖➖➖➖\n"
                    f"🆔 ID: <code>{tgt}</code>\n💰 Balance: {d.get('balance', 0):.2f}৳\n"
                    f"🔐 OTPs: {d.get('total_otps', 0)}\n✅ Verified: {bool(d.get('verified'))}\n"
                    f"🚫 Banned: {bool(d.get('banned'))}\n➖➖➖➖➖➖➖➖")
            send_message(chat_id, render_body_text(prof),
                         reply_markup={"inline_keyboard": [[{"text": "Back", "callback_data": "user_management", "style": "primary"}]]})
            clear_state(); return

        # Menu design
        if state == "wait_for_menu_text" and text:
            key = td["menu_key"]
            bot_settings["custom_messages"][key]["text"] = extract_premium_html(msg)
            save_db(); delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, td["msg_id"], render_body_text(f"✅ Text updated for {key.upper()}!"),
                         reply_markup=menu_edit_options_keyboard(key))
            clear_state(); return
        if state == "wait_for_menu_btn" and text:
            key = td["menu_key"]
            if "-" in text:
                btn_text, btn_url = [p.strip() for p in text.split("-", 1)]
                emoji_id, emoji_char = None, ""
                for ent in msg.get("entities", []):
                    if ent.get("type") == "custom_emoji":
                        emoji_id = ent.get("custom_emoji_id")
                        off, ln = ent.get("offset", 0), ent.get("length", 0)
                        emoji_char = text.encode('utf-16-le')[off * 2:(off + ln) * 2].decode('utf-16-le')
                        break
                if emoji_char: btn_text = btn_text.replace(emoji_char, "").strip()
                btn = {"text": btn_text, "url": btn_url, "style": "primary"}
                if emoji_id: btn["icon_custom_emoji_id"] = emoji_id
                bot_settings["custom_messages"][key]["buttons"].append(btn)
                save_db(); delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, td["msg_id"], render_body_text(f"✅ Button added to {key.upper()}"),
                             reply_markup=menu_buttons_list_keyboard(key))
            clear_state(); return

        # Emoji
        if state == "wait_for_emoji_extract":
            for ent in msg.get("entities", []):
                if ent.get("type") == "custom_emoji":
                    emoji_id = ent.get("custom_emoji_id")
                    off, ln = ent.get("offset", 0), ent.get("length", 0)
                    emoji_char = msg.get("text", "").encode('utf-16-le')[off * 2:(off + ln) * 2].decode('utf-16-le')
                    temp_data[chat_id] = {"id": emoji_id, "char": emoji_char}
                    user_states[chat_id] = "wait_for_emoji_details"
                    send_message(chat_id, render_body_text(f"✅ Emoji: <code>{emoji_id}</code>\n\nFormat:\n<code>FLAG | 880 | BD | Bangladesh</code>\nOR\n<code>APP | WhatsApp</code>"),
                                 reply_markup=get_cancel_kb())
                    return
            send_message(chat_id, render_body_text("❌ No premium emoji found"), reply_markup=get_cancel_kb()); return
        if state == "wait_for_emoji_details" and text:
            parts = [p.strip() for p in text.split("|")]
            mode = parts[0].upper()
            eid, ch = temp_data[chat_id]["id"], temp_data[chat_id]["char"]
            if mode == "FLAG" and len(parts) == 4:
                bot_settings["premium_flags"][parts[1]] = {"char": ch, "iso": parts[2].upper(), "name": parts[3], "id": eid}
                save_db(); send_message(chat_id, render_body_text("✅ Flag saved!"), reply_markup=emoji_settings_keyboard())
                clear_state()
            elif mode == "APP" and len(parts) == 2:
                bot_settings["premium_apps"][parts[1].upper()] = {"char": ch, "id": eid, "name": parts[1].title()}
                save_db(); send_message(chat_id, render_body_text("✅ App saved!"), reply_markup=emoji_settings_keyboard())
                clear_state()
            else:
                send_message(chat_id, render_body_text("❌ Invalid format"), reply_markup=get_cancel_kb())
            return
        if state in ["wait_for_flag_txt", "wait_for_app_txt"] and "document" in msg:
            doc = msg["document"]
            if not doc["file_name"].endswith(".txt"):
                send_message(chat_id, render_body_text("❌ Only .txt files")); return
            fi = requests.get(f"{BASE_URL}/getFile?file_id={doc['file_id']}").json()
            content = requests.get(f"{FILE_URL}{fi['result']['file_path']}").text
            mode = "flags" if state == "wait_for_flag_txt" else "apps"
            cnt = 0
            if mode == "flags":
                for line in content.splitlines():
                    m = re.search(r'(\{.*\})', line)
                    if m:
                        try:
                            d = json.loads(m.group(1))
                            ch, eid = d.get("emoji"), d.get("id")
                            pm = re.search(r'\((\d+)\)', line[:m.start()])
                            im = re.search(r'\(([A-Za-z]+)\)', line[:m.start()])
                            if pm and im and ch and eid:
                                code, iso = pm.group(1), im.group(1).upper()
                                name = line[:m.start()].replace(f"({code})", "").replace(f"({im.group(1)})", "").replace(ch, "").strip()
                                bot_settings["premium_flags"][code] = {"char": ch, "iso": iso, "name": name, "id": eid}
                                cnt += 1
                        except Exception:
                            pass
            else:
                for line in content.splitlines():
                    m = re.search(r'(\{.*\})', line)
                    if m:
                        try:
                            d = json.loads(m.group(1))
                            ch, eid = d.get("emoji"), d.get("id")
                            name = line[:m.start()].replace(ch or "", "").strip()
                            if ch and eid and name:
                                bot_settings["premium_apps"][name.upper()] = {"char": ch, "id": eid, "name": name}
                                cnt += 1
                        except Exception:
                            pass
            save_db(); send_message(chat_id, render_body_text(f"✅ Loaded {cnt} emojis"), reply_markup=emoji_settings_keyboard())
            clear_state(); return

        if state == "wait_for_broadcast":
            send_message(chat_id, render_body_text("✅ Broadcast started"))
            threading.Thread(target=broadcast_copymessage, args=(chat_id, msg["message_id"])).start()
            clear_state(); return

        if state == "wait_for_txt" and "document" in msg:
            doc = msg["document"]
            if not doc["file_name"].endswith(".txt"):
                send_message(chat_id, render_body_text("❌ Only .txt files")); return
            fi = requests.get(f"{BASE_URL}/getFile?file_id={doc['file_id']}").json()
            content = requests.get(f"{FILE_URL}{fi['result']['file_path']}").text
            temp_data[chat_id] = {"numbers": content.splitlines(), "filename": doc["file_name"]}
            user_states[chat_id] = "wait_for_service"
            send_message(chat_id, render_body_text("✅ File received. Enter service name (e.g. FACEBOOK):"), reply_markup=get_cancel_kb()); return
        if state == "wait_for_service" and text:
            td["service"] = text.upper(); temp_data[chat_id] = td
            user_states[chat_id] = "wait_for_country"
            send_message(chat_id, render_body_text("✅ Enter country name (e.g. BANGLADESH):"), reply_markup=get_cancel_kb()); return
        if state == "wait_for_country" and text:
            td["country"] = text.upper(); temp_data[chat_id] = td
            user_states[chat_id] = "wait_for_file_rate"
            send_message(chat_id, render_body_text("✅ Enter OTP reward rate (e.g. 5.0):"), reply_markup=get_cancel_kb()); return
        if state == "wait_for_file_rate" and text:
            try: rate = float(text.strip())
            except Exception:
                send_message(chat_id, render_body_text("❌ Invalid rate"), reply_markup=get_cancel_kb()); return
            clean = []
            for n in td["numbers"]:
                n = n.strip()
                if n:
                    if not n.startswith('+'): n = '+' + n
                    clean.append(n)
            bid = str(uuid.uuid4())[:8]
            number_batches[bid] = {"filename": td["filename"], "service": td["service"], "country": td["country"], "rate": rate,
                                   "numbers": [{"num": n, "shares": 0, "used_by": []} for n in clean]}
            total_uploaded_stats += len(clean)
            save_db()
            send_message(chat_id, render_body_text(f"✅ {len(clean)} numbers added at {rate}৳ rate"), reply_markup=main_menu(chat_id))
            clear_state(); return

        # Keys
        if state == "wait_for_add_stex_key" and text:
            bot_settings["stex_keys"].append(text.strip()); save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, td["msg_id"], render_body_text(f"✅ Stex key added! Total: {len(bot_settings['stex_keys'])}"),
                         reply_markup=stex_control_keyboard())
            clear_state(); return
        if state == "wait_for_add_voltx_key" and text:
            bot_settings["voltx_keys"].append(text.strip()); save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, td["msg_id"], render_body_text(f"✅ Voltx key added! Total: {len(bot_settings['voltx_keys'])}"),
                         reply_markup=voltx_control_keyboard())
            clear_state(); return
        if state == "wait_for_add_zenex_key" and text:
            bot_settings["zenex_keys"].append(text.strip()); save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, td["msg_id"], render_body_text(f"✅ Zenex key added! Total: {len(bot_settings['zenex_keys'])}"),
                         reply_markup=zenex_control_keyboard())
            clear_state(); return

        # Misc admin adds
        if state == "wait_for_add_fj" and text:
            bot_settings["fj_channels"].append(parse_chat_id(text.strip())); save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, td["msg_id"], render_body_text("✅ Channel added"), reply_markup=fj_settings_keyboard())
            clear_state(); return
        if state == "wait_for_add_adm" and text:
            if not text.strip().isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID"), reply_markup=get_cancel_kb()); return
            bot_settings["admins"].append(int(text.strip())); save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, td["msg_id"], render_body_text("✅ Admin added"), reply_markup=admin_settings_keyboard())
            clear_state(); return
        if state == "wait_for_otp_link" and text:
            bot_settings["otp_link"] = text.strip(); save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, td["msg_id"], render_body_text("✅ OTP link updated"), reply_markup=otp_groups_list_keyboard())
            clear_state(); return
        if state == "wait_for_add_fw_id" and text:
            bot_settings["fw_groups"].append({"chat_id": parse_chat_id(text.strip()), "buttons": []}); save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, td["msg_id"], render_body_text("✅ Forward group added"), reply_markup=otp_groups_list_keyboard())
            clear_state(); return
        if state == "wait_for_add_fw_btn" and text:
            idx = td["fw_idx"]
            if "-" in text:
                bt, bu = [p.strip() for p in text.split("-", 1)]
                bot_settings["fw_groups"][idx]["buttons"].append({"text": bt, "url": bu}); save_db()
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, td["msg_id"], render_body_text("✅ Button added"), reply_markup=specific_fw_group_keyboard(idx))
            clear_state(); return
        if state == "wait_for_add_wm" and text:
            bot_settings["w_methods"].append(text.strip()); save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, td["msg_id"], render_body_text("✅ Method added"), reply_markup=w_methods_keyboard())
            clear_state(); return

        # DXA
        if state == "set_dxa" and text:
            key = td["key"]
            try:
                if key in ("min_withdraw", "otp_reward"):
                    bot_settings[key] = float(text.strip())
                elif key in ("cooldown", "num_req", "num_share"):
                    bot_settings[key] = int(text.strip())
                else:
                    bot_settings[key] = text.strip()
                save_db()
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, td["msg_id"], render_body_text("🕹 <b>XEO CONTROL PANEL</b>"), reply_markup=dxa_control_keyboard())
                clear_state()
            except Exception:
                send_message(chat_id, render_body_text("❌ Invalid value"), reply_markup=get_cancel_kb())
            return

        # Withdrawal
        if state == "wait_for_withdraw_amount" and text:
            try: amt = float(text.strip())
            except Exception:
                send_message(chat_id, render_body_text("❌ Invalid amount"), reply_markup=get_cancel_kb()); return
            method = td["method"]
            min_w = bot_settings["min_withdraw"]
            bal = get_user(chat_id).get("balance", 0.0)
            if amt < min_w or amt > bal:
                send_message(chat_id, render_body_text(f"❌ Invalid amount (min {min_w}৳, max {bal:.2f}৳)"), reply_markup=get_cancel_kb()); return
            temp_data[chat_id]["amount"] = amt
            user_states[chat_id] = "wait_for_withdraw_number"
            send_message(chat_id, render_body_text(f"📱 Send your {method} number:"), reply_markup=get_cancel_kb()); return
        if state == "wait_for_withdraw_number" and text:
            number = text.strip(); amt = td["amount"]; method = td["method"]
            update_balance(chat_id, -amt)
            req_id = str(uuid.uuid4())[:10]
            pending_withdrawals[req_id] = {"user_id": chat_id, "amount": amt, "method": method, "number": number}
            send_message(chat_id, render_body_text(f"✅ Request submitted!\n💳 {method}\n💰 {amt}৳\n📱 {number}\n\nWaiting for admin approval..."))
            admin_txt = (f"💸 <b>NEW WITHDRAWAL</b>\n👤 User: {chat_id}\n💰 Amount: {amt}৳\n"
                         f"🏦 Method: {method}\n📱 Number: <code>{number}</code>\n🆔 REQ: {req_id}")
            admin_kb = {"inline_keyboard": [[
                {"text": "APPROVE", "callback_data": f"wapp_{req_id}", "style": "success"},
                {"text": "REJECT", "callback_data": f"wrej_{req_id}", "style": "danger"}]]}
            for adm in list(bot_settings.get("admins", [OWNER_ID])):
                try: send_message(int(adm), render_body_text(admin_txt), reply_markup=admin_kb)
                except Exception: pass
            clear_state(); return

        # Search
        if state == "wait_for_search_query" and text:
            query = text.strip().replace("+", "").replace(" ", "")
            if len(query) < 3 or not query.isdigit():
                send_message(chat_id, render_body_text("❌ Enter 3-9 digits"), reply_markup=get_cancel_kb()); return
            kb = [[{"text": f"Search: {query}", "callback_data": f"c_n_s_{query}", "style": "primary"}],
                  [{"text": "Close", "callback_data": "close_msg", "style": "danger"}]]
            send_message(chat_id, render_body_text(f"🔍 Search for: {query}"), reply_markup={"inline_keyboard": kb})
            clear_state(); return

        # Panel setup - Auto Captcha
        if state == "wait_for_cpanel_url" and text:
            td["p_data"]["login_url"] = text.strip(); temp_data[chat_id] = td
            user_states[chat_id] = "wait_for_cpanel_user"
            send_message(chat_id, render_body_text("2️⃣ Username:"), reply_markup=get_cancel_kb()); return
        if state == "wait_for_cpanel_user" and text:
            td["p_data"]["username"] = text.strip(); temp_data[chat_id] = td
            user_states[chat_id] = "wait_for_cpanel_pass"
            send_message(chat_id, render_body_text("3️⃣ Password:"), reply_markup=get_cancel_kb()); return
        if state == "wait_for_cpanel_pass" and text:
            td["p_data"]["password"] = text.strip(); temp_data[chat_id] = td
            user_states[chat_id] = "wait_for_cpanel_msg_link"
            send_message(chat_id, render_body_text("4️⃣ Message Link (JSON source):"), reply_markup=get_cancel_kb()); return
        if state == "wait_for_cpanel_msg_link" and text:
            td["p_data"]["msg_link"] = text.strip(); temp_data[chat_id] = td
            user_states[chat_id] = "wait_for_cpanel_num_col_name"
            send_message(chat_id, render_body_text("5️⃣ Number Column Name:"), reply_markup=get_cancel_kb()); return
        if state == "wait_for_cpanel_num_col_name" and text:
            td["p_data"]["num_col_name"] = text.strip(); temp_data[chat_id] = td
            user_states[chat_id] = "wait_for_cpanel_num_col_idx"
            send_message(chat_id, render_body_text("6️⃣ Number Column Serial:"), reply_markup=get_cancel_kb()); return
        if state == "wait_for_cpanel_num_col_idx" and text:
            if text.isdigit():
                td["p_data"]["num_col_idx"] = int(text); temp_data[chat_id] = td
                user_states[chat_id] = "wait_for_cpanel_msg_col_name"
                send_message(chat_id, render_body_text("7️⃣ Message Column Name:"), reply_markup=get_cancel_kb())
            else:
                send_message(chat_id, render_body_text("❌ Invalid"), reply_markup=get_cancel_kb())
            return
        if state == "wait_for_cpanel_msg_col_name" and text:
            td["p_data"]["msg_col_name"] = text.strip(); temp_data[chat_id] = td
            user_states[chat_id] = "wait_for_cpanel_msg_col_idx"
            send_message(chat_id, render_body_text("8️⃣ Message Column Serial:"), reply_markup=get_cancel_kb()); return
        if state == "wait_for_cpanel_msg_col_idx" and text:
            if text.isdigit():
                td["p_data"]["msg_col_idx"] = int(text)
                td["p_data"]["login_status"] = "⏳ Pending Auto-Login..."
                bot_settings["panels"].append(td["p_data"]); save_db()
                send_message(chat_id, render_body_text("✅ Auto Captcha Panel added"), reply_markup=main_menu(chat_id))
                clear_state()
            else:
                send_message(chat_id, render_body_text("❌ Invalid"), reply_markup=get_cancel_kb())
            return

        # API panel setup
        if state in ("wait_for_p_api", "wait_for_p_tok", "wait_for_p_fapi", "wait_for_p_rec") and text:
            idx = td["p_idx"]
            if idx >= len(bot_settings["panels"]): return
            if state == "wait_for_p_api": bot_settings["panels"][idx]["api_url"] = text.strip()
            elif state == "wait_for_p_tok": bot_settings["panels"][idx]["token"] = text.strip()
            elif state == "wait_for_p_fapi": bot_settings["panels"][idx]["full_api_url"] = text.strip()
            elif state == "wait_for_p_rec":
                try: bot_settings["panels"][idx]["records"] = int(text.strip())
                except Exception: bot_settings["panels"][idx]["records"] = 0
            save_db()
            delete_message(chat_id, msg["message_id"])
            p = bot_settings["panels"][idx]
            txt = (f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n"
                   f"<b>Status:</b> {'🟢 ON' if p['status']=='ON' else '🔴 OFF'}\n"
                   f"<b>API URL:</b> <code>{p.get('api_url','None')}</code>\n"
                   f"<b>Token:</b> <code>{p.get('token','None')}</code>\n"
                   f"<b>Full API:</b> <code>{p.get('full_api_url','None')}</code>")
            edit_message(chat_id, td["msg_id"], render_body_text(txt), reply_markup=panel_config_keyboard(idx))
            clear_state(); return

        if state == "wait_for_panel_name" and text:
            p_type = "API Panel" if td["add_type"] == "api" else "Auto Captcha Panel"
            if td["add_type"] == "api":
                bot_settings["panels"].append({"name": text.strip(), "type": p_type, "status": "OFF",
                                               "api_url": "", "token": "", "full_api_url": "", "records": 0})
                save_db(); delete_message(chat_id, msg["message_id"])
                clear_state()
                handle_callback({"message": {"chat": {"id": chat_id}, "message_id": td["msg_id"]},
                                 "data": "manage_api_panels", "id": "internal"})
            else:
                temp_data[chat_id] = {"msg_id": td["msg_id"], "p_data": {"name": text.strip(), "type": p_type, "status": "OFF"}}
                user_states[chat_id] = "wait_for_cpanel_url"
                send_message(chat_id, render_body_text("1️⃣ Login URL (e.g. http://panel.com/login):"), reply_markup=get_cancel_kb())
            return

        # Generic service manager states
        for prefix, prov in [("nx_", "stex"), ("vx_", "voltx"), ("zx_", "zenex")]:
            if state == f"wait_{prefix}_srv_name" and text:
                bot_settings[f"{prov}_services"].setdefault(text.strip().upper(), {})
                save_db(); delete_message(chat_id, msg["message_id"])
                clear_state(); _manage_srv_menu(chat_id, td["msg_id"], prov, "internal"); return
            if state == f"wait_{prefix}_cnt_name" and text:
                srv = td["srv"]
                bot_settings[f"{prov}_services"].setdefault(srv, {}).setdefault(text.strip(), [])
                save_db(); delete_message(chat_id, msg["message_id"])
                clear_state()
                handle_callback({"message": {"chat": {"id": chat_id}, "message_id": td["msg_id"]},
                                 "data": f"{prefix}srv_{srv}", "id": "internal"}); return
            if state == f"wait_{prefix}_addr" and text:
                srv, cnt = td["srv"], td["cnt"]
                rng = text.strip()
                if rng:
                    bot_settings[f"{prov}_services"].setdefault(srv, {}).setdefault(cnt, []).append(rng)
                    save_db()
                delete_message(chat_id, msg["message_id"])
                clear_state()
                handle_callback({"message": {"chat": {"id": chat_id}, "message_id": td["msg_id"]},
                                 "data": f"{prefix}cnt_{srv}_{cnt}", "id": "internal"}); return

        # Add search country (stex/voltx)
        if state == "wait_for_add_sc" and text:
            bot_settings["search_countries"].append(text.strip()); save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, td["msg_id"], render_body_text("🌍 Search Countries:"),
                         reply_markup={"inline_keyboard": [[{"text": "Back", "callback_data": "stex_search_country", "style": "primary"}]]})
            clear_state(); return
        if state == "wait_for_add_vsc" and text:
            bot_settings["voltx_search_countries"].append(text.strip()); save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, td["msg_id"], render_body_text("🌍 Voltx Countries:"),
                         reply_markup={"inline_keyboard": [[{"text": "Back", "callback_data": "voltx_search_country", "style": "primary"}]]})
            clear_state(); return

        return

    if text.startswith("/start"):
        cm = bot_settings["custom_messages"].get("start", {})
        kb = []
        for btn in cm.get("buttons", []):
            b = btn.copy(); b.setdefault("style", "primary")
            kb.append([b])
        reply_kb = {"inline_keyboard": kb} if kb else main_menu(chat_id)
        send_message(chat_id, render_body_text(cm.get("text", "Welcome!")), reply_markup=reply_kb)
        return


# ═══════════════════════ HANDLE CALLBACK ═══════════════════════
PUBLIC_CALLBACKS = {"ignore", "close_msg", "cancel_state", "check_fj", "refresh_traffic",
                    "hadi_menu", "hadi_api_menu", "hadi_api_cancel", "back_to_services", "fxr_menu"}
PUBLIC_PREFIXES = ("gn_", "c_n_s_", "c_n_", "g_c_", "sel_wm_", "hadi_c_", "hadi_a_", "fxr_c_")


def handle_callback(call):
    data = call.get("data", "")
    chat_id = call["message"]["chat"]["id"]
    msg_id = call["message"]["message_id"]

    # Admin gate
    if not is_admin(chat_id) and not (data in PUBLIC_CALLBACKS or data.startswith(PUBLIC_PREFIXES)):
        answer_callback(call["id"], "🚫 Admin only!", True); return

    if data == "ignore":
        answer_callback(call["id"]); return
    if data == "close_msg":
        delete_message(chat_id, msg_id); answer_callback(call["id"]); return
    if data == "cancel_state":
        user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
        delete_message(chat_id, msg_id); answer_callback(call["id"], "Cancelled"); return
    if data == "check_fj":
        if check_force_join(chat_id):
            delete_message(chat_id, msg_id)
            send_message(chat_id, render_body_text("✅ Joined! Welcome."), reply_markup=main_menu(chat_id))
        else:
            answer_callback(call["id"], "❌ Not joined yet", True)
        return
    if data == "back_to_admin":
        user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
        edit_message(chat_id, msg_id, get_admin_text(), reply_markup=admin_panel_keyboard()); answer_callback(call["id"]); return

    # ── GET NUMBER flow ──
    if data.startswith("gn_") and data != "gn_menu":
        parts = data.split("_")
        if len(parts) < 3: answer_callback(call["id"]); return
        service, provider = parts[1], parts[2]
        svc_up = service.upper()

        key_name = f"{provider}_services"
        svc_data = bot_settings.get(key_name, {}).get(svc_up, {})
        if not svc_data:
            answer_callback(call["id"], f"❌ No {service} {provider} stock", True); return
        all_rng = [r for ranges in svc_data.values() for r in ranges]
        if not all_rng:
            answer_callback(call["id"], f"❌ No {service} {provider} ranges", True); return
        target = random.choice(all_rng)
        flag = "_vtx" if provider == "voltx" else "_znx" if provider == "zenex" else ""
        handle_callback({"message": call["message"], "data": f"c_n_s_{target}_{svc_up}{flag}", "id": call["id"]})
        return

    # ── c_n_s_ / c_n_ / g_c_ flows ──
    if data.startswith("c_n_") or data.startswith("g_c_"):
        now = time.time()
        if now - user_cooldowns.get(chat_id, 0) < bot_settings["cooldown"]:
            answer_callback(call["id"], f"⌛ Wait {int(bot_settings['cooldown'] - (now - user_cooldowns.get(chat_id, 0)))}s", True); return
        user_cooldowns[chat_id] = now
        expire_previous_number(chat_id)

        if data.startswith("c_n_s_"):
            is_vtx = data.endswith("_vtx"); is_znx = data.endswith("_znx")
            clean = data[:-4] if (is_vtx or is_znx) else data
            ps = clean.split("_", 4)
            query = ps[3] if len(ps) > 3 else ""
            service_cb = ps[4] if len(ps) > 4 else None
            if not is_vtx and not is_znx:
                allowed = bot_settings.get("search_countries", [])
                if allowed and not any(query.startswith(c) for c in allowed):
                    answer_callback(call["id"], "❌ Country not allowed", True); return

            wait_id = send_message(chat_id, render_body_text("⌛ Finding number...")).get("result", {}).get("message_id")
            fetched = []
            if is_znx or is_vtx:
                keys = bot_settings.get("zenex_keys" if is_znx else "voltx_keys", [])
                url = f"{ZENEX_BASE_URL}/v1/getnum" if is_znx else f"{VOLTX_BASE_URL}/getnum"
                for k in keys:
                    try:
                        h = {"mapikey": k} if is_znx else {"mauthapi": k}
                        r = requests.post(url, json={"range": query}, headers=h, timeout=10).json()
                        if r.get("meta", {}).get("code") == 200 and r.get("data"):
                            n = str(r["data"].get("full_number") or r["data"].get("number") or "").replace("+", "")
                            if not n: n = str(r["data"].get("no_plus_number") or r["data"].get("national_number") or "")
                            if n:
                                fetched.append(n)
                                (zenex_assigned_numbers if is_znx else voltx_assigned_numbers)[n] = chat_id
                                break
                    except Exception:
                        continue
            else:
                for k in bot_settings.get("stex_keys", []):
                    try:
                        r = requests.post(f"{STEX_BASE_URL}/getnum", json={"rid": query}, headers={"mauthapi": k}, timeout=10).json()
                        if r.get("meta", {}).get("code") == 200 and r.get("data"):
                            n = str(r["data"].get("no_plus_number") or r["data"].get("national_number") or "").replace("+", "")
                            if n:
                                fetched.append(n); stex_assigned_numbers[n] = chat_id; break
                    except Exception:
                        continue

            if not fetched:
                delete_message(chat_id, wait_id)
                answer_callback(call["id"], "❌ Out of stock", True); return
            # Record service for traffic detection
            if service_cb:
                for n in fetched:
                    cn = str(n).replace("+", "").replace(" ", "").strip()
                    assigned_number_services[cn] = service_cb.upper()
            save_db()
            kb = []
            if service_cb:
                sname, _ = get_service_info_html(service_cb)
                eid = "5337302974806922068"
                for ak, ad in bot_settings.get("premium_apps", {}).items():
                    if service_cb.upper() in ak or ak in service_cb.upper():
                        eid = ad.get("id", eid); break
                kb.append([{"text": sname, "icon_custom_emoji_id": eid, "callback_data": "ignore", "style": "primary"}])
            for n in fetched:
                dn = n if n.startswith("+") else f"+{n}"
                kb.append([{"text": dn, "icon_custom_emoji_id": get_flag_emoji_id(get_flag_and_code(dn)[1]),
                            "copy_text": {"text": dn}, "style": "success"}])
            srv_ext = f"_{service_cb}" if service_cb else ""
            ext = "_vtx" if is_vtx else "_znx" if is_znx else ""
            kb.append([{"text": "Change Number", "callback_data": f"c_n_s_{query}{srv_ext}{ext}", "style": "danger"}])
            kb.append([{"text": "OTP Group", "url": bot_settings["otp_link"], "style": "primary"}])
            edit_message(chat_id, wait_id, render_body_text(f"{get_flag_info_html(fetched[0])} NEW NUMBER\n"),
                         reply_markup={"inline_keyboard": kb})
            user_active_sessions[chat_id] = {"msg_id": wait_id, "nums": fetched}
            answer_callback(call["id"]); return

        # g_c_ flow
        parts = data.split("_")
        if len(parts) < 4: answer_callback(call["id"]); return
        service, country = parts[2], parts[3]
        target_range = None; flag = ""
        if country in bot_settings.get("zenex_services", {}).get(service.upper(), {}):
            target_range = random.choice(bot_settings["zenex_services"][service.upper()][country]); flag = "_znx"
        elif country in bot_settings.get("voltx_services", {}).get(service.upper(), {}):
            target_range = random.choice(bot_settings["voltx_services"][service.upper()][country]); flag = "_vtx"
        elif country in bot_settings.get("stex_services", {}).get(service.upper(), {}):
            target_range = random.choice(bot_settings["stex_services"][service.upper()][country])
        if target_range:
            user_cooldowns[chat_id] = 0
            handle_callback({"message": call["message"], "data": f"c_n_s_{target_range}_{service.upper()}{flag}", "id": call["id"]})
            return

        # Local file fallback
        indices = []
        for bid, bd in number_batches.items():
            if bd["service"] == service and bd["country"] == country:
                for idx, nobj in enumerate(bd["numbers"]):
                    if chat_id not in nobj.get("used_by", []): indices.append((bid, idx))
        if not indices:
            answer_callback(call["id"], "❌ Out of stock", True); return
        random.shuffle(indices)
        fetched = []
        global total_assigned_stats
        for bid, idx in indices[:bot_settings["num_req"]]:
            nobj = number_batches[bid]["numbers"][idx]
            fetched.append(nobj["num"])
            assigned_number_rates[nobj["num"]] = float(number_batches[bid].get("rate", bot_settings.get("otp_reward", 0.0)))
            assigned_number_services[nobj["num"].replace("+", "")] = service
            nobj["shares"] += 1; nobj["used_by"].append(chat_id); total_assigned_stats += 1
            if nobj["shares"] >= bot_settings.get("num_share", 1):
                nobj["to_remove"] = True; used_numbers_list.append(nobj["num"])
        for bid in number_batches:
            number_batches[bid]["numbers"] = [n for n in number_batches[bid]["numbers"] if not n.get("to_remove")]
        save_db()
        kb = []
        for n in fetched:
            dn = n if n.startswith("+") else f"+{n}"
            kb.append([{"text": dn, "icon_custom_emoji_id": get_flag_emoji_id(get_flag_and_code(dn)[1]),
                        "copy_text": {"text": dn}, "style": "success"}])
        kb.append([{"text": "Change Number", "callback_data": f"c_n_{service}_{country}", "style": "danger"}])
        kb.append([{"text": "OTP Group", "url": bot_settings["otp_link"], "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"{get_flag_info_html(fetched[0])} NEW NUMBER\n"),
                     reply_markup={"inline_keyboard": kb})
        user_active_sessions[chat_id] = {"msg_id": msg_id, "nums": fetched}
        answer_callback(call["id"]); return

    # ── Admin nav ──
    if data == "system_settings":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['gear']} <b>System Settings</b>"),
                     reply_markup=system_settings_keyboard()); answer_callback(call["id"]); return
    if data == "user_management":
        edit_message(chat_id, msg_id, get_user_management_text(), reply_markup=user_management_keyboard()); answer_callback(call["id"]); return
    if data == "um_manage_balance":
        user_states[chat_id] = "wait_for_um_bal_uid"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send User ID:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data == "um_ban_unban":
        user_states[chat_id] = "wait_for_um_ban_uid"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send User ID:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data == "um_user_profile":
        user_states[chat_id] = "wait_for_um_prof_uid"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send User ID:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return

    if data == "menu_design_list":
        edit_message(chat_id, msg_id, render_body_text("🎨 Menu Design Editor"), reply_markup=menu_design_list_keyboard()); answer_callback(call["id"]); return
    if data == "md_reset_defaults":
        bot_settings["custom_messages"] = copy.deepcopy(DEFAULT_CUSTOM_MESSAGES); save_db()
        answer_callback(call["id"], "✅ Reset!", True); return
    if data.startswith("md_edit_"):
        user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
        key = data.replace("md_edit_", "")
        cm = render_body_text(bot_settings["custom_messages"].get(key, {}).get("text", "..."))
        edit_message(chat_id, msg_id, render_body_text(f"🎨 Editing: {key.upper()}\n\nPreview:\n{cm}"),
                     reply_markup=menu_edit_options_keyboard(key))
        answer_callback(call["id"]); return
    if data.startswith("md_text_"):
        key = data.replace("md_text_", ""); user_states[chat_id] = "wait_for_menu_text"
        temp_data[chat_id] = {"msg_id": msg_id, "menu_key": key}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Edit Body: {key.upper()}\n\nSend new text:"),
                     reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data.startswith("md_btns_"):
        key = data.replace("md_btns_", "")
        edit_message(chat_id, msg_id, render_body_text(f"⚙️ Buttons: {key.upper()}"),
                     reply_markup=menu_buttons_list_keyboard(key)); answer_callback(call["id"]); return
    if data.startswith("md_addbtn_"):
        key = data.replace("md_addbtn_", ""); user_states[chat_id] = "wait_for_menu_btn"
        temp_data[chat_id] = {"msg_id": msg_id, "menu_key": key}
        edit_message(chat_id, msg_id, render_body_text(f"➕ Add Button:\n<code>Text - URL</code>"),
                     reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data.startswith("md_delbtn_"):
        p = data.split("_"); key = p[2]; bidx = int(p[3])
        if bidx < len(bot_settings["custom_messages"][key]["buttons"]):
            del bot_settings["custom_messages"][key]["buttons"][bidx]; save_db()
            edit_message(chat_id, msg_id, render_body_text(f"⚙️ Buttons: {key.upper()}"),
                         reply_markup=menu_buttons_list_keyboard(key))
            answer_callback(call["id"], "✅ Deleted", True); return

    # Emoji
    if data == "manage_emojis":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['star']} <b>Premium Emoji</b>"),
                     reply_markup=emoji_settings_keyboard()); answer_callback(call["id"]); return
    if data == "up_flags_txt":
        user_states[chat_id] = "wait_for_flag_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Upload Flag .txt file"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data == "up_apps_txt":
        user_states[chat_id] = "wait_for_app_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Upload App .txt file"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data == "add_single_emoji":
        user_states[chat_id] = "wait_for_emoji_extract"
        edit_message(chat_id, msg_id, render_body_text("📝 Send a premium emoji:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data == "dl_flags_txt":
        c = generate_emoji_txt("flags")
        if c: send_document(chat_id, "Flags.txt", c); answer_callback(call["id"], "✅ Sent")
        else: answer_callback(call["id"], "❌ None", True)
        return
    if data == "dl_apps_txt":
        c = generate_emoji_txt("apps")
        if c: send_document(chat_id, "Apps.txt", c); answer_callback(call["id"], "✅ Sent")
        else: answer_callback(call["id"], "❌ None", True)
        return
    if data == "del_all_flags":
        bot_settings["premium_flags"] = {}; save_db(); answer_callback(call["id"], "✅ Cleared", True); return

    # Broadcast / Upload
    if data == "broadcast_msg":
        user_states[chat_id] = "wait_for_broadcast"
        edit_message(chat_id, msg_id, render_body_text("📢 Send broadcast message:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data == "upload_num":
        user_states[chat_id] = "wait_for_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Upload .txt file"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data == "delete_files":
        kb = [[{"text": f"{bd['filename']} ({len(bd['numbers'])})", "callback_data": f"del_b_{bid}", "style": "danger"}]
              for bid, bd in number_batches.items()]
        kb.append([{"text": "Back", "callback_data": "back_to_admin", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 Delete file:"), reply_markup={"inline_keyboard": kb}); answer_callback(call["id"]); return
    if data.startswith("del_b_"):
        bid = data.split("del_b_")[1]
        if bid in number_batches: del number_batches[bid]; save_db()
        answer_callback(call["id"], "✅ Deleted", True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "delete_files", "id": "internal"}); return
    if data == "show_used":
        kb = {"inline_keyboard": [[{"text": "Download TXT", "callback_data": "dl_used", "style": "primary"}],
                                   [{"text": "Back", "callback_data": "back_to_admin", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(f"✅ Used: {len(used_numbers_list)}"), reply_markup=kb); answer_callback(call["id"]); return
    if data == "show_unused":
        cnt = sum(len(b["numbers"]) for b in number_batches.values())
        kb = {"inline_keyboard": [[{"text": "Download TXT", "callback_data": "dl_unused", "style": "primary"}],
                                   [{"text": "Back", "callback_data": "back_to_admin", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(f"🚀 Unused: {cnt}"), reply_markup=kb); answer_callback(call["id"]); return
    if data == "dl_used":
        if used_numbers_list: send_document(chat_id, "used.txt", "\n".join(used_numbers_list).encode())
        answer_callback(call["id"]); return
    if data == "dl_unused":
        lst = [n["num"] for b in number_batches.values() for n in b["numbers"]]
        if lst: send_document(chat_id, "unused.txt", "\n".join(lst).encode())
        answer_callback(call["id"]); return

    # Withdraw approve/reject
    if data.startswith("wapp_") or data.startswith("wrej_"):
        action = "APPROVE" if data.startswith("wapp_") else "REJECT"
        rid = data.replace("wapp_", "").replace("wrej_", "")
        if rid in pending_withdrawals:
            rd = pending_withdrawals[rid]
            uid, amt, method, num = rd["user_id"], rd["amount"], rd["method"], rd["number"]
            status = "APPROVED" if action == "APPROVE" else "REJECTED"
            ic = "5352694861990501856" if action == "APPROVE" else "5420130255174145507"
            new_text = f"💸 <b>WITHDRAWAL {status}</b>\n👤 User: {uid}\n💰 {amt}৳\n🏦 {method}\n📱 {num}\n🆔 {rid}"
            edit_message(chat_id, msg_id, render_body_text(new_text),
                         reply_markup={"inline_keyboard": [[{"text": status, "icon_custom_emoji_id": ic,
                                                              "callback_data": "ignore", "style": "success" if action=="APPROVE" else "danger"}]]})
            if action == "REJECT":
                update_balance(uid, amt)
                send_message(uid, render_body_text(f"❌ {amt}৳ withdrawal rejected. Refunded."))
            else:
                send_message(uid, render_body_text(f"✅ {amt}৳ withdrawal approved!"))
            del pending_withdrawals[rid]
        else:
            answer_callback(call["id"], "Already processed", True)
        return

    # sel_wm_
    if data.startswith("sel_wm_"):
        method = data.replace("sel_wm_", "")
        bal = get_user(chat_id).get("balance", 0.0)
        if bal < bot_settings["min_withdraw"]:
            answer_callback(call["id"], f"❌ Need {bot_settings['min_withdraw']}৳ min", True); return
        temp_data[chat_id] = {"method": method, "balance": bal, "msg_id": msg_id}
        user_states[chat_id] = "wait_for_withdraw_amount"
        edit_message(chat_id, msg_id, render_body_text(f"💳 {method}\n💰 Balance: {bal:.2f}৳\n\nEnter amount:"),
                     reply_markup=get_cancel_kb())
        answer_callback(call["id"]); return

    if data == "refresh_traffic":
        txt, kb = build_traffic_ui()
        try: edit_message(chat_id, msg_id, txt, reply_markup=kb)
        except Exception: pass
        answer_callback(call["id"]); return

    # ── HADI ──
    if data == "back_to_services":
        user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
        show_get_number_menu(chat_id, msg_id); answer_callback(call["id"]); return

    if data == "hadi_control" and is_admin(chat_id):
        if user_states.get(chat_id) in ("wait_for_add_hadi_key", "wait_for_hadi_range"):
            del user_states[chat_id]
            temp_data.pop(chat_id, None)
        edit_message(chat_id, msg_id, hadi_control_text(), reply_markup=hadi_control_keyboard())
        answer_callback(call["id"]); return

    if data == "toggle_hadi_auto" and is_admin(chat_id):
        bot_settings["hadi_auto"] = not bot_settings.get("hadi_auto", False)
        save_db()
        edit_message(chat_id, msg_id, hadi_control_text(), reply_markup=hadi_control_keyboard())
        answer_callback(call["id"], f"✅ Fast X Deo Auto Range is now {'ON' if bot_settings['hadi_auto'] else 'OFF'}!", show_alert=False); return

    if data == "add_hadi_key" and is_admin(chat_id):
        user_states[chat_id] = "wait_for_add_hadi_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new Fast X Deo (MK Network) API Key:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "hadi_control", "style": "danger"}]]})
        answer_callback(call["id"]); return

    if data == "view_hadi_keys" and is_admin(chat_id):
        kb = []
        for idx, key in enumerate(bot_settings.get("hadi_keys", [])):
            safe_name = key[:10] + "..." if len(key) > 10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_hadi_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "hadi_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select Fast X Deo Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"]); return

    if data.startswith("del_hadi_") and is_admin(chat_id):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("hadi_keys", [])):
            del bot_settings["hadi_keys"][idx]
            # এই কী-এর পেন্ডিং নম্বর ট্র্যাকিং বাদ দেওয়া (ইনডেক্স বদলে যায়)
            hadi_assigned_numbers.clear()
            save_db()
            answer_callback(call["id"], "✅ Fast X Deo Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_hadi_keys", "id": "internal"})
        else:
            answer_callback(call["id"])
        return

    if data == "hadi_menu":
        all_r = hadi_get_all_ranges()
        countries = sorted(all_r.keys())
        if not bot_settings.get("hadi_keys") or not countries:
            msg_t = "❌ Fast X Deo Number out of stock or range missing!"
            if is_admin(chat_id):
                msg_t += "\nAdmin: Fast X Deo Control > Sync Now / Add Range"
            answer_callback(call["id"], msg_t, show_alert=True)
            return
        kb = []
        for c in countries:
            cb = f"hadi_c_{c}"
            if len(cb.encode("utf-8")) > 64:
                continue
            kb.append([{"text": f"{c}", "icon_custom_emoji_id": "5337132498965010628", "callback_data": cb, "style": "primary"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_services", "style": "primary"}])
        answer_callback(call["id"])
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['pin']} Select Country"), reply_markup={"inline_keyboard": kb})
        return

    if data.startswith("hadi_c_"):
        country = data[len("hadi_c_"):]
        ranges = list(hadi_get_all_ranges().get(country, []))
        if not ranges or not bot_settings.get("hadi_keys"):
            answer_callback(call["id"], "❌ Fast X Deo Number out of stock or range missing!", show_alert=True)
            return
        hadi_deliver(call, chat_id, msg_id, ranges, f"hadi_c_{country}", "hadi_menu", "Change Country", shuffle=True)
        return

    if data == "hadi_api_menu":
        if not bot_settings.get("hadi_keys") or not bot_settings.get("hadi_api_on", True):
            answer_callback(call["id"], "❌ API Number is not available right now!", show_alert=True)
            return
        user_states[chat_id] = "wait_for_hadi_api_prefix"
        temp_data[chat_id] = {"msg_id": msg_id}
        txt = (f"{PEM['num']} <b>API Number</b>\n\n"
               "Send 3 to 12 digits.\nExample: <code>7697</code> or <code>7697XXX</code>")
        kb = [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "hadi_api_cancel", "style": "danger"}]]
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"]); return

    if data == "hadi_api_cancel":
        if chat_id in user_states and user_states[chat_id] == "wait_for_hadi_api_prefix":
            del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        answer_callback(call["id"])
        handle_callback({"message": call["message"], "data": "back_to_services", "id": "internal"}); return

    if data.startswith("hadi_a_"):
        digits = re.sub(r"\D", "", data[len("hadi_a_"):])
        if len(digits) < 3 or not bot_settings.get("hadi_keys") or not bot_settings.get("hadi_api_on", True):
            answer_callback(call["id"], "❌ API Number is not available right now!", show_alert=True)
            return
        hadi_deliver(call, chat_id, msg_id, hadi_api_candidates(digits), f"hadi_a_{digits}", "hadi_api_menu", "Change Range", shuffle=False)
        return

    if data == "hadi_api_toggle" and is_admin(chat_id):
        bot_settings["hadi_api_on"] = not bot_settings.get("hadi_api_on", True)
        save_db()
        edit_message(chat_id, msg_id, hadi_control_text(), reply_markup=hadi_control_keyboard())
        answer_callback(call["id"]); return

    if data == "hadi_sync_now" and is_admin(chat_id):
        answer_callback(call["id"], "⏳ Syncing...")
        total, err = hadi_sync_ranges()
        edit_message(chat_id, msg_id, hadi_control_text(), reply_markup=hadi_control_keyboard()); return

    if data == "add_hadi_range" and is_admin(chat_id):
        user_states[chat_id] = "wait_for_hadi_range"
        temp_data[chat_id] = {"msg_id": msg_id}
        txt = "📝 Send Fast X Deo ranges (one per line or separated by space/comma).\nExample:\n<code>880171XXX\n7697XXX</code>"
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "hadi_control", "style": "danger"}]]})
        answer_callback(call["id"]); return

    if data == "view_hadi_ranges" and is_admin(chat_id):
        flat = [(c, r) for c, lst in (bot_settings.get("hadi_manual_ranges") or {}).items() for r in lst]
        if not flat:
            edit_message(chat_id, msg_id, hadi_control_text(), reply_markup=hadi_control_keyboard())
            answer_callback(call["id"], "No manual ranges added yet.", show_alert=True)
            return
        kb = []
        for idx, (c, r) in enumerate(flat[:40]):
            kb.append([{"text": f"Delete {r} ({c})", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_hrng_{idx}", "style": "danger"}])
        kb.append([{"text": "Clear All", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "clear_hadi_ranges", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "hadi_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"🗑 <b>Manual Ranges ({len(flat)}):</b>"), reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"]); return

    if data.startswith("del_hrng_") and is_admin(chat_id):
        try:
            idx = int(data[len("del_hrng_"):])
        except ValueError:
            answer_callback(call["id"]); return
        man = bot_settings.get("hadi_manual_ranges") or {}
        flat = [(c, r) for c, lst in man.items() for r in lst]
        if 0 <= idx < len(flat):
            c, r = flat[idx]
            man[c].remove(r)
            if not man[c]:
                del man[c]
            save_db()
        answer_callback(call["id"])
        handle_callback({"message": call["message"], "data": "view_hadi_ranges", "id": "internal"}); return

    if data == "clear_hadi_ranges" and is_admin(chat_id):
        bot_settings["hadi_manual_ranges"] = {}
        save_db()
        edit_message(chat_id, msg_id, hadi_control_text(), reply_markup=hadi_control_keyboard())
        answer_callback(call["id"]); return

    if data == "hadi_debug" and is_admin(chat_id):
        answer_callback(call["id"])
        keys = bot_settings.get("hadi_keys", [])
        if not keys:
            send_message(chat_id, render_body_text("❌ No Fast X Deo API key added!"))
            return
        try:
            res = requests.get(f"{HADI_BASE_URL}/access_list", params={"limit": 500}, headers={"mknetwork-key": keys[0]}, timeout=20)
            raw = res.text
            found = {}
            try:
                j = res.json()
                hadi_extract_ranges(j.get("data", j) if isinstance(j, dict) else j, found)
            except ValueError:
                pass
            total = sum(len(v) for v in found.values())
            send_document(chat_id, "fast_x_deo_access_list_raw.txt", f"HTTP {res.status_code}\n\n{raw}")
            summary = (f"🔍 <b>Fast X Deo Debug</b>\nHTTP: {res.status_code}\nParsed: {len(found)} countries, {total} ranges\n"
                       f"Last API error: {html.escape(hadi_last_error['msg'] or 'none')}")
            send_message(chat_id, render_body_text(summary))
        except Exception as e:
            send_message(chat_id, render_body_text(f"❌ Debug failed: {html.escape(str(e))}"))
        return

    # ── FAST X RESELLER ──
    if data == "fxr_control" and is_admin(chat_id):
        if user_states.get(chat_id) in ("wait_for_add_fxr_key", "wait_for_fxr_range"):
            del user_states[chat_id]
            temp_data.pop(chat_id, None)
        edit_message(chat_id, msg_id, fxr_control_text(), reply_markup=fxr_control_keyboard())
        answer_callback(call["id"]); return

    if data == "toggle_fxr_auto" and is_admin(chat_id):
        bot_settings["fxr_auto"] = not bot_settings.get("fxr_auto", False)
        save_db()
        edit_message(chat_id, msg_id, fxr_control_text(), reply_markup=fxr_control_keyboard())
        answer_callback(call["id"], f"✅ Fast X Reseller Auto Range is now {'ON' if bot_settings['fxr_auto'] else 'OFF'}!", show_alert=False); return

    if data == "add_fxr_key" and is_admin(chat_id):
        user_states[chat_id] = "wait_for_add_fxr_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new Fast X Reseller API Key:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fxr_control", "style": "danger"}]]})
        answer_callback(call["id"]); return

    if data == "view_fxr_keys" and is_admin(chat_id):
        kb = []
        for idx, key in enumerate(bot_settings.get("fxr_keys", [])):
            safe_name = key[:10] + "..." if len(key) > 10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_fxr_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fxr_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select Fast X Reseller Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"]); return

    if data.startswith("del_fxr_") and is_admin(chat_id):
        try:
            idx = int(data[len("del_fxr_"):])
        except ValueError:
            answer_callback(call["id"]); return
        if 0 <= idx < len(bot_settings.get("fxr_keys", [])):
            del bot_settings["fxr_keys"][idx]
            # pending numbers are tracked by key index, which shifts after a delete
            fxr_assigned_numbers.clear()
            save_db()
            answer_callback(call["id"], "✅ Fast X Reseller Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_fxr_keys", "id": "internal"})
        else:
            answer_callback(call["id"])
        return

    if data == "fxr_menu":
        all_r = fxr_get_all_ranges()
        countries = sorted(all_r.keys())
        if not bot_settings.get("fxr_keys") or not countries:
            msg_t = "❌ Fast X Reseller Number out of stock or range missing!"
            if is_admin(chat_id):
                msg_t += "\nAdmin: Fast X Reseller > Sync Now / Add Range"
            answer_callback(call["id"], msg_t, show_alert=True)
            return
        kb = []
        for c in countries:
            cb = f"fxr_c_{c}"
            if len(cb.encode("utf-8")) > 64:
                continue
            kb.append([{"text": f"{c}", "icon_custom_emoji_id": "5337132498965010628", "callback_data": cb, "style": "primary"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_services", "style": "primary"}])
        answer_callback(call["id"])
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['pin']} Select Country"), reply_markup={"inline_keyboard": kb})
        return

    if data.startswith("fxr_c_"):
        country = data[len("fxr_c_"):]
        ranges = list(fxr_get_all_ranges().get(country, []))
        if not ranges or not bot_settings.get("fxr_keys"):
            answer_callback(call["id"], "❌ Fast X Reseller Number out of stock or range missing!", show_alert=True)
            return
        fxr_deliver(call, chat_id, msg_id, ranges, f"fxr_c_{country}", "fxr_menu", "Change Country", shuffle=True)
        return

    if data == "fxr_sync_now" and is_admin(chat_id):
        answer_callback(call["id"], "⏳ Syncing...")
        total, err = fxr_sync_ranges()
        edit_message(chat_id, msg_id, fxr_control_text(), reply_markup=fxr_control_keyboard()); return

    if data == "add_fxr_range" and is_admin(chat_id):
        user_states[chat_id] = "wait_for_fxr_range"
        temp_data[chat_id] = {"msg_id": msg_id}
        txt = "📝 Send Fast X Reseller ranges (one per line or separated by space/comma).\nExample:\n<code>880171XXX\n7697XXX</code>"
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fxr_control", "style": "danger"}]]})
        answer_callback(call["id"]); return

    if data == "view_fxr_ranges" and is_admin(chat_id):
        flat = [(c, r) for c, lst in (bot_settings.get("fxr_manual_ranges") or {}).items() for r in lst]
        if not flat:
            edit_message(chat_id, msg_id, fxr_control_text(), reply_markup=fxr_control_keyboard())
            answer_callback(call["id"], "No manual ranges added yet.", show_alert=True)
            return
        kb = []
        for idx, (c, r) in enumerate(flat[:40]):
            kb.append([{"text": f"Delete {r} ({c})", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_frng_{idx}", "style": "danger"}])
        kb.append([{"text": "Clear All", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "clear_fxr_ranges", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fxr_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"🗑 <b>Manual Ranges ({len(flat)}):</b>"), reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"]); return

    if data.startswith("del_frng_") and is_admin(chat_id):
        try:
            idx = int(data[len("del_frng_"):])
        except ValueError:
            answer_callback(call["id"]); return
        man = bot_settings.get("fxr_manual_ranges") or {}
        flat = [(c, r) for c, lst in man.items() for r in lst]
        if 0 <= idx < len(flat):
            c, r = flat[idx]
            man[c].remove(r)
            if not man[c]:
                del man[c]
            save_db()
        answer_callback(call["id"])
        handle_callback({"message": call["message"], "data": "view_fxr_ranges", "id": "internal"}); return

    if data == "clear_fxr_ranges" and is_admin(chat_id):
        bot_settings["fxr_manual_ranges"] = {}
        save_db()
        edit_message(chat_id, msg_id, fxr_control_text(), reply_markup=fxr_control_keyboard())
        answer_callback(call["id"]); return

    if data == "fxr_debug" and is_admin(chat_id):
        answer_callback(call["id"])
        keys = bot_settings.get("fxr_keys", [])
        if not keys:
            send_message(chat_id, render_body_text("❌ No Fast X Reseller API key added!"))
            return
        try:
            res = requests.get(f"{FXR_BASE_URL}/access_list", params={"key": keys[0]}, timeout=20)
            raw = res.text
            found = {}
            try:
                j = res.json()
                hadi_extract_ranges(j.get("data", j) if isinstance(j, dict) else j, found)
            except ValueError:
                pass
            total = sum(len(v) for v in found.values())
            bal_line = ""
            try:
                bj = requests.get(f"{FXR_BASE_URL}/balance", params={"key": keys[0]}, timeout=10).json()
                bd = bj.get("data") or {}
                if bd:
                    bal_line = f"\nBalance: {bd.get('balance')} | Used: {bd.get('used')}"
                else:
                    bal_line = f"\nBalance: {(bj.get('meta') or {}).get('message', 'n/a')}"
            except Exception as e:
                bal_line = f"\nBalance: failed ({type(e).__name__})"
            send_document(chat_id, "fast_x_reseller_access_list_raw.txt", f"HTTP {res.status_code}\n\n{raw}")
            summary = (f"🔍 <b>Fast X Reseller Debug</b>\nURL: {html.escape(FXR_BASE_URL)}\nHTTP: {res.status_code}\n"
                       f"Parsed: {len(found)} countries, {total} ranges{bal_line}\n"
                       f"Last API error: {html.escape(fxr_last_error['msg'] or 'none')}")
            send_message(chat_id, render_body_text(summary))
        except Exception as e:
            send_message(chat_id, render_body_text(f"❌ Debug failed: {html.escape(str(e))}"))
        return

    # ── RESELLER API ──
    if data == "reseller_control" and is_admin(chat_id):
        edit_message(chat_id, msg_id, reseller_control_text(), reply_markup=reseller_control_keyboard())
        answer_callback(call["id"]); return

    if data == "reseller_view_keys" and is_admin(chat_id):
        rk = bot_settings.get("reseller_keys", {})
        if not rk:
            answer_callback(call["id"], "No reseller keys yet.", show_alert=True)
            return
        kb = []
        for key, info in rk.items():
            status = "🟢" if info.get("active", True) else "🔴"
            label = f"{status} {info.get('name','Key')} ({info.get('used',0)} used)"
            kb.append([{"text": label, "callback_data": f"reseller_k_{info['kid']}", "style": "primary"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "reseller_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"🔑 <b>Reseller Keys ({len(rk)}):</b>"), reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"]); return

    if data.startswith("reseller_k_") and is_admin(chat_id):
        kid = data[len("reseller_k_"):]
        key, info = reseller_find_by_kid(kid)
        if not info:
            answer_callback(call["id"], "Key not found (maybe deleted).", show_alert=True)
            return
        edit_message(chat_id, msg_id, reseller_key_detail_text(key, info), reply_markup=reseller_key_detail_kb(kid, info))
        answer_callback(call["id"]); return

    if data.startswith("reseller_toggle_") and is_admin(chat_id):
        kid = data[len("reseller_toggle_"):]
        key, info = reseller_find_by_kid(kid)
        if info:
            info["active"] = not info.get("active", True)
            save_db()
        answer_callback(call["id"])
        handle_callback({"message": call["message"], "data": f"reseller_k_{kid}", "id": "internal"}); return

    if data.startswith("reseller_del_") and is_admin(chat_id):
        kid = data[len("reseller_del_"):]
        key, info = reseller_find_by_kid(kid)
        if key:
            del bot_settings["reseller_keys"][key]
            save_db()
        answer_callback(call["id"])
        handle_callback({"message": call["message"], "data": "reseller_view_keys", "id": "internal"}); return

    if data.startswith("reseller_ranges_") and is_admin(chat_id):
        kid = data[len("reseller_ranges_"):]
        user_states[chat_id] = "wait_reseller_ranges"
        temp_data[chat_id] = {"msg_id": msg_id, "kid": kid}
        txt = ("🌍 Send allowed ranges, one per line or space-separated (e.g. <code>880171XXX 91700XXX</code>).\n"
               "Send <code>all</code> to allow every range.")
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup=get_cancel_kb())
        answer_callback(call["id"]); return

    if data.startswith("reseller_expiry_") and is_admin(chat_id):
        kid = data[len("reseller_expiry_"):]
        user_states[chat_id] = "wait_reseller_expiry"
        temp_data[chat_id] = {"msg_id": msg_id, "kid": kid}
        txt = "⏳ Send number of days until this key expires (e.g. <code>30</code>), or <code>never</code> for no expiry."
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup=get_cancel_kb())
        answer_callback(call["id"]); return

    if data.startswith("reseller_log_") and is_admin(chat_id):
        kid = data[len("reseller_log_"):]
        key, info = reseller_find_by_kid(kid)
        if not info:
            answer_callback(call["id"], "Key not found.", show_alert=True)
            return
        kb = {"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"reseller_k_{kid}", "style": "primary"}]]}
        edit_message(chat_id, msg_id, reseller_log_text(info), reply_markup=kb)
        answer_callback(call["id"]); return

    if data.startswith("rsl_lim_") and is_admin(chat_id):
        kid = data[len("rsl_lim_"):]
        key, info = reseller_find_by_kid(kid)
        if not info:
            answer_callback(call["id"], "Key not found.", show_alert=True)
            return
        user_states[chat_id] = "wait_reseller_limits"
        temp_data[chat_id] = {"msg_id": msg_id, "kid": kid}
        edit_message(chat_id, msg_id, render_body_text(f"⏱ Current limits: {reseller_limits_text(info)}\n\nSend <code>per_minute per_day</code> (0 = no limit). Example: <code>10 500</code>"), reply_markup=get_cancel_kb())
        answer_callback(call["id"]); return

    if data == "rsl_rr" and is_admin(chat_id):
        edit_message(chat_id, msg_id, render_body_text(reseller_rr_text()), reply_markup=reseller_rr_keyboard())
        answer_callback(call["id"]); return

    if data == "rsl_rr_set" and is_admin(chat_id):
        user_states[chat_id] = "wait_reseller_range_reward"
        temp_data[chat_id] = {"msg_id": msg_id}
        txt = ("💰 Send <b>range</b> and <b>reward (tk)</b>, one per line:\n"
               "<code>880 0.5</code>\n<code>91700 1</code>\n\n"
               "Send reward <code>0</code> to remove a range.")
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup=get_cancel_kb())
        answer_callback(call["id"]); return

    if data.startswith("rsl_rr_del_") and is_admin(chat_id):
        r_key = data[len("rsl_rr_del_"):]
        bot_settings.get("reseller_range_rewards", {}).pop(r_key, None)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(reseller_rr_text()), reply_markup=reseller_rr_keyboard())
        answer_callback(call["id"]); return

    if data == "rsl_allstats" and is_admin(chat_id):
        kb = {"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "reseller_control", "style": "primary"}]]}
        edit_message(chat_id, msg_id, render_body_text(reseller_allstats_text()), reply_markup=kb)
        answer_callback(call["id"]); return

    if data.startswith("rsl_stats_") and is_admin(chat_id):
        kid = data[len("rsl_stats_"):]
        key, info = reseller_find_by_kid(kid)
        if not info:
            answer_callback(call["id"], "Key not found.", show_alert=True)
            return
        kb = {"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"reseller_k_{kid}", "style": "primary"}]]}
        edit_message(chat_id, msg_id, render_body_text(reseller_stats_text(info)), reply_markup=kb)
        answer_callback(call["id"]); return

    if data.startswith("rsl_owner_") and is_admin(chat_id):
        kid = data[len("rsl_owner_"):]
        user_states[chat_id] = "wait_reseller_owner_set"
        temp_data[chat_id] = {"msg_id": msg_id, "kid": kid}
        edit_message(chat_id, msg_id, render_body_text("🆔 Send the Telegram <b>User ID</b> whose bot balance will receive the OTP rewards for this key (numbers only):"), reply_markup=get_cancel_kb())
        answer_callback(call["id"]); return

    # Stex/Voltx/Zenex control
    if data == "stex_control":
        edit_message(chat_id, msg_id, render_body_text(f"🌐 <b>Stex Control</b>\nKeys: {len(bot_settings.get('stex_keys',[]))}"),
                     reply_markup=stex_control_keyboard()); answer_callback(call["id"]); return
    if data == "toggle_stex_auto":
        bot_settings["stex_auto"] = not bot_settings.get("stex_auto", False); save_db()
        handle_callback({"message": call["message"], "data": "stex_control", "id": call["id"]}); return
    if data == "add_stex_key":
        user_states[chat_id] = "wait_for_add_stex_key"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send Stex Key:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data == "view_stex_keys":
        kb = [[{"text": f"Del: {k[:10]}...", "callback_data": f"del_nxa_{i}", "style": "danger"}]
              for i, k in enumerate(bot_settings.get("stex_keys", []))]
        kb.append([{"text": "Back", "callback_data": "stex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 Stex Keys:"), reply_markup={"inline_keyboard": kb}); answer_callback(call["id"]); return
    if data.startswith("del_nxa_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["stex_keys"]): del bot_settings["stex_keys"][idx]; save_db()
        answer_callback(call["id"], "✅ Deleted", True)
        handle_callback({"message": call["message"], "data": "view_stex_keys", "id": "internal"}); return
    if data == "manage_stex_srv": _manage_srv_menu(chat_id, msg_id, "stex", call["id"]); return
    if data == "stex_search_country":
        kb = [[{"text": f"Del: {c}", "callback_data": f"del_sc_{i}", "style": "danger"}]
              for i, c in enumerate(bot_settings.get("search_countries", []))]
        kb.append([{"text": "Add", "callback_data": "add_search_country", "style": "success"}])
        kb.append([{"text": "Back", "callback_data": "stex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 Search Countries:"), reply_markup={"inline_keyboard": kb}); answer_callback(call["id"]); return
    if data == "add_search_country":
        user_states[chat_id] = "wait_for_add_sc"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send country code:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data.startswith("del_sc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("search_countries", [])): del bot_settings["search_countries"][idx]; save_db()
        answer_callback(call["id"], "✅ Deleted", True)
        handle_callback({"message": call["message"], "data": "stex_search_country", "id": "internal"}); return

    if data == "voltx_control":
        edit_message(chat_id, msg_id, render_body_text(f"⚡ <b>Voltx Control</b>\nKeys: {len(bot_settings.get('voltx_keys',[]))}"),
                     reply_markup=voltx_control_keyboard()); answer_callback(call["id"]); return
    if data == "toggle_voltx_auto":
        bot_settings["voltx_auto"] = not bot_settings.get("voltx_auto", False); save_db()
        handle_callback({"message": call["message"], "data": "voltx_control", "id": call["id"]}); return
    if data == "add_voltx_key":
        user_states[chat_id] = "wait_for_add_voltx_key"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send Voltx Key:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data == "view_voltx_keys":
        kb = [[{"text": f"Del: {k[:10]}...", "callback_data": f"del_vtx_{i}", "style": "danger"}]
              for i, k in enumerate(bot_settings.get("voltx_keys", []))]
        kb.append([{"text": "Back", "callback_data": "voltx_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 Voltx Keys:"), reply_markup={"inline_keyboard": kb}); answer_callback(call["id"]); return
    if data.startswith("del_vtx_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["voltx_keys"]): del bot_settings["voltx_keys"][idx]; save_db()
        answer_callback(call["id"], "✅ Deleted", True)
        handle_callback({"message": call["message"], "data": "view_voltx_keys", "id": "internal"}); return
    if data == "manage_voltx_srv": _manage_srv_menu(chat_id, msg_id, "voltx", call["id"]); return
    if data == "voltx_search_country":
        kb = [[{"text": f"Del: {c}", "callback_data": f"del_vsc_{i}", "style": "danger"}]
              for i, c in enumerate(bot_settings.get("voltx_search_countries", []))]
        kb.append([{"text": "Add", "callback_data": "add_voltx_search_country", "style": "success"}])
        kb.append([{"text": "Back", "callback_data": "voltx_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 Voltx Countries:"), reply_markup={"inline_keyboard": kb}); answer_callback(call["id"]); return
    if data == "add_voltx_search_country":
        user_states[chat_id] = "wait_for_add_vsc"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send range:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data.startswith("del_vsc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("voltx_search_countries", [])): del bot_settings["voltx_search_countries"][idx]; save_db()
        answer_callback(call["id"], "✅ Deleted", True)
        handle_callback({"message": call["message"], "data": "voltx_search_country", "id": "internal"}); return

    if data == "zenex_control":
        edit_message(chat_id, msg_id, render_body_text(f"💠 <b>Zenex Control</b>\nKeys: {len(bot_settings.get('zenex_keys',[]))}"),
                     reply_markup=zenex_control_keyboard()); answer_callback(call["id"]); return
    if data == "toggle_zenex_auto":
        bot_settings["zenex_auto"] = not bot_settings.get("zenex_auto", False); save_db()
        handle_callback({"message": call["message"], "data": "zenex_control", "id": call["id"]}); return
    if data == "add_zenex_key":
        user_states[chat_id] = "wait_for_add_zenex_key"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send Zenex Key:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data == "view_zenex_keys":
        kb = [[{"text": f"Del: {k[:10]}...", "callback_data": f"del_znx_{i}", "style": "danger"}]
              for i, k in enumerate(bot_settings.get("zenex_keys", []))]
        kb.append([{"text": "Back", "callback_data": "zenex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 Zenex Keys:"), reply_markup={"inline_keyboard": kb}); answer_callback(call["id"]); return
    if data.startswith("del_znx_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["zenex_keys"]): del bot_settings["zenex_keys"][idx]; save_db()
        answer_callback(call["id"], "✅ Deleted", True)
        handle_callback({"message": call["message"], "data": "view_zenex_keys", "id": "internal"}); return
    if data == "manage_zenex_srv": _manage_srv_menu(chat_id, msg_id, "zenex", call["id"]); return

    # Generic service manager
    for prefix, prov in [("nx_", "stex"), ("vx_", "voltx"), ("zx_", "zenex")]:
        if data.startswith(prefix):
            _handle_srv_cb(chat_id, msg_id, call, prefix, prov, data); return

    # Force join / admins / otp groups
    if data == "manage_fj":
        edit_message(chat_id, msg_id, render_body_text("🔗 Force Join:"), reply_markup=fj_settings_keyboard()); answer_callback(call["id"]); return
    if data == "toggle_fj":
        bot_settings["fj_on"] = not bot_settings["fj_on"]; save_db()
        edit_message(chat_id, msg_id, render_body_text("🔗 Force Join:"), reply_markup=fj_settings_keyboard()); answer_callback(call["id"]); return
    if data == "add_fj":
        user_states[chat_id] = "wait_for_add_fj"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Channel username/ID:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data.startswith("del_fj_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fj_channels"]): del bot_settings["fj_channels"][idx]; save_db()
        edit_message(chat_id, msg_id, render_body_text("🔗 Force Join:"), reply_markup=fj_settings_keyboard()); answer_callback(call["id"]); return
    if data == "manage_admins":
        edit_message(chat_id, msg_id, render_body_text("👤 Admins:"), reply_markup=admin_settings_keyboard()); answer_callback(call["id"]); return
    if data == "add_adm":
        user_states[chat_id] = "wait_for_add_adm"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send User ID:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data.startswith("del_adm_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["admins"]) and bot_settings["admins"][idx] != OWNER_ID:
            del bot_settings["admins"][idx]; save_db()
        edit_message(chat_id, msg_id, render_body_text("👤 Admins:"), reply_markup=admin_settings_keyboard()); answer_callback(call["id"]); return
    if data == "manage_otp_groups":
        edit_message(chat_id, msg_id, render_body_text("🛡 OTP Groups:"), reply_markup=otp_groups_list_keyboard()); answer_callback(call["id"]); return
    if data == "add_fw":
        user_states[chat_id] = "wait_for_add_fw_id"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Group ID:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data.startswith("manage_fw_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            edit_message(chat_id, msg_id, render_body_text(f"🛡 Group: {bot_settings['fw_groups'][idx]['chat_id']}"),
                         reply_markup=specific_fw_group_keyboard(idx))
        answer_callback(call["id"]); return
    if data.startswith("add_fwbtn_"):
        idx = int(data.split("_")[2]); user_states[chat_id] = "wait_for_add_fw_btn"
        temp_data[chat_id] = {"msg_id": msg_id, "fw_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Format: <code>Text - URL</code>"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data.startswith("del_fwbtn_"):
        p = data.split("_"); idx = int(p[2]); bidx = int(p[3])
        if 0 <= idx < len(bot_settings["fw_groups"]) and bidx < len(bot_settings["fw_groups"][idx]["buttons"]):
            del bot_settings["fw_groups"][idx]["buttons"][bidx]; save_db()
        answer_callback(call["id"], "✅ Deleted", True)
        if 0 <= idx < len(bot_settings["fw_groups"]):
            edit_message(chat_id, msg_id, render_body_text(f"🛡 Group: {bot_settings['fw_groups'][idx]['chat_id']}"),
                         reply_markup=specific_fw_group_keyboard(idx))
        return
    if data.startswith("del_fw_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fw_groups"]): del bot_settings["fw_groups"][idx]; save_db()
        edit_message(chat_id, msg_id, render_body_text("🛡 OTP Groups:"), reply_markup=otp_groups_list_keyboard())
        answer_callback(call["id"], "✅ Deleted", True); return
    if data == "edit_otp_link":
        user_states[chat_id] = "wait_for_otp_link"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 New OTP link:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return

    # Panels
    if data == "manage_panels":
        api = len([p for p in bot_settings["panels"] if p.get("type") == "API Panel"])
        cpt = len([p for p in bot_settings["panels"] if p.get("type") == "Auto Captcha Panel"])
        kb = {"inline_keyboard": [
            [{"text": f"API Panels ({api})", "callback_data": "manage_api_panels", "style": "primary"}],
            [{"text": f"Auto Captcha ({cpt})", "callback_data": "manage_cpt_panels", "style": "success"}],
            [{"text": "Back", "callback_data": "system_settings", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text("⚙️ Panel Management"), reply_markup=kb); answer_callback(call["id"]); return
    if data in ("manage_api_panels", "manage_cpt_panels"):
        p_type = "API Panel" if data == "manage_api_panels" else "Auto Captcha Panel"
        plist = [p for p in bot_settings["panels"] if p.get("type", "API Panel") == p_type]
        edit_message(chat_id, msg_id, render_body_text(f"{p_type}s ({len(plist)})"),
                     reply_markup=typed_panels_list_keyboard(p_type)); answer_callback(call["id"]); return
    if data in ("add_api_panel", "add_cpt_panel"):
        user_states[chat_id] = "wait_for_panel_name"; ptype = "api" if data == "add_api_panel" else "cpt"
        temp_data[chat_id] = {"msg_id": msg_id, "add_type": ptype}
        edit_message(chat_id, msg_id, render_body_text("📝 Send provider name:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data in ("list_del_api", "list_del_cpt"):
        p_type = "API Panel" if data == "list_del_api" else "Auto Captcha Panel"
        kb = [[{"text": f"Delete {p['name']}", "callback_data": f"do_del_pnl_{idx}", "style": "danger"}]
              for idx, p in enumerate(bot_settings["panels"]) if p.get("type", "API Panel") == p_type]
        kb.append([{"text": "Back", "callback_data": f"manage_{'api' if p_type=='API Panel' else 'cpt'}_panels", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 Delete provider:"), reply_markup={"inline_keyboard": kb}); answer_callback(call["id"]); return
    if data.startswith("do_del_pnl_"):
        idx = int(data.split("_")[3])
        if 0 <= idx < len(bot_settings["panels"]):
            ptype = bot_settings["panels"][idx].get("type", "API Panel")
            del bot_settings["panels"][idx]; save_db()
            answer_callback(call["id"], "✅ Deleted", True)
            handle_callback({"message": call["message"], "data": f"manage_{'api' if ptype=='API Panel' else 'cpt'}_panels", "id": "internal"})
        return
    if data.startswith("tog_pnl_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["panels"]):
            p = bot_settings["panels"][idx]
            p["status"] = "ON" if p["status"] == "OFF" else "OFF"; save_db()
            handle_callback({"message": call["message"], "data": f"conf_pnl_{idx}", "id": call["id"]})
        return
    if data.startswith("conf_pnl_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["panels"]):
            p = bot_settings["panels"][idx]
            if p["type"] == "Auto Captcha Panel":
                txt = (f"⚙️ <b>{p['name']}</b>\nType: {p['type']}\nStatus: {'🟢 ON' if p['status']=='ON' else '🔴 OFF'}\n"
                       f"Login: {p.get('login_status','?')}\nURL: <code>{p.get('login_url','')}</code>\nUser: <code>{p.get('username','')}</code>")
            else:
                txt = (f"⚙️ <b>{p['name']}</b>\nType: {p['type']}\nStatus: {'🟢 ON' if p['status']=='ON' else '🔴 OFF'}\n"
                       f"API: <code>{p.get('api_url','None')}</code>\nToken: <code>{p.get('token','None')}</code>\n"
                       f"Full API: <code>{p.get('full_api_url','None')}</code>")
            edit_message(chat_id, msg_id, render_body_text(txt), reply_markup=panel_config_keyboard(idx)); answer_callback(call["id"])
        return
    if data.startswith("set_p_"):
        parts = data.split("_"); idx = int(parts[3])
        state_map = {"api": "wait_for_p_api", "tok": "wait_for_p_tok", "fapi": "wait_for_p_fapi", "rec": "wait_for_p_rec"}
        state = state_map.get(parts[2])
        if state:
            user_states[chat_id] = state; temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
            edit_message(chat_id, msg_id, render_body_text(f"📝 Send value for {parts[2]}:"), reply_markup=get_cancel_kb())
            answer_callback(call["id"])
        return
    if data.startswith("test_p_conn_"):
        idx = int(data.split("_")[3])
        if idx < len(bot_settings["panels"]):
            p = bot_settings["panels"][idx]
            wait = send_message(chat_id, render_body_text("⏳ Testing..."))
            wid = wait.get("result", {}).get("message_id")
            answer_callback(call["id"])
            try:
                if p["type"] == "Auto Captcha Panel":
                    sess = panel_sessions.get(idx)
                    if not sess:
                        if not attempt_auto_login(p, idx):
                            delete_message(chat_id, wid)
                            send_message(chat_id, render_body_text(f"❌ Login failed: {p.get('login_status','')}"))
                            return
                        sess = panel_sessions.get(idx)
                    url = p.get("msg_link", "")
                    if not url.startswith("http"): url = "http://" + url
                    parsed, _ = fetch_cpt_panel_cdrs(p, sess, url)
                else:
                    url = p.get("full_api_url") or p.get("api_url")
                    token = p.get("token", "")
                    if not p.get("full_api_url") and token:
                        url = url.replace("{token}", token).replace("{key}", token)
                    r = requests.get(url, timeout=10)
                    parsed = parse_panel_response(r.text, p)
                delete_message(chat_id, wid)
                if parsed:
                    txt = "✅ Success!\n\nSamples:\n"
                    for i, s in enumerate(parsed[:3]):
                        txt += f"{i+1}. <code>{s['number']}</code> → <code>{s['otp']}</code>\n<code>{html.escape(str(s['message'])[:100])}</code>\n\n"
                    send_message(chat_id, render_body_text(txt))
                else:
                    send_message(chat_id, render_body_text("⚠️ Connected but no OTP data"))
            except Exception as e:
                if wid: delete_message(chat_id, wid)
                send_message(chat_id, render_body_text(f"❌ Error: {html.escape(str(e)[:200])}"))
        return

    # XEO
    if data == "dxa_control":
        user_states.pop(chat_id, None)
        edit_message(chat_id, msg_id, render_body_text("🕹 <b>XEO CONTROL PANEL</b>"), reply_markup=dxa_control_keyboard()); answer_callback(call["id"]); return
    if data == "dxa_toggle_w":
        bot_settings["withdraw_on"] = not bot_settings["withdraw_on"]; save_db()
        edit_message(chat_id, msg_id, render_body_text("🕹 <b>XEO CONTROL</b>"), reply_markup=dxa_control_keyboard()); answer_callback(call["id"]); return
    if data == "manage_w_methods":
        edit_message(chat_id, msg_id, render_body_text("💳 Methods:"), reply_markup=w_methods_keyboard()); answer_callback(call["id"]); return
    if data == "add_wm":
        user_states[chat_id] = "wait_for_add_wm"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Method name:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data.startswith("del_wm_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["w_methods"]): del bot_settings["w_methods"][idx]; save_db()
        edit_message(chat_id, msg_id, render_body_text("💳 Methods:"), reply_markup=w_methods_keyboard()); answer_callback(call["id"]); return
    if data.startswith("dxa_"):
        key = data.replace("dxa_", "")
        key_map = {"min_w": "min_withdraw", "otp_r": "otp_reward", "cool": "cooldown",
                   "num_req": "num_req", "num_share": "num_share", "sup_link": "support_link", "w_group": "w_group"}
        if key in key_map:
            temp_data[chat_id] = {"msg_id": msg_id, "key": key_map[key]}; user_states[chat_id] = "set_dxa"
            edit_message(chat_id, msg_id, render_body_text(f"📝 Send value for <code>{key_map[key]}</code>:"),
                         reply_markup=get_cancel_kb()); answer_callback(call["id"])
        return

    answer_callback(call["id"])


def _manage_srv_menu(chat_id, msg_id, prov, cb_id):
    key = f"{prov}_services"
    prefix = {"stex": "nx", "voltx": "vx", "zenex": "zx"}[prov]
    kb = [[{"text": srv, "callback_data": f"{prefix}_srv_{srv}", "style": "primary"}]
          for srv in bot_settings.get(key, {})]
    kb.append([{"text": "Add Service", "callback_data": f"{prefix}_add_srv", "style": "success"}])
    kb.append([{"text": "Back", "callback_data": f"{prov}_control", "style": "primary"}])
    edit_message(chat_id, msg_id, render_body_text(f"📦 {prov.title()} Services:"), reply_markup={"inline_keyboard": kb})
    answer_callback(cb_id)


def _handle_srv_cb(chat_id, msg_id, call, prefix, prov, data):
    key = f"{prov}_services"
    if data == f"{prefix}add_srv":
        user_states[chat_id] = f"wait_{prefix}_srv_name"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Service name:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data.startswith(f"{prefix}srv_"):
        srv = data.replace(f"{prefix}srv_", "")
        kb = [[{"text": f"{c} ({len(bot_settings[key][srv][c])} ranges)", "callback_data": f"{prefix}cnt_{srv}_{c}", "style": "primary"}]
              for c in bot_settings.get(key, {}).get(srv, {})]
        kb.append([{"text": "Add Country", "callback_data": f"{prefix}add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "callback_data": f"{prefix}del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "callback_data": f"manage_{prov}_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 {srv}"), reply_markup={"inline_keyboard": kb}); answer_callback(call["id"]); return
    if data.startswith(f"{prefix}add_cnt_"):
        srv = data.replace(f"{prefix}add_cnt_", ""); user_states[chat_id] = f"wait_{prefix}_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Country for {srv}:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data.startswith(f"{prefix}cnt_"):
        p = data.split("_"); srv, cnt = p[2], p[3]
        ranges = bot_settings.get(key, {}).get(srv, {}).get(cnt, [])
        kb, row = [], []
        for r in ranges:
            row.append({"text": f"Del {r}", "callback_data": f"{prefix}dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2: kb.append(row); row = []
        if row: kb.append(row)
        kb.append([{"text": "Add Range", "callback_data": f"{prefix}addr_{srv}_{cnt}", "style": "success"}])
        kb.append([{"text": "Del Country", "callback_data": f"{prefix}del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "callback_data": f"{prefix}srv_{srv}", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📍 {srv} / {cnt} ({len(ranges)} ranges)"),
                     reply_markup={"inline_keyboard": kb}); answer_callback(call["id"]); return
    if data.startswith(f"{prefix}addr_"):
        p = data.split("_"); srv, cnt = p[2], p[3]
        user_states[chat_id] = f"wait_{prefix}_addr"; temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Range for {cnt}:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data.startswith(f"{prefix}dr_"):
        p = data.split("_"); srv, cnt, rng = p[2], p[3], p[4]
        if rng in bot_settings.get(key, {}).get(srv, {}).get(cnt, []):
            bot_settings[key][srv][cnt].remove(rng); save_db()
        answer_callback(call["id"], "✅ Deleted", True)
        handle_callback({"message": call["message"], "data": f"{prefix}cnt_{srv}_{cnt}", "id": "internal"}); return
    if data.startswith(f"{prefix}del_srv_"):
        srv = data.replace(f"{prefix}del_srv_", "")
        if srv in bot_settings.get(key, {}): del bot_settings[key][srv]; save_db()
        answer_callback(call["id"], "✅ Deleted", True); _manage_srv_menu(chat_id, msg_id, prov, "internal"); return
    if data.startswith(f"{prefix}del_cnt_"):
        p = data.split("_"); srv, cnt = p[3], p[4]
        if cnt in bot_settings.get(key, {}).get(srv, {}): del bot_settings[key][srv][cnt]; save_db()
        answer_callback(call["id"], "✅ Deleted", True)
        handle_callback({"message": call["message"], "data": f"{prefix}srv_{srv}", "id": "internal"}); return


# ═══════════════════════ LISTENERS ═══════════════════════
def _sms_listener_thread(provider, base_url, header_name, keys_key, assigned_map, method):
    while True:
        try:
            for k in list(bot_settings.get(keys_key, [])):
                try:
                    if method == "success_otp":
                        r = requests.get(f"{base_url}/success-otp", headers={header_name: k}, timeout=10).json()
                        if r.get("meta", {}).get("code") == 200 and "data" in r and "otps" in r["data"]:
                            for item in r["data"]["otps"]:
                                num = str(item.get("number", "")).replace("+", "")
                                msg = str(item.get("message", ""))
                                otp = extract_otp_code(msg) or "CODE"
                                oid = str(item.get("otp_id", otp))
                                _deliver_otp(num, msg, otp, provider, assigned_map=assigned_map)
                    else:  # zenex
                        r = requests.get(f"{base_url}/v1/numsuccess/info", headers={header_name: k}, timeout=10).json()
                        if r.get("meta", {}).get("code") == 200 and "data" in r and "otps" in r["data"]:
                            for item in r["data"]["otps"]:
                                num = str(item.get("number", "")).replace("+", "")
                                msg = str(item.get("otp", ""))
                                otp = extract_otp_code(msg) or "CODE"
                                _deliver_otp(num, msg, otp, provider, assigned_map=assigned_map)
                except Exception as e:
                    print(f"[{provider} sms] {e}")
        except Exception as e:
            print(f"[{provider} listener] {e}")
        time.sleep(5)


def global_sms_listener():
    _sms_listener_thread("Stex", STEX_BASE_URL, "mauthapi", "stex_keys", stex_assigned_numbers, "success_otp")


def voltx_sms_listener():
    _sms_listener_thread("Voltx", VOLTX_BASE_URL, "mauthapi", "voltx_keys", voltx_assigned_numbers, "success_otp")


def zenex_sms_listener():
    _sms_listener_thread("Zenex", ZENEX_BASE_URL, "mapikey", "zenex_keys", zenex_assigned_numbers, "zenex")


def _console_listener(provider, base_url, header_name, keys_key):
    seen = set()
    while True:
        try:
            for k in list(bot_settings.get(keys_key, [])):
                try:
                    r = requests.get(f"{base_url}/console", headers={header_name: k}, timeout=10).json()
                    if r.get("meta", {}).get("code") == 200 and r.get("data", {}).get("hits"):
                        cur = time.time()
                        for hit in r["data"]["hits"]:
                            rs = str(hit.get("range", "")).replace("X", "")[:9]
                            sid = str(hit.get("sid", "Unknown"))
                            uh = f"{provider}_{rs}_{sid}_{hit.get('time', 0)}"
                            if uh in seen or not rs: continue
                            seen.add(uh)
                            if len(seen) > 2000: seen.clear()
                            char, iso = get_flag_and_code(rs)
                            app, _ = get_service_info_html(sid, hit.get("message", ""))
                            add_recent_traffic({"provider": provider, "service": app, "iso": iso, "flag": char,
                                                "country": get_flag_info_html(iso, return_full_name=True),
                                                "number": f"{rs}XXX", "time": hit.get("time", cur * 1000) / 1000.0})
                        mark_dirty()
                except Exception:
                    pass
        except Exception as e:
            print(f"[{provider} console] {e}")
        time.sleep(10)


def stex_console_listener(): _console_listener("Stex", STEX_BASE_URL, "mauthapi", "stex_keys")
def voltx_console_listener(): _console_listener("Voltx", VOLTX_BASE_URL, "mauthapi", "voltx_keys")


def zenex_console_listener():
    last_hits = {}
    while True:
        try:
            for k in list(bot_settings.get("zenex_keys", [])):
                try:
                    r = requests.get(f"{ZENEX_BASE_URL}/v1/active-ranges", headers={"mapikey": k}, timeout=10).json()
                    if r.get("success") and r.get("data", {}).get("active_ranges"):
                        cur = time.time()
                        for hit in r["data"]["active_ranges"]:
                            rs = str(hit.get("range", "")).replace("X", "").replace("x", "")
                            sid = str(hit.get("service", "Unknown")).upper()
                            hc = int(hit.get("hits", 1))
                            if not rs: continue
                            key = f"{rs}_{sid}"
                            prev = last_hits.get(key, 0)
                            new = hc - prev if hc > prev else hc
                            last_hits[key] = hc
                            new = min(new, 150)
                            char, iso = get_flag_and_code(rs)
                            app, _ = get_service_info_html(sid, "")
                            for _ in range(new):
                                add_recent_traffic({"provider": "Zenex", "service": app, "iso": iso, "flag": char,
                                                    "country": get_flag_info_html(iso, return_full_name=True),
                                                    "number": f"{rs}XXX", "time": cur})
                        mark_dirty()
                except Exception:
                    pass
        except Exception as e:
            print(f"[zenex console] {e}")
        time.sleep(10)


# ═══════════════════════ MAIN ═══════════════════════
def main():
    global BOT_USERNAME
    res = api_call("getMe")
    if res.get("ok"):
        BOT_USERNAME = res["result"]["username"]
    print(f"🤖 Bot: @{BOT_USERNAME}")

    imported = import_from_dump("firebase_users_dump.json")
    if imported:
        print(f"✅ Imported {imported} users")

    for fn in [panel_monitor_thread, global_sms_listener, voltx_sms_listener, zenex_sms_listener,
               stex_console_listener, voltx_console_listener, zenex_console_listener,
               auto_range_thread, hadi_range_updater, hadi_sms_listener,
               fxr_range_updater, fxr_sms_listener, run_reseller_api]:
        threading.Thread(target=fn, daemon=True).start()
    print("📡 All listeners started")

    executor = ThreadPoolExecutor(max_workers=40)
    offset = 0
    while True:
        try:
            updates = get_updates(offset)
            for u in updates.get("result", []):
                offset = u["update_id"] + 1
                if "message" in u:
                    executor.submit(handle_message, u["message"])
                elif "callback_query" in u:
                    executor.submit(handle_callback, u["callback_query"])
        except Exception as e:
            print(f"Poll error: {e}")
            time.sleep(2)


if __name__ == "__main__":
    main()
