---
name: ANGKASA
colors:
  ink: "#111111"
  paper: "#FFF6E9"
  card: "#FFFFFF"
  yellow: "#FFD02F"
  teal: "#4ECDC4"
  green: "#9BE15D"
  red: "#FF6B6B"
  gray: "#999999"
  alt-cruise: "#FFD02F"
  alt-mid: "#4ECDC4"
  alt-low: "#9BE15D"
  alt-ground: "#999999"
  route-done: "#0A6C66"
typography:
  display:
    fontFamily: Space Grotesk
    fontWeight: 700
    letterSpacing: 0.5px
  display-lg:
    fontFamily: Space Grotesk
    fontSize: 22px
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: 0.5px
  body:
    fontFamily: Space Grotesk
    fontWeight: 400
  body-bold:
    fontFamily: Space Grotesk
    fontWeight: 700
  label:
    fontFamily: Space Grotesk
    fontSize: 11px
    fontWeight: 700
    letterSpacing: 0.5px
rounded:
  none: 0px
  sm: 0px
  md: 0px
  lg: 0px
spacing:
  xs: 4px
  sm: 8px
  md: 12px
  lg: 16px
  border-sm: 2px
  border: 3px
  shadow-sm: 2px
  shadow: 4px
components:
  header:
    backgroundColor: "{colors.yellow}"
    textColor: "{colors.ink}"
    borderBottom: "{spacing.border} solid {colors.ink}"
  stat-card:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    border: "{spacing.border-sm} solid {colors.ink}"
    boxShadow: "{spacing.shadow-sm} {spacing.shadow-sm} 0 {colors.ink}"
    padding: "4px 10px"
  chip:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    border: "{spacing.border-sm} solid {colors.ink}"
    boxShadow: "{spacing.shadow-sm} {spacing.shadow-sm} 0 {colors.ink}"
    typography: "{typography.label}"
  chip-on:
    backgroundColor: "{colors.green}"
    textColor: "{colors.ink}"
  panel:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    border: "{spacing.border} solid {colors.ink}"
    boxShadow: "{spacing.shadow} {spacing.shadow} 0 {colors.ink}"
    padding: "{spacing.md}"
  button:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    border: "{spacing.border-sm} solid {colors.ink}"
    boxShadow: "{spacing.shadow-sm} {spacing.shadow-sm} 0 {colors.ink}"
    typography: "{typography.body-bold}"
  button-active:
    backgroundColor: "{colors.yellow}"
    textColor: "{colors.ink}"
  button-follow-active:
    backgroundColor: "{colors.teal}"
    textColor: "{colors.ink}"
  button-close-panel:
    backgroundColor: "{colors.red}"
    textColor: "#FFFFFF"
  plane-card:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    border: "{spacing.border-sm} solid {colors.ink}"
    boxShadow: "{spacing.shadow-sm} {spacing.shadow-sm} 0 {colors.ink}"
    padding: "{spacing.sm}"
  type-badge:
    backgroundColor: "{colors.teal}"
    textColor: "{colors.ink}"
    border: "{spacing.border-sm} solid {colors.ink}"
    typography: "{typography.label}"
  legend:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    border: "{spacing.border-sm} solid {colors.ink}"
    boxShadow: "{spacing.shadow-sm} {spacing.shadow-sm} 0 {colors.ink}"
    typography: "{typography.label}"
  hint-bar:
    backgroundColor: "{colors.ink}"
    textColor: "#FFFFFF"
    typography: "{typography.body-bold}"
  progress-bar:
    backgroundColor: "{colors.teal}"
    border: "{spacing.border-sm} solid {colors.ink}"
  detail-panel:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    border: "{spacing.border} solid {colors.ink}"
    boxShadow: "{spacing.shadow} {spacing.shadow} 0 {colors.ink}"
---

## Overview

ANGKASA memakai bahasa visual yang sama dengan SEPOOR, SEGARA, dan KOMODITAS:
**neo-brutalism** — sudut tajam (radius 0), border hitam tebal, shadow keras
tanpa blur, warna datar berani. Kesan yang dicari: papan informasi bandara
yang dicetak tebal — terbaca sekilas, terasa fisik. Token di file ini adalah
sumber kebenaran; CSS di `template.html` mengikuti token ini.

## Colors

