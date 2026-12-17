# C1 v4 (NÃO POSTAR): agente de trânsito no padrão de proporção da referência (desenho próprio).
# Proporção pela altura total: cabeça 40% (quase círculo, um pouco mais larga que alta), corpo 35% (oval largo,
# ombro estreito, barriga saliente), pernas 25% (curtas e finas, pé redondo). Contorno preto uniforme em tudo.
# Expressões: serio, feliz (sorriso fechado), surpresa (boca O), medo (boca ondulada + gota), raiva (boca reta).
from PIL import Image, ImageDraw, ImageFont
import math, os, json
D = os.path.dirname(os.path.abspath(__file__)); T = D + "/tex"; os.makedirs(T, exist_ok=True)
INK = (28, 24, 22, 255); SKIN = (250, 249, 245, 255); LW = 13          # contorno: mesma espessura em tudo
W, H, SC = 1024, 2048, 2
TOP, PE = 240, 1950                                                   # topo do quepe e sola do pé (px)
HT = PE - TOP; Y_HEAD = TOP + 0.40 * HT; Y_BODY = Y_HEAD + 0.35 * HT   # fim da cabeça / fim do corpo
EXPR = ("riso", "sorriso", "surpresa", "medo", "raiva")

def P(x, y): return (x * SC, y * SC)
def oval(g, cx, cy, rx, ry, fill):
    g.ellipse([P(cx - rx - LW, cy - ry - LW), P(cx + rx + LW, cy + ry + LW)], fill=INK); g.ellipse([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], fill=fill)
def tubo(g, pts, w, fill):
    """membro fino: tubo da cor da roupa/pele com o mesmo contorno preto"""
    for (col, ww) in ((INK, w + 2 * LW), (fill, w)):
        q = [P(*p) for p in pts]; g.line(q, fill=col, width=int(ww * SC), joint="curve")
        for p in (q[0], q[-1]): r = ww * SC / 2; g.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)
def traco(g, pts, w, col=INK):
    q = [P(*p) for p in pts]; g.line(q, fill=col, width=int(w * SC), joint="curve")
    for p in (q[0], q[-1]): r = w * SC / 2; g.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)
def bezier(p0, p1, p2, n=24): return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]

