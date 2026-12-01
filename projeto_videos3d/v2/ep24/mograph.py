#!/usr/bin/env python3
"""Títulos do vídeo 24 (The Milkman's Watch, inglês) em 1080x1920 (camada RGBA sobre o 3D), Poppins + amarelo:
- selo "FICTIONAL STORY · REAL EVENTS" e "1853" no começo; "AUG 12, 1853" na foto do encontro; "NOV 18, 1883"; "TIME ZONES".
Datas verificadas (roteiros/24_relogio_do_leiteiro.md). Quadro 0 e o fim sem texto (loop). Uso: python3 v2/ep24/mograph.py -> v2/ep24/mg/<lote>/NNNN.png."""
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
    if 0.25 <= t < 6.7: badge(d, env(t, 0.25, 6.7, 0.3, 0.3), 'FICTIONAL STORY · REAL EVENTS', px=40)
    if 0.25 <= t < 3.2: text(d, W / 2, 270, '1853', YEL, 150, env(t, 0.25, 3.2, 0.25, 0.3))
    if 36.0 <= t < 39.6: badge(d, env(t, 36.0, 39.6), 'AUG 12, 1853 · VALLEY FALLS', y=300, px=42)
    if 46.8 <= t < 50.6: badge(d, env(t, 46.8, 50.6), 'NOV 18, 1883', y=300, px=50)
    if 60.6 <= t < 62.5: text(d, W / 2, 280, 'TIME ZONES', YEL, 110, env(t, 60.6, 62.5, 0.2, 0.25))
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
