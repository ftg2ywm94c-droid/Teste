"""O jarro vazio derrubou o rival (HISTÓRIA DE FICÇÃO). Calibração privada (NÃO POSTAR).

CENA DE TESTE (antes dos trechos): modelos-herói do Blender 5.2.6 (blender/models.py -> assets/*.npz), elenco fixo do
E se? (docs/personagens-e-se.md) e quadros de contato. Rafael = waiter, Rival = swept com terno ameixa, Prefeito =
mayor, Hóspede = guest, Hóspede 2 = fur.

Mapa (metros da engine, boneco ~3,3 m; x direita, z para a câmera): salão sem teto x -9..9, z -8..4; pedestal com o
jarro em PED; laje articulada atrás (z -4,2..-2,6); terra solta à direita da laje; sob o piso a terra em corte com o
túnel (frente aberta em z 4) e, à direita, a adega do Rival.
"""

import json
import os
import sys
from math import atan, atan2, cos, pi, radians, sin, tan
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
CHAIR = V(-4.0, 0.0, -4.9)         # cadeira do Prefeito (frente +z)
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


def animate_test(m, t):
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


# ============================================================================== FILME (voz v2, 44,6 s)
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from numcam import Cam  # noqa: E402

WORDS = json.loads((HERE / "words.json").read_text())
END = WORDS[-1]["e"] + 1.2


def w(i):
    return WORDS[i]["s"]


def wn(i):
    return WORDS[i]["w"].strip(".,!:?“”")


def sm(a, b, x):
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerpv(a, b, u):
    return a + (b - a) * u


def face(a, b):
    d = b - a
    return atan2(d[0], d[2])


def angmix(a, b, u):
    d = (b - a + pi) % (2 * pi) - pi
    return a + d * u


# ---- lugares
RAF_E = ear_pose(rafael, 0.0, 1.0)[0]                   # Rafael junto do jarro (base da pose da orelha)
RAF_FEET = foot_pair(V(RAF_E[0] - 0.12, 0, RAF_E[2]), 0.0)
FUL = V(1.15, -0.05, -2.45)                             # pino do fulcro da alavanca (no rasgo do piso)
RAF_LEV = V(1.78, 0, -0.32)                             # Rafael na alavanca (fora do pedestal)
RIV0 = V(2.5, 0, -1.75)
RIV1 = V(2.6, 0, -2.2)
RIV_T = V(2.7, 0, -3.3)                                 # sobre a terra solta
YRIV = face(RIV0, PED) + 0.15
PREF_UP = CHAIR + V(0, 0, 0.55)                             # Prefeito em pé diante da cadeira
CUP_YAW = pi / 2
GRADE_X = -4.45                                         # corda da grade (fundo, à esquerda da janela)
SINO_X = -5.3
PREF_ROPE = V(GRADE_X + 0.05, 0, -6.72)
PREF_SINO = V(SINO_X - 0.05, 0, -6.42)
HOSP_O, HOSP2_O = V(0.8, TUN_Y, -3.5), V(4.7, TUN_Y, -3.5)
GRADE_PARK, GRADE_SHUT = V(5.8, 0.0, -3.4), V(1.9, 0.0, -3.4)
G = 9.8


RAF_GO = w(81) - 1.0                                    # Rafael sai do jarro para a alavanca


def cup_in_hand(m, hand, yaw):
    """Copo seguro pela lateral: a mão encosta no meio do vidro, por fora do corpo (raio 0,14 + mão 0,083)."""
    hero(m, "copo", hand + rot(yaw) @ V(-0.225, -0.15, 0.0))


