"""Mede objetos da imagem aprovada do palácio na geometria do corredor (câmera C0 a h metros do chão):
altura real de um objeto vertical = base no piso (u, v_base) + topo (u, v_topo). Escala linear em h.
uso: python3 tools/v7/medir_escala.py [h]"""
import sys, numpy as np
sys.argv += [] ; H0 = float(sys.argv[1]) if len(sys.argv) > 1 else 3.3
exec(open('tools/v6/tapete.py').read().split('src = ')[0].replace('h = 3.3', f'h = {H0}'))
def altura(u, vb, vt):
    P = piso(u, vb); lo, hi = 0.0, 50.0
    for _ in range(60):
        m = (lo + hi) / 2; _, v = imagem(P + np.array([0, m, 0]))
        if v > vt: lo = m
        else: hi = m
    return (lo + hi) / 2, P
OBJ = [  # nome, u, v_base, v_topo, referência de escala real
  ('jarro de chão no meio (470–525)', 497, 840, 768, 'jarro grande de chão ≤ 0,90 m'),
  ('jarrinho no meio (478–492)', 485, 842, 812, 'jarro de mesa 0,30–0,45 m'),
  ('banco/aparador da esquerda (perna)', 345, 1238, 1133, 'assento 0,45 / mesa 0,75 m'),
  ('mesinha do braseiro à direita', 842, 945, 862, 'mesa 0,75 m'),
  ('degraus do fundo (base→topo, 4 degraus)', 660, 790, 745, 'degrau 0,15–0,18 m cada'),
  ('arco do fundo (piso→topo do vão)', 668, 745, 432, 'porta 2,10 m (arco monumental: maior)'),
]
print(f'câmera C0 a {H0} m do chão')
for n, u, vb, vt, ref in OBJ:
    a, P = altura(u, vb, vt); print(f'  {n}: {a:.2f} m  (a {-P[2]:.1f} m da câmera)  [{ref}]')
d = dcam(np.array(395.), np.array(330.)) @ R.T; XL = piso(300, 1000)[0]; t = (XL - cam[0]) / d[0]; print(f'  pé-direito (junção teto/parede esq.): {cam[1] + t * d[1]:.2f} m  [4–6 m]')
