#!/usr/bin/env python3
"""Títulos do vídeo 22 (O Exército Fantasma) em 1080x1920 (camada RGBA sobre o 3D), Poppins + amarelo:
- selo "HISTÓRIA REAL · 1945" e o contador 1.100 -> 30.000 (no "trinta mil", 6,2 s);
- "EXÉRCITO FANTASMA" no nome (13,4 s), "+30 TONELADAS" no tanque de verdade (20,5 s), "~600 DE MENTIRA" (51,5 s),
  "2024 · MEDALHA DE OURO DO CONGRESSO" (64,9 s).
Quadro 0 e o fim sem texto (loop). Uso: python3 v2/ep22/mograph.py -> v2/ep22/mg/<lote>/NNNN.png."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import plan as P
FONT = os.path.join(ROOT, 'fonts', 'Poppins-Bold.ttf'); W, H = 1080, 1920
YEL, WHT, INK = (255, 210, 20), (255, 255, 255), (16, 14, 22)
def f(px): return ImageFont.truetype(FONT, px)
def env(t, t0, t1, a=0.2, b=0.25):
    k = max(0.0, min(1.0, (t - t0) / a, (t1 - t) / b)); return 1 - (1 - k) ** 3
def text(d, cx, y, s, col, px, k, stroke=None, anchor='mt'):
    s2 = max(1, int(px * (0.85 + 0.15 * k))); fo = f(s2)
    d.text((cx, y + (px - s2) / 2), s, font=fo, fill=col + (int(255 * k),), anchor=anchor,
           stroke_width=stroke if stroke is not None else max(4, s2 // 12), stroke_fill=INK + (int(235 * k),))
def badge(d, k, s, y=150, px=46):
    fo = f(px); w = d.textlength(s, font=fo); x0 = (W - w) / 2 - 36
    d.rounded_rectangle((x0, y, x0 + w + 72, y + px + 34), 40, fill=YEL + (int(240 * k),), outline=INK + (int(255 * k),), width=5)
    d.text((W / 2, y + (px + 34) / 2), s, font=fo, fill=INK + (int(255 * k),), anchor='mm')
def fmt(n): return f'{n:,}'.replace(',', '.')
def frame(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if 0.2 <= t < 8.6: badge(d, env(t, 0.2, 8.6, 0.3, 0.3), 'HISTÓRIA REAL · 1945')
    if 2.0 <= t < 8.6:          # o contador: 1.100 soldados ... viram 30.000 no "trinta mil"
        k = env(t, 2.0, 8.6, 0.25, 0.3); u = max(0.0, min(1.0, (t - 4.4) / 1.8)); u = u * u * (3 - 2 * u)
        n = int(round((1100 + (30000 - 1100) * u) / 100) * 100)
        text(d, W / 2, 300, fmt(n), YEL if u > 0.99 else WHT, 150, k)
        text(d, W / 2, 470, 'soldados', WHT, 56, k)
    if 13.3 <= t < 16.6: text(d, W / 2, 300, 'EXÉRCITO', YEL, 120, env(t, 13.3, 16.6)); text(d, W / 2, 430, 'FANTASMA', YEL, 120, env(t, 13.45, 16.6))
    if 20.4 <= t < 24.4:
        k = env(t, 20.4, 24.4); badge(d, k, 'TANQUE DE VERDADE: +30 TONELADAS', y=300, px=40)
        if t >= 22.4: badge(d, env(t, 22.4, 24.4), 'O DELES: AR', y=400, px=46)
    if 51.4 <= t < 55.0: text(d, W / 2, 300, '~600', YEL, 150, env(t, 51.4, 55.0)); text(d, W / 2, 470, 'tanques de mentira', WHT, 56, env(t, 51.6, 55.0))
    if 64.8 <= t < 69.8:
        k = env(t, 64.8, 69.8); text(d, W / 2, 280, '2024', YEL, 150, k)
        badge(d, env(t, 65.4, 69.8), 'MEDALHA DE OURO DO CONGRESSO', y=460, px=40)
    return im
def main():
    only = set(sys.argv[1:]); mg = os.path.join(HERE, 'mg'); os.makedirs(mg, exist_ok=True); empty = None
    for s in P.SHOTS:
        if only and s.name not in only: continue
        dd = os.path.join(mg, s.name); os.makedirs(dd, exist_ok=True)
        for fr in s.frames:
            dst = os.path.join(dd, f'{fr:04d}.png')
            if os.path.lexists(dst): os.remove(dst)
            im = frame(fr / P.FPS)
            if im.getbbox() is None:
                if empty is None: empty = os.path.join(mg, 'vazio.png'); im.save(empty)
                os.link(empty, dst)
            else: im.save(dst, compress_level=1)
        print(s.name, 'ok', len(s.frames), 'quadros')
if __name__ == '__main__': main()