class Track:
    """Trilho de um boneco: parado, arrasto curto de pés para girar e caminhadas com pé plantado (steps da engine)."""

    def __init__(s, o, yaw, base, feet=None):
        s.segs, s.o, s.yaw, s.base = [], V(*o), yaw, base
        s.feet = [p for p, _ in foot_pair(s.o, yaw)] if feet is None else [p for p, *_ in feet]
        s.t = -1e9
        s.k = 0

    def _push(s, seg):
        s.k += 1
        seg["k"] = s.k
        seg["feet0"], seg["o0"], seg["yaw0"] = list(s.feet), V(*s.o), s.yaw
        s.segs.append(seg)

    def turn(s, t0, yaw, dur=0.5, o=None):
        o = s.o if o is None else V(*o)
        f1 = [p for p, _ in foot_pair(o, yaw)]
        s._push(dict(kind="shuf", t0=t0, t1=t0 + dur, feet1=f1, o1=o, yaw1=yaw))
        s.feet, s.o, s.yaw, s.t = f1, o, yaw, t0 + dur
        return t0 + dur

    def walk(s, t0, p1, stride=0.8, cad=2.0, back=False, yaw=None):
        p1 = V(*p1)
        dv = (p1 - s.o) * V(1, 0, 1)
        D = float(np.linalg.norm(dv))
        u = dv / max(D, 1e-9)
        hd = face(s.o, p1) if not back else face(p1, s.o)
        hd = hd if yaw is None else yaw
        n = max(1, int(np.ceil(D / stride)))
        st = D / n
        A = rot(hd)
        side = rot(face(s.o, p1)) @ V(1, 0, 0)
        p0 = V(*s.o)

        def at(j, d):
            return p0 + u * ((j + 0.5) * st) + side * (0.17 * d)

        start = [at(0, -1), at(-1, 1)]
        t1 = s.turn(t0, hd, 0.45)
        s.feet = start
        s.segs[-1]["feet1"] = start
        dur = n / cad
        endf = [at(n if n % 2 == 0 else n - 1, -1), at(n if n % 2 == 1 else n - 1, 1)]
        s._push(dict(kind="walk", t0=t1, t1=t1 + dur, at=at, n=n, st=st, cad=cad, A=A, p0=p0, u=u, yaw1=hd))
        s.feet, s.o, s.yaw, s.t = endf, p0 + u * (n * st), hd, t1 + dur
        s.segs[-1]["o1"] = V(*s.o)
        return s.t

    def custom(s, t0, t1, fn, o1=None, yaw1=None, feet1=None):
        s._push(dict(kind="custom", t0=t0, t1=t1, fn=fn))
        if o1 is not None:
            s.o = V(*o1)
        if yaw1 is not None:
            s.yaw = yaw1
        if feet1 is not None:
            s.feet = list(feet1)
        s.t = t1
        return t1

    def at_t(s, t):
        prev = None
        for sg in s.segs:
            if t < sg["t0"]:
                break
            prev = sg
            if t < sg["t1"]:
                return s._inside(sg, t)
        if prev is None:
            f = s.segs[0]["feet0"] if s.segs else s.feet
            o = s.segs[0]["o0"] if s.segs else s.o
            yw = s.segs[0]["yaw0"] if s.segs else s.yaw
            return o, yw, [(f[0], s.base), (f[1], s.base + 1)], 0.0, False, {}
        nxt = s.segs[s.segs.index(prev) + 1] if s.segs.index(prev) + 1 < len(s.segs) else None
        f = nxt["feet0"] if nxt else s.feet
        o = nxt["o0"] if nxt else s.o
        yw = nxt["yaw0"] if nxt else s.yaw
        b = s.base + 10 * prev["k"]
        return o, yw, [(f[0], b), (f[1], b + 1)], 0.0, False, prev.get("hold", {})

    def _inside(s, sg, t):
        u = (t - sg["t0"]) / (sg["t1"] - sg["t0"])
        if sg["kind"] == "shuf":
            f = []
            for i in range(2):
                ui = sm(0.5 * i, 0.5 * i + 0.5, u)
                fid = None if 0 < ui < 1 else s.base + 10 * sg["k"] + (5 if ui >= 1 else 7) + i
                f.append((lerpv(sg["feet0"][i], sg["feet1"][i], ui) + V(0, 0.06 * sin(pi * ui), 0), fid,
                          rot(angmix(sg["yaw0"], sg["yaw1"], ui))))
            return lerpv(sg["o0"], sg["o1"], sm(0, 1, u)), angmix(sg["yaw0"], sg["yaw1"], sm(0, 1, u)), f, 0.0, False, {}
        if sg["kind"] == "walk":
            ph = (t - sg["t0"]) * sg["cad"]
            ft = steps(ph, sg["at"])
            f = [(p, None if j is None else s.base + 10 * sg["k"] + 1000 + j) for p, j, *_ in ft]
            o = sg["p0"] + sg["u"] * (ph * sg["st"])
            return o, sg["yaw1"], f, 0.06 * sin(ph * pi) ** 2, True, {"ph": ph}
        o, yw, f, ex = sg["fn"](u, sg)
        return o, yw, f, ex.get("bob", 0.0), False, ex


def swing_hands(o, yaw, ph, spec):
    A = rot(yaw)
    sw = cos(ph * pi)
    L = L_HIP.get(spec.style, 1.36)
    return [o + A @ V(0.476 * d, L + 0.06 + 0.1 * sw * sw, 0.1 + d * sw * 0.36) for d in (-1, 1)]


def rest_hand(spec, o, yaw, d, t):
    A = rot(yaw)
    hip = o + V(0, L_HIP.get(spec.style, 1.36), 0)
    return hip + A @ V(d * 0.496, 0.036 + 0.05 * sin(5 * t + d), 0.094)


def hand_on_face(spec, o, yaw, d=1, nod=0.0, bob=0.0):
    A = rot(yaw)
    head = o + V(0, L_HIP.get(spec.style, 1.36) + bob, 0) + A @ V(0, 1.49, 0.082)
    dirn = A @ (tilt(nod) @ V(0.62 * d, -0.42, 0.66))
    return head + dirn / np.linalg.norm(dirn) * (0.51 + 0.083 + 0.012)


def point_at(spec, o, yaw, target, d=1, reach=0.95):
    A = rot(yaw)
    sh = o + V(0, L_HIP.get(spec.style, 1.36), 0) + A @ V(0.33 * d, 0.87, 0.03)
    v = target - sh
    return sh + v / np.linalg.norm(v) * reach


def lever_dir(a):
    return V(0, sin(a), cos(a))


LEV_A0, LEV_A1 = radians(62), radians(22)


def lever_angle(t):
    return LEV_A0 + (LEV_A1 - LEV_A0) * sm(w(91), w(91) + 0.5, t)


def draw_lever(m, a):
    """Alavanca no pino do fulcro: o braço (z local) gira em torno de x; ângulo a acima da horizontal, para +z."""
    Rm = np.column_stack([V(1, 0, 0), lever_dir(a + pi / 2), lever_dir(a)])
    hero(m, "alavanca", FUL, Rm)


def slab_angle(t):
    """Laje: a ponta curta da alavanca levanta a frente (contato com a face de baixo), depois a laje gira até
    passar da vertical e cai deitada atrás (pi), com um quique amortecido."""
    a = lever_angle(t)
    tip = FUL - lever_dir(a) * 0.42
    d = HINGE[2] - tip[2]
    d = abs(d)
    ang_lift = 0.0
    if tip[1] > -0.25:
        # resolve -0.25 cos(x) + d sin(x) = tip.y  (face de baixo apoiada na ponta)
        r = np.hypot(0.25, d)
        ang_lift = float(np.arcsin(min(1.0, (tip[1]) / r)) + atan2(0.25, d))
    t0 = w(91) + 0.5
    if t < t0:
        return max(0.0, ang_lift)
    u = (t - t0)
    up = 0.55
    if u < up:   # sobe até a vertical desacelerando
        return ang_lift + (pi / 2 - ang_lift) * sin(pi / 2 * u / up)
    fall = 0.42
    if u < up + fall:   # cai para trás acelerando (gravidade)
        x = (u - up) / fall
        return pi / 2 + pi / 2 * x * x
    x = u - up - fall
    return pi - 0.05 * abs(sin(x * 18)) * np.exp(-x * 9)


