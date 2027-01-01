# Prévia: amplia os quadros, desenha legenda (2-3 palavras) e rótulos com opacidade, e monta o mp4 com a trilha.
import json, os, sys, subprocess
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from overlay import cap_at, draw_text
SRC, OUT, W, H = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
os.makedirs(OUT, exist_ok=True)
# levanta só as sombras (gama 0,88 abaixo de 64, sumindo até 128): mantém os quase pretos bem abaixo de 11% no celular a 50%
_LUT = [min(255, round(x + (255 * (x / 255) ** 0.88 - x) * max(0.0, min(1.0, (128 - x) / 64)))) for x in range(256)] * 3
fs = sorted(int(f[2:6]) for f in os.listdir(SRC) if f.startswith('f_') and f.endswith('.png') and len(f) == 10)
for f in fs:
    t = f / 30; im = Image.open(os.path.join(SRC, 'f_%04d.png' % f)).convert('RGB')
    mp, bp = os.path.join(SRC, 'm_%04d.json' % f), os.path.join(SRC, 'f_%04d_b.png' % f)
    if os.path.exists(mp) and os.path.exists(bp):              # transição entre os dois mundos: mistura com o quadro do outro mundo
        im = Image.blend(im, Image.open(bp).convert('RGB'), json.load(open(mp))['w'])
    im = im.point(_LUT).resize((W, H), Image.LANCZOS).convert('RGBA')
    k = W / 1080; lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    s = cap_at(t)
    top = t < 3.6 or 20.5 <= t < 27.46 or t >= 33.4            # ação embaixo (chão, perna deitada): legenda no alto; cortes por dentro: terço de baixo
    if s: draw_text(d, W, W / 2, H * (300 if top else 1460) / 1920, s, int(72 * k))
    if 20.58 <= t < 23.46:                                       # relógio sem números, discreto, canto de baixo à direita (fora da legenda)
        ca = min(1.0, (t - 20.58) / 0.25) * (1 - max(0.0, (t - 23.2) / 0.26)); cx, cy, r = W * 0.86, H * 0.9, 62 * k
        l3 = Image.new('RGBA', im.size, (0, 0, 0, 0)); d3 = ImageDraw.Draw(l3); al_ = int(200 * ca)
        d3.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, int(70 * ca)), outline=(255, 255, 255, al_), width=max(2, int(5 * k)))
        import math as _m
        u_ = (t - 20.58) / 2.88; hh = -_m.pi / 2 + u_ * 2 * _m.pi * 0.5; mm = -_m.pi / 2 + u_ * 2 * _m.pi * 6
        d3.line([cx, cy, cx + 0.5 * r * _m.cos(hh), cy + 0.5 * r * _m.sin(hh)], fill=(255, 255, 255, al_), width=max(3, int(7 * k)))
        d3.line([cx, cy, cx + 0.8 * r * _m.cos(mm), cy + 0.8 * r * _m.sin(mm)], fill=(255, 255, 255, al_), width=max(2, int(4 * k)))
        lay = Image.alpha_composite(lay, l3)
    lp = os.path.join(SRC, 'l_%04d.json' % f)
    for txt, u, v, a in (json.load(open(lp)) if os.path.exists(lp) else []):
        l2 = Image.new('RGBA', im.size, (0, 0, 0, 0)); d2 = ImageDraw.Draw(l2)
        draw_text(d2, W, u * W, min(max(v * H, H * 0.08), H * 0.6), txt, int(64 * k))
        r, g, b, al = l2.split(); l2.putalpha(al.point(lambda x: int(x * a))); lay = Image.alpha_composite(lay, l2)
    Image.alpha_composite(im, lay).convert('RGB').save(os.path.join(OUT, 'c_%04d.jpg' % f), quality=95)
print('frames', len(fs), fs[0], fs[-1])
