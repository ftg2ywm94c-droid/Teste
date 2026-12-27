"""Recorta o pacote-camara-v2 (mesmo método da v4/v5: fundo branco -> alfa, 3x Lanczos, alfa afiado, rosto medido).
- rival-correndo: 4 quadros de corrida (pose inteira, expressão do desenho) + versão piscando.
- rafael-valvula: 3 quadros; o volante desenhado vira camada própria (gira em torno do cubo), mãos e cano ficam na camada fixa.
- rafael-sentado: corpo sentado; a cadeira desenhada e o manômetro desenhado saem (a cadeira e o manômetro são os módulos 3D).
Saída: public/v2camara/<nome>_<k>.png (+ _pisca / _volante) e public/v2camara/rig.json"""
import json, os, sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'v5'))
from recortar_v5 import matte, amplia, circulo, pisca, UP
SRC = 'public/v2camara/src'; OUT = 'public/v2camara'
def rosto(cc, fg):
    lum = cc.mean(2); sat = cc.max(2) - cc.min(2)
    branco = (lum > 225) & (sat < 25) & fg; lab, n = ndi.label(branco); best = None
    for i in range(1, n + 1):
        m = lab == i; yy, xx = np.nonzero(m)
        if yy.mean() < 0.5 * fg.shape[0] and m.sum() > 2500 and (best is None or m.sum() > best.sum()): best = m
    bestf = ndi.binary_fill_holes(best)
    anel = ndi.binary_dilation(bestf, iterations=5) & ~bestf & (lum < 120)
    return circulo(anel)
def salva(nome, k, c, fg_extra=None, blink=True, volante=None):
    rgba, fg = matte(c)
    if fg_extra is not None: rgba[..., 3] = np.where(fg_extra, rgba[..., 3], 0); fg &= fg_extra
    ys, xs = np.nonzero(fg); x0, y0, x1, y1 = xs.min() - 4, ys.min() - 4, xs.max() + 5, ys.max() + 5
    cc = c[y0:y1, x0:x1]; f2 = fg[y0:y1, x0:x1]
    cx, cy, r = rosto(cc, f2); pes = np.nonzero(f2.any(1))[0].max()
    fy = f2[int(pes - 0.04 * f2.shape[0]):pes + 1]; px = np.nonzero(fy.any(0))[0]
    P = dict(w=(x1 - x0) * UP, h=(y1 - y0) * UP, rosto=[cx * UP, cy * UP, r * UP], pes_y=float(pes) * UP,
             centro_x=float((px.min() + px.max()) / 2) * UP, x0=int(x0), y0=int(y0))
    big = amplia(rgba[y0:y1, x0:x1]); Image.fromarray(big).save(f'{OUT}/{nome}_{k}.png')
    if blink:
        pis, no = pisca(big, cx * UP, cy * UP, r * UP); P['olhos'] = no
        Image.fromarray(pis if no else big).save(f'{OUT}/{nome}_{k}_pisca.png')
    return P, (x0, y0, x1, y1), big
rig = {'up': UP, 'poses': {}}
# ---- Rival correndo (4 quadros lado a lado)
A = np.asarray(Image.open(f'{SRC}/rival-correndo.webp').convert('RGB')).astype(np.float32)
for k, (x0, x1) in enumerate([(40, 470), (470, 900), (900, 1340), (1340, 1780)], 1):
    P, _, _ = salva('rival_corre', k, A[360:980, x0:x1]); rig['poses'][f'rival_corre_{k}'] = P
