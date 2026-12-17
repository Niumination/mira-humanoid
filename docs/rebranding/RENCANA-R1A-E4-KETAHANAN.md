# E4 Ketahanan (WebGL context-loss recovery) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** MIRA Humanoid memulihkan render otomatis (≤ 5 s, tanpa reload) setelah kehilangan konteks WebGL, dibuktikan harness otomatis → `verification/p15/e4-ketahanan.json` (R1a dari RENCANA-REBRAND-2026-12-17).

**Architecture:** Dua bagian. (1) Runtime: listener `webglcontextlost` (preventDefault) + `webglcontextrestored` yang me-reinit seluruh resource GL di `MiraStage.tsx` dengan me-restart siklus build/render yang sudah ada (bukan menulis ulang pipeline). (2) Harness `tools/uji-ketahanan.mjs`: Playwright, naikkan konteks lama, ukur waktu hingga frame baru muncul, jalankan juga D8-lite 120 s.

**Tech Stack:** TypeScript/React (Vite 8), Playwright Chromium (SwiftShader, sama seperti gate-d.js), Node test runner belum dipakai di repo untuk gate browser — harness berdiri sendiri seperti `gate-d.js`.

**Spec:** `docs/rebranding/RENCANA-REBRAND-2026-12-17.md` §R1a; ambang E4 `docs/P15-STATUS-SETARA-DI-DEPAN-2026-11-21.md` (120 s tanpa galat + pemulihan konteks).

## Global Constraints
- Ambang: pemulihan ≤ 5.000 ms dari `loseContext()` hingga `__MIRA_FRAMES` bertambah lagi; 120 s: `__MIRA_ERR` null, errs 0, konteks tidak hilang permanen.
- Jangan sentuh pipeline shader / urutan draw — pemulihan hanya restart resource GL.
- Angka atau tidak ada: bukti = JSON + waktu terukur, bukan klaim.
- Bundle utama ≤ 150 kB gzip tetap berlaku (perubahan runtime kecil, verifikasi dengan `npm run build`).
- Tidak boleh mengubah perilaku `?t=` pinning / determinisme tangkapan.

## Review Focus
- Konteks hilang saat `?t=` dipin (mode tangkapan): pemulihan tidak boleh mengubah waktu/lampiran frame yang dipin — harness uji keduanya (`?auto=1` dan `?auto=1&t=11.5`).
- Kehilangan konteks sebelum gambar utama selesai load (`img.onload` belum jalan): restart harus idempotent, tidak dobel-init.
- `webglcontextrestored` tidak terpicot di beberapa driver: harness pakai `WEBGL_lose_context.restoreContext()` dan juga verifikasi fallback reload-ringan TIDAK diperlukan (klaim E4 = pemulihan tanpa reload).
- Kompilasi shader ulang gagal diam (try/catch menelan ke `__MIRA_ERR`): harness harus menganggap `__MIRA_ERR` ≠ null sebagai kegagalan.

---

### Task 1: Listener kehilangan/pemulihan konteks di MiraStage

**Files:**
- Modify: `src/components/MiraStage.tsx` (blok effect utama, sekitar baris 960–1995: setelah `getContext('webgl2', …)` di ~281 dan cleanup di ~1990)

**Interfaces:**
- Consumes: struktur effect yang ada — `run()` membangun seluruh program/buffer/texture dari `img`+`hairImg`; `raf` loop dengan `dead` flag; `__MIRA_FRAMES`, `__MIRA_ERR` global debug.
- Produces: global `window.__MIRA_CTX_RECOVERED` (boolean, true setelah pemulihan sukses) dan `window.__MIRA_CTX_LOST_AT` (epoch ms) — dipakai harness Task 2.

