# C1 v4 (NÃO POSTAR): texturas extras do cenário (toldos, letreiros de loja, cartaz com piada, marca de pneu, remendo).
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, os
D = os.path.dirname(os.path.abspath(__file__)); T = D + "/tex"
F = lambda n, s: ImageFont.truetype({"bebas": D + "/fonts/BebasNeue-Regular.ttf", "marker": D + "/fonts/PermanentMarker-Regular.ttf",
     "oswald": D + "/fonts/Oswald.ttf", "pop": "/home/user/Teste/teste_xavier/public/calib/Poppins-Bold.ttf"}[n], s)
def toldo(n, c1, c2):
    im = Image.new("RGBA", (1024, 256), c1); g = ImageDraw.Draw(im)
    for x in range(0, 1024, 128): g.rectangle([x + 64, 0, x + 127, 255], fill=c2)
    for x in range(0, 1024, 64): g.pieslice([x, 200, x + 64, 290], 180, 360, fill=(0, 0, 0, 0))
    im.save(f"{T}/{n}.png")
toldo("toldo_vermelho", (214, 40, 40, 255), (246, 242, 236, 255)); toldo("toldo_verde", (34, 120, 72, 255), (240, 236, 220, 255))
def letreiro(n, txt, sub, bg, fg, w=1600, h=360):
    im = Image.new("RGBA", (w, h), bg); g = ImageDraw.Draw(im); g.rectangle([8, 8, w - 9, h - 9], outline=fg, width=10)
    g.text((w / 2, h * 0.42), txt, font=F("bebas", int(h * 0.55)), fill=fg, anchor="mm")
    if sub: g.text((w / 2, h * 0.82), sub, font=F("pop", int(h * 0.13)), fill=fg, anchor="mm")
    im.save(f"{T}/{n}.png")
letreiro("loja_pizza", "PIZZARIA DO TONHO", "ENTREGA EM 30 MIN OU A PIZZA É SUA", (250, 244, 226, 255), (180, 28, 28, 255))
letreiro("loja_autoescola", "AUTOESCOLA BATIDÓPOLIS", "3ª REPROVAÇÃO? A 4ª É GRÁTIS!", (30, 60, 140, 255), (255, 214, 40, 255))
# cartaz colado (lambe-lambe) com piada
im = Image.new("RGBA", (600, 800), (250, 246, 232, 255)); g = ImageDraw.Draw(im)
g.text((300, 90), "PROCURA-SE", font=F("bebas", 150), fill=(170, 20, 20, 255), anchor="mm")
g.text((300, 260), "MOTORISTA", font=F("bebas", 110), fill=(30, 30, 30, 255), anchor="mm")
g.text((300, 370), "QUE USE CINTO", font=F("bebas", 96), fill=(30, 30, 30, 255), anchor="mm")
g.rectangle([60, 450, 540, 620], outline=(30, 30, 30, 255), width=6); g.text((300, 535), "?", font=F("bebas", 160), fill=(30, 30, 30, 255), anchor="mm")
g.text((300, 700), "RECOMPENSA: R$ 5", font=F("marker", 54), fill=(170, 20, 20, 255), anchor="mm")
r = random.Random(4)
for _ in range(1800):
    x, y = r.randint(0, 599), r.randint(0, 799); g.point((x, y), fill=(200, 190, 170, 255))
im.save(f"{T}/cartaz.png")
# marca de pneu (freada) com alfa
im = Image.new("RGBA", (256, 2048), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
for x0 in (40, 160):
    for i in range(0, 2048, 4):
        a = int(150 * min(1, i / 600) * (0.75 + 0.25 * r.random())); g.rectangle([x0, i, x0 + 56, i + 4], fill=(18, 18, 18, a))
im.filter(ImageFilter.GaussianBlur(3)).save(f"{T}/pneu.png")
print("ok")
