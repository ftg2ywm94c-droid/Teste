# Capa do V30 "O carteiro e a pedra": quadro da reviravolta (o palácio pronto) + texto Poppins.
# História real verificada: selo "HISTÓRIA DE FICÇÃO • FATOS REAIS". Uso: python3 v2/ep30/capa.py [quadro]   (rodar de projeto_videos3d/)
import glob, sys
from PIL import Image, ImageDraw, ImageFont
F = int(sys.argv[1]) if len(sys.argv) > 1 else 1460
m = {int(p.split('/')[-1][:4]): p for p in glob.glob('v2/ep30/frames/L*/*.jpg')}
im = Image.open(m[F]).convert('RGB'); d = ImageDraw.Draw(im)
font = lambda s: ImageFont.truetype('fonts/Poppins-Bold.ttf', s)
INK, Y, W = (26, 18, 30), (255, 214, 10), (255, 255, 255)
def centered(txt, y, size, fill):
    f = font(size); w = d.textlength(txt, font=f)
    assert w < 1000, (txt, w)
    d.text(((1080 - w) / 2, y), txt, font=f, fill=fill, stroke_width=max(6, size // 14), stroke_fill=INK)
f = font(34); t = "HISTÓRIA DE FICÇÃO • FATOS REAIS"; w = d.textlength(t, font=f)
d.rounded_rectangle(((1080 - w) / 2 - 34, 96, (1080 + w) / 2 + 34, 164), radius=34, fill=Y, outline=INK, width=4)
d.text(((1080 - w) / 2, 101), t, font=f, fill=INK)
centered("RIRAM DELE.", 1240, 130, W); centered("33 ANOS DEPOIS…", 1400, 120, Y)
im.save('thumbnails/30_carteiro_pedra_capa.jpg', quality=93)
print('capa do quadro', F, m[F])
