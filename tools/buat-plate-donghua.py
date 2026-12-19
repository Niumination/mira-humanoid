#!/usr/bin/env python3
"""Generator deterministik plate donghua (seed tetap 20261220).

Pipeline: cutout referensi (rembg bria-rmbg, disimpan manual di
/tmp/trace_cutout_front.png saat sesi trace) → XDoG terkalibrasi → skeletonize
→ kurva organik (max 40px foto per segmen) → plate LineWeave 1145x1374.

Gaya: front-facing half-body, outline putih width 4, kurva skeleton warna
classifier (putih/violet/emas), emas sparse dekat struktur, dust dalam figur.

Uji: python tools/buat-plate-donghua.py → tulis public/humanoid/donghua-idle-v1.webp
Validasi extractor: node tools/uji-plate-donghua.mjs (40 garis, ~2.100 dust).
"""
import hashlib
import sys

SEED = 20261220
CUTOUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/trace_cutout_front.png'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'public/humanoid/donghua-idle-v1.webp'

import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from skimage.morphology import skeletonize
from scipy import ndimage

cut = Image.open(CUTOUT).convert('RGBA')
a = np.asarray(cut)
solid = a[..., 3] > 140
R = a[..., :3].astype(np.float32)
lum = 0.3 * R[..., 0] + 0.59 * R[..., 1] + 0.11 * R[..., 2]
is_gold = (R[..., 0] > R[..., 2] * 1.18) & (R[..., 0] > 100)
ys0, xs0 = np.where(solid)
by0, by1, bx0, bx1 = ys0.min(), ys0.max(), xs0.min(), xs0.max()

facezone = np.zeros_like(solid)
fy0 = by0 + int((by1 - by0) * 0.06); fy1 = by0 + int((by1 - by0) * 0.32)
fx0 = bx0 + int((bx1 - bx0) * 0.25); fx1 = bx0 + int((bx1 - bx0) * 0.75)
facezone[fy0:fy1, fx0:fx1] = True
headzone = np.zeros_like(solid)
headzone[: by0 + int((by1 - by0) * 0.45)] = True

img_f = cv2.GaussianBlur(lum, (0, 0), 1.0)
g1 = cv2.GaussianBlur(img_f, (0, 0), 0.8)
g2 = cv2.GaussianBlur(img_f, (0, 0), 2.0)
adog = np.abs(g1 - g2)
eps_h = np.percentile(adog[solid & headzone], 85)
eps_t = np.percentile(adog[solid & ~headzone], 96)
lines = ((adog >= eps_h) & solid & headzone) | ((adog >= eps_t) & (lum < 120) & solid & ~headzone)
sk = skeletonize(lines)

PW, PH = 1145, 1374
INK_BG = (10, 8, 20); WHITE_L = (240, 238, 235)
VIOLET = (150, 90, 220); VIOLET_D = (110, 60, 180)
GOLD = (230, 190, 110); GOLD_D = (200, 150, 70)
fw, fh = bx1 - bx0, by1 - by0
scale = min((PW - 120) / fw, (PH - 120) / fh)
offx = (PW - fw * scale) / 2; offy = (PH - fh * scale) / 2

def mp(x, y):
    return (offx + (x - bx0) * scale, offy + (y - by0) * scale)

plate = Image.new('RGB', (PW, PH), INK_BG)
d = ImageDraw.Draw(plate)
rng = np.random.default_rng(SEED)

# outline putih kontur
subimg = Image.fromarray((solid[by0:by1+1, bx0:bx1+1] * 255).astype(np.uint8))
core = np.asarray(subimg.filter(ImageFilter.MinFilter(5))) > 128
edge = solid[by0:by1+1, bx0:bx1+1] & ~core
for y in range(0, fh + 1):
    row = edge[y]
    if row.sum() < 2: continue
    rx = np.where(row)[0]
    for seg in np.split(rx, np.where(np.diff(rx) > 3)[0] + 1):
        if len(seg) < 2: continue
        pts = [mp(bx0 + xx, by0 + y) for xx in seg]
        d.line([(int(p[0]), int(p[1])) for p in pts], fill=WHITE_L, width=4)

# kurva skeleton (potongan <= 40px foto)
lab, n = ndimage.label(sk, structure=np.ones((3, 3)))
sizes = ndimage.sum(sk, lab, range(1, n + 1))
for k in np.argsort(sizes)[::-1]:
    if sizes[k] < 12: break
    comp = (lab == k + 1)
    pys, pxs = np.where(comp)
    pts = list(zip(pys.tolist(), pxs.tolist()))
    cur = pts.pop(0); path = [cur]
    arr = np.array(pts)
    while len(arr) > 0:
        dist = ((arr - np.array(cur)) ** 2).sum(1)
        j = int(np.argmin(dist))
        if dist[j] > 4: break
        cur = tuple(arr[j]); path.append(cur)
        arr = np.delete(arr, j, axis=0)
    if len(path) < 6: continue
    sm = np.array(path, float)
    seglen = np.abs(np.diff(sm, axis=0)).sum()
    nchunk = max(1, int(np.ceil(seglen / 40)))
    cs = max(6, len(sm) // nchunk)
    for ci in range(nchunk):
        part = sm[ci * cs:(ci + 1) * cs + 1]
        if len(part) < 6: continue
        yv, xv = int(part[0, 0]), int(part[0, 1])
        r0 = R[yv, xv]
        if r0[0] > r0[2] * 1.18 and r0[0] > 100: col = GOLD_D
        elif lum[yv, xv] < 60: col = VIOLET_D
        elif lum[yv, xv] > 200: col = WHITE_L
        else: col = VIOLET
        d.line([(int(mp(xv2, yv2)[0]), int(mp(xv2, yv2)[1])) for yv2, xv2 in part], fill=col, width=2)

# emas sparse dekat struktur
skzone = np.asarray(Image.fromarray((sk * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(15))) > 100
gold_clean = np.asarray(Image.fromarray(((is_gold & solid) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))) > 100
gz = gold_clean & skzone
gp = np.where(gz)
gidx = rng.choice(len(gp[0]), size=min(1500, len(gp[0])), replace=False)
for i in gidx:
    y, x = gp[0][i], gp[1][i]
    xx, yy = mp(x, y)
    d.ellipse([xx - 1.7, yy - 1.7, xx + 1.7, yy + 1.7], fill=GOLD)

# dust dalam figur + ambient
in_pts = np.where(a[..., 3] > 60)
didx = rng.choice(len(in_pts[0]), size=min(2600, len(in_pts[0])), replace=False)
for i in didx:
    y, x = in_pts[0][i], in_pts[1][i]
    xx, yy = mp(x, y)
    col = tuple(rng.choice([VIOLET, WHITE_L, GOLD], p=[0.5, 0.35, 0.15]))
    rr = float(rng.uniform(0.6, 1.5))
    d.ellipse([xx - rr, yy - rr, xx + rr, yy + rr], fill=col)
for _ in range(500):
    x = float(rng.uniform(50, PW - 50)); y = float(rng.uniform(50, PH - 50))
    col = tuple(rng.choice([WHITE_L, VIOLET, GOLD], p=[0.45, 0.4, 0.15]))
    rr = float(rng.uniform(0.6, 1.4))
    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col)

plate.save(OUT, 'WEBP', quality=95)
b = open(OUT, 'rb').read()
print(f'plate {OUT}: {len(b)} bytes, sha {hashlib.sha256(b).hexdigest()[:16]}')
