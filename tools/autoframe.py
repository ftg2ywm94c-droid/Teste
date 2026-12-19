"""Enquadramento automático EXTRA (do Claude, não da engine): para cada plano com personagens, procura o menor
recuo da câmera (f) e a menor inclinação para baixo (theta, graus) que tiram todo corpo/rosto da caixa da legenda
(0,64-0,735 da altura, largura da palavra), sem cortar a cabeça no topo. Grava <história>/framing.json, que a
cena aplica às chaves de câmera de cada plano (transformação constante por plano: não muda tranco nem rotação).

Uso (da raiz do motor): PYTHONPATH=$PWD .venv/bin/python autoframe.py <história>
"""

import json
import os
import runpy
import sys
from pathlib import Path

import numpy as np

import engine.animation
import engine.characters
from engine.camera import project

os.environ["E_SE_NOFRAME"] = "1"
story = Path(sys.argv[1])
heads = []
_orig = engine.characters.pose


def rec(m, t, spec, o, *a, **k):
    out = _orig(m, t, spec, o, *a, **k)
    who = k.get("id") or spec.name
    heads.append((who, np.asarray(out[0], float), None if str(who).startswith("dr") else np.asarray(o, float)))
    return out


engine.characters.pose = rec
engine.animation.pose = rec
import examples.avalanche.scene as AV  # noqa: E402

_sk, _tu = AV.skier, AV.tourist


def skier_rec(m, t):
    out = _sk(m, t)
    p, _ = AV.run(t)
    heads.append(("esquiador77", np.asarray(p, float) + np.array([0, 2.9, 0]), np.asarray(p, float)))
    return out


def tourist_rec(m, t, z, floor, who):
    out = _tu(m, t, z, floor, who)
    feet = np.array([5.58, AV.base + floor, z])
    heads.append((f"hospede{z}/{floor}", feet + np.array([0, 2.9, 0]), feet))
    return out


AV.skier, AV.tourist = skier_rec, tourist_rec
scene = runpy.run_path(str(story / "scene.py"))["scene"]
words = json.loads((story / "words.json").read_text(encoding="utf-8"))
spans = []
for a, b in zip(words, words[1:] + [None]):
    end = b["s"] if b and b["s"] - a["e"] < 0.6 else a["e"] + 0.25
    spans.append((a["s"], end, a["w"]))
up = np.array([0.0, 1.0, 0.0])
BAND = (0.625, 0.75)  # caption box plus a small margin


ZOOM = {"irmao", "culpado", "hotel", "portas"}  # walls behind the camera: widen the lens instead of pulling back
MODE = {"zoom": False}


def transform(state, f, th, ps=0.0):
    s = np.array(state, float)
    eye, d, focus = s[:3], s[3:6] / np.linalg.norm(s[3:6]), s[6]
    aim = eye + d * focus
    if MODE["zoom"]:
        s[7] = np.rad2deg(2 * np.arctan(np.tan(np.deg2rad(s[7]) / 2) * f))
        f = 1.0
    eye = aim - d * focus * f
    right = np.cross(d, up)
    right /= np.linalg.norm(right)
    a = np.deg2rad(th)
    d2 = d * np.cos(a) + np.cross(right, d) * np.sin(-a)  # pitch down
    b = np.deg2rad(ps)
    d2 = d2 * np.cos(b) + np.cross(up, d2) * np.sin(b) + up * np.dot(up, d2) * (1 - np.cos(b))  # pan
    s[:3], s[3:6], s[6] = eye, d2, focus * f
    return s


samples = {}
for f in list(scene.frames())[::2]:
    t = f / scene.fps
    word = next((w for s0, e0, w in spans if s0 <= t < e0), None)
    shot = scene.shot(f)
    state = shot.spline(t)
    eye = np.asarray(project(state)[0], float)
    heads.clear()
    scene.geometry(t, eye, shot)
    if heads:
        samples.setdefault(shot.name, []).append((t, word, np.array(state, float), list(heads)))


def boxes(state, hs, word):
    _, basis, _, vp, _ = project(state)
    B = np.asarray(basis)
    res = []
    for who, h, feet in hs:
        pts = [h + B[:, 1] * 0.62, h - B[:, 1] * 0.6] + ([feet] if feet is not None else [])
        P = []
        for q in pts:
            c = vp @ np.r_[q, 1.0]
            if c[3] > 0:
                P.append((c[0] / c[3], (1 - c[1] / c[3]) / 2))
        ch = vp @ np.r_[h, 1.0]
        if len(P) < 2 or ch[3] <= 0:
            res.append(None)
            continue
        cw = vp @ np.r_[h + B[:, 0] * 0.65, 1.0]
        hw = abs(cw[0] / cw[3] - ch[0] / ch[3])
        xs, ys = [p[0] for p in P], [p[1] for p in P]
        res.append((min(xs) - hw, max(xs) + hw, min(ys), max(ys), ch[0] / ch[3], (1 - ch[1] / ch[3]) / 2, hw))
    return res


def score(items, f, th, ps):
    bad, cut = 0, 0
    for t, word, state, hs, orig in items:
        half = min(0.95, 0.075 * len(word) + 0.1) if word else 0
        for bx, ob in zip(boxes(transform(state, f, th, ps), hs, word), orig):
            seen = ob is not None and abs(ob[4]) < 0.95 and 0.0 < ob[5] < 1.0 and ob[6] > 0.04 and ob[2] >= 0.01
            if seen and (bx is None or bx[2] < 0.01 or abs(bx[4]) > 0.9 - bx[6] or bx[5] > 0.98):
                cut += 1  # a character that was in frame lost its head or left the frame
            if bx is None:
                continue
            x0, x1, y0, y1 = bx[:4]
            if not (x1 > -1 and x0 < 1 and y1 > 0 and y0 < 1):
                continue
            if word and x1 > -half and x0 < half and y1 > BAND[0] and y0 < BAND[1]:
                bad += 1
    return bad, cut


only = set(sys.argv[2:])
out = json.loads((story / "framing.json").read_text()) if only and (story / "framing.json").exists() else {}
for name, raw in samples.items():
    if only and name not in only:
        continue
    out.pop(name, None)
    MODE["zoom"] = name in ZOOM
    items = [(t, w, st, hs, boxes(st, hs, w)) for t, w, st, hs in raw]
    base_bad, _ = score(items, 1.0, 0.0, 0.0)
    if base_bad == 0:
        continue
    best = None
    cap = {"avalanche": 1.2, "estrela": 2.0}.get(name, 1.9 if name in ZOOM else 3.0)  # keep the reference camera / stay out of walls
    for f in np.arange(1.0, cap + 0.01, 0.1):
        for th in np.arange(0.0, 21.1, 1.5):
            for ps in (-12.0, -7.0, -3.5, 0.0, 3.5, 7.0, 12.0):
                bad, cut = score(items, f, th, ps)
                cost = bad * 100 + cut * 400 + (f - 1) * 10 + th / 3 + abs(ps) / 3
                if best is None or cost < best[0]:
                    best = (cost, round(float(f), 2), round(float(th), 1), ps, bad, cut)
    out[name] = {"zoom": name in ZOOM, "f": best[1], "theta": best[2], "pan": best[3], "antes": base_bad, "depois": best[4],
                 "cabeca_cortada": best[5]}
    print(f"{name:<10} f={best[1]:.2f} theta={best[2]:4.1f} pan={best[3]:5.1f}  sobreposições {base_bad} -> {best[4]}"
          f"  cabeça cortada {best[5]}", flush=True)
(story / "framing.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