T_CEDE = w(91)                # "cedeu": a terra começa a ceder
T_FALL = w(96) - 0.95         # queda de ~4,4 m em 0,95 s; pousa sentado em "caiu"
T_LAND = w(96)


def loose_drop(t):
    if t < T_CEDE:
        return 0.0
    if t < T_FALL:
        return -0.06 * sm(T_CEDE, T_FALL, t)
    tau = t - T_FALL + 0.08
    return -0.06 - 0.5 * G * tau * tau


def build_tracks():
    TR = {}
    # Rafael: pede silêncio junto do jarro, encosta a orelha, vai até a alavanca pela frente do pedestal
    r = Track(RAF_E, 0.0, 100, feet=RAF_FEET)
    t = r.turn(RAF_GO, face(RAF_E, V(-1.35, 0, 0.75)), 0.4, o=RAF_E + V(-0.02, 0, 0.16))   # transfere o peso ao sair
    t = r.walk(t, V(-1.35, 0, 0.75), stride=0.95, cad=2.8)
    t = r.walk(t, V(1.4, 0, 0.8), stride=1.0, cad=2.8)
    t = r.walk(t, RAF_LEV, stride=0.9, cad=2.8)
    r.turn(t, face(RAF_LEV, FUL + V(0, 0, 0.9)), 0.45)
    TR["rafael"] = r
    # Rival: passo curto para trás rindo (beat 4) e dois passos de costas até a terra solta no brinde (beat 7)
    v = Track(RIV0, YRIV, 300)
    t = v.walk(w(27), RIV1, stride=0.5, cad=2.0, back=True, yaw=YRIV)
    t = v.walk(w(52) - 0.55, RIV_T, stride=0.55, cad=2.2, back=True, yaw=YRIV)
    TR["rival"] = v
    # Prefeito: levanta da cadeira, vai até a parede do fundo (copo), depois até as cordas
    p = Track(PREF_UP, 0.0, 500)
    t = p.walk(w(46) + 0.4, V(-5.3, 0, -4.4), stride=0.7, cad=2.2)
    t = p.walk(t, V(-7.45, 0, -6.92), stride=0.78, cad=2.4)
    p.turn(t, CUP_YAW, 0.5, o=V(-7.36, 0, -6.98))   # gira transferindo o peso
    t = p.walk(w(81) - 0.6, V(-5.4, 0, -5.95), stride=0.75, cad=2.6)
    t = p.walk(t, PREF_ROPE, stride=0.75, cad=2.6)
    p.turn(t, pi, 0.5)
    p.turn(w(108) - 0.5, pi / 2, 0.45, o=PREF_SINO)
    TR["prefeito"] = p
    return TR


TRACKS = build_tracks()


def rings(m, c, r, k=219, n=28, w_=0.018, up_=V(0, 1, 0)):
    """Anel fino (som/tremor) desenhado com bastões curtos; não tem corpo (fora do teste de contato)."""
    a = np.linspace(0, 2 * pi, n + 1)
    e1 = V(1, 0, 0) if abs(up_[0]) < 0.9 else V(0, 1, 0)
    e1 = e1 - up_ * float(np.dot(e1, up_))
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(up_, e1)
    pts = [c + r * (cos(x) * e1 + sin(x) * e2) for x in a]
    for p0, p1 in zip(pts[:-1], pts[1:]):
        m.rod(p0, p1, w_, k)


def jar_radius(y):
    """Raio externo do jarro na altura y (mundo), para os anéis de tremor subirem colados nele."""
    prof = [(0.0, 0.34), (0.16, 0.47), (0.32, 0.56), (0.50, 0.62), (0.66, 0.64), (0.84, 0.61), (1.00, 0.53),
            (1.13, 0.40), (1.23, 0.28), (1.31, 0.205), (1.5, 0.26)]
    h = y - JAR[1]
    for (h0, r0), (h1, r1) in zip(prof[:-1], prof[1:]):
        if h <= h1:
            return r0 + (r1 - r0) * (h - h0) / (h1 - h0)
    return 0.26


def effects(m, t):
    # poeira pulando dentro da boca (do lado oposto à orelha: +x), "pulou" .. "mais"
    if w(34) - 0.1 < t < w(40):
        rng = np.random.default_rng(3)
        for i in range(14):
            ph = (t - w(34) + rng.uniform(0, 0.4)) % 0.55
            hgt = 0.5 * G * ph * (0.55 - ph) * 0.9
            p = JAR_MOUTH + V(0.03 + rng.uniform(0.0, 0.12), -0.06 + hgt, rng.uniform(-0.12, 0.12))
            m.ball(p, 0.022, 220)
    # anéis de som saindo da boca do jarro ("zumbiu" até "pote")
    if w(49) - 0.1 < t < w(55) + 0.4:
        for i in range(4):
            ph = ((t - w(49)) * 1.4 + i / 4) % 1.0
            rings(m, JAR_MOUTH + V(0, 0.08 + 0.7 * ph, 0), 0.3 + 0.9 * ph, w_=0.02 * (1 - ph) + 0.004)
    # tremor: anéis no chão em volta do pedestal e na parede do copo (beat 8) e subindo pelo pedestal até a orelha (beat 9)
    if w(57) < t < w(75):
        for i in range(3):
            ph = ((t - w(57)) * 0.8 + i / 3) % 1.0
            rings(m, PED + V(0, 0.02, 0), 1.0 + 2.6 * ph, w_=0.022 * (1 - ph) + 0.004)
            rings(m, CUP_WALL + V(0, 0, 0.03), 0.2 + 0.8 * ph, w_=0.016 * (1 - ph) + 0.003, up_=V(0, 0, 1))
    if w(67) - 0.2 < t < w(76):
        for i in range(3):
            ph = ((t - w(67)) * 0.7 + i / 3) % 1.0
            y = 0.04 + 2.1 * ph
            rr = 0.93 if y < 0.72 else jar_radius(y) + 0.05
            rings(m, V(PED[0], y, PED[2]), rr, w_=0.018)
    # terra caindo do buraco (partículas com rastro)
    if T_FALL - 0.1 < t < T_LAND + 1.2:
        rng = np.random.default_rng(11)
        for i in range(26):
            t0 = T_FALL + rng.uniform(-0.1, 0.5)
            tau = t - t0
            if tau < 0:
                continue
            p0 = LOOSE + V(rng.uniform(-0.8, 0.8), -0.05, rng.uniform(-0.7, 0.7))
            y = p0[1] - 0.5 * G * tau * tau
            floor = TUN_Y + 0.05
            if y < floor:
                continue
            p = V(p0[0], y, p0[2])
            m.ball(p, 0.05 + 0.03 * (i % 3), 222)   # torrão em queda: partícula, sem corpo
            m.rod(p, p + V(0, min(0.18, G * tau * 0.03), 0), 0.012, 221)


