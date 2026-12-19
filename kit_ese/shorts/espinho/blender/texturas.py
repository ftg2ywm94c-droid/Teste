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
d.polygon(oct_(232), fill="#8a0814"); centered(d, (256, 262), "PARE", F(150), "#ffffff", 400)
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
plaque("porfavor.png", ["POR FAVOR"], 512, 248, "#ffd84a", "#1c2a6a", "#1c2a6a", 96)
plaque("blitz.png", ["BLITZ DO CINTO", "SECRETARIA DE TRÂNSITO"], 640, 360, "#f4f4f6", "#1c2a6a", "#1c2a6a", 66)
plaque("rua.png", ["AV. DO CINTO"], 512, 96, "#1f7a46", "#ffffff", "#ffffff", 52)
plaque("rua2.png", ["R. DA BATIDA"], 512, 96, "#1f7a46", "#ffffff", "#ffffff", 52)
plaque("taxi.png", ["TÁXI"], 256, 80, "#f6f3e6", "#1c1c20", None, 56)
plaque("placa_carro.png", ["BAT-0A00"], 256, 80, "#f2f2f2", "#1c1c20", "#2a4fa0", 40)
# friso da Secretaria: letras de metal sobre reboco
im = Image.new("RGB", (2048, 128), "#16b5a2"); d = ImageDraw.Draw(im); centered(d, (1024, 66), "SECRETARIA DE TRÂNSITO DE BATIDÓPOLIS", F(62), "#f4f2ec", 1960); save(im, "friso.png")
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
for i in range(0, 256, 32): d.rectangle((i, 0, i + 12, 384), fill="#e4e1dc")
save(im, "cortina.png")
im = Image.new("RGB", (280, 200), "#1f9a4a"); d = ImageDraw.Draw(im); d.polygon([(140, 18), (262, 100), (140, 182), (18, 100)], fill="#f5d22e"); d.ellipse((96, 56, 184, 144), fill="#26408f")
d.arc((90, 70, 190, 170), 200, 330, fill="#ffffff", width=6); save(im, "bandeira.png")
# janela iluminada de escritório (arranha-céu) e vidro de fachada
im = Image.new("RGB", (256, 256), "#8ea6c8"); d = ImageDraw.Draw(im); r = random.Random(2)
for y in range(0, 256, 32):
    for x in range(0, 256, 32):
        c = r.choice(["#7f98bf", "#9cb3d6", "#6e88b0", "#a8bddc"]); d.rectangle((x + 2, y + 4, x + 29, y + 26), fill=c)
save(im, "torre_vidro.png")

# ===== calibração completa (60 s) =====
# placar gigante: cabeçalho e números (o número é trocado no three.js por quadro)
im = Image.new("RGB", (1024, 200), "#1f6e45"); d = ImageDraw.Draw(im); d.rectangle((8, 8, 1015, 191), outline="#f3d34a", width=8)
centered(d, (512, 102), "DIAS SEM BATIDA", F(120), "#ffffff", 960); save(im, "placar_topo.png")
for n in ("0", "1", "15", "30"):
    im = Image.new("RGB", (512, 384), "#16181a"); d = ImageDraw.Draw(im)
    for x in range(8, 512, 16):
        for y in range(8, 384, 16): d.ellipse((x - 2, y - 2, x + 2, y + 2), fill="#24282a")
    centered(d, (256, 200), n, F(300), "#ffd23a", 470); save(im, "placar_%s.png" % n)
