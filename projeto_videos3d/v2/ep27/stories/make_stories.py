import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

FR = "/home/user/Teste/projeto_videos3d/v2/ep27/frames/"
FONT = "/home/user/Teste/projeto_videos3d/fonts/Poppins-Bold.ttf"
OUT = sys.argv[1]
Y = (255, 204, 0)
W = (255, 255, 255)


def f(s):
    return ImageFont.truetype(FONT, s)


def frame(lot, n, dim=0.85):
    im = Image.open(f"{FR}{lot}/{n:04d}.jpg").convert("RGB")
    return ImageEnhance.Brightness(im).enhance(dim)


def grad(im, y0, y1, a=200):
    """dark band behind text, soft edges"""
    ov = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(ov)
    for y in range(y0 - 160, y1 + 160):
        if y < 0 or y >= im.height:
            continue
        k = 1.0
        if y < y0:
            k = (y - (y0 - 160)) / 160
        elif y > y1:
            k = ((y1 + 160) - y) / 160
        d.line([(0, y), (im.width, y)], fill=int(a * k))
    black = Image.new("RGB", im.size, (0, 0, 0))
    return Image.composite(black, im, ov)


def lines(im, y, rows):
    """rows: list of (text, size, color). centered, with shadow."""
    d = ImageDraw.Draw(im)
    for text, size, col in rows:
        fo = f(size)
        w = d.textlength(text, font=fo)
        x = (im.width - w) / 2
        d.text((x + 4, y + 5), text, font=fo, fill=(0, 0, 0))
        d.text((x, y), text, font=fo, fill=col, stroke_width=3, stroke_fill=(0, 0, 0))
        y += int(size * 1.22)
    return y


def pill(im, y, text, size=34):
    d = ImageDraw.Draw(im)
    fo = f(size)
    w = d.textlength(text, font=fo)
    x0 = (im.width - w) / 2 - 26
    d.rounded_rectangle([x0, y, x0 + w + 52, y + size + 30], radius=(size + 30) // 2, fill=Y)
    d.text((x0 + 26, y + 10), text, font=fo, fill=(15, 15, 15))


def handle(im):
    d = ImageDraw.Draw(im)
    fo = f(34)
    t = "@eselab.3d"
    w = d.textlength(t, font=fo)
    d.text(((im.width - w) / 2, 1530), t, font=fo, fill=W, stroke_width=2, stroke_fill=(0, 0, 0))


# 1 - estrada vazia
im = grad(frame("L1_gancho", 90), 620, 1120)
pill(im, 300, "HISTÓRIA DE FICÇÃO")
lines(im, 640, [("1:10 DA MANHÃ.", 104, Y), ("Estrada vazia.", 76, W), ("Só você", 76, W), ("e a voz do GPS.", 76, W)])
handle(im); im.save(f"{OUT}/story1.jpg", quality=93)

# 2 - GPS manda virar
im = grad(frame("L1_gancho", 30, 0.95), 1150, 1450)
lines(im, 1150, [("Ele manda virar", 80, W), ("ONDE NÃO TEM RUA.", 88, Y)])
im.save(f"{OUT}/story2.jpg", quality=93)

# 3 - vire agora
im = grad(frame("L4_carro", 1250, 0.95), 1300, 1500)
lines(im, 1290, [("Você passa reto.", 78, W), ("ELE INSISTE.", 96, Y)])
im.save(f"{OUT}/story3.jpg", quality=93)

# 4 - carro parado
im = grad(frame("L5_escolha", 1440, 0.9), 380, 720)
lines(im, 380, [("E lá na frente…", 80, W), ("UM CARRO PARADO", 88, Y), ("ACENDE OS FARÓIS.", 88, Y)])
im.save(f"{OUT}/story4.jpg", quality=93)

# 5 - chamada
bg = frame("L3_placa", 1000, 0.7).filter(ImageFilter.GaussianBlur(10))
im = grad(bg, 480, 1380, 170)
pill(im, 300, "HISTÓRIA DE FICÇÃO")
y = lines(im, 520, [("SE O GPS MANDAR", 84, W), ("VIRAR ONDE", 84, W), ("NÃO TEM RUA…", 84, W)])
y = lines(im, y + 40, [("VOCÊ VIRARIA?", 104, Y)])
y = lines(im, y + 60, [("ESTREIA AMANHÃ", 72, W), ("ÀS 10H", 120, Y)])
handle(im); im.save(f"{OUT}/story5.jpg", quality=93)
