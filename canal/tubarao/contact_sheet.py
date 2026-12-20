# Contact sheet segundo a segundo + zoom nos pontos de contato (dente x pele / dente x corte).
# Uso: python3 contact_sheet.py <quadros c_XXXX.jpg> <pontos.json (CHECK)> <saida_prefixo>
import json, sys, os
from PIL import Image, ImageDraw, ImageFont
SRC, PTS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FONT = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 22)
def load(f): return Image.open(os.path.join(SRC, 'c_%04d.jpg' % f)).convert('RGB')
# 1) um quadro por segundo
fr = list(range(0, 990, 30)); tw, th = 180, 320; cols = 11
sh = Image.new('RGB', (cols * tw, ((len(fr) + cols - 1) // cols) * (th + 28)), (20, 20, 24)); d = ImageDraw.Draw(sh)
for i, f in enumerate(fr):
    x, y = (i % cols) * tw, (i // cols) * (th + 28)
    sh.paste(load(f).resize((tw, th)), (x, y + 28)); d.text((x + 6, y + 2), '%d s' % (f // 30), font=FONT, fill=(255, 255, 255))
sh.save(OUT + '_segundos.jpg', quality=88)
# 2) zoom nos contatos: para cada segundo, o quadro checado mais próximo com pontos de contato na tela
P = {}
for w, d_ in json.load(open(PTS)).items():
    for f, pts in d_.items(): P.setdefault(int(f), []).extend(pts)
zs = []
for s in range(0, 33):
    cand = [f for f in P if abs(f - s * 30) <= 15 and P[f]]
    if not cand: continue
    f = min(cand, key=lambda g: abs(g - s * 30)); im = load(f); W, H = im.size
    pts = sorted(P[f], key=lambda p: (p[0] - 0.5) ** 2 + (p[1] - 0.5) ** 2)[:2]
    for u, v in pts:
        cx, cy = u * W, v * H; r = W * 0.12
        box = (int(max(0, cx - r)), int(max(0, cy - r)), int(min(W, cx + r)), int(min(H, cy + r)))
        zs.append((f, im.crop(box).resize((240, 240), Image.LANCZOS)))
cols = 8; zh = 240 + 28
zsh = Image.new('RGB', (cols * 240, max(1, (len(zs) + cols - 1) // cols) * zh), (20, 20, 24)); d = ImageDraw.Draw(zsh)
for i, (f, z) in enumerate(zs):
    x, y = (i % cols) * 240, (i // cols) * zh
    zsh.paste(z, (x, y + 28)); d.text((x + 6, y + 2), '%.1f s (q%d)' % (f / 30, f), font=FONT, fill=(255, 255, 255))
zsh.save(OUT + '_zoom_contatos.jpg', quality=88)
print('segundos', len(fr), 'zooms', len(zs))
