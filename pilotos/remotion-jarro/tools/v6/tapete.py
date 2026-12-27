"""Reconstrói a borda do tapete onde estava o Rafael embutido (faixa que ficou macia na limpeza).
Cópia com perspectiva certa: cada pixel do alvo vira ponto do piso (mesma geometria do corredor), anda D metros ao longo
da borda do tapete para o fundo, onde a borda está nítida, e volta para a imagem. Textura do próprio palácio, sem
desenho novo. Saída: public/v6/palacio_limpo.png (a v4 fica como estava)."""
import numpy as np, os
from PIL import Image
from scipy import ndimage as ndi
W, H = 1152, 2048; FOVV = 55.0; f = (H / 2) / np.tan(np.radians(FOVV / 2)); cx0, cy0 = W / 2, H / 2; VP = (680.0, 600.0); h = 3.3
def dcam(u, v): return np.stack([(u - cx0) / f, -(v - cy0) / f, -np.ones_like(u)], -1)
n = dcam(np.array(VP[0]), np.array(VP[1])); n = n / np.linalg.norm(n)
Zc = -n; U = np.array([0, 1.0, 0]) - n[1] * n; U /= np.linalg.norm(U); Xc = np.cross(U, Zc); R = np.stack([Xc, U, Zc])
cam = np.array([0, h, 0.0])
def piso(u, v):
    d = dcam(np.asarray(u, float), np.asarray(v, float)) @ R.T; t = -h / d[..., 1]; return cam + t[..., None] * d
def imagem(P):
    c = (P - cam) @ R                        # mundo -> câmera (mundo = R·c, então c = Rᵀ·mundo)
    return cx0 + f * c[..., 0] / -c[..., 2], cy0 - f * c[..., 1] / -c[..., 2]
src = np.asarray(Image.open('public/v4/palacio_limpo.png').convert('RGB')).astype(np.float32)
# borda do tapete medida na parte nítida: (550,1000) e o canto da franja (300,1560)
e0, e1 = piso(550, 1000), piso(300, 1560); de = (e1 - e0); de[1] = 0; L = np.linalg.norm(de); de /= L
nl = np.array([-de[2], 0, de[0]])            # normal no piso (lado do chão +)
if (piso(700, 1300) - e0) @ nl < 0: nl = -nl
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
P = piso(X, Y); lat = (P - e0) @ nl; lon = (P - e0) @ de
yA, yB = 1215, 1542
alvo = (Y >= yA) & (Y <= yB) & (lat > -0.55) & (lat < 0.95)
D = (piso(300, yB) - piso(300, 1225)) @ de + 0.05      # passo para o fundo: a linha mais baixa copia da última nítida
Ps = P - D * de[None, None, :]
us, vs = imagem(Ps)
cop = np.stack([ndi.map_coordinates(src[..., k], [vs, us], order=3, mode='nearest') for k in range(3)], -1)
# mistura macia nas bordas da faixa (0,12 m nas laterais, 18 px em cima/baixo)
w = np.clip((lat + 0.55) / 0.12, 0, 1) * np.clip((0.95 - lat) / 0.2, 0, 1) * np.clip((Y - yA) / 35, 0, 1) * np.clip((yB - Y) / 18, 0, 1)
w = np.where(alvo, w, 0)[..., None]
# casa o brilho médio local (a luz muda do fundo para a frente)
out = src * (1 - w) + cop * w
os.makedirs('public/v6', exist_ok=True)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save('public/v6/palacio_limpo.png')
print('D = %.2f m; fonte y %.0f–%.0f' % (D, vs[alvo].min(), vs[alvo].max()))
