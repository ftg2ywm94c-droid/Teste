"""Tira o Rafael desenhado da imagem aprovada cena-palacio.webp (o boneco entra depois, articulado em 2.5D).
1) máscara do boneco: branco puro + traço preto + cabelo + laço, na caixa dele, buracos preenchidos, dilatada;
   mais a sombra dele no chão.
2) preenchimento por cópia de textura da própria imagem: acima da franja do tapete, copia ao longo da direção da
   borda do tapete (a borda é reta, então continua); no piso, copia da mesma fileira de lajotas (deslocamento lateral).
3) costura: mistura com borda macia + inpaint de 3 px só na emenda.
Saída: public/v4/palacio_limpo.png e public/v4/mascara_rafael.png"""
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
im = np.asarray(Image.open('public/v4/src/cena-palacio.webp').convert('RGB')).astype(np.float32)
H, W = im.shape[:2]
lum = im.mean(2); sat = im.max(2) - im.min(2)
X0, Y0, X1, Y1 = 320, 1140, 570, 1760           # caixa do boneco
box = np.zeros((H, W), bool); box[Y0:Y1, X0:X1] = True
branco = (lum > 232) & (sat < 18)
preto = lum < 60
verm = (im[..., 0] > 150) & (im[..., 1] < 70) & (im[..., 2] < 70)
cab = (im[..., 0] > 120) & (im[..., 0] < 190) & (im[..., 1] > 70) & (im[..., 1] < 130) & (im[..., 2] < 70) & (np.arange(H)[:, None] < 1300)
m = (branco | preto | verm | cab) & box
m = ndi.binary_closing(m, iterations=3)
m = ndi.binary_fill_holes(m)
lab, n = ndi.label(m); sz = ndi.sum(m, lab, range(1, n + 1))
m = np.isin(lab, [i + 1 for i, s in enumerate(sz) if s > 400])
m = ndi.binary_dilation(m, iterations=6)
# sombra do boneco no chão (faixa escura sob os pés, para a direita)
sh = np.zeros_like(m); cv2.fillPoly(sh.view(np.uint8), [np.array([[360, 1700], [560, 1700], [600, 1760], [380, 1770]])], 1)
m |= sh.astype(bool)
Image.fromarray((m * 255).astype(np.uint8)).save('public/v4/mascara_rafael.png')
# preenchimento: textura copiada + luz do entorno (mistura Poisson, cv2.seamlessClone): sem fantasma de silhueta
base = im.astype(np.uint8)
def clone(reg, dx, dy, base=None):
    base = res if base is None else base
    M = np.float32([[1, 0, dx], [0, 1, dy]])          # src(x,y) = im(x+dx, y+dy)
    src = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    ys, xs = np.nonzero(reg); c = (int((xs.min() + xs.max()) / 2), int((ys.min() + ys.max()) / 2))
    mk = np.zeros((H, W), np.uint8); mk[reg] = 255
    return cv2.seamlessClone(src, base, mk, c, cv2.NORMAL_CLONE)
FRANJA = 1572
# borda direita do tapete medida: (540,1040) -> (310,1560); direção "para cima" ao longo dela
d = np.array([540 - 310, 1040 - 1560], np.float32); d /= np.linalg.norm(d)
res = cv2.inpaint(base, m.astype(np.uint8), 9, cv2.INPAINT_TELEA)   # palpite liso: tira branco/preto das emendas
A = m & (np.arange(H)[:, None] < FRANJA)
B = m & ~A
res = clone(B, 250, 0)                       # piso primeiro (assim a emenda do tapete não puxa o preto das pernas)
# tapete/piso acima da franja: faixas de 90 px de cima para baixo; cada faixa copia o trecho logo acima dela ao longo
# da borda do tapete (130 px), já preenchido -> a borda e a estampa continuam sem trazer objetos do fundo
ys = np.nonzero(A.any(1))[0]
for y0 in range(ys.min(), ys.max() + 1, 90):
    band = A & (np.arange(H)[:, None] >= y0) & (np.arange(H)[:, None] < y0 + 90)
    if band.sum() < 50: continue
    res = clone(band, d[0] * 150, d[1] * 150)
res8 = res
Image.fromarray(res8).save('public/v4/palacio_limpo.png')
Image.fromarray(res8[1040:1820, 40:900]).save('/tmp/claude-0/s/981117855497/scratchpad/v4/limpo_crop.png')
print('pixels trocados', int(m.sum()))
