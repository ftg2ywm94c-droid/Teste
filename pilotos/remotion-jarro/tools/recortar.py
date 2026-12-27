"""Recorte dos assets do Bruno: fundo branco -> alfa (borda limpa, sem halo) e separação das peças.
uso: python3 tools/recortar.py   (lê public/recorte/src/*.webp, grava public/recorte/<folha>/NN.png + pecas.json)"""
import json, numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage as ndi

SRC = Path('public/recorte/src'); OUT = Path('public/recorte')

def matte(img, contorno=False):
    a = np.asarray(img.convert('RGB')).astype(np.float32)
    lum = a.mean(2); sat = a.max(2) - a.min(2)
    if contorno:  # folhas do Rafael (contorno marrom fecha o branco): limiar largo, como na rodada aprovada
        return _matte(a, lum, sat, (lum > 214) & (sat < 22), 150, 14)
    return _matte(a, lum, sat, None, 200, 7)

def _matte(a, lum, sat, cand, sh_lum, sh_sat):
    # fundo = claro, pouco saturado e ligado à borda da imagem (o branco do rosto/túnica fica preso pelo contorno)
    # fundo do estúdio: branco quase puro (253, saturação 0). Pele creme sem contorno tem saturação >= 25,
    # então o limiar estreito não vaza para o rosto nas folhas sem traço (Rival, elenco)
    if cand is None: cand = (lum > 236) & (sat < 9)
    lab, n = ndi.label(cand)
    borda = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(borda))
    # sombra projetada cinza sob as peças: também fundo (cinza neutro ligado ao fundo)
    sh = (lum > sh_lum) & (sat < sh_sat) & ~bg
    lab2, _ = ndi.label(sh | bg)
    bg2 = np.isin(lab2, list(set(np.unique(lab2[bg])) - {0})) & (sat < sh_sat) & (lum > sh_lum)
    bg = bg | (bg2 & ndi.binary_dilation(bg, iterations=40))
    fg = ~bg
    fg = ndi.binary_opening(fg, iterations=1)
    fg = ndi.binary_fill_holes(fg)
    # borda macia: 2 px de transição, cor descontaminada do branco (sem halo claro)
    dist_in = ndi.distance_transform_edt(fg); dist_out = ndi.distance_transform_edt(~fg)
    alpha = np.clip(0.5 + (dist_in - dist_out) / 2.2, 0, 1)
    band = (alpha > 0) & (alpha < 1)
    rgb = a.copy()
    # na faixa da borda, empurra a cor para o interior (pega a cor do vizinho de dentro mais próximo)
    idx = ndi.distance_transform_edt(~(dist_in > 2), return_distances=False, return_indices=True)
    rgb[band] = a[idx[0][band], idx[1][band]]
    return np.dstack([rgb, alpha * 255]).astype(np.uint8), fg

FOLHAS = {'corpo': 'rafael-corpo', 'cabecas': 'rafael-cabecas', 'partes': 'rafael-partes', 'poses': 'rafael-poses',
          'rival': 'rival', 'elenco': 'elenco', 'props': 'props'}

def pecas(nome, minarea=1500, pad=6):
    img = Image.open(SRC / f'{FOLHAS[nome]}.webp')
    rafael = nome in ('corpo', 'cabecas', 'partes')
    rgba, fg = matte(img, contorno=rafael)
    lab, n = ndi.label(fg)
    if not rafael:
        # sombra de estúdio sob os pés (cinza quente, saturação < 12): só na faixa de baixo de cada peça e
        # só o que está ligado ao fundo; tênis e toalha brancos têm saturação 18-26 e ficam
        a = np.asarray(img.convert('RGB')).astype(np.float32); lum = a.mean(2); sat = a.max(2) - a.min(2)
        band = np.zeros_like(fg)
        for i, sl in enumerate(ndi.find_objects(lab)):
            h = sl[0].stop - sl[0].start
            if h < 60: continue
            y0 = int(sl[0].stop - 0.16 * h)
            band[y0:sl[0].stop, sl[1]] |= lab[y0:sl[0].stop, sl[1]] == i + 1
        c = band & (sat < 12) & (lum > 180)
        l3, _ = ndi.label(c | ~fg, structure=np.ones((3, 3)))
        rm = np.isin(l3, list(set(np.unique(l3[~fg])) - {0})) & c
        fg = ndi.binary_opening(fg & ~rm, iterations=1)
        din = ndi.distance_transform_edt(fg); dout = ndi.distance_transform_edt(~fg)
        rgba[..., 3] = (np.clip(0.5 + (din - dout) / 2.2, 0, 1) * 255).astype(np.uint8)
        lab, n = ndi.label(fg)
    if nome == 'partes':
        # peças escuras (braços/pernas): a sombra clara do estúdio colada nelas sai; só o que é escuro fica
        a = np.asarray(img.convert('RGB')).astype(np.float32); lum = a.mean(2)
        escuro = ndi.binary_dilation(lum < 150, iterations=1)
        for i in range(1, n + 1):
            m = lab == i
            if np.median(lum[m]) < 140:
                keep = ndi.binary_fill_holes(m & escuro)
                fg[m & ~keep] = False
        fg = ndi.binary_opening(fg, iterations=1)
        din = ndi.distance_transform_edt(fg); dout = ndi.distance_transform_edt(~fg)
        rgba[..., 3] = (np.clip(0.5 + (din - dout) / 2.2, 0, 1) * 255).astype(np.uint8)
        lab, n = ndi.label(fg)
    objs = ndi.find_objects(lab)
    out = []
    d = OUT / nome; d.mkdir(parents=True, exist_ok=True)
    for f in d.glob('*.png'): f.unlink()
    regs = []
    for i, sl in enumerate(objs):
        area = int((lab[sl] == i + 1).sum())
        if area < minarea: continue
        regs.append((sl, i + 1, area))
    # ordem de leitura: linhas (y) e depois x
    regs.sort(key=lambda r: (round((r[0][0].start + r[0][0].stop) / 2 / 180), r[0][1].start))
    for k, (sl, li, area) in enumerate(regs):
        y0, y1 = max(sl[0].start - pad, 0), min(sl[0].stop + pad, fg.shape[0])
        x0, x1 = max(sl[1].start - pad, 0), min(sl[1].stop + pad, fg.shape[1])
        crop = rgba[y0:y1, x0:x1].copy()
        crop[..., 3] = np.where(ndi.binary_dilation(lab[y0:y1, x0:x1] == li, iterations=3), crop[..., 3], 0)
        Image.fromarray(crop).save(d / f'{k:02d}.png')
        out.append(dict(arq=f'recorte/{nome}/{k:02d}.png', x=int(x0), y=int(y0), w=int(x1 - x0), h=int(y1 - y0), area=area))
    Image.fromarray(rgba).save(d / 'folha.png')
    return out

if __name__ == '__main__':
    J = {n: pecas(n) for n in FOLHAS}
    json.dump(J, open(OUT / 'pecas.json', 'w'), indent=1)
    for n, v in J.items(): print(n, len(v), [(p['x'], p['y'], p['w'], p['h']) for p in v])