- **Ink (#111111):** satu-satunya warna garis & teks utama.
- **Paper (#FFF6E9):** latar halaman & sidebar. **Card (#FFFFFF):** latar
  panel, kartu, tombol.
- **Yellow (#FFD02F):** warna brand — header, tombol aktif, pesawat jelajah
  tinggi. Selalu dipasangkan dengan teks ink.
- **Teal (#4ECDC4):** pesawat ketinggian menengah, badge tipe, progress bar,
  tombol "mengikuti" aktif. **Green (#9BE15D):** pesawat rendah & chip LIVE.
  **Red (#FF6B6B):** hanya tombol "✕ Tutup Panel" (destruktif/keluar).
  **Gray (#999999):** pesawat di darat (sengaja paling pudar).
- Warna per ketinggian (`alt-*`) adalah token terpisah supaya legenda,
  marker peta, dan titik canvas selalu sinkron: cruise >25.000 ft,
  mid 10.000–25.000 ft, low <10.000 ft, ground di darat.
- **Route-done (#0A6C66):** garis rute yang sudah ditempuh (solid);
  sisa rute digambar putus-putus ink 55%.

## Typography

Satu keluarga: **Space Grotesk**. Judul & angka statistik bold 700,
label uppercase 11px letter-spacing 0.5px. Input pencarian 16px
(mencegah auto-zoom iOS).

## Layout

- Kerangka: header (kuning) → main (sidebar 320px + peta) → footer tipis.
  Body flex-column; main `flex:1; min-height:0` (tidak ada tinggi kalkulasi
  yang bisa memotong konten saat header membungkus dua baris).
- Di bawah 900px: sidebar jadi drawer dari kiri (85vw maks 340px) + backdrop
  + tombol "✕ Tutup Panel" merah; panel detail jadi lembar bawah 52dvh
  dengan drag-handle bar; peta bergeser ke atas 24% saat pesawat dipilih.
- Di bawah 640px: header satu baris (hanya statistik PESAWAT + chip LIVE),
  footer disembunyikan. Angka per sumber hidup di panel "Sumber Data".

## Components

- **Stat card:** kotak card berborder 2px, angka besar di atas label
  uppercase 10px. Statistik header berbahasa awam: PESAWAT / DI UDARA /
  DI DARAT — bukan nama sumber.
- **Tombol:** pola tombol fisik — border 2px, shadow keras 2px, ditekan
  bergeser `translate(1px,1px)` shadow menyusut 1px. Target sentuh ≥42px
  pada pointer kasar.
- **Plane card:** nomor penerbangan/callsign bold + badge tipe + jarak km
  dari tengah peta, baris rute berwarna route-done, baris meta
  (registrasi · ketinggian · kecepatan). Daftar diurutkan dari terdekat.
- **Marker peta:** SVG pesawat berputar sesuai track, isi warna ketinggian,
  stroke ink 1px, drop-shadow 1px. Ukuran ikon mengikuti zoom (18/22/26px),
  area ketuk ≥38px. Di atas 600 pesawat tampil, sisanya circleMarker canvas
  radius 3 (performa).
- **Marker bandara:** circleMarker radius 3–5, isi putih, border ink;
  popup kode + nama + kota.
- **Legenda:** kotak card kiri bawah — 4 baris warna ketinggian berbahasa
  awam ("Jelajah tinggi (>25rb ft)" dst.), selalu tampil.
- **Hint bar:** batang ink di atas tengah peta, sekali tampil per sesi:
  "Ketuk pesawat di peta atau daftar untuk lihat detailnya."
- **Progress bar rute:** rel 12px berborder 2px, isi teal selebar persen
  perjalanan, teks "Sudah X% perjalanan · sisa ±Y km ke DEST".
- **Chip LIVE:** hijau saat data segar ("LIVE 10.21"), "MEMUAT…" saat
  mengambil data, "OFFLINE" saat gagal.

## Interaction & States

- Gerakan pesawat: interpolasi dead-reckoning tiap 1 detik dari posisi +
  kecepatan + arah terakhir (maks ekstrapolasi 60 detik); data segar tiap
  15 detik. Tidak ada WebSocket di sumber gratis mana pun.
- Filter kategori dengan jumlah langsung; keadaan aktif = latar yellow.
- Mode ikuti: peta mengikuti pesawat terpilih tiap tick interpolasi;
  tombol berubah teal "■ Berhenti Mengikuti".
- Keadaan kosong: petunjuk tengah peta "Tidak ada pesawat di area ini —
  geser peta atau perkecil zoom."
- Esc menutup panel detail (dan garis rute) lalu drawer. Klik backdrop
  menutup drawer. Klik item daftar = `flyTo` zoom ≥8 + buka detail.

## Aturan pakai

1. Jangan tambah radius, gradasi, atau shadow blur di mana pun.
2. Warna baru hanya lewat token `alt-*` atau peran status (live/on/warn).
3. Border selalu ink; ketebalan hanya 2/3px sesuai skala spacing.
4. Teks UI berbahasa awam Indonesia: "Naik ↑ / Turun ↓ / Datar",
   "Sudah X% perjalanan", statistik tanpa jargon sumber. Nama sumber data
   hanya di panel "Sumber Data" (Flightradar24, OpenSky Network, adsb.fi,
   adsb.lol, OurAirports) — tanpa tahun, tanpa nama agent internal.
5. Komponen baru mengikuti pola tombol fisik supaya satu keluarga dengan
   SEPOOR/SEGARA/KOMODITAS.
