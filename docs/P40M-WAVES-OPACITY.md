# P40M — kalibrasi opacity waves MIRA

Tanggal: 4 Desember 2026  
Ruang lingkup: MIRA IDLE; APEX tetap ditahan.

## Jalur eksperimen

Capture `off=waves` tiga frame memberi petunjuk bahwa ribbons/sparks mungkin
menambah residu. A/B lokal `wvg=0,7` tiga frame menunjukkan perubahan kecil.
Konfirmasi enam frame `wvg=0,7` tidak mengurangi galat median secara konsisten.

Uji `wvg=0` enam frame memperbaiki fase dan galat penuh/figur, tetapi menaikkan MAE
10% figur paling terang sebesar 0,520. Kandidat tengah `wvg=0,35` mengalikan opacity
ribbons dan sparks dengan nilai yang sama, untuk menjaga sorotan sambil memperbaiki
fidelity adegan.

| triase/kandidat | MAE penuh | figur | sorotan 10% | catatan |
|---|---:|---:|---:|---|
| `off=arcs` (3 frame) | 5,7244 | 11,3116 | 30,2749 | tidak jelas; lintas sesi |
| `off=waves` (3 frame) | 4,8089 | 10,6460 | 30,4233 | petunjuk awal; lintas sesi |
| P26M `wvg=1,0` (3 frame, pasangan lokal) | 6,2073 | 12,0998 | 33,6096 | baseline triase |
| `wvg=0,7` (3 frame) | 6,0749 | 11,9775 | 33,4738 | perubahan kecil |
| `wvg=0,7` (6 frame) | 5,6228 | 11,4498 | 31,2602 | netral; sorotan sedikit naik |
| `wvg=0` (6 frame) | 5,2208 | 11,1633 | 31,3452 | penuh/figur membaik; sorotan +0,520 |

## Metode P40M

Acuan MIRA asli, baseline P26M lokal, dan kandidat `wvg=0,35` masing-masing enam
frame pada 1440×900 DPR1, `?auto=1&t=12`, tunggu 9000 ms, jeda 700 ms. Jam kedua
set klon `[12,12,12,12,12,12]`; tidak ada `PAGEERROR`. Aset idle/hair P25M
diverifikasi dengan hash yang tercatat di MANIFEST.

## Hasil enam frame

### Metrik fase

| set | Penuh-fase | Tengah-fase | Penuh-pasang | Tengah-pasang |
|---|---:|---:|---:|---:|
| P26M `wvg=1,0` | 7,156 | 14,648 | 7,998 | 15,358 |
| kandidat `wvg=0,35` | **6,695** | **14,351** | **7,708** | **15,151** |
| Δ | **−0,461** | **−0,297** | **−0,290** | **−0,207** |

### MAE luma median

| wilayah | P26M | `wvg=0,35` | Δ galat |
|---|---:|---:|---:|
| Layar penuh | 5,6345 | **5,3927** | **−0,2418** |
| Kotak figur | 11,4398 | **11,2284** | **−0,2114** |
| 10% figur paling terang | 30,8250 | 30,8750 | +0,0500 |

Phase/paired metrics dan median penuh/figur membaik; galat sorotan naik 0,05,
praktis tetap. Nilai `wvg=0,35` dipilih sebagai kalibrasi yang seimbang dibanding
meniadakan pass sepenuhnya.

## Putusan

Paket P41M membake kedua multiplier `0,35` pada `MiraStage.tsx`; tidak ada knob baru,
perubahan aset, atau dependensi. Data mentah enam frame dan hasil ukur tersimpan di
`work/cap-p33m-confirm/`.

Paket ditargetkan ke source P26M dengan SHA `755afc6ce1a32cac414822ab8932f88cdeeee1f51d1030239db0c4800ddc6253`.
Uji A/B visual berasal dari `src-current`; wave draw block, fungsi `tune`, setup wave,
`miraWaves.ts`, `waves.frag.glsl`, dan `wavespark.frag.glsl` cocok byte-per-byte dengan
P26M upstream. Skrip paket diterapkan dan dibangun pada clone lokal dengan source P26M
yang SHA-nya cocok.
