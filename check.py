"""Avengers: Doomsday - Star Cineplex ticket alert (runs on GitHub Actions). Alert only."""
import json
import os
import urllib.parse
import urllib.request

SLUG = "avengers-doomsday"
PAGE = "https://starcineplex.com/movies/avengers-doomsday"
API = "https://api.kichole.com/catalog/api/movies"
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

m = get(f"{API}/{SLUG}")
on_sale = get(f"{API}?listing=on-sale")
in_sale = any(x.get("slug") == SLUG for x in on_sale)
mode = m.get("bdReleaseMode")
is_open = in_sale or m.get("isNowShowing") is True or (mode and mode != "coming-soon")
print(f"open={is_open} in_sale={in_sale} mode={mode} alerts_sent={count}")

if is_open and count < MAX_ALERTS:
    send(f"AVENGERS: DOOMSDAY TICKET OPEN!\nEkhoni book koro:\n{PAGE}")
    with open(STATE, "w") as f:
        f.write(str(count + 1))