# ---- Rafael na válvula (3 quadros; volante em camada separada)
A = np.asarray(Image.open(f'{SRC}/rafael-valvula.webp').convert('RGB')).astype(np.float32)
for k, (x0, x1) in enumerate([(40, 660), (640, 1215), (1200, 1792)], 1):
    c = A[420:1010, x0:x1]; lum = c.mean(2); sat = c.max(2) - c.min(2); h, w = lum.shape
    vermelho = (c[..., 0] > 150) & (c[..., 1] < 110) & (sat > 90)
    # volante = maior componente vermelho fora da gravata (à direita do corpo); círculo ajustado no aro externo
    lab, n = ndi.label(vermelho); sz = ndi.sum(vermelho, lab, range(1, n + 1)); vid = int(np.argmax(sz)) + 1
    vm = lab == vid; yy, xx = np.nonzero(vm); hub = (xx.mean(), yy.mean())
    ea = (xx.max() - xx.min()) / 2 + 5; eb = (yy.max() - yy.min()) / 2 + 5; R = eb; hub = ((xx.max() + xx.min()) / 2, (yy.max() + yy.min()) / 2)
    Y, X = np.mgrid[0:h, 0:w]; disco = ((X - hub[0]) / ea) ** 2 + ((Y - hub[1]) / eb) ** 2 < 1
    escuro = (lum < 110) & (sat < 60)
    maos = ndi.binary_opening(escuro, structure=np.ones((11, 11))) & ndi.binary_dilation(disco, iterations=8)
    maos = ndi.binary_dilation(maos, iterations=3)
    cinza = (lum > 140) & (sat < 30) & (lum < 236)
    contorno_verm = (lum < 150) & (sat < 60) & ndi.binary_dilation(vermelho & disco, iterations=6) & ~maos
    roda = ((vermelho & disco) | contorno_verm) & ~maos
    # camada fixa: tudo menos a roda; os bolsões brancos entre os raios (fundo preso pelo aro) viram transparentes
    rgba, fg = matte(c)
    branco = (lum > 225) & (sat < 25) & fg
    lb, nb = ndi.label(branco)
    for i in range(1, nb + 1):
        m = lb == i
        if (m & disco).sum() > 0.8 * m.sum(): fg[m] = False
    fixa = fg & ~roda & ~(disco & ~maos & ~ndi.binary_dilation(cinza, iterations=3))
    P, bb, big = salva('rafael_valv', k, c, fg_extra=fixa, blink=False)
    al = np.where(roda, 255, 0).astype(np.uint8); cor = c.copy()
    # buraco da mão no aro: preenchido pelo ponto oposto do volante (reflexão pelo cubo preserva a elipse)
    buraco = maos & ndi.binary_dilation(disco, iterations=2)
    for yy_, xx_ in zip(*np.nonzero(buraco)):
        my, mx = int(round(2 * hub[1] - yy_)), int(round(2 * hub[0] - xx_))
        if 0 <= my < h and 0 <= mx < w and roda[my, mx]: cor[yy_, xx_] = c[my, mx]; al[yy_, xx_] = 255
    vr = np.dstack([cor, al]).astype(np.uint8)
    vr = vr[int(hub[1] - eb - 4):int(hub[1] + eb + 5), int(hub[0] - ea - 4):int(hub[0] + ea + 5)]
    Image.fromarray(amplia(vr)).save(f'{OUT}/rafael_valv_{k}_volante.png')
    P['volante'] = dict(cubo=[(hub[0] - bb[0]) * UP, (hub[1] - bb[1]) * UP], ea=ea * UP, eb=eb * UP, w=vr.shape[1] * UP, h=vr.shape[0] * UP, c=[(hub[0] - (int(hub[0] - ea - 4))) * UP, (hub[1] - int(hub[1] - eb - 4)) * UP])
    rig['poses'][f'rafael_valv_{k}'] = P
# ---- Rafael sentado (cadeira e manômetro desenhados saem)
A = np.asarray(Image.open(f'{SRC}/rafael-sentado.webp').convert('RGB')).astype(np.float32)
c = A[100:1150, 420:1080]; h, w = c.shape[:2]; Y, X = np.mgrid[0:h, 0:w]
# corpo: acima do assento (y < 742 local) e à direita do encosto (x > 112), mais canelas/pés (x 455..640)
fx = np.where(Y < 600, 86 + (Y - 430) * 25 / 175, 112)      # borda direita do encosto desenhado (medida no quadro)
manter = ((Y < 742) & (X > fx)) | ((X > 470) & (X < 640))
rgba, fg = matte(c); fg &= manter
lum = c.mean(2); sat = c.max(2) - c.min(2)
lb, nb = ndi.label((lum > 200) & (sat < 30) & fg); borda = manter & ~ndi.binary_erosion(manter, iterations=4)
for i in range(1, nb + 1):
    m = lb == i
    if (m & borda).any() and m.sum() < 40000: fg[m] = False          # vão branco entre o encosto e as costas
lab, n = ndi.label(fg); sz = ndi.sum(fg, lab, range(1, n + 1)); fg = lab == (int(np.argmax(sz)) + 1)
P, _, _ = salva('rafael_sentado', 1, c, fg_extra=fg, blink=True); rig['poses']['rafael_sentado_1'] = P
json.dump(rig, open(f'{OUT}/rig.json', 'w'), indent=1, default=float)
for k, v in rig['poses'].items():
    print(k, v['w'], v['h'], 'rosto', [round(x) for x in v['rosto']], 'pes', round(v['pes_y']), 'h/r %.2f' % ((v['pes_y'] - v['rosto'][1]) / v['rosto'][2]), v.get('olhos', ''))
