# texturas da Secretaria (C1): placar "DIAS SEM ACIDENTE", bandeira do Brasil na janela, cortina
import math
from PIL import Image, ImageDraw, ImageFont
D = "/home/user/Teste/projeto_videos3d/v2/calib_espinho/bl"
POP = "/home/user/Teste/teste_xavier/public/calib/Poppins-Bold.ttf"
def f(s, n=POP): return ImageFont.truetype(n, s)

# placar: moldura verde, faixa de título branca, painel branco com brasão e o número
W, H = 1200, 640
im = Image.new("RGBA", (W, H), (28, 128, 86, 255)); g = ImageDraw.Draw(im)
g.rectangle((0, 0, W, 150), fill=(20, 104, 70, 255))
g.text((W / 2, 78), "DIAS SEM ACIDENTE", font=f(92), fill=(250, 250, 244, 255), anchor="mm")
g.rounded_rectangle((40, 175, W - 40, H - 40), 18, fill=(244, 244, 238, 255), outline=(14, 80, 54, 255), width=10)
cx, cy = 230, 405  # brasão da secretaria
g.ellipse((cx - 140, cy - 140, cx + 140, cy + 140), fill=(30, 120, 80, 255), outline=(200, 168, 80, 255), width=14)
g.ellipse((cx - 95, cy - 95, cx + 95, cy + 95), fill=(244, 244, 238, 255))
g.text((cx, cy - 8), "STB", font=f(70), fill=(30, 120, 80, 255), anchor="mm")
g.text((cx, cy + 58), "BATIDÓPOLIS", font=f(22), fill=(30, 120, 80, 255), anchor="mm")
for i, d in enumerate("00"):   # contador: dois dígitos em caixas escuras
    x0 = 480 + i * 330
    g.rounded_rectangle((x0, 215, x0 + 290, H - 80), 16, fill=(26, 28, 30, 255))
    g.line((x0 + 8, (215 + H - 80) / 2, x0 + 282, (215 + H - 80) / 2), fill=(60, 62, 66, 255), width=6)
    g.text((x0 + 145, (215 + H - 80) / 2 + 6), d, font=f(330), fill=(250, 250, 244, 255), anchor="mm")
im.save(f"{D}/tex/placar_dsa.png")

# bandeira do Brasil pendurada na janela
W, H = 700, 490
im = Image.new("RGBA", (W, H), (0, 148, 64, 255)); g = ImageDraw.Draw(im)
g.polygon([(W / 2, 40), (W - 50, H / 2), (W / 2, H - 40), (50, H / 2)], fill=(254, 221, 0, 255))
g.ellipse((W / 2 - 125, H / 2 - 125, W / 2 + 125, H / 2 + 125), fill=(0, 39, 118, 255))
g.arc((W / 2 - 190, H / 2 - 40, W / 2 + 190, H / 2 + 330), 228, 312, fill=(250, 250, 250, 255), width=22)
im.save(f"{D}/tex/bandeira.png")

# cortina clara atrás do vidro (meia cortina com pregas + persiana no alto)
W, H = 256, 512
im = Image.new("RGBA", (W, H), (150, 160, 172, 255)); g = ImageDraw.Draw(im)
for y in range(0, 150, 12): g.rectangle((0, y, W, y + 8), fill=(222, 224, 222, 255))
for x in range(0, W, 16):
    c = 228 if (x // 16) % 2 else 206
    g.rectangle((x, 150, x + 16, H), fill=(c, c - 2, c - 6, 255))
g.rectangle((W // 2 - 4, 150, W // 2 + 4, H), fill=(120, 126, 134, 255))
im.save(f"{D}/tex/cortina.png")
print("ok")

# faixa xadrez e luminoso do táxi
im = Image.new("RGBA", (1200, 56), (20, 20, 20, 255)); g = ImageDraw.Draw(im)
for i in range(0, 1200, 28):
    for r in range(2):
        if (i // 28 + r) % 2 == 0: g.rectangle((i, r * 28, i + 28, r * 28 + 28), fill=(245, 245, 240, 255))
im.save(f"{D}/tex/xadrez.png")
im = Image.new("RGBA", (400, 140), (250, 246, 230, 255)); g = ImageDraw.Draw(im)
g.rectangle((0, 0, 399, 139), outline=(30, 30, 30, 255), width=8)
g.text((200, 74), "TÁXI", font=f(96), fill=(25, 25, 25, 255), anchor="mm")
im.save(f"{D}/tex/taxi.png")
