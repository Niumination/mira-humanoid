# RENCANA REBRAND MIRA-HUMANOID — Fase R1–R4

Ditulis: 2026-12-17 · Basis: eef77b05 (Phase 1 inventory) · Keputusan pemilik: trio **E4+E5+E1**, lisensi **Proprietary**.

## Intent & why
Cut-over rebrand MIRA→MIRAI sesuai `docs/P4-KESIAPAN-REBRANDING.md` §5. Penghalang yang tersisa:
syarat 3/5 kemampuan E1–E5 (baru 1/5 — hanya E3) dan keputusan lisensi §4. Keduanya ditutup di
rencana ini; aset sudah lulus Gerbang E (provenance: salinan_verbatim = 0).

## Goals
- Gerbang E lulus penuh: 3/5 kemampuan E terbukti dengan artefak terukur, terulang.
- Lisensi final tertulis di dua repo (mira-humanoid + apex-humanoid-rebuild).
- Cut-over selesai: produksi Vercel menyajikan bundel pasca-rebrand, terverifikasi sha.

## Non-goals
- Mengganti nama file aset `mira-*` (melindungi jejak sidik P13) — label tampilan saja.
- Rename 25 modul internal `mira*` (~230 occurrence) — runbook §7.3 melarang rename refleksif.
- Menambah fitur di luar kemampuan E yang dipilih.

## Anti-goals
- Klaim "setara/di depan" tanpa bukti gerbang pada commit terbaru.
- Deploy sebelum gerbang 8/8 lokal hijau.

## Pemilihan jalur (approaches)
- **Dipilih: E4+E5+E1** (keputusan pemilik 17 Des). Termurah secara hukum-orkestrasi dan E1/E5
  adalah fitur yang live asli tidak punya → pembeda "di depan" paling jelas.
- Alternatif E4+E5+E2 (performa 1,5×) ditolak: pengukuran bergantung lingkungan, catatan lama
  hanya ~1,11×, risiko tertunda paling tinggi.
- Alternatif menutup keempat E ditolak: E2 tidak menambah kualitas klaim bila 3/5 sudah tercapai.

## Fase

### R1a — E4 Ketahanan ✅ SELESAI 17 Des (commit e41363f + 0e8a85d)
- Angka final: stabilitas 120 s PASS (0 pageerror, `__MIRA_ERR` null, frame 9→169, konteks hidup);
  pemulihan konteks **1,43 s** (auto=1) dan **1,22 s** (?t=11.5) — ambang ≤5 s; tanpa reload.
- Gate-d rerun **7/7 PASS** tanpa regresi (D5 MAE 0,30/0,24 · D6 rasio 1,52 · D7 2,68 fps ·
  D8 PASS · D9 0,36/1,00). Bundel `index-D4nujNI0.js` 131,22 kB gzip.
- Bukti: `verification/p15/e4-ketahanan.json`, `verification/mira/gate-d-rerun.json`.
- Catatan eksekusi: Playwright `page.screenshot` tidak stabil di SwiftShader+GL beranimasi
  (menunggu kestabilan yang tak tercapai) — gate-d dijalankan via CDP `Page.captureScreenshot`
  langsung (stabil, 3/3); numpy gate-d dipanggil via python3.12.
- Harness `tools/uji-ketahanan.mjs` (Playwright): sesi 120 s tanpa pageerror; lalu
  `Page.captureSnapshot`-style trigger → destroy WebGL context (simulate context-lost) →
  assert aplikasi memulihkan render ≤ 5 s tanpa reload.
- Keluar: `verification/p15/e4-ketahanan.json` (durasi, 0 galat, waktu pemulihan, hash bundel).
- Live asli tidak memulihkan konteks → ini keunggulan terukur, tulis di bukti.

### R1b — E5 Offline/PWA
- Service worker sendiri (jangan salin `sw.js` kandidat): cache shell + aset fingerprint,
  strategi cache-first untuk `/assets/*`, network-first untuk navigasi, versi cache unik
  `mirai-shell-v1`, skipWaiting + clientsClaim, cleanup cache lama.
- Bukti: Playwright context offline setelah kunjungan pertama → muat penuh 200 tanpa jaringan;
  `verification/p15/e5-offline.json`.
- Perhatian: uji offline juga harus lulus di deployment preview, bukan hanya lokal.

### R1c — E1 Avatar kustom
- Loader manifest JSON (nama, plate/texture paths, skala) + input file pengguna
  (`?avatar=<url>` atau drop-in UI panel DIAL) → build figur dari manifest tanpa ubah kode.
- Kontrak: manifest schema didokumentasikan; fallback aman ke aset default bila manifest rusak.
- Bukti: `verification/p15/e1-avatar-kustom.json` + capture sebelum/sesudah.
- Jangan sentuh pipeline shader inti; loader berdiri di atas jalur aset yang ada.

### R2 — Protokol benchmark P15 final
- Sesuai `docs/P15-PROTOKOL-BENCHMARK.md`: 3 cold-run × viewport × anchor tervalidasi
  (scene-ready guard), median + rentang, simpan PNG + hash + console/network log.
- Keluar: laporan P15 "setara/di depan" dinyatakan hanya dari bukti lulus.

### R3 — Lisensi Proprietary final (satu keputusan, dua repo)
- `LICENSE` kedua repo: proprietary rilis (hapus frasa "TAHAP VERIFIKASI").
- `NOTICE`: karya turunan dari pengamatan, aset P13 milik sendiri, tanpa klaim atas merek pihak lain.
- `docs/LISENSI-BRANDING.md` diperbarui: keputusan §4 = Proprietary, tanggal, tautan gerbang.

### R4 — Cut-over (urutan §5 P4)
1. Ganti `<title>` (index.html) + `EntryScreen.tsx` + `Panel.tsx` label + `package.json.name`
   → `mirai-humanoid`. Nama file aset & modul internal: tetap.
2. Perbarui janji a11y A2 di `kontrak.json` (judul baru) → jalankan ulang gerbang → 8/8.
3. Commit + push → deploy produksi → verifikasi: sha bundel produksi == build lokal HEAD,
   grep kontrak-marker merek baru di bundle, 200 di `mira-humanoid-niu.vercel.app`.
4. Baru sesudah langkah 3: dokumen & UI menyebut MIRAI; `docs/rebranding/PHASE*-…` ditutup.
- Sinkronkan `apex-humanoid-rebuild` (judul NIU) di gelombang yang sama agar NOTICE konsisten.

## Ukuran
Proyek menengah: R1a–R1c ≈ 3 sesi kerja beruji, R2 satu sesi pengukuran, R3 satu commit
per repo, R4 satu sesi cut-over dengan gerbang. Masing-masing fase punya gerbang sendiri dan
tidak boleh digabung dalam satu commit.

## Yang tersisa untuk pemilik
- ~~Nama final merek~~ — **terjawab 17 Des: "MIRAI"** (ejaan final, tanpa tagline baru).
- ~~Domain~~ — **terjawab 17 Des: pertahankan** `mira-humanoid-niu.vercel.app` (domain bukan merek; tidak ada migrasi alias).
