# Junta os quadros do espinho (fusões A<->B já renderizadas como f_XXXX + f_XXXX_b + m_XXXX.json), desenha a legenda
# (1-2 palavras, faixa inferior segura, deslocada para a esquerda quando o espinho ocupa o centro do quadro) e grava JPGs.
# Uso: python3 montar_esp.py <RENDER_DIR> <OUT> <W> <H>
import os, sys, json
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from overlay import cap_at, draw_text
SRC, OUT, W, H = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
N = 972                                   # 32,4 s a 30 fps
def sm(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def cap_pos(t):
    """(x, y) da legenda em pixels de 1080x1920: no dedo (A) o espinho desce pelo centro -> legenda à esquerda."""
    if t < 8.4 or t >= 27.2:
        return (300, 1520) if t < 7.0 else (540, 1560)
    return (540, 1600)                    # corte: o fragmento fica no alto/meio; a base do quadro é só derme
os.makedirs(OUT, exist_ok=True); miss = []
for f in range(N):
    p = os.path.join(SRC, 'f_%04d.png' % f)
    if not os.path.exists(p): miss.append(f); continue
    im = Image.open(p).convert('RGB'); pb = os.path.join(SRC, 'f_%04d_b.png' % f)
    if os.path.exists(pb):
        w = json.load(open(os.path.join(SRC, 'm_%04d.json' % f)))['w']
        im = Image.blend(im, Image.open(pb).convert('RGB'), sm(w))
    im = im.resize((W, H), Image.LANCZOS).convert('RGBA')
    t = f / 30; lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    s = cap_at(t)
    if s:
        x, y = cap_pos(t); draw_text(d, W, W * x / 1080, H * y / 1920, s, int(80 * W / 1080))
    Image.alpha_composite(im, lay).convert('RGB').save(os.path.join(OUT, 'c_%04d.jpg' % f), quality=93)
print('quadros', N, 'faltando', len(miss), miss[:20])
