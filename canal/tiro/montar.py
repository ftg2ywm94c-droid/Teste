# Tiro — junta os quadros por mundo (fora | corte A | luva | corte B) com fusões de 0,4 s nas sobreposições (sem corte seco),
# desenha a legenda (1–2 palavras, faixa inferior segura, y ≈ 1640/1920) e amplia para W x H.
#   python3 montar.py <CENAS_DIR> <OUT> <W> <H> [--limpo]      (--limpo: sem legenda, para thumbnails)
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from overlay import cap_at, draw_text
SRC, OUT, W, H = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); LIMPO = '--limpo' in sys.argv
N = 960
PASTA = {'fora': 'cena_fora', 'corteA': 'cena_corte', 'luva': 'cena_luva', 'corteB': 'cena_corte'}
FUSOES = [('fora', 'corteA', 3.40, 3.80), ('corteA', 'luva', 18.40, 18.80), ('luva', 'corteB', 20.95, 21.35)]
ORDEM = [('fora', 0, 3.40), ('corteA', 3.80, 18.40), ('luva', 18.80, 20.95), ('corteB', 21.35, 99)]
def sm(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def quadro(m, f):
    p = os.path.join(SRC, PASTA[m], 'f_%04d.png' % f)
    return Image.open(p).convert('RGB') if os.path.exists(p) else None
def mundos(t):
    for a, b, t0, t1 in FUSOES:
        if t0 <= t < t1: k = sm((t - t0) / (t1 - t0)); return [(a, 1 - k), (b, k)]
    for m, t0, t1 in ORDEM:
        if t0 <= t < t1: return [(m, 1.0)]
os.makedirs(OUT, exist_ok=True); miss = []
for f in range(N):
    t = f / 30; ms = mundos(t); imgs = [(quadro(m, f), w) for m, w in ms]
    if any(i is None for i, _ in imgs): miss.append(f); continue
    im = imgs[0][0] if len(imgs) == 1 else Image.blend(imgs[0][0], imgs[1][0], imgs[1][1])
    im = im.resize((W, H), Image.LANCZOS).convert('RGBA')
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); s = '' if LIMPO else cap_at(t)
    if s: draw_text(d, W, W * 0.5, H * 1640 / 1920, s, int(84 * W / 1080))
    Image.alpha_composite(im, lay).convert('RGB').save(os.path.join(OUT, 'c_%04d.jpg' % f), quality=94)
print('quadros', N, 'faltando', len(miss), miss[:20])
