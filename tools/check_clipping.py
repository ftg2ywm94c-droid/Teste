"""Teste EXTRA (do Claude, não da engine): câmera e personagens dentro de geometria.

Uso (da raiz do motor):  PYTHONPATH=$PWD .venv/bin/python /home/user/Teste/tools/check_clipping.py <pasta-da-história> [passo]

Mede, a cada `passo` quadros (padrão 3):
  1. câmera: distância da câmera à superfície mais próxima (mundo fixo + tudo que é animado no quadro).
     FALHA se < 0,10 (o plano próximo da engine é 0,06: abaixo disso a câmera corta a malha).
     FALHA se a câmera está "fechada": os 6 raios dos eixos batem em geometria fixa a menos de 12 unidades
     (sinal de câmera dentro de casa, torre ou parede).
  2. cabeças: centro de cada cabeça de personagem (registrado no pose()) contra o mundo fixo.
     FALHA se uma superfície fixa passa a menos de 0,30 do centro (a cabeça mede ~1,1 de largura),
     ou se a cabeça está "fechada" pelos 6 raios a menos de 3 unidades.
  3. pés apoiados (contatos da engine): FALHA se há superfície fixa mais de 0,12 acima do calcanhar
     (pé enterrado) ou se o chão mais próximo abaixo está a mais de 0,15 (pé flutuando).
Limite conhecido: cabeças e pés são comparados só com o mundo fixo (não com adereços animados).
Escreve <história>/out/clipping.json e sai com código 1 se algo falhar.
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

story = Path(sys.argv[1])
step = int(sys.argv[2]) if len(sys.argv) > 2 else 3

# ---- record head centres from every pose() call
heads = []
_orig_pose = engine.characters.pose


def _rec_pose(m, t, spec, o, *a, **k):
    out = _orig_pose(m, t, spec, o, *a, **k)
    heads.append((k.get("id") or spec.name, np.asarray(out[0], float)))
    return out


def _patch():
    for mod in list(sys.modules.values()):
        try:
            if getattr(mod, "pose", None) is _orig_pose:
                mod.pose = _rec_pose
        except Exception:
            pass


engine.characters.pose = _rec_pose
engine.animation.pose = _rec_pose
g = runpy.run_path(str(story / "scene.py"))
scene = g["scene"]
if isinstance(scene, dict):
    scene = next(iter(scene.values()))


def tris_of(m, support=False):
    """Triângulos do mesh. support=True: só os animados que sustentam um pé, declarados em CONTACT_SUPPORT_K
    (prancha, carro). Nunca o boneco: o próprio sapato esconderia um pé flutuando."""
    p = m.pack()
    if p is None:
        return np.zeros((0, 3, 3))
    v, i = p
    i = np.asarray(i).reshape(-1, 3)
    if support:
        i = i[np.isin(np.asarray(v[i[:, 0], 9]).round().astype(int), list(SUPPORT))]
    return np.asarray(v[:, :3], float)[i]


SUPPORT = set(g.get("CONTACT_SUPPORT_K", ()))  # apoios animados (prancha, carro)
static = Mesh()
static.eye = np.zeros(3)
scene.world(static)
S = tris_of(static)
S_lo, S_hi = S.min(1), S.max(1)


def near(T, lo, hi, p, r):
    k = np.all((lo <= p + r) & (hi >= p - r), axis=1)
    return T[k]


def point_tri_dist(p, T):
    """Exact distance from point p to each triangle (Ericson, vectorised)."""
    if len(T) == 0:
        return np.inf
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    ab, ac, ap = b - a, c - a, p - a
    d1, d2 = (ab * ap).sum(1), (ac * ap).sum(1)
    bp = p - b
    d3, d4 = (ab * bp).sum(1), (ac * bp).sum(1)
    cp = p - c
    d5, d6 = (ab * cp).sum(1), (ac * cp).sum(1)
    va = d3 * d6 - d5 * d4
    vb = d5 * d2 - d1 * d6
    vc = d1 * d4 - d3 * d2
    den = np.where(np.abs(va + vb + vc) < 1e-12, 1e-12, va + vb + vc)
    v = vb / den
    w = vc / den
    q = a + ab * v[:, None] + ac * w[:, None]
    eps = 1e-12
    q = np.where(((d1 <= 0) & (d2 <= 0))[:, None], a, q)
    q = np.where(((d3 >= 0) & (d4 <= d3))[:, None], b, q)
    q = np.where(((d6 >= 0) & (d5 <= d6))[:, None], c, q)
    m_ab = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    q = np.where(m_ab[:, None], a + ab * (d1 / (d1 - d3 + eps))[:, None], q)
    m_ac = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    q = np.where(m_ac[:, None], a + ac * (d2 / (d2 - d6 + eps))[:, None], q)
    m_bc = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
    q = np.where(m_bc[:, None], b + (c - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6) + eps))[:, None], q)
    return float(np.sqrt(((q - p) ** 2).sum(1)).min())


def ray_hit(p, d, T, maxd):
    """Nearest hit distance along ray p + s d (0 < s <= maxd) against triangles T (Möller–Trumbore)."""
    if len(T) == 0:
        return np.inf
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    h = np.cross(d, e2)
    a = (e1 * h).sum(1)
    ok = np.abs(a) > 1e-10
    f = np.where(ok, 1 / np.where(ok, a, 1), 0)
    s = p - T[:, 0]
    u = f * (s * h).sum(1)
    q = np.cross(s, e1)
    v = f * (q * d).sum(1)
    t = f * (e2 * q).sum(1)
    hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-4) & (t <= maxd)
    return float(t[hit].min()) if hit.any() else np.inf


AXES = [np.array(x, float) for x in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]


def enclosed(p, R):
    box = near(S, S_lo, S_hi, p, R)
    return all(ray_hit(p, d, box, R) < R for d in AXES)


report = {"camera": [], "heads": [], "feet": []}
head_count = 0
worst = {"camera": (np.inf, None), "head": (np.inf, None)}
for f in list(scene.frames())[::step]:
    t = f / scene.fps
    shot = scene.shot(f)
    eye = np.asarray(project(shot.spline(t))[0], float)
    heads.clear()
    m = scene.geometry(t, eye, shot)
    D = tris_of(m)
    DS = tris_of(m, support=True)
    cam_d = min(point_tri_dist(eye, near(S, S_lo, S_hi, eye, 1.5)),
                point_tri_dist(eye, D[np.all((D.min(1) <= eye + 1.5) & (D.max(1) >= eye - 1.5), axis=1)]) if len(D) else np.inf)
    if cam_d < 1.2:                                   # passagem perto (informativo: rosto/objeto grande na borda)
        report.setdefault("passagens_perto", []).append({"t": round(t, 2), "shot": shot.name, "value": round(cam_d, 3)})
    if cam_d < worst["camera"][0]:
        worst["camera"] = (cam_d, (round(t, 2), shot.name))
    if cam_d < 0.10:
        report["camera"].append({"t": round(t, 2), "shot": shot.name, "problem": "clearance", "value": round(cam_d, 3)})
    if enclosed(eye, 12.0):
        report["camera"].append({"t": round(t, 2), "shot": shot.name, "problem": "enclosed"})
    head_count += len(heads)
    for name, h in heads:
        hd = point_tri_dist(h, near(S, S_lo, S_hi, h, 0.6))
        if hd < worst["head"][0]:
            worst["head"] = (hd, (round(t, 2), shot.name, name))
        if hd < 0.30 or enclosed(h, 3.0):
            report["heads"].append({"t": round(t, 2), "shot": shot.name, "who": name,
                                    "problem": "enclosed" if hd >= 0.30 else "surface", "value": round(hd, 3)})
    for c in m.contacts:
        who, side, plant, heel, toe = c
        heel = np.asarray(heel, float)
        box = near(S, S_lo, S_hi, heel, 1.0)
        above = ray_hit(heel, np.array([0, 1.0, 0]), box, 1.0)  # "enterrado": só o cenário fixo (o próprio sapato é animado)
        if len(DS):  # apoio animado também vale para "flutuando" (prancha, carro): pé sobre a prancha não flutua
            dn = DS[np.all((DS.min(1) <= heel + 1.0) & (DS.max(1) >= heel - 1.0), axis=1)]
            box = np.concatenate([box, dn]) if len(dn) else box
        toe = np.asarray(toe, float)
        below = min(ray_hit(q + np.array([dx, 0.02, dz]), np.array([0, -1.0, 0]), box, 1.0)
                    for q in (heel, toe, (heel + toe) / 2) for dx, dz in ((0, 0), (0.04, 0.03), (-0.04, -0.03)))
        floating = below - 0.02 > 0.15
        if floating or (above < 1.0 and above > 0.12):
            report["feet"].append({"t": round(t, 2), "shot": shot.name, "who": who, "side": side,
                                   "problem": "floating" if floating else "buried",
                                   "value": round(float(below - 0.02 if floating else above), 3)})

summary = {
    "test": "EXTRA (Claude) - não é check da engine",
    "frames_tested": len(list(scene.frames())[::step]),
    "camera_min_clearance": round(worst["camera"][0], 3), "camera_min_at": worst["camera"][1],
    "head_min_clearance": round(worst["head"][0], 3) if worst["head"][0] < 0.6 else "> 0.6 (nenhuma superfície fixa a menos de 0,6)",
    "head_min_at": worst["head"][1], "head_samples": head_count,
    "camera_failures": len(report["camera"]), "head_failures": len(report["heads"]),
    "feet_failures": len(report["feet"]),
}
summary["result"] = "PASS" if not (report["camera"] or report["heads"] or report["feet"]) else "FAIL"
(story / "out").mkdir(exist_ok=True)
(story / "out" / "clipping.json").write_text(json.dumps({"summary": summary, **report}, indent=1, ensure_ascii=False))
print(json.dumps(summary, indent=1, ensure_ascii=False))
for k in ("camera", "heads", "feet"):
    rows = report[k]
    shots = sorted({r["shot"] for r in rows})
    print(f"{k}: {len(rows)} falhas" + (f" em {shots}" if rows else ""))
    for r in rows:
        print("   ", r)
sys.exit(0 if summary["result"] == "PASS" else 1)
