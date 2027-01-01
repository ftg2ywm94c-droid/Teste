# Junta os quadros do mundo de fora (perna) e do mundo de dentro (corte) numa pasta só, no formato do compose.py.
# Nas duas transições (mergulho e volta), grava f_ = fora, f_..._b = dentro e m_ = peso do dentro (sem corte seco).
import os, sys, json, shutil
E, I, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def w_in(t):                                   # peso do mundo de dentro
    if t < 12.98: return 0.0
    if t < 13.6: return ease((t - 12.98) / 0.62)
    if t < 25.58: return 1.0
    if t < 26.2: return 1 - ease((t - 25.58) / 0.62)
    return 0.0
fs = sorted(set(int(f[2:6]) for d in (E, I) for f in os.listdir(d) if f.startswith('f_') and f.endswith('.png') and len(f) == 10))
n = 0
for f in fs:
    t = f / 30; w = w_in(t); e = os.path.join(E, 'f_%04d.png' % f); i = os.path.join(I, 'f_%04d.png' % f)
    def lab(src): return os.path.join(src, 'l_%04d.json' % f)
    if 0 < w < 1 and os.path.exists(e) and os.path.exists(i):
        shutil.copy(e, os.path.join(OUT, 'f_%04d.png' % f)); shutil.copy(i, os.path.join(OUT, 'f_%04d_b.png' % f))
        json.dump({'w': w}, open(os.path.join(OUT, 'm_%04d.json' % f), 'w'))
        src = I if w > 0.5 else E
    else:
        src = I if w >= 0.5 else E
        if not os.path.exists(os.path.join(src, 'f_%04d.png' % f)): src = E if src == I else I
        if not os.path.exists(os.path.join(src, 'f_%04d.png' % f)): continue
        shutil.copy(os.path.join(src, 'f_%04d.png' % f), os.path.join(OUT, 'f_%04d.png' % f))
    if os.path.exists(lab(src)): shutil.copy(lab(src), os.path.join(OUT, 'l_%04d.json' % f))
    n += 1
print('juntados', n)
