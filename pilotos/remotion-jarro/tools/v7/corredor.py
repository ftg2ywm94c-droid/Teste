"""Geometria do palácio para a câmera andar com parallax: a imagem aprovada (limpa) é projetada a partir da câmera
original C0 sobre um corredor-caixa ajustado ao ponto de fuga (piso, parede esq., parede dir., teto, fundo).
Unidades: metros. Altura de C0 = 2,8 m (v7: escala real medida nos objetos da imagem: jarro de chão 0,87 m, banco 0,49 m, degrau 0,17 m, pé-direito 5,4 m; ver tools/v7/medir_escala.py).
Saída: public/v7/corredor.json (vértices, uv, triângulos) + dados da câmera C0."""
import json, numpy as np
W, H = 1152, 2048
FOVV = 55.0; f = (H / 2) / np.tan(np.radians(FOVV / 2)); cx0, cy0 = W / 2, H / 2
VP = (680.0, 600.0)                    # ponto de fuga do corredor (medido nas linhas do piso/teto)
h = 2.8
def dcam(u, v): return np.stack([(u - cx0) / f, -(v - cy0) / f, -np.ones_like(u)], -1)
n = dcam(np.array(VP[0]), np.array(VP[1])); n = n / np.linalg.norm(n)
Zc = -n; yc = np.array([0, 1.0, 0]); U = yc - yc.dot(n) * n; U /= np.linalg.norm(U); Xc = np.cross(U, Zc)
R = np.stack([Xc, U, Zc])              # linhas: eixos do mundo em coordenadas de câmera -> mundo = R @ c
def mundo(u, v):
    d = dcam(u, v) @ R.T; return d / np.linalg.norm(d, axis=-1, keepdims=True)
cam = np.array([0, h, 0.0])
def piso_pt(u, v):
    d = mundo(np.array(u, float), np.array(v, float)); t = -h / d[1]; return cam + t * d
# paredes: junções medidas na imagem (pé da parede esquerda em (300,1000); direita em (900,950)); teto pela junção (395,330)
XL = piso_pt(300, 1000)[0]; XR = piso_pt(900, 950)[0]
dj = mundo(np.array(395.), np.array(330.)); tj = (XL - cam[0]) / dj[0]; C = cam[1] + tj * dj[1]
ZF = -45.0
STEP = 8
us = np.arange(0, W + 1, STEP, dtype=float); vs = np.arange(0, H + 1, STEP, dtype=float)
UU, VV = np.meshgrid(us, vs); D = mundo(UU, VV)
T = np.full(UU.shape, np.inf)
def cand(t):
    t = np.where(t > 0, t, np.inf); return t
with np.errstate(divide='ignore', invalid='ignore'):
    T = np.minimum(T, cand((0 - h) / D[..., 1]))
    T = np.minimum(T, cand((C - h) / D[..., 1]))
    T = np.minimum(T, cand((XL - 0) / D[..., 0]))
    T = np.minimum(T, cand((XR - 0) / D[..., 0]))
    T = np.minimum(T, cand((ZF - 0) / D[..., 2]))
P = cam + T[..., None] * D
ny, nx = UU.shape
uv = np.stack([UU / W, 1 - VV / H], -1)
idx = np.arange(ny * nx).reshape(ny, nx)
a, b, c_, d_ = idx[:-1, :-1], idx[:-1, 1:], idx[1:, :-1], idx[1:, 1:]
tri = np.stack([a, c_, b, b, c_, d_], -1).reshape(-1)
# ponto do Rafael desenhado (pés em 450,1735) e alguns pontos de referência
ref = {k: piso_pt(*p).round(3).tolist() for k, p in {'rafael_original': (450, 1735), 'base_imagem_centro': (576, 2048)}.items()}
# orientação de C0 para o Three.js: olha para cam + (-Zc em mundo) ... a direção do eixo óptico em mundo = R @ (0,0,-1)
fwd = R @ np.array([0, 0, -1.0]); up = R @ np.array([0, 1.0, 0])
J = dict(W=W, H=H, fovv=FOVV, cam=cam.tolist(), fwd=fwd.round(6).tolist(), up=up.round(6).tolist(), XL=float(XL), XR=float(XR), C=float(C), ZF=ZF,
         ref=ref, pos=P.astype(np.float32).round(4).reshape(-1).tolist(), uv=uv.astype(np.float32).round(5).reshape(-1).tolist(), tri=tri.tolist())
json.dump(J, open('public/v7/corredor.json', 'w'))
print('XL %.2f XR %.2f teto %.2f' % (XL, XR, C), 'fwd', fwd.round(3), 'ref', ref, 'verts', ny * nx)
