# Bolha no pé: junta o mundo de fora (ext) e o corte (corte) com dissolve suave (sem corte seco), desenha a legenda
# (2-3 palavras, branco com contorno) e grava os quadros finais. Depois: ffmpeg com som/final.wav.
# Uso: python3 montar.py EXT CORTE SAIDA LARGURA ALTURA
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from overlay import cap_at, draw_text
EXT, COR, OUT, W, H = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
os.makedirs(OUT, exist_ok=True)
N = 1035                                   # 34,5 s a 30 fps
IN = (194, 218)                            # mergulho: rua -> corte ("Ele rasga por dentro")
OUTD = (958, 980)                          # saída: corte -> rua (loop com a abertura)
def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
_LUT = [min(255, round(x + (255 * (x / 255) ** 0.88 - x) * max(0.0, min(1.0, (128 - x) / 64)))) for x in range(256)] * 3
def load(d, f): return Image.open(os.path.join(d, 'c_%04d.jpg' % f)).convert('RGB').resize((W, H), Image.LANCZOS)
miss = []
for f in range(1, N + 1):
    t = (f - 1) / 30
    try:
        if f < IN[0]: im = load(EXT, f); inside = False
        elif f <= IN[1]:
            w = ease((f - IN[0]) / (IN[1] - IN[0])); im = Image.blend(load(EXT, f), load(COR, f), w); inside = w > 0.5
        elif f < OUTD[0]: im = load(COR, f); inside = True
        elif f <= OUTD[1]:
            w = ease((f - OUTD[0]) / (OUTD[1] - OUTD[0])); im = Image.blend(load(COR, f), load(EXT, f), w); inside = w < 0.5
        else: im = load(EXT, f); inside = False
    except FileNotFoundError:
        miss.append(f); continue
    im = im.point(_LUT).convert('RGBA'); k = W / 1080
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); s = cap_at(t)
    # fora: legenda no alto (o pé e o calcanhar estão embaixo); no corte: terço de baixo (a bolha fica no meio)
    if s: draw_text(d, W, W / 2, H * (1480 if inside else 330) / 1920, s, int(72 * k))
    Image.alpha_composite(im, lay).convert('RGB').save(os.path.join(OUT, 'c_%04d.jpg' % f), quality=95)
print('quadros', N, 'faltando', len(miss), miss[:10])
