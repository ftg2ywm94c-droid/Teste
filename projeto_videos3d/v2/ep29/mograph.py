#!/usr/bin/env python3
"""Títulos do vídeo 29 "Seu motorista chegou" (pt, ficção pura) em 1080x1920 (camada RGBA sobre o 3D), Poppins + amarelo:
- selo "HISTÓRIA DE FICÇÃO" (ficção pura: nunca "FATOS REAIS"), pequeno, no topo, uma vez só (0,25–3,4 s);
- cartão do dilema (12,0–19,3 s, por cima do 3D desfocado em plan.BLUR): "E AGORA?", A em cima e B embaixo, grandes;
  A entra em "A:" (13,34 s) e B em "B:" (16,96 s); "AGORA." pulsa em 18,63 s;
- cartão final do CTA (57,9 s até o fim, mesmo layout): "E VOCÊ, TERIA FICADO OU DESCIDO?", A e B lado a lado, "COMENTA A OU B".
Tempos: narracao/29_vozes/N2_palavras.json. Quadro 0 sem texto.
Uso: python3 v2/ep29/mograph.py -> v2/ep29/mg/<lote>/NNNN.png."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import plan as P
FONT = os.path.join(ROOT, 'fonts', 'Poppins-Bold.ttf'); W, H = 1080, 1920
YEL, WHT, INK, RED = (255, 210, 20), (255, 255, 255), (16, 14, 22), (232, 44, 34)
def f(px): return ImageFont.truetype(FONT, px)
def env(t, t0, t1, a=0.2, b=0.25):
    k = max(0.0, min(1.0, (t - t0) / a, (t1 - t) / b)); return 1 - (1 - k) ** 3
def text(d, cx, y, s, col, px, k, anchor='mt'):
    s2 = max(1, int(px * (0.85 + 0.15 * k)))
    d.text((cx, y + (px - s2) / 2), s, font=f(s2), fill=col + (int(255 * k),), anchor=anchor, stroke_width=max(4, s2 // 12), stroke_fill=INK + (int(235 * k),))
def badge(d, k, s, y=150, px=30):
    fo = f(px); w = d.textlength(s, font=fo); x0 = (W - w) / 2 - 26
    d.rounded_rectangle((x0, y, x0 + w + 52, y + px + 24), 30, fill=YEL + (int(235 * k),), outline=INK + (int(255 * k),), width=4)
    d.text((W / 2, y + (px + 24) / 2), s, font=fo, fill=INK + (int(255 * k),), anchor='mm')
def card(d, k, x0, y, w, letter, lines, col, pop=1.0):
    """cartão de opção: círculo com a letra + 1 ou 2 linhas de texto (grandes)"""
    if k <= 0: return
    h = 210 if len(lines) == 2 else 160; px = 58
    cx, cy = x0 + w / 2, y + h / 2; s = 0.9 + 0.1 * k * pop
    X0, Y0, X1, Y1 = cx - w / 2 * s, cy - h / 2 * s, cx + w / 2 * s, cy + h / 2 * s
    d.rounded_rectangle((X0, Y0, X1, Y1), 36, fill=(16, 14, 22, int(225 * k)), outline=col + (int(255 * k),), width=8)
    r = 58 * s; ex = X0 + 30 + r
    d.ellipse((ex - r, cy - r, ex + r, cy + r), fill=col + (int(255 * k),))
    d.text((ex, cy + 2), letter, font=f(int(82 * s)), fill=INK + (int(255 * k),), anchor='mm')
    tx = ex + r + 26; lh = px * 1.12; ty = cy - lh * (len(lines) - 1) / 2
    for i, ln in enumerate(lines):
        d.text((tx, ty + i * lh), ln, font=f(int(px * s)), fill=WHT + (int(255 * k),), anchor='lm')
def cardv(d, k, cx, y, letter, word, col):
    """cartão vertical (CTA, lado a lado): letra grande em cima, palavra embaixo"""
    if k <= 0: return
    w, h = 400, 330; X0 = cx - w / 2
    d.rounded_rectangle((X0, y, X0 + w, y + h), 40, fill=(16, 14, 22, int(225 * k)), outline=col + (int(255 * k),), width=8)
    d.ellipse((cx - 78, y + 34, cx + 78, y + 190), fill=col + (int(255 * k),))
    d.text((cx, y + 114), letter, font=f(118), fill=INK + (int(255 * k),), anchor='mm')
    d.text((cx, y + 262), word, font=f(66), fill=WHT + (int(255 * k),), anchor='mm')
A0, A1 = 12.0, 19.3          # cartão do dilema (o corte para o celular é em 19,3 s)
C0 = 57.9                    # cartão final: "E você, teria ficado ou descido? Comenta A ou B."
def frame(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if 0.25 <= t < 3.4: badge(d, env(t, 0.25, 3.4, 0.3, 0.3), 'HISTÓRIA DE FICÇÃO')
    if A0 <= t < A1:
        k = env(t, A0, A1, 0.25, 0.2)
        text(d, W / 2, 360, 'E AGORA?', YEL, 150, k)
        card(d, env(t, 13.3, A1, 0.22, 0.2), 90, 700, 900, 'A', ['FICA QUIETO E MANDA', 'MENSAGEM'], YEL)
        pop = 1.0 + (0.6 if 18.6 <= t < 18.9 else 0.0)          # "Agora.": o B pulsa (com o tique do som)
        card(d, env(t, 16.9, A1, 0.22, 0.2), 90, 990, 900, 'B', ['PEDE PRA DESCER.', 'AGORA.'], RED, pop)
    if t >= C0:
        k = env(t, C0, 99, 0.3, 0.3)
        text(d, W / 2, 330, 'E VOCÊ, TERIA', WHT, 96, k); text(d, W / 2, 450, 'FICADO OU DESCIDO?', YEL, 96, k)
        cardv(d, env(t, C0 + 0.25, 99, 0.25, 0.3), 300, 700, 'A', 'FICADO', YEL)
        cardv(d, env(t, C0 + 0.5, 99, 0.25, 0.3), 780, 700, 'B', 'DESCIDO', RED)
        k2 = env(t, 60.3, 99, 0.25, 0.3); text(d, W / 2, 1110, 'COMENTA', WHT, 104, k2); text(d, W / 2, 1230, 'A OU B', YEL, 150, k2)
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
