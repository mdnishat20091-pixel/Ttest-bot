import requests, time, json, os, sqlite3, uuid, threading, random, re, html, copy
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urljoin
from http.cookiejar import DefaultCookiePolicy

# ═══════════════════════ CONFIG ═══════════════════════
TOKEN = os.environ.get("BOT_TOKEN", "8880142216:AAGu5sY7f9KjMtJfZ5Bhdp0bvF5VpBXBx3U")
BASE_URL = f"https://api.telegram.org/bot{TOKEN}"
FILE_URL = f"https://api.telegram.org/file/bot{TOKEN}/"
OWNER_ID = 6286208795
BOT_USERNAME = ""
DB_FILE = "bot_data.json"
SQLITE_FILE = "bot_data.db"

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
    "mk_enabled": False,
    "mk_auto_fb": True,
    "mk_keys": [],
    "mk_ranges": [],
    "mk_auto_fb_cache": [],
    "api_panels": [],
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
mk_assigned_numbers = {}
assigned_number_rates = {}
assigned_number_services = {}  # clean_number -> service name (for traffic display)

STEX_BASE_URL = "https://api.2oo9.cloud/MXS47FLFX0U/tness/@public/api"
VOLTX_BASE_URL = "https://api.2oo9.cloud/MXS47FLFX0U/tnevs/@public/api"
ZENEX_BASE_URL = "https://api.zenexnetwork.com"
MK_BASE_URL = "https://v1mknetwork.com/api/v3/public"
# API Panels (Reseller API of the other bot). Set the API_PANEL_URL variable on Railway to change the address.
API_PANEL_URL = os.environ.get("API_PANEL_URL", "https://nishat-x-fast-production.up.railway.app").rstrip("/")
API_PANEL_BASE = API_PANEL_URL + "/api/v1"
API_PANEL_WAIT = 960          # seconds to wait for an OTP (the panel expires numbers after ~16 minutes)
API_PANEL_PAGE = 12           # ranges shown per page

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
mk_pending_requests = {}
api_pending = {}            # request_id -> pending API-panel number
api_assigned_numbers = {}   # clean number -> user id (for _deliver_otp)
api_range_cache = {}        # panel id -> (time, [(range, country), ...])


# ═══════════════════════ PERSISTENCE ═══════════════════════
_save_lock = threading.Lock()
_save_dirty = threading.Event()


def mark_dirty():
    _save_dirty.set()


def load_db():
    global bot_settings, number_batches, used_numbers_list, total_uploaded_stats
    global total_assigned_stats, recent_traffic, stex_assigned_numbers
    global voltx_assigned_numbers, zenex_assigned_numbers, mk_assigned_numbers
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
        mk_assigned_numbers = data.get("mk_assigned_numbers", {})
        processed_otps = OrderedDict((x, None) for x in data.get("processed_otps", []))
        assigned_number_rates = data.get("assigned_number_rates", {})
        assigned_number_services = data.get("assigned_number_services", {})
        pending_withdrawals.update(data.get("pending_withdrawals", {}))
        for rid, e in data.get("mk_pending_requests", {}).items():
            e["processed_sms_ids"] = set(e.get("processed_sms_ids", []))
            mk_pending_requests[int(rid)] = e
        api_pending.update(data.get("api_pending", {}))
        api_assigned_numbers.update(data.get("api_assigned_numbers", {}))
        user_active_sessions.update({int(u): v for u, v in data.get("user_active_sessions", {}).items()})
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
                "mk_assigned_numbers": mk_assigned_numbers,
                "processed_otps": list(processed_otps.keys())[-5000:],
                "assigned_number_rates": assigned_number_rates,
                "assigned_number_services": assigned_number_services,
                "pending_withdrawals": dict(pending_withdrawals),
                "mk_pending_requests": {str(r): {**e, "processed_sms_ids": list(e.get("processed_sms_ids", []))}
                                        for r, e in list(mk_pending_requests.items())},
                "api_pending": dict(api_pending),
                "api_assigned_numbers": dict(api_assigned_numbers),
                "user_active_sessions": dict(user_active_sessions),
            }
            tmp = DB_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(local_data, f, indent=2)
            os.replace(tmp, DB_FILE)
        except Exception as e:
            print(f"❌ save_local_db: {e}")
            mark_dirty()  # try again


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
_web = requests.Session()          # reused connections for panel / provider calls
_web.cookies.set_policy(DefaultCookiePolicy(allowed_domains=[]))
for _s in (tg_session, _web):
    _a = requests.adapters.HTTPAdapter(pool_connections=20, pool_maxsize=60)
    _s.mount("https://", _a)
    _s.mount("http://", _a)
_acked = OrderedDict()             # callback_id -> chat_id (already answered)
_num_lock = threading.Lock()
_wd_lock = threading.Lock()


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
    if callback_id in _acked:
        # already answered, so a popup is no longer possible: send it as a message
        if text and show_alert:
            send_message(_acked[callback_id], render_body_text(text))
        return
    api_call("answerCallbackQuery", {"callback_query_id": callback_id, "text": text, "show_alert": show_alert})


def ack(call):
    cid = call.get("id")
    if cid == "internal" or cid in _acked:
        return
    answer_callback(cid)
    _acked[cid] = call["message"]["chat"]["id"]
    while len(_acked) > 2000:
        _acked.popitem(last=False)


