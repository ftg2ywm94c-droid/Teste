"""A torre de mil metros perdeu. História real (fatos em fatos.md). Calibração privada (NÃO POSTAR).

CENA DE TESTE (antes dos trechos; a voz espera créditos do ElevenLabs): maquetes-herói do Blender 5.2.6
(blender/models.py -> assets/*.npz), elenco fixo do E se? e quadros de contato (fita, alavanca, degrau, braços,
palmas, caminhada). Personagens: bonecos da engine (docs/personagens-e-se.md): Rafael = waiter, Rival = swept com
terno ameixa, Bruno = gunner (gorro de aviador, cachecol vermelho), Hóspede = guest, Hóspede 2 = fur.

Mapa (metros da engine, boneco ~3,3 m): torre pronta (30 m = 828 m) em TP, torre em obra (desenho 36,2 m = 1.000 m,
construída 18,1 m = ~500 m) em TO, com o pórtico de trilhos virado para a praça; parede baixa com o degrau em WALL.
"""

import json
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
from engine.characters.presets import CharacterSpec, fur, gunner, guest  # noqa: E402
from engine.core import V, rot  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from engine.scene import Scene  # noqa: E402

# sol dourado baixo à esquerda-atrás: sombras longas para a direita/frente (a da torre pronta cai na praça)
SUNS["golden"] = ((-0.86, 0.40, -0.32), 1.0, 0.0)

rafael = CharacterSpec("Rafael", "waiter", expression="smile")
rival = CharacterSpec("Rival", "swept", "#ffe0cc", "#8e2a7e", "#ffc23a", hair="#1e1830",
                      expression="smile", ratio=1.05, band=(1.01, 1.09))
bruno = gunner
hosp, hosp2 = guest, fur
CAST = (rafael, rival, bruno, hosp, hosp2)
L_HIP = {"waiter": 1.48, "gunner": 1.36}

ASSETS = HERE / "assets"
_HERO = {}

TP = V(-10.0, 0.0, -8.0)          # torre pronta
TO = V(11.0, 0.0, -8.0)           # torre em obra (girada pi: pórtico para a praça, +z)
R_TO = rot(pi)
WALL = V(2.5, 0.0, -3.5)          # parede baixa com o degrau, atrás do Rival e na linha da sombra da torre pronta
R_WALL = rot(pi)
BASE_H = 0.45
BUILT, BLOCK_H, DESIGN = 16.3, 1.8, 36.2
PORT_Y, PORT_X, PORT_TOP = -9.0, 3.6, 21.0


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


def B2E(x, y, z):
    """Ponto local do Blender (x, y frente, z cima) para vetor local da engine."""
    return V(x, z, y)


def at_to(x, y, z):
    return TO + R_TO @ B2E(x, y, z)


def at_wall(x, y, z):
    return WALL + R_WALL @ B2E(x, y, z)


def sky_dome(m):
    th, ph = np.meshgrid(np.linspace(0, 2 * pi, 49), np.linspace(-0.12, pi / 2, 17))
    R = 820.0
    P = np.stack([R * np.cos(ph) * np.cos(th), R * np.sin(ph), R * np.cos(ph) * np.sin(th)], 2)
    m.add(P, 195, n=-P / R)


def up(shape):
    return np.broadcast_to(V(0, 1, 0), shape + (3,)).copy()


