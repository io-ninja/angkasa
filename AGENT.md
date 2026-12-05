# ANGKASA — Agent Guide

Live flight-tracking web app for Indonesian airspace, built for Asca's personal use.
Sibling apps: SEPOOR (trains), SEGARA (ships), KOMODITAS (commodity map).

## Stack

- **Frontend:** single-file `index.html` (Leaflet 1.9.4 from CDN, no build step beyond `build.py` copying `template.html` → `index.html`). Edit `template.html`, never `index.html` directly.
- **Backend:** Python stdlib proxy (`proxy/proxy.py`, no pip deps) merging 4 flight-data sources server-side, deduped by ICAO24 hex.
- **Deploy:** VPS "uy" (Sumopod, 43.159.43.206) — `~/apps/angkasa/`, systemd user service `angkasa-proxy` (127.0.0.1:8093), nginx:alpine container `angkasa` via containerd+nerdctl (`--net host`, port 8083, bind-mounted `index.html` + `default.conf`), Cloudflare Tunnel "uy" ingress `angkasa.i-o.my.id → localhost:8083`.

## Redeploy procedure

1. Edit `template.html` (and/or `proxy/proxy.py`).
2. `python3 build.py` → `index.html`.
3. SFTP `index.html` (and `proxy.py`) to VPS `~/apps/angkasa/` — **overwrite in place** (bind-mounted single files: rename breaks the mount).
4. `sudo nerdctl restart angkasa` (and `systemctl --user restart angkasa-proxy` if proxy changed).
5. Verify: `curl https://angkasa.i-o.my.id/` shows the new version string, sha256 of VPS file matches local, `/api/planes?bbox=-7,106,-6,107` returns merged counts.
6. Mobile check: Playwright + hatch-chromium-sandbox, local stub copy (see ARCHITECTURE.md §Testing).

## Rules

- **Personal use only.** Not a public product; no analytics, no tracking, no accounts.
- **Free sources only.** Never add a paid API or one requiring a key Asca hasn't provided.
- **Flightradar24 feed is unofficial** (public-map endpoint, ToS-prohibited for programmatic use). Asca accepted this SEGARA-style. Always keep OpenSky + adsb.fi + adsb.lol as fallback; if FR24 breaks, the app must still work.
- **OpenSky anonymous quota:** 400 credits/day, large bbox = 4 credits → proxy caches OpenSky 900s. Do not lower that cache without a free-account credential from Asca.
- **adsb.lol quota:** 500 req/day/IP → grid fetch only for small viewports (≤14°×14°), cache 90s.
- **adsb.fi:** 1 req/s polite rate, grid ≤16 points, cache 45s.
- **No secrets in repo.** `cf_add_angkasa.js` (Cloudflare Zone/Tunnel IDs) stays out of any public repo.
- **UI copy in plain Indonesian.** No jargon in user-facing labels ("Perbesar peta…", "Naik ↑/Turun ↓"), source names only in the "Sumber Data" panel, never credit internal agents/tools in the UI.
- **Responsive first:** ≤900px sidebar = drawer + backdrop + "✕ Tutup Panel"; detail = bottom sheet ≤52dvh with drag handle; map pans up 24% on select so the sheet doesn't cover the plane; touch targets ≥42px; search input 16px.
- Version string in footer (`ANGKASA vX.Y`) bumps on every deploy.

## Data model (normalized plane)

`hex` (ICAO24 lowercase), `callsign`, `flight` (commercial no.), `reg`, `type` (ICAO type code), `airline` (IATA), `lat`, `lon`, `alt_ft`, `gs_kt`, `track` (deg), `vrate_fpm`, `squawk`, `origin`/`dest` (IATA), `on_ground`, `ts` (epoch s), `sources[]`.

Merge rule: key = hex; freshest `ts` wins position; empty fields filled from other sources (FR24 route/reg/type preferred).
