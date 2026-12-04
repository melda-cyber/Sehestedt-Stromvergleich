import urllib.request, json, time

def get_awattar(start_ms, end_ms):
    url = f"https://api.awattar.de/v1/marketdata?start={start_ms}&end={end_ms}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode()).get("data", [])

now_ms = int(time.time() * 1000)
day_ms = 86400 * 1000
start_today = (now_ms // day_ms) * day_ms - 3600 * 1000

recent = get_awattar(start_today, start_today + 2 * day_ms)

hist = []
for q in range(1, 5):
    q_end = start_today - (q - 1) * 91 * day_ms
    q_start = start_today - q * 91 * day_ms
    hist.extend(get_awattar(q_start, q_end))
    time.sleep(0.5)

with open("daten.json", "w") as f:
    json.dump({"updated": now_ms, "recent": recent, "hist": hist}, f)

print("Erfolgreich:", len(recent), len(hist))
