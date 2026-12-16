# MIRA Rebrand — Phase 1 Inventory (read-only audit)

Tanggal: 2026-12-16 · Base: ca1ebee3 (P70M uGain×0.916 terverifikasi ter-apply & ter-push)
Metode: grep read-only di checkout bersih. Tidak ada file diubah.

## Verifikasi uGain (checklist item 1) — SELESAI
- Commit `ca1ebee3a6fdf03357ea28adfe400cc7f177fc8e` di origin/main: 1 file, 1 baris,
  `uGain` P.pic × 0.916. Working tree bersih (0 dirty). Build hijau (npm ci + npm run build).

## Inventaris identitas legacy "MIRA" (kandidat rebrand)

### User-visible (wajib ganti saat rebrand)
| Lokasi | Isi |
|---|---|
| index.html:6 | `<title>MIRA Humanoid</title>` |
| src/components/EntryScreen.tsx:28 | `MIRA HUMANOID` (layar entry) |
| src/components/Panel.tsx:62 | `MIRA DIAL · 82` (label panel) |
| package.json | name `mira-humanoid-rebuild` |

### Aset visual (butuh keputusan rights: keep/replace/redraw)
| Aset | Status |
|---|---|
| public/humanoid/mira-idle-v1.webp | dipakai (idle texture) |
| public/humanoid/mira-hair-v1.webp | dipakai (hair) |
| *.webp.bak-p19m | backup lokal P19M, tidak direferensi runtime |

### Internal (nama file/modul — rename opsional, berisiko low)
25 modul `mira*.ts` / komponen `Mira*.tsx` (~230 occurrence): MiraStage, miraAudio,
miraAura, miraDial, miraHair, miraHead, miraPicture, miraTimeline, miraWaves, miraWire,
miraLines, miraHand, miraMatter, miraSoundCues, miraArcsLive, MiraState (uiStyle), dst.
Runbook §7.3: jangan rename refleksif — hanya dengan rencana kompatibilitas.

### Tidak ditemukan
- Tidak ada "mira" di manifest/PWA, robots/sitemap, OG image, env, atau copy lain.

## Gate yang masih menunggu pemilik (runbook Phase 0)
- Brand brief (nama baru, positioning, arah visual) — belum ada.
- Keputusan rights humanoid likeness/aset webp.
- Penunjukan owner per peran (§3).