def film_props(m, t):
    jar(m, t, sm(w(49) - 0.1, w(49) + 0.2, t) * (1 - sm(w(55), w(55) + 0.5, t)))
    rip = sm(w(45) - 0.3, w(45), t) * (1 - sm(w(46) + 1.2, w(47) + 1.5, t))
    water(m, t)
    slab(m, slab_angle(t))
    draw_lever(m, lever_angle(t))
    dy = loose_drop(t)
    if t < T_FALL + 0.05:
        hero(m, "terra_solta", LOOSE + V(0, -0.02 + dy, 0))
    gx = lerpv(GRADE_PARK, GRADE_SHUT, sm(w(104), w(105) + 0.25, t))
    hero(m, "grade", gx)
    effects(m, t)
    return rip


def film_cast(m, t):
    # ================= Rafael
    tr = TRACKS["rafael"]
    o, yaw, feet, bob, walking, ex = tr.at_t(t)
    A = rot(yaw)
    ped_hand = PED + V(-0.78, 0.72 + 0.083 - 0.01, 0.78)
    exr = "determined"
    if t < RAF_GO:
        u = sm(w(25), w(28) + 0.1, t) * (1 - sm(RAF_GO - 0.6, RAF_GO, t))
        oe, b, bb, _ = ear_pose(rafael, t, 1.0)
        hip = hip_of(rafael, RAF_E)
        hush = sm(0.15, 0.6, t) * (1 - sm(w(10) + 0.2, w(11) + 0.4, t))   # mão levantada pedindo silêncio
        h0 = lerpv(rest_hand(rafael, RAF_E, 0.0, -1, t), hip + V(-0.55, 1.3, 0.35), hush)
        exr = "squint" if u > 0.6 else ("determined" if t < w(25) else "neutral")
        if w(43) < t < w(45):
            exr = "determined"
        stand(m, t, rafael, lerpv(RAF_E, oe, u), 0.0, "rafael", bob=bb * u, bank=b * u, feet=RAF_FEET,
              hands=[h0, ped_hand], expression=exr, turn=-0.15 * (1 - u))
    else:
        hands = swing_hands(o, yaw, ex.get("ph", 0.0), rafael) if walking else [None, None]
        if walking and w(84) < t < w(88) + 0.6:   # aponta a laje enquanto anda
            hands[0] = point_at(rafael, o, yaw, HINGE + V(0, 0, 0.8), -1)
        lean = 0.0
        if not walking and t > w(88):
            a = lever_angle(t)
            g = sm(w(88) + 0.2, w(90), t)
            for i, s_ in enumerate((1.52, 1.76)):
                hp = FUL + lever_dir(a) * s_ + V(0.055 + 0.083 - 0.012, 0, 0)
                hands[i] = lerpv(rest_hand(rafael, o, yaw, (-1, 1)[i], t), hp, g)
            lean = 0.12 * sm(w(91), w(91) + 0.5, t)
            exr = "determined"
            if t > w(103):   # solta a alavanca e apoia a mão no pedestal, calmo
                g2 = sm(w(103), w(104) + 0.3, t)
                pass                 # as duas mãos seguem firmes na alavanca, só o corpo relaxa
                lean = lean * (1 - g2)
                exr = "smile" if t > w(110) else "neutral"
        pose(m, t, rafael, o, yaw, feet=feet, bob=bob, lean=lean, hands=hands, id="rafael", expression=exr)

    # ================= Rival
    tv = TRACKS["rival"]
    o, yv, feet, bob, walking, ex = tv.at_t(t)
    if t >= T_FALL:
        rival_falling(m, t)
    else:
        if np.linalg.norm((o - RIV_T) * V(1, 0, 1)) < 0.05:
            dy = loose_drop(t) + 0.02                       # sola apoiada no topo da terra solta (topo a +0,025)
            # terra cedendo: o apoio desce e leva os pés junto (pé sobre apoio animado, sem âncora fixa no chão)
            feet = [(p + V(0, dy, 0), *rest_) if t < T_CEDE else (p + V(0, dy, 0), None) for p, *rest_ in feet]
            o = o + V(0, dy, 0)
        A = rot(yv)
        hip = hip_of(rival, o, bob)
        cup = hip + A @ V(-0.62, 0.55, 0.38)                # taça na mão esquerda (mão sob o pé da taça)
        hands = [cup, rest_hand(rival, o, yv, 1, t)]
        exv, nod, bank, trn = "smile", 0.0, 0.0, 0.0
        laugh = 0.0
        if w(17) < t < w(25):                               # ri; aponta o jarro em "ordens"; ergue a taça
            laugh = sm(w(18), w(18) + 0.2, t) * (1 - sm(w(19) - 0.1, w(19) + 0.2, t)) + 0.5 * sm(w(24), w(24) + 0.3, t)
            g = sm(w(22), w(23), t) * (1 - sm(w(25), w(25) + 0.4, t))
            hands[1] = lerpv(hands[1], point_at(rival, o, yv, JAR + V(0, 1.0, 0), 1, 0.9), g)
            cup = lerpv(cup, hip + A @ V(-0.6, 1.25, 0.45), sm(w(23), w(24), t) * (1 - sm(w(26), w(27), t)))
            hands[0] = cup
            exv = "squint"
        elif w(25) <= t < w(46):                            # segue rindo; bate a mão na perna
            laugh = 0.6 + 0.4 * sm(w(37), w(38), t) * (1 - sm(w(39) + 0.5, w(40), t))
            slap = abs(sin((t - w(37)) * 7.0)) * sm(w(37), w(38), t) * (1 - sm(w(40) + 0.6, w(41), t))
            pat = abs(sin((t - w(44)) * 6.0)) * sm(w(44), w(45), t) * (1 - sm(w(46) - 0.3, w(46), t))
            thigh = hip + A @ V(0.36, -0.30, 0.30)
            hands[1] = lerpv(hands[1], thigh + V(0, 0.18 * (slap + pat), 0), max(sm(w(37), w(37) + 0.3, t), sm(w(44), w(44) + 0.3, t)) * (1 - sm(w(46) - 0.2, w(46), t)))
            exv = "squint"
        elif w(46) <= t < w(57):                            # brinda ao pote (taça 30 cm longe do jarro)
            g = sm(w(51), w(52), t) * (1 - sm(w(56), w(57), t))
            toast = JAR + V(1.1, 1.75, -0.55)
            cup = lerpv(cup, toast, g)
            hands[0] = cup
            exv = "smile"
        else:                                               # sobre a terra solta: ri, braços cruzados, "não"
            laugh = 0.5 * (1 - sm(w(81), w(82), t))
            if t > w(82):
                cr = sm(w(82), w(83), t)
                hands = [lerpv(cup, hip + A @ V(-0.2, 0.60, 0.56), cr), lerpv(hands[1], hip + A @ V(0.2, 0.54, 0.52), cr)]
                cup = hands[0] + V(0, 0.083 - 0.01, 0) if cr < 1 else hands[0]
                trn = 0.35 * sin((t - w(85)) * 5.0) * sm(w(85), w(86), t) * (1 - sm(w(88), w(89), t))
            exv = "squint" if t < w(91) else "surprised"
            if t > w(91):
                hands = [lerpv(hands[0], hip + A @ V(-0.75, 0.9, 0.2), sm(w(91), w(92), t)),
                         lerpv(hands[1], hip + A @ V(0.75, 0.9, 0.2), sm(w(91), w(92), t))]
                cup = hands[0]
        bank += 0.06 * sin(t * 13) * laugh
        bob += 0.03 * abs(sin(t * 13)) * laugh
        hero(m, "taca", cup + V(0, 0.083 - 0.01, 0))
        pose(m, t, rival, o, yv, feet=feet, bob=bob, bank=bank, nod=nod, turn=trn, hands=hands, id="rival", expression=exv)

    # ================= Prefeito
    tp = TRACKS["prefeito"]
    o, yp, feet, bob, walking, ex = tp.at_t(t)
    stand_up = w(46) - 0.4
    if t < stand_up + 0.8:
        u = sm(stand_up, stand_up + 0.8, t)
        exp = "blink" if t < w(26) else ("surprised" if t > w(40) else "squint")
        if u <= 0:
            nod = 0.25 + 0.04 * sin(t * 1.3) if t < w(26) else (0.0 if t > w(40) else 0.1)
            lean = 0.18 * sm(w(41), w(42), t)
            pref_seated(m, t, exp, nod, lean)
        else:
            pref_rise(m, t, u)
    else:
        A = rot(yp)
        hip = hip_of(prefeito, o, bob)
        cup_held = hip + A @ V(-0.5, 0.25, 0.30)
        hands = swing_hands(o, yp, ex.get("ph", 0.0), prefeito) if walking else [None, None]
        exp = "surprised"
        trn_p = 0.0
        drew = False
        if t < w(81) - 0.6:
            hands[0] = cup_held
            cp, cP = cup_held + A @ V(-0.225, -0.15, 0.0), np.eye(3)
            if t > w(63) and not walking:   # leva o copo à parede e encosta a orelha no fundo
                g = sm(w(63), w(64), t)
                o2, b, bb, _ = ear_pose(prefeito, t, 1.0, CUP_YAW, CUP_WALL + V(0, 0, 0.004 + 0.306), side=1, bmax=-0.12)
                rim = CUP_WALL + V(0, 0, 0.004)
                cp = lerpv(cp, rim, g) + A @ V(0, 0, 0.6 * sin(pi * g))   # leva o copo pela frente do corpo
                cP = tilt(pi / 2 * g)
                hand = cp + V(0, -(0.13 + 0.083 - 0.015), 0.16 * g)
                bob, bank = bb * g, b * g
                o = lerpv(o, o2, g)
                hands = [hand, None]
                hero(m, "copo", cp, cP)
                pose(m, t, prefeito, o, yp, feet=feet, bob=bob, bank=bank, hands=hands, id="prefeito", expression="surprised")
                drew = True
            else:
                cup_in_hand(m, cup_held, yp)
                if hands[1] is None:
                    hands[1] = rest_hand(prefeito, o, yp, 1, t)
        else:
            # carrega o copo na mão esquerda; puxa a corda da grade em "fechou" e a do sino em "tocou"
            hands[0] = cup_held
            cup_in_hand(m, cup_held, yp)
            if hands[1] is None:
                hands[1] = rest_hand(prefeito, o, yp, 1, t)
            if not walking and t > w(104):
                pull_g = sm(w(104) - 0.2, w(104) + 0.4, t) * (1 - sm(w(107) + 0.2, w(107) + 0.5, t))
                pull_s = sm(w(109) - 0.2, w(110) + 0.1, t)
                if pull_g > 0:
                    hands[1] = V(GRADE_X, 1.57 + 0.2 + 0.083 - 0.2 * sm(w(104), w(105) + 0.25, t), -7.55 + 0.13)
                elif pull_s > 0:
                    hands[1] = V(SINO_X, 1.57 + 0.2 + 0.083 - 0.2 * sm(w(110), w(111), t), -7.05 + 0.13)
                    trn_p = -1.1 * sm(w(110), w(111), t)          # vira o rosto para a câmera ao tocar o sino
                exp = "determined"
        if not drew:
            pose(m, t, prefeito, o, yp, feet=feet, bob=bob, hands=hands, id="prefeito", expression=exp, turn=trn_p)

    # ================= escavadores
    for spec, o0, sd in ((hosp, HOSP_O, 1), (hosp2, HOSP2_O, -1)):
        digger(m, t, spec, o0, sd)


