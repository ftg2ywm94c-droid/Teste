# Capa do V27 "Vire à direita": quadro do próprio vídeo + textos Poppins (identidade do canal: amarelo, "história de ficção").
# Uso: python3 v2/ep27/capa.py [quadro]   (rodar de projeto_videos3d/)
import glob, sys
from PIL import Image, ImageDraw, ImageFont
F = int(sys.argv[1]) if len(sys.argv) > 1 else 1250
m = {int(p.split('/')[-1][:4]): p for p in glob.glob('v2/ep27/frames/L*/*.jpg')}
im = Image.open(m[F]).convert('RGB'); d = ImageDraw.Draw(im)
font = lambda s: ImageFont.truetype('fonts/Poppins-Bold.ttf', s)
INK, Y, W = (26, 18, 30), (255, 214, 10), (255, 255, 255)
def centered(txt, y, size, fill):
    f = font(size); w = d.textlength(txt, font=f)
    assert w < 1000, (txt, w)
    d.text(((1080 - w) / 2, y), txt, font=f, fill=fill, stroke_width=max(6, size // 14), stroke_fill=INK)
f = font(42); t = "HISTÓRIA DE FICÇÃO"; w = d.textlength(t, font=f)
d.rounded_rectangle(((1080 - w) / 2 - 34, 96, (1080 + w) / 2 + 34, 164), radius=34, fill=Y, outline=INK, width=4)
d.text(((1080 - w) / 2, 101), t, font=f, fill=INK)
centered("VIRE AGORA", 1330, 150, Y)
centered("ONDE NÃO TEM RUA", 1500, 80, W)
centered("VOCÊ VIRARIA?", 1630, 84, W)
im.save('thumbnails/27_gps_capa.jpg', quality=93)
print('capa do quadro', F, m[F])
