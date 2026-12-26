"""O jarro vazio derrubou o rival (HISTÓRIA DE FICÇÃO). Calibração privada (NÃO POSTAR).

CENA DE TESTE (antes dos trechos): modelos-herói do Blender 5.2.6 (blender/models.py -> assets/*.npz), elenco fixo do
E se? (docs/personagens-e-se.md) e quadros de contato. Rafael = waiter, Rival = swept com terno ameixa, Prefeito =
mayor, Hóspede = guest, Hóspede 2 = fur.

Mapa (metros da engine, boneco ~3,3 m; x direita, z para a câmera): salão sem teto x -9..9, z -8..4; pedestal com o
jarro em PED; laje articulada atrás (z -4,2..-2,6); terra solta à direita da laje; sob o piso a terra em corte com o
túnel (frente aberta em z 4) e, à direita, a adega do Rival.
"""

import os
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from engine.animation import steps  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.characters import pose  # noqa: E402
from engine.characters.presets import CharacterSpec, fur, guest, mayor  # noqa: E402
from engine.core import V, rot, tilt  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from engine.scene import Scene  # noqa: E402

# sol dourado baixo pela frente-esquerda (o salão não tem teto): luz no rosto de quem olha para a câmera
SUNS["golden"] = ((-0.55, 0.62, 0.56), 1.0, 0.0)

rafael = CharacterSpec("Rafael", "waiter", expression="smile")
rival = CharacterSpec("Rival", "swept", "#ffe0cc", "#8e2a7e", "#ffc23a", hair="#1e1830",
                      expression="smile", ratio=1.05, band=(1.01, 1.09))
prefeito = mayor
hosp, hosp2 = guest, fur
CAST = (rafael, rival, prefeito, hosp, hosp2)
L_HIP = {"waiter": 1.48, "mayor": 1.184, "owner": 1.59}

ASSETS = HERE / "assets"
_HERO = {}

PED = V(0.0, 0.0, -0.7)            # pedestal (topo 0,72)
JAR = PED + V(0, 0.72, 0)          # base do jarro
JAR_MOUTH = JAR + V(0, 1.50, 0)
HINGE = V(0.95, 0.0, -4.2)         # dobradiça da laje (lado de trás)
LOOSE = V(2.675, 0.0, -3.4)        # centro da terra solta
TABLE = V(-2.5, 0.0, 1.1)          # mesinha com a tigela
CHAIR = V(-5.0, 0.0, -5.6)         # cadeira do Prefeito (frente +z)
TUN_Y = -5.0                       # chão do túnel
MOUND = V(2.7, TUN_Y, -3.4)        # montinho que recebe o Rival (altura 0,62)
MOUND_H = 0.62


def hero(m, name, o, P=np.eye(3), scale=1.0, recolor=None):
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
    if recolor:
        for k0, k1 in recolor.items():
            a[mat == k0, 9] = k1
    a[:, 10] = 0
    m.v.append(a)
    m.i.append(tri.ravel() + m.count)
    m.count += len(pos)


def sky_dome(m):
    th, ph = np.meshgrid(np.linspace(0, 2 * pi, 49), np.linspace(-0.12, pi / 2, 17))
    R = 820.0
    P = np.stack([R * np.cos(ph) * np.cos(th), R * np.sin(ph), R * np.cos(ph) * np.sin(th)], 2)
    m.add(P, 195, n=-P / R)


def up(shape):
    return np.broadcast_to(V(0, 1, 0), shape + (3,)).copy()


def world(m):
    sky_dome(m)
    # chão de fora (pátio de terra batida à esquerda/direita e atrás do palácio, até o morro da muralha)
    for x0, x1, z0, z1 in ((-120, -9.6, -60, 4), (24, 120, -60, 4), (-9.6, 24, -60, -8.6)):
        X, Z = np.meshgrid(np.linspace(x0, x1, 9), np.linspace(z0, z1, 9))
        m.add(np.stack([X, np.full_like(X, -0.01), Z], 2), 218, n=up(X.shape))
    for name in ("salao", "terra", "adega", "muralha"):
        hero(m, name, V(0, 0, 0))
    hero(m, "pedestal", PED)
    hero(m, "mesinha", TABLE)
    hero(m, "tigela", TABLE + V(0, 1.14, 0))
    hero(m, "cadeira", CHAIR)