def pref_seated(m, t, exp, nod, lean):
    A = rot(0.0)
    dh, _ = wobble(prefeito, t)
    hip = CHAIR + V(0, 0.80, -0.05) - dh
    po = hip - V(0, L_HIP["mayor"], 0)
    feet = tuple((CHAIR + V(d * 0.2, 0, 0.55), 520 + i) for i, d in enumerate((-1, 1)))
    hands = [hip + V(-0.5, 0.12, 0.22), hip + V(0.5, 0.12, 0.22)]
    cup_in_hand(m, hands[0], 0.0)
    if t > w(26) + 0.5 and t < w(40):
        hands[1] = hand_on_face(prefeito, po, 0.0, 1, nod)
    pose(m, t, prefeito, po, 0.0, feet=feet, hands=hands, id="prefeito", expression=exp, nod=nod, lean=lean)


def pref_rise(m, t, u):
    """Levanta da cadeira: quadril sobe e avança sobre os pés plantados (sem deslizar)."""
    dh, _ = wobble(prefeito, t)
    hip0 = CHAIR + V(0, 0.80, -0.05) - dh
    hip1 = PREF_UP + V(0, L_HIP["mayor"], 0)
    hip = V(lerpv(hip0[0], hip1[0], sm(0, 1, u)), lerpv(hip0[1], hip1[1], sm(0.3, 1, u)), lerpv(hip0[2], hip1[2], sm(0, 0.45, u)))
    po = hip - V(0, L_HIP["mayor"], 0)
    feet = tuple((CHAIR + V(d * 0.2, 0, 0.55), 520 + i) for i, d in enumerate((-1, 1)))
    hands = [hip + V(-0.5, 0.12, 0.22), hip + V(0.5, 0.12 + 0.2 * u, 0.22)]
    cup_in_hand(m, hands[0], 0.0)
    pose(m, t, prefeito, po, 0.0, feet=feet, hands=hands, id="prefeito", expression="surprised", lean=0.35 * sin(pi * u))


