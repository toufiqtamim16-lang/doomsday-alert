"""Avengers: Doomsday - Star Cineplex ticket alert (runs on GitHub Actions). Alert only."""
from datetime import datetime, timezone, timedelta
import json
import os
import urllib.parse
import urllib.request

SLUG = "avengers-doomsday"
MOVIE_ID = "644a3bb9-0dca-4b45-87b4-f86c90936dc5"
PAGE = "https://starcineplex.com/movies/avengers-doomsday"
CATALOG_API = "https://api.kichole.com/catalog/api/movies"
SHOWS_API = "https://api.kichole.com/inventory/api/shows"
HDR = {"User-Agent": "Mozilla/5.0", "Origin": "https://starcineplex.com"}
STATE = "alert_count.txt"
MAX_ALERTS = 6

TOKEN = os.environ["BOT_TOKEN"]
CHAT_IDS = [c.strip() for c in os.environ["CHAT_IDS"].split(",") if c.strip()]


def get(url):
    req = urllib.request.Request(url, headers=HDR)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def send(text):
    for cid in CHAT_IDS:
        data = urllib.parse.urlencode({"chat_id": cid, "text": text}).encode()
        try:
            urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data, timeout=30)
        except Exception as e:
            print("send failed", cid, e)


count = int(open(STATE).read().strip() or 0) if os.path.exists(STATE) else 0

if os.environ.get("TEST") == "1":
    send("GitHub bot test: Doomsday alert bot online e chalu ache. Laptop bondho thakleo cholbe.")

m = get(f"{CATALOG_API}/{SLUG}")
on_sale = get(f"{CATALOG_API}?listing=on-sale")
try:
    shows = get(f"{SHOWS_API}?movieId={m.get('id') or MOVIE_ID}")
except Exception as e:
    print("shows check warning:", e)
    shows = []

today_bd = datetime.now(timezone(timedelta(hours=6))).strftime("%Y-%m-%d")
valid_statuses = {"selling", "published", "scheduled"}
active_shows = [
    s for s in (shows if isinstance(shows, list) else [])
    if (not s.get("status") or str(s.get("status")).strip().lower() in valid_statuses)
    and (not s.get("date") or s.get("date") >= today_bd)
]

in_sale = any(
    x.get("slug") == SLUG
    or "doomsday" in (x.get("slug") or "").lower()
    or "doomsday" in ((x.get("title") or {}).get("en") or "").lower()
    for x in (on_sale if isinstance(on_sale, list) else [])
)
is_open = len(active_shows) > 0 or in_sale or m.get("isNowShowing") is True
print(f"open={is_open} active_shows={len(active_shows)} in_sale={in_sale} mode={m.get('bdReleaseMode')} alerts_sent={count}")

if is_open and count < MAX_ALERTS:
    send(f"🎟️ AVENGERS: DOOMSDAY TICKET OPEN!\nEkhoni book koro:\n{PAGE}")
    with open(STATE, "w") as f:
        f.write(str(count + 1))