def rosto(g, cx, cy, r, expr):
    """cara mínima: sem nariz, sem bochecha; olho = arco fechado, pontinho ou arregalado; boca larga = metade da cara"""
    ex, ey = 0.32 * r, cy - 0.08 * r
    olho = {"riso": "arco", "sorriso": "ponto", "surpresa": "arregalado", "medo": "arregalado", "raiva": "ponto"}[expr]
    for s in (-1, 1):
        x = cx + s * ex
        if olho == "arco":
            g.arc([P(x - 42, ey - 30), P(x + 42, ey + 40)], 200, 340, fill=INK, width=16 * SC)
        elif olho == "ponto":
            g.ellipse([P(x - 22, ey - 26), P(x + 22, ey + 26)], fill=INK)
        else:
            oval(g, x, ey, 46, 54, (255, 255, 255, 255)); g.ellipse([P(x - 16, ey - 14), P(x + 16, ey + 18)], fill=INK)
    # sobrancelha: tracinho curto e grosso, ângulo por emoção (lado de dentro, lado de fora)
    ang = {"riso": (-6, -16), "sorriso": (0, -6), "surpresa": (-34, -24), "medo": (-30, 10), "raiva": (30, -14)}[expr]
    for s in (-1, 1): traco(g, [(cx + s * (ex - 46), ey - 86 + ang[0]), (cx + s * (ex + 40), ey - 86 + ang[1])], 20)
    mw = 0.5 * r; my = cy + 0.40 * r
    if expr == "riso":   # sorriso largo com dente desenhado
        g.chord([P(cx - mw - LW, my - 70 - LW), P(cx + mw + LW, my + 80 + LW)], 0, 180, fill=INK)
        g.chord([P(cx - mw, my - 70), P(cx + mw, my + 80)], 0, 180, fill=(255, 255, 255, 255))
        g.line([P(cx - mw + 20, my + 34), P(cx + mw - 20, my + 34)], fill=INK, width=6 * SC)
        for k in range(-4, 5): g.line([P(cx + k * mw / 5.2, my + 6), P(cx + k * mw / 5.2, my + 70 - abs(k) * 9)], fill=INK, width=5 * SC)
        traco(g, bezier((cx - mw - 6, my + 4), (cx, my - 6), (cx + mw + 6, my + 4)), 14)
    elif expr == "sorriso":   # sorriso fechado
        traco(g, bezier((cx - mw, my - 10), (cx, my + 80), (cx + mw, my - 10)), 16)
    elif expr == "surpresa":   # boca O
        oval(g, cx, my + 24, 46, 58, (110, 26, 30, 255))
    elif expr == "medo":   # boca ondulada + gota de suor
        pts = [(cx - mw + 2 * mw * i / 48, my + 20 + 16 * math.sin(i / 48 * 5 * math.pi)) for i in range(49)]; traco(g, pts, 14)
        gx, gy = cx + r * 0.80, cy - 0.45 * r
        gp = [(gx + 32 * math.sin(t) * (1 - math.cos(t)) * 0.9, gy - 46 + 52 * (1 - math.cos(t))) for t in (i / 30 * 2 * math.pi for i in range(31))]
        g.polygon([P(x, y) for x, y in gp], fill=INK)
        gi = [(gx + 0.6 * (x - gx), gy + 20 + 0.6 * (y - gy - 20)) for x, y in gp]; g.polygon([P(x, y) for x, y in gi], fill=(150, 214, 255, 255))
    else:   # raiva: boca reta
        traco(g, [(cx - mw * 0.8, my + 20), (cx + mw * 0.8, my + 20)], 16)