def rival_falling(m, t):
    """Queda com gravidade pelo buraco; pousa sentado no montinho em "caiu" (quadril no topo, joelhos dobrados)."""
    top = MOUND + V(0, MOUND_H, 0)
    hip_land = top + V(0, 0.13, 0.0)
    hip_stand = RIV_T + V(0, L_HIP.get(rival.style, 1.36) - 0.09, 0)
    land_feet = [V(MOUND[0] + d * 0.24, TUN_Y, MOUND[2] + 1.0) for d in (-1, 1)]
    yv = 0.0
    if t < T_LAND:
        tau = t - T_FALL
        u = min(1.0, tau / (T_LAND - T_FALL))
        hip = V(hip_stand[0] + (hip_land[0] - hip_stand[0]) * u, hip_stand[1] - 0.5 * G * tau * tau * (hip_stand[1] - hip_land[1]) / (0.5 * G * (T_LAND - T_FALL) ** 2),
                hip_stand[2] + (hip_land[2] - hip_stand[2]) * u)
        feet = [(hip + V(d * 0.24, -L_HIP.get(rival.style, 1.36) + 0.35 * u, 0.6 * u), None) for d in (-1, 1)]
        yv = angmix(YRIV, 0.0, u)
        nod = -0.3
        exv = "surprised"
    else:
        hip = hip_land + V(0, -0.04 * np.exp(-(t - T_LAND) * 10) * abs(sin((t - T_LAND) * 25)), 0)
        feet = [(f, 340 + i) for i, f in enumerate(land_feet)]
        nod = -0.45 * sm(w(104), w(105), t)                 # olha para cima pela grade
        exv = "surprised" if t < w(112) else "sad"
    po = hip - V(0, L_HIP.get(rival.style, 1.36), 0)
    up = sm(T_FALL, T_FALL + 0.3, t) * (1 - sm(w(103), w(104), t))
    hp = hip + V(0.78, 0.9 + 0.65 * up, 0.25)
    hero(m, "taca", hp + V(0, 0.083 - 0.01, 0))
    hands = [hip + V(-0.66, 0.9 + 0.6 * up, 0.2), hp]
    pose(m, t, rival, po, yv, feet=feet, hands=hands, id="rival", expression=exv, lean=-0.12, nod=nod)


def digger(m, t, spec, o, sd):
    """Escavador: inclina a cada pá (lâmina encosta na parede de terra do fundo), assusta-se com a queda, inclina para
    o lado e larga a pá, que cai ao lado das pernas."""
    yaw = pi
    A = rot(yaw)
    hip = hip_of(spec, o)
    surprise = sm(T_LAND - 0.35, T_LAND, t)
    ph = (t * 0.75 + (0.3 if sd < 0 else 0.0)) % 1.0
    dig = sin(pi * ph) ** 2 * (1 - surprise)
    lean = 0.18 + 0.22 * dig
    bank = -0.22 * sd * surprise
    lat = A @ V(0.75 * sd, 0, 0)                                       # cabo pelo lado do corpo, nunca pelo tronco
    tipw = V(o[0], TUN_Y + 0.25 + 0.15 * (1 - dig), -4.92 + 0.25 * (1 - dig)) + lat    # ponta da lâmina na parede
    d = (hip + A @ V(0.75 * sd, 0.45, 0.3)) - tipw
    d /= np.linalg.norm(d)
    drop = sm(T_LAND, T_LAND + 0.45, t)
    if drop > 0:
        rest_tip = V(o[0] - 0.75 * sd, TUN_Y + 0.02, o[2] + 0.3)
        tipw = lerpv(tipw, rest_tip, drop)
        dz = lerpv(d, V(0, 0.03, 1.0) / np.linalg.norm(V(0, 0.03, 1.0)), drop * drop)
        d = dz / np.linalg.norm(dz)
    ex_ = np.cross(V(0, 1, 0), d)
    ex_ = ex_ / (np.linalg.norm(ex_) + 1e-9) if np.linalg.norm(ex_) > 1e-6 else V(1, 0, 0)
    hero(m, "pa", tipw, _pa_frame(d, ex_))
    if drop <= 0:
        hands = []
        for s_ in (1.38, 1.80):                                 # mãos no alto do cabo, lado virado para o corpo
            q = tipw + d * s_
            v = hip - q
            v = v - d * float(np.dot(v, d))
            hands.append(q + v / np.linalg.norm(v) * (0.04 + 0.083 - 0.012))
    else:
        hands = [None, hand_on_face(spec, o, yaw, 1)] if t > T_LAND + 0.8 else [None, None]
    exd = "determined" if surprise <= 0 else "surprised"
    pose(m, t, spec, o, yaw, feet=foot_pair(o, yaw, ids=(700 + 10 * sd, 701 + 10 * sd)), lean=lean, bank=bank,
         hands=hands, id=f"esc{sd}", expression=exd)


