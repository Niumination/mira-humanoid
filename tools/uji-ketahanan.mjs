// uji-ketahanan.mjs — E4 Ketahanan: stabilitas 120 s + pemulihan konteks WebGL.
// Pakai: node tools/uji-ketahanan.mjs [--build URL] [--probe]
//   --probe : hanya bagian pemulihan, timeout pendek (untuk RED test)
//   default : stabilitas 120 s + pemulihan pada ?auto=1 dan ?auto=1&t=11.5
import fs from 'node:fs'
import { createRequire } from 'node:module'
const require = createRequire(import.meta.url)
const { chromium } = require(process.env.PW || '/tmp/pw/node_modules/playwright')

const ARG = process.argv.slice(2)
const getArg = (n, d) => { const i = ARG.indexOf(n); return i >= 0 ? ARG[i + 1] : d }
const PROBE = ARG.includes('--probe')
const BUILD = getArg('--build', 'http://127.0.0.1:8804/')
const OUT = 'verification/p15/e4-ketahanan.json'
const RECOVER_LIMIT_MS = 5000

const ARGS = [
  '--no-sandbox',
  '--disable-dev-shm-usage',
  '--enable-unsafe-swiftshader',
  '--use-gl=angle',
  '--use-angle=swiftshader',
  '--autoplay-policy=no-user-gesture-required',
]

async function open(base, query) {
  const b = await chromium.launch({ args: ARGS })
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } })
  const errs = []
  p.on('pageerror', (e) => errs.push(String(e).slice(0, 140)))
  await p.goto(`${base}?${query}`, { waitUntil: 'load', timeout: 120000 })
  await p.waitForSelector('[data-testid="mira-stage"]', { state: 'attached', timeout: 30000 })
  await p.waitForFunction(() => (window.__MIRA_FRAMES || 0) > 5, null, { timeout: 30000 })
  return { b, p, errs }
}

/** (a) stabilitas N detik: tanpa error, konteks hidup, frame bertambah */
async function stability(seconds = 120) {
  const { b, p, errs } = await open(BUILD, 'auto=1')
  await p.waitForTimeout(2500)
  const t0 = Date.now()
  const f0 = await p.evaluate(() => window.__MIRA_FRAMES || 0)
  await p.waitForTimeout(seconds * 1000)
  const s = await p.evaluate(() => {
    const c = document.querySelector('[data-testid="mira-stage"]')
    const gl = c && (c.getContext('webgl2') || c.getContext('webgl'))
    return {
      frames: window.__MIRA_FRAMES || 0,
      err: window.__MIRA_ERR || null,
      lost: gl ? !!gl.isContextLost() : null,
    }
  })
  await b.close()
  const ok = errs.length === 0 && !s.err && !s.lost && s.frames > f0
  return { sec: (Date.now() - t0) / 1000, errs, frames0: f0, frames: s.frames, err: s.err, lost: s.lost, ok }
}

/** (b) pemulihan: loseContext → restoreContext, ukur ms hingga frame naik lagi (tanpa reload) */
async function recovery(query) {
  const { b, p, errs } = await open(BUILD, query)
  const r = await p.evaluate(async () => {
    const c = document.querySelector('[data-testid="mira-stage"]')
    const gl = c.getContext('webgl2')
    const ext = gl && gl.getExtension('WEBGL_lose_context')
    if (!ext) return { fatal: 'WEBGL_lose_context tidak tersedia' }
    const frames0 = window.__MIRA_FRAMES || 0
    ext.loseContext()
    // beri waktu event webglcontextlost terpicot (async) sebelum meminta restore,
    // supaya __MIRA_CTX_LOST_AT dari listener tidak tertimpa dan urutan lost→restored bersih
    await new Promise((res) => setTimeout(res, 400))
    ext.restoreContext()
    const t0 = performance.now()
    while (performance.now() - t0 < 8000) {
      await new Promise((res) => requestAnimationFrame(res))
      const flag = window.__MIRA_CTX_RECOVERED === true
      const framesUp = (window.__MIRA_FRAMES || 0) > frames0
      if (flag && framesUp) {
        return { recoveredMs: performance.now() - window.__MIRA_CTX_LOST_AT, frames0, frames: window.__MIRA_FRAMES, err: window.__MIRA_ERR }
      }
    }
    return { recoveredMs: null, flag: window.__MIRA_CTX_RECOVERED === true, frames0, frames: window.__MIRA_FRAMES || 0, err: window.__MIRA_ERR }
  })
  await b.close()
  const ok = !r.fatal && r.recoveredMs !== null && r.recoveredMs <= RECOVER_LIMIT_MS && !r.err
  return { query, ...r, errs, ok }
}

;(async () => {
  if (PROBE) {
    const r = await recovery('auto=1')
    console.log(JSON.stringify(r, null, 2))
    process.exit(r.ok ? 0 : 1)
  }
  const stabilityRes = await stability(120)
  console.log('stability', JSON.stringify(stabilityRes))
  const rec1 = await recovery('auto=1')
  const rec2 = await recovery('auto=1&t=11.5')
  console.log('recovery auto=1    ', JSON.stringify(rec1))
  console.log('recovery ?t=11.5   ', JSON.stringify(rec2))
  const res = {
    when: new Date().toISOString(),
    build: BUILD,
    recover_limit_ms: RECOVER_LIMIT_MS,
    stability: stabilityRes,
    recovery_auto: rec1,
    recovery_t115: rec2,
    ok: stabilityRes.ok && rec1.ok && rec2.ok,
  }
  fs.mkdirSync('verification/p15', { recursive: true })
  fs.writeFileSync(OUT, JSON.stringify(res, null, 2))
  console.log(`\nE4 ketahanan: ${res.ok ? 'PASS' : 'FAIL'} → ${OUT}`)
  process.exit(res.ok ? 0 : 1)
})().catch((e) => { console.error('ERROR', e); process.exit(2) })
