# Legendas (2-3 palavras, branco com contorno) e rótulos dentro da tela, sobre os quadros do Cycles.
import json, sys, os
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
CAPS = json.load(open(os.path.join(D, 'caps.json')))
FONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
def cap_at(t):
    for a, b, s in CAPS:
        if a <= t < b: return s
    return ''
def draw_text(d, W, x, y, txt, size, anchor='mm'):
    f = ImageFont.truetype(FONT, size); sw = max(2, size // 18)
    bb = d.textbbox((0, 0), txt, font=f, anchor=anchor, stroke_width=sw); w = bb[2] - bb[0]
    x = min(max(x, w / 2 + W * 0.06), W - w / 2 - W * 0.06)        # sempre dentro da tela
    d.text((x + size * 0.03, y + size * 0.08), txt, font=f, anchor=anchor, fill=(0, 0, 0, 90), stroke_width=sw, stroke_fill=(0, 0, 0, 90))
    d.text((x, y), txt, font=f, anchor=anchor, fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=(18, 14, 16, 215))
def overlay(img, t, labels):
    W, H = img.size; k = W / 1080; im = img.convert('RGBA'); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    s = cap_at(t)
    if s: draw_text(d, W, W / 2, H * 1305 / 1920, s, int(72 * k))
    for txt, u, v in labels:
        y = min(max(v * H, H * 0.08), H * 0.6); draw_text(d, W, u * W, y, txt, int(64 * k))
    return Image.alpha_composite(im, lay).convert('RGB')
if __name__ == '__main__':
    src, t, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]; labs = json.loads(sys.argv[4]) if len(sys.argv) > 4 else []
    overlay(Image.open(src), t, labs).save(out, quality=92)