def _pa_frame(d, ex_):
    """Base da pá: cabo (+y local do modelo da engine = Blender z) ao longo de d; lâmina no plano de ex_."""
    yv = d
    xv = ex_ - yv * float(np.dot(ex_, yv))
    xv /= np.linalg.norm(xv)
    zv = np.cross(xv, yv)
    return np.column_stack([xv, yv, zv])


def animate_film(m, t):
    rip = film_props(m, t)
    film_cast(m, t)
    feet = np.zeros((16, 3), "f4")
    fp = [p for sl in m.soles[:8] for p in sl]
    if fp:
        feet[: len(fp)] = np.array(fp)
    m.uniforms.update(dict(feet=feet, nfeet=len(fp) // 2, jarC=np.array(JAR, "f4"),
                           buzz=float(sm(w(49) - 0.1, w(49) + 0.2, t) * (1 - sm(w(55), w(55) + 0.5, t))),
                           bowlC=np.array(TABLE + V(0, 1.33, 0), "f4"), rip=float(rip),
                           lamps=float(sm(w(111), w(111) + 0.6, t)), rainy=0.0))


# ------------------------------------------------------------------------------------------- câmera numérica
def frame(S, toward, h=3.0, scale=1.0, H=3.5, ndc_f=-0.08, ndc_h=0.88, d=None):
    """Enquadramento com a legenda livre: os pés de quem está em S (S[1] = altura do chão) ficam em ndc_f (acima da
    faixa da legenda) e a altura H acima do chão até ndc_h. toward = direção (x, z) de S para a câmera."""
    S = np.asarray(S, float)
    g = S[1]
    S = S * np.array([1, 0, 1])
    u = np.array([toward[0], 0.0, toward[1]], float)
    u /= np.linalg.norm(u)
    T = tan(atan(tan(radians(50.0) / 2) / scale))

    def solve(dd):
        ff = -atan(h / dd)
        th = ff - atan(ndc_f * T)
        nh = tan(atan((H - h) / dd) - th) / T
        return th, nh
    if d is None:
        d = 3.0
        while not (0.0 < solve(d)[1] <= ndc_h) and d < 60:   # nh < 0 = ângulo passou de 90°: ainda perto demais
            d += 0.1
    th, _ = solve(d)
    eye = S + u * d + np.array([0, g + h, 0])
    fwd = -u * cos(th) + np.array([0, sin(th), 0])
    aim = eye + fwd * d
    return dict(eye=tuple(round(float(x), 3) for x in eye), aim=tuple(round(float(x), 3) for x in aim))


