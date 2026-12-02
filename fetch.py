import urllib.request, json, time
from datetime import datetime, timedelta, timezone

now = datetime.now(timezone.utc)
s_date = (now - timedelta(days=366)).strftime("%Y-%m-%d")
e_date = (now + timedelta(days=2)).strftime("%Y-%m-%d")

url = "https://energy-charts.info" + s_date + "&end=" + e_date
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=30) as r:
    raw = json.loads(r.read().decode())

hourly = {}
for sec, price in zip(raw.get("unix_seconds", []), raw.get("price", [])):
    if price is not None:
        hourly.setdefault((sec // 3600) * 3600, []).append(price)

all_points = [
    {"start_timestamp": sec * 1000, "marketprice": sum(vals) / len(vals)}
    for sec, vals in sorted(hourly.items())
]

now_ms = int(time.time() * 1000)
start_today = (now_ms // 86400000) * 86400000 - 3600000

with open("daten.json", "w") as f:
    json.dump({
        "updated": now_ms,
        "recent": [x for x in all_points if x["start_timestamp"] >= start_today],
        "hist": [x for x in all_points if x["start_timestamp"] < start_today]
    }, f)