def world(m):
    sky_dome(m)
    # praça de pedra (retângulo grande) e gramado dourado em volta
    X, Z = np.meshgrid(np.linspace(-34, 34, 35), np.linspace(-30, 34, 33))
    m.add(np.stack([X, np.zeros_like(X), Z], 2), 150, n=up(X.shape))
    for x0, x1, z0, z1 in ((-220, -34, -260, 220), (34, 220, -260, 220), (-34, 34, -260, -30), (-34, 34, 34, 220)):
        X, Z = np.meshgrid(np.linspace(x0, x1, 9), np.linspace(z0, z1, 9))
        m.add(np.stack([X, np.full_like(X, -0.02), Z], 2), 100, n=up(X.shape))
    # árvores pintadas em volta da praça (copa em bolotas, tronco), sem invadir o caminho da câmera
    rng = np.random.default_rng(1000)
    for i in range(26):
        ang = 2 * pi * i / 26 + rng.uniform(-0.08, 0.08)
        if sin(ang) > 0.55:   # corredor da câmera (lado +z da praça) livre de árvores
            continue
        rx, rz = 44 + rng.uniform(-3, 6), 40 + rng.uniform(-3, 6)
        p = V(rx * cos(ang), 0, -2 + rz * sin(ang))
        h = rng.uniform(5.5, 8.5)
        m.rod(p, p + V(0, h * 0.55, 0), 0.32, 117)
        for j in range(4):
            q = p + V(rng.uniform(-1.4, 1.4), h * (0.62 + 0.12 * j), rng.uniform(-1.4, 1.4))
            m.ball(q, rng.uniform(1.6, 2.4), 116)
    # fundo 2D distante: silhueta de cidade e morros (desfocados pela lente), nos dois lados do mapa
    xs = np.linspace(-260, 260, 70)
    hts = 26 + 22 * np.abs(np.sin(xs * 0.031)) + 18 * (np.sin(xs * 0.37) > 0.55)
    for zb, s in ((-300.0, 1), (300.0, -1)):
        for a, b, hh in zip(xs[:-1], xs[1:], hts):
            P = np.array([[[a, -1, zb], [b, -1, zb]], [[a, hh, zb], [b, hh, zb]]], float)
            m.add(P, 118, n=np.broadcast_to(V(0, 0, s), P.shape).copy())
    # maquetes (Blender 5.2.6)
    hero(m, "torre_pronta", TP)
    hero(m, "torre_obra", TO, R_TO)
    hero(m, "portico", TO, R_TO)
    hero(m, "praca_props", WALL, R_WALL)


# ------------------------------------------------------------------------------------------- props animados
def block_pos(u):
    """Bloco no pórtico: u 0..1 sobe do chão (0..0,7), desliza sobre o topo (0,7..0,88) e assenta (0,88..1)."""
    lift_top = BUILT + 0.45
    if u < 0.7:
        s = u / 0.7
        s = s * s * (3 - 2 * s)
        return at_to(0, PORT_Y, lift_top * s)
    if u < 0.88:
        s = (u - 0.7) / 0.18
        s = s * s * (3 - 2 * s)
        return at_to(0, PORT_Y * (1 - s), lift_top)
    s = (u - 0.88) / 0.12
    s = s * s * (3 - 2 * s)
    return at_to(0, 0, lift_top - 0.45 * s)  # assenta exatamente no topo (z 16,3)


def draw_block(m, u):
    """Bloco com z 0 na face de apoio; o carro do pórtico desce os cabos até ele enquanto viaja."""
    p = block_pos(min(u, 1.0))
    hero(m, "bloco", p, R_TO)
    if u < 1.0:
        top = V(p[0], PORT_TOP - 0.35, p[2])
        m.box(top + V(0, 0.15, 0), (2.9, 0.3, 0.6), 109)
        for d in (-1, 1):
            off = R_TO @ V(d * 1.2, 0, 0)
            m.rod(top + off, p + V(0, BLOCK_H + 0.02, 0) + off, 0.03, 109)


LEVER_PIVOT = at_to(PORT_X + 1.1, PORT_Y - 0.2, 1.065)


def lever(m, ang):
    """Alavanca girando em torno do eixo x local da caixa; ang 0 = em pé, + = puxada para a praça."""
    Rx = np.array([[1, 0, 0], [0, cos(ang), -sin(ang)], [0, sin(ang), cos(ang)]])
    Rm = R_TO @ Rx
    hero(m, "alavanca", LEVER_PIVOT, Rm)
    return LEVER_PIVOT + Rm @ V(0, 0.95, 0)


def dashed(m, pts, k=178, r=0.1, dash=0.9, gap=0.6):
    """Linha tracejada luminosa ao longo de uma polilinha."""
    for a, b in zip(pts[:-1], pts[1:]):
        d = b - a
        Ls = np.linalg.norm(d)
        s = 0.0
        while s < Ls:
            e = min(Ls, s + dash)
            m.rod(a + d * (s / Ls), a + d * (e / Ls), r, k, 0, 6)
            s = e + gap


