"""Ele freou sozinho e passou primeiro. Ficção. Calibração privada (NÃO POSTAR).

CENA DE TESTE (antes dos trechos e antes da voz): hatch-herói, personagens 2D chapados e a avenida modular inteira
com os 47 carros parados à frente do Rafa, mais os de trás. Ferramentas: animation-engine + Blender 5.2.6 LTS
(blender/models.py -> assets/*.npz). Personagem 2D chapado construído à parte (flat2d.py, o mesmo recorte da rodovia).

Faixas (sentido -z): Rafa na esquerda (x=-3.5), zombador no meio (x=0), terceira faixa à direita (x=3.5).
LOD: rodas detalhadas e motoristas só perto da câmera; longe, roda leve e cabine vazia (o gargalo é a malha por quadro).
"""

import sys
from math import pi, sin
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import flat2d  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.characters.presets import guest  # noqa: E402
from engine.core import V, rot, tilt  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from engine.scene import Scene  # noqa: E402

SUNS["golden"] = ((-0.60, 0.42, -0.68), 1.0, 0.0)
ASSETS = HERE / "assets"
_HERO = {}
CAR_S = 1.3            # hatch na escala dos personagens 2D (cabeção de 45 %)
LANES = (-3.5, 0.0, 3.5)
RAFA_Z = 0.0
DETAIL_R = 26.0        # raio de detalhe (rodas detalhadas, motoristas)


def hero(m, name, o, P=np.eye(3), scale=1.0, recolor=None):
    if name not in _HERO:
        d = np.load(ASSETS / f"{name}.npz")
        _HERO[name] = (d["pos"].astype(float), d["normal"].astype(float), d["tri"], d["mat"].astype("f4"))
    pos, nrm, tri, mat = _HERO[name]
    a = np.empty((len(pos), 11), "f4")
    a[:, :3] = (pos * scale) @ np.asarray(P).T + o
    a[:, 3:6] = nrm @ np.asarray(P).T
    a[:, 6:9] = pos * scale
    a[:, 9] = mat
    if recolor:
        for k0, k1 in recolor.items():
            a[mat == k0, 9] = k1
    a[:, 10] = 0
    m.v.append(a)
    m.i.append(tri.ravel() + m.count)
    m.count += len(pos)
    STATS["tris"] += len(tri)


STATS = {"tris": 0, "cars": 0, "drivers": 0}

# ------------------------------------------------------------------ fila: 47 carros à frente do Rafa
rng = np.random.default_rng(47)
PALETTE = (107, 122, 132, 134, 143, 144, 146, 123, 145)
QUEUE = []  # (x, z, cor, aro, quem)
for lane, (z0, step, n) in zip(LANES, ((-24.0, 6.7, 15), (-7.4, 6.0, 16), (-4.5, 6.7, 16))):
    for j in range(n):
        QUEUE.append((lane, z0 - step * j + rng.uniform(-0.3, 0.3), int(rng.choice(PALETTE)), 108, "fila"))
assert len(QUEUE) == 47
BEHIND = [(lane, z, int(rng.choice(PALETTE)), 108, "atras") for lane in LANES for z in (7.5, 14.3, 21.0, 27.8)]
RAFA = (LANES[0], RAFA_Z, 142, 108, "rafa")
ZOMB = (LANES[1], -1.4, 133, 147, "zombador")
ALL_CARS = QUEUE + BEHIND + [RAFA, ZOMB]
LOOKS = [flat2d.Look(81, 82, 83, "rafael"), flat2d.Look(84, 92, 87, "rafael"), flat2d.Look(81, 85, 87, "rafael"),
         flat2d.Look(84, 82, 83, "rafael")]


def brake_on(t, z, lane):
    """Onda de freios: pulsos que andam para trás pela fila (de -z para +z), ~9 m/s; na faixa do Rafa a onda
    morre dentro do vão (não passa do carro da frente dele)."""
    if lane == LANES[0] and z > -20:
        return False
    ph = (t * 9.0 + z) / 38.0 + 0.13 * lane
    return (ph % 1.0) < 0.42


def car(m, t, x, z, color, rim, who, eye, speed=0.0):
    o = V(x, 0.0, z)
    near = np.linalg.norm(o - eye) < DETAIL_R
    brake = who == "rafa" and t > 1.0 or brake_on(t, z, x) and who != "rafa"
    rec = {123: color, 140: 141 if brake else 140, 111: 148}
    hero(m, "hatch" if near else "hatch_lo", o, np.eye(3), scale=CAR_S, recolor=rec)
    W = tilt(-speed * t / (0.34 * CAR_S))
    for sx in (-1, 1):
        for wz in (-1.22, 1.18):
            p = o + V(sx * 0.74, 0.34, wz) * CAR_S
            hero(m, "hatch_wheel" if near else "hatch_wheel_lo", p, W, scale=CAR_S, recolor={108: rim})
    STATS["cars"] += 1
    if near:  # motorista 2D no banco esquerdo, voltado para a câmera
        seat = o + V(-0.5, 0.62, 0.06) * CAR_S  # recorte dentro da cabine, atrás da janela aberta
        d = eye - seat
        d = V(d[0], 0, d[2]) / (np.hypot(d[0], d[2]) + 1e-6)
        d = 0.6 * V(-1, 0, 0) + 0.4 * d  # voltado para a janela, puxado para a câmera: de trás some atrás da lataria
        look = flat2d.RAFAEL if who == "rafa" else flat2d.RIVAL if who == "zombador" else LOOKS[int(abs(z) * 7) % 4]
        mood = "laugh" if who == "zombador" else "calm"
        flat2d.draw(m, t, look, seat, d, H=1.4, seed=int(abs(z) * 3) % 9 + 1, seated=True, contacts=False,
                    mood=mood, shake=1.0 if who == "zombador" else 0.0)
        STATS["drivers"] += 1


