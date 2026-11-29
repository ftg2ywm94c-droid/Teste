# Capa do V22 "O Exército Fantasma": quadro do próprio vídeo + textos Poppins (identidade da série).
# Uso: python3 v2/ep22/capa.py [quadro]   (rodar de projeto_videos3d/)
import glob, sys
from PIL import Image, ImageDraw, ImageFont
F = int(sys.argv[1]) if len(sys.argv) > 1 else 990
m = {int(p.split('/')[-1][:4]): p for p in glob.glob('v2/ep22/frames/F*/*.jpg')}
im = Image.open(m[F]).convert('RGB'); d = ImageDraw.Draw(im)
font = lambda s: ImageFont.truetype('fonts/Poppins-Bold.ttf', s)
INK, Y, W = (26, 18, 30), (255, 214, 10), (255, 255, 255)
def centered(txt, y, size, fill):
    f = font(size); w = d.textlength(txt, font=f)
    d.text(((1080 - w) / 2, y), txt, font=f, fill=fill, stroke_width=max(6, size // 14), stroke_fill=INK)
# selo
f = font(46); t = "HISTÓRIA REAL · 1945"; w = d.textlength(t, font=f)
d.rounded_rectangle(((1080 - w) / 2 - 34, 96, (1080 + w) / 2 + 34, 166), radius=35, fill=Y, outline=INK, width=4)
d.text(((1080 - w) / 2, 101), t, font=f, fill=INK)
centered("TANQUES DE", 1330, 120, W)
centered("BORRACHA", 1465, 160, Y)
centered("ENGANARAM OS ALEMÃES", 1665, 76, W)
im.save('thumbnails/22_exercito_fantasma_capa.jpg', quality=93)
print('capa do quadro', F, m[F])
