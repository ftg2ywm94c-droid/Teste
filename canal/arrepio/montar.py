# Arrepio — junta os quadros das cenas (4 mundos), faz as fusões sem corte nas sobreposições, desenha a legenda
# (1–2 palavras, faixa inferior segura) e amplia para W x H. Uso: python3 montar.py <CENAS_DIR> <OUT> <W> <H> [--limpo]
#   --limpo: sem legenda (para os candidatos de thumbnail, Seção 15)
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from overlay import cap_at, draw_text
SRC, OUT, W, H = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); LIMPO = '--limpo' in sys.argv
N = 1080                                                   # 36,0 s a 30 fps
CENAS = [('A', 0, 103), ('B1', 84, 400), ('B2', 400, 740), ('B3', 740, 1080)]
MUNDO = {'A': 'A', 'B1': 'BC', 'B2': 'BC', 'B3': 'BC'}
FUSOES = [('A', 'BC', 2.80, 3.40)]
def sm(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def quadro(mundo, f):
    for c, a, b in CENAS:
        if MUNDO[c] == mundo and a <= f < b:
            p = os.path.join(SRC, 'cena_' + c, 'f_%04d.png' % f)
            return Image.open(p).convert('RGB') if os.path.exists(p) else None
    return None
def mundos(t):
    for a, b, t0, t1 in FUSOES:
        if t0 <= t < t1: return [(a, 1 - sm((t - t0) / (t1 - t0))), (b, sm((t - t0) / (t1 - t0)))]
    if t < 2.80: return [('A', 1.0)]
    return [('BC', 1.0)]
os.makedirs(OUT, exist_ok=True); miss = []
for f in range(N):
    t = f / 30; ms = mundos(t); im = None
    imgs = [(quadro(m, f), w) for m, w in ms]
    if any(i is None for i, _ in imgs): miss.append(f); continue
    im = imgs[0][0] if len(imgs) == 1 else Image.blend(imgs[0][0], imgs[1][0], imgs[1][1])
    im = im.resize((W, H), Image.LANCZOS).convert('RGBA')
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); s = '' if LIMPO else cap_at(t)
    if s: draw_text(d, W, W * 0.5, H * 1660 / 1920, s, int(84 * W / 1080))
    Image.alpha_composite(im, lay).convert('RGB').save(os.path.join(OUT, 'c_%04d.jpg' % f), quality=94)
print('quadros', N, 'faltando', len(miss), miss[:20])
