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
    heads.append((k.get("id") or spec.name, np.asarray(out[0], float)))
    return out


engine.characters.pose = rec
engine.animation.pose = rec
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


H, W = 1920, 1080
band = (0.685 - 0.045, 0.685 + 0.045)  # caption glyph box (draft and preview scale together)
overlaps = []
frames = list(scene.frames())[::3]
for f in frames:
    t = f / scene.fps
    if not on_screen(t):
        continue
    shot = scene.shot(f)
    eye, basis, lens, vp, focus = project(shot.spline(t))
    heads.clear()
    scene.geometry(t, np.asarray(eye, float), shot)
    for who, h in heads:
        q = vp @ np.r_[h, 1.0]
        if q[3] <= 0:
            continue
        x, y = q[0] / q[3], q[1] / q[3]
        top = vp @ np.r_[h + np.asarray(basis)[:, 1] * 0.55, 1.0]
        r = abs(top[1] / top[3] - y) / 2  # head radius in screen-height fraction
        fy = (1 - y) / 2
        if abs(x) < 0.8 and fy + r > band[0] and fy - r < band[1]:
            overlaps.append({"t": round(t, 2), "plano": shot.name, "quem": who, "rosto_y": round(fy, 3)})

report = {"teste": "EXTRA (Claude) - não é check da engine", "ancoras": rows,
          "ancoras_ok": ok_all, "legenda_sobre_rosto": overlaps,
          "quadros_com_legenda_testados": sum(1 for f in frames if on_screen(f / scene.fps))}
(story / "out").mkdir(exist_ok=True)
(story / "out" / "ancoras-legendas.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
for r in rows:
    print(f"{'OK ' if r['ok'] else 'ERRO'} {r['palavra']:<10} {r['t']:6.2f}s  plano {r['plano']:<10} previsto {r['previsto']}")
by = {}
for o in overlaps:
    by.setdefault((o["plano"], o["quem"]), []).append(o["t"])
print("legenda sobre rosto:", "nenhuma" if not overlaps else "")
for (p, w), ts in by.items():
    print(f"   {p} / {w}: {len(ts)} amostras, {min(ts)}-{max(ts)} s")
