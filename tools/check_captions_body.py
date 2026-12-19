"""Teste EXTRA (do Claude, não da engine): legenda sobre rosto ou corpo, com oclusão.

Uso (da raiz do motor): PYTHONPATH=$PWD .venv/bin/python check_captions_body.py <história> [passo]

Em cada `passo` quadros com palavra na tela, amostra o corpo de cada personagem (registrado no pose()):
uma coluna de pontos dos pés até o topo da cabeça, com a largura do corpo (0,5) e da cabeça (0,65).
Cada ponto projetado dentro da caixa da legenda (centro 0,685 da altura, faixa 0,64-0,735, largura pelo
número de letras) conta como sobreposição, a menos que o mundo fixo esconda o ponto (raio câmera->ponto bate
antes: a borda da mesa nos closes, por exemplo). Adereços animados não escondem nada (teste conservador).
Escreve <história>/out/legendas-corpo.json e sai com código 1 se houver sobreposição visível.
"""

import json
import runpy
import sys
from pathlib import Path

import numpy as np

import engine.animation
import engine.characters
from engine.camera import project
from engine.core import Mesh

sys.path.insert(0, str(Path(__file__).parent))
story = Path(sys.argv[1])
step = int(sys.argv[2]) if len(sys.argv) > 2 else 3
bodies = []
_orig = engine.characters.pose


def rec(m, t, spec, o, *a, **k):
    out = _orig(m, t, spec, o, *a, **k)
    bodies.append((k.get("id") or spec.name, np.asarray(out[0], float), np.asarray(o, float)))
    return out


engine.characters.pose = rec
engine.animation.pose = rec
scene = runpy.run_path(str(story / "scene.py"))["scene"]
words = json.loads((story / "words.json").read_text(encoding="utf-8"))

static = Mesh()
static.eye = np.zeros(3)
scene.world(static)
v, i = static.pack()
S = np.asarray(v[:, :3], float)[np.asarray(i).reshape(-1, 3)]
S_lo, S_hi = S.min(1), S.max(1)


def occluded(eye, p):
    d = p - eye
    L = float(np.linalg.norm(d))
    d /= L
    lo, hi = np.minimum(eye, p), np.maximum(eye, p)
    T = S[np.all((S_lo <= hi) & (S_hi >= lo), axis=1)]
    if len(T) == 0:
        return False
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    h = np.cross(d, e2)
    a = (e1 * h).sum(1)
    ok = np.abs(a) > 1e-10
    f = np.where(ok, 1 / np.where(ok, a, 1), 0)
    s = eye - T[:, 0]
    u = f * (s * h).sum(1)
    q = np.cross(s, e1)
    w = f * (q * d).sum(1)
    t = f * (e2 * q).sum(1)
    return bool((ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (t > 1e-3) & (t < L - 0.12)).any())


spans = []
for a, b in zip(words, words[1:] + [None]):
    end = b["s"] if b and b["s"] - a["e"] < 0.6 else a["e"] + 0.25
    spans.append((a["s"], end, a["w"]))
band = (0.64, 0.735)
hits, tested = [], 0
for f in list(scene.frames())[::step]:
    t = f / scene.fps
    word = next((w for s0, e0, w in spans if s0 <= t < e0), None)
    if word is None:
        continue
    tested += 1
    half = min(0.95, 0.075 * len(word) + 0.06)
    shot = scene.shot(f)
    eye, basis, lens, vp, focus = project(shot.spline(t))
    eye = np.asarray(eye, float)
    B = np.asarray(basis)
    bodies.clear()
    scene.geometry(t, eye, shot)
    for who, h, o in bodies:
        top = h + np.array([0, 0.6, 0])
        n = max(2, int(np.linalg.norm(top - o) / 0.15))
        worst = None
        for k in range(n + 1):
            c = o + (top - o) * k / n
            face = c[1] > h[1] - 0.6
            for sx in (-1, 0, 1):
                p = c + B[:, 0] * sx * (0.65 if face else 0.5)
                q = vp @ np.r_[p, 1.0]
                if q[3] <= 0:
                    continue
                x, y = q[0] / q[3], (1 - q[1] / q[3]) / 2
                if -half < x < half and band[0] < y < band[1] and not occluded(eye, p):
                    worst = "rosto" if face else (worst or "corpo")
        if worst:
            hits.append({"t": round(t, 2), "plano": shot.name, "quem": who, "parte": worst, "palavra": word})
rep = {"teste": "EXTRA (Claude) - não é check da engine", "quadros_com_legenda_testados": tested,
       "sobreposicoes_visiveis": len(hits), "detalhe": hits, "resultado": "PASS" if not hits else "FAIL"}
(story / "out" / "legendas-corpo.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
by = {}
for x in hits:
    by.setdefault((x["plano"], x["quem"], x["parte"]), []).append(x["t"])
for (p, w, part), ts in sorted(by.items(), key=lambda kv: kv[1][0]):
    print(f"{p:<12} {w:<10} {part:<6} {len(ts):3d} quadros  {ts[0]:.2f}-{ts[-1]:.2f}s")
print(rep["resultado"], tested, "quadros testados")
sys.exit(0 if not hits else 1)
