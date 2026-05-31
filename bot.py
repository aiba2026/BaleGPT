-- coding: utf-8 --

import json, time, os, sqlite3, random
from urllib import request

TOKEN = "2141583024:uyyYMn4l_e8hLGnan2ew9CyD1ZE452rlBcc"
ADMIN_ID = 123456789
BASE_URL = f"https://tapi.bale.ai/bot{TOKEN}/"

================= ذخیره =================

DATA_DIR = "BaleGPT"
os.makedirs(DATA_DIR, exist_ok=True)
DB = os.path.join(DATA_DIR, "bot.db")

conn = sqlite3.connect(DB, check_same_thread=False)
c = conn.cursor()

================= دیتابیس =================

c.execute("""
CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY,
gender TEXT,
province TEXT,
coins INTEGER DEFAULT 10,
ref INTEGER,
banned INTEGER DEFAULT 0
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS queue(
id INTEGER PRIMARY KEY
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS pairs(
u1 INTEGER,
u2 INTEGER
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS invites(
user INTEGER,
ref INTEGER
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS logs(
sender INTEGER,
receiver INTEGER,
msg TEXT,
t INTEGER
)
""")

conn.commit()

================= ارسال =================

def send(cid, text):
try:
request.urlopen(
request.Request(
BASE_URL + "sendMessage",
data=json.dumps({"chat_id": cid, "text": text}).encode(),
headers={"Content-Type": "application/json"}
)
)
except:
pass

================= کاربر =================

def ensure_user(uid):
c.execute("INSERT OR IGNORE INTO users(id) VALUES(?)", (uid,))
conn.commit()

================= ضدتقلب ساده =================

def is_banned(uid):
c.execute("SELECT banned FROM users WHERE id=?", (uid,))
r = c.fetchone()
return r and r[0] == 1

================= صف =================

def add_queue(uid):
c.execute("INSERT OR IGNORE INTO queue VALUES(?)", (uid,))
conn.commit()

def pop_two():
c.execute("SELECT id FROM queue LIMIT 2")
u = c.fetchall()

if len(u) < 2:
    return None

u1, u2 = u[0][0], u[1][0]

c.execute("DELETE FROM queue WHERE id IN (?,?)", (u1, u2))
conn.commit()

return u1, u2

def set_pair(a,b):
c.execute("INSERT INTO pairs VALUES(?,?)", (a,b))
conn.commit()

def get_pair(uid):
c.execute("""
SELECT u2 FROM pairs WHERE u1=?
UNION
SELECT u1 FROM pairs WHERE u2=?
""", (uid, uid))

r = c.fetchone()
return r[0] if r else None

================= سکه =================

def add_coin(uid, amount):
c.execute("UPDATE users SET coins = coins + ? WHERE id=?", (amount, uid))
conn.commit()

================= لاگ =================

def log(a,b,msg):
c.execute("INSERT INTO logs VALUES(?,?,?,?)", (a,b,msg,int(time.time())))
conn.commit()

================= پاسخ هوشمند =================

def ai(text):
t = text.lower()

if "سلام" in t:
    return random.choice(["سلام 🙂","هلو 😄","سلام خوبی؟"])

if "خوبی" in t:
    return random.choice(["خوبم تو؟","عالی 😍","بد نیستم"])

if "اسم" in t:
    return "نمیگم 😄"

return random.choice(["باشه 👍","😂","اوکی","چی میگی؟"])

================= پنل =================

def admin(cid):
c.execute("SELECT COUNT(*) FROM users")
u = c.fetchone()[0]

c.execute("SELECT COUNT(*) FROM pairs")
p = c.fetchone()[0]

send(cid,
f"📊 مدیریت\n\n👥 کاربران: {u}\n💬 چت‌ها: {p}")

================= هندل =================

def handle(cid,text):

if is_banned(cid):
    return

ensure_user(cid)

# start
if text == "/start":
    send(cid,
    "👋 خوش آمدی\n\n🎲 چت ناشناس\n🧠 هوشمند\n💰 سکه\n🔚 خروج")
    return

# admin panel
if cid == ADMIN_ID and text == "777":
    admin(cid)
    return

# queue
if text == "🎲 چت ناشناس":
    add_queue(cid)
    send(cid,"⏳ در حال پیدا کردن هم‌صحبت...")

    pair = pop_two()

    if pair:
        set_pair(pair[0],pair[1])
        send(pair[0],"🔗 وصل شدی")
        send(pair[1],"🔗 وصل شدی")
    return

# coins
if text == "💰 سکه":
    c.execute("SELECT coins FROM users WHERE id=?", (cid,))
    coins = c.fetchone()[0]
    send(cid, f"💰 سکه تو: {coins}")
    return

# chat
pair = get_pair(cid)

if pair:
    send(pair,text)
    log(cid,pair,text)
    add_coin(cid,1)
    return

# ai
if text == "🧠 هوشمند":
    send(cid, ai(text))
    return

send(cid,"❗ اول وارد چت شو")

================= loop =================

def get_updates(offset=None):
url = BASE_URL+"getUpdates?timeout=30"
if offset:
url += f"&offset={offset}"
try:
return json.loads(request.urlopen(url).read())["result"]
except:
return []

def main():
print("🚀 PRO BOT RUNNING...")
offset=None

while True:
    for u in get_updates(offset):
        offset=u["update_id"]+1
        if "message" in u:
            m=u["message"]
            handle(m["chat"]["id"],m.get("text",""))
    time.sleep(1)

if name=="main":
main()
