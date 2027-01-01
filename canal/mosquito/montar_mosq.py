# Junta a parte de fora (EXT) e o corte (SEC) com dissolves, levanta só as sombras, desenha a legenda e grava JPGs.
# Uso: python3 montar_mosq.py <EXT> <SEC> <OUT> <W> <H>
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from overlay import cap_at, draw_text
EXT, SEC, OUT, W, H = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
N = 963                                   # 32,1 s a 30 fps
D1 = (174, 187)                           # fora -> corte (5,77 a 6,2 s)
D2 = (790, 804)                           # corte -> fora (26,3 a 26,77 s)
_LUT = [min(255, round(x + (255 * (x / 255) ** 0.88 - x) * max(0.0, min(1.0, (128 - x) / 64)))) for x in range(256)] * 3
def sm(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def load(d, f): return Image.open(os.path.join(d, 'f_%04d.png' % f)).convert('RGB')
os.makedirs(OUT, exist_ok=True); miss = []
for f in range(1, N + 1):
    try:
        if f < D1[0] or f > D2[1]: im = load(EXT, f)
        elif D1[1] < f < D2[0]: im = load(SEC, f)
        elif f <= D1[1]: im = Image.blend(load(EXT, f), load(SEC, f), sm((f - D1[0]) / (D1[1] - D1[0])))
        else: im = Image.blend(load(SEC, f), load(EXT, f), sm((f - D2[0]) / (D2[1] - D2[0])))
    except FileNotFoundError:
        miss.append(f); continue
    im = im.point(_LUT).resize((W, H), Image.LANCZOS).convert('RGBA')
    t = (f - 1) / 30; lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    s = cap_at(t)
    if s: draw_text(d, W, W / 2, H * 1460 / 1920, s, int(72 * W / 1080))      # terço de baixo
    Image.alpha_composite(im, lay).convert('RGB').save(os.path.join(OUT, 'c_%04d.jpg' % f), quality=93)
print('quadros', N, 'faltando', len(miss), miss[:20])
