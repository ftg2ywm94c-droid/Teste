"""Recorta o Rafael das 8 poses da imagem aprovada poses-simples.webp (pacote v4) e prepara o boneco 2.5D.
- fundo branco -> alfa: figura = traço escuro + cores (cabelo, laço, jarro) + o branco preso dentro do contorno
  (buracos preenchidos); borda de 1 px macia; legendas da folha ficam de fora (só a faixa da figura em cada célula).
- amplia 3x (Lanczos) e re-afia o alfa (smoothstep) para o traço ficar nítido grande no quadro.
- cabeça separada do corpo nas poses de cabeça reta: círculo do rosto ajustado no traço do contorno; corte no pescoço.
  Todas as cabeças normalizadas: mesmo diâmetro do círculo do rosto, mesmo centro, mesmo pivô de pescoço.
- piscar: versão de cada cabeça com os olhos-ponto achatados (mesmo traço, só a altura do ponto cai).
Saída: public/v4/rafael/{corpo_N.png, cab_N.png, cab_N_pisca.png, rig.json}"""
import json, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
SRC = 'public/v4/src/poses-simples.webp'; OUT = 'public/v4/rafael'; os.makedirs(OUT, exist_ok=True)
UP = 3
im = Image.open(SRC).convert('RGB'); A = np.asarray(im).astype(np.float32)
NOMES = {1: 'parado', 2: 'andando', 3: 'apontando', 4: 'segurando_jarro', 5: 'ouvindo_jarro', 6: 'sentado', 7: 'surpreso_maos', 8: 'gargalhada'}
# células: 4 colunas x 2 linhas; faixa vertical da figura (sem a legenda)
CEL = {1: (0, 448, 40, 580), 2: (448, 896, 40, 580), 3: (896, 1344, 40, 580), 4: (1344, 1792, 40, 580),
       5: (60, 448, 690, 1228), 6: (448, 896, 690, 1228), 7: (896, 1344, 690, 1228), 8: (1344, 1792, 690, 1228)}
def matte(c):
    lum = c.mean(2); sat = c.max(2) - c.min(2)
    tinta = (lum < 200) | (sat > 45)
    fg = ndi.binary_fill_holes(ndi.binary_closing(tinta, iterations=1))
    lab, n = ndi.label(fg); sz = ndi.sum(fg, lab, range(1, n + 1))
    fg = np.isin(lab, [i + 1 for i, s in enumerate(sz) if s > 150])
    # alfa: dentro = 1; na borda externa, o traço antialiasado vira alfa pela escuridão (sem halo branco)
    dark = np.clip((235 - lum) / 120, 0, 1)
    ring = ndi.binary_dilation(fg, iterations=2) & ~ndi.binary_erosion(fg, iterations=1)
    a = fg.astype(np.float32); a[ring] = np.maximum(a[ring] * 0, np.where(fg[ring], np.maximum(dark[ring], 0.0), dark[ring]))
    a[ndi.binary_erosion(fg, iterations=1)] = 1
    # cor da borda: puxa do traço (preto) -> sem franja clara
    rgb = c.copy(); idx = ndi.distance_transform_edt(~ndi.binary_erosion(fg, iterations=1), return_distances=False, return_indices=True)
    rgb[ring] = c[idx[0][ring], idx[1][ring]]
    return np.dstack([rgb, a * 255]).astype(np.uint8), fg
def amplia(rgba):
    p = Image.fromarray(rgba).convert('RGBa').resize((rgba.shape[1] * UP, rgba.shape[0] * UP), Image.LANCZOS).convert('RGBA')
    q = np.asarray(p).astype(np.float32); al = q[..., 3] / 255
    al = np.clip((al - 0.5) / 0.32 + 0.5, 0, 1); al = al * al * (3 - 2 * al)          # smoothstep: traço nítido
    q[..., 3] = al * 255; return q.astype(np.uint8)
def circulo(mask_ring):
    ys, xs = np.nonzero(mask_ring); X, Y = xs.astype(float), ys.astype(float)
    M = np.c_[2 * X, 2 * Y, np.ones_like(X)]; c = np.linalg.lstsq(M, X**2 + Y**2, rcond=None)[0]
    return c[0], c[1], np.sqrt(c[2] + c[0]**2 + c[1]**2)
