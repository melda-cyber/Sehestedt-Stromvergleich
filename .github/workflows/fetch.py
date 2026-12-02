import urllib.request
import json
import time

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

# Offizielle SMARD-Daten (Bundesnetzagentur, Marktpreis DE/LU = 4169)
idx = get_json("https://smard.de")
timestamps = idx.get("timestamps", [])[-54:]  # Die letzten 54 Wochen (über 1 Jahr)

all_points = []
for ts in timestamps:
    try:
        data = get_json(f"https://smard.de_{ts}.json")
        for p in data.get("series", []):
            if p[1] is not None:
                all_points.append({"start_timestamp": p[0], "marketprice": p[1]})
    except Exception:
        pass

now_ms = int(time.time() * 1000)
day_ms = 86400 * 1000
start_today = (now_ms // day_ms) * day_ms - 7200 * 1000

recent = [x for x in all_points if x["start_timestamp"] >= start_today]
hist = [x for x in all_points if x["start_timestamp"] < start_today]

with open("daten.json", "w") as f:
    json.dump({"updated": now_ms, "recent": recent, "hist": hist}, f)

print(f"Erfolgreich gespeichert: {len(recent)} aktuelle, {len(hist)} historische Stunden.")