# placas da rua e das lojas
im = Image.new("RGB", (400, 512), "#ffffff"); d = ImageDraw.Draw(im); d.rectangle((6, 6, 393, 505), outline="#1c1c20", width=10)
centered(d, (200, 96), "VELOCIDADE", F(52), "#1c1c20", 360); centered(d, (200, 150), "MÁXIMA", F(52), "#1c1c20", 360)
d.ellipse((50, 190, 350, 490), fill="#d4202a"); d.ellipse((92, 232, 308, 448), fill="#ffffff"); centered(d, (200, 345), "30", F(130), "#1c1c20"); save(im, "limite30.png")
plaque("padaria.png", ["PADARIA PÃO QUENTE"], 1024, 160, "#f6e2b4", "#7a3a14", "#7a3a14", 80)
plaque("farmacia.png", ["FARMÁCIA 24 HORAS"], 1024, 160, "#1f8a5a", "#ffffff", "#ffffff", 80)
plaque("autopecas.png", ["AUTO PEÇAS DO BETO"], 1024, 160, "#e3e7ee", "#c4161c", "#c4161c", 80)
plaque("fechado.png", ["FECHADO"], 512, 160, "#c4161c", "#ffffff", "#ffffff", 90)
plaque("outdoor.png", ["OFICINA DO ZÉ", "VOCÊS BATEM, A GENTE SORRI"], 1536, 512, "#ffd23a", "#1c1c20", "#1c1c20", 150)
plaque("caixa_espinhos.png", ["ESPINHOS DE AÇO", "500 UNIDADES", "FRÁGIL? NÃO."], 768, 512, "#c89a5c", "#3a2412", None, 92)
plaque("cartaz_meta.png", ["META DO MÊS:", "ZERO BATIDAS"], 512, 384, "#ffffff", "#c4161c", "#c4161c", 70)
plaque("protesto1.png", ["TIRA O ESPINHO!"], 512, 256, "#ffffff", "#c4161c", None, 70)
plaque("protesto2.png", ["LOUCO!"], 512, 256, "#f6e27a", "#1c1c20", None, 110)
plaque("imprensa.png", ["TV BATIDÓPOLIS"], 512, 128, "#2d6fb0", "#ffffff", None, 62)
# tela do celular: mensagens chegando (4 estados; rodada 2: balões grandes, nome em cor, faixa de notificação)
MSGS = [("Mãe", "cadê você??", "#ffb347"), ("Chefe", "RESPONDE!", "#ff6b6b"), ("Grupo", "47 mensagens", "#7ee081")]
for k in range(4):
    im = Image.new("RGB", (360, 720), "#0e1520"); d = ImageDraw.Draw(im); centered(d, (180, 70), "08:30", F(72), "#ffffff")
    if k: d.rounded_rectangle((14, 128, 346, 168), 14, fill="#2f6fd6"); centered(d, (180, 148), ["", "1 nova mensagem", "2 novas mensagens", "47 novas mensagens"][k], F(24), "#ffffff", 320)
    for i, (who, txt, col) in enumerate(MSGS[:min(k, 3)]):
        y = 190 + i * 168; d.rounded_rectangle((14, y, 346, y + 150), 26, fill="#22303f", outline=col, width=5)
        centered(d, (180, y + 42), who, F(34), col, 320); centered(d, (180, y + 102), txt, F(38), "#ffffff", 320)
    save(im, "celular_%d.png" % k)
# velocímetro (ponteiro no 30) e mostrador de painel
im = Image.new("RGB", (512, 512), "#0c0e12"); d = ImageDraw.Draw(im); d.ellipse((16, 16, 496, 496), outline="#3a4048", width=10)
for i in range(0, 13):
    a = math.radians(225 - i * 22.5); x0, y0 = 256 + 200 * math.cos(a), 256 - 200 * math.sin(a); x1, y1 = 256 + 230 * math.cos(a), 256 - 230 * math.sin(a)
    d.line((x0, y0, x1, y1), fill="#ffffff", width=6); centered(d, (256 + 165 * math.cos(a), 256 - 165 * math.sin(a)), str(i * 20), F(30), "#dfe6ee")
a = math.radians(225 - 1.5 * 22.5); d.line((256, 256, 256 + 190 * math.cos(a), 256 - 190 * math.sin(a)), fill="#ff4a2a", width=10); d.ellipse((236, 236, 276, 276), fill="#ff4a2a")
centered(d, (256, 380), "km/h", F(34), "#9fb0c0"); save(im, "velocimetro.png")
# asfalto claro (cinza quente da referência): a foto CC0 do Poly Haven clareada
_src = os.path.join(OUT, "..", "asphalt_02_col_1k.jpg")
if os.path.exists(_src):
    import numpy as np
    a = np.asarray(Image.open(_src).convert("RGB")).astype(float) / 255; a = np.clip(a * 1.45 + 0.03, 0, 1)
    Image.fromarray((a * 255).astype("uint8")).save(os.path.join(OUT, "..", "asphalt_02_col_claro.jpg"), quality=92); print("ok asfalto claro")
# teia de aranha (fundo transparente) sobre o número do placar
im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy = 60, 60
for k in range(9):
    a = math.radians(k * 11.25); d.line((cx, cy, cx + 600 * math.cos(a), cy + 600 * math.sin(a)), fill=(240, 240, 245, 230), width=3)
for r in range(40, 520, 46):
    pts = [(cx + r * math.cos(math.radians(k * 11.25)), cy + r * math.sin(math.radians(k * 11.25))) for k in range(9)]
    d.line(pts, fill=(240, 240, 245, 210), width=2)
im.save(os.path.join(OUT, "teia.png")); print("ok teia.png")
# tijolo aparente laranja (prédio atrás da Secretaria, como na referência): fiadas alternadas, argamassa clara, tom variando por tijolo
import random as _r
_g = _r.Random(4); im = Image.new("RGB", (512, 512), "#e6d8c4"); d = ImageDraw.Draw(im); bh, bw = 32, 96
for row in range(512 // bh):
    off = (bw // 2) * (row % 2)
    for k in range(-1, 512 // bw + 1):
        x = k * bw + off; t = _g.uniform(-18, 18)
        c = (int(150 + t), int(74 + t * 0.6), int(50 + t * 0.4))
        d.rectangle((x + 3, row * bh + 3, x + bw - 3, row * bh + bh - 3), fill=c)
save(im, "tijolo.png")
