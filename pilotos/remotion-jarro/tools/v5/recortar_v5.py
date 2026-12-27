"""Recorta as folhas novas do pacote aprovado v5 (mesmo método da v4: fundo branco -> alfa, 3x Lanczos, alfa afiado).
- rafael-poses-extras: corpos separados da cabeça (as cabeças de expressão continuam as da v4, com tamanho travado).
- rival-poses / prefeito-poses: poses inteiras (a expressão é parte do desenho aprovado) + versão piscando (olho-ponto
  achatado). Rosto medido em cada pose (círculo pelo traço) para escalar todo o elenco pelo mesmo raio de rosto.
Saída: public/v5/<personagem>/{pose_N.png, pose_N_pisca.png | corpo_N.png} + rig.json"""
import json, os, sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(__file__))
UP = 3
FOLHAS = {
  'rafael': dict(src='public/v5/src/rafael-poses-extras.webp', separa=True, cabelo='marrom', poses={
     1: ('batendo_mao_erguida', (20, 420, 50, 580)), 2: ('batendo_mao_no_jarro', (420, 715, 50, 580)),
     3: ('baixando_jarro', (715, 1050, 50, 580)), 4: ('apontando', (1050, 1430, 50, 580)), 5: ('acenando', (1430, 1780, 50, 580)),
     6: ('segurando', (40, 400, 690, 1220)), 7: ('andando_1', (400, 765, 690, 1220)), 8: ('andando_2', (765, 1060, 690, 1220)),
     9: ('andando_3', (1060, 1385, 690, 1220)), 10: ('andando_4', (1385, 1780, 690, 1220))}),
  'rival': dict(src='public/v5/src/rival-poses.webp', separa=False, poses={
     1: ('deboche_apontando', (60, 600, 50, 580)), 2: ('superioridade_bracos_cruzados', (600, 1190, 50, 580)),
     3: ('apontando_frente', (1190, 1780, 50, 580)), 4: ('choque_maos_no_rosto', (60, 600, 680, 1220)),
     5: ('humilhado_cabeca_baixa', (600, 1190, 680, 1220)), 6: ('raiva_gritando', (1190, 1780, 680, 1220))}),
  'prefeito': dict(src='public/v5/src/prefeito-poses.webp', separa=False, poses={
     1: ('incredulidade_sobrancelha', (0, 470, 460, 1020)), 2: ('neutro', (470, 890, 460, 1020)),
     3: ('surpreso', (890, 1340, 460, 1020)), 4: ('raiva_apontando', (1340, 1792, 460, 1020))}),
  # pacote v6
  'rafael6': dict(src='public/v6/src/rafael-transicao-jarro.webp', out='public/v6/rafael', separa=True, poses={
     1: ('jarro_baixo', (30, 390, 380, 1060)), 2: ('jarro_subindo', (390, 730, 380, 1060)), 3: ('jarro_no_peito', (730, 1050, 380, 1060)),
     4: ('mao_erguida', (1050, 1410, 380, 1060)), 5: ('mao_no_jarro', (1410, 1760, 380, 1060))}),
  'prefeito6': dict(src='public/v6/src/prefeito-extras.webp', out='public/v6/prefeito', separa=False, poses={
     1: ('desconfiado_mao_no_queixo', (0, 495, 460, 1020)), 2: ('incredulo_bracos', (495, 900, 460, 1020)),
     3: ('neutro', (900, 1320, 460, 1020)), 4: ('surpreso_maos_no_rosto', (1320, 1792, 460, 1020))}),
}
def matte(c):
    lum = c.mean(2); sat = c.max(2) - c.min(2)
    tinta = (lum < 200) | (sat > 45)
    fg = ndi.binary_fill_holes(ndi.binary_closing(tinta, iterations=1))
    lab, n = ndi.label(fg); sz = ndi.sum(fg, lab, range(1, n + 1))
    fg = np.isin(lab, [i + 1 for i, s in enumerate(sz) if s > 150])
    dark = np.clip((235 - lum) / 120, 0, 1)
    ring = ndi.binary_dilation(fg, iterations=2) & ~ndi.binary_erosion(fg, iterations=1)
    a = fg.astype(np.float32); a[ring] = np.where(fg[ring], dark[ring], dark[ring])
    a[ndi.binary_erosion(fg, iterations=1)] = 1
    rgb = c.copy(); idx = ndi.distance_transform_edt(~ndi.binary_erosion(fg, iterations=1), return_distances=False, return_indices=True)
    rgb[ring] = c[idx[0][ring], idx[1][ring]]
    return np.dstack([rgb, a * 255]).astype(np.uint8), fg
def amplia(rgba):
    p = Image.fromarray(rgba).convert('RGBa').resize((rgba.shape[1] * UP, rgba.shape[0] * UP), Image.LANCZOS).convert('RGBA')
    q = np.asarray(p).astype(np.float32); al = q[..., 3] / 255
    al = np.clip((al - 0.5) / 0.32 + 0.5, 0, 1); al = al * al * (3 - 2 * al)
    q[..., 3] = al * 255; return q.astype(np.uint8)
def circulo(m):
    ys, xs = np.nonzero(m); X, Y = xs.astype(float), ys.astype(float)
    M = np.c_[2 * X, 2 * Y, np.ones_like(X)]; c = np.linalg.lstsq(M, X**2 + Y**2, rcond=None)[0]
    return c[0], c[1], np.sqrt(c[2] + c[0]**2 + c[1]**2)