F1 = frame(V(0.55, 0, -1.15), (-0.55, 1), 3.0, 1.10, H=4.6)
_P1 = V(0.876, 0, 0.482) * 1.6                 # deslize lateral de 1,6 m
cam = Cam(tuple(np.array(F1["eye"]) - _P1), tuple(np.array(F1["aim"]) - _P1), fov0=50.0)
C = cam
# B1 gancho: desliza 1,6 m para a direita, 1,00 -> 1,10, chega ao jarro em "vazio"
C.go("b1_desliza_dir", w(9), 3.5, "pico_suave", **F1, scale=1.10, beat="gancho", word=wn(9))
# B2 doze guardas: 2,0 m para a esquerda/para a janela, 1,10 -> 1,00, abre para a muralha em "12"
C.go("b2_janela", w(11), 3.0, "pico_suave", eye=(0.4, 3.5, 0.6), aim=(0.0, 2.2, -8.6), scale=1.00, beat="doze", word=wn(11))
# B3 zombador: 1,4 m para a direita, 1,00 -> 1,45, close do Rival em "ordens"
C.go("b3_close_rival", w(23), 4.1, "pico_suave", **frame(RIV0, (-0.35, 1), 3.0, 1.45, H=3.6), scale=1.45, beat="riso", word=wn(23))
# B4 escuta: 1,5 m para a esquerda, 1,45 -> 1,15, Freio longo, chega em "jarro"
C.go("b4_escuta", w(30), 3.3, "freio_longo", **frame(V(-0.75, 0, -0.7), (0.7, 1), 3.0, 1.28, H=3.0), scale=1.28, beat="escuta", word=wn(30))
# B5 poeira: 1,1 m para a direita, 1,15 -> 1,25, chega na boca do jarro em "pulou"
C.go("b5_poeira", w(34), 3.6, "pico_suave", **frame(V(-0.45, 0, -0.75), (0.2, 1), 3.2, 1.15, H=3.3), scale=1.15, beat="poeira", word=wn(34))
# B6 água: 1,2 m para a esquerda, 1,25 -> 1,15, chega na tigela em "tremeu"
C.go("b5b_rival_ri", w(40), 2.2, "pico", **frame(RIV1, (-0.5, 1), 3.0, 1.20, H=3.7), scale=1.20, beat="poeira", word=wn(40))
C.go("b6_agua", w(45), 3.0, "pico", **frame(V(-1.8, 0, 0.1), (-0.25, 1), 3.0, 1.15, H=3.3), scale=1.15, beat="agua", word=wn(45))
# B7 brinde: 1,3 m para a direita, 1,15 -> 1,27, chega no brinde em "brindou"
C.go("b7_brinde", w(52), 4.0, "pico_suave", **frame(V(1.9, 0, -2.4), (-0.3, 1), 3.1, 1.05, H=4.2), scale=1.05, beat="brinde", word=wn(52))
# B8 copo na parede: 1,8 m para a esquerda, 1,27 -> 1,15, chega no Prefeito em "copo"
C.go("b8a_levanta", w(59), 2.6, "pico_suave", **frame(V(-6.9, 0, -6.4), (0.3, 1), 3.4, 1.0, H=3.8, d=7.0), scale=1.0, beat="copo", word=wn(59))
C.go("b8_copo", w(64), 2.6, "pico", **frame(V(-7.2, 0, -7.0), (0.55, 1), 3.2, 1.12, H=3.8, d=7.4), scale=1.12, beat="copo", word=wn(64))
# B9 escavação: tremor sobe pelo pedestal (chega em "tremor"), desce em diagonal ao túnel (chega em "cavava")
C.go("b9_tremor", w(72), 2.4, "pico_suave", **frame(V(-0.85, 0, -0.7), (-0.2, 1), 3.4, 1.12, H=4.3), scale=1.12, beat="escavacao", word=wn(72))
C.go("b9_desce_tunel", w(76), 2.8, "pico_suave", eye=(2.5, -1.9, 9.6), aim=(2.5, -3.6, -3.4), scale=1.30, beat="escavacao", word=wn(76))
# sobe pelo lado aberto do corte, longe da borda do piso (z >= 9,6), e já olha o salão de cima
C.go("b9c_sobe", w(80), 1.8, "pico_suave", eye=(2.9, 2.2, 10.4), aim=(2.2, 0.4, -2.2), scale=1.12, beat="escavacao", word=wn(80))
# B10 laje: sobe em diagonal ao salão, 1,25 -> 1,15, Freio longo, a laje entra em "pedra"
C.go("b10_laje", w(85), 3.6, "pico", **frame(V(2.1, 0, -2.2), (0.35, 1), 3.2, 1.0, H=3.9), scale=1.0, beat="pedra", word=wn(85))
# B11 queda: corte em dollhouse, 1,15 -> 1,45 (push-in de impacto) em "caiu"
C.go("b11_corte", w(94), 2.0, "pico_suave", eye=(2.4, -1.0, 12.5), aim=(2.4, -3.6, -3.4), scale=1.15, beat="queda", word=wn(94))
C.go("b11_impacto", w(96), 1.0, "pico", **frame(MOUND + V(0, MOUND_H, 0), (0.0, 1), 3.6, 1.45, H=2.9, ndc_f=0.0, d=10.0), scale=1.45, beat="queda", word=wn(96))
# B12 grade: sob o buraco, push-in 1,45 no Rival preso enquanto a grade fecha ("fechou"); o sino só se ouve
C.go("b11b_escavadores", w(102), 2.0, "pico_suave", **frame(MOUND + V(0.0, MOUND_H, 0), (0.9, 1), 3.0, 1.55, H=3.0, ndc_f=0.0, d=11.0), scale=1.55, beat="queda", word=wn(102))
C.go("b12_grade", w(105) + 0.4, 3.6, "pico_suave", **frame(MOUND + V(0, MOUND_H, 0), (0.08, 1), 2.1, 1.40, H=2.9, ndc_f=0.0, d=9.0), scale=1.40, beat="sino", word=wn(105))
# B13 adega: viaja para a direita pelo corte do túnel, pull-out 1,45 -> 1,00, chega na adega em "adega"
C.go("b13_adega", w(117), 3.0, "pico", eye=(19.3, -1.8, 12.0), aim=(19.4, -4.6, -3.0), scale=1.0, beat="adega", word=wn(117))
BEATS = [("gancho", 0.0), ("doze", w(10) - 0.25), ("riso", w(16) - 0.25), ("escuta", w(25) - 0.25), ("poeira", w(31) - 0.25),
         ("agua", w(40) - 0.25), ("brinde", w(46) - 0.25), ("copo", w(55) - 0.25), ("escavacao", w(67) - 0.25),
         ("pedra", w(81) - 0.25), ("queda", w(89) - 0.25), ("sino", w(103) - 0.25), ("adega", w(112) - 0.25)]
C.chain(overlap=0.5)
C.handoff_drift(BEATS, END, ratios=(1.10, 1.09, 1.10, 1.08, 1.10, 1.09, 1.10, 1.08, 1.10, 1.09, 1.08, 1.09, 1.05))
C.drift("adega_deriva_fim", END + 0.8, 3.0, 1.04, eye=(0.6, 0.2, -0.8), beat="adega", word="(último quadro)")
C.resolve()
CAM_PLAN = cam.plan()
SHOTS = cam.shots(BEATS, END, light="golden", shadow=((6, -2, -2), 22))


def animate(m, t):
    if m.shot in dict(BEATS):
        return animate_film(m, t)
    return animate_test(m, t)


TESTE = bool(os.environ.get("JARRO_TESTE"))
scene = Scene(10.9 if TESTE else END, TEST_SHOTS if TESTE else SHOTS, world, animate,
              shader=(HERE / "look.glsl").read_text(), music=0, cast=CAST)
scene.glass = 208  # vidro translúcido (taça, copo): passada alfa da engine (tools/engine-patches)
CONTACT_IGNORE_K = {195, 210, 219, 220, 221, 222}
CONTACT_SUPPORT_K = {206}  # terra solta sobre o buraco: apoio animado dos pés do Rival (check_clipping)
