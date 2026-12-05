# ANGKASA — Live Tracking Pesawat Indonesia

Peta live tracking pesawat untuk wilayah udara Indonesia — pemakaian pribadi.
Satu file HTML + proxy Python kecil yang menggabungkan 4 sumber data gratis
dan menduplikasinya per ICAO24.

**Live:** https://angkasa.i-o.my.id

## Fitur

- Pesawat live dari Flightradar24 + OpenSky + adsb.fi + adsb.lol, digabung & didedupe
- Gerakan mulus (interpolasi tiap detik, data segar tiap 15 detik)
- Filter: Komersial / Umum & Pribadi / Helikopter / Di Darat
- Pencarian callsign, nomor penerbangan, registrasi, rute
- Panel detail: garis rute + progress perjalanan, ketinggian, kecepatan, arah, squawk
- Mode "Ikuti Pesawat", layer 82 bandara Indonesia
- Responsif: drawer + bottom sheet di HP

## Menjalankan

Frontend: buka `index.html` lewat web server apa pun (butuh `/api/` di origin yang sama).

Proxy:

```bash
python3 proxy/proxy.py   # listen 127.0.0.1:8093
```

Endpoint:

- `GET /api/planes?bbox=S,W,N,E` → `{planes[], total, sources{}, ts}`
- `GET /api/airports` → `{airports[]}` (OurAirports, Indonesia large+medium)
- `GET /health` → `{ok:true}`

Build: `python3 build.py` (menyalin `template.html` → `index.html`).

## Sumber data

- [Flightradar24](https://www.flightradar24.com) — feed peta publik (tidak resmi)
- [OpenSky Network](https://opensky-network.org) — REST API
- [adsb.fi](https://www.adsb.fi) — open data ADS-B
- [adsb.lol](https://adsb.lol) — open data ADS-B (ODbL 1.0)
- [OurAirports](https://ourairports.com) — data bandara (public domain)

## Dokumen

- [AGENT.md](AGENT.md) — panduan agent & prosedur deploy
- [ARCHITECTURE.md](ARCHITECTURE.md) — arsitektur & catatan sumber
- [DESIGN.md](DESIGN.md) — sistem desain neo-brutalism