def outline_design(m, grow=1.0):
    """Contorno tracejado do desenho de 1.000 m acima da torre em obra (pétala da frente e silhueta lateral)."""
    top = BUILT + BLOCK_H + (DESIGN - BUILT - BLOCK_H) * grow
    zs = np.linspace(BUILT + BLOCK_H, top, 12)

    def Lp(z):
        u = (z - BASE_H) / (DESIGN - BASE_H)
        return 5.2 * (1 - u) ** 1.15 + 0.5 * u

    for side in (-1, 1):
        pts = [at_to(side * (Lp(z) * 0.87 + 0.25), 0.0, z) for z in zs]
        dashed(m, pts)
    if grow > 0.98:
        dashed(m, [at_to(-0.6, 0, DESIGN), at_to(0.6, 0, DESIGN)])


def tape(m, case_c, end, A=np.eye(3)):
    """Fita métrica: da boca da caixa desce ao chão e corre rente ao piso até encostar na lateral da base."""
    mouth = case_c + A @ V(0.2, -0.1, 0.0)   # boca da caixa (lado +x local)
    hero(m, "fita_caixa", case_c, A)
    ground = V(mouth[0] + 0.25, 0.012, mouth[2] + 0.1)
    pts = [mouth]
    for s in np.linspace(0, 1, 8)[1:]:  # arco de queda (catenária curta)
        pts.append(mouth * (1 - s) + ground * s + V(0, -0.15 * sin(pi * s), 0))
    pts.append(V(end[0], 0.012, end[2]))
    for a, b in zip(pts[:-1], pts[1:]):
        m.rod(a, b, 0.018, 180, 0, 6)
    return mouth


# ------------------------------------------------------------------------------------------- personagens
def foot_pair(o, yaw, w=0.17, fwd=0.0, ids=(0, 0)):
    A = rot(yaw)
    return tuple((o + A @ V(d * w, 0, fwd), ids[i]) for i, d in enumerate((-1, 1)))


def stand(m, t, spec, o, yaw, id, **k):
    k.setdefault("feet", foot_pair(o, yaw))
    return pose(m, t, spec, o, yaw, id=id, **k)


def crossed_arms(o, yaw, spec):
    A = rot(yaw)
    hip = o + V(0, L_HIP.get(spec.style, 1.36), 0)
    return [hip + A @ V(0.2, 0.74, 0.49), hip + A @ V(-0.2, 0.8, 0.5)]


def clap_hands(o, yaw, t, spec):
    A = rot(yaw)
    hip = o + V(0, L_HIP.get(spec.style, 1.36), 0)
    gap = 0.075 + 0.16 * abs(sin(t * 7.0))  # palmas: as bolinhas se tocam (0,075 = 2x raio da mão ~ encosta)
    return [hip + A @ V(-gap, 0.85, 0.56), hip + A @ V(gap, 0.85, 0.56)]


def lineup(m, t):
    """Elenco inteiro em pé na praça, entre as duas maquetes (conferência de figurino e proporções)."""
    c = V(0.0, 0.0, 4.0)
    for i, (spec, ex) in enumerate(((hosp, "surprised"), (bruno, "neutral"), (rafael, "smile"), (rival, "squint"), (hosp2, "surprised"))):
        o = c + V(-3.4 + 1.7 * i, 0, 0.3 * abs(i - 2))
        kw = {}
        if spec is rafael:
            kw["hands"] = crossed_arms(o, 0.0, spec)
        stand(m, t, spec, o, 0.0, f"elenco{i}", expression=ex, **kw)


def walker(m, t):
    """Rival andando: pé de apoio plantado (steps da engine), passada casada com a velocidade."""
    o0, yaw, stride, cad = V(-3.4, 0, 8.0), 0.5 * pi, 0.8, 2.0
    A = rot(yaw)
    phase = (t - 4.0) * cad
    feet = steps(phase, lambda j, d: o0 + A @ V(0.17 * d, 0, (j + 0.5) * stride))
    o = o0 + A @ V(0, 0, phase * stride)
    pose(m, t, rival, o, yaw, feet=feet, bob=0.06 * sin(phase * pi) ** 2, lean=0.08, bank=0.05 * cos(phase * pi),
         id="rival_anda", expression="smile")


