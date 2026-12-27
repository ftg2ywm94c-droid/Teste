"""Pivôs das peças recortadas + encaixe no corpo inteiro (unidades: pixel da folha do corpo, 1408x1760).
Grava public/recorte/rig.json, lido pelo boneco 2.5D (src/boneco25d.ts)."""
import json, numpy as np
from PIL import Image
J = json.load(open('public/recorte/pecas.json'))
def mask(a): return np.asarray(Image.open('public/' + a))[..., 3] > 128
def ponta(m, lado):
    """ponta do tubo do braço/perna (onde fica o ombro/quadril): média dos pixels nas 10 linhas extremas do lado pedido"""
    ys, xs = np.nonzero(m)
    if lado.startswith('top'):
        y0 = ys.min(); sel = ys < y0 + 10
    else:
        y0 = ys.max(); sel = ys > y0 - 10
    X, Y = xs[sel], ys[sel]
    if lado.endswith('left'): k = X < np.percentile(X, 50) + 1; X, Y = X[k], Y[k]
    if lado.endswith('right'): k = X > np.percentile(X, 50) - 1; X, Y = X[k], Y[k]
    return [float(X.mean()), float(Y.mean()) + 6]
# escala de cada folha para a folha do corpo (medida: largura da cabeça 618 px; largura do tronco 351 px)
S_CAB = 618 / 321.0; S_PAR = 351 / 282.0
BRACOS = {  # peça: (nome, onde fica o ombro na peça)
    0: ('aponta', 'top-left'), 1: ('acena', 'bottom-left'), 2: ('palma_lado', 'top-left'), 4: ('repouso', 'top'),
    5: ('dedo_cima', 'top-left'), 6: ('aberto_diag', 'top-right'), 7: ('bola', 'top'), 8: ('palma_cima', 'top-left'), 9: ('punho', 'top-right')}
PERNAS = {10: ('reta_e', 'top'), 11: ('reta_d', 'top'), 12: ('passo_a', 'top-left'), 13: ('passo_b', 'top-right'), 14: ('passo_c', 'top-right'),
          15: ('passo_d', 'top-left'), 16: ('passo_e', 'top-left')}
CAB = ['furia', 'deboche', 'confiante', 'ouvindo', 'superior', 'gargalhada', 'desprezo', 'surpreso']
rig = {'escala_px_m': None, 'corpo': {'pes_y': 1595, 'centro_x': 704, 'pescoco': [704, 862], 'tronco_base': [704, 1212],
       'ombro_d': [538, 912], 'ombro_e': [870, 912], 'quadril_d': [615, 1196], 'quadril_e': [791, 1196]},
       'cabecas': {}, 'bracos': {}, 'pernas': {}, 'tronco': None}
# cabeças normalizadas (tools/normalizar_cabecas.py): mesma tela, mesmo disco do crânio, mesmo pivô de pescoço
N = json.load(open('public/recorte/cabecas_n/medidas.json'))
for n in CAB:
    rig['cabecas'][n] = dict(arq=f'recorte/cabecas_n/{n}.png', w=N['tela'], h=N['tela'], esc=S_CAB, piv=N['piv'])
p = J['partes'][3]; m = mask(p['arq']); ys, xs = np.nonzero(m)
rig['tronco'] = dict(arq=p['arq'], w=p['w'], h=p['h'], esc=S_PAR, piv=[float((xs.min() + xs.max()) / 2), float(ys.max()) - 3])
for i, (n, lado) in BRACOS.items():
    p = J['partes'][i]; rig['bracos'][n] = dict(arq=p['arq'], w=p['w'], h=p['h'], esc=S_PAR, piv=ponta(mask(p['arq']), lado))
for i, (n, lado) in PERNAS.items():
    p = J['partes'][i]; rig['pernas'][n] = dict(arq=p['arq'], w=p['w'], h=p['h'], esc=S_PAR, piv=ponta(mask(p['arq']), lado))
# braços em V: a ponta do dedo é o ponto mais alto; o ombro é a ponta do tubo no terço esquerdo
for n in ('dedo_cima', 'palma_cima'):
    v = rig['bracos'][n]; m = mask(v['arq']); sub = m[:, :int(m.shape[1] * 0.3)]; ys, xs = np.nonzero(sub); y0 = ys.min(); sel = ys < y0 + 10
    v['piv'] = [float(xs[sel].mean()), float(y0) + 6]
json.dump(rig, open('public/recorte/rig.json', 'w'), indent=1)
for k in ('bracos', 'pernas'):
    for n, v in rig[k].items(): print(k, n, v['w'], v['h'], [round(c) for c in v['piv']])
