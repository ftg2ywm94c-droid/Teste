# C1 v3: personagens no estilo da referência (desenho próprio): cabeça branca redonda grande, contorno escuro fino,
# olhos de ponto, sobrancelha em traço, corpo-feijão com roupa colorida, pernas e braços de palito.
from PIL import Image, ImageDraw
import math, os
D = os.path.dirname(os.path.abspath(__file__)); T = D + "/tex"; os.makedirs(T, exist_ok=True)
INK = (40, 34, 30, 255); SKIN = (246, 244, 238, 255)
W, H, SC = 1024, 2048, 2   # plano 1:2; desenhado em 2x

def P(x, y): return (x * SC, y * SC)
def ell(g, cx, cy, rx, ry, fill, lw=9):
    g.ellipse([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], fill=INK); g.ellipse([P(cx - rx + lw, cy - ry + lw), P(cx + rx - lw, cy + ry - lw)], fill=fill)
def stroke(g, pts, w=11, col=INK):
    pts = [P(*p) for p in pts]; g.line(pts, fill=col, width=w * SC, joint="curve")
    for p in (pts[0], pts[-1]): g.ellipse([p[0] - w * SC / 2, p[1] - w * SC / 2, p[0] + w * SC / 2, p[1] + w * SC / 2], fill=col)
def poly(g, pts, fill, lw=9):
    g.polygon([P(*p) for p in pts], fill=INK)
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    inner = [(cx + (x - cx) * (1 - lw / max(1, math.hypot(x - cx, y - cy))), cy + (y - cy) * (1 - lw / max(1, math.hypot(x - cx, y - cy)))) for x, y in pts]
    g.polygon([P(*p) for p in inner], fill=fill)

def face(g, cx, cy, r, expr):
    ex, ey = 0.36 * r, -0.02 * r
    if expr in ("riso", "deboche"):
        for s in (-1, 1):   # olhos fechados de riso (arco) — no deboche, olhinho de lado
            g.arc([P(cx + s * ex - 30, cy + ey - 22), P(cx + s * ex + 30, cy + ey + 26)], 200, 340, fill=INK, width=9 * SC)
        g.chord([P(cx - 0.42 * r, cy + 0.22 * r), P(cx + 0.42 * r, cy + 0.62 * r)], 0, 180, fill=INK)
        g.chord([P(cx - 0.36 * r, cy + 0.25 * r), P(cx + 0.36 * r, cy + 0.52 * r)], 0, 180, fill=(250, 250, 250, 255))
        for k in range(-3, 4): g.line([P(cx + k * 0.1 * r, cy + 0.28 * r), P(cx + k * 0.1 * r, cy + 0.44 * r)], fill=INK, width=3 * SC)
    else:
        for s in (-1, 1):
            g.ellipse([P(cx + s * ex - 13, cy + ey - 15), P(cx + s * ex + 13, cy + ey + 15)], fill=INK)
            # pálpebra caída (sério/desconfiado)
            if expr in ("serio", "bravo"): g.line([P(cx + s * ex - 30, cy + ey - 16), P(cx + s * ex + 30, cy + ey - 16)], fill=INK, width=7 * SC)
            by = cy + ey - (0.34 if expr != "bravo" else 0.3) * r
            inner, outer = (cx + s * 0.16 * r, by + (16 if expr == "bravo" else 0)), (cx + s * 0.52 * r, by - (10 if expr == "bravo" else -4))
            stroke(g, [inner, outer], 9)
        if expr == "suor": g.ellipse([P(cx - 22, cy + 0.36 * r - 22), P(cx + 22, cy + 0.36 * r + 28)], fill=INK); g.ellipse([P(cx - 14, cy + 0.36 * r - 14), P(cx + 14, cy + 0.36 * r + 20)], fill=(170, 40, 40, 255))
        else: stroke(g, [(cx - 0.14 * r, cy + 0.4 * r), (cx + 0.12 * r, cy + 0.38 * r)], 7)