def lever_test(m, t):
    ang = 0.55 * (0.5 - 0.5 * cos(min(1.0, max(0.0, t - 6.1) / 0.6) * pi))
    knob = lever(m, -ang)
    yb = pi / 2 - 0.25   # Bruno do lado de fora da caixa (o trilho fica do outro lado), virado para ela
    o = LEVER_PIVOT + V(-1.45, 0, 0.35)
    o[1] = 0.0
    to_bruno = (o + V(0, 1.6, 0)) - knob
    to_bruno /= np.linalg.norm(to_bruno)
    hand = knob + to_bruno * (0.13 + 0.083 - 0.02)
    stand(m, t, bruno, o, yb, "bruno_alav", expression="determined", hands=[None, hand])


def tape_test(m, t):
    dirb = V(6.2, 0, 3.6) / np.linalg.norm(V(6.2, 0, 3.6))
    base_edge = TP + dirb * 6.22  # encosta na lateral da base (raio 6,2)
    o = TP + V(9.6, 0, 6.6)
    yb = -2.2
    A = rot(yb)
    hip = o + V(0, 1.36, 0)
    case_c = hip + A @ V(-0.42, 0.18, 0.55)
    tape(m, case_c, base_edge, A)
    hand0 = case_c + A @ V(-(0.16 + 0.083 - 0.012), 0, 0)  # mão encostada no aro da caixa (lado oposto à boca)
    stand(m, t, bruno, o, yb, "bruno_fita", expression="determined", hands=[hand0, hip + A @ V(0.45, 0.25, 0.5)])


def step_test(m, t):
    """Rival com um pé inteiro no degrau de madeira, o outro no chão, mão no corrimão."""
    step_top = at_wall(0.6, -0.275, 0.45)
    yaw = pi  # de frente para a parede
    o = at_wall(0.45, -1.15, 0.0)
    o[1] = 0.0
    A = rot(yaw)
    heel_step = step_top + A @ V(0, 0, -0.08)
    heel_floor = o + A @ V(-0.17, 0, -0.25)
    rail = at_wall(-0.25, -0.62, 1.68)
    hand = rail + V(0, 0.045 + 0.083 - 0.02, 0)
    pose(m, t, rival, o + V(0, 0.12, 0), yaw, feet=((heel_floor, 0), (heel_step, 1)), hands=[None, hand],
         lean=0.12, id="rival_degrau", expression="squint")


def arms_test(m, t):
    o1, o2 = V(-4.0, 0, 10.0), V(-1.2, 0, 10.4)
    stand(m, t, rafael, o1, 0.3, "rafa_bracos", expression="smile", hands=crossed_arms(o1, 0.3, rafael))
    stand(m, t, rival, o2, -0.3, "rival_palmas", expression="smile", hands=clap_hands(o2, -0.3, t, rival))


