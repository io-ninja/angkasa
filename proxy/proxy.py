#!/usr/bin/env python3
"""ANGKASA proxy — gabung Flightradar24 (feed publik) + OpenSky + adsb.fi + adsb.lol.
Dedupe by ICAO24 hex, posisi termuda menang. Pemakaian pribadi."""
import json, time, math, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
FR24 = "https://data-cloud.flightradar24.com/zones/fcgi/feed.js"
OSKY = "https://opensky-network.org/api/states/all"
ADSBFI = "https://opendata.adsb.fi/api/v3/lat/{lat}/lon/{lon}/dist/250"
ADSBLOL = "https://api.adsb.lol/v2/lat/{lat}/lon/{lon}/dist/250"
AIRPORTS_CSV = "https://davidmegginson.github.io/ourairports-data/airports.csv"

cache = {}  # key -> (ts, data)

def fetch(url, headers=None, ttl=30, timeout=20):
    now = time.time()
    if url in cache and now - cache[url][0] < ttl:
        return cache[url][1]
    req = urllib.request.Request(url, headers=headers or {"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
    except Exception:
        return cache.get(url, (0, None))[1]
    cache[url] = (now, data)
    return data

def jfetch(url, headers=None, ttl=30):
    raw = fetch(url, headers, ttl)
    if not raw: return None
    try: return json.loads(raw)
    except Exception: return None

def fr24(bbox):
    n, s, w, e = bbox
    url = (f"{FR24}?bounds={n},{s},{w},{e}&faa=1&satellite=1&mlat=1&flarm=1&adsb=1"
           f"&gnd=1&air=1&vehicles=0&estimated=1&maxage=14400&gliders=1&stats=0&ems=1")
    d = jfetch(url, {"User-Agent": UA, "Referer": "https://www.flightradar24.com/"}, ttl=10)
    out = []
    if not isinstance(d, dict): return out
    for k, v in d.items():
        if k in ("full_count", "version", "stats") or not isinstance(v, list) or len(v) < 19: continue
        out.append({
            "hex": str(v[0]).lower(), "lat": v[1], "lon": v[2], "track": v[3],
            "alt_ft": v[4], "gs_kt": v[5], "squawk": v[6] or "", "type": v[8] or "",
            "reg": v[9] or "", "ts": v[10], "origin": v[11] or "", "dest": v[12] or "",
            "flight": v[13] or "", "on_ground": bool(v[14]), "vrate_fpm": v[15] or 0,
            "callsign": (v[16] or "").strip(), "airline": v[18] or "", "source": "Flightradar24",
        })
    return out

def opensky(bbox):
    n, s, w, e = bbox
    url = f"{OSKY}?lamin={s}&lomin={w}&lamax={n}&lomax={e}"
    d = jfetch(url, ttl=900)  # anonymous: 400 kredit/hari, bbox besar = 4 kredit
    out = []
    if not d: return out
    for x in (d.get("states") or []):
        if x[5] is None or x[6] is None: continue
        alt_m = x[13] if x[13] is not None else x[7]
        out.append({
            "hex": str(x[0]).lower(), "lat": x[6], "lon": x[5],
            "track": x[10], "alt_ft": round(alt_m * 3.28084) if alt_m is not None else None,
            "gs_kt": round(x[9] * 1.94384, 1) if x[9] is not None else None,
            "squawk": x[14] or "", "type": "", "reg": "", "ts": x[4] or x[3],
            "origin": "", "dest": "", "flight": "", "on_ground": bool(x[8]),
            "vrate_fpm": round(x[11] * 196.85) if x[11] is not None else 0,
            "callsign": (x[1] or "").strip(), "airline": "", "source": "OpenSky",
        })
    return out

def readsb_grid(base, bbox, source, ttl):
    n, s, w, e = bbox
    pts = []
    lat = s + 1.75
    while lat < n:
        lon = w + 1.75
        while lon < e:
            pts.append((round(lat, 2), round(lon, 2)))
            lon += 3.5
        lat += 3.5
    if not pts: pts = [(round((n+s)/2, 2), round((w+e)/2, 2))]
    if len(pts) > 16: return []
    out = []
    for la, lo in pts:
        d = jfetch(base.format(lat=la, lon=lo), ttl=ttl)
        if not d: continue
        for a in (d.get("ac") or []):
            if a.get("lat") is None or a.get("lon") is None: continue
            alt = a.get("alt_baro")
            out.append({
                "hex": str(a.get("hex", "")).lower(), "lat": a["lat"], "lon": a["lon"],
                "track": a.get("track"), "alt_ft": alt if isinstance(alt, (int, float)) else 0,
                "gs_kt": a.get("gs"), "squawk": a.get("squawk") or "", "type": a.get("t") or "",
                "reg": a.get("r") or "", "ts": int(time.time() - (a.get("seen_pos") or 0)),
                "origin": "", "dest": "", "flight": "", "on_ground": alt == "ground",
                "vrate_fpm": a.get("baro_rate") or 0,
                "callsign": (a.get("flight") or "").strip(), "airline": "", "source": source,
            })
        time.sleep(0.15)
    return out

def airports():
    raw = fetch(AIRPORTS_CSV, ttl=86400, timeout=30)
    if not raw: return []
    import csv, io
    out = []
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8", "replace"))):
        if row.get("iso_country") != "ID": continue
        if row.get("type") not in ("large_airport", "medium_airport"): continue
        try:
            out.append({"icao": row["ident"], "iata": row.get("iata_code") or "",
                        "name": row["name"], "city": row.get("municipality") or "",
                        "lat": float(row["latitude_deg"]), "lon": float(row["longitude_deg"]),
                        "type": row["type"]})
        except Exception: continue
    return out

def merge(lists):
    best = {}
    for lst in lists:
        for p in lst:
            h = p["hex"]
            if not h: continue
            cur = best.get(h)
            if cur is None:
                p["sources"] = [p["source"]]
                best[h] = p
            else:
                if p["source"] not in cur["sources"]: cur["sources"].append(p["source"])
                # posisi termuda menang; lengkapi field kosong dari yang lain
                if (p.get("ts") or 0) > (cur.get("ts") or 0):
                    keep_src = cur["sources"]
                    for f in ("origin", "dest", "flight", "airline", "reg", "type"):
                        if not p.get(f) and cur.get(f): p[f] = cur[f]
                    p["sources"] = keep_src
                    best[h] = p
                else:
                    for f in ("origin", "dest", "flight", "airline", "reg", "type"):
                        if not cur.get(f) and p.get(f): cur[f] = p[f]
    return list(best.values())

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_json(self, obj):
        body = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path == "/health":
            return self.send_json({"ok": True})
        if u.path == "/api/airports":
            return self.send_json({"airports": airports()})
        if u.path == "/api/planes":
            try:
                s, w, n, e = [float(x) for x in q["bbox"][0].split(",")]
            except Exception:
                s, w, n, e = -11, 95, 6, 141
            bbox = (n, s, w, e)
            lists = [fr24(bbox), opensky(bbox),
                     readsb_grid(ADSBFI, bbox, "adsb.fi", 45)]
            # adsb.lol: kuota 500/hari/IP -> hanya untuk viewport kecil
            if (n - s) <= 14 and (e - w) <= 14:
                lists.append(readsb_grid(ADSBLOL, bbox, "adsb.lol", 90))
            planes = merge(lists)
            counts = {}
            for lst, name in zip(lists, ["Flightradar24", "OpenSky", "adsb.fi", "adsb.lol"]):
                counts[name] = len(lst)
            return self.send_json({"planes": planes, "total": len(planes),
                                   "sources": counts, "ts": int(time.time())})
        self.send_response(404); self.end_headers()

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8093), H).serve_forever()
