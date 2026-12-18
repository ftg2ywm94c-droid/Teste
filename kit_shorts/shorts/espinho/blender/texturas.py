# Espinho · texturas com texto do cenário (PIL), usadas pelo cenario.py no Blender. Todo texto em português.
#   python3 shorts/espinho/blender/texturas.py   →  public/tex/espinho/*.png
import math, os, random
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "..", "public", "tex", "espinho"); os.makedirs(OUT, exist_ok=True)
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
F = lambda px, f=B: ImageFont.truetype(f, px)
def fit(d, text, font, maxw):
    px = font.size
    while d.textlength(text, font=font) > maxw and px > 8: px -= 2; font = ImageFont.truetype(font.path, px)
    return font
def centered(d, xy, text, font, fill, maxw=None):
    if maxw: font = fit(d, text, font, maxw)
    d.text(xy, text, font=font, fill=fill, anchor="mm")
def save(im, n): im.save(os.path.join(OUT, n)); print("ok", n)

# PARE: frente com borda branca (o recorte em octógono é a própria malha)
im = Image.new("RGB", (512, 512), "#f2f0ee"); d = ImageDraw.Draw(im)
oct_ = lambda r: [(256 + r * math.cos(math.pi / 8 + i * math.pi / 4), 256 + r * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
d.polygon(oct_(232), fill="#c8101f"); centered(d, (256, 262), "PARE", F(150), "#ffffff", 400)
for y in (62, 450): d.ellipse((248, y - 8, 264, y + 8), fill="#b9bcc2")
save(im, "pare.png")
# placas retangulares
def plaque(n, lines, w, h, bg, fg, border=None, px=None, font=B, jitter=False):
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
    if border: d.rectangle((h * .05, h * .05, w - h * .05, h - h * .05), outline=border, width=int(h * .05))
    px = px or int(h * .5)
    for i, l in enumerate(lines):
        centered(d, (w / 2, h / 2 + (i - (len(lines) - 1) / 2) * px * 1.12), l, F(px, font), fg, w * .88)
    if jitter:  # tinta escorrendo (escrito à mão)
        r = random.Random(4)
        for _ in range(7): x = r.uniform(w * .22, w * .78); d.line((x, h * .62, x + 1, h * r.uniform(.7, .9)), fill=fg, width=4)
    save(im, n)
plaque("todos.png", ["TODOS OS SENTIDOS"], 512, 120, "#c8202a", "#ffffff", "#ffffff", 50)
plaque("porfavor.png", ["POR FAVOR"], 512, 248, "#efd58e", "#c4161c", None, 92, SERIF, True)
plaque("blitz.png", ["BLITZ DO CINTO", "SECRETARIA DE TRÂNSITO"], 640, 360, "#f4f4f6", "#1c2a6a", "#1c2a6a", 66)
plaque("rua.png", ["AV. DO CINTO"], 512, 96, "#1f7a46", "#ffffff", "#ffffff", 52)
plaque("rua2.png", ["R. DA BATIDA"], 512, 96, "#1f7a46", "#ffffff", "#ffffff", 52)
plaque("taxi.png", ["TÁXI"], 256, 80, "#f6f3e6", "#1c1c20", None, 56)
plaque("placa_carro.png", ["BAT-0A00"], 256, 80, "#f2f2f2", "#1c1c20", "#2a4fa0", 40)
# friso da Secretaria: letras de metal sobre reboco
im = Image.new("RGB", (2048, 128), "#ebe6dc"); d = ImageDraw.Draw(im); centered(d, (1024, 66), "SECRETARIA DE TRÂNSITO DE BATIDÓPOLIS", F(62), "#3b3a3c", 1960); save(im, "friso.png")
# placar
im = Image.new("RGB", (512, 320), "#f3f1ea"); d = ImageDraw.Draw(im)
d.rectangle((0, 0, 511, 319), outline="#1f6e45", width=22); d.rectangle((22, 22, 490, 92), fill="#1f6e45")
centered(d, (256, 58), "DIAS SEM ACIDENTE", F(40), "#ffffff", 450); d.rectangle((150, 112, 362, 282), fill="#202224")
centered(d, (256, 200), "00", F(150), "#ff3a2a"); centered(d, (82, 150), "ÚLTIMO:", F(24), "#2b2b2b"); centered(d, (82, 186), "ONTEM", F(24), "#2b2b2b")
centered(d, (432, 150), "RECORDE:", F(24), "#2b2b2b"); centered(d, (432, 190), "2", F(30), "#2b2b2b"); save(im, "placar.png")
# xadrez do táxi e listras da barreira
im = Image.new("RGB", (512, 64), "#f4f4f2"); d = ImageDraw.Draw(im)
for i in range(32):
    for j in range(4):
        if (i + j) % 2: d.rectangle((i * 16, j * 16, i * 16 + 15, j * 16 + 15), fill="#1c1c20")
save(im, "xadrez.png")
im = Image.new("RGB", (512, 64), "#f6f4f2"); d = ImageDraw.Draw(im)
for i in range(-2, 16): d.polygon([(i * 40, 64), (i * 40 + 20, 64), (i * 40 + 44, 0), (i * 40 + 24, 0)], fill="#d4282c")
save(im, "barreira.png")
# cortina da janela e bandeira do Brasil
im = Image.new("RGB", (256, 384), "#f6f4f0"); d = ImageDraw.Draw(im)
for i in range(0, 256, 12): d.rectangle((i, 0, i + 5, 384), fill="#dedbd6")
save(im, "cortina.png")
im = Image.new("RGB", (280, 200), "#1f9a4a"); d = ImageDraw.Draw(im); d.polygon([(140, 18), (262, 100), (140, 182), (18, 100)], fill="#f5d22e"); d.ellipse((96, 56, 184, 144), fill="#26408f")
d.arc((90, 70, 190, 170), 200, 330, fill="#ffffff", width=6); save(im, "bandeira.png")
# janela iluminada de escritório (arranha-céu) e vidro de fachada
im = Image.new("RGB", (256, 256), "#8ea6c8"); d = ImageDraw.Draw(im); r = random.Random(2)
for y in range(0, 256, 32):
    for x in range(0, 256, 32):
        c = r.choice(["#7f98bf", "#9cb3d6", "#6e88b0", "#a8bddc"]); d.rectangle((x + 2, y + 4, x + 29, y + 26), fill=c)
save(im, "torre_vidro.png")
