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
from engine.core import V  # noqa: E402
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
TOP = 0.06


def world(m):
    xs = np.linspace(-80, 80, 81)
    zs = np.linspace(-120, 40, 81)
    X, Z = np.meshgrid(xs, zs)
    Y = -0.02 + 0.25 * np.maximum(np.abs(X) - 12, 0) ** 1.1 * 0.05
    m.add(np.stack([X, Y, Z], 2), 100)
    # pista de teste (será substituída pelo módulo Blender)
    m.box(V(0, TOP / 2 - 0.01, -40), (ROAD_W, TOP + 0.02, 160), 102)
    for s in (-1, 1):
        m.box(V(s * (ROAD_W / 2 + 0.6), 0.01, -40), (1.2, 0.04, 160), 101)
        m.box(V(s * (ROAD_W / 2 - 0.25), TOP + 0.004, -40), (0.14, 0.01, 160), 103)
    for i in range(40):
        m.box(V(0, TOP + 0.004, 30 - i * 4.0), (0.13, 0.01, 2.0), 104)
    # fundo 2D distante: morros pintados
    for i, (x, h, w) in enumerate([(-60, 30, 70), (-10, 22, 60), (40, 34, 80), (90, 26, 60)]):
        a = np.linspace(-1, 1, 30)
        top = h * (1 - a ** 2) ** 0.7 + 3 * np.sin(a * 7 + i)
        P = np.stack([np.stack([x + a * w, np.zeros_like(a) - 2, np.full_like(a, -130.0)], 1),
                      np.stack([x + a * w, top, np.full_like(a, -130.0)], 1)])
        m.add(P, 118, n=np.broadcast_to(V(0, 0, 1), P.shape).copy())


def animate(m, t):
    pose(m, t, rafael, V(-1.3, TOP, 0.2), 0.25, id="rf", expression="smile")
    pose(m, t, rival, V(1.3, TOP, -0.1), -0.3, id="rv", expression="smile", hands=[None, V(2.3, 2.0, 0.5)])
    feet = np.zeros((16, 3), "f4")
    fp = [p for s in m.soles[:8] for p in s]
    if fp:
        feet[: len(fp)] = np.array(fp)
    m.uniforms.update(feet=feet, nfeet=len(fp) // 2, crack=0.0, stationOn=0.0, rainy=0.0)


teste = Shot(
    "teste",
    0,
    [(0, (0.4, 1.7, 12.0), (0.0, 1.55, 0.0), 40), (3, (0.5, 1.7, 11.9), (0.0, 1.55, 0.0), 40)],
    light="golden",
    shadow=((0, 0, 0), 20),
    sd=0.3,
)

scene = Scene(3.0, [teste], world, animate, cast=(rafael, rival), shader=(HERE / "look.glsl").read_text(), music=0)