def jar(m, t, buzz=0.0):
    """Jarro no pedestal: vibra (zumbido) sem sair do lugar; a base plana fica inteira no pedestal."""
    a = 0.012 * buzz * sin(t * 95.0)
    hero(m, "jarro", JAR, rot(0) @ np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]]))


def water(m, t, rip=0.0):
    hero(m, "agua", TABLE + V(0, 1.14 + 0.19, 0))


def slab(m, ang):
    """Laje articulada: gira em torno da dobradiça (eixo x), abrindo para trás, longe dos corpos."""
    c, s = cos(ang), sin(ang)
    Rx = np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
    hero(m, "laje", HINGE, Rx)


def foot_pair(o, yaw, w=0.17, fwd=0.0, ids=(0, 0)):
    A = rot(yaw)
    return tuple((o + A @ V(d * w, 0, fwd), ids[i]) for i, d in enumerate((-1, 1)))


def stand(m, t, spec, o, yaw, id, **k):
    k.setdefault("feet", foot_pair(o, yaw))
    return pose(m, t, spec, o, yaw, id=id, **k)


def hip_of(spec, o, bob=0.0):
    return o + V(0, L_HIP.get(spec.style, 1.36) + bob, 0)


def glass_cup(m, spec, o, yaw, hand_d=1, lift=0.55):
    """Taça na mão (mão em bolinha no pé/haste); devolve a posição da mão."""
    A = rot(yaw)
    hp = hip_of(spec, o) + A @ V(hand_d * 0.62, lift, 0.38)
    hero(m, "taca", hp + V(0, 0.083 - 0.01, 0))
    return hp


# ------------------------------------------------------------------------------------------------- testes
RAF = PED + V(-1.32, 0, 0.0)       # Rafael à esquerda do pedestal (pés fora do plinto)
RIV = PED + V(2.3, 0, 0.35)


from engine.characters.presets import _STYLES  # noqa: E402
from engine.core import roll  # noqa: E402


def wobble(spec, t, yaw=0.0):
    """Micro-movimento que a engine soma ao quadril e à cabeça (para compensar onde há contato exato)."""
    ph = min(_STYLES.index(spec.style), 13)
    return rot(yaw) @ V(0.031 * sin(t * 4 + ph), 0.014 * sin(t * 6 + ph), 0), 0.043 * sin(t * 4 + ph)


def ear_pose(spec, t, u, yaw=0.0, target=None, side=1, bmax=-0.52):
    """Resolve o quadril para a orelha encostar na borda da boca do jarro: inclinação lateral `bank` e agachamento
    (bob) calculados para a cabeça (raio 0,51) tocar a borda com 1 cm de contato, sem entrar no gargalo."""
    b = bmax * u
    dh, dr = wobble(spec, t, yaw)
    A = rot(yaw)
    B = A @ roll(b)
    Hd = A @ roll(1.1 * b + dr) @ V(side, 0, 0)               # direção do centro da cabeça para a orelha (lado do jarro)
    E = JAR_MOUTH + V(-0.235, 0.035, 0) if target is None else target
    center = E - Hd * 0.50
    hip = center - B @ V(0, 1.49, 0.082) - dh
    o = V(hip[0], 0, hip[2])
    bob = hip[1] - L_HIP.get(spec.style, 1.36)
    return o, b, bob, E


def rafael_ear(m, t, u):
    """Rafael encosta a orelha na boca do jarro (pose resolvida), mão no pedestal, pés plantados fora do plinto."""
    o0 = RAF
    o, b, bob, E = ear_pose(rafael, t, 1.0)
    o = o0 + (o - o0) * u
    hand = PED + V(-0.78, 0.72 + 0.083 - 0.01, 0.78)
    stand(m, t, rafael, o, 0.0, "raf_ear", bob=bob * u, bank=b * u, hands=[None, hand],
          feet=foot_pair(V(o[0] - 0.12, 0, o[2]), 0.0), expression="squint" if u > 0.5 else "determined")


CUP_WALL = V(-7.4, 2.62, -8.0)    # ponto da parede do fundo onde o Prefeito encosta o copo


def mayor_cup(m, t):
    """Prefeito ouve pela parede: borda plana do copo inteira na pedra, orelha no fundo do copo, mão na lateral."""
    yaw = -pi / 2                                  # de lado para a parede; o lado esquerdo (-x local) fica para -z
    rim = CUP_WALL + V(0, 0, 0.004)
    hero(m, "copo", rim, tilt(pi / 2))             # boca para -z (encostada), fundo para +z
    E = rim + V(0, 0, 0.30 + 0.006)                # orelha no fundo do copo
    o, b, bob, _ = ear_pose(prefeito, t, 1.0, yaw, E, side=-1, bmax=0.12)
    hand = rim + V(0, -(0.13 + 0.083 - 0.015), 0.16)
    stand(m, t, prefeito, o, yaw, "pref_copo", bob=bob, bank=b, hands=[hand, None], expression="surprised")


