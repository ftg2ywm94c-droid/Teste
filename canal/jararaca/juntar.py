# Jararaca: junta os quadros dos cinco mundos numa pasta só, no formato do compose.py (f_ = mundo que sai, f_..._b = mundo que entra,
# m_ = peso do que entra). Toda passagem entre mundos é um dissolve com easing, nunca corte seco.
# Uso: python3 juntar.py RAIZ SAIDA   (RAIZ tem as pastas ext, cor, vas, gen, hos)
import os, sys, json, shutil
SEG = [('ext', 0.00, 3.70), ('cor', 3.20, 12.75), ('vas', 12.35, 15.35), ('cor', 14.95, 17.95), ('gen', 17.55, 20.85),
       ('ext', 20.55, 29.55), ('hos', 29.25, 31.85), ('vas', 31.45, 33.65), ('ext', 33.25, 34.31)]
NF = int(round(34.3 * 30))
def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def frames_needed():
    need = {}
    for w, a, b in SEG:
        need.setdefault(w, set()).update(range(max(0, int(a * 30) - 1), min(NF, int(b * 30) + 2)))
    return need
if __name__ == '__main__':
    ROOT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
    miss = []
    for f in range(NF):
        t = f / 30; act = [s for s in SEG if s[1] <= t < s[2]]
        if not act: act = [SEG[-1]]
        src = lambda w: os.path.join(ROOT, w, 'f_%04d.png' % f)
        if len(act) >= 2:
            a, b = act[0], act[1]; wb = ease((t - b[1]) / (a[2] - b[1]))
            if not (os.path.exists(src(a[0])) and os.path.exists(src(b[0]))): miss.append(f); continue
            shutil.copy(src(a[0]), os.path.join(OUT, 'f_%04d.png' % f)); shutil.copy(src(b[0]), os.path.join(OUT, 'f_%04d_b.png' % f))
            json.dump({'w': wb}, open(os.path.join(OUT, 'm_%04d.json' % f), 'w')); dom = b[0] if wb > 0.5 else a[0]
            lab = [l for l in json.load(open(os.path.join(ROOT, dom, 'l_%04d.json' % f)))] if os.path.exists(os.path.join(ROOT, dom, 'l_%04d.json' % f)) else []
        else:
            w = act[0][0]
            if not os.path.exists(src(w)): miss.append(f); continue
            shutil.copy(src(w), os.path.join(OUT, 'f_%04d.png' % f))
            lp = os.path.join(ROOT, w, 'l_%04d.json' % f); lab = json.load(open(lp)) if os.path.exists(lp) else []
        json.dump(lab, open(os.path.join(OUT, 'l_%04d.json' % f), 'w'))
    print('quadros', NF, 'faltando', len(miss), miss[:20])