def agente(expr="serio", n="agente"):
    im = Image.new("RGBA", (W * SC, H * SC), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    cx = W / 2; hr = 230; hy = 560            # cabeça (≈1/3 da altura)
    by0, by1 = hy + hr - 40, 1380               # corpo-feijão
    bw = 170                                    # meia largura do corpo
    for s in (-1, 1): stroke(g, [(cx + s * 60, by1 - 30), (cx + s * 66, 1930)], 12); g.ellipse([P(cx + s * 66 - 32 + s * 16, 1906), P(cx + s * 66 + 32 + s * 16, 1950)], fill=INK)
    stroke(g, [(cx - bw + 20, by0 + 170), (cx - bw - 70, by0 + 430), (cx - bw - 50, by0 + 600)], 11); ell(g, cx - bw - 50, by0 + 618, 28, 28, SKIN, 8)
    stroke(g, [(cx + bw - 20, by0 + 170), (cx + bw + 66, by0 + 430), (cx + bw + 46, by0 + 600)], 11); ell(g, cx + bw + 46, by0 + 618, 28, 28, SKIN, 8)
    # corpo: feijão arredondado (contorno + colete)
    g.rounded_rectangle([P(cx - bw - 11, by0 - 11), P(cx + bw + 11, by1 + 11)], radius=150 * SC, fill=INK)
    vest = Image.new("RGBA", im.size, (0, 0, 0, 0)); gv = ImageDraw.Draw(vest)
    gv.rounded_rectangle([P(cx - bw, by0), P(cx + bw, by1)], radius=140 * SC, fill=(205, 238, 46, 255))
    gray = (200, 204, 208, 255)
    for y in (by0 + 400, by0 + 540): gv.rectangle([P(cx - bw, y), P(cx + bw, y + 40)], fill=gray)
    for s in (-1, 1): gv.rectangle([P(cx + s * 95 - 18, by0), P(cx + s * 95 + 18, by0 + 400)], fill=gray)
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).rounded_rectangle([P(cx - bw, by0), P(cx + bw, by1)], radius=140 * SC, fill=255)
    im.paste(vest, (0, 0), Image.composite(vest.split()[3], Image.new("L", im.size, 0), mask)); g = ImageDraw.Draw(im)
    g.polygon([P(cx - 62, by0 - 4), P(cx, by0 + 100), P(cx + 62, by0 - 4)], fill=INK); g.polygon([P(cx - 50, by0), P(cx, by0 + 86), P(cx + 50, by0)], fill=(248, 248, 246, 255))
    g.polygon([P(cx - 13, by0 + 80), P(cx + 13, by0 + 80), P(cx + 18, by0 + 230), P(cx, by0 + 256), P(cx - 18, by0 + 230)], fill=(28, 32, 44, 255))
    # cabelo atrás da cabeça, nas laterais
    for s in (-1, 1): ell(g, cx + s * (hr - 26), hy - 40, 58, 92, (78, 56, 40, 255), 9)
    ell(g, cx, hy, hr, hr * 0.97, SKIN, 10)
    face(g, cx, hy + 50, hr, expr)
    # quepe: copa branca, faixa preta, aba, distintivo
    g.ellipse([P(cx - 262, hy - 300), P(cx + 262, hy - 130)], fill=INK); g.ellipse([P(cx - 252, hy - 291), P(cx + 252, hy - 139)], fill=(250, 250, 248, 255))
    g.rounded_rectangle([P(cx - 212, hy - 212), P(cx + 212, hy - 132)], radius=20 * SC, fill=INK); g.rounded_rectangle([P(cx - 203, hy - 204), P(cx + 203, hy - 140)], radius=16 * SC, fill=(26, 26, 30, 255))
    g.chord([P(cx - 214, hy - 168), P(cx + 214, hy - 96)], 0, 180, fill=(18, 18, 20, 255))
    ell(g, cx, hy - 222, 26, 30, (222, 178, 46, 255), 6)
    im = im.resize((W, H), Image.LANCZOS); im.save(f"{T}/{n}_{expr}.png")

if __name__ == "__main__":
    for e in ("serio", "riso", "bravo", "suor"): agente(e)
    print("ok")