def animate(m, t):
    s = m.shot
    if s in dict(BEATS):
        return animate_film(m, t)
    if s in ("maquetes", "topo_obra"):
        draw_block(m, 0.55 if s == "topo_obra" else 1.0)
        if s == "topo_obra":
            outline_design(m, 1.0)
            # linha marcadora: do topo construído até a fachada da torre pronta
            dashed(m, [at_to(0, 0, BUILT + BLOCK_H), TP + V(0, BUILT + BLOCK_H, 0)], 179, 0.07, 1.2, 0.4)
    else:
        draw_block(m, 1.0)
    if s in ("maquetes", "elenco"):
        lineup(m, t)
    if s == "andando":
        walker(m, t)
    if s == "alavanca":
        lever_test(m, t)
    else:
        lever(m, 0.0)
    if s == "fita":
        tape_test(m, t)
    if s == "degrau":
        step_test(m, t)
    if s == "bracos":
        arms_test(m, t)
    feet = np.zeros((16, 3), "f4")
    fp = [p for sl in m.soles[:8] for p in sl]
    if fp:
        feet[: len(fp)] = np.array(fp)
    lit = 9.5 if s == "topo_obra" else 0.0
    m.uniforms.update(dict(crack=0.0, stationOn=0.0, rainy=0.0, pool=np.array([0, 0, 0, 0.0], "f4"),
                           feet=feet, nfeet=len(fp) // 2, obraLit=float(lit), shadeC=np.array([0, 0, 0.0], "f4")))


def animate_film(m, t):
    u = min(1.0, max(0.0, (t - w(66)) / (w(77) - w(66))))   # bloco sobe de "obra" até "ganhou"
    draw_block(m, u)
    lever(m, -0.5 if w(66) <= t < w(77) else 0.0)
    if w(40) <= t < w(122):
        outline_design(m, min(1.0, max(0.0, (t - w(41)) / (w(55) - w(41)))))
    film_cast(m, t)
    feet = np.zeros((16, 3), "f4")
    fp = [p for sl in m.soles[:8] for p in sl]
    if fp:
        feet[: len(fp)] = np.array(fp)
    lit = BUILT + BLOCK_H if t >= w(80) else 0.0
    m.uniforms.update(dict(crack=0.0, stationOn=0.0, rainy=0.0, pool=np.array([0, 0, 0, 0.0], "f4"),
                           feet=feet, nfeet=len(fp) // 2, obraLit=float(lit), shadeC=np.array([0, 0, 0.0], "f4")))


def T(x):
    return tuple(float(v) for v in x)


def shot(name, t0, eye, aim, fov, shadow, drift=(0, 0, 0)):
    e2 = V(*eye) + V(*drift)
    return Shot(name, t0, [(t0, T(eye), T(aim), fov), (t0 + 1.0, T(e2), T(aim), fov)], light="golden",
                shadow=shadow, sd=0.3)


TEST_SHOTS = [
    shot("maquetes", 0.0, V(0.5, 10.0, 62.0), V(0.5, 13.0, -6.0), 50, ((0, 0, -2), 36), (0.3, 0, 0)),
    shot("torre_pronta", 1.0, TP + V(9.0, 8.5, 20.0), TP + V(0, 16.0, 0), 50, (T(TP), 20)),
    shot("topo_obra", 2.0, TO + V(9.0, 12.0, 34.0), TO + V(-1.0, 21.0, 0), 54, (T(TO), 26)),
    shot("elenco", 3.0, V(0.0, 3.4, 20.5), V(0.0, 1.8, 4.0), 50, ((0, 0, 4), 10)),
    shot("andando", 4.0, V(-1.0, 3.2, 18.5), V(-1.0, 1.5, 8.0), 44, ((-1, 0, 8), 9), (0.8, 0, 0)),
    shot("alavanca", 5.6, T(LEVER_PIVOT + V(-0.7, 2.8, 7.8)), T(LEVER_PIVOT + V(-0.7, 1.0, 0)), 40, (T(LEVER_PIVOT), 8)),
    shot("fita", 6.9, T(TP + V(6.5, 3.4, 15.5)), T(TP + V(9.6, 1.2, 5.6)), 46, (T(TP + V(8, 0, 5)), 10)),
    shot("degrau", 7.9, T(WALL + V(4.5, 3.4, 9.0)), T(WALL + V(0.3, 1.5, 0.6)), 40, (T(WALL), 8)),
    shot("bracos", 8.9, V(-2.6, 3.2, 20.5), V(-2.6, 1.8, 10.2), 40, ((-2.6, 0, 10), 8)),
]

# ============================================================================== FILME: câmera numérica (regra 23/12/2026)
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from numcam import Cam  # noqa: E402

_wf = HERE / "words.json"
WORDS = json.loads(_wf.read_text())
if len(WORDS) < 20:  # voz ainda não gerada: tempos ESTIMADOS (59 s, ritmo medido do Luciano); a voz real substitui
    WORDS = json.loads((HERE / "words-estimativa.json").read_text())
END = WORDS[-1]["e"] + 1.2


def w(i):
    """Hora de início da palavra i do script (índice fixo: o movimento chega nela)."""
    return WORDS[i]["s"]


def wn(i):
    return WORDS[i]["w"].strip(".,!:“”")


# lugares no mapa (os bonecos entram aqui nos trechos)
RAF = V(-4.0, 0, 4.0)
RIV = V(5.2, 0, 3.6)
BRU_FITA = V(-3.4, 0, -1.2)
BRU_ALAV = LEVER_PIVOT * V(1, 0, 1) + V(-1.45, 0, 0.35)
H1, H2 = V(-1.2, 0, 7.0), V(1.2, 0, 7.4)
RIV_DEGRAU = WALL + V(-0.3, 0, 1.2)
STEP = WALL + R_WALL @ V(0.6, 0.45, -0.275)

cam = Cam((5.0, 3.0, 23.0), (2.0, 2.6, 3.0), fov0=50.0)
C = cam
# B1 gancho (0–w8): desliza para a esquerda e para entre Rafael e a torre pronta; Rival ao fundo junto à obra
C.go("b1_desliza_esq", w(6), 2.6, "pico", eye=(-0.5, 3.1, 22.0), aim=(0.2, 2.5, 3.0), beat="gancho", word=wn(6))
# B2 recorde: recua (Pico suave, chega no 828) e grua subindo pela torre pronta até a ponta (Pico, chega em "andares")
C.go("b2_recua", w(14), 2.0, "pico_suave", eye=(1.5, 3.4, 27.0), aim=(-7.5, 3.5, -4.0), scale=1.0, beat="recorde", word=wn(14))
C.go("b2_grua_sobe", w(18), 3.6, "pico_suave", eye=(-0.5, 6.5, 31.0), aim=(-10.0, 25.0, -8.0), beat="recorde", word=wn(18))
# B3 risada: arco à direita até o close do Rival na frase (Pico), aperta na fala, volta e desliza até Rafael
C.go("b3_close_rival", w(25), 2.0, "pico", eye=(3.4, 3.0, 10.0), aim=(5.2, 2.7, 3.6), scale=1.30, beat="risada", word=wn(25))
C.go("b3_desliza_rafael", w(31) + 0.35, 1.9, "pico", eye=(-2.4, 3.0, 12.5), aim=(-4.0, 2.4, 4.0), scale=1.0, beat="risada", word=wn(31))
# B4 desenho: viaja para a direita e sobe com o contorno tracejado até o topo de 1.000 m; desce até o queixo do Rival
C.go("b4_viaja_dir", w(48), 3.4, "pico_suave", eye=(6.0, 9.0, 30.0), aim=(11.0, 20.0, -8.0), scale=1.0, beat="desenho", word=wn(48))
C.go("b4_sobe_contorno", w(55), 2.3, "pico_suave", eye=(8.0, 14.0, 33.0), aim=(11.0, 33.0, -8.0), beat="desenho", word=wn(55))
C.go("b4_desce_rival", w(61), 2.4, "pico", eye=(3.0, 3.2, 12.0), aim=(4.9, 2.9, 3.6), scale=1.0, beat="desenho", word=wn(61))
# B5 obra retomada: arco baixo para a esquerda em volta da base da obra, seguindo o bloco que sobe; chega nas palmas
C.go("b5_arco_esq", w(69), 2.6, "pico_suave", eye=(0.6, 2.8, 13.5), aim=(8.0, 6.0, 1.0), beat="obra", word=wn(69))
C.go("b5_segue_bloco", w(73), 2.0, "freio_longo", eye=(3.4, 2.5, 12.2), aim=(6.6, 9.5, 1.5), scale=1.10, beat="obra", word=wn(73))
# B6 andares: grua sobe pelas faixas que acendem (chega em "cem") e desce pela direita até o Rival apontando
C.go("b6_grua_andares", w(82), 1.9, "pico_suave", eye=(4.5, 9.0, 16.0), aim=(11.0, 16.0, -6.0), scale=1.0, beat="andares", word=wn(82))
C.go("b6_desce_rival", w(89), 2.4, "pico", eye=(7.6, 3.0, 11.0), aim=(5.0, 3.0, 3.6), beat="andares", word=wn(89))
# B7 escada: desliza para a esquerda até a parede do degrau (chega em "escada"), empurra na prancheta, desce ao degrau
C.go("b7_desliza_parede", w(98), 3.5, "pico_suave", eye=(0.2, 3.3, 10.5), aim=(2.0, 1.7, -2.4), scale=1.0, beat="escada", word=wn(98))
C.go("b7_empurra_prancheta", w(109), 2.4, "pico_suave", eye=(-0.1, 3.5, 5.2), aim=(0.0, 2.1, -1.3), scale=1.12, beat="escada", word=wn(109))
C.go("b7_degrau", w(115), 1.9, "pico_suave", eye=(3.4, 2.9, 4.6), aim=(STEP[0], 0.9, STEP[2] + 0.2), scale=1.0, beat="escada", word=wn(115))
# B8 virada: close do Rival procurando, grua até o topo interrompido, PUSH-IN de impacto 1,45 em "nenhum", revela a pronta
C.go("b8_close_rival", w(128), 1.9, "pico", eye=(0.2, 3.2, 3.6), aim=(RIV_DEGRAU[0], 3.0, RIV_DEGRAU[2]), scale=1.25, beat="virada", word=wn(128))
C.go("b8_grua_topo", w(133), 2.1, "pico_suave", eye=(-1.0, 6.5, 10.0), aim=(11.0, 18.3, -8.0), scale=1.0, beat="virada", word=wn(133))
C.go("b8_push_impacto", w(134) + 0.25, 0.95, "pico_suave", scale=1.45, beat="virada", word=wn(134), parallel=True)
C.go("b8_sombra_rival", w(137), 1.8, "pico", eye=(5.8, 3.2, 5.2), aim=(-1.0, 4.6, -4.6), scale=1.0, beat="virada", word=wn(137))
C.go("b8_revela_pronta", w(140), 2.4, "pico_suave", eye=(4.0, 3.6, 7.0), aim=(-10.0, 24.0, -8.0), beat="virada", word=wn(140))
# B9 revelação: PULL-OUT de 1,45 para 1,00, recua e sobe para o plano largo com os dois topos (chega no "500")
C.go("b9_pullout", w(150), 3.0, "pico", eye=(0.5, 10.0, 52.0), aim=(0.5, 14.0, -8.0), scale=1.0, beat="revelacao", word=wn(150))
BEATS = [("gancho", 0.0), ("recorde", w(8) - 0.25), ("risada", w(20) - 0.25), ("desenho", w(40) - 0.25), ("obra", w(62) - 0.25),
         ("andares", w(78) - 0.25), ("escada", w(94) - 0.25), ("virada", w(122) - 0.25), ("revelacao", w(141) - 0.25)]
# regra 3/4: chegada na palavra, começo adiantado 1,3 s antes do fim do anterior; regra 2: deriva nas emendas
C.chain(overlap=0.6)
C.handoff_drift(BEATS, END, ratios=(1.10, 1.09, 1.10, 1.08, 1.10, 1.09, 1.10, 1.08, 1.05))
C.drift("revelacao_deriva_fim", END + 0.8, 3.6, 1.04, eye=(0.0, 0.3, -1.2), beat="revelacao", word="(último quadro)")
C.resolve()
CAM_PLAN = cam.plan()
SHOTS = cam.shots(BEATS, END, light="golden", shadow=((0, 0, -2), 34))


def film_cast(m, t):
    """Bonecos parados nos lugares planejados (só para conferir enquadramento; a atuação entra nos trechos)."""
    stand(m, t, rafael, RAF, 0.15, "rafa", expression="smile")
    stand(m, t, hosp, H1, 0.0, "hosp", expression="surprised")
    stand(m, t, hosp2, H2, -0.1, "hosp2", expression="surprised")
    j = int(t >= w(96))   # cada lugar provisório tem a sua marca de apoio (nos trechos eles andam de verdade)
    rv, ry = (RIV_DEGRAU, pi - 0.3) if j else (RIV, -0.4)
    stand(m, t, rival, rv, ry, "rival", expression="squint", feet=foot_pair(rv, ry, ids=(10 * j, 10 * j + 1)))
    jb = 1 if w(62) <= t < w(94) else (2 if t >= w(94) else 0)
    bp = (BRU_FITA, BRU_ALAV, WALL + V(-2.3, 0, 1.9))[jb]
    stand(m, t, bruno, bp, 0.6, "bruno", expression="neutral", feet=foot_pair(bp, 0.6, ids=(10 * jb, 10 * jb + 1)))

TESTE = bool(os.environ.get("TORRE_TESTE"))
if TESTE:
    scene = Scene(9.9, TEST_SHOTS, world, animate, shader=(HERE / "look.glsl").read_text(), music=0, cast=CAST)
else:
    scene = Scene(END, SHOTS, world, animate, shader=(HERE / "look.glsl").read_text(), music=0, cast=CAST)

# luz projetada (contorno tracejado e linha marcadora) não tem corpo; céu e fundo 2D distante também não
CONTACT_IGNORE_K = {178, 179, 195, 118}
