# ANGKASA — Architecture

## Overview

```
Browser (Leaflet, single-file HTML)
   │  GET /api/planes?bbox=S,W,N,E   (every 15s + on map move)
   │  GET /api/airports              (once)
   ▼
nginx container "angkasa" (:8083, --net host) ── static index.html
   │  /api/ → proxy_pass 127.0.0.1:8093
   ▼
proxy.py (systemd user service "angkasa-proxy", stdlib only)
   ├─ Flightradar24 feed.js   (bounds=N,S,W,E; UA + Referer; cache 10s)
   ├─ OpenSky /states/all     (bbox; anonymous; cache 900s — 400 credits/day)
   ├─ adsb.fi /api/v3 grid    (≤16 pts × 250nm; cache 45s)
   ├─ adsb.lol /v2 grid       (small viewports only; cache 90s — 500/day/IP)
   └─ OurAirports airports.csv (ID large+medium; cache 24h)
   ▼
merge(): dedupe by ICAO24 hex, freshest position wins, fill empty fields
```

Public URL: https://angkasa.i-o.my.id (Cloudflare Tunnel "uy" → localhost:8083).

## Why a proxy

All four sources block CORS for other origins, and FR24/OpenSky need server-side
caching to respect quotas. The proxy also normalizes three different wire formats
(FR24 positional arrays, OpenSky state vectors, readsb JSON) into one plane model.

## Source notes

| Source | Endpoint | Coverage (ID bbox, 2026-12-05) | Caveat |
|---|---|---|---|
| Flightradar24 | `data-cloud.flightradar24.com/zones/fcgi/feed.js?bounds=N,S,W,E&faa=1&satellite=1&mlat=1&flarm=1&adsb=1&gnd=1&air=1&estimated=1&maxage=14400&gliders=1` | ~418 | Unofficial; ToS prohibits programmatic use; may break/block anytime |
| OpenSky | `opensky-network.org/api/states/all?lamin&lomin&lamax&lomax` | ~148 | Anonymous 400 credits/day (bbox=4); free account = 4,000/day |
| adsb.fi | `opendata.adsb.fi/api/v3/lat/{lat}/lon/{lon}/dist/250` | ~108 (grid) | Personal non-commercial, 1 req/s |
| adsb.lol | `api.adsb.lol/v2/lat/{lat}/lon/{lon}/dist/250` | ~37–70 (grid) | ODbL 1.0; 500 req/day/IP anonymous |
| OurAirports | `davidmegginson.github.io/ourairports-data/airports.csv` | 82 ID airports (large+medium) | Public domain |

FR24 field indices: 0=icao24, 1=lat, 2=lon, 3=track, 4=alt ft, 5=gs kt, 6=squawk,
8=type, 9=reg, 10=epoch, 11=origin IATA, 12=dest IATA, 13=flight no, 14=on_ground,
15=vertical speed fpm, 16=callsign, 18=airline IATA.

## Frontend

- Leaflet map, OSM tiles, zoom control bottom-right.
- Plane markers: SVG plane rotated by `track`, colored by altitude band
  (>25k ft yellow, 10–25k teal, <10k green, ground gray). Icon size by zoom
  (18/22/26px), hit area ≥38px. Cap 600 divIcons; beyond that canvas circleMarkers.
- **Smooth motion (v1.3):** no WebSocket exists in any free source, so the frontend
  polls every 15s and dead-reckons between polls: every 1s each marker is moved
  along its track at `gs_kt` (extrapolation capped at 60s from data `ts`).
- Filters: Semua / Komersial (has flight or airline) / Umum & Pribadi /
  Helikopter (type-code heuristic) / Di Darat — with live counts.
- List sorted by distance from map center, with km labels; tap → `flyTo` + detail.
- Detail panel: route line (dashed origin→dest, solid origin→plane), progress bar
  (% of great-circle distance + km remaining), plain-language vertical state
  (Naik ↑ / Turun ↓ / Datar), follow mode (map pans with the plane each tick).
- Airports layer toggle (82 OurAirports ID points with popups).
- First-run hint bar (sessionStorage), empty-state hint, "MEMUAT…" loading chip.

## Testing

- API: `curl "https://angkasa.i-o.my.id/api/planes?bbox=-11,95,6,141"` → merged
  total + per-source counts; Jakarta bbox `-7,106,-6,107` should show all 4 sources.
- Desktop: live browser check (stats, detail panel, filters, search).
- Mobile (390×844): Playwright + `/opt/hatch/bin/hatch-chromium-sandbox`
  (no internet in sandbox → local copy with Leaflet downloaded + `/api/*` stubbed
  via `window.fetch` override; `--allow-file-access-from-files`). Movement test:
  stub with fresh `ts`, assert marker lat/lng changes over 3s.

## Known limits

- Eastern Indonesia (Papua, Maluku, Sulawesi) is sparse in all free sources;
  FR24 (MLAT/satellite/estimated) is the only source with real coverage there.
- OpenSky positions can be up to 15 min old (quota cache) — they mostly lose the
  merge to fresher FR24/adsb.fi positions and act as enrichment/fallback.
- adsb.fi grid is skipped at very wide views (>16 points) → its stat reads 0 at
  full-Indonesia zoom; it contributes from regional zoom inward.
- No flight history/trails (would need server-side position logging — not built).
