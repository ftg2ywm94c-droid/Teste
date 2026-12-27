"""Prova da normalização: mede o disco do rosto (região clara dentro da silhueta) de cada cabeça normalizada e
desenha todas com as mesmas guias (caixa do rosto da referência + pivô do pescoço). Saída: out/prova-cabecas.jpg"""
import json, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
d = sys.argv[1] if len(sys.argv) > 1 else 'cabecas_n'
M = json.load(open(f'public/recorte/{d}/medidas.json'))
def rosto(im):
    """o crânio é um disco: ajusta um círculo (mínimos quadrados) à borda da metade de baixo da silhueta,
    onde não há cabelo. O cabelo muda de desenho entre as expressões; o disco da cabeça não pode mudar."""
    al = np.asarray(im)[..., 3] > 128
    borda = al & ~ndi.binary_erosion(al)
    ys, xs = np.nonzero(borda)
    k = ys > M['ycut']; X, Y = xs[k].astype(float), ys[k].astype(float)
    A = np.c_[2 * X, 2 * Y, np.ones_like(X)]; c = np.linalg.lstsq(A, X**2 + Y**2, rcond=None)[0]
    r = np.sqrt(c[2] + c[0]**2 + c[1]**2)
    return dict(cx=c[0], cy=c[1], larg=2 * r, alt=2 * r, x0=c[0] - r, x1=c[0] + r, y0=c[1] - r, y1=c[1] + r)
R = {n: rosto(Image.open(f'public/recorte/{d}/{n}.png')) for n in M['cabecas']}
ref = R[M['ref']]
print('disco da cabeça: nome  diâmetro  centro_x centro_y  Δdiâm%  Δcentro_px')
for n, r in R.items():
    print(f"{n:11s} {r['larg']:6.1f} {r['cx']:8.1f} {r['cy']:8.1f} {100*(r['larg']/ref['larg']-1):+6.2f} {np.hypot(r['cx']-ref['cx'], r['cy']-ref['cy']):6.2f}")
json.dump({n: {k: float(v) for k, v in r.items()} for n, r in R.items()}, open(f'public/recorte/{d}/rosto.json', 'w'), indent=1)
T = M['tela']; px, py = M['piv']; cols = []
for n in M['cabecas']:
    im = Image.open(f'public/recorte/{d}/{n}.png'); c = Image.new('RGBA', (T, T + 40), (60, 100, 80, 255)); c.alpha_composite(im)
    g = ImageDraw.Draw(c)
    g.ellipse([ref['x0'], ref['y0'], ref['x1'], ref['y1']], outline=(255, 40, 40), width=2)
    g.line([ref['cx'] - 12, ref['cy'], ref['cx'] + 12, ref['cy']], fill=(255, 40, 40), width=2); g.line([ref['cx'], ref['cy'] - 12, ref['cx'], ref['cy'] + 12], fill=(255, 40, 40), width=2)
    g.line([px - 20, py, px + 20, py], fill=(40, 200, 255), width=3); g.line([px, py - 20, px, py + 20], fill=(40, 200, 255), width=3)
    g.text((8, T + 12), n, fill=(255, 255, 255))
    cols.append(c.convert('RGB'))
W = Image.new('RGB', (T * 4, (T + 40) * 2))
for i, c in enumerate(cols): W.paste(c, ((i % 4) * T, (i // 4) * (T + 40)))
W.save('out/prova-cabecas.jpg', quality=92)
