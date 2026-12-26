"""Exporta do pipeline atual (animation-engine) os dados do trecho 0-10 s do Jarro para o piloto Remotion+Three.js:
câmera por quadro, chamadas de primitiva dos bonecos (quadril, cabeça, pernas, braços, mãos) e posições dos modelos
do Blender. Nada é redesenhado: o Three.js monta as mesmas primitivas nos mesmos lugares.
Uso (de ROOT da engine): PYTHONPATH=$PWD .venv/bin/python export_engine.py <story> <saida> [segundos]"""
import importlib.util, json, sys
from pathlib import Path
import numpy as np

story, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
secs = float(sys.argv[3]) if len(sys.argv) > 3 else 10.0
out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(story))
spec_ = importlib.util.spec_from_file_location("jscene", story / "scene.py")
S = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(S)
import engine.characters as EC
from engine.core import Mesh
from engine.camera import project

L = lambda a: [round(float(x), 5) for x in np.asarray(a, float).ravel()]

class Rec(Mesh):
    def __init__(s):
        super().__init__(); s.calls = []
    def shape(s, p, r, h, k, c=0, R=np.eye(3), n=37, depth=1):
        s.calls.append(["shape", k, c, L(p), L(R), L(r), L(h), n, depth])
    def ball(s, pos, size, k, c=0, R=np.eye(3), n=15, m=10):
        s.calls.append(["ball", k, c, L(pos), L(np.broadcast_to(np.asarray(size, float), (3,))), L(R)])
    def rod(s, a, b, r, k, c=0, n=12):
        s.calls.append(["rod", k, c, L(a), L(b), float(r)])
    def leg(s, a, joint, b, side, r=0.029):
        s.calls.append(["leg", 8, side, L(a), L(joint), L(b), float(r)])
    def box(s, p, size, k, c=0, R=np.eye(3)):
        s.calls.append(["box", k, c, L(p), L(np.broadcast_to(np.asarray(size, float), (3,))), L(R)])
    def add(s, p, k, c=0, n=None, uv=None, closed=True):
        s.calls.append(["grid", k, c, int(p.shape[0]), int(p.shape[1]), L(p)])

# formas locais (antes do patch): crânio base e cabelo por estilo
_q, _uv, _ck = EC.head_form()
LOCAL = {"skull": L(_q), "skull_shape": list(_q.shape)}
for who in (1, 5, 6, 8, 15):
    mm = Mesh(); EC._hair(mm, np.zeros(3), np.eye(3), who, 0)
    g = mm.v[0][:, :3]
    LOCAL[f"hair{who}"] = L(g); LOCAL[f"hair{who}_shape"] = [len(g) // 81, 81]

def skull(m, head, H, who, spec, slot):
    m.calls.append(["skull", 4, slot, L(head), L(H), who, float(spec.ratio)])
def hair(m, head, H, who, slot):
    m.calls.append(["hair", 6, slot, L(head), L(H), who])
EC._skull, EC._hair = skull, hair

def hero(m, name, o, P=np.eye(3), scale=1.0, recolor=None):
    m.calls.append(["hero", name, L(o), L(P), float(scale), recolor or {}])
S.hero = hero

# mundo estático
wm = Rec(); S.world(wm)
static = [c for c in wm.calls if c[0] == "hero"]
grids = [c for c in wm.calls if c[0] == "grid"]

scene = S.scene
frames = []
for f in range(int(round(secs * 30))):
    t = f / 30
    shot = scene.shot(f)
    a = shot.spline(t)
    eye, basis, lens, vp, focus = project(a)
    m = Rec(); m.eye = eye; m.shot = shot.name
    from engine.effects import Air
    m.air = Air(); m.uniforms = {}
    scene.animate(m, t)
    mats = [[sp.name, sp.style, ex, sp.skin, sp.body, sp.clothes, sp.hair, sp.hat, sp.cheek, sp.eyes, sp.mouth]
            for sp, ex in m.materials]
    frames.append(dict(t=round(t, 4), shot=shot.name, eye=L(eye), dir=L(-basis[:, 2]), up=L(basis[:, 1]),
                       fov=float(a[7]), focus=float(a[6]), mats=mats, calls=m.calls))

(out / "frames.json").write_text(json.dumps(dict(fps=30, local=LOCAL, frames=frames, static=static, sun=list(S.SUNS["golden"][0]))))
# modelos do Blender (npz -> binário simples)
names = sorted({c[1] for c in static} | {c[1] for fr in frames for c in fr["calls"] if c[0] == "hero"})
meta = {}
for nm in names:
    d = np.load(story / "assets" / f"{nm}.npz")
    pos, nrm, tri, mat = d["pos"].astype("f4"), d["normal"].astype("f4"), d["tri"].astype("u4"), d["mat"].astype("f4")
    blob = np.concatenate([pos.ravel(), nrm.ravel(), mat.ravel()]).astype("f4").tobytes() + tri.ravel().tobytes()
    (out / f"{nm}.bin").write_bytes(blob)
    meta[nm] = dict(nv=int(len(pos)), nt=int(tri.size), mats=sorted({int(x) for x in mat}))
(out / "assets.json").write_text(json.dumps(meta))
kinds = {}
for fr in frames:
    for c in fr["calls"]:
        kinds.setdefault(c[0], set()).add(c[1])
print("frames", len(frames), "static", len(static), "grids", len(grids), {k: sorted(map(str, v)) for k, v in kinds.items()})
print("assets", meta)