def agente(expr="riso", n="agente"):
    """o boneco é a cabeça: cabeça 45% (círculo perfeito), corpo 25% (bloco curto, sem pescoço), pernas 30% (palito + bolinha)"""
    im = Image.new("RGBA", (W * SC, H * SC), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    cx = W / 2
    yh = TOP + 0.45 * HT; yb = yh + 0.25 * HT          # fim da cabeça / fim do corpo
    r = 300; hcy = yh - r                              # círculo perfeito
    LINHA, BOLA = 12, 26                               # braço e perna: linha fina, sem contorno duplo
    for s in (-1, 1):   # pernas: palito longo terminando em bolinha preta (sem pé)
        traco(g, [(cx + s * 62, yb - 10), (cx + s * 66, PE - BOLA)], LINHA)
        g.ellipse([P(cx + s * 66 - BOLA, PE - 2 * BOLA), P(cx + s * 66 + BOLA, PE)], fill=INK)
    bym = (yh + yb) / 2 + 20
    for s in (-1, 1):   # braços: palito saindo do meio do corpo, bolinha na ponta (sem mão)
        traco(g, [(cx + s * 196, bym), (cx + s * 262, bym + 150), (cx + s * 258, bym + 290)], LINHA)
        g.ellipse([P(cx + s * 258 - 24, bym + 290 - 24), P(cx + s * 258 + 24, bym + 290 + 24)], fill=INK)
    # corpo: bloco curto de colete neon com duas faixas prateadas e zíper (nada além disso)
    x0, x1, y0, y1 = cx - 205, cx + 205, yh - 90, yb
    g.rounded_rectangle([P(x0 - LW, y0 - LW), P(x1 + LW, y1 + LW)], radius=60 * SC, fill=INK)
    g.rounded_rectangle([P(x0, y0), P(x1, y1)], radius=50 * SC, fill=(206, 242, 46, 255))
    g.rectangle([P(x0, y1 - 70), P(x1, y1 - 50)], fill=INK)
    g.rounded_rectangle([P(x0, y1 - 56), P(x1, y1)], radius=40 * SC, fill=(36, 40, 60, 255))   # bermuda escura curta
    g.rounded_rectangle([P(x0 - LW, y0 - LW), P(x1 + LW, y1 + LW)], radius=60 * SC, outline=INK, width=LW * SC)
    for y in (y0 + 170, y0 + 250):
        g.rectangle([P(x0, y - 4), P(x1, y + 32)], fill=INK); g.rectangle([P(x0, y + 4), P(x1, y + 24)], fill=(205, 211, 218, 255))
    g.line([P(cx, y0 + 90), P(cx, y1 - 70)], fill=INK, width=7 * SC)
    g.line([P(cx - 70, y0 + 10), P(cx, y0 + 90), P(cx + 70, y0 + 10)], fill=INK, width=7 * SC)          # gola em V
    g.rectangle([P(cx + 50, y0 + 110), P(cx + 130, y0 + 160)], outline=INK, width=5 * SC)               # bolso
    g.rectangle([P(x0, y1 - 96), P(x1, y1 - 60)], fill=(58, 40, 28, 255)); g.line([P(x0, y1 - 96), P(x1, y1 - 96)], fill=INK, width=5 * SC)
    g.rounded_rectangle([P(cx - 22, y1 - 100), P(cx + 22, y1 - 56)], radius=6 * SC, fill=(210, 214, 220, 255), outline=INK, width=4 * SC)   # fivela
    g.rounded_rectangle([P(x0 - 40, y1 - 150), P(x0 + 30, y1 - 40)], radius=10 * SC, fill=(240, 140, 30, 255), outline=INK, width=6 * SC)   # rádio
    # cabeça: círculo branco perfeito, contorno preto grosso, pele chapada; cabelo preto só nas laterais
    for s in (-1, 1): oval(g, cx + s * (r - 30), hcy - 10, 54, 110, (30, 28, 30, 255))
    oval(g, cx, hcy, r, r, SKIN)
    rosto(g, cx, hcy + 40, r, expr)
    # quepe branco com faixa preta e distintivo dourado
    T0 = TOP + LW; cw = r * 1.1
    oval(g, cx, T0 + 92, cw, 92, (250, 250, 248, 255))
    g.chord([P(cx - cw * 0.85, T0 + 10), P(cx + cw * 0.2, T0 + 105)], 185, 290, fill=(255, 255, 255, 255))
    g.rounded_rectangle([P(cx - r * 0.84 - LW, T0 + 148 - LW), P(cx + r * 0.84 + LW, T0 + 220 + LW)], radius=14 * SC, fill=INK)
    g.rounded_rectangle([P(cx - r * 0.84, T0 + 148), P(cx + r * 0.84, T0 + 220)], radius=10 * SC, fill=(26, 26, 32, 255))
    sx, sy = cx, T0 + 168
    g.polygon([P(sx, sy - 42), P(sx + 34, sy - 20), P(sx + 26, sy + 26), P(sx, sy + 38), P(sx - 26, sy + 26), P(sx - 34, sy - 20)], fill=INK)
    g.polygon([P(sx, sy - 31), P(sx + 24, sy - 15), P(sx + 18, sy + 19), P(sx, sy + 28), P(sx - 18, sy + 19), P(sx - 24, sy - 15)], fill=(236, 190, 44, 255))
    im = volume(im, cx, hcy, r, x0, x1, y0, y1, T0, cw)
    im = im.resize((W, H), Image.LANCZOS); im.save(f"{T}/{n}_{expr}.png")
    return im

def volume(im, cx, hcy, r, x0, x1, y0, y1, T0, cw):
    """dá volume (3D) ao boneco: cabeça com sombreado esférico e sombra do quepe, colete com sombra lateral e
    sombra da cabeça, quepe com sombra embaixo; só nos pixels coloridos (o traço preto fica igual)"""
    import numpy as np
    a = np.asarray(im).astype(np.float32); hh, ww = a.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32); X = xx / SC; Y = yy / SC
    lum = a[..., :3].mean(-1); cor = (lum > 70) & (a[..., 3] > 0)
    def ss(e0, e1, v): t = np.clip((v - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
    mult = np.ones((hh, ww), np.float32); tint = np.zeros((hh, ww, 3), np.float32)
    # cabeça: esfera iluminada de cima-esquerda; borda de baixo-direita mais cinza-azulada; faixa de sombra sob a aba
    cab = (X - cx) ** 2 + (Y - hcy) ** 2 < (r + 2) ** 2
    d = np.sqrt((X - (cx - 0.38 * r)) ** 2 + (Y - (hcy - 0.42 * r)) ** 2) / r
    k = 0.30 * ss(0.55, 1.55, d) + 0.16 * ss(T0 + 250, T0 + 205, Y) * (Y > T0 + 190)
    mult[cab] -= k[cab]; tint[cab] += np.stack([-6 * k, -2 * k, 14 * k], -1)[cab]
    # rebote quente embaixo do queixo (luz do chão)
    reb = cab & (Y > hcy + 0.7 * r); mult[reb] += (0.10 * ss(hcy + 0.7 * r, hcy + r, Y))[reb]
    # corpo: cilindro (escuro nas bordas, mais no lado direito) + sombra da cabeça no topo do colete
    cor_b = (X > x0 - 2) & (X < x1 + 2) & (Y > y0) & (Y < y1) & ~cab
    u = (X - (cx - 60)) / (x1 - x0) * 2
    kb = 0.34 * ss(0.25, 1.15, np.abs(u)) * np.where(u > 0, 1.0, 0.55) + 0.30 * ss(y0 + 200, y0 + 90, Y)
    mult[cor_b] -= kb[cor_b]; tint[cor_b] += np.stack([-10 * kb, -4 * kb, 18 * kb], -1)[cor_b]
    # quepe: parte de baixo do topo mais escura, brilho no alto-esquerda
    qp = (np.abs(X - cx) < cw + 4) & (Y > T0 - 4) & (Y < T0 + 186) & ~(cab & (Y > T0 + 148))
    kq = 0.24 * ss(T0 + 60, T0 + 184, Y) - 0.05 * ss(T0 + 70, T0 + 10, Y)
    mult[qp] -= kq[qp]; tint[qp] += np.stack([-4 * kq, 0 * kq, 12 * kq], -1)[qp]
    m = cor[..., None]
    out = np.where(m, np.clip(a[..., :3] * mult[..., None] + tint, 0, 255), a[..., :3])
    return Image.fromarray(np.concatenate([out, a[..., 3:]], -1).astype(np.uint8), "RGBA")

def folha(ims):
    f = ImageFont.truetype("/home/user/Teste/teste_xavier/public/calib/Poppins-Bold.ttf", 36)
    nomes = {"riso": "RISO (DENTE)", "sorriso": "SORRISO FECHADO", "surpresa": "SURPRESA (O)", "medo": "MEDO", "raiva": "RAIVA (RETA)"}
    cw = 560; out = Image.new("RGB", (cw * len(ims), 1240), (236, 240, 244)); d = ImageDraw.Draw(out)
    for i, (e, im) in enumerate(ims):
        c = im.crop((112, 180, 912, 2000)).resize((520, 1183), Image.LANCZOS); out.paste(c, (i * cw + 20, 40), c)
        d.text((i * cw + cw / 2, 20), nomes[e], font=f, fill=(30, 30, 30), anchor="mt")
    # régua de proporção na primeira figura
    return out

if __name__ == "__main__":
    ims = [(e, agente(e)) for e in EXPR]
    folha(ims).save(f"{T}/../folha_personagem.png")
    json.dump({"topo": TOP, "pe": PE, "W": W, "H": H}, open(f"{T}/agente.json", "w"))
    print("ok")
