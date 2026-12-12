"""Banner do canal E se...? (2560x1440) em tom vermelho, com pedido de inscrição.
Fundo: 5 quadros dos próprios vídeos (Vendaval, Último Ônibus, Bastões (cobrador), Jogador 2, Bastões (bastão)).
Texto todo dentro da área segura do YouTube (1546x423 no centro), visível em TV, PC e celular.
Uso: python3 canal_br/banner_vermelho.py   (gera canal_br/banner_2560x1440.jpg)
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import numpy as np, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 2560, 1440
SRC = ['thumbnails/_14_base/base.png', 'thumbnails/_13_base/base.png',
       'canal_br/_fontes/ep23_0500.jpg', 'thumbnails/_18_base/base.png',
       'canal_br/_fontes/ep23_0900.jpg']
FONT = os.path.join(R, 'fonts/Poppins-Bold.ttf')
f = lambda s: ImageFont.truetype(FONT, s)

# fundo: painéis com gradação vermelha (sombra vinho -> luz vermelho vivo)
pw = W // len(SRC)
bg = Image.new('RGB', (W, H))
for i, p in enumerate(SRC):
    im = Image.open(os.path.join(R, p)).convert('RGB')
    s = H / im.height
    im = im.resize((round(im.width * s), H), Image.LANCZOS)
    x0 = (im.width - pw) // 2
    bg.paste(im.crop((x0, 0, x0 + pw, H)), (i * pw, 0))
a = np.asarray(bg).astype(np.float32) / 255
lum = (a @ np.array([0.30, 0.55, 0.15], np.float32))[..., None]
dark, mid, hi = np.array([0.10, 0.01, 0.02]), np.array([0.78, 0.06, 0.08]), np.array([1.0, 0.72, 0.62])
t = np.clip(lum * 1.25, 0, 1)
duo = np.where(t < 0.6, dark + (mid - dark) * (t / 0.6), mid + (hi - mid) * ((t - 0.6) / 0.4))
out = duo * 0.82 + a * np.array([1.0, 0.25, 0.25]) * 0.18
# vinheta + faixa central escura para o texto ler bem
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = 1 - 0.55 * np.clip(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2, 0, 1)
band = 1 - 0.62 * np.exp(-((yy - H / 2) / 260) ** 2) * np.exp(-((xx - W / 2) / 1150) ** 4)
out = np.clip(out * vig[..., None] * band[..., None], 0, 1)
img = Image.fromarray((out * 255).astype(np.uint8))
d = ImageDraw.Draw(img)
for i in range(1, len(SRC)):  # divisórias finas entre os painéis
    d.rectangle((i * pw - 3, 0, i * pw + 3, H), fill=(25, 0, 4))

def text_c(y, s, font, fill, stroke=0, sc=(30, 0, 5), shadow=True):
    w = d.textlength(s, font=font)
    x = (W - w) / 2
    if shadow:
        sh = Image.new('L', (W, H), 0)
        ImageDraw.Draw(sh).text((x + 8, y + 12), s, font=font, fill=200, stroke_width=stroke)
        img.paste((10, 0, 2), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
    d.text((x, y), s, font=font, fill=fill, stroke_width=stroke, stroke_fill=sc)
    return x, w

# área segura: x 507..2053, y 508..931
text_c(500, 'E SE...?', f(190), (255, 255, 255), stroke=8)
text_c(722, 'histórias de suspense em 3D  ·  no final, você decide', f(48), (255, 228, 222), stroke=3)

# botão INSCREVA-SE (amarelo da identidade) com sino desenhado
lab, fb = 'INSCREVA-SE', f(64)
tw = d.textlength(lab, font=fb)
bell = 70
bw, bh = tw + bell + 110, 112
bx, by = (W - bw) / 2, 812
sh = Image.new('L', (W, H), 0)
ImageDraw.Draw(sh).rounded_rectangle((bx + 6, by + 12, bx + bw + 6, by + bh + 12), bh / 2, fill=210)
img.paste((10, 0, 2), (0, 0), sh.filter(ImageFilter.GaussianBlur(12)))
d.rounded_rectangle((bx, by, bx + bw, by + bh), bh / 2, fill=(255, 210, 0), outline=(30, 0, 5), width=6)
cx, cy = bx + 50 + bell / 2, by + bh / 2 - 4   # sino
ink = (150, 0, 14)
d.pieslice((cx - 26, cy - 30, cx + 26, cy + 22), 180, 360, fill=ink)
d.polygon([(cx - 26, cy - 4), (cx + 26, cy - 4), (cx + 34, cy + 22), (cx - 34, cy + 22)], fill=ink)
d.ellipse((cx - 9, cy + 20, cx + 9, cy + 36), fill=ink)
d.ellipse((cx - 6, cy - 40, cx + 6, cy - 28), fill=ink)
d.text((bx + 50 + bell + 26, by + bh / 2), lab, font=fb, fill=ink, anchor='lm')
img.save(os.path.join(R, 'canal_br/banner_2560x1440.jpg'), quality=93)
# prévia com a área segura marcada (só conferência, não subir)
pv = img.copy(); ImageDraw.Draw(pv).rectangle((507, 508, 2053, 931), outline=(0, 255, 0), width=4)
pv.resize((1280, 720)).save(os.path.join(R, 'canal_br/_previa_area_segura.jpg'), quality=85)