def send_document(chat_id, filename, content):
    try:
        _web.post(f"{BASE_URL}/sendDocument", data={'chat_id': chat_id},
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
        if os.path.exists("users_list.json"):
            with open("users_list.json", "r") as f:
                all_known_users = set(json.load(f))
        all_known_users.update(str(uid) for uid in get_all_user_ids())
        with open("users_list.json", "w") as f:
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


def _clean_num(num):
    return str(num).replace("+", "").replace(" ", "").replace("-", "").strip()


def expire_previous_number(user_id, keep=()):
    keep = {_clean_num(n) for n in keep}
    for _rid, _e in list(api_pending.items()):
        if _e.get("user_id") == user_id and _clean_num(_e.get("full_number")) not in keep:
            api_pending.pop(_rid, None)
    for _rid, _e in list(mk_pending_requests.items()):
        if _e.get("user_id") == user_id and _clean_num(_e.get("full_number")) not in keep:
            mk_pending_requests.pop(_rid, None)
    sd = user_active_sessions.pop(user_id, None)
    if not sd: return
    for num in sd.get("nums", []):
        clean = str(num).replace("+", "").replace(" ", "").strip()
        if _clean_num(num) in keep: continue
        for d in (stex_assigned_numbers, voltx_assigned_numbers, zenex_assigned_numbers, mk_assigned_numbers, api_assigned_numbers):
            d.pop(clean, None)
        assigned_number_rates.pop(clean, None)
        assigned_number_rates.pop(f"+{clean}", None)
        assigned_number_services.pop(clean, None)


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
                                r = _web.get(u, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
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


# ═══════════════════════ MK NETWORK ═══════════════════════
def mk_headers(key):
    return {"mknetwork-key": key, "Content-Type": "application/json"}


def mk_detect_fb_ranges():
    for k in bot_settings.get("mk_keys", []):
        try:
            res = _web.get(f"{MK_BASE_URL}/access_list",
                               headers=mk_headers(k["key"]), params={"limit": 500}, timeout=15)
            data = res.json()
            if data.get("meta", {}).get("code") != 200: continue
            ranges = data["data"] if isinstance(data["data"], list) else data["data"].get("results", [])
            fb = []
            for r in ranges:
                svc = str(r.get("service", "")).lower()
                if "facebook" in svc or svc == "fb":
                    fb.append({"range": r.get("range", ""), "country": r.get("country", ""),
                               "service": "Facebook", "reward": float(bot_settings.get("otp_reward", 0.1))})
            return fb
        except Exception:
            continue
    return []


def mk_all_fb_ranges():
    out = [r for r in bot_settings.get("mk_ranges", []) if r.get("service", "").lower() == "facebook"]
    if bot_settings.get("mk_auto_fb", True):
        out.extend(bot_settings.get("mk_auto_fb_cache", []))
    return out


def mk_reserve_random(user_id, service="Facebook", rng=None):
    keys = bot_settings.get("mk_keys", [])
    if not keys: return None
    if service.lower() == "facebook":
        ranges = mk_all_fb_ranges()
    else:
        ranges = [r for r in bot_settings.get("mk_ranges", []) if r.get("service", "").lower() == service.lower()]
    if rng is not None:
        ranges = [r for r in ranges if r.get("range") == rng]
    if not ranges: return None
    random.shuffle(ranges)
    for r in ranges:
        for k in keys:
            try:
                res = _web.post(f"{MK_BASE_URL}/getnum/number", headers=mk_headers(k["key"]),
                                    json={"range": r["range"]}, timeout=15).json()
                if res.get("meta", {}).get("code") == 200:
                    d = res["data"]
                    rid = int(d["request_id"])
                    full = d.get("full_number") or d.get("number")
                    if not full: continue
                    mk_pending_requests[rid] = {
                        "user_id": user_id, "number": d["number"], "full_number": full,
                        "country": d.get("country", r.get("country", "")), "key": k["key"],
                        "service": service, "reward": float(r.get("reward", bot_settings.get("otp_reward", 0.1))),
                        "expires_at": time.time() + int(d.get("seconds_remaining", 900)),
                        "processed_sms_ids": set(),
                    }
                    mk_assigned_numbers[full] = user_id
                    assigned_number_services[str(full).replace("+", "")] = service
                    _clean_full = str(full).replace("+", "").replace(" ", "").replace("-", "").strip()
                    assigned_number_rates[_clean_full] = mk_pending_requests[rid]["reward"]
                    mark_dirty()
                    return d
            except Exception:
                continue
    return None


def mk_on_otp(entry, msg):
    num = entry["full_number"]
    otp = msg.get("otp_code", "") or extract_otp_code(msg.get("full_sms", "")) or "CODE"
    _deliver_otp(num, msg.get("full_sms", ""), otp, "MK", service_hint=entry.get("service") or "Facebook",
                 assigned_map=mk_assigned_numbers)


def mk_on_expired(entry):
    try:
        send_message(entry["user_id"], render_body_text(
            f"⚠️ <b>No SMS received</b>\nNumber <code>{entry['number']}</code> expired. Please try again."))
    except Exception:
        pass


def mk_polling_thread():
    last_detect = 0
    while True:
        try:
            if not bot_settings.get("mk_enabled", False):
                time.sleep(10); continue
            if bot_settings.get("mk_auto_fb", True) and time.time() - last_detect > 300:
                fb = mk_detect_fb_ranges()
                if fb:
                    bot_settings["mk_auto_fb_cache"] = fb
                    mark_dirty()
                last_detect = time.time()
            if mk_pending_requests:
                now = time.time()
                for rid in list(mk_pending_requests.keys()):
                    entry = mk_pending_requests.get(rid)
                    if entry and now > entry["expires_at"]:
                        mk_on_expired(entry)
                        mk_pending_requests.pop(rid, None)
                by_key = {}
                for rid, entry in list(mk_pending_requests.items()):
                    if entry.get("key"):
                        by_key.setdefault(entry["key"], []).append(rid)
                for key_str, rids in by_key.items():
                    for i in range(0, len(rids), 100):
                        batch = rids[i:i + 100]
                        try:
                            res = _web.post(f"{MK_BASE_URL}/check/status",
                                                headers=mk_headers(key_str),
                                                json={"request_ids": batch}, timeout=15).json()
                            if res.get("meta", {}).get("code") != 200: continue
                            for result in res["data"].get("results", []):
                                rid = int(result.get("request_id", 0))
                                entry = mk_pending_requests.get(rid)
                                if not entry: continue
                                st = result.get("status", "")
                                if st in ("success", "multiple"):
                                    for m in result.get("messages", []):
                                        sid = m.get("sms_id", "")
                                        if sid and sid not in entry["processed_sms_ids"]:
                                            entry["processed_sms_ids"].add(sid)
                                            try: mk_on_otp(entry, m)
                                            except Exception as e: print(f"[MK otp] {e}")
                                    mk_pending_requests.pop(rid, None)
                                elif st in ("expired", "not_found"):
                                    mk_on_expired(entry)
                                    mk_pending_requests.pop(rid, None)
                        except Exception as e:
                            print(f"[MK poll] {e}")
        except Exception as e:
            print(f"[MK loop] {e}")
        time.sleep(5)


# ═══════════════════════ AUTO RANGE ═══════════════════════
def _auto_norm_list(items, normalized):
    for item in items:
        if not isinstance(item, dict): continue
        rng = str(item.get("range", "")).strip()
        if not rng or len(rng) > 40 or not re.fullmatch(r"[0-9A-Za-z+]+", rng): continue
        svc = str(item.get("service") or item.get("sid") or "UNKNOWN").strip().upper().replace("_", " ")
        cnt = str(item.get("country") or "").strip().replace("_", " ")
        if not cnt:
            digits = re.sub(r"\D", "", rng)
            name = get_flag_info_html(digits, return_full_name=True) if digits else ""
            cnt = str(name).replace("_", " ") if (name and name != digits) else "UNKNOWN"
        lst = normalized.setdefault(svc, {}).setdefault(cnt, [])
        if rng not in lst: lst.append(rng)


def _auto_normalize(data):
    normalized = {}
    if isinstance(data, dict):
        for lk in ("active_ranges", "ranges", "results", "hits", "items", "list"):
            if isinstance(data.get(lk), list):
                data = data[lk]; break
    if isinstance(data, list):
        _auto_norm_list(data, normalized)
    elif isinstance(data, dict):
        for svc, countries in data.items():
            if isinstance(countries, dict) and countries:
                normalized[svc.upper()] = countries
    return normalized


def auto_fetch_ranges(provider):
    plain = ["/access_list", "/getnum/ranges", "/ranges", "/getranges"]
    if provider == "stex":
        base, hdr_key = STEX_BASE_URL, "mauthapi"
        keys = list(bot_settings.get("stex_keys", []))
        endpoints = plain
    elif provider == "voltx":
        base, hdr_key = VOLTX_BASE_URL, "mauthapi"
        keys = list(bot_settings.get("voltx_keys", []))
        endpoints = plain + ["/console"]
    elif provider == "zenex":
        base, hdr_key = ZENEX_BASE_URL, "mapikey"
        keys = list(bot_settings.get("zenex_keys", []))
        endpoints = ["/v1/access_list", "/v1/ranges", "/v1/active-ranges"] + plain
    else:
        return None
    if not keys: return None

    for k in keys:
        for endpoint in endpoints:
            try:
                r = _web.get(f"{base}{endpoint}", headers={hdr_key: k}, timeout=15)
                try:
                    j = r.json()
                except Exception:
                    print(f"[auto_range] {provider} {endpoint}: HTTP {r.status_code}, not JSON")
                    continue
                if not isinstance(j, dict): continue
                meta = j.get("meta") if isinstance(j.get("meta"), dict) else {}
                if not (meta.get("code") == 200 or j.get("success") is True):
                    info = str(j.get("meta") or j.get("message") or j.get("error") or "")[:80]
                    print(f"[auto_range] {provider} {endpoint}: HTTP {r.status_code} {info}")
                    continue
                normalized = _auto_normalize(j.get("data"))
                if normalized:
                    print(f"[auto_range] {provider} via {endpoint}")
                    return normalized
                print(f"[auto_range] {provider} {endpoint}: OK but no usable ranges")
            except Exception as e:
                print(f"[auto_range] {provider} {endpoint}: {type(e).__name__}: {str(e)[:120]}")
                continue
    return None


def merge_auto_ranges(prov, result):
    """Replaces only the ranges added by Auto Range. Manually added ranges stay."""
    services = copy.deepcopy(bot_settings.get(f"{prov}_services", {}))
    for svc, countries in bot_settings.get(f"{prov}_auto_ranges", {}).items():
        for cnt, old in countries.items():
            lst = services.get(svc, {}).get(cnt)
            if lst is None: continue
            keep = [r for r in lst if r not in old]
            if keep == lst: continue
            if keep:
                services[svc][cnt] = keep
            else:
                del services[svc][cnt]
                if not services[svc]: del services[svc]
    added = {}
    for svc, countries in result.items():
        for cnt, rngs in countries.items():
            for r in (rngs if isinstance(rngs, list) else []):
                lst = services.setdefault(svc, {}).setdefault(cnt, [])
                if r not in lst:
                    lst.append(r)
                    added.setdefault(svc, {}).setdefault(cnt, []).append(r)
    bot_settings[f"{prov}_services"] = services
    bot_settings[f"{prov}_auto_ranges"] = added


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
                    merge_auto_ranges(prov, result)
                    mark_dirty()
                    print(f"[auto_range] {prov}: {len(result)} services")
                else:
                    print(f"[auto_range] {prov}: no ranges fetched (see lines above)")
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
        [{"text": "Zenex Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "zenex_control", "style": "success"},
         {"text": "MK Network", "icon_custom_emoji_id": "5193100774988617665", "callback_data": "mk_control", "style": "primary"}],
        [{"text": "Force Join System", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "manage_fj", "style": "primary"},
         {"text": "Admin Management", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "manage_admins", "style": "danger"}],
        [{"text": "OTP Group", "icon_custom_emoji_id": "5190447043545438788", "callback_data": "manage_otp_groups", "style": "danger"},
         {"text": "User Management", "icon_custom_emoji_id": "5193063022226086560", "callback_data": "user_management", "style": "primary"}],
        [{"text": "Panel MANAGEMENT", "icon_custom_emoji_id": "5336879280578138635", "callback_data": "manage_panels", "style": "danger"},
         {"text": "XEO Control", "icon_custom_emoji_id": "5193100774988617665", "callback_data": "dxa_control", "style": "primary"}],
        [{"text": "Premium Emoji", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "manage_emojis", "style": "success"},
         {"text": "Menu Design", "icon_custom_emoji_id": "5190751148704833975", "callback_data": "menu_design_list", "style": "primary"}],
        [{"text": "API Panels", "icon_custom_emoji_id": "5193100774988617665", "callback_data": "ap_control", "style": "success"}],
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


def mk_control_keyboard():
    e = "ON" if bot_settings.get("mk_enabled", False) else "OFF"
    ei = "5352694861990501856" if e == "ON" else "5420130255174145507"
    a = "ON" if bot_settings.get("mk_auto_fb", True) else "OFF"
    ai = "5352694861990501856" if a == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": f"MK: {e}", "icon_custom_emoji_id": ei, "callback_data": "mk_toggle", "style": "primary"}],
        [{"text": f"Auto Facebook: {a}", "icon_custom_emoji_id": ai, "callback_data": "mk_toggle_auto", "style": "primary"}],
        [{"text": "Add MK Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "mk_add_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "mk_view_keys", "style": "danger"}],
        [{"text": "Add Manual Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "mk_add_range", "style": "success"},
         {"text": "View Manual Ranges", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "mk_view_ranges", "style": "primary"}],
        [{"text": f"Auto FB Ranges: {len(bot_settings.get('mk_auto_fb_cache', []))}", "icon_custom_emoji_id": "5353032893096567467", "callback_data": "mk_view_auto", "style": "primary"}],
        [{"text": "Test All Keys", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "mk_test_keys", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}


def mk_keys_list_keyboard():
    kb = []
    for idx, k in enumerate(bot_settings.get("mk_keys", [])):
        kb.append([{"text": f"Delete: {k.get('label', f'MK-{idx+1}')}", "icon_custom_emoji_id": "5420130255174145507",
                    "callback_data": f"mk_delkey_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "mk_add_key", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "mk_control", "style": "primary"}])
    return {"inline_keyboard": kb}


def mk_ranges_list_keyboard():
    kb = []
    for idx, r in enumerate(bot_settings.get("mk_ranges", [])):
        label = f"{r['range']} ({r['service']}/{r['country']})"
        kb.append([{"text": f"Delete: {label}", "icon_custom_emoji_id": "5420130255174145507",
                    "callback_data": f"mk_delrange_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "mk_add_range", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "mk_control", "style": "primary"}])
    return {"inline_keyboard": kb}


def _provider_has_service(provider, service):
    su = service.upper()
    if provider in ("zenex", "voltx", "stex"):
        return su in bot_settings.get(f"{provider}_services", {}) and bool(bot_settings[f"{provider}_services"][su])
    if provider == "mk":
        if not bot_settings.get("mk_enabled"): return False
        for r in bot_settings.get("mk_ranges", []):
            if r.get("service", "").lower() == service.lower(): return True
        if bot_settings.get("mk_auto_fb", True):
            for r in bot_settings.get("mk_auto_fb_cache", []):
                if r.get("service", "").lower() == service.lower(): return True
    return False


LIVE_PANELS = [("mk", "MK Network"), ("stex", "Stex"), ("voltx", "Voltx"), ("zenex", "Zenex")]


def _panel_services(prov):
    names = set()
    if prov == "mk":
        if bot_settings.get("mk_enabled"):
            rngs = list(bot_settings.get("mk_ranges", []))
            if bot_settings.get("mk_auto_fb", True):
                rngs += bot_settings.get("mk_auto_fb_cache", [])
            for r in rngs:
                svc = r.get("service", "").strip()
                if svc: names.add(svc.title())
    else:
        for s, countries in bot_settings.get(f"{prov}_services", {}).items():
            if s.strip() and countries: names.add(s)
    return [s for s in sorted(names) if _provider_has_service(prov, s)]


def _get_number_text():
    cm = bot_settings["custom_messages"].get("get_number", {})
    return render_body_text(cm.get("text", f"{PEM['pin']} Select a service:"))


def live_panels_menu():
    """Step 1: panel list. Returns None when nothing is available."""
    kb = [[{"text": label, "callback_data": f"ln_p_{prov}", "style": "primary"}]
          for prov, label in LIVE_PANELS if _panel_services(prov)]
    for p in bot_settings.get("api_panels", []):
        if p.get("on", True) and p.get("key"):
            kb.append([{"text": f"🌐 {p.get('name', 'Panel')}", "callback_data": f"ap_p_{p['id']}", "style": "success"}])
    if not kb:
        return None
    kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
    return {"inline_keyboard": kb}


def live_services_menu(prov):
    """Step 2: services of one panel. Returns None when the panel has none."""
    services = _panel_services(prov)
    if not services:
        return None
    kb = [[{"text": svc.title(), "callback_data": f"gn_{svc.lower()}_{prov}", "style": "primary"}] for svc in services]
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "ln_menu", "style": "primary"}])
    kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
    return {"inline_keyboard": kb}


RANGE_PAGE = 90   # Telegram limits how many buttons one message can hold
RANGE_SUFFIX = {"stex": "", "voltx": "_vtx", "zenex": "_znx"}


def _service_ranges(prov, svc):
    if prov == "mk":
        if not bot_settings.get("mk_enabled"): return []
        rngs = list(bot_settings.get("mk_ranges", []))
        if bot_settings.get("mk_auto_fb", True):
            rngs += bot_settings.get("mk_auto_fb_cache", [])
        found = [r.get("range", "") for r in rngs if r.get("service", "").strip().lower() == svc.lower()]
    else:
        found = [r for v in bot_settings.get(f"{prov}_services", {}).get(svc, {}).values() for r in v]
    return list(dict.fromkeys(r for r in found if r))


def range_menu(prov, svc, page=0):
    """All added ranges of one service. Returns (None, None) when there are none."""
    ranges = _service_ranges(prov, svc)
    if not ranges:
        return None, None
    pages = (len(ranges) + RANGE_PAGE - 1) // RANGE_PAGE
    page = max(0, min(page, pages - 1))
    kb, row = [], []
    for r in ranges[page * RANGE_PAGE:(page + 1) * RANGE_PAGE]:
        char, _ = get_flag_and_code(re.sub(r"\D", "", r) or "0")
        cb = f"mkr_{r}_{svc}" if prov == "mk" else f"c_n_s_{r}_{svc}{RANGE_SUFFIX[prov]}"
        row.append({"text": f"{char} {r}", "callback_data": cb, "style": "primary"})
        if len(row) == 2: kb.append(row); row = []
    if row: kb.append(row)
    nav = []
    if page > 0: nav.append({"text": "⬅ Prev", "callback_data": f"rl_{prov}_{page - 1}_{svc}", "style": "primary"})
    if page < pages - 1: nav.append({"text": "Next ➡", "callback_data": f"rl_{prov}_{page + 1}_{svc}", "style": "primary"})
    if nav: kb.append(nav)
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"ln_p_{prov}", "style": "primary"}])
    kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
    text = render_body_text(f"{PEM['pin']} <b>{html.escape(svc.title())}</b>\nSelect a range:")
    return text, {"inline_keyboard": kb}


def show_get_number_menu(chat_id):
    kb = live_panels_menu()
    if not kb:
        send_message(chat_id, render_body_text("❌ No services available right now. Please try again later."))
        return
    send_message(chat_id, _get_number_text(), reply_markup=kb)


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

        # API Panels
        if state == "wait_ap_name" and text:
            name = text.strip()[:30]
            delete_message(chat_id, msg["message_id"])
            if not name:
                return
            td["name"] = name
            user_states[chat_id] = "wait_ap_key"
            edit_message(chat_id, td["msg_id"], render_body_text(f"🔑 Send the API key for <b>{html.escape(name)}</b>:"), reply_markup=get_cancel_kb())
            return
        if state == "wait_ap_key" and text:
            key = text.strip()
            delete_message(chat_id, msg["message_id"])
            if not key or " " in key:
                edit_message(chat_id, td["msg_id"], render_body_text("❌ Invalid key (no spaces). Send the API key again:"), reply_markup=get_cancel_kb())
                return
            pid = uuid.uuid4().hex[:6]
            bot_settings.setdefault("api_panels", []).append({"id": pid, "name": td.get("name", "Panel"), "key": key, "on": True})
            save_db()
            clear_state()
            t, kb = api_panel_menu(pid)
            edit_message(chat_id, td["msg_id"], t, reply_markup=kb)
            return

        # MK
        if state == "wait_for_mk_key" and text:
            bot_settings["mk_keys"].append({"key": text.strip(), "label": f"MK-{len(bot_settings['mk_keys'])+1}"})
            save_db(); delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, td["msg_id"], render_body_text(f"✅ MK Key added! Total: {len(bot_settings['mk_keys'])}"),
                         reply_markup=mk_keys_list_keyboard())
            clear_state(); return
        if state == "wait_for_mk_range" and text:
            parts = [p.strip() for p in text.split("|")]
            if len(parts) != 4:
                send_message(chat_id, render_body_text("❌ Format: <code>range|country|service|reward</code>"), reply_markup=get_cancel_kb()); return
            try: reward = float(parts[3])
            except Exception: reward = bot_settings.get("otp_reward", 0.1)
            bot_settings["mk_ranges"].append({"range": parts[0], "country": parts[1], "service": parts[2], "reward": reward})
            save_db(); delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, td["msg_id"], render_body_text(f"✅ Range added! Total: {len(bot_settings['mk_ranges'])}"),
                         reply_markup=mk_ranges_list_keyboard())
            clear_state(); return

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
            fi = _web.get(f"{BASE_URL}/getFile?file_id={doc['file_id']}").json()
            content = _web.get(f"{FILE_URL}{fi['result']['file_path']}").text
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
            fi = _web.get(f"{BASE_URL}/getFile?file_id={doc['file_id']}").json()
            content = _web.get(f"{FILE_URL}{fi['result']['file_path']}").text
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
            with _wd_lock:
                if user_states.get(chat_id) != "wait_for_withdraw_number": return
                bal = get_user(chat_id).get("balance", 0.0)
                if amt > bal:
                    clear_state()
                    send_message(chat_id, render_body_text(f"❌ Invalid amount (min {bot_settings['min_withdraw']}৳, max {bal:.2f}৳)")); return
                update_balance(chat_id, -amt)
                req_id = str(uuid.uuid4())[:10]
                pending_withdrawals[req_id] = {"user_id": chat_id, "amount": amt, "method": method, "number": number}
                clear_state()
                save_db()
            send_message(chat_id, render_body_text(f"✅ Request submitted!\n💳 {method}\n💰 {amt}৳\n📱 {number}\n\nWaiting for admin approval..."))
            admin_txt = (f"💸 <b>NEW WITHDRAWAL</b>\n👤 User: {chat_id}\n💰 Amount: {amt}৳\n"
                         f"🏦 Method: {method}\n📱 Number: <code>{number}</code>\n🆔 REQ: {req_id}")
            admin_kb = {"inline_keyboard": [[
                {"text": "APPROVE", "callback_data": f"wapp_{req_id}", "style": "success"},
                {"text": "REJECT", "callback_data": f"wrej_{req_id}", "style": "danger"}]]}
            for adm in list(bot_settings.get("admins", [OWNER_ID])):
                try: send_message(int(adm), render_body_text(admin_txt), reply_markup=admin_kb)
                except Exception: pass
            return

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
                    lst = bot_settings[f"{prov}_services"].setdefault(srv, {}).setdefault(cnt, [])
                    if rng not in lst: lst.append(rng)
                    auto = bot_settings.get(f"{prov}_auto_ranges", {}).get(srv, {}).get(cnt, [])
                    if rng in auto: auto.remove(rng)   # now counts as manual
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
PUBLIC_CALLBACKS = {"ignore", "close_msg", "cancel_state", "check_fj", "refresh_traffic"}
PUBLIC_PREFIXES = ("gn_", "c_n_s_", "c_n_", "g_c_", "sel_wm_", "ap_p_", "ap_r_", "ap_g_", "ln_", "rl_", "mkr_")


def handle_callback(call):
    data = call.get("data", "")
    chat_id = call["message"]["chat"]["id"]
    msg_id = call["message"]["message_id"]

    # Admin gate
    if not is_admin(chat_id) and not (data in PUBLIC_CALLBACKS or data.startswith(PUBLIC_PREFIXES)):
        answer_callback(call["id"], "🚫 Admin only!", True); return

    if is_user_banned(chat_id):
        answer_callback(call["id"], "🚫 You are banned from using this bot!", True); return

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

    # ── LIVE NUMBERS: Panel -> Service ──
    if data == "ln_menu":
        kb = live_panels_menu()
        if not kb:
            answer_callback(call["id"], "❌ No services available", True); return
        edit_message(chat_id, msg_id, _get_number_text(), reply_markup=kb)
        answer_callback(call["id"]); return
    if data.startswith("ln_p_"):
        kb = live_services_menu(data[len("ln_p_"):])
        if not kb:
            answer_callback(call["id"], "❌ This panel is not available", True); return
        edit_message(chat_id, msg_id, _get_number_text(), reply_markup=kb)
        answer_callback(call["id"]); return

    if data.startswith("rl_"):
        _, prov, page, svc = data.split("_", 3)
        text, kb = range_menu(prov, svc, int(page))
        if not kb:
            answer_callback(call["id"], "❌ No range available", True); return
        edit_message(chat_id, msg_id, text, reply_markup=kb)
        answer_callback(call["id"]); return

    # ── GET NUMBER flow: Service -> Range list ──
    if data.startswith("gn_") and data != "gn_menu":
        parts = data.split("_")
        if len(parts) < 3: answer_callback(call["id"]); return
        service, provider = parts[1], parts[2]
        text, kb = range_menu(provider, service.upper())
        if not kb:
            answer_callback(call["id"], f"❌ No {service} {provider} ranges", True); return
        edit_message(chat_id, msg_id, text, reply_markup=kb)
        answer_callback(call["id"]); return

    # ── MK: number from the chosen range ──
    if data.startswith("mkr_"):
        _, rng, svc = data.split("_", 2)
        service = svc.lower()
        now = time.time()
        if now - user_cooldowns.get(chat_id, 0) < bot_settings["cooldown"]:
            answer_callback(call["id"], f"⌛ Wait {int(bot_settings['cooldown'] - (now - user_cooldowns.get(chat_id, 0)))}s", True); return
        user_cooldowns[chat_id] = now
        ack(call)
        result = mk_reserve_random(chat_id, service.capitalize(), rng)
        if not result:
            user_cooldowns[chat_id] = 0
            answer_callback(call["id"], "❌ No MK range available!", True); return
        expire_previous_number(chat_id, keep=[result["full_number"]])
        display_num = result["number"] if str(result["number"]).startswith("+") else f"+{result['number']}"
        kb = [[{"text": display_num, "copy_text": {"text": display_num}, "style": "success"}],
              [{"text": "Change Number", "callback_data": data, "style": "danger"}],
              [{"text": "Change Country", "callback_data": f"rl_mk_0_{svc}", "style": "primary"}],
              [{"text": "OTP Group", "url": bot_settings["otp_link"], "style": "primary"}]]
        edit_message(chat_id, msg_id, render_body_text(f"{get_flag_info_html(display_num)} NEW NUMBER\n"),
                     reply_markup={"inline_keyboard": kb})
        user_active_sessions[chat_id] = {"msg_id": msg_id, "nums": [result["full_number"]]}
        mark_dirty()
        answer_callback(call["id"]); return

    # ── c_n_s_ / c_n_ / g_c_ flows ──
    if data.startswith("c_n_") or data.startswith("g_c_"):
        now = time.time()
        if now - user_cooldowns.get(chat_id, 0) < bot_settings["cooldown"]:
            answer_callback(call["id"], f"⌛ Wait {int(bot_settings['cooldown'] - (now - user_cooldowns.get(chat_id, 0)))}s", True); return
        user_cooldowns[chat_id] = now
        ack(call)

        if data.startswith("c_n_s_"):
            is_vtx = data.endswith("_vtx"); is_znx = data.endswith("_znx")
            clean = data[:-4] if (is_vtx or is_znx) else data
            ps = clean.split("_", 4)
            query = ps[3] if len(ps) > 3 else ""
            service_cb = ps[4] if len(ps) > 4 else None
            if not is_vtx and not is_znx and not service_cb:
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
                        r = _web.post(url, json={"range": query}, headers=h, timeout=10).json()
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
                        r = _web.post(f"{STEX_BASE_URL}/getnum", json={"rid": query}, headers={"mauthapi": k}, timeout=10).json()
                        if r.get("meta", {}).get("code") == 200 and r.get("data"):
                            n = str(r["data"].get("no_plus_number") or r["data"].get("national_number") or "").replace("+", "")
                            if n:
                                fetched.append(n); stex_assigned_numbers[n] = chat_id; break
                    except Exception:
                        continue

            if not fetched:
                delete_message(chat_id, wait_id)
                answer_callback(call["id"], "❌ Out of stock", True); return
            expire_previous_number(chat_id, keep=fetched)
            # Record service for traffic detection
            if service_cb:
                for n in fetched:
                    cn = str(n).replace("+", "").replace(" ", "").strip()
                    assigned_number_services[cn] = service_cb.upper()
            mark_dirty()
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
            if service_cb:
                prov = "voltx" if is_vtx else "zenex" if is_znx else "stex"
                kb.append([{"text": "Change Country", "callback_data": f"rl_{prov}_0_{service_cb}", "style": "primary"}])
            kb.append([{"text": "OTP Group", "url": bot_settings["otp_link"], "style": "primary"}])
            edit_message(chat_id, wait_id, render_body_text(f"{get_flag_info_html(fetched[0])} NEW NUMBER\n"),
                         reply_markup={"inline_keyboard": kb})
            user_active_sessions[chat_id] = {"msg_id": wait_id, "nums": fetched}
            mark_dirty()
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

        global total_assigned_stats
        with _num_lock:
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
            expire_previous_number(chat_id, keep=[number_batches[b]["numbers"][i]["num"] for b, i in indices[:bot_settings["num_req"]]])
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
            mark_dirty()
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
        key, bidx = data[len("md_delbtn_"):].rsplit("_", 1); bidx = int(bidx)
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
        rd = pending_withdrawals.pop(rid, None)  # only one admin can take it
        if rd:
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
            save_db()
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

    # ── API Panels: user flow (Panel -> Range -> Number) ──
    if data.startswith("ap_p_") or data.startswith("ap_g_"):
        parts = data.split("_")
        pid = parts[2] if len(parts) > 2 else ""
        page = int(parts[3]) if (data.startswith("ap_g_") and len(parts) > 3 and parts[3].isdigit()) else 0
        panel = api_panel_get(pid)
        if not panel or not panel.get("on", True):
            answer_callback(call["id"], "❌ This panel is not available", True); return
        answer_callback(call["id"])
        ranges, err = api_panel_ranges(panel)
        if err:
            edit_message(chat_id, msg_id, render_body_text(f"❌ {html.escape(err)}"), reply_markup={"inline_keyboard": [[{"text": "Close", "callback_data": "close_msg", "style": "danger"}]]}); return
        t, kb = api_range_menu(panel, ranges, page)
        edit_message(chat_id, msg_id, t, reply_markup=kb)
        return
    if data.startswith("ap_r_"):
        parts = data.split("_", 3)
        if len(parts) < 4:
            answer_callback(call["id"]); return
        pid, rng = parts[2], parts[3]
        panel = api_panel_get(pid)
        if not panel or not panel.get("on", True):
            answer_callback(call["id"], "❌ This panel is not available", True); return
        answer_callback(call["id"])
        ok, info = api_panel_get_number(panel, rng, chat_id)
        if not ok:
            send_message(chat_id, render_body_text(f"❌ {html.escape(info)}"), reply_markup={"inline_keyboard": [[{"text": "Close", "callback_data": "close_msg", "style": "danger"}]]})
            return
        full = info["full_number"]
        expire_previous_number(chat_id, keep=[full])
        display_num = full if full.startswith("+") else f"+{full}"
        kb = [[{"text": display_num, "icon_custom_emoji_id": get_flag_emoji_id(get_flag_and_code(display_num)[1]),
                "copy_text": {"text": display_num}, "style": "success"}],
              [{"text": "Change Number", "callback_data": f"ap_r_{pid}_{rng}", "style": "danger"}],
              [{"text": "Change Country", "callback_data": f"ap_g_{pid}_0", "style": "primary"}],
              [{"text": "OTP Group", "url": bot_settings["otp_link"], "style": "primary"}]]
        edit_message(chat_id, msg_id, render_body_text(f"{get_flag_info_html(display_num)} NEW NUMBER\n"), reply_markup={"inline_keyboard": kb})
        user_active_sessions[chat_id] = {"msg_id": msg_id, "nums": [full]}
        return

    # ── API Panels: admin ──
    if data == "ap_control":
        edit_message(chat_id, msg_id, render_body_text(api_panels_text()), reply_markup=api_panels_keyboard()); answer_callback(call["id"]); return
    if data == "ap_add":
        user_states[chat_id] = "wait_ap_name"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send a name for the new panel:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data.startswith("ap_m_"):
        pid = data[len("ap_m_"):]
        if not api_panel_get(pid):
            answer_callback(call["id"], "Not found", True); return
        t, kb = api_panel_menu(pid)
        edit_message(chat_id, msg_id, t, reply_markup=kb); answer_callback(call["id"]); return
    if data.startswith("ap_t_"):
        pid = data[len("ap_t_"):]
        p = api_panel_get(pid)
        if p:
            p["on"] = not p.get("on", True); save_db(); api_range_cache.pop(pid, None)
            t, kb = api_panel_menu(pid)
            edit_message(chat_id, msg_id, t, reply_markup=kb)
        answer_callback(call["id"]); return
    if data.startswith("ap_d_"):
        pid = data[len("ap_d_"):]
        bot_settings["api_panels"] = [p for p in bot_settings.get("api_panels", []) if p.get("id") != pid]
        api_range_cache.pop(pid, None)
        for _rid, _e in list(api_pending.items()):
            if _e.get("panel_id") == pid:
                api_pending.pop(_rid, None)
        save_db()
        answer_callback(call["id"], "✅ Deleted", True)
        edit_message(chat_id, msg_id, render_body_text(api_panels_text()), reply_markup=api_panels_keyboard()); return
    if data.startswith("ap_x_"):
        pid = data[len("ap_x_"):]
        p = api_panel_get(pid)
        if not p:
            answer_callback(call["id"], "Not found", True); return
        answer_callback(call["id"], "⌛ Testing...")
        res = api_panel_call(p, "/balance", timeout=12)
        meta = res.get("meta", {})
        if str(meta.get("code")) == "200":
            d = res.get("data", {})
            txt = f"✅ <b>Connected</b>\nName: {html.escape(str(d.get('name', '')))}\nBalance: {d.get('balance', 0)}\nUsed: {d.get('used', 0)}"
        else:
            txt = f"❌ <b>Failed</b>\n{html.escape(api_panel_error_text(meta))}"
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": [[{"text": "Back", "callback_data": f"ap_m_{pid}", "style": "primary"}]]})
        return

    # MK admin
    if data == "mk_control":
        e = "ON" if bot_settings.get("mk_enabled") else "OFF"
        edit_message(chat_id, msg_id, render_body_text(
            f"🌐 <b>MK Network Panel</b>\nStatus: {e}\nKeys: {len(bot_settings.get('mk_keys',[]))}\n"
            f"Manual Ranges: {len(bot_settings.get('mk_ranges',[]))}\nAuto FB: {len(bot_settings.get('mk_auto_fb_cache',[]))}"),
            reply_markup=mk_control_keyboard())
        answer_callback(call["id"]); return
    if data == "mk_toggle":
        bot_settings["mk_enabled"] = not bot_settings.get("mk_enabled", False); save_db()
        handle_callback({"message": call["message"], "data": "mk_control", "id": call["id"]}); return
    if data == "mk_toggle_auto":
        bot_settings["mk_auto_fb"] = not bot_settings.get("mk_auto_fb", True); save_db()
        handle_callback({"message": call["message"], "data": "mk_control", "id": call["id"]}); return
    if data == "mk_add_key":
        user_states[chat_id] = "wait_for_mk_key"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send MK API Key:"), reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data == "mk_view_keys":
        edit_message(chat_id, msg_id, render_body_text("🗑 MK Keys:"), reply_markup=mk_keys_list_keyboard()); answer_callback(call["id"]); return
    if data.startswith("mk_delkey_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["mk_keys"]):
            del bot_settings["mk_keys"][idx]; save_db()
        answer_callback(call["id"], "✅ Deleted", True)
        handle_callback({"message": call["message"], "data": "mk_view_keys", "id": "internal"}); return
    if data == "mk_add_range":
        user_states[chat_id] = "wait_for_mk_range"; temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Format: <code>range|country|service|reward</code>\nExample: <code>23276|Sierra Leone|Facebook|0.15</code>"),
                     reply_markup=get_cancel_kb()); answer_callback(call["id"]); return
    if data == "mk_view_ranges":
        edit_message(chat_id, msg_id, render_body_text(f"📋 Manual Ranges ({len(bot_settings.get('mk_ranges',[]))}):"),
                     reply_markup=mk_ranges_list_keyboard()); answer_callback(call["id"]); return
    if data.startswith("mk_delrange_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["mk_ranges"]):
            del bot_settings["mk_ranges"][idx]; save_db()
        answer_callback(call["id"], "✅ Deleted", True)
        handle_callback({"message": call["message"], "data": "mk_view_ranges", "id": "internal"}); return
    if data == "mk_view_auto":
        auto = bot_settings.get("mk_auto_fb_cache", [])
        txt = f"🌐 Auto FB Ranges ({len(auto)}):\n\n" + "\n".join(f"• {r['range']} ({r['country']})" for r in auto[:20]) if auto else "No auto ranges detected yet"
        edit_message(chat_id, msg_id, render_body_text(txt),
                     reply_markup={"inline_keyboard": [[{"text": "Back", "callback_data": "mk_control", "style": "primary"}]]})
        answer_callback(call["id"]); return
    if data == "mk_test_keys":
        keys = bot_settings.get("mk_keys", [])
        if not keys:
            answer_callback(call["id"], "No keys", True); return
        results = []
        for i, k in enumerate(keys):
            try:
                r = _web.get(f"{MK_BASE_URL}/whoami", headers={"mknetwork-key": k["key"]}, timeout=10).json()
                ok = r.get("meta", {}).get("code") == 200
                results.append(f"{'✅' if ok else '❌'} {k.get('label', i+1)}: {'OK' if ok else 'Fail'}")
            except Exception as e:
                results.append(f"❌ {k.get('label', i+1)}: {html.escape(str(e))}")
        edit_message(chat_id, msg_id, render_body_text("\n".join(results)),
                     reply_markup={"inline_keyboard": [[{"text": "Back", "callback_data": "mk_control", "style": "primary"}]]})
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
            panel_sessions.clear()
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
                    r = _web.get(url, timeout=10)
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
                        r = _web.get(f"{base_url}/success-otp", headers={header_name: k}, timeout=10).json()
                        if r.get("meta", {}).get("code") == 200 and "data" in r and "otps" in r["data"]:
                            for item in r["data"]["otps"]:
                                num = str(item.get("number", "")).replace("+", "")
                                msg = str(item.get("message", ""))
                                otp = extract_otp_code(msg) or "CODE"
                                oid = str(item.get("otp_id", otp))
                                _deliver_otp(num, msg, otp, provider, assigned_map=assigned_map)
                    else:  # zenex
                        r = _web.get(f"{base_url}/v1/numsuccess/info", headers={header_name: k}, timeout=10).json()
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
                    r = _web.get(f"{base_url}/console", headers={header_name: k}, timeout=10).json()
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
                    r = _web.get(f"{ZENEX_BASE_URL}/v1/active-ranges", headers={"mapikey": k}, timeout=10).json()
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
# ═══════════════════════ API PANELS (Reseller API) ═══════════════════════
def api_panel_get(pid):
    for p in bot_settings.get("api_panels", []):
        if p.get("id") == pid:
            return p
    return None


def api_panel_error_text(meta):
    code = str(meta.get("code", ""))
    msg = str(meta.get("message", "")).strip()
    names = {"401": "Invalid or disabled API key", "403": "Not allowed for this panel",
             "404": "No number available right now", "429": "Limit reached, please try again later"}
    base = names.get(code, "Panel error")
    return f"{base} ({msg})" if msg and code not in names else base


def api_panel_call(panel, path, params=None, timeout=15):
    p = {"key": panel["key"]}
    p.update(params or {})
    try:
        r = _web.get(f"{API_PANEL_BASE}{path}", params=p, timeout=timeout)
        try:
            return r.json()
        except ValueError:
            return {"meta": {"code": str(r.status_code), "message": "Invalid response"}}
    except Exception as e:
        return {"meta": {"code": "0", "message": type(e).__name__}}


def api_panel_ranges(panel):
    """Returns ([(range, country), ...], error_text_or_None). Cached for 2 minutes."""
    cached = api_range_cache.get(panel["id"])
    if cached and time.time() - cached[0] < 120:
        return cached[1], None
    res = api_panel_call(panel, "/access_list")
    meta = res.get("meta", {})
    if str(meta.get("code")) != "200":
        return [], api_panel_error_text(meta) if str(meta.get("code")) != "0" else "Panel is not reachable right now"
    out = []
    data = res.get("data") or {}
    if isinstance(data, dict):
        for country, rngs in data.items():
            for r in (rngs or []):
                r = str(r).strip()
                if r and len(r) <= 40 and re.fullmatch(r"[0-9A-Za-z+]+", r):
                    out.append((r, str(country)))
    out.sort(key=lambda x: (x[1], x[0]))
    if not out:
        return [], "No range is available on this panel right now"
    api_range_cache[panel["id"]] = (time.time(), out)
    return out, None


def api_range_menu(panel, ranges, page):
    pages = max(1, (len(ranges) + API_PANEL_PAGE - 1) // API_PANEL_PAGE)
    page = max(0, min(page, pages - 1))
    chunk = ranges[page * API_PANEL_PAGE:(page + 1) * API_PANEL_PAGE]
    kb, row = [], []
    for rng, country in chunk:
        digits = re.sub(r"\D", "", rng) or "0"
        char, _iso = get_flag_and_code(digits)
        row.append({"text": f"{char} {rng}", "callback_data": f"ap_r_{panel['id']}_{rng}", "style": "primary"})
        if len(row) == 2:
            kb.append(row); row = []
    if row:
        kb.append(row)
    nav = []
    if page > 0:
        nav.append({"text": "⬅ Prev", "callback_data": f"ap_g_{panel['id']}_{page - 1}", "style": "primary"})
    if page < pages - 1:
        nav.append({"text": "Next ➡", "callback_data": f"ap_g_{panel['id']}_{page + 1}", "style": "primary"})
    if nav:
        kb.append(nav)
    kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
    text = render_body_text(f"🌐 <b>{html.escape(panel.get('name', 'Panel'))}</b>\n{PEM['pin']} Select a range:  <i>({page + 1}/{pages})</i>")
    return text, {"inline_keyboard": kb}


def api_panel_get_number(panel, rng, user_id):
    """Returns (True, {"request_id","full_number"}) or (False, error_text)."""
    res = api_panel_call(panel, "/getnum/number", {"range": rng}, timeout=25)
    meta = res.get("meta", {})
    code = str(meta.get("code"))
    if code != "200":
        return False, ("Panel is not reachable right now" if code == "0" else api_panel_error_text(meta))
    d = res.get("data") or {}
    rid = str(d.get("request_id") or "")
    full = str(d.get("full_number") or d.get("number") or "").strip()
    clean = re.sub(r"\D", "", full)
    if not rid or not clean:
        return False, "Panel returned an invalid answer"
    api_pending[rid] = {"user_id": user_id, "panel_id": panel["id"], "full_number": clean, "range": rng,
                        "created": time.time(), "expires_at": time.time() + API_PANEL_WAIT}
    api_assigned_numbers[clean] = user_id
    mark_dirty()
    return True, {"request_id": rid, "full_number": clean}


def api_panels_text():
    panels = bot_settings.get("api_panels", [])
    return (f"🌐 <b>API Panels</b>\nPanels: {len(panels)}\nURL: <code>{html.escape(API_PANEL_URL)}</code>\n\n"
            "Each panel gives users a Panel → Range → Number flow in Get Number.")


def api_panels_keyboard():
    kb = [[{"text": "Add Panel", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "ap_add", "style": "success"}]]
    for p in bot_settings.get("api_panels", []):
        kb.append([{"text": f"{'🟢' if p.get('on', True) else '🔴'} {p.get('name', 'Panel')}", "callback_data": f"ap_m_{p['id']}", "style": "primary"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}


def api_panel_menu(pid):
    p = api_panel_get(pid) or {}
    key = str(p.get("key", ""))
    masked = (key[:4] + "…" + key[-4:]) if len(key) > 8 else "••••"
    on = p.get("on", True)
    text = render_body_text(f"🌐 <b>{html.escape(p.get('name', 'Panel'))}</b>\nStatus: {'ON 🟢' if on else 'OFF 🔴'}\nKey: <code>{html.escape(masked)}</code>")
    kb = {"inline_keyboard": [
        [{"text": "Turn OFF" if on else "Turn ON", "callback_data": f"ap_t_{pid}", "style": "primary"},
         {"text": "Test Connection", "callback_data": f"ap_x_{pid}", "style": "success"}],
        [{"text": "Delete Panel", "callback_data": f"ap_d_{pid}", "style": "danger"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "ap_control", "style": "primary"}],
    ]}
    return text, kb


def _api_poll_one(item):
    rid, e = item
    panel = api_panel_get(e.get("panel_id"))
    if not panel:
        api_pending.pop(rid, None)
        return
    res = api_panel_call(panel, "/check/status", {"request_id": rid}, timeout=10)
    meta = res.get("meta", {})
    code = str(meta.get("code"))
    if code == "404":
        api_pending.pop(rid, None)
        return
    if code != "200":
        return
    d = res.get("data") or {}
    if d.get("status") != "received":
        return
    api_pending.pop(rid, None)
    msgs = d.get("messages") or []
    if not msgs:
        msgs = [{"otp_code": d.get("otp_code"), "full_sms": d.get("full_sms") or d.get("message") or "", "service": d.get("service")}]
    for m in msgs[:1]:
        sms = str(m.get("full_sms") or m.get("message") or "")
        otp = str(m.get("otp_code") or "").strip() or extract_otp_code(sms) or "CODE"
        hint = re.sub(r"<[^>]+>", "", str(m.get("service") or "")).strip() or None
        _deliver_otp(e["full_number"], sms, otp, panel.get("name", "API"), service_hint=hint, assigned_map=api_assigned_numbers)


def api_panel_polling_thread():
    while True:
        try:
            now = time.time()
            for rid, e in list(api_pending.items()):
                if now > e.get("expires_at", 0):
                    api_pending.pop(rid, None)
                    try:
                        send_message(e["user_id"], render_body_text("⌛ No SMS received for this number. It has expired — please get a new number."))
                    except Exception:
                        pass
            items = list(api_pending.items())
            if items:
                with ThreadPoolExecutor(max_workers=8) as ex:
                    list(ex.map(_api_poll_one, items))
        except Exception as e:
            print(f"[api panel poll] {e}")
        time.sleep(5)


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
               mk_polling_thread, auto_range_thread, api_panel_polling_thread]:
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
