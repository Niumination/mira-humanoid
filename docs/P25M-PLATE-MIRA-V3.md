# P25M — Plate MIRA v3 (alokasi knot adaptif), aset saja (2 Des)

Basis: MIRA klon `mira-humanoid-niu.vercel.app`, bundel `index-DijfMHLM.js` (tidak disentuh),
plate tayang P19M. Acuan absolut: `mira-humanoid.vercel.app`.

## Kenapa plate, bukan kode

`P23M-0-BLEND-DIBANTAH.md`: hipotesis `plus-lighter` mati oleh uji `?blend=0` pada situs asli
(hanya MAE 0,148 dari jarak 6,07). Sisa galat MIRA ada di **figur** → jalur aset.

Sebab teknis sama dengan P24 APEX: generator p14/p18 memakai kisi knot **tetap** `ku×kv` pada
koordinat ternormalisasi, sehingga kepadatan knot per piksel berbanding terbalik dengan lebar
baris. `p24-plate.py` membagi ulang knot `n(y) ∝ lebar(y) × energi_gradien(y)^0,5`
pada **anggaran parameter yang sama**.

## Sapuan (semua pada pagar ≤ 90 % piksel)

### `mira-idle-v1.webp` (mode alpha, 1145×1374 = 1.573.230 px)

| varian | param | mae_sil | r_grad | IoU |
|---|---|---|---|---|
| **P19M (tayang)** | 89,9 % | 6,9498 | 0,7854 | 0,9968 |
| energi 0,0 | 90,00 % | 6,1902 | 0,8408 | 0,9971 |
| **energi 0,5 ← dipilih** | **89,67 %** | **6,1527** | **0,8426** | 0,9968 |
| energi 1,0 | 89,67 % | 6,1347 | 0,8393 | 0,9969 |
| iter 4 | 89,67 % | 6,1629 | 0,8343 | 0,9969 |
| iter 8 | 89,67 % | 6,1636 | 0,8305 | 0,9969 |
| alfa 0,70 | 89,67 % | 6,2183 | 0,8349 | 0,9968 |
| alfa 0,85 | 89,67 % | 6,1649 | 0,8346 | 0,9968 |
| kmin 24 | 89,67 % | 6,1522 | 0,8425 | 0,9968 |

### `mira-hair-v1.webp` (mode luma, 1385×1422 = 1.969.470 px)

| varian | param | mae_sil | r_grad | IoU |
|---|---|---|---|---|
| **P19M (tayang)** | 89,9 % | 5,2804 | 0,9608 | 0,9785 |
| energi 0,0 | 89,80 % | 3,6057 | 0,9708 | 0,9818 |
| **energi 0,5 ← dipilih** | **89,55 %** | **3,5463** | 0,9695 | **0,9859** |

Resep terpilih identik untuk keduanya: `--alfa 1.0 --energi 0.5 --iter 2 --ge 96 --span 600`
(idle `--mode alpha`, hair `--mode luma`) — sama dengan P24 APEX. Regenerasi deterministik.

## Uji layar A/B lokal (1440×900 DPR1, fase terkunci `?t=12`, median 5 frame)

Kode identik di kedua sisi; **hanya dua berkas plate yang berbeda**.

| set | MAE penuh | MAE latar | MAE figur | MAE terang | bias terang |
|---|---|---|---|---|---|
| klon LIVE (P19M) | 6,073 | 1,578 | 12,219 | 30,122 | −7,990 |
| lokal basis (P19M) | 6,098 | 1,562 | 12,299 | 30,492 | −8,377 |
| **lokal P25M** | **5,953** | 1,564 | **11,951** | **29,539** | **−6,923** |

- Δ basis→P25M: penuh **−0,146**, figur **−0,347**, terang **−0,953**, |bias terang| **−17 %**.
- Offset metrologi lokal-vs-live hanya **0,025** (6,098 vs 6,073) → A/B lokal sahih.
- Latar tidak bergerak (1,562 → 1,564) — sesuai harapan, paket tidak menyentuh medan.

## Sisa galat MIRA sesudah P25M — target berikutnya

Peta blok 180×180 dan profil pita (kolom figur 382–1058) menunjukkan **dua** sisa berbeda:

1. **Defisit hijau pada sorotan** — pada 10 % piksel paling terang: `dR −3,91 · dG −8,91 · dB +3,85`.
   Bukan masalah kecerahan saja: rona klon bergeser ke ungu/magenta. Kandidat penyebab:
   kurva keluaran/`uGamma`, `uMtl`/`uSrf` pada program `comp`, atau primaries ruang warna.
2. **Tanda bias berganti per pita baris** (+4,55 di y360–450 vs −3,81 di y540–630, −3,34 di
   y630–720) — pola khas **geser/skala vertikal**, bukan galat nada. Kandidat: `breathSy`,
   `uPxPerPic`, atau penempatan kuad gambar.

Keduanya kode, bukan aset → paket terpisah sesudah P25M tayang.

## Batas yang diakui

P25M memperbaiki **2–3 %** galat layar MIRA. Dominan sisa (MAE figur ±12) ada pada dua butir di
atas. Paket ini diajukan karena nol risiko (aset, bisa dibatalkan) dan ikut menurunkan bias
sorotan 17 %, bukan karena menutup jarak.