def world(m):
    STATS["tris"] = 0
    for i in range(18):
        hero(m, "avenue", V(0, 0, 80 - 20 * i))
    cols = (152, 153, 154, 155, 156)
    for side in (-1, 1):
        for i in range(44):
            z = 82 - 8 * i
            hero(m, "facade", V(side * 9.0, 0.17, z), rot(side * pi / 2), recolor={152: cols[(i * 3 + side) % 5]})
    # chão além das fachadas e fundo 2D distante (silhueta de cidade, desfocada pela lente)
    X, Z = np.meshgrid(np.linspace(-120, 120, 9), np.linspace(-400, 160, 15))
    m.add(np.stack([X, np.full_like(X, -0.05), Z], 2), 101)
    xs = np.linspace(-90, 90, 46)
    hts = 18 + 16 * np.abs(np.sin(xs * 0.37)) + 10 * (np.sin(xs * 1.7) > 0.4)
    for zb in (-345.0, 175.0):
        for a, b, h in zip(xs[:-1], xs[1:], hts):
            P = np.array([[[a, -1, zb], [b, -1, zb]], [[a, h, zb], [b, h, zb]]], float)
            m.add(P, 118, n=np.broadcast_to(V(0, 0, 1 if zb < 0 else -1), P.shape).copy())
    STATS["world_tris"] = STATS["tris"]


def standing(m, t):
    """Personagens de corpo inteiro na calçada (teste de pé plantado, sombra de contato e proporções)."""
    flat2d.draw(m, t, flat2d.RAFAEL, V(-7.9, 0.19, -10.0), V(0.3, 0, 1), H=1.7, seed=2, foot_ids=("ra", "rb"))
    flat2d.draw(m, t, flat2d.RIVAL, V(-6.6, 0.19, -10.3), V(-0.2, 0, 1), H=1.7, seed=5, foot_ids=("za", "zb"),
                mood="laugh", shake=1.0, arms={"R": (0.3, 0.62)})


def animate(m, t):
    eye = np.asarray(m.eye, float)
    STATS.update(tris=0, cars=0, drivers=0)
    for x, z, c, rim, who in ALL_CARS:
        car(m, t, x, z, c, rim, who, eye)
    if m.shot == "personagens":
        standing(m, t)
    feet = np.zeros((16, 3), "f4")
    fp = [p for sl in m.soles[:8] for p in sl]
    if fp:
        feet[: len(fp)] = np.array(fp)
    m.uniforms.update(dict(crack=0.0, stationOn=0.0, rainy=0.0, pool=np.array([0, 0, 0.0, 0.0], "f4"),
                           feet=feet, nfeet=len(fp) // 2))


def T(x):
    return tuple(float(v) for v in x)


def shot(name, t0, eye, aim, fov, shadow, drift=(0, 0, 0)):
    e2 = V(*eye) + V(*drift)
    return Shot(name, t0, [(t0, T(eye), T(aim), fov), (t0 + 1.0, T(e2), T(aim), fov)], light="golden",
                shadow=shadow, sd=0.3)


R = V(LANES[0], 0, RAFA_Z)
SHOTS = [
    shot("hatch", 0.0, R + V(-1.0, 1.25, -7.8), R + V(0.0, 1.25, 0.0), 36, (T(R), 12), (0.2, 0, 0.1)),
    shot("traseira", 1.0, R + V(-3.2, 1.0, 8.6), R + V(0.6, 1.0, 0.0), 38, (T(R), 12)),
    shot("zombador", 2.0, V(-1.8, 1.85, -3.6), V(-0.75, 1.7, -1.35), 36, ((0, 0, -1.4), 10)),
    shot("personagens", 3.0, V(-7.2, 1.15, -4.6), V(-7.25, 1.0, -10.2), 40, ((-7.2, 0, -10), 8)),
    shot("avenida", 4.0, V(-2.3, 1.75, -9.0), V(0.3, 1.0, -90.0), 44, ((0, 0, -50), 70), (0.3, 0, -1.0)),
    shot("contagem", 5.0, V(17.0, 30.0, 26.0), V(-1.0, 0.0, -55.0), 48, ((0, 0, -50), 80)),
]
scene = Scene(6.0, SHOTS, world, animate, shader=(HERE / "look.glsl").read_text(), music=0, cast=(guest,))
