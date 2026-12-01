# Capa do V24 "The Milkman's Watch": quadro do próprio vídeo + textos Poppins (identidade da série).
# Uso: python3 v2/ep24/capa.py [quadro]   (rodar de projeto_videos3d/)
import glob, sys
from PIL import Image, ImageDraw, ImageFont
F = int(sys.argv[1]) if len(sys.argv) > 1 else 690
m = {int(p.split('/')[-1][:4]): p for p in glob.glob('v2/ep24/frames/C*/*.jpg')}
im = Image.open(m[F]).convert('RGB'); d = ImageDraw.Draw(im)
font = lambda s: ImageFont.truetype('fonts/Poppins-Bold.ttf', s)
INK, Y, W = (26, 18, 30), (255, 214, 10), (255, 255, 255)
def centered(txt, y, size, fill):
    f = font(size); w = d.textlength(txt, font=f)
    d.text(((1080 - w) / 2, y), txt, font=f, fill=fill, stroke_width=max(6, size // 14), stroke_fill=INK)
f = font(44); t = "FICTIONAL STORY · REAL EVENTS"; w = d.textlength(t, font=f)
d.rounded_rectangle(((1080 - w) / 2 - 34, 96, (1080 + w) / 2 + 34, 166), radius=35, fill=Y, outline=INK, width=4)
d.text(((1080 - w) / 2, 102), t, font=f, fill=INK)
centered("A BORROWED WATCH", 1330, 100, W)
centered("14 DIED", 1450, 170, Y)
centered("1853", 1665, 90, W)
im.save('thumbnails/24_relogio_capa.jpg', quality=93)
print('capa do quadro', F, m[F])