def rival_fall(m, t):
    """Rival sentado no montinho do túnel: quadril no topo do monte, joelhos dobrados, pés no chão, taça erguida."""
    yaw = 0.0
    top = MOUND + V(0, MOUND_H, 0)
    hip = top + V(0, 0.13, 0.0)
    po = hip - V(0, L_HIP.get(rival.style, 1.36), 0)
    feet = tuple((V(MOUND[0] + d * 0.24, TUN_Y, MOUND[2] + 1.0), None) for d in (-1, 1))
    hp = hip + V(0.62, 1.55, 0.25)
    hero(m, "taca", hp + V(0, 0.083 - 0.01, 0))
    hands = [hip + V(-0.66, 1.5, 0.2), hp]
    pose(m, t, rival, po, yaw, feet=feet, hands=hands, id="riv_sent", expression="surprised", lean=-0.12)


def rival_toast(m, t):
    """Brinde ao pote: taça erguida na direção do jarro, a 30 cm dele (não encosta)."""
    o = LOOSE + V(0.1, 0, 0.0)
    yaw = -2.2
    A = rot(yaw)
    hp = JAR + V(0.62 + 0.42, 1.55, -0.3)
    hero(m, "taca", hp + V(0, 0.083 - 0.01, 0))
    stand(m, t, rival, o, yaw, "riv_brinde", hands=[None, hp], expression="smile")


def lineup(m, t):
    c = V(0.0, 0.0, 2.2)
    specs = ((hosp, "surprised"), (prefeito, "neutral"), (rafael, "determined"), (rival, "squint"), (hosp2, "surprised"))
    for i, (spec, ex) in enumerate(specs):
        o = c + V(-4.4 + 2.2 * i, 0, 0.0)
        stand(m, t, spec, o, 0.0, f"el{i}", expression=ex)


def walker(m, t, t0):
    o0, yaw, stride, cad = V(-6.5, 0, 1.6), 0.5 * pi, 0.8, 2.0
    A = rot(yaw)
    phase = max(0.0, t - t0) * cad
    feet = steps(phase, lambda j, d: o0 + A @ V(0.17 * d, 0, (j + 0.5) * stride))
    o = o0 + A @ V(0, 0, phase * stride)
    pose(m, t, rafael, o, yaw, feet=feet, bob=0.06 * sin(phase * pi) ** 2, lean=0.08, bank=0.05 * cos(phase * pi),
         id="raf_anda", expression="determined")


def hall_scene(m, t):
    """Abertura: Rafael levanta a mão pedindo silêncio, Rival com a taça, Prefeito cochilando sentado ao fundo."""
    A = rot(0.0)
    hip = hip_of(rafael, RAF)
    stand(m, t, rafael, RAF, 0.35, "raf", hands=[hip + rot(0.35) @ V(-0.55, 1.15, 0.35), PED + V(-0.72, 0.72 + 0.073, 0.2)],
          expression="determined", turn=-0.2)
    yv = -0.55
    hp = glass_cup(m, rival, RIV, yv, -1)
    stand(m, t, rival, RIV, yv, "riv", hands=[hp, None], expression="smile")
    seated(m, t, prefeito, CHAIR, 0.0, "pref", expression="blink")


def seated(m, t, spec, chair, yaw, id, expression="neutral", nod=None):
    """Sentado de verdade: quadril sobre a almofada junto da borda (a coxa sai por cima da quina), costas no encosto,
    pés no piso à frente (joelhos dobrados). chair = borda da frente do assento no chão."""
    A = rot(yaw)
    dh, _ = wobble(spec, t, yaw)
    hip = chair + A @ V(0, 0.70 + 0.10, -0.05) - dh
    po = hip - V(0, L_HIP.get(spec.style, 1.36), 0)
    feet = tuple((chair + A @ V(d * 0.2, 0, 0.55), None) for d in (-1, 1))
    hands = [hip + A @ V(d * 0.5, 0.12, 0.22) for d in (-1, 1)]
    pose(m, t, spec, po, yaw, feet=feet, hands=hands, id=id, expression=expression,
         nod=(0.25 + 0.04 * sin(t * 1.3)) if nod is None else nod)


