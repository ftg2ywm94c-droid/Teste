"""Mede o disco do crânio do Rafael em cada quadro da prova de troca (out/prova-troca/NNN.png, fundo verde).
Saída: tabela por quadro + salto máximo na troca (diâmetro e centro, em px de 1080x1920). Reprova se o diâmetro
mudar mais de 1 % ou o centro andar mais de 3 px na troca."""
import glob, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
ORDEM = ['confiante', 'surpreso', 'gargalhada', 'furia', 'deboche', 'ouvindo', 'superior', 'desprezo'] * 2
def disco(path, ycut=None):
    a = np.asarray(Image.open(path).convert('RGB')).astype(int)
    verde = (a[..., 1] > 140) & (a[..., 0] < 60) & (a[..., 2] < 110)
    m = ~verde
    m = ndi.binary_opening(m, iterations=2)
    lab, n = ndi.label(m); ys, xs = np.nonzero(m)
    # cabeça = parte de cima, acima do pescoço (laço): pega a maior componente das linhas de cima até a cintura do disco
    rows = np.nonzero(m.any(1))[0]; top = rows.min()
    # corte no pescoço: primeira linha (descendo do topo) em que a largura cai abaixo de 35 % da largura máxima vista
    # pescoço: linha mais estreita entre a linha mais larga da cabeça e o tronco (busca até 0,9 x a largura da cabeça)
    w = m.sum(1); bot = rows.max(); yh = top + int(np.argmax(w[top:top + int(0.3 * (bot - top))]))
    seg = w[yh:yh + int(0.9 * w[yh])]; cut = yh + int(np.argmin(seg))
    if not m[cut + 40:].any(): cut = rows.max() + 1   # só a cabeça: sem corte
    h = m.copy(); h[cut:] = False
    borda = h & ~ndi.binary_erosion(h); ys, xs = np.nonzero(borda); ymid = (ys.min() + ys.max()) / 2
    if ycut is None: ycut = ymid + 0.12 * (ys.max() - ys.min())   # trecho de arco fixo (do 1º quadro do trecho)
    k = (ys > ycut) & (ys < cut - 6); X, Y = xs[k].astype(float), ys[k].astype(float)
    A = np.c_[2 * X, 2 * Y, np.ones_like(X)]; c = np.linalg.lstsq(A, X**2 + Y**2, rcond=None)[0]
    return c[0], c[1], 2 * np.sqrt(c[2] + c[0]**2 + c[1]**2), cut, ycut
