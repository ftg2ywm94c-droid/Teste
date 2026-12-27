"""Normaliza as cabeças recortadas: mesma escala, mesma posição e mesmo pivô de pescoço.
Cada cabeça é registrada na 'confiante' (referência) pela silhueta (alfa): busca de escala 0,90–1,10 e
deslocamento por correlação cruzada, maximizando a sobreposição (IoU). Grava todas numa tela comum
public/recorte/cabecas_n/<nome>.png (mesmo tamanho, pivô no mesmo pixel) e o relatório de medidas.
uso: python3 tools/normalizar_cabecas.py [folha]   (folha = cabecas | rival_cab)"""
import json, sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
from numpy.fft import rfft2, irfft2

def carrega(arq):
    im = Image.open('public/' + arq).convert('RGBA'); return im

def iou(a, b): return (a & b).sum() / max((a | b).sum(), 1)

def registra(ref, mov, escalas=np.arange(0.90, 1.1001, 0.0025)):
    """devolve (escala, dx, dy, iou): mov escalado por s e deslocado (dx,dy) cai sobre ref (ambos na mesma tela)"""
    H, W = ref.shape; best = None
    R = ref.astype(np.float32)
    for s in escalas:
        m = ndi.zoom(mov.astype(np.float32), s, order=1) > 0.5
        c = np.zeros((H, W), np.float32); h, w = min(m.shape[0], H), min(m.shape[1], W); c[:h, :w] = m[:h, :w]
        cc = irfft2(rfft2(R) * np.conj(rfft2(c)), s=(H, W))
        dy, dx = np.unravel_index(np.argmax(cc), cc.shape)
        dy = dy - H if dy > H // 2 else dy; dx = dx - W if dx > W // 2 else dx
        sh = np.roll(np.roll(c > 0.5, dy, 0), dx, 1)
        v = iou(ref, sh)
        if best is None or v > best[3]: best = (float(s), int(dx), int(dy), float(v))
    return best

def disco(m, ycut=None):
    """círculo do crânio: mínimos quadrados na borda da metade de baixo da silhueta (sem cabelo).
    ycut fixo (da referência) evita que o cabelo mais alto/baixo de uma expressão mude o trecho de arco medido"""
    borda = m & ~ndi.binary_erosion(m); ys, xs = np.nonzero(borda); ymid = (ys.min() + ys.max()) / 2
    if ycut is None: ycut = ymid + 0.12 * (ys.max() - ys.min())
    k = ys > ycut; X, Y = xs[k].astype(float), ys[k].astype(float)
    A = np.c_[2 * X, 2 * Y, np.ones_like(X)]; c = np.linalg.lstsq(A, X**2 + Y**2, rcond=None)[0]
    return c[0], c[1], np.sqrt(c[2] + c[0]**2 + c[1]**2)

def main(folha='cabecas'):
    J = json.load(open('public/recorte/pecas.json'))
    if folha == 'cabecas':
        nomes = ['furia', 'deboche', 'confiante', 'ouvindo', 'superior', 'gargalhada', 'desprezo', 'surpreso']
        pecas = J['cabecas'][:8]; ref_nome = 'confiante'; out = 'cabecas_n'
    else:
        raise SystemExit('folha desconhecida')
    T = 440  # tela comum
    ims = {n: carrega(p['arq']) for n, p in zip(nomes, pecas)}
    def afim(im, s, ox, oy):
        # pixel (u,v) da tela <- pixel ((u-ox)/s, (v-oy)/s) da peça; LANCZOS não vale em afim, BICUBIC sim
        pm = im.convert('RGBa')  # alfa pré-multiplicado: sem franja escura na borda ao reamostrar
        out = pm.transform((T, T), Image.AFFINE, (1 / s, 0, -ox / s, 0, 1 / s, -oy / s), resample=Image.BICUBIC)
        return out.convert('RGBA')
    def na_tela(im, s=1.0, dx=0, dy=0):
        if s != 1.0: im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        c = Image.new('RGBA', (T, T)); c.alpha_composite(im, (int((T - im.width) / 2) + dx, int((T - im.height) / 2) + dy)); return c
    # a referência fica centrada; as outras são registradas nela
    ref = na_tela(ims[ref_nome]); refm = np.asarray(ref)[..., 3] > 128
    rcx = disco(refm)
    _ys = np.nonzero(refm)[0]; YCUT = (_ys.min() + _ys.max()) / 2 + 0.12 * (_ys.max() - _ys.min())
    ys, xs = np.nonzero(refm)
    piv = [float((xs.min() + xs.max()) / 2), float(ys.max()) - 4]
    rel = {}
    import os; os.makedirs(f'public/recorte/{out}', exist_ok=True)
    for n in nomes:
        if n == ref_nome:
            s, dx, dy, v = 1.0, 0, 0, 1.0; res = ref
        else:
            # encaixe pelo disco do crânio: mesmo diâmetro e mesmo centro da referência (o cabelo varia de
            # desenho entre as expressões e não pode puxar a escala); IoU da silhueta só como medida
            # colagem sub-pixel (transformação afim com deslocamento fracionário) + refino em 4 passadas medindo
            # na tela com o mesmo trecho de arco da referência
            m0 = np.asarray(ims[n])[..., 3] > 128
            cx, cy, r = disco(m0); s = rcx[2] / r; ox, oy = rcx[0] - cx * s, rcx[1] - cy * s
            for _ in range(4):
                res = afim(ims[n], s, ox, oy)
                mx, my, mr = disco(np.asarray(res)[..., 3] > 128, YCUT)
                k = rcx[2] / mr
                # escala em torno do centro medido, depois desloca o centro para o da referência
                ox = mx + (ox - mx) * k; oy = my + (oy - my) * k; s *= k
                ox += rcx[0] - mx; oy += rcx[1] - my
            res = afim(ims[n], s, ox, oy); dx, dy = round(ox, 2), round(oy, 2)
            v = iou(refm, np.asarray(res)[..., 3] > 128)
        res.save(f'public/recorte/{out}/{n}.png')
        m = np.asarray(res)[..., 3] > 128; ys, xs = np.nonzero(m)
        rel[n] = dict(escala=round(s, 4), dx=dx, dy=dy, iou=round(v, 4), larg=int(xs.max() - xs.min() + 1),
                      alt=int(ys.max() - ys.min() + 1), topo=int(ys.min()), esq=int(xs.min()), dir=int(xs.max()), base=int(ys.max()))
    json.dump(dict(tela=T, piv=piv, ycut=float(YCUT), ref=ref_nome, cabecas=rel), open(f'public/recorte/{out}/medidas.json', 'w'), indent=1)
    print('nome        escala   IoU    larg  alt  topo  esq  dir  base')
    for n, r in rel.items(): print(f"{n:11s} {r['escala']:.4f} {r['iou']:.4f} {r['larg']:5d} {r['alt']:4d} {r['topo']:5d} {r['esq']:4d} {r['dir']:4d} {r['base']:5d}")

if __name__ == '__main__': main(*sys.argv[1:])
