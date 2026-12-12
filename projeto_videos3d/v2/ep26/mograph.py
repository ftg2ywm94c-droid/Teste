#!/usr/bin/env python3
"""Títulos do vídeo 26 (O 13º andar, pt) em 1080x1920 (camada RGBA sobre o 3D), Poppins + amarelo, grandes (TV):
- selo "HISTÓRIA DE FICÇÃO" e "23:50" (a hora da narração); a contagem 5..1 da porta fechando; os cartões A (sair no 13º) e
B (descer pro térreo); o cartão final "COMENTA A OU B" e "a mais comentada vira a Parte 2". Quadro 0 sem texto (loop).
Uso: python3 v2/ep26/mograph.py -> v2/ep26/mg/<lote>/NNNN.png."""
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
    if 0.25 <= t < 6.2: badge(d, env(t, 0.25, 6.2, 0.3, 0.3), 'HISTÓRIA DE FICÇÃO', px=44)
    if 2.7 <= t < 6.2: text(d, W / 2, 270, '23:50', YEL, 150, env(t, 2.7, 6.2, 0.25, 0.3))
    for n in range(5):   # "Você tem cinco segundos": 5, 4, 3, 2, 1 até a porta fechar (49,0 s)
        a = 43.96 + n; 
        if a <= t < a + 1.0: text(d, W / 2, 250, str(5 - n), YEL, 260, env(t, a, a + 1.0, 0.08, 0.2))
    if 44.8 <= t < 51.3: card(d, env(t, 44.8, 51.3, 0.2, 0.3), 1280, 'A', 'SAIR NO 13º', RED)
    if 48.48 <= t < 51.3: card(d, env(t, 48.48, 51.3, 0.2, 0.3), 1440, 'B', 'DESCER PRO TÉRREO', YEL)
    if 51.4 <= t < 60.8:
        k = env(t, 51.4, 60.8, 0.3, 0.3); text(d, W / 2, 1180, 'COMENTA', WHT, 110, k); text(d, W / 2, 1300, 'A OU B', YEL, 170, k)
    if 52.8 <= t < 56.6: badge(d, env(t, 52.8, 56.6), 'A MAIS COMENTADA VIRA A PARTE 2', y=300, px=46)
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