def pisca(img, cx, cy, r):
    """olhos-ponto (blobs pretos redondos na faixa dos olhos) viram traço fechado; devolve (imagem, nº de olhos)"""
    pis = img.copy(); h, w = img.shape[:2]; Y, X = np.mgrid[0:h, 0:w]
    hl = pis[..., :3].astype(np.float32).mean(2)
    olho = (hl < 90) & (pis[..., 3] > 200) & (Y > cy - r * 0.6) & (Y < cy + r * 0.3) & (np.abs(X - cx) < r * 0.75)
    lo, no = ndi.label(olho); n = 0
    for i in range(1, no + 1):
        m = lo == i; s = m.sum()
        if not (60 * UP * UP < s < 1400 * UP * UP): continue
        yy, xx = np.nonzero(m); hh = yy.max() - yy.min() + 1; ww = xx.max() - xx.min() + 1
        if hh < ww * 0.9 or hh > ww * 2.2: continue
        cont = ndi.binary_dilation(m, iterations=2 * UP)
        if (hl[cont & ~m] < 120).mean() > 0.25: continue          # encostado em sobrancelha/traço: não é olho solto
        pis[cont] = [255, 255, 255, 255]; ey = yy.mean(); nh = max(3 * UP, int(hh * 0.22))
        pis[(np.abs(np.arange(h)[:, None] - ey) < nh / 2) & (xx.min() <= np.arange(w)[None, :]) & (np.arange(w)[None, :] <= xx.max())] = [25, 22, 20, 255]
        n += 1
    return pis, n
def roda(nome, F):
    A = np.asarray(Image.open(F['src']).convert('RGB')).astype(np.float32); out = F.get('out', f'public/v5/{nome}'); os.makedirs(out, exist_ok=True)
    rig = {'up': UP, 'poses': {}}
    for k, (pn, (x0, x1, y0, y1)) in F['poses'].items():
        c = A[y0:y1, x0:x1]; rgba, fg = matte(c)
        ys, xs = np.nonzero(fg); bb = (xs.min() - 4, ys.min() - 4, xs.max() + 5, ys.max() + 5)
        rgba = rgba[bb[1]:bb[3], bb[0]:bb[2]]; fg = fg[bb[1]:bb[3], bb[0]:bb[2]]; cc = c[bb[1]:bb[3], bb[0]:bb[2]]
        big = amplia(rgba); h, w = big.shape[:2]; lum = cc.mean(2); sat = cc.max(2) - cc.min(2)
        branco = (lum > 225) & (sat < 25) & fg; lab, n = ndi.label(branco); best = None
        for i in range(1, n + 1):
            m = lab == i; yy, xx = np.nonzero(m)
            if yy.mean() < 0.45 * fg.shape[0] and m.sum() > 2500 and (best is None or m.sum() > best.sum()): best = m
        bestf = ndi.binary_fill_holes(best)
        anel = ndi.binary_dilation(bestf, iterations=5) & ~bestf & (lum < 120)
        cx, cy, r = circulo(anel)
        pes = np.nonzero(fg.any(1))[0].max()
        # pés: centro x dos pixels da faixa mais baixa (8 % da altura) = ponto de apoio
        fy = fg[int(pes - 0.08 * fg.shape[0]):pes + 1]; px = np.nonzero(fy.any(0))[0]
        P = dict(nome=pn, w=w, h=h, rosto=[cx * UP, cy * UP, r * UP], pes_y=float(pes) * UP, centro_x=float((px.min() + px.max()) / 2) * UP)
        Image.fromarray(big).save(f'{out}/pose_{k}.png')
        if F['separa']:
            marrom = (cc[..., 0] > 100) & (cc[..., 0] < 200) & (cc[..., 1] > 50) & (cc[..., 1] < 130) & (cc[..., 2] < 80)
            lm, nm = ndi.label(marrom & fg); hair = np.zeros_like(marrom)
            for i in range(1, nm + 1):
                mm = lm == i
                if (ndi.binary_dilation(mm, iterations=8) & bestf).any() and np.nonzero(mm)[0].mean() < cy: hair |= mm
            hm = ndi.binary_fill_holes(ndi.binary_dilation(bestf, iterations=5) | ndi.binary_dilation(hair, iterations=4)) & fg
            hb = np.asarray(Image.fromarray((ndi.binary_dilation(hm, iterations=4) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(np.float32) / 255
            body = big.copy(); body[..., 3] = (body[..., 3] * (1 - np.clip(hb * 3 - 0.2, 0, 1))).astype(np.uint8)
            Image.fromarray(body).save(f'{out}/corpo_{k}.png'); P['pescoco'] = [cx * UP, (cy + r * 0.98) * UP]
        else:
            pis, no = pisca(big, cx * UP, cy * UP, r * UP); P['olhos'] = no
            Image.fromarray(pis if no else big).save(f'{out}/pose_{k}_pisca.png')
        rig['poses'][str(k)] = P
        print(nome, k, pn, f'{w}x{h}', 'rosto', [round(v) for v in P['rosto']], 'pés', round(P['pes_y']), 'olhos', P.get('olhos', '-'))
    json.dump(rig, open(f'{out}/rig.json', 'w'), indent=1)
if __name__ == '__main__':
    for nome in (sys.argv[1:] or FOLHAS): roda(nome, FOLHAS[nome])
