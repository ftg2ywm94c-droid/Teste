# Cola os retângulos novos (sem calendário) sobre os quadros originais, com borda suave de 24 px.
import sys, os, json, glob
import numpy as np
from PIL import Image
SRC, R, DST = sys.argv[1:4]; F = 24
os.makedirs(DST, exist_ok=True)
for p in glob.glob(os.path.join(SRC, '*')):
    q = os.path.join(DST, os.path.basename(p))
    if not os.path.lexists(q): os.symlink(p, q)
n = 0
for rp in sorted(glob.glob(os.path.join(R, 'r_*.png'))):
    f = rp[-8:-4]; x0, y0, x1, y1 = json.load(open(rp[:-4] + '.json'))
    base = np.asarray(Image.open(os.path.join(SRC, 'f_%s.png' % f)).convert('RGB')).astype(np.float32)
    reg = np.asarray(Image.open(rp).convert('RGB')).astype(np.float32)
    h, w = reg.shape[:2]
    if (w, h) != (x1 - x0, y1 - y0):            # arredondamento do Blender: acha o encaixe que casa com a borda do original
        best = None
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                X, Y = x0 + dx, y0 + dy
                if X < 0 or Y < 0 or X + w > base.shape[1] or Y + h > base.shape[0]: continue
                d = base[Y:Y + h, X:X + w] - reg; ring = np.ones((h, w), bool); ring[10:-10, 10:-10] = False
                e = float(np.abs(d[ring]).mean())
                if best is None or e < best[0]: best = (e, X, Y)
        x0, y0 = best[1], best[2]; x1, y1 = x0 + w, y0 + h
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dl = xx + 1 if x0 > 0 else 1e9; dr = w - xx if x1 < base.shape[1] else 1e9
    dt = yy + 1 if y0 > 0 else 1e9; db = h - yy if y1 < base.shape[0] else 1e9
    m = np.clip(np.minimum(np.minimum(dl, dr), np.minimum(dt, db)) / F, 0, 1)[..., None]
    base[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1 - m) + reg * m
    q = os.path.join(DST, 'f_%s.png' % f)
    if os.path.lexists(q): os.remove(q)
    Image.fromarray(base.round().clip(0, 255).astype(np.uint8)).save(q); n += 1
print('colados', n)
