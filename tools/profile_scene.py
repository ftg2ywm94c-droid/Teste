"""Perfil EXTRA (do Claude): custo de montar a cena por quadro (CPU/Python), sem renderizar.

Uso (da raiz do motor): PYTHONPATH=$PWD .venv/bin/python profile_scene.py <história> [raio_detalhe ...]
Mede, por plano: tempo médio de scene.geometry() por quadro, triângulos dinâmicos por quadro, carros e motoristas.
"""
import json
import runpy
import sys
import time
from pathlib import Path

import numpy as np

from engine.camera import project
from engine.core import Mesh

story = Path(sys.argv[1])
radii = [float(x) for x in sys.argv[2:]] or [None]
g = runpy.run_path(str(story / "scene.py"))
scene, ST = g["scene"], g["STATS"]
t0 = time.perf_counter()
static = Mesh()
static.eye = np.zeros(3)
scene.world(static)
world_s = time.perf_counter() - t0
out = {"mundo_fixo": {"segundos": round(world_s, 2), "triangulos": int(ST.get("world_tris", 0))}, "planos": {}}
for R in radii:
    if R is not None:
        g["DETAIL_R"] = R
        g["car"].__globals__["DETAIL_R"] = R
    key = f"raio_detalhe_{R if R is not None else g['DETAIL_R']}"
    out["planos"][key] = {}
    for sh in scene.shots:
        ts = np.linspace(sh.start + 0.05, sh.start + 0.95, 8)
        dt, tris = [], []
        for t in ts:
            eye = np.asarray(project(sh.spline(t))[0], float)
            a = time.perf_counter()
            m = scene.geometry(t, eye, sh)
            dt.append(time.perf_counter() - a)
            tris.append(ST["tris"])
        out["planos"][key][sh.name] = {"ms_por_quadro": round(1000 * float(np.median(dt)), 1),
                                       "triangulos_dinamicos": int(np.median(tris)),
                                       "carros": ST["cars"], "motoristas_2D": ST["drivers"]}
print(json.dumps(out, indent=1, ensure_ascii=False))
(story / "out" / "perfil-cena.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