def tunnel_scene(m, t):
    for spec, o, yaw in ((hosp, V(-0.3, TUN_Y, -3.2), pi), (hosp2, V(5.3, TUN_Y, -3.0), pi)):
        stand(m, t, spec, o, yaw + 0.3, f"esc{spec.style}", expression="determined", lean=0.25)
        hero(m, "pa", o + rot(yaw) @ V(0.35, 0.0, 0.85), tilt(-0.5))
    hero(m, "terra_solta", LOOSE + V(0, -0.02, 0))


def animate(m, t):
    s = m.shot
    jar(m, t, 1.0 if s == "jarro" and t > 0.5 else 0.0)
    water(m, t)
    slab(m, 0.0)
    if s != "tunel":
        hero(m, "terra_solta", LOOSE + V(0, -0.02, 0))
    hero(m, "grade", V(5.8, 0.0, -3.4))
    if s == "salao":
        hall_scene(m, t)
    if s == "elenco":
        lineup(m, t)
    if s in ("orelha", "orelha_lado"):
        rafael_ear(m, t, 1.0)
    if s == "andando":
        walker(m, t, 5.0)
    if s == "tunel":
        tunnel_scene(m, t)
        rival_fall(m, t)
    if s == "copo":
        mayor_cup(m, t)
    if s == "brinde":
        rafael_ear(m, t, 1.0)
        rival_toast(m, t)
    feet = np.zeros((16, 3), "f4")
    fp = [p for sl in m.soles[:8] for p in sl]
    if fp:
        feet[: len(fp)] = np.array(fp)
    m.uniforms.update(dict(feet=feet, nfeet=len(fp) // 2, jarC=np.array(JAR, "f4"), buzz=0.0, bowlC=np.array(TABLE + V(0, 1.33, 0), "f4"), rip=0.0, lamps=0.0, rainy=0.0))


def T(x):
    return tuple(float(v) for v in x)


def shot(name, t0, eye, aim, fov, shadow, drift=(0, 0, 0)):
    e2 = V(*eye) + V(*drift)
    return Shot(name, t0, [(t0, T(eye), T(aim), fov), (t0 + 1.0, T(e2), T(aim), fov)], light="golden",
                shadow=shadow, sd=0.3)


TEST_SHOTS = [
    shot("jarro", 0.0, JAR + V(1.2, 2.6, 4.2), JAR + V(0, 0.8, 0), 34, (T(PED), 6)),
    shot("salao", 1.0, V(0.5, 7.5, 17.0), V(0.0, 2.0, -2.5), 50, ((0, 0, -2), 14)),
    shot("elenco", 2.0, V(0.0, 4.6, 24.0), V(0.0, 1.8, 2.2), 46, ((0, 0, 2), 10)),
    shot("orelha", 3.0, PED + V(-0.6, 3.2, 6.0), PED + V(-0.6, 2.0, 0), 40, (T(PED), 6)),
    shot("orelha_lado", 4.0, PED + V(-0.9, 3.0, -5.6), PED + V(-0.6, 2.0, 0), 40, (T(PED), 6)),
    shot("andando", 5.0, V(-4.5, 3.2, 12.5), V(-4.5, 1.5, 2.0), 44, ((-4.5, 0, 2), 8), (0.8, 0, 0)),
    shot("tunel", 6.0, V(2.6, -1.6, 11.0), V(2.6, -3.4, -2.6), 50, ((3, -5, -2), 10)),
    shot("adega", 7.0, V(19.5, -2.4, 13.0), V(19.5, -3.0, -3.0), 48, ((19.5, -5, -3), 9)),
    shot("muralha", 8.0, V(0.0, 3.6, -3.0), V(0.0, 4.4, -45.0), 50, ((0, 0, -8), 20)),
    shot("copo", 9.0, V(-4.3, 3.0, -6.2), V(-7.4, 2.5, -7.7), 40, ((-7, 0, -7), 6)),
    shot("brinde", 10.0, V(1.2, 4.2, 5.5), V(1.4, 1.8, -2.2), 46, ((1, 0, -2), 8)),
]

scene = Scene(10.9, TEST_SHOTS, world, animate, shader=(HERE / "look.glsl").read_text(), music=0, cast=CAST)
scene.glass = 208  # vidro translúcido (taça, copo): passada alfa da engine (tools/engine-patches)
CONTACT_IGNORE_K = {195, 210}
