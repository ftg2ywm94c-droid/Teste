#!/usr/bin/env python3
"""Títulos do vídeo 35 "Ela caiu três mil metros presa na cadeira" (pt, história real) em 1080x1920 (camada RGBA sobre o 3D), Poppins + amarelo:
selo "HISTÓRIA DE FICÇÃO • FATOS REAIS" uma vez no topo (0,25–3,4 s); etiqueta DIA 11 (50,8–53,4 s, "andou onze dias");
clarões brancos dos raios (os mesmos tempos de f35.FLASHES) e nos cortes entre lugares (5,02 / 5,82 / 12,6 / 13,4 / 17,2 s).
Sem A/B, sem CTA, nada depois da última frase. Uso: python3 v2/ep35/mograph.py -> v2/ep35/mg/<lote>/NNNN.png."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import plan as P
FONT = os.path.join(ROOT, 'fonts', 'Poppins-Bold.ttf'); W, H = 1080, 1920
YEL, INK = (255, 210, 20), (16, 14, 22)
def f(px): return ImageFont.truetype(FONT, px)
def env(t, t0, t1, a=0.2, b=0.25):
    k = max(0.0, min(1.0, (t - t0) / a, (t1 - t) / b)); return 1 - (1 - k) ** 3
def badge(d, k, s, y=150, px=30):
    fo = f(px); w = d.textlength(s, font=fo); x0 = (W - w) / 2 - 26
    d.rounded_rectangle((x0, y, x0 + w + 52, y + px + 24), 30, fill=YEL + (int(235 * k),), outline=INK + (int(255 * k),), width=4)
    d.text((W / 2, y + (px + 24) / 2), s, font=fo, fill=INK + (int(255 * k),), anchor='mm')
def tag(d, k, s, y=250, px=64):
    """etiqueta do dia: entra com um pulo (escala 0,8 -> 1) logo abaixo da faixa do selo"""
    px2 = int(px * (0.8 + 0.2 * k)); fo = f(px2); w = d.textlength(s, font=fo); x0 = (W - w) / 2 - 34
    d.rounded_rectangle((x0, y, x0 + w + 68, y + px2 + 34), 22, fill=INK + (int(220 * k),), outline=YEL + (int(255 * k),), width=6)
    d.text((W / 2, y + (px2 + 34) / 2), s, font=fo, fill=YEL + (int(255 * k),), anchor='mm')
DAYS = [(50.8, 53.4, 'DIA 11')]
FLASHES = [0.16, 0.48, 1.82, 11.03, 11.9, 12.32, 14.37, 15.34, 17.2, 19.3]   # = f35.FLASHES
CUTS = [5.02, 5.82, 12.6, 13.4]
def flash(t):
    k = 0.0
    for f0 in FLASHES:
        d = t - f0
        if 0 <= d < 0.3: k = max(k, 0.55 if d < 0.05 else 0.55 * (1 - (d - 0.05) / 0.25))
    for c in CUTS:
        d = t - c
        if -0.07 <= d < 0.17: k = max(k, 0.75 * (1 - abs(d + 0.0) / 0.17))
    return k
def frame(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    k = flash(t)
    if k > 0.01: d.rectangle((0, 0, W, H), fill=(255, 255, 255, int(255 * k)))
    if 0.25 <= t < 3.4: badge(d, env(t, 0.25, 3.4, 0.3, 0.3), 'HISTÓRIA DE FICÇÃO • FATOS REAIS')
    for a, b, s in DAYS:
        if a <= t < b: tag(d, env(t, a, b, 0.18, 0.3), s)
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
