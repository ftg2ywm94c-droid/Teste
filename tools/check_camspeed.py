"""Conferência da CÂMERA NUMÉRICA (regra do Bruno, 23/12/2026).

Uso (da raiz do motor):
  PYTHONPATH=$PWD .venv/bin/python /home/user/Teste/tools/check_camspeed.py <história>

Mede a câmera que a engine vai renderizar (as splines das Shots da história, quadro a quadro, 30 fps):
  velocidade da imagem (quadros/s) = giro da mira ÷ fov + deslocamento do olho ÷ altura do quadro na distância do
  foco + variação de escala (ln da lente). Suavizada em 0,1 s.
Teste de velocidade: entre dois picos vizinhos, mínimo ÷ menor dos dois picos tem que ficar entre 10 % e 85 %.
  < 10 %: a câmera quase parou (REPROVA). > 85 %: não há pico (velocidade chapada, movimento sem desenho; REPROVA).
  Também reprova velocidade zero em qualquer quadro (câmera parada) e chave dupla de cena (salto na emenda).
Por beat (Shot) lista: escala inicial→final e máxima (relativa ao início do beat), deslocamento do olho, direção do
deslize na tela (esq./dir.), e os movimentos declarados em CAM_PLAN (curva, início, chegada, palavra).
Escreve <história>/out/camera.json e camera.md; sai com código 1 se reprovar.
"""

import json
import runpy
import sys
from math import radians
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks

from engine.camera import project

story = Path(sys.argv[1]).resolve()
sys.argv = [sys.argv[0]]
g = runpy.run_path(str(story / "scene.py"))
scene = g["scene"]
shots = scene.shots
FPS = 30
end = scene.length

T, E, D, F, R, B, DI = [], [], [], [], [], [], []
for i, sh in enumerate(shots):
    t1 = shots[i + 1].start if i + 1 < len(shots) else end
    ts = np.arange(np.ceil(sh.start * FPS) / FPS, t1 - 1e-6, 1.0 / FPS)
    a = sh.spline(ts)
    for tt, row in zip(ts, a):
        eye, basis, lens, _, focus = project(row)
        T.append(tt); E.append(eye); D.append(-basis[:, 2]); F.append(row[7]); R.append(basis[:, 0]); B.append(sh.name); DI.append(row[6])
T, E, D, F, R = map(np.asarray, (T, E, D, F, R))
dist = np.asarray(DI)

ang = np.arccos(np.clip(np.sum(D[1:] * D[:-1], 1), -1, 1))
v_rot = ang / np.radians(F[1:])
v_tr = np.linalg.norm(np.diff(E, axis=0), axis=1) / (dist[1:] * 2 * np.tan(np.radians(F[1:]) / 2))
v_zoom = np.abs(np.diff(np.log(np.tan(np.radians(F) / 2))))
v = (v_rot + v_tr + v_zoom) * FPS
v = np.concatenate([[v[0]], v])
vs = gaussian_filter1d(v, 3.0)

peaks, _ = find_peaks(vs, prominence=0.06 * vs.max(), distance=int(0.45 * FPS))
pairs = []
fails = []
for a, b in zip(peaks[:-1], peaks[1:]):
    j = a + int(np.argmin(vs[a:b + 1]))
    ratio = vs[j] / min(vs[a], vs[b])
    ok = 0.10 <= ratio <= 0.85
    pairs.append(dict(pico_a=round(float(T[a]), 2), pico_b=round(float(T[b]), 2), vale=round(float(T[j]), 2),
                      v_pico_a=round(float(vs[a]), 3), v_pico_b=round(float(vs[b]), 3), v_vale=round(float(vs[j]), 3),
                      razao_pct=round(100 * float(ratio), 1), resultado="PASS" if ok else "FAIL"))
    if not ok:
        fails.append(pairs[-1])
