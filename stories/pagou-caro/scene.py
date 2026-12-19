"""Ele pagou caro pra perder. Ficção. Calibração privada (NÃO POSTAR).

Etapa atual: QUADROS DE TESTE (personagem 2D chapado + rodovia-herói). Nenhum trecho é renderizado antes do ok.
Tempo da cena = tempo da narração (voz Luciano, fala até 59,91 s).
"""

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from engine.camera import Shot  # noqa: E402
from engine.core import V, rot  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from engine.scene import Scene  # noqa: E402

from engine.characters import pose  # noqa: E402
from engine.characters.presets import CharacterSpec  # noqa: E402

# Personagens no mesmo estilo do vídeo da vila do silêncio (bonecos da engine), pedido do Bruno.
rafael = CharacterSpec("Rafael", "waiter", expression="smile")  # camisa clara, colete, óculos: calmo
rival = CharacterSpec("Rival", "swept", "#ffe0cc", "#8e2a7e", "#ffc23a", hair="#1e1830",
                      expression="smile", ratio=1.05, band=(1.01, 1.09))

# sol dourado baixo, atrás-à-esquerda: as sombras se alongam em direção à câmera
SUNS["golden"] = ((-0.60, 0.42, -0.68), 1.0, 0.0)

ROAD_W = 7.0
ASSETS = HERE / "assets"
_HERO = {}


def crown(x):
    return 0.10 + 0.045 * (1 - (2 * x / ROAD_W) ** 2)


def hero(m, name, o, P=np.eye(3), scale=1.0):
    """Malha modelada no Blender 5.2.6 (blender/models.py)."""
    if name not in _HERO:
        d = np.load(ASSETS / f"{name}.npz")
        _HERO[name] = (d["pos"].astype(float), d["normal"].astype(float), d["tri"], d["mat"].astype("f4"))
    pos, nrm, tri, mat = _HERO[name]
    a = np.empty((len(pos), 11), "f4")
    a[:, :3] = (pos * scale) @ np.asarray(P).T + o
    a[:, 3:6] = nrm @ np.asarray(P).T
    a[:, 6:9] = pos * scale
    a[:, 9] = mat
    a[:, 10] = 0
    m.v.append(a)
    m.i.append(tri.ravel() + m.count)
    m.count += len(pos)


STATION = V(13.0, 0.0, -12.0)


def world(m):
    xs = np.linspace(-80, 80, 81)
    zs = np.linspace(-120, 40, 81)
    X, Z = np.meshgrid(xs, zs)
    Y = -0.02 + 0.25 * np.maximum(np.abs(X) - 12, 0) ** 1.1 * 0.05
    m.add(np.stack([X, Y, Z], 2), 100)
    for i in range(14):  # rodovia modular (Blender), módulos de 20 m
        hero(m, "road_module", V(0, 0, 30 - 20 * i))
    hero(m, "station", STATION, rot(np.pi / 2))  # frente (-Y no Blender) voltada para a pista
    B = rot(np.pi)  # placas: frente para +z (quem vem pela pista)
    hero(m, "speed_sign", V(-5.3, 0, -8.0), B)
    hero(m, "km_sign", V(-5.6, 0, -16.0), B)
    hero(m, "toll_ahead_sign", V(5.9, 0, -24.0), B)
    hero(m, "station_ahead_sign", V(5.4, 0, 22.0), B)
    hero(m, "toll", V(0, crown(0), -36.0))
    # fundo 2D distante: morros pintados
    for i, (x, h, w) in enumerate([(-60, 30, 70), (-10, 22, 60), (40, 34, 80), (90, 26, 60)]):
        a = np.linspace(-1, 1, 30)
        top = h * (1 - a ** 2) ** 0.7 + 3 * np.sin(a * 7 + i)
        P = np.stack([np.stack([x + a * w, np.zeros_like(a) - 2, np.full_like(a, -130.0)], 1),
                      np.stack([x + a * w, top, np.full_like(a, -130.0)], 1)])
        m.add(P, 118, n=np.broadcast_to(V(0, 0, 1), P.shape).copy())


def animate(m, t):
    if t >= 9.0:  # personagens aprovados: ficam fora destes quadros de teste
        pose(m, t, rafael, V(-1.3, crown(-1.3), 0.2), 0.25, id="rf", expression="smile")
        pose(m, t, rival, V(1.3, crown(1.3), -0.1), -0.3, id="rv", expression="smile", hands=[None, V(2.3, 2.0, 0.5)])
    feet = np.zeros((16, 3), "f4")
    fp = [p for s in m.soles[:8] for p in s]
    if fp:
        feet[: len(fp)] = np.array(fp)
    lit = 1.0 if 1.0 <= t < 2.0 else 0.0
    m.uniforms.update(feet=feet, nfeet=len(fp) // 2, crack=0.0, stationOn=lit, rainy=0.0,
                      pool=np.array([STATION[0], STATION[2], 3.1, 4.6], "f4"))


# ângulo da revelação (beat 9): o posto à direita da pista, câmera baixa no acostamento
POSTO_KEYS = [(0.0, (3.2, 2.1, 8.0), (11.0, 2.9, -10.5), 44), (2.0, (3.25, 2.1, 7.95), (11.0, 2.9, -10.5), 44)]
apagado = Shot("posto_apagado", 0.0, POSTO_KEYS, light="golden", shadow=(tuple(STATION), 22), sd=0.3)
aceso = Shot("posto_aceso", 1.0, POSTO_KEYS, light="golden", shadow=(tuple(STATION), 22), sd=0.3)
bombas = Shot("bombas", 2.0, [(2.0, (8.2, 2.3, -8.4), (13.0, 1.7, -12.6), 42), (3.0, (8.25, 2.3, -8.45), (13.0, 1.7, -12.6), 42)],
              light="golden", shadow=(tuple(STATION), 22), sd=0.3)
placas_esq = Shot("placas_esq", 3.0, [(3.0, (0.2, 2.0, 2.5), (-4.4, 2.1, -11.0), 44), (3.5, (0.2, 2.0, 2.45), (-4.4, 2.1, -11.0), 44)],
                  light="golden", shadow=((-5, 0, -10), 16), sd=0.3)
placas_dir = Shot("placas_dir", 3.5, [(3.5, (2.6, 2.0, 27.0), (5.4, 2.1, 20.0), 40), (4.0, (2.6, 2.0, 26.95), (5.4, 2.1, 20.0), 40)],
                  light="golden", shadow=((5, 0, 18), 16), sd=0.3)
pedagio = Shot("pedagio", 4.0, [(4.0, (2.0, 2.1, -15.0), (6.6, 2.3, -26.0), 42), (4.5, (2.0, 2.1, -15.05), (6.6, 2.3, -26.0), 42)],
               light="golden", shadow=((3, 0, -26), 18), sd=0.3)

scene = Scene(4.5, [apagado, aceso, bombas, placas_esq, placas_dir, pedagio], world, animate, cast=(rafael, rival), shader=(HERE / "look.glsl").read_text(), music=0)
