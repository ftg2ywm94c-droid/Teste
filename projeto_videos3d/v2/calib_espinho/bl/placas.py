# C1 v3: texturas das placas (PIL, supersample). Tudo em português, coerente com a história.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, os, random
D = os.path.dirname(os.path.abspath(__file__)); T = D + "/tex"; F = D + "/fonts"; os.makedirs(T, exist_ok=True)
POP = "/home/user/Teste/teste_xavier/public/calib/Poppins-Bold.ttf"
def font(n, s): return ImageFont.truetype({"pop": POP, "marker": F + "/PermanentMarker-Regular.ttf", "bebas": F + "/BebasNeue-Regular.ttf", "oswald": F + "/Oswald.ttf"}[n], s)
def ctext(g, xy, s, f, fill, anchor="mm", **k): g.text(xy, s, font=f, fill=fill, anchor=anchor, **k)
def save(im, n, sc=1): (im.resize((im.width // sc, im.height // sc), Image.LANCZOS) if sc > 1 else im).save(f"{T}/{n}.png")

def pare():
    S = 2048; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    oct_ = lambda r: [(S / 2 + r * math.cos(math.pi / 8 + k * math.pi / 4), S / 2 + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    g.polygon(oct_(1010), fill=(245, 245, 242, 255)); g.polygon(oct_(940), fill=(200, 22, 30, 255))
    ctext(g, (S / 2, S / 2 + 20), "PARE", font("pop", 560), (250, 250, 248, 255))
    for x, y in [(S / 2, 200), (S / 2, S - 200)]: g.ellipse([x - 22, y - 22, x + 22, y + 22], fill=(170, 170, 170, 255))
    # sujeira e desgaste leve
    r = random.Random(3); ov = Image.new("RGBA", (S, S), (0, 0, 0, 0)); go = ImageDraw.Draw(ov)
    for _ in range(260): x, y, s = r.uniform(0, S), r.uniform(0, S), r.uniform(4, 26); go.ellipse([x - s, y - s, x + s, y + s], fill=(60, 40, 30, r.randint(8, 28)))
    im = Image.alpha_composite(im, Image.composite(ov, Image.new("RGBA", (S, S)), im.split()[3])); save(im, "pare", 2)

def placa_ret(n, w, h, bg, fg, lines, fnt="pop", border=None, sc=2):
    im = Image.new("RGBA", (w * sc, h * sc), bg); g = ImageDraw.Draw(im)
    if border: g.rectangle([10 * sc, 10 * sc, w * sc - 10 * sc, h * sc - 10 * sc], outline=border, width=8 * sc)
    yy = h * sc / (len(lines) + 1)
    for i, (s, sz) in enumerate(lines): ctext(g, (w * sc / 2, yy * (i + 1)), s, font(fnt, sz * sc), fg)
    save(im, n, sc)

def por_favor():
    w, h, sc = 900, 420, 2; im = Image.new("RGBA", (w * sc, h * sc), (0, 0, 0, 0)); g = ImageDraw.Draw(im); r = random.Random(5)
    for k in range(4):   # tábuas
        y0 = k * h * sc / 4; c = 214 + r.randint(-10, 8); g.rectangle([0, y0, w * sc, y0 + h * sc / 4 - 6], fill=(c, c - 26, c - 70, 255))
        for _ in range(40): yy = y0 + r.uniform(0, h * sc / 4); g.line([(0, yy), (w * sc, yy + r.uniform(-8, 8))], fill=(c - 40, c - 66, c - 100, 70), width=2)
    ctext(g, (w * sc / 2, h * sc / 2 + 10), "POR FAVOR", font("marker", 150 * sc), (196, 24, 28, 255))
    for x in [180, 470, 760]:   # escorridos de tinta
        g.line([(x * sc, 270 * sc), (x * sc + 4, (300 + r.randint(10, 60)) * sc)], fill=(196, 24, 28, 255), width=6)
    save(im, "por_favor", sc)

def blitz():
    w, h, sc = 900, 700, 2; im = Image.new("RGBA", (w * sc, h * sc), (246, 246, 242, 255)); g = ImageDraw.Draw(im)
    g.rectangle([12 * sc, 12 * sc, (w - 12) * sc, (h - 12) * sc], outline=(30, 30, 34, 255), width=10 * sc)
    ctext(g, (w * sc / 2, 210 * sc), "BLITZ", font("pop", 190 * sc), (28, 28, 32, 255)); ctext(g, (w * sc / 2, 410 * sc), "DO CINTO", font("pop", 150 * sc), (28, 28, 32, 255))
    ctext(g, (w * sc / 2, 590 * sc), "SECRETARIA DE TRÂNSITO • BATIDÓPOLIS", font("pop", 38 * sc), (90, 90, 96, 255)); save(im, "blitz", sc)

def listras():
    w, h = 1024, 256; im = Image.new("RGBA", (w, h), (245, 245, 240, 255)); g = ImageDraw.Draw(im)
    for k in range(-4, 12): x = k * 110; g.polygon([(x, h), (x + 55, h), (x + 55 + 128, 0), (x + 128, 0)], fill=(212, 40, 30, 255))
    save(im, "listras")

def fachada_letreiro():
    w, h, sc = 3200, 200, 1; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    ctext(g, (w / 2, h / 2), "SECRETARIA DE TRÂNSITO DE BATIDÓPOLIS", font("oswald", 150), (200, 168, 110, 255)); save(im, "letreiro_dp")

def nome_rua():
    placa_ret("rua", 600, 160, (24, 112, 64, 255), (250, 250, 250, 255), [("AV. DO CINTO", 90)], border=(250, 250, 250, 255))

def todos():
    placa_ret("todos", 700, 220, (200, 22, 30, 255), (250, 250, 250, 255), [("TODOS OS", 74), ("SENTIDOS", 74)], border=(250, 250, 250, 255))

if __name__ == "__main__":
    pare(); por_favor(); blitz(); listras(); fachada_letreiro(); nome_rua(); todos()
    print(sorted(os.listdir(T)))
