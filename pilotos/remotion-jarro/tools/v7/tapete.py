"""v7: reconstrução do chão onde estava o Rafael embutido, sem a faixa esticada da v6.
- tapete (lado do tapete da borda, acima da franja): igual à v6, cópia em perspectiva 3,7 m ao longo da borda.
- piso (todo o resto da área que era o Rafael + sombra): cópia em perspectiva do piso NA MESMA PROFUNDIDADE, 1,5 m para a
  direita (fora da área limpa), então a textura do piso não estica (mesma escala, mesmas juntas em perspectiva).
  Só acima da franja do tapete (y < 1550), onde ficava a faixa esticada.
Saída: public/v7/palacio_limpo.png"""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
exec(open('tools/v6/tapete.py').read().split('src = ')[0])
src = np.asarray(Image.open('public/v4/palacio_limpo.png').convert('RGB')).astype(np.float32)
e0, e1 = piso(550, 1000), piso(300, 1560); de = e1 - e0; de[1] = 0; de /= np.linalg.norm(de)
nl = np.array([-de[2], 0, de[0]])
if (piso(700, 1300) - e0) @ nl < 0: nl = -nl
Y, X = np.mgrid[0:H, 0:W].astype(np.float32); P = piso(X, Y); lat = (P - e0) @ nl
amostra = lambda Ps: np.stack([ndi.map_coordinates(src[..., k], [imagem(Ps)[1], imagem(Ps)[0]], order=3, mode='nearest') for k in range(3)], -1)
# tapete
yA, yB = 1215, 1542
D = (piso(300, yB) - piso(300, 1225)) @ de + 0.05
cop_t = amostra(P - D * de[None, None, :])
w_t = np.clip((lat + 0.55) / 0.12, 0, 1) * np.clip((0.06 - lat) / 0.08, 0, 1) * np.clip((Y - yA) / 35, 0, 1) * np.clip((yB - Y) / 18, 0, 1)
w_t = np.where((Y >= yA) & (Y <= yB) & (lat > -0.55) & (lat < 0.06), w_t, 0)
# piso: área do Rafael embutido (máscara da limpeza, dilatada) + faixa da v6, fora do tapete
mask = np.asarray(Image.open('public/v4/mascara_rafael.png').convert('L')) > 128
area = ndi.binary_dilation(mask, iterations=14) | ((Y >= 1200) & (Y <= 1560) & (lat > -0.02) & (lat < 1.0))
carpete = (lat < 0.0) & (Y < 1548)
alvo = area & ~carpete & (Y < 1550)   # abaixo da franja o piso da v6 fica (lá a luz das janelas muda e a cópia traria sombra estranha)
w_p = ndi.gaussian_filter(alvo.astype(np.float32), 6) * alvo + ndi.gaussian_filter(alvo.astype(np.float32), 6) * ~alvo * (~carpete)
w_p = np.clip(w_p * 1.6, 0, 1) * np.clip(lat / 0.06 + 0.5, 0, 1) ** 1 * (Y > 1100) * np.clip((1560 - Y) / 30, 0, 1)
cop_p = amostra(P + 1.5 * nl[None, None, :])
out = src * (1 - w_t[..., None]) + cop_t * w_t[..., None]
out = out * (1 - w_p[..., None]) + cop_p * w_p[..., None]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save('public/v7/palacio_limpo.png')
u, v = imagem(P + 1.5 * nl[None, None, :]); print('fonte do piso x %.0f–%.0f' % (u[alvo].min(), u[alvo].max()))