- [ ] **Step 1: Tulis harness minimal yang gagal dulu** — buat `tools/uji-ketahanan.mjs` versi probe (lihat Task 2 untuk kerangka penuh; di task ini cukup: buka `?auto=1`, panggil `gl.getExtension('WEBGL_lose_context').loseContext()`, poll 8 s apakah `__MIRA_FRAMES` naik lagi). Jalankan: `node tools/uji-ketahanan.mjs --build http://127.0.0.1:8804 --probe`.
- [ ] **Step 2: Jalankan → FAIL** (frame tidak naik lagi, `__MIRA_CTX_RECOVERED` undefined).
- [ ] **Step 3: Implementasi.** Di effect utama `MiraStage.tsx`, setelah canvas di-setup: `canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); (window as any).__MIRA_CTX_LOST_AT = performance.now() })`. Pada `webglcontextrestored`: set `dead=true`, `cancelAnimationFrame(raf)`, lalu panggil ulang langkah build yang sama yang dipanggil `ready()` (ekstrak jadi fungsi lokal `startGL()` supaya init & re-init satu jalur). Sukses re-init ditandai `__MIRA_CTX_RECOVERED = true`. Pastikan init pertama dan re-init idempotent (listener terpasang sekali di scope luar `startGL()`).
- [ ] **Step 4: Jalankan probe → PASS** (`__MIRA_CTX_RECOVERED === true`, frame naik lagi).
- [ ] **Step 5: Commit** `git add src/components/MiraStage.tsx tools/uji-ketahanan.mjs && git commit -m "E4: pemulihan konteks WebGL — re-init resource GL pada webglcontextrestored, flag debug __MIRA_CTX_RECOVERED; harness probe"`

### Task 2: Harness penuh `tools/uji-ketahanan.mjs`

**Files:**
- Create: `tools/uji-ketahanan.mjs` (penuh; Task 1 hanya menulis versi probe)

**Interfaces:**
- Consumes: `__MIRA_FRAMES`, `__MIRA_ERR`, `__MIRA_CTX_RECOVERED`, `__MIRA_CTX_LOST_AT` dari Task 1; pola ARGS/launch dari `tools/gate-d.js`.
- Produces: `verification/p15/e4-ketahanan.json` `{ when, build, mode, stability: {sec, errs, frames0, frames, lost}, recovery: {lostAt, recoveredMs, ok, err}, ok }`; exit 0 bila semua lulus.

- [ ] **Step 1: Tulis harness penuh** — dua bagian mengikuti pola `gate-d.js` (PW dari `process.env.PW || '/tmp/pw/node_modules/playwright'`, ARGS SwiftShader sama): (a) stabilitas 120 s di `?auto=1`: errs 0, `__MIRA_ERR` null, frame bertambah, `isContextLost()===false`; (b) pemulihan: context-lost via `loseContext()` lalu segera `restoreContext()`, ukur `performance.now() - __MIRA_CTX_LOST_AT` saat `__MIRA_CTX_RECOVERED` true dan frame naik lagi; ulangi juga pada `?auto=1&t=11.5`. Ambang: recoveredMs ≤ 5000.
- [ ] **Step 2: Jalankan tanpa implementasi Task 1 di tree bersih** → semua butir pemulihan FAIL (mengonfirmasi harness mendeteksi ketiadaan pemulihan — bukti baseline).
- [ ] **Step 3: Jalankan dengan implementasi Task 1** → PASS semua: `stability.ok && recovery.ok` untuk kedua mode.
- [ ] **Step 4: Commit** artefak `verification/p15/e4-ketahanan.json` + harness.

### Task 3: Regresi gerbang + bukti final

**Files:**
- Modify: `verification/p15/e4-ketahanan.json` (ar Snake_case sesuai gaya lain), `docs/rebranding/RENCANA-REBRAND-2026-12-17.md` (tandai R1a selesai)

- [ ] **Step 1:** `npm run build` → hijau; catat nama bundel baru.
- [ ] **Step 2:** Jalankan `tools/gate-d.js --build http://127.0.0.1:8804` → D5–D9 tidak ada regresi (D8 khususnya tetap PASS).
- [ ] **Step 3:** Perbarui RENCANA-REBRAND: tandai R1a ✅ dengan angka (recoveredMs, durasi 120 s, bundel).
- [ ] **Step 4:** Commit + push.

## Review catatan eksekusi
- Eksekusi native (satu sesi, saya implementasi sendiri): task saling menyentuh file yang sama (MiraStage) dan harness dipakai lintas task — subagent per task mahal dan rawan salah konteks.
