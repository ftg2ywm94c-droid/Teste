"""Conferências EXTRA (do Claude, não da engine):
  1. âncoras: em que plano cai cada palavra-chave (pelo words.json) e se é o plano previsto;
  2. legendas x rostos: em cada quadro com palavra na tela, projeta o centro de cada cabeça (registrada no pose())
     e verifica se o rosto cruza a caixa da legenda (a engine desenha a palavra centrada em 0,685 da altura).

Uso (da raiz do motor): PYTHONPATH=$PWD .venv/bin/python check_anchors_captions.py <história> <âncoras.json>
"""

import json
import runpy
import sys
from pathlib import Path

import numpy as np

import engine.animation
import engine.characters
from engine.camera import project

story = Path(sys.argv[1])
expected = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
heads = []
_orig = engine.characters.pose


def rec(m, t, spec, o, *a, **k):
    out = _orig(m, t, spec, o, *a, **k)
    who = k.get("id") or spec.name
    seated = str(who).startswith("dr")
    heads.append((who, np.asarray(out[0], float), None if seated else np.asarray(o, float)))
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


def norm(w):
    return w.lower().strip(".,:;?!")


rows = []
ok_all = True
for key, (t_exp, shot_exp) in expected.items():
    hit = [w for w in words if norm(w["w"]) == norm(key) and abs(w["s"] - t_exp) < 0.3]
    t = hit[0]["s"] if hit else t_exp
    f = round(t * scene.fps)
    shot = scene.shot(f).name
    ok = shot == shot_exp
    ok_all &= ok
    rows.append({"palavra": key, "t": round(t, 2), "plano": shot, "previsto": shot_exp, "ok": ok})

# caption visibility windows (word on screen from its start to the next start, gaps > 0.6 s are empty)
spans = []
for a, b in zip(words, words[1:] + [None]):
    end = b["s"] if b and b["s"] - a["e"] < 0.6 else a["e"] + 0.25
    spans.append((a["s"], end))


def on_screen(t):
    return any(s <= t < e for s, e in spans)


band = (0.64, 0.735)  # caption glyph box, measured on rendered frames (centre 0.685 of the height)


def word_at(t):
    for (s0, e0), w in zip(spans, words):
        if s0 <= t < e0:
            return w["w"]
    return None


overlaps = []
frames = list(scene.frames())[::3]
for f in frames:
    t = f / scene.fps
    word = word_at(t)
    if word is None:
        continue
    half = min(0.95, 0.075 * len(word) + 0.06)  # half-width of the caption in NDC (-1..1)
    shot = scene.shot(f)
    eye, basis, lens, vp, focus = project(shot.spline(t))
    B_ = np.asarray(basis)
    heads.clear()
    scene.geometry(t, np.asarray(eye, float), shot)
    for who, h, feet in heads:
        pts = [h + B_[:, 1] * 0.6, h - B_[:, 1] * 0.6] + ([feet] if feet is not None else [])
        P = []
        for q in pts:
            c = vp @ np.r_[q, 1.0]
            if c[3] > 0:
                P.append((c[0] / c[3], (1 - c[1] / c[3]) / 2))
        if len(P) < 2:
            continue
        cw = vp @ np.r_[h + B_[:, 0] * 0.65, 1.0]
        ch = vp @ np.r_[h, 1.0]
        hw = abs(cw[0] / cw[3] - ch[0] / ch[3])
        xs = [p[0] for p in P]
        ys = [p[1] for p in P]
        x0, x1, y0, y1 = min(xs) - hw, max(xs) + hw, min(ys), max(ys)
        if x1 > -half and x0 < half and y1 > band[0] and y0 < band[1] and x1 > -1 and x0 < 1 and y1 > 0 and y0 < 1:
            part = "rosto" if (h[1] and band[0] < (1 - (ch[1] / ch[3])) / 2 + 0.0 and False) else "corpo/rosto"
            overlaps.append({"t": round(t, 2), "plano": shot.name, "quem": who, "palavra": word,
                             "faixa_personagem_y": [round(y0, 2), round(y1, 2)]})

report = {"teste": "EXTRA (Claude) - não é check da engine", "ancoras": rows,
          "ancoras_ok": ok_all, "legenda_sobre_personagem": overlaps,
          "quadros_com_legenda_testados": sum(1 for f in frames if on_screen(f / scene.fps))}
(story / "out").mkdir(exist_ok=True)
(story / "out" / "ancoras-legendas.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
for r in rows:
    print(f"{'OK ' if r['ok'] else 'ERRO'} {r['palavra']:<10} {r['t']:6.2f}s  plano {r['plano']:<10} previsto {r['previsto']}")
by = {}
for o in overlaps:
    by.setdefault((o["plano"], o["quem"]), []).append(o["t"])
print("legenda sobre corpo/rosto:", "nenhuma" if not overlaps else "")
for (p, w), ts in by.items():
    print(f"   {p} / {w}: {len(ts)} amostras, {min(ts)}-{max(ts)} s")
