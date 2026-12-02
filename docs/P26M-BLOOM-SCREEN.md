# P26M — komposit Bloom MIRA: ADD → SCREEN

## Sinkronisasi upstream

Live klon APEX sudah memuat backdrop P24 (`e9b9b2ae777a31082aa977265e6ed35734c13f69ad09e2e1b2705719126280a9`), bundel `index-CZmeACB8.js`.

Live klon MIRA sudah memuat plate P25M:

| aset | SHA-256 live |
|---|---|
| `mira-idle-v1.webp` | `85544a50cc6c6613d7b00b5481f0cb2438aea7d20c0f4a688b45d07c6cb84dbf` |
| `mira-hair-v1.webp` | `f8d13a467cd3cea71e81852504c056b23e4d47a7a6969d4aa471af6cb32ae7c6` |

Bundel MIRA tetap `index-DijfMHLM.js`, sesuai paket aset saja P25M.

## Temuan kode

Pemeriksaan bundel asli MIRA menemukan bahwa `BloomEffect` default-nya memakai `BlendFunction.SCREEN`. Implementasi SCREEN yang dibundel menghitung:

```glsl
dst.rgb + src.rgb - min(dst.rgb * src.rgb, 1.0)
```

Shader komposit klon memakai `dst.rgb + src.rgb` (ADD). Ini berbeda dari dugaan P23M tentang `mixBlendMode` CSS: uji `?blend=0` sebelumnya sudah membuktikan bahwa komposit CSS hanya menjelaskan MAE 0,148. P26M memperbaiki blend **di dalam BloomEffect**, bukan blend CSS antarkanvas.

Klon juga memakai `bb=0.9` sebagai pengali intensitas di atas profil waktu. Pada t=12, profil late-phase `bgK` bernilai sekitar 0,7; sapuan A/B menunjukkan `bb=1.5` lebih dekat dengan intensitas BloomEffect asli.

## A/B P25 vs P26M

Acuan situs asli MIRA dan build lokal: 1440×900 DPR1, `?auto=1&t=12`, median 6 frame, tunggu 9000 ms, jeda 700 ms. Build lokal menggunakan dua plate P25 live yang SHA-nya sudah diverifikasi.

| metrik | basis P25 | **P26M** | Δ |
|---|---:|---:|---:|
| MAE layar penuh | 5,6043 | **5,4478** | −2,8 % |
| MAE kotak figur | 11,1825 | **11,0025** | −1,6 % |
| MAE 10% piksel figur paling terang | 29,3465 | **28,8197** | −1,8 % |
| fase penuh | 7,070 | **6,908** | −2,3 % |
| fase tengah | 14,378 | **14,264** | −0,8 % |

Lantai variasi internal acuan masih lebar (penuh 0,67–7,14; tengah 1,19–12,82), jadi peningkatan ini kecil, bukan lompatan paritas. Sapuan awal `bb=2.4` dan koreksi output warna juga ditolak; `bb=1.5` terpilih karena memberi perbaikan kecil yang konsisten pada metrik median dan fase.

Pemeriksaan tambahan pada t=11 dan t=13 (3 frame per sisi) menghasilkan MAE penuh 5,42 dan 5,52 untuk konfigurasi kandidat; tidak terlihat lonjakan besar. Pemeriksaan ini hanya pagar regresi awal, bukan gerbang enam frame.

## Perubahan paket

- `src/lib/shaders/comp.frag.glsl`: gunakan rumus SCREEN dari BloomEffect asli.
- `src/components/MiraStage.tsx`: ubah default `bb` dari 0,9 menjadi 1,5.
- Tidak mengubah aset P25, jumlah dependensi, atau menambah knob.
- `pagar-flag.py` tetap mendeteksi 118 knob; kunci audit diperbarui dan lolos `--periksa`.
- `terapkan.sh` memeriksa SHA dasar P25, idempoten, membuat cadangan `.bak-p26m`, dan mendukung `--batal`.

Tidak ada commit, push, deploy, promote, rollback, atau perubahan alias oleh agen. Paket P26M menunggu penerapan manual.
