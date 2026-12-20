"""Perdeu a perna e voltou aos tubarões. FATOS REAIS (o zombador é personagem nosso). NÃO POSTAR sem o ok do Bruno.

CENA DE TESTE (antes dos trechos e antes da voz): tubarão-branco (Blender), elenco fixo contra a ficha, Rafael com a
perna direita curta (adaptação do boneco aprovado: mesmo rosto e figurino, perna terminando acima do joelho, ponta
arredondada e limpa, sem ferimento, sem sangue, sem prótese), contatos: em pé, ciclo de passo, sentado na prancha,
surfando numa perna e apoiado na prancha fincada.

Praia: areia sobe para +z (y = 0,035 z), linha d'água em z = 0, mar para -z. Água translúcida (scene.glass = 191).
Escalas (boneco ~3,3 m): tubarão 1,7x (7 m), prancha 1,9x (4 m), troféu 1,1x.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from engine.animation import steps  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.characters import pose  # noqa: E402
from engine.characters.presets import CharacterSpec, fur, guest  # noqa: E402
from engine.core import V, lerp, rot, roll, tilt  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from engine.scene import Scene  # noqa: E402

SUNS["golden"] = ((-0.55, 0.40, -0.73), 1.0, 0.0)
ASSETS = HERE / "assets"
_HERO = {}
SHARK_S, BOARD_S, TROPHY_S = 1.7, 1.9, 1.1
SLOPE = 0.035

rafael = CharacterSpec("Rafael", "waiter", expression="smile")
rival = CharacterSpec("Rival", "swept", "#ffe0cc", "#8e2a7e", "#ffc23a", hair="#1e1830",
                      expression="smile", ratio=1.05, band=(1.01, 1.09))
biologa, praia = guest, fur
CAST = (rafael, rival, biologa, praia)
L_HIP = {"waiter": 1.48, "swept": 1.36, "guest": 1.36, "fur": 1.36}


def sand_y(x, z):
    return SLOPE * z + 0.03 * sin(0.4 * x + 0.2 * z)


def walk_sand(m, t, spec, origin, yaw=0.0, stride=0.85, cadence=2.3, **k):
    """walk() da engine com cada pisada assentada na areia (relevo ondulado): passos, mãos e balanço iguais."""
    phase = t * cadence
    A = rot(yaw)

    def at(j, d):
        p = origin + A @ V(0.17 * d, 0, (j + 0.5) * stride)
        return V(p[0], sand_y(p[0], p[2]), p[2])

    feet = steps(phase, at)
    o = origin + A[:, 2] * phase * stride
    o = V(o[0], sand_y(o[0], o[2]), o[2])
    swing = cos(phase * pi)
    hands = [o + A @ V(0.476 * d, 1.52 + 0.13 * swing ** 2, 0.12 + d * swing * 0.48) for d in (-1, 1)]
    return pose(m, t, spec, o, yaw, feet=feet, hands=hands, bob=0.07 * sin(phase * pi) ** 2, lean=0.043,
                bank=0.054 * swing, **k)


def hero(m, name, o, P=np.eye(3), scale=1.0, recolor=None, bend=None):
    if name not in _HERO:
        d = np.load(ASSETS / f"{name}.npz")
        _HERO[name] = (d["pos"].astype(float), d["normal"].astype(float), d["tri"], d["mat"].astype("f4"))
    pos, nrm, tri, mat = _HERO[name]
    pos = pos * scale
    if bend is not None:
        pos = bend(pos)
    a = np.empty((len(pos), 11), "f4")
    a[:, :3] = pos @ np.asarray(P).T + o
    a[:, 3:6] = nrm @ np.asarray(P).T
    a[:, 6:9] = pos
    a[:, 9] = mat
    if recolor:
        for k0, k1 in recolor.items():
            a[mat == k0, 9] = k1
    a[:, 10] = 0
    m.v.append(a)
    m.i.append(tri.ravel() + m.count)
    m.count += len(pos)


# ----------------------------------------------------------------- Rafael: perna direita curta (adaptação do boneco)
STUMP = 0.62  # fração da coxa (quadril -> joelho) que fica: termina acima do joelho


def pose_rafael(m, t, o, yaw=0.0, **k):
    """pose() da engine com a perna DIREITA do Rafael terminando acima do joelho. O lado direito do boneco é d=-1
    (x local negativo; o boneco olha para +z com yaw 0). A perna é o mesmo traço da engine, encurtada, com a ponta
    arredondada no mesmo material da calça; sem pé, sem sola, sem contato no chão desse lado."""
    had = {a: m.__dict__[a] for a in ("leg", "rod", "ball") if a in m.__dict__}  # wrappers de quem chamou
    leg0, rod0, ball0 = m.leg, m.rod, m.ball
    state = {"skip": 0, "cut": False}
    soles0 = len(m.soles)

    def leg(a, joint, b, side, r=0.029):
        if side == -1 and abs(r - 0.029) < 1e-9 and not state["cut"]:
            state["cut"], state["skip"] = True, 2
            thigh = np.asarray(b, float)
            knee = np.asarray(joint, float)
            end = thigh + (knee - thigh) * STUMP
            leg0(end, (end + thigh) / 2, thigh, side, r * 1.18)
            ball0(end, r * 1.25, 8, side, n=12, m=8)
            return None
        return leg0(a, joint, b, side, r)

    def rod(*a, **kk):
        if state["skip"] and a[3] == 8:
            state["skip"] -= 1
            return None
        return rod0(*a, **kk)

    def ball(*a, **kk):
        if state["skip"] and len(a) > 2 and a[2] == 8:
            state["skip"] -= 1
            return None
        return ball0(*a, **kk)

    m.leg, m.rod, m.ball = leg, rod, ball
    try:
        out = pose(m, t, rafael, o, yaw, **k)
    finally:
        for a in ("leg", "rod", "ball"):
            if a in had:
                setattr(m, a, had[a])
            else:
                delattr(m, a)
    # tira a sola e o contato do lado sem pé (o pé esquerdo é o único apoio)
    new = m.soles[soles0:]
    if len(new) == 2:
        del m.soles[soles0]
    m.contacts[:] = [c for c in m.contacts if not (c[0] == k.get("id") and c[1] == -1)]
    return out


# ----------------------------------------------------------------- tubarão
def shark(m, t, o, yaw=0.0, speed=1.0):
    """Tubarão nadando: cauda heterocerca oscila (dobra lateral crescente para trás), corpo segue reto na frente."""
    def bend(p):
        zz = p[:, 2]  # comprimento: frente em -z, cauda em +z
        w = np.clip((zz + 0.6 * SHARK_S) / (2.6 * SHARK_S), 0, None) ** 2
        p = p.copy()
        p[:, 0] += 0.55 * SHARK_S * w * sin(2.4 * t * speed) * 0.35
        return p
    hero(m, "shark", o, rot(yaw), scale=SHARK_S, bend=bend)


# ----------------------------------------------------------------- mundo
def up_normals(X, Z, dydx, dydz):
    n = np.stack([-np.broadcast_to(dydx, X.shape), np.ones_like(X), -np.broadcast_to(dydz, X.shape)], 2)
    return n / np.linalg.norm(n, axis=2, keepdims=True)


def sky_dome(m):
    """Domo do céu (k195): a cor vem toda do look.glsl pela direção olho->ponto; fica fora do mapa de sombra."""
    th, ph = np.meshgrid(np.linspace(0, 2 * pi, 49), np.linspace(-0.12, pi / 2, 17))
    R = 820.0
    P = np.stack([R * np.cos(ph) * np.cos(th), R * np.sin(ph), R * np.cos(ph) * np.sin(th)], 2)
    m.add(P, 195, n=-P / R)


def world(m):
    sky_dome(m)
    X, Z = np.meshgrid(np.linspace(-160, 160, 81), np.linspace(-90, 160, 71))
    Y = SLOPE * Z + 0.03 * np.sin(0.4 * X + 0.2 * Z)
    m.add(np.stack([X, Y, Z], 2), 190, n=up_normals(X, Z, 0.012 * np.cos(0.4 * X + 0.2 * Z), SLOPE + 0.006 * np.cos(0.4 * X + 0.2 * Z)))
    # mar aberto até o horizonte (opaco, além do fundo raso translúcido)
    X, Z = np.meshgrid(np.linspace(-700, 700, 29), np.linspace(-700, -88, 13))
    m.add(np.stack([X, np.full_like(X, -0.02), Z], 2), 194, n=np.broadcast_to(V(0, 1, 0), X.shape + (3,)).copy())
    # promontórios de mata nas duas pontas da baía (Blender) e serra ao fundo, dos dois lados
    hero(m, "headland", V(-78.0, 0.0, -38.0), rot(0.55))
    hero(m, "headland", V(96.0, 0.0, -70.0), rot(-0.4), scale=1.25)
    hero(m, "range", V(-330.0, 0.0, -560.0), rot(0.35), scale=1.1)
    hero(m, "range", V(40.0, 0.0, 330.0), rot(pi + 0.1), scale=1.3)
    hero(m, "headland", V(-40.0, 3.0, 120.0), rot(pi), scale=1.6)   # morro de mata atrás da praia
    rng = np.random.default_rng(5)
    for i in range(26):  # costão: pedras na base dos promontórios, metade dentro d'água
        side = -1 if i < 14 else 1
        x = side * rng.uniform(38, 58)
        z = rng.uniform(-40, -6) if side < 0 else rng.uniform(-55, -12)
        sc = rng.uniform(2.5, 6.5)
        hero(m, f"rock{i % 3}", V(x, sand_y(x, z) - 0.15 * sc, z), rot(rng.uniform(0, 6)), scale=sc)
    for i in range(70):  # capim de restinga no alto da praia
        x = rng.uniform(-60, 60)
        z = rng.uniform(34, 62)
        hero(m, "grass", V(x, sand_y(x, z) - 0.03, z), rot(rng.uniform(0, 6)), scale=rng.uniform(1.4, 2.4))


def water(m, t):
    """Superfície do mar (translúcida, 2a passada da engine), ondulação suave, e espuma na beira."""
    X, Z = np.meshgrid(np.linspace(-90, 90, 91), np.linspace(-90, 1.0, 46))
    Y = 0.06 * np.sin(0.5 * X + 1.3 * t) + 0.05 * np.sin(0.35 * Z - 1.1 * t)
    m.add(np.stack([X, Y, Z], 2), 191, n=up_normals(X, Z, 0.03 * np.cos(0.5 * X + 1.3 * t), 0.0175 * np.cos(0.35 * Z - 1.1 * t)))
    for i in range(36):  # espuma pintada na beira da água
        x = -52 + 3.0 * i
        z = 0.3 + 0.4 * sin(0.7 * i + 1.5 * t)
        m.box(V(x, sand_y(x, z) + 0.02, z), (2.6, 0.03, 0.5 + 0.2 * sin(i)), 192)


def animate(m, t):
    s = m.shot
    water(m, t)
    if s == "tubarao_modelo":
        shark(m, t, V(0.0, sand_y(0, 18) + 1.6, 18.0), pi / 2 + 0.35, 1.0)
    elif s == "tubarao":
        shark(m, t, V(0.0, -0.9, -14.0 - 1.2 * (t - 0.0)), pi, 1.0)
    elif s == "elenco":
        for i, (spec, x) in enumerate(((rival, -1.0), (biologa, 1.1), (praia, 3.2))):
            o = V(x, sand_y(x, 12.0), 12.0)
            pose(m, t, spec, o, 0.0, id=f"el{i}", feet=((o + V(-0.19, 0, 0.06), 0), (o + V(0.19, 0, -0.06), 0)),
                 expression="smile")
        o = V(-3.2, sand_y(-3.2, 12.0), 12.0)
        foot = o + V(0.0, 0, 0.05)
        pose_rafael(m, t, o + V(0.17, 0, 0), 0.0, id="rafa_el", feet=((foot, None), (foot, 0)),
                    hands=[o + V(-0.75, 1.7, 0.1), o + V(0.75, 1.7, 0.1)], expression="smile")
    elif s == "rafael_prancha":  # final: pé esquerdo plantado, mão esquerda na borda da prancha fincada
        b = V(0.0, sand_y(0.0, 14.0), 14.0)
        Rb = rot(0.2 + pi) @ tilt(pi / 2 - 0.08)  # prancha de pé, levemente inclinada, ponta enterrada 0,5 m
        hero(m, "board", b + V(0, 1.55, 0), Rb, scale=BOARD_S)
        o = b + V(1.35, 0, 0.2)
        o = V(o[0], sand_y(o[0], o[2]), o[2])
        edge = b + V(0.62, 2.1, 0.12)
        pose_rafael(m, t, o, -0.5, id="rafa_pr", feet=((o + V(0.1, 0, 0), None), (o + V(0.1, 0, 0.05), 0)),
                    hands=[o + V(-0.7, 2.6, 0.2), edge], lean=-0.05, expression="smile")
    elif s == "sentado":  # sentado na prancha deitada na areia
        b = V(0.0, sand_y(0.0, 10.0), 10.0)
        hero(m, "board", b + V(0, 0.07 * BOARD_S, 0), rot(pi / 2), scale=BOARD_S)
        top = b[1] + 0.07 * BOARD_S + 0.035 * BOARD_S
        hip = V(0.0, top, 10.0)
        o = hip - V(0, L_HIP["waiter"], 0)
        heel = V(-0.3, sand_y(-0.3, 9.0), 9.0)  # pé esquerdo (lado -x do mundo com yaw pi) na areia
        pose_rafael(m, t, o, pi, id="rafa_s", feet=((hip + V(0.2, 0.06, -0.8), None), (heel, None)),
                    hands=[hip + V(-0.5, 0.12, 0.05), hip + V(0.25, 0.3, -0.5)], expression="neutral")
    elif s == "andar":
        walk_sand(m, t - 3.5, biologa, V(-2.0, sand_y(-2, 6), 6.0), yaw=pi / 2, stride=0.8, cadence=2.2, id="bio_andar")
    elif s == "surfando":
        bz = -10.0
        hero(m, "board", V(0.0, 0.0, bz), rot(pi / 2 + 0.1), scale=BOARD_S)
        top = 0.035 * BOARD_S + 0.01
        foot = V(0.0, top, bz)
        o = V(0.0, top, bz) - V(0.17, 0, 0)
        pose_rafael(m, t, o + V(0.17, 0, 0), pi / 2, id="rafa_surf", feet=((foot, None), (foot, 0)), bob=-0.35,
                    hands=[o + V(-0.4, 2.2, 1.2), o + V(0.4, 2.2, -1.2)], lean=0.1, expression="determined")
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


SHOTS = [
    shot("tubarao_modelo", 0.0, V(-3.0, 3.6, 29.0), V(0.0, 2.0, 18.0), 44, ((0, 0, 18), 12)),
    shot("tubarao", 0.5, V(-9.0, 0.9, -11.0), V(0.0, -0.3, -15.0), 40, ((0, 0, -15), 12), (0.4, 0, -0.6)),
    shot("elenco", 1.0, V(0.0, 2.7, 31.0), V(0.0, 2.1, 12.0), 50, ((0, 0, 12), 12)),
    shot("rafael_prancha", 2.0, V(4.5, 2.4, 22.0), V(0.8, 2.0, 14.0), 40, ((0, 0, 14), 10)),
    shot("sentado", 3.0, V(-5.5, 2.2, 3.5), V(0.0, 1.3, 10.0), 40, ((0, 0, 10), 10)),
    shot("andar", 4.0, V(0.0, 2.3, 15.0), V(0.0, 1.6, 6.0), 44, ((0, 0, 6), 10)),
    shot("surfando", 5.0, V(-8.0, 1.4, -4.0), V(0.0, 1.6, -10.0), 40, ((0, 0, -10), 10)),
    shot("paisagem", 6.0, V(14.0, 10.0, 34.0), V(-12.0, 2.0, -40.0), 50, ((0, 0, 0), 14)),
    shot("terra", 7.0, V(-6.0, 3.0, -6.0), V(6.0, 4.0, 60.0), 50, ((0, 0, 20), 14)),
]
scene = Scene(8.0, SHOTS, world, animate, shader=(HERE / "look.glsl").read_text(), music=0, cast=CAST)
scene.glass = 191  # água translúcida (patch tools/engine-patches/vidro-translucido.patch)
CONTACT_IGNORE_K = {195, 194}  # céu e mar aberto: longe de tudo