stopped = [round(float(t), 2) for t, x in zip(T, v) if x < 1e-4]
# salto na emenda entre cenas: velocidade de um quadro > 4x a mediana local
jumps = [round(float(T[i]), 2) for i in range(2, len(v) - 2) if v[i] > 4 * np.median(v[i - 2:i + 3]) + 0.05 and B[i] != B[i - 1]]

beats = []
for sh in shots:
    idx = [i for i, b in enumerate(B) if b == sh.name]
    if not idx:
        continue
    k0, k1 = idx[0], idx[-1]
    sc = np.tan(np.radians(F[k0]) / 2) / np.tan(np.radians(F[idx]) / 2)
    disp = E[k1] - E[k0]
    side = float(np.dot(disp, R[k0]))
    beats.append(dict(beat=sh.name, de=round(float(T[k0]), 2), ate=round(float(T[k1]), 2),
                      escala_ini=1.0, escala_fim=round(float(sc[-1]), 3), escala_max=round(float(sc.max()), 3),
                      escala_min=round(float(sc.min()), 3),
                      desloc_olho_m=round(float(np.linalg.norm(disp)), 2), caminho_olho_m=round(float(np.linalg.norm(np.diff(E[idx], axis=0), axis=1).sum()), 2),
                      deslize="direita" if side > 0.15 else "esquerda" if side < -0.15 else "frente/trás",
                      v_media=round(float(v[idx].mean()), 3), v_min=round(float(v[idx].min()), 3)))
plan = g.get("CAM_PLAN", [])
res = "PASS" if not fails and not stopped and not jumps else "FAIL"
out = dict(teste_velocidade=pairs, reprovados=fails, quadros_parados=stopped[:50], saltos_na_emenda=jumps,
           beats=beats, movimentos=plan, resultado=res)
(story / "out").mkdir(exist_ok=True)
(story / "out" / "camera.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))

L = ["# Câmera numérica: conferência", "", f"Resultado: **{res}**", "",
     "## Câmera de cada beat (medida na spline que a engine renderiza)", "",
     "| beat | de–até (s) | escala ini→fim (máx) | olho: desloc./caminho (m) | deslize | v média (quadros/s) |", "|---|---|---|---|---|---|"]
for b in beats:
    L.append(f"| {b['beat']} | {b['de']:.2f}–{b['ate']:.2f} | 1,00→{b['escala_fim']:.2f} ({b['escala_max']:.2f}) | "
             f"{b['desloc_olho_m']:.1f} / {b['caminho_olho_m']:.1f} | {b['deslize']} | {b['v_media']:.2f} |".replace(".", ","))
if plan:
    L += ["", "## Movimentos declarados", "", "| beat | movimento | curva | início→chegada (s) | duração | palavra | olho (m) | alvo (m) | escala |",
          "|---|---|---|---|---|---|---|---|---|"]
    for m in plan:
        L.append(f"| {m['beat']} | {m['movimento']} | {m['curva']} | {m['inicio']:.2f}→{m['chegada']:.2f} | {m['duracao']:.2f} | "
                 f"{m['palavra']} | {m['desloc_olho_m']:.1f} | {m['desloc_alvo_m']:.1f} | ×{m['escala']:.2f} |")
L += ["", "## Teste de velocidade (mínimo entre picos ÷ menor pico: 10–85 %)", "",
      "| pico A (s) | vale (s) | pico B (s) | razão | resultado |", "|---|---|---|---|---|"]
for p in pairs:
    L.append(f"| {p['pico_a']:.2f} | {p['vale']:.2f} | {p['pico_b']:.2f} | {p['razao_pct']:.1f} % | {p['resultado']} |".replace(".", ",", 3))
L += ["", f"Quadros com câmera parada: {len(stopped)}. Saltos na emenda entre cenas: {len(jumps)}."]
(story / "out" / "camera.md").write_text("\n".join(L) + "\n")
print("\n".join(L[:4]))
print(f"picos {len(peaks)}, pares {len(pairs)}, reprovados {len(fails)}, parados {len(stopped)}, saltos {len(jumps)}")
for f in fails:
    print("  FAIL", f)
sys.exit(0 if res == "PASS" else 1)
