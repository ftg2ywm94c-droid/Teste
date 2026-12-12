#!/usr/bin/env python3
"""Terra toon do vídeo 25 (a órbita): a textura do dia e a das nuvens (Solar System Scope, CC BY 4.0, dados da NASA) em estilo
do canal: cores chapadas (quantizadas), oceano azul em 2 tons, contorno escuro nos litorais; nuvens em formas suaves (3 níveis).
Saída: teste_xavier/src/videos/petrov/terra25_dia.jpg e terra25_nuvens.jpg (4096x2048). Uso: python3 tools/terra_toon25.py"""
import os, cv2, numpy as np
E = 'assets/earth'; OUT = '../teste_xavier/src/videos/petrov'; W, H = 4096, 2048
day = cv2.resize(cv2.imread(f'{E}/8k_earth_daymap.jpg'), (W, H), interpolation=cv2.INTER_AREA)
spec = cv2.resize(cv2.imread(f'{E}/8k_earth_specular_map.tif', cv2.IMREAD_UNCHANGED)[:, :, 0], (W, H), interpolation=cv2.INTER_AREA)
ocean = cv2.GaussianBlur((spec > 110).astype(np.float32), (0, 0), 1.2) > 0.5
# terra: suaviza e quantiza em poucos tons (k-means em Lab), com um pouco mais de saturação
land = cv2.pyrMeanShiftFiltering(day, 6, 18)
lab = cv2.cvtColor(land, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32)
sel = ~ocean.reshape(-1)
crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
_, lbl, cen = cv2.kmeans(lab[sel][::7], 9, None, crit, 2, cv2.KMEANS_PP_CENTERS)
d = ((lab[sel][:, None, :] - cen[None]) ** 2).sum(2); q = cen[d.argmin(1)]
outlab = lab.copy(); outlab[sel] = q
img = cv2.cvtColor(outlab.reshape(H, W, 3).astype(np.uint8), cv2.COLOR_LAB2BGR)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.25, 0, 255); img = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
# oceano: dois tons de azul (raso perto da costa, fundo longe), como nos cenários do canal
dist = cv2.distanceTransform(ocean.astype(np.uint8), cv2.DIST_L2, 5)
deep, shallow = np.array([150, 80, 22], np.float32), np.array([196, 132, 44], np.float32)   # BGR
k = np.clip(dist / 26.0, 0, 1)[..., None]; oc = shallow * (1 - k) + deep * k
img = np.where(ocean[..., None], oc, img).astype(np.uint8)
# contorno escuro no litoral (3 px)
edge = cv2.morphologyEx(ocean.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
img[edge] = (img[edge] * 0.35).astype(np.uint8)
cv2.imwrite(f'{OUT}/terra25_dia.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 90])
# nuvens: borra, 3 níveis com borda macia (formas de desenho, não fumaça)
cl = cv2.cvtColor(cv2.resize(cv2.imread(f'{E}/8k_earth_clouds.jpg'), (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
cl = cv2.GaussianBlur(cl, (0, 0), 2.5)
sm = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
lev = 0.45 * sm(cl, 0.28, 0.34) + 0.35 * sm(cl, 0.48, 0.54) + 0.2 * sm(cl, 0.68, 0.74)
cv2.imwrite(f'{OUT}/terra25_nuvens.jpg', (lev * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
print('ok', os.path.getsize(f'{OUT}/terra25_dia.jpg'), os.path.getsize(f'{OUT}/terra25_nuvens.jpg'))
