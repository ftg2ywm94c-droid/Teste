# Carrapato: amplia os quadros, desenha legenda (2-3 palavras) e rótulos com opacidade, e monta o mp4 com a trilha.
import json, os, sys, subprocess
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from overlay import cap_at, draw_text
SRC, OUT, W, H = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
os.makedirs(OUT, exist_ok=True)
def cap_y(t):
    """Legenda longe do carrapato: no alto quando o corte está embaixo; no meio quando o carrapato está embaixo e o relógio no alto."""
    if 5.7 <= t < 16.14 or 21.27 <= t < 22.9 or 25.0 <= t < 30.0: return 300
    if 22.9 <= t < 25.0 or 30.45 <= t < 36.7 or 46.2 <= t < 48.2: return 980
    return 1460
fs = sorted(int(f[2:6]) for f in os.listdir(SRC) if f.startswith('f_') and f.endswith('.png') and len(f) == 10)
for f in fs:
    t = f / 30; im = Image.open(os.path.join(SRC, 'f_%04d.png' % f)).convert('RGB')
    mp, bp = os.path.join(SRC, 'm_%04d.json' % f), os.path.join(SRC, 'f_%04d_b.png' % f)
    if os.path.exists(mp) and os.path.exists(bp):              # transição entre os dois mundos: mistura com o quadro do outro mundo
        im = Image.blend(im, Image.open(bp).convert('RGB'), json.load(open(mp))['w'])
    im = im.resize((W, H), Image.LANCZOS).convert('RGBA')
    k = W / 1080; lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    s = cap_at(t)
    if s: draw_text(d, W, W / 2, H * cap_y(t) / 1920, s, int(72 * k))
    lp = os.path.join(SRC, 'l_%04d.json' % f)
    for txt, u, v, a in (json.load(open(lp)) if os.path.exists(lp) else []):
        l2 = Image.new('RGBA', im.size, (0, 0, 0, 0)); d2 = ImageDraw.Draw(l2)
        draw_text(d2, W, u * W, min(max(v * H, H * 0.08), H * 0.6), txt, int(64 * k))
        r, g, b, al = l2.split(); l2.putalpha(al.point(lambda x: int(x * a))); lay = Image.alpha_composite(lay, l2)
    Image.alpha_composite(im, lay).convert('RGB').save(os.path.join(OUT, 'c_%04d.jpg' % f), quality=95)
print('frames', len(fs), fs[0], fs[-1])
