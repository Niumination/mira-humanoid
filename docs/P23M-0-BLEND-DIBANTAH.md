# P23M-0 — Hipotesis `plus-lighter` DIBANTAH oleh uji langsung (2 Des)

## Hipotesis yang diuji

Catatan F-159 (sesi lalu): *"MIRA asli mengomposit Canvas panggung dengan
`mixBlendMode:"plus-lighter"` di atas lapisan kabut terpisah; klon tidak memakai blend
→ bias gelap −7,80."* Rencananya ini jadi paket kode P23M.

## Bukti struktur (statis, dari bundel)

| | MIRA asli `index-xg1U0Foi.js` | klon `index-DijfMHLM.js` |
|---|---|---|
| `mixBlendMode` | 1× | 0× |
| `plus-lighter` | 1× | 0× |
| lapisan medan/kabut | kanvas DOM tersendiri (`eN`, WebGL `alpha:false`) **di bawah** Canvas R3F | digambar ke FBO lalu di-blit ke kanvas yang sama |

Asli: `<Canvas style={{…, mixBlendMode: zF ? "plus-lighter" : undefined}}>` dengan
`zF = new URLSearchParams(location.search).get("blend") !== "0"`.

**Kunci:** situs asli menyediakan saklar `?blend=0` yang mematikan `plus-lighter` —
jadi kontribusi blend bisa diukur **langsung pada situs asli**, tanpa menebak.

## Uji penentu (1440×900 DPR1, fase terkunci `?t=12`, median 5 frame)

| pasangan | MAE penuh | bias penuh | MAE latar | bias latar | MAE figur | bias figur | MAE terang | bias terang |
|---|---|---|---|---|---|---|---|---|
| asli → klon live | 6,073 | −0,350 | 1,578 | +0,055 | 12,219 | −0,904 | 30,122 | **−7,990** |
| **asli → asli(`?blend=0`)** | **0,148** | −0,143 | 0,008 | −0,005 | 0,339 | −0,331 | 1,226 | **−1,211** |
| asli(`?blend=0`) → klon live | 6,071 | −0,208 | 1,574 | +0,060 | 12,217 | −0,573 | 29,995 | −6,885 |

*"terang" = 10 % piksel paling terang pada acuan — tempat `plus-lighter` paling berpengaruh.*

## Kesimpulan

- Mematikan `plus-lighter` **pada situs asli sendiri** hanya mengubah layar sebesar
  **MAE 0,148** (bias terang −1,21). Jarak klon ke asli adalah **6,07** (bias terang −7,99).
- Jadi blend menjelaskan **≤ 15 %** bias sorotan dan **≈ 2 %** MAE total. **Bukan akar galat.**
  Sebabnya: di area figur, lapisan kabut di bawahnya memang gelap, sehingga
  `src + dst` ≈ `src + dst·(1−α)`.
- **Paket kode P23M dibatalkan.** Mengubah `blendFunc` di `MiraStage.tsx`
  (`gl.ONE, gl.ONE_MINUS_SRC_ALPHA` → `gl.ONE, gl.ONE`) hanya akan mengejar 2 % galat
  sambil menyentuh jalur render — rasio risiko/imbalan buruk.
- Sisa galat MIRA tetap di **figur** (MAE figur 12,2 · MAE terang 30,1) → ditangani lewat
  **aset plate**, lihat `P25M-PLATE-MIRA-V3.md`.

## Biaya

Satu putaran tangkap (3×5 frame, ±3 menit). Hipotesis mati sebelum satu baris kode ditulis.
