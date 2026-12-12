#!/usr/bin/env python3
"""Títulos do vídeo 25 (O alarme dos 5 mísseis, pt) em 1080x1920 (camada RGBA sobre o 3D), Poppins + amarelo, grandes (TV):
- selo "HISTÓRIA DE FICÇÃO · FATOS REAIS" e "26 SET 1983"; os cartões A (ataque) e B (falha do sistema); "50%";
"EM SEGREDO POR 15 ANOS"; o cartão final "COMENTA A OU B". Fatos: roteiros/25_petrov.md. Quadro 0 sem texto (loop).
Uso: python3 v2/ep25/mograph.py -> v2/ep25/mg/<lote>/NNNN.png."""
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
RED = (232, 44, 34)
def card(d, k, y, letter, s, col):
    fo = f(64); w = d.textlength(s, font=fo); bw = w + 200; x0 = (W - bw) / 2
    d.rounded_rectangle((x0, y, x0 + bw, y + 124), 34, fill=(16, 14, 22, int(225 * k)), outline=col + (int(255 * k),), width=7)
    d.ellipse((x0 + 22, y + 14, x0 + 118, y + 110), fill=col + (int(255 * k),))
    d.text((x0 + 70, y + 62), letter, font=f(70), fill=INK + (int(255 * k),), anchor='mm')
    d.text((x0 + 150, y + 62), s, font=fo, fill=WHT + (int(255 * k),), anchor='lm')
def frame(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if 0.25 <= t < 6.4: badge(d, env(t, 0.25, 6.4, 0.3, 0.3), 'HISTÓRIA DE FICÇÃO · FATOS REAIS', px=40)
    if 3.4 <= t < 6.4: text(d, W / 2, 270, '26 SET 1983', YEL, 130, env(t, 3.4, 6.4, 0.25, 0.3))
    if 31.7 <= t < 36.8: card(d, env(t, 31.7, 36.8, 0.2, 0.3), 1280, 'A', 'É UM ATAQUE', RED)
    if 34.0 <= t < 36.8: card(d, env(t, 34.0, 36.8, 0.2, 0.3), 1440, 'B', 'FALHA DO SISTEMA', YEL)
    if 41.2 <= t < 42.7: text(d, W / 2, 300, '50%', YEL, 220, env(t, 41.2, 42.7, 0.15, 0.25))
    if 50.9 <= t < 52.7: badge(d, env(t, 50.9, 52.7), 'EM SEGREDO POR 15 ANOS', y=300, px=56)
    if 55.4 <= t < 61.3:
        k = env(t, 55.4, 61.3, 0.3, 0.3); text(d, W / 2, 1180, 'COMENTA', WHT, 110, k); text(d, W / 2, 1300, 'A OU B', YEL, 170, k)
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