import sys
F = sorted(glob.glob('out/prova-troca/*.png')); R = []
YC = {}
for i, f in enumerate(F):
    seg = i // 80
    cx, cy, d, cut, yc = disco(f, YC.get(seg)); YC.setdefault(seg, yc); R.append(dict(q=i, exp=ORDEM[i // 10], cx=cx, cy=cy, d=d, pescoco=cut))
def relatorio(seg, titulo):
    print(titulo); print('quadro expressão   diâmetro   centro_x  centro_y   (Δ vs quadro anterior)')
    pd = pc = 0
    for j, r in enumerate(seg):
        p = seg[j - 1] if j else r
        dd = 100 * (r['d'] / p['d'] - 1); dc = np.hypot(r['cx'] - p['cx'], r['cy'] - p['cy'])
        troca = j % 10 == 0 and j > 0
        if troca: pd = max(pd, abs(dd)); pc = max(pc, dc)
        if troca or j == 0:
            print(f"{r['q']:4d}  {r['exp']:11s} {r['d']:8.1f}  {r['cx']:8.1f}  {r['cy']:8.1f}   Δd {dd:+.2f} %  Δc {dc:.2f} px{'  <- troca' if troca else ''}")
    return pd, pc
a = relatorio(R[:80], 'A) corpo inteiro (o tronco cobre o queixo: a medida pega a borda visível acima do pescoço)')
b = relatorio(R[80:], 'B) só a cabeça (disco inteiro, medida limpa)')
ok = b[0] <= 1.0 and b[1] <= 3.0
print(f"A: pior salto {a[0]:.2f} % / {a[1]:.2f} px   B: pior salto {b[0]:.2f} % / {b[1]:.2f} px (limites 1 % e 3 px) -> {'PASS' if ok else 'REPROVA'}")
json.dump(R, open('out/prova-troca-medidas.json', 'w'), indent=0, default=float)

# ---- medida 2 (a que o olho vê): registro direto da silhueta de baixo da cabeça entre o quadro antes e depois da troca.
# Busca deslocamento (±8 px, passo 0,25 px por interpolação) e escala (±2 %) que melhor sobrepõem a borda do queixo/bochechas.
def silh(path, ycut, cut):
    a = np.asarray(Image.open(path).convert('RGB')).astype(int)
    m = ~((a[..., 1] > 140) & (a[..., 0] < 60) & (a[..., 2] < 110)); m = ndi.binary_opening(m, iterations=2).astype(float)
    m[:int(ycut)] = 0; m[int(cut) - 6:] = 0
    return ndi.gaussian_filter(m, 1.0)
def salto(f0, f1, ycut, cut):
    """deslocamento sub-pixel (correlação de fase, 1/20 px) entre as silhuetas de baixo da cabeça; escala estimada
    pela razão das larguras da silhueta na faixa medida"""
    from skimage.registration import phase_cross_correlation
    A = silh(f0, ycut, cut); B = silh(f1, ycut, cut)
    ys, xs = np.nonzero(A > 0.5)
    sl = (slice(int(ycut) - 20, min(int(cut) + 20, A.shape[0])), slice(max(xs.min() - 30, 0), xs.max() + 30))
    A, B = A[sl], B[sl]
    sh, _, _ = phase_cross_correlation(A, B, upsample_factor=20, normalization=None)
    wa = (A > 0.5).sum(1); wb = (B > 0.5).sum(1); k = (wa > 0) & (wb > 0)
    return -sh[1], -sh[0], 100 * (np.median(wb[k] / wa[k]) - 1)
print('\nregistro direto da silhueta (antes x depois da troca): deslocamento que sobrepõe as bordas')
piores = {}
for seg, nome in ((0, 'A corpo inteiro'), (1, 'B só a cabeça')):
    pm = 0
    for j in range(1, 8):
        i = seg * 80 + j * 10; r = R[i]
        dx, dy, ds = salto(F[i - 1], F[i], YC[seg], R[i - 1]['pescoco'] if seg == 0 else 1900)
        pm = max(pm, np.hypot(dx, dy)); print(f"  {nome}: quadro {i:3d} {R[i-1]['exp']:>10s} -> {r['exp']:10s} desloc ({dx:+.1f}, {dy:+.1f}) px  largura {ds:+.2f} %")
    piores[nome] = pm
print('pior deslocamento por registro: ' + ', '.join(f'{k} {v:.1f} px' for k, v in piores.items()))
okf = max(piores.values()) <= 2.0 and b[0] <= 1.0
print(f"VEREDITO (registro <= 2 px e diâmetro do crânio <= 1 %): {'PASS' if okf else 'REPROVA'}  "
      "(o centro pelo ajuste de círculo oscila até 3 px porque o contorno desenhado não é um círculo perfeito; o registro direto é a medida do salto)")
# folha visual: a cabeça em cada troca, com o mesmo círculo-guia e a mesma cruz do pescoço
from PIL import ImageDraw
r0 = R[0]; cols = []
for j in range(8):
    i = j * 10; im = Image.open(F[i]).convert('RGB'); g = ImageDraw.Draw(im); rr = r0['d'] / 2
    g.ellipse([r0['cx'] - rr, r0['cy'] - rr, r0['cx'] + rr, r0['cy'] + rr], outline=(255, 30, 30), width=3)
    g.line([r0['cx'] - 30, r0['pescoco'], r0['cx'] + 30, r0['pescoco']], fill=(30, 200, 255), width=4)
    g.line([r0['cx'], r0['pescoco'] - 30, r0['cx'], r0['pescoco'] + 30], fill=(30, 200, 255), width=4)
    c = im.crop((int(r0['cx'] - 420), int(r0['cy'] - 470), int(r0['cx'] + 420), int(r0['pescoco'] + 120))).resize((420, int((r0['pescoco'] + 120 - r0['cy'] + 470) / 2)))
    ImageDraw.Draw(c).text((10, 10), f"q{i} {R[i]['exp']}", fill=(255, 255, 255)); cols.append(c)
W = Image.new('RGB', (420 * 4, cols[0].height * 2))
for k, c in enumerate(cols): W.paste(c, ((k % 4) * 420, (k // 4) * c.height))
W.save('out/prova-troca-quadros.jpg', quality=90)
