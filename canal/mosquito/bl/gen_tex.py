# texturas do mosquito: asa (nervuras + escamas + franja, com alfa) e escudo do tórax (desenho de lira branco)
import math, random
from PIL import Image, ImageDraw, ImageFilter
random.seed(7)
W, H = 2048, 512
def hw(u): return 0.36 * (max(u, 0) ** 0.45) * max(0.0, 1 - u ** 3.2) ** 0.5 + 0.03
def wing_y(u): return 0.5 + 0.75 * hw(u), 0.5 - 1.25 * hw(u)
def P(u, v): return (u * (W - 40) + 20, (1 - v) * H)
img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
US = [i / 400 for i in range(401)]
poly = [P(u, wing_y(u)[0]) for u in US] + [P(u, wing_y(u)[1]) for u in reversed(US)]
d.polygon(poly, fill=(205, 200, 190, 60))
vein = (40, 30, 22, 255)
def scales(pts):
    for i in range(len(pts) - 1):
        (u0, v0), (u1, v1) = pts[i], pts[i + 1]
        for k in range(3):
            t = random.random(); u = u0 + (u1 - u0) * t; v = v0 + (v1 - v0) * t
            x, y = P(u, v); a = random.uniform(-0.5, 0.5) + math.atan2(-(v1 - v0) * H, (u1 - u0) * W)
            L = random.uniform(7, 12); d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=(25, 20, 15, 230), width=3)
def curve(p0, p1, p2, n=60): return [((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0], (1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1]) for t in [i/n for i in range(n+1)]]
def to_margin(p0, u_end, side, bend=0.0):
    v_end = wing_y(u_end)[0 if side == "t" else 1] + (-0.012 if side == "t" else 0.012)
    mid = ((p0[0] + u_end) / 2, (p0[1] + v_end) / 2 + bend)
    pts = curve(p0, mid, (u_end, v_end)); d.line([P(*q) for q in pts], fill=vein, width=4, joint="curve"); scales(pts); return pts
tp = lambda u: wing_y(u)[0]; bt = lambda u: wing_y(u)[1]
cst = [(u, tp(u) - 0.006) for u in US if u < 0.985]
d.line([P(*q) for q in cst], fill=vein, width=7, joint="curve"); scales(cst[::8])                   # costa (borda de ataque)
to_margin((0.03, 0.55), 0.55, "t", 0.03)                                                           # subcosta
r1 = to_margin((0.03, 0.53), 0.93, "t", 0.04)                                                      # R1
to_margin((0.40, 0.58), 0.99, "t", 0.0); to_margin((0.62, 0.575), 0.97, "b", 0.04)                 # R2 / R3 (forquilha)
to_margin((0.04, 0.50), 0.96, "b", 0.08)                                                           # R4+5
to_margin((0.05, 0.47), 0.90, "b", 0.05); to_margin((0.66, 0.43), 0.80, "b", 0.0)                  # M1+2 / M3+4
to_margin((0.05, 0.44), 0.62, "b", 0.02); to_margin((0.38, 0.40), 0.47, "b", 0.0)                  # Cu1 / Cu2
to_margin((0.06, 0.41), 0.28, "b", 0.0)                                                            # A
for u in range(500):                                                                               # franja de escamas na borda de fuga e na ponta
    uu = 0.06 + 0.935 * u / 500; x, y = P(uu, bt(uu))
    a = math.radians(92 + random.uniform(-10, 10) - 60 * max(0, uu - 0.8) / 0.2); L = random.uniform(16, 28) * (0.55 + 0.45 * math.sin(math.pi * min(1, uu * 1.1)))
    d.line([(x, y), (x + L * math.cos(a) * 0.5, y + L * math.sin(a))], fill=(45, 38, 30, 200), width=3)
img.filter(ImageFilter.GaussianBlur(0.7)).save("tex/asa.png")

# escudo (tórax visto de cima): x = frente->trás, y = lado a lado. fundo preto-acastanhado, lira branca.
S = 1024; im = Image.new("RGB", (S, S), (30, 22, 16)); g = ImageDraw.Draw(im)
def Q(x, y): return ((x + 1) / 2 * S, (y + 1) / 2 * S)        # x,y em [-1,1]
wh = (235, 232, 222)
for s in (-1, 1):
    # a lira: duas curvas laterais em forma de foice ( )
    pts = [Q(-0.55 + 1.1 * t, s * (0.42 + 0.20 * math.sin(math.pi * t) - 0.12 * t)) for t in [i / 40 for i in range(41)]]
    g.line(pts, fill=wh, width=34, joint="curve")
    # duas linhas finas no meio
    g.line([Q(-0.6, s * 0.09), Q(0.55, s * 0.09)], fill=wh, width=13)
    # mancha branca na lateral da frente
    g.ellipse([*Q(-0.85, s * 0.62 - 0.12), *Q(-0.6, s * 0.62 + 0.12)], fill=wh)
im = im.filter(ImageFilter.GaussianBlur(3))
# grão de escamas
px = im.load()
for _ in range(90000):
    x, y = random.randrange(S), random.randrange(S); r, gg, b = px[x, y]; k = random.uniform(0.75, 1.2)
    px[x, y] = (min(255, int(r * k)), min(255, int(gg * k)), min(255, int(b * k)))
im.save("tex/escudo.png")
print("ok")