rig = {'up': UP, 'poses': {}}
for k, (x0, x1, y0, y1) in CEL.items():
    c = A[y0:y1, x0:x1]; rgba, fg = matte(c)
    ys, xs = np.nonzero(fg); bb = (xs.min() - 4, ys.min() - 4, xs.max() + 5, ys.max() + 5)
    rgba = rgba[bb[1]:bb[3], bb[0]:bb[2]]; fg = fg[bb[1]:bb[3], bb[0]:bb[2]]; cc = c[bb[1]:bb[3], bb[0]:bb[2]]
    big = amplia(rgba); h, w = big.shape[:2]
    lum = cc.mean(2); sat = cc.max(2) - cc.min(2)
    # rosto: componente branca grande na metade de cima, contornada de preto -> círculo pelo traço em volta dela
    branco = (lum > 225) & (sat < 25) & fg
    lab, n = ndi.label(branco); best = None
    for i in range(1, n + 1):
        m = lab == i; yy, xx = np.nonzero(m)
        if yy.mean() < 0.45 * fg.shape[0] and m.sum() > 3000 and (best is None or m.sum() > best.sum()): best = m
    bestf = ndi.binary_fill_holes(best)   # olhos/boca/sobrancelha não entram no ajuste do círculo
    anel = ndi.binary_dilation(bestf, iterations=5) & ~bestf & (lum < 120)
    cx, cy, r = circulo(anel)
    # pés: linha mais baixa da figura
    pes_y = float(np.nonzero(fg.any(1))[0].max())
    P = dict(nome=NOMES[k], w=w, h=h, rosto=[cx * UP, cy * UP, r * UP], pes_y=pes_y * UP, centro_x=float((xs.min() + xs.max()) / 2 - bb[0]) * UP)
    Image.fromarray(big).save(f'{OUT}/pose_{k}.png')
    # cabeça separável (poses de cabeça reta): tudo acima do pescoço dentro do círculo do rosto ampliado + cabelo
    if k != 5:
        Y, Xg = np.mgrid[0:h, 0:w] / UP
        neck = cy + r * 0.98
        dist = np.sqrt((Xg - cx) ** 2 + (Y - cy) ** 2)
        # cabeça segmentada de verdade (o rosto desenhado não é um círculo perfeito): branco do rosto preenchido +
        # traço em volta (5 px na folha) + cabelo marrom encostado; o branco do tronco é outra região, separada pelo traço
        marrom = (cc[..., 0] > 100) & (cc[..., 0] < 200) & (cc[..., 1] > 50) & (cc[..., 1] < 130) & (cc[..., 2] < 80)
        lm, nm = ndi.label(marrom & fg); hair = np.zeros_like(marrom)
        for i in range(1, nm + 1):
            mm = lm == i
            if (ndi.binary_dilation(mm, iterations=8) & bestf).any() and np.nonzero(mm)[0].mean() < cy: hair |= mm
        hm = ndi.binary_dilation(bestf, iterations=5) | ndi.binary_dilation(hair, iterations=4)
        hm = ndi.binary_fill_holes(hm) & fg
        hm_big = np.asarray(Image.fromarray((hm * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(np.float32) / 255
        dentro = hm_big > 0.5
        head = big.copy(); head[..., 3] = (head[..., 3] * np.clip(hm_big * 2 - 0.5, 0, 1)).astype(np.uint8)
        body = big.copy(); hb = np.asarray(Image.fromarray((ndi.binary_dilation(hm, iterations=4) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(np.float32) / 255
        body[..., 3] = (body[..., 3] * (1 - np.clip(hb * 3 - 0.2, 0, 1))).astype(np.uint8)
        # o corpo mantém o traço do pescoço/ombro; a cabeça cobre o topo do tronco
        Image.fromarray(head).save(f'{OUT}/cab_{k}.png'); Image.fromarray(body).save(f'{OUT}/corpo_{k}.png')
        # piscar: olhos-ponto (blobs pretos pequenos dentro do rosto, metade de cima do rosto) achatados para 22 %
        pis = head.copy(); hl = pis[..., :3].astype(np.float32).mean(2)
        olho = (hl < 90) & dentro & (Y > cy - r * 0.55) & (Y < cy + r * 0.25) & (np.abs(Xg - cx) < r * 0.75)
        lo, no = ndi.label(olho); fixos = []
        for i in range(1, no + 1):
            m = lo == i; s = m.sum()
            if not (60 * UP * UP < s < 900 * UP * UP): continue
            yy, xx = np.nonzero(m); ey = yy.mean(); hh = yy.max() - yy.min() + 1
            if hh < (xx.max() - xx.min() + 1) * 0.9: continue           # só pontos (não sobrancelha/boca)
            pis[ndi.binary_dilation(m, iterations=2 * UP)] = [255, 255, 255, 255]   # rosto branco por baixo do ponto
            nh = max(3 * UP, int(hh * 0.22)); ys2 = (np.abs(np.arange(h)[:, None] - ey) < nh / 2) & (xx.min() <= np.arange(w)[None, :]) & (np.arange(w)[None, :] <= xx.max())
            pis[ys2] = [25, 22, 20, 255]; fixos.append([float(xx.mean()), float(ey)])
        Image.fromarray(pis).save(f'{OUT}/cab_{k}_pisca.png'); P['olhos'] = fixos
        P['pescoco'] = [cx * UP, neck * UP]
    rig['poses'][k] = P
    print(k, NOMES[k], f'{w}x{h}', 'rosto', [round(v) for v in P['rosto']], 'olhos', len(P.get('olhos', [])))
json.dump(rig, open(f'{OUT}/rig.json', 'w'), indent=1)
