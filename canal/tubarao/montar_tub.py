# Junta EXT e CORTE com dissolves de 0,4 s, levanta só as sombras, desenha a legenda (1-2 palavras) e grava JPGs.
# Uso: python3 montar_tub.py <RENDER_DIR com EXT/ e CUT/> <OUT> <W> <H>
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from overlay import cap_at, draw_text
SRC, OUT, W, H = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
N = 990                                   # 33,0 s a 30 fps, quadro f = tempo f/30
D1 = (321, 332)                           # fora -> corte (10,7 a 11,1 s)
D2 = (801, 812)                           # corte -> fora (26,7 a 27,1 s)
def lut(g): return [min(255, round(x + (255 * (x / 255) ** g - x) * max(0.0, min(1.0, (128 - x) / 64)))) for x in range(256)] * 3
LUTS = {}
def lut_t(t):                             # cenas 6-7 (nuvem de sangue): levanta mais as sombras, com rampa suave
    k = min(1.0, max(0.0, (t - 18.3) / 0.8)) * min(1.0, max(0.0, (27.1 - t) / 0.8))
    b = min(1.0, max(0.0, (t - 25.2) / 0.4)) * min(1.0, max(0.0, (26.4 - t) / 0.4))     # nuvem mais densa antes da luz de preenchimento
    b2 = min(1.0, max(0.0, (t - 8.9) / 0.4)) * min(1.0, max(0.0, (10.1 - t) / 0.4))      # macro do dente: pelos escuros contra a gengiva
    g = round(0.88 - 0.20 * k - 0.08 * b - 0.06 * b2, 2)
    if g not in LUTS: LUTS[g] = lut(g)
    return LUTS[g]
def sm(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def load(w, f): return Image.open(os.path.join(SRC, w, 'f%04d.png' % f)).convert('RGB')
def cap_y(t):                             # faixa inferior segura; desce um pouco onde o herói ocupa o terço de baixo
    return 1500 if 10.7 <= t < 27.1 else 1460
os.makedirs(OUT, exist_ok=True); miss = []
for f in range(N):
    try:
        if f < D1[0] or f > D2[1]: im = load('EXT', f)
        elif D1[1] < f < D2[0]: im = load('CUT', f)
        elif f <= D1[1]: im = Image.blend(load('EXT', f), load('CUT', f), sm((f - D1[0]) / (D1[1] - D1[0])))
        else: im = Image.blend(load('CUT', f), load('EXT', f), sm((f - D2[0]) / (D2[1] - D2[0])))
    except FileNotFoundError:
        miss.append(f); continue
    im = im.point(lut_t(f / 30)).resize((W, H), Image.LANCZOS).convert('RGBA')
    t = f / 30; lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    s = cap_at(t)
    if s: draw_text(d, W, W / 2, H * cap_y(t) / 1920, s, int(80 * W / 1080))
    Image.alpha_composite(im, lay).convert('RGB').save(os.path.join(OUT, 'c_%04d.jpg' % f), quality=93)
print('quadros', N, 'faltando', len(miss), miss[:20])
