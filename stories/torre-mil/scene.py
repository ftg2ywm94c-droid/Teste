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
from math import atan, atan2, cos, pi, radians, sin, tan
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from engine.animation import steps  # noqa: E402
from engine.camera import Shot  # noqa: E402
from engine.characters import pose  # noqa: E402
from engine.characters.presets import CharacterSpec, fur, gunner, guest  # noqa: E402
from engine.core import V, rot, tilt  # noqa: E402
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
    if w(40) <= t < w(122):
        outline_design(m, min(1.0, max(0.0, (t - w(41)) / (w(55) - w(41)))))
    if t >= w(141):   # linha marcadora: do topo construído da obra até a fachada da torre pronta (cresce até "mil")
        g = min(1.0, (t - w(141)) / (w(145) - w(141)))
        a0, a1 = at_to(0, 0, BUILT + BLOCK_H), TP + V(0, BUILT + BLOCK_H, 0)
        dashed(m, [a0, a0 + (a1 - a0) * max(0.02, g)], 179, 0.07, 1.2, 0.4)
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
H1, H2 = V(-1.2, 0, 7.0), V(-2.6, 0, 3.0)   # Hóspede 2 longe do caminho da câmera (> 2,8 m) e fora da frente do Rafael
RIV_DEGRAU = WALL + V(-0.3, 0, 1.2)
STEP = WALL + R_WALL @ V(0.6, 0.45, -0.275)
BRU_PAREDE = V(0.3, 0, -2.75)                      # Bruno de frente para a capa da parede (prancheta)
STEP_O = at_wall(0.45, -1.15, 0.0) * V(1, 0, 1)    # Rival ao pé do degrau

cam = Cam((5.0, 3.0, 23.0), (2.0, 2.6, 3.0), fov0=50.0)
C = cam


def frame(S, toward, h=3.0, scale=1.0, H=3.5, ndc_f=-0.02, ndc_h=0.86, d=None, look_up=None):
    """Enquadramento com a legenda livre: os pés de quem está em S ficam em ndc_f (acima da faixa da legenda, que começa
    em -0,16) e a cabeça (altura H) até ndc_h. toward = direção no chão de S para a câmera; d = distância fixa (senão,
    a menor que cabe). look_up: inclina mais para cima (rad) mantendo os pés no lugar? não; só usado sem d."""
    S = np.asarray(S, float) * np.array([1, 0, 1])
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
        while solve(d)[1] > ndc_h and d < 60:
            d += 0.1
    th, _ = solve(d)
    eye = S + u * d + np.array([0, h, 0])
    fwd = -u * cos(th) + np.array([0, sin(th), 0])
    aim = eye + fwd * d
    return tuple(round(float(x), 3) for x in eye), tuple(round(float(x), 3) for x in aim)

# B1 gancho (0–w8): desliza para a esquerda e para entre Rafael e a torre pronta; Rival ao fundo junto à obra
C.go("b1_desliza_esq", w(6), 2.6, "pico", eye=(-0.5, 3.1, 22.0), aim=(0.2, 2.5, 3.0), beat="gancho", word=wn(6))
# B2 recorde: recua (Pico suave, chega no 828) e grua subindo pela torre pronta até a ponta (Pico, chega em "andares")
C.go("b2_recua", w(14), 2.0, "pico_suave", eye=(1.5, 3.4, 27.0), aim=(-7.5, 3.5, -4.0), scale=1.0, beat="recorde", word=wn(14))
C.go("b2_grua_sobe", w(18), 3.6, "pico_suave", eye=(-0.5, 6.5, 31.0), aim=(-10.0, 25.0, -8.0), beat="recorde", word=wn(18))
# B3 risada: arco à direita até o close do Rival na frase (Pico), aperta na fala, volta e desliza até Rafael
C.go("b3_close_rival", w(25), 2.0, "pico", **dict(zip(("eye", "aim"), frame(RIV, (-1.8, 6.4), 3.0, 1.22))), scale=1.22, beat="risada", word=wn(25))
C.go("b3_desliza_rafael", w(31) + 0.35, 1.9, "pico", **dict(zip(("eye", "aim"), frame(RAF, (1.6, 8.5), 3.0, 1.0))), scale=1.0, beat="risada", word=wn(31))
# B4 desenho: viaja para a direita e sobe com o contorno tracejado até o topo de 1.000 m; desce até o queixo do Rival
C.go("b3_rafael_bracos", w(37), 1.6, "pico_suave", **dict(zip(("eye", "aim"), frame(RAF + V(0.6, 0, -0.4), (1.1, 6.6), 3.1, 1.10))), scale=1.10, beat="risada", word=wn(37))
C.go("b4_viaja_dir", w(48), 3.4, "pico_suave", eye=(6.0, 9.0, 30.0), aim=(11.0, 20.0, -8.0), scale=1.0, beat="desenho", word=wn(48))
C.go("b4_sobe_contorno", w(55), 2.3, "pico_suave", eye=(8.0, 14.0, 33.0), aim=(11.0, 33.0, -8.0), beat="desenho", word=wn(55))
C.go("b4_desce_rival", w(61), 2.4, "pico", **dict(zip(("eye", "aim"), frame(RIV, (-2.2, 8.4), 3.2, 1.0))), scale=1.0, beat="desenho", word=wn(61))
# B5 obra retomada: arco baixo para a esquerda em volta da base da obra, seguindo o bloco que sobe; chega nas palmas
C.go("b5_arco_esq", w(69), 2.6, "pico_suave", eye=(0.6, 2.8, 13.5), aim=(8.0, 6.0, 1.0), beat="obra", word=wn(69))
C.go("b5_segue_bloco", w(73), 2.0, "freio_longo", eye=(3.4, 2.5, 12.2), aim=(6.6, 9.5, 1.5), scale=1.10, beat="obra", word=wn(73))
# B6 andares: grua sobe pelas faixas que acendem (chega em "cem") e desce pela direita até o Rival apontando
C.go("b6_grua_andares", w(82), 1.9, "pico_suave", eye=(4.5, 9.0, 16.0), aim=(11.0, 16.0, -6.0), scale=1.0, beat="andares", word=wn(82))
C.go("b6_desce_rival", w(89), 2.4, "pico", **dict(zip(("eye", "aim"), frame(V(5.56, 0, 2.89), (2.6, 7.4), 3.0, 1.0, H=4.6))), beat="andares", word=wn(89))
# B7 escada: desliza para a esquerda até a parede do degrau (chega em "escada"), empurra na prancheta, desce ao degrau
C.go("b7_desliza_parede", w(98), 3.5, "pico_suave", **dict(zip(("eye", "aim"), frame(V(1.2, 0, -2.4), (-0.6, 12.9), 3.4, 1.0, H=3.6))), scale=1.0, beat="escada", word=wn(98))
C.go("b7_empurra_prancheta", w(109), 2.4, "pico_suave", **dict(zip(("eye", "aim"), frame(BRU_PAREDE, (-0.4, 7.95), 3.2, 1.12))), scale=1.12, beat="escada", word=wn(109))
C.go("b7_degrau", w(115), 1.9, "pico_suave", **dict(zip(("eye", "aim"), frame(STEP_O, (1.35, 6.95), 2.9, 1.0))), scale=1.0, beat="escada", word=wn(115))
# B8 virada: close do Rival procurando, grua até o topo interrompido, PUSH-IN de impacto 1,45 em "nenhum", revela a pronta
C.go("b8_close_rival", w(128), 1.9, "pico", **dict(zip(("eye", "aim"), frame(STEP_O, (0.0, 6.0), 3.2, 1.18, H=3.7))), scale=1.18, beat="virada", word=wn(128))
C.go("b8_grua_topo", w(133), 2.1, "pico_suave", eye=(-1.0, 6.5, 10.0), aim=(11.0, 18.3, -8.0), scale=1.0, beat="virada", word=wn(133))
C.go("b8_push_impacto", w(134) + 0.25, 0.95, "pico_suave", scale=1.45, beat="virada", word=wn(134), parallel=True)
C.go("b8_sombra_rival", w(137), 1.8, "pico", **dict(zip(("eye", "aim"), frame(STEP_O + V(0, 0, 1.5), (3.75, 6.05), 3.0, 1.0, ndc_f=0.0, d=7.5))), scale=1.0, beat="virada", word=wn(137))
C.go("b8_revela_pronta", w(140), 2.4, "pico_suave", **dict(zip(("eye", "aim"), frame(STEP_O + V(0, 0, 1.5), (7.0, 4.0), 2.3, 1.0, ndc_f=0.04, d=10.5))), beat="virada", word=wn(140))
# B9 revelação: PULL-OUT de 1,45 para 1,00, recua e sobe para o plano largo com os dois topos (chega no "500")
C.go("b9_pullout", w(150), 3.0, "pico", **dict(zip(("eye", "aim"), frame(V(0.5, 0, 5.0), (0.0, 1.0), 6.5, 1.0, ndc_f=0.0, d=64.0))), scale=1.0, beat="revelacao", word=wn(150))
BEATS = [("gancho", 0.0), ("recorde", w(8) - 0.25), ("risada", w(20) - 0.25), ("desenho", w(40) - 0.25), ("obra", w(62) - 0.25),
         ("andares", w(78) - 0.25), ("escada", w(94) - 0.25), ("virada", w(122) - 0.25), ("revelacao", w(141) - 0.25)]
# regra 3/4: chegada na palavra, começo adiantado 1,3 s antes do fim do anterior; regra 2: deriva nas emendas
C.chain(overlap=0.6)
C.handoff_drift(BEATS, END, ratios=(1.10, 1.09, 1.10, 1.08, 1.10, 1.09, 1.10, 1.08, 1.05))
C.drift("revelacao_deriva_fim", END + 0.8, 3.6, 1.04, eye=(0.0, 0.3, -1.2), beat="revelacao", word="(último quadro)")
C.resolve()
CAM_PLAN = cam.plan()
SHOTS = cam.shots(BEATS, END, light="golden", shadow=((0, 0, -2), 34))


# ------------------------------------------------------------------------------------------- atuação do filme
def sm(a, b, x):
    """Rampa suave 0→1 entre a e b (smoothstep)."""
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerpv(a, b, u):
    return a + (b - a) * u


def face(a, b):
    """Yaw que olha de a para b (frente local = +z: (sin yaw, 0, cos yaw))."""
    d = b - a
    return atan2(d[0], d[2])


def angmix(a, b, u):
    d = (b - a + pi) % (2 * pi) - pi
    return a + d * u


class Track:
    """Trilho de um boneco: parado (pés plantados), arrasto curto de pés para girar e caminhadas com pé plantado
    (steps da engine). Cada apoio tem id próprio, então o teste de pés pega qualquer deslize."""

    def __init__(s, o, yaw, base):
        s.segs, s.o, s.yaw, s.base = [], V(*o), yaw, base
        s.feet = [p for p, _ in foot_pair(s.o, yaw)]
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
        D = float(np.linalg.norm((p1 - s.o) * V(1, 0, 1)))
        hd = face(s.o, p1) if not back else face(p1, s.o)
        hd = hd if yaw is None else yaw
        n = max(1, int(np.ceil(D / stride)))
        st = D / n
        sgn = -1.0 if back else 1.0
        A = rot(hd)
        p0 = V(*s.o)

        def at(j, d):
            return p0 + A @ V(0.17 * d, 0, sgn * (j + 0.5) * st)

        start = [at(0, -1), at(-1, 1)]
        t1 = s.turn(t0, hd, 0.45)
        s.feet = start
        s.segs[-1]["feet1"] = start
        dur = n / cad
        endf = [at(n if n % 2 == 0 else n - 1, -1), at(n if n % 2 == 1 else n - 1, 1)]
        s._push(dict(kind="walk", t0=t1, t1=t1 + dur, at=at, n=n, st=st, cad=cad, A=A, p0=p0, sgn=sgn, yaw1=hd))
        s.feet, s.o, s.yaw, s.t = endf, p0 + A @ V(0, 0, sgn * n * st), hd, t1 + dur
        s.segs[-1]["o1"] = V(*s.o)
        return s.t

    def custom(s, t0, t1, fn, o1=None, yaw1=None, feet1=None):
        """Trecho escrito à mão (ex.: subir o degrau): fn(u, seg) devolve (o, yaw, feet, extra)."""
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
        """(o, yaw, feet[(pos, id)], bob, walking, extra)"""
        prev = None
        for sg in s.segs:
            if t < sg["t0"]:
                break
            prev = sg
            if t < sg["t1"]:
                return s._inside(sg, t)
        if prev is None:   # parado antes do primeiro trecho
            f = [p for p, _ in foot_pair(s.segs[0]["o0"], s.segs[0]["yaw0"])] if s.segs else s.feet
            o = s.segs[0]["o0"] if s.segs else s.o
            yw = s.segs[0]["yaw0"] if s.segs else s.yaw
            return o, yw, [(f[0], s.base), (f[1], s.base + 1)], 0.0, False, {}
        nxt = s.segs[s.segs.index(prev) + 1] if s.segs.index(prev) + 1 < len(s.segs) else None
        f = nxt["feet0"] if nxt else s.feet
        o = nxt["o0"] if nxt else s.o
        yw = nxt["yaw0"] if nxt else s.yaw
        ex = prev.get("hold", {})
        b = s.base + 10 * prev["k"]
        return o, yw, [(f[0], b), (f[1], b + 1)], ex.get("bob", 0.0), False, ex

    def _inside(s, sg, t):
        u = (t - sg["t0"]) / (sg["t1"] - sg["t0"])
        if sg["kind"] == "shuf":   # arrasto curto: um pé de cada vez sobe 6 cm e assenta (sem id: não está plantado)
            f = []
            for i in range(2):
                ui = sm(0.5 * i, 0.5 * i + 0.5, u)
                fid = None if 0 < ui < 1 else s.base + 10 * sg["k"] + (5 if ui >= 1 else 7) + i
                f.append((lerpv(sg["feet0"][i], sg["feet1"][i], ui) + V(0, 0.06 * sin(pi * ui), 0), fid,
                          rot(angmix(sg["yaw0"], sg["yaw1"], ui))))   # cada pé gira com ele mesmo (sem pivô na ponta)
            return lerpv(sg["o0"], sg["o1"], sm(0, 1, u)), angmix(sg["yaw0"], sg["yaw1"], sm(0, 1, u)), f, 0.0, False, {}
        if sg["kind"] == "walk":
            ph = (t - sg["t0"]) * sg["cad"]
            ft = steps(ph, sg["at"])
            f = [(p, None if j is None else s.base + 10 * sg["k"] + 1000 + j) for p, j, *_ in ft]
            o = sg["p0"] + sg["A"] @ V(0, 0, sg["sgn"] * ph * sg["st"])
            return o, sg["yaw1"], f, 0.06 * sin(ph * pi) ** 2, True, {"ph": ph}
        o, yw, f, ex = sg["fn"](u, sg)
        return o, yw, f, ex.get("bob", 0.0), False, ex


def swing_hands(o, yaw, ph):
    A = rot(yaw)
    sw = cos(ph * pi)
    return [o + A @ V(0.476 * d, 1.42 + 0.1 * sw * sw, 0.1 + d * sw * 0.36) for d in (-1, 1)]


def hand_on_face(spec, o, yaw, d=1, nod=0.0):
    """Mão em bolinha encostada na bochecha (raio da cabeça ~0,51 + mão 0,083, 1 cm de folga)."""
    A = rot(yaw)
    hip = o + V(0, L_HIP.get(spec.style, 1.36), 0)
    head = hip + A @ V(0, 1.49, 0.082)
    dirn = A @ (tilt(nod) @ V(0.62 * d, -0.42, 0.66))
    return head + dirn / np.linalg.norm(dirn) * (0.51 + 0.083 + 0.012)


def hand_on_belly(spec, o, yaw, t, d=1):
    A = rot(yaw)
    hip = o + V(0, L_HIP.get(spec.style, 1.36), 0)
    return hip + A @ V(0.16 * d, 0.42 + 0.02 * sin(t * 15), 0.47)


def point_at(spec, o, yaw, target, d=1, reach=0.95):
    A = rot(yaw)
    hip = o + V(0, L_HIP.get(spec.style, 1.36), 0)
    sh = hip + A @ V(0.33 * d, 0.87, 0.03)
    v = target - sh
    return sh + v / np.linalg.norm(v) * reach


def rest(spec, o, yaw, d):
    return None


# ---- tempos (todos presos ao índice da palavra: mudam sozinhos se a voz mudar)
TP_TOP = TP + V(0, 30.0, 0)
TO_TOP = at_to(0, 0, BUILT + BLOCK_H)
TO_DESIGN = at_to(0, 0, DESIGN)
DIRB = (BRU_FITA - TP) * V(1, 0, 1)
DIRB /= np.linalg.norm(DIRB)
BASE_EDGE = TP + DIRB * 6.22
YAW_FITA = face(BRU_FITA, BASE_EDGE)

# prancheta deitada na capa da parede baixa, a fita vai ficar ao lado
BRU_PAREDE = V(0.3, 0, -2.75)
BOARD_REST = V(0.3, 1.72 + 0.0175, -3.85)
CASE_REST = V(1.05, 1.72 + 0.06, -3.75)

# Rival: degrau (pose aprovada no quadro de teste)
STEP_O = at_wall(0.45, -1.15, 0.0) * V(1, 0, 1)
STEP_TOP = at_wall(0.6, -0.275, 0.45)
RAIL = at_wall(-0.25, -0.62, 1.68)


def build_tracks():
    tr = {}
    # ---------------- Bruno: fita (1–3) → caminha até a alavanca (4) → alavanca (5) → caminha até a parede (6–7)
    b = Track(BRU_FITA, YAW_FITA, 100)
    t = b.walk(w(44), BRU_ALAV * V(1, 0, 1))
    b.turn(t + 0.05, pi / 2 - 0.25, 0.5)
    t = b.walk(w(79) + 0.1, BRU_PAREDE + V(0, 0, 0.45))   # para antes da parede (a caixa da fita vai à frente)
    t = b.turn(t + 0.05, pi, 0.6, o=BRU_PAREDE)            # arrasta os pés e encosta de frente para a capa
    T["put0"] = t + 0.05            # pousa a fita na capa
    T["put1"] = T["put0"] + 0.7
    T["reach"] = T["put1"] + 0.35   # mãos vão às bordas da prancheta
    T["lift"] = T["reach"] + 0.8    # levanta e põe em pé
    b.turn(T["lift"] + 0.05, 0.25, 0.6)   # vira para a praça mostrando o desenho
    tr["bruno"] = b
    # ---------------- Rafael: só gira no lugar (arrasto curto de pés) para apontar cada torre
    f = Track(RAF, 0.3, 700)
    f.turn(w(12), -0.5, 0.55)
    f.turn(w(20), 0.1, 0.55)
    tr["rafael"] = f
    # ---------------- Rival: junto à obra (1–5) → passo curto à frente (6) → caminha até o degrau (7) → sobe → recua (8)
    r = Track(RIV, -0.4, 300)
    p_step = RIV + rot(face(RIV, TO_TOP)) @ V(0, 0, 0.8)
    t = r.walk(w(84) - 0.35, p_step)
    r.turn(t + 0.05, face(p_step, TO_TOP), 0.4)
    t = r.walk(w(97), STEP_O + rot(pi) @ V(0, 0, -0.25))
    r.turn(t + 0.05, pi, 0.45, o=STEP_O)
    A = rot(pi)
    heel_floor = STEP_O + A @ V(-0.17, 0, -0.25)
    heel_step = STEP_TOP + A @ V(0, 0, -0.08)
    f_stand = [p for p, _ in foot_pair(STEP_O, pi)]
    t_up0, t_up1 = w(114) - 0.15, w(115) + 0.05

    def up_fn(u, sg):   # pé direito sobe do chão para o degrau (arco), o esquerdo vai para o apoio de trás
        ul = sm(0, 0.4, u)
        ur = sm(0.35, 1, u)
        fl = (lerpv(f_stand[0], heel_floor, ul) + V(0, 0.05 * sin(pi * ul), 0), None if 0 < ul < 1 else 500)
        top = lerpv(f_stand[1], heel_step, ur) + V(0, 0.35 * sin(pi * ur), 0)
        fr = (top, None if ur < 1 else 501)
        return STEP_O + V(0, 0.12 * ur, 0), pi, [fl, fr], {"lean": 0.12 * ur, "rail": ur}
    r.custom(t_up0, t_up1, up_fn, o1=STEP_O + V(0, 0.12, 0), feet1=[heel_floor, heel_step])
    r.segs[-1]["hold"] = {"lean": 0.12, "rail": 1.0}
    t_dn0, t_dn1 = w(134) - 0.1, w(134) + 0.35

    def down_fn(u, sg):
        ur = sm(0, 0.7, u)
        ul = sm(0.45, 1, u)
        fr = (lerpv(heel_step, f_stand[1], ur) + V(0, 0.3 * sin(pi * ur), 0), None if 0 < ur < 1 else 510)
        fl = (lerpv(heel_floor, f_stand[0], ul) + V(0, 0.05 * sin(pi * ul), 0), None if 0 < ul < 1 else 511)
        return STEP_O + V(0, 0.12 * (1 - ur), 0), pi, [fl, fr], {"lean": 0.12 * (1 - ur), "rail": 1 - ur}
    r.custom(t_dn0, t_dn1, down_fn, o1=STEP_O, feet1=f_stand)
    r.walk(t_dn1 + 0.05, STEP_O + V(0, 0, 1.5), stride=0.75, cad=1.8, back=True, yaw=pi)   # recua dois passos
    tr["rival"] = r
    return tr


TRACKS = None
T = {}


def film_cast(m, t):
    global TRACKS
    if TRACKS is None:
        TRACKS = build_tracks()
    # ================= Rafael (parado na praça, lado da torre pronta)
    ro, yr, rfeet, _, _, _ = TRACKS["rafael"].at_t(t)
    ex = "determined" if t < w(8) else "smile"
    hands = [None, None]
    turn_r = 0.0
    if t < w(8):        # aponta para a torre em obra
        hands[1] = lerpv(rest_hand(rafael, RAF, yr, 1, t), point_at(rafael, RAF, yr, TO_TOP, 1), sm(0.2, 0.9, t) * (1 - sm(w(8) - 0.4, w(8), t)))
    elif t < w(20):     # aponta para cima, para a ponta da torre pronta
        g = sm(w(13), w(14), t) * (1 - sm(w(19), w(20), t))
        hands[1] = lerpv(rest_hand(rafael, RAF, yr, 1, t), point_at(rafael, RAF, yr, TP_TOP, 1), g)
        turn_r = -0.5 * g
    if w(35) <= t < w(98):   # cruza os braços e espera
        g = sm(w(35), w(36) + 0.2, t) * (1 - sm(w(97) + 0.3, w(98) + 0.1, t))
        ca = crossed_arms(RAF, yr, rafael)
        hands = [lerpv(rest_hand(rafael, RAF, yr, -1, t), ca[0], g), lerpv(rest_hand(rafael, RAF, yr, 1, t), ca[1], g)]
        ex = "blink" if w(39) <= t < w(39) + 0.35 else ("neutral" if t < w(62) else "smile")
    if w(103) <= t < w(122):   # aponta para o desenho da prancheta
        g = sm(w(103), w(104) + 0.2, t) * (1 - sm(w(121), w(122), t))
        hands = [None, lerpv(rest_hand(rafael, RAF, yr, 1, t), point_at(rafael, RAF, yr, BRU_PAREDE + V(0, 2.1, 0.6), 1), g)]
        ex = "determined"
    if t >= w(145):           # aceno curto
        g = sm(w(145), w(146), t) * (1 - sm(w(150), w(151), t))
        hip = RAF + V(0, 1.48, 0)
        wave = hip + rot(yr) @ V(0.72 + 0.12 * sin(t * 14), 1.25, 0.32)
        hands = [None, lerpv(rest_hand(rafael, RAF, yr, 1, t), wave, g)]
    pose(m, t, rafael, ro, yr, feet=rfeet, id="rafa", expression=ex, hands=hands, turn=turn_r,
          nod=-0.3 * sm(w(13), w(14), t) * (1 - sm(w(19), w(20), t)))

    # ================= Hóspedes (público)
    for spec, o, y0, nm, ph in ((hosp, H1, 0.1, "hosp", 0.0), (hosp2, H2, -0.15, "hosp2", 1.3)):
        exh, nod, trn, hh = "neutral", 0.0, 0.0, [None, None]
        if w(8) <= t < w(20):
            exh, nod = "surprised", -0.35 * sm(w(14), w(15), t)
        elif w(20) <= t < w(40):    # olham de um para o outro
            exh, trn = "neutral", 0.45 * sin((t - w(20)) * 1.6 + ph)
        elif w(40) <= t < w(78):
            exh, nod = "surprised", -0.3 * sm(w(48), w(50), t)
        elif w(78) <= t < w(94):
            exh = "squint"
        elif w(94) <= t < w(122):
            exh, nod = "neutral", 0.1 * sin((t - w(94)) * 2.0 + ph)   # inclinam a cabeça, entendendo
        elif t >= w(122):
            exh = "surprised"
            g = sm(w(131), w(132), t)
            hh = [lerpv(rest_hand(spec, o, y0, -1, t), hand_on_face(spec, o, y0, -1), g), None] if nm == "hosp" else \
                 [None, lerpv(rest_hand(spec, o, y0, 1, t), hand_on_face(spec, o, y0, 1), g)]
            nod = -0.2 * sm(w(140), w(141), t)
        stand(m, t, spec, o, y0, nm, expression=exh, nod=nod, turn=trn, hands=hh)

    # ================= Rival
    r = TRACKS["rival"]
    o, yv, feet, bob, walking, ex_ = r.at_t(t)
    exr, nod, lean, bank, trn = "squint", 0.0, ex_.get("lean", 0.0), 0.0, 0.0
    hands = swing_hands(o, yv, ex_["ph"]) if walking else [None, None]
    if t < w(20):
        if not walking:
            hands = crossed_arms(o, yv, rival)
    elif t < w(40):                  # treme de rir, mão na barriga
        g = sm(w(21), w(22), t) * (1 - sm(w(33), w(34), t))
        bank = 0.06 * sin(t * 13) * g
        bob = 0.03 * abs(sin(t * 13)) * g
        hands = [None, lerpv(rest_hand(rival, o, yv, 1, t), hand_on_belly(rival, o, yv, t), g)]
        exr = "squint"
    elif t < w(62):                  # aponta o contorno e levanta o queixo
        exr = "smile"
        g = sm(w(48), w(49), t)
        hands = [None, lerpv(rest_hand(rival, o, yv, 1, t), point_at(rival, o, yv, TO_DESIGN, 1), g * (1 - sm(w(61) + 0.2, w(62), t)))]
        nod = -0.28 * sm(w(59), w(61), t)
    elif t < w(78):                  # palmas
        exr = "smile"
        g = sm(w(71), w(72) + 0.1, t) * (1 - sm(w(77) + 0.2, w(78), t))
        ch = clap_hands(o, yv, t, rival)
        hands = [lerpv(rest_hand(rival, o, yv, -1, t), ch[0], g), lerpv(rest_hand(rival, o, yv, 1, t), ch[1], g)]
        nod = -0.1
    elif t < w(94):                  # passo à frente, aponta para o céu e ri
        exr = "squint"
        if not walking:
            g = sm(w(87), w(88), t) * (1 - sm(w(93), w(94), t))
            hands = [None, lerpv(rest_hand(rival, o, yv, 1, t), point_at(rival, o, yv, o + V(0, 30, 0) + rot(yv) @ V(0, 0, 8), 1), g)]
            bank = 0.05 * sin(t * 12) * sm(w(90), w(91), t)
            nod = -0.25 * g
    elif t < w(122):                 # degrau: mão no corrimão, olha do degrau para o desenho
        exr = "squint"
        rail = ex_.get("rail", 0.0)
        if rail > 0:
            hands = [None, lerpv(rest_hand(rival, o, yv, 1, t), RAIL + V(0, 0.045 + 0.083 - 0.02, 0), sm(0, 0.6, rail))]
        trn = 0.9 * sm(w(116), w(117), t) * (1 - sm(w(120), w(121), t)) if rail >= 1 else 0.0
        nod = 0.15 * sm(w(115), w(116), t) * (1 - sm(w(116), w(117), t))
    else:                            # virada: olha para cima, procura, desce, recua, mão no rosto
        rail = ex_.get("rail", 0.0)
        nod = -0.45 * sm(w(125), w(126) + 0.2, t)
        trn = 0.35 * sin((t - w(128)) * 2.2) * sm(w(128), w(129), t) * (1 - sm(w(131), w(132), t))
        exr = "neutral" if t < w(131) else ("surprised" if t < w(141) else "sad")
        if rail > 0:
            hands = [None, RAIL + V(0, 0.045 + 0.083 - 0.02, 0)]
        elif not walking:
            g = sm(r.t, r.t + 0.5, t)
            hands = [None, lerpv(rest_hand(rival, o, yv, 1, t), hand_on_face(rival, o, yv, 1, nod), g)]
        if t > r.t:
            bank = -0.04  # ombros caídos
    pose(m, t, rival, o, yv, feet=feet, bob=bob, lean=lean, bank=bank, turn=trn, nod=nod, hands=hands, id="rival",
         expression=exr)

    # ================= Bruno
    bt = TRACKS["bruno"]
    o, yb, feet, bob, walking, ex_ = bt.at_t(t)
    A = rot(yb)
    hip = o + V(0, 1.36 + bob, 0)
    exb, nod, trn = "neutral", 0.0, 0.0
    hands = swing_hands(o, yb, ex_["ph"]) if walking else [None, None]
    grip = 0.16 + 0.083 - 0.012          # mão encostada no aro da caixa da fita (lado oposto à boca)
    case_c = hip + A @ V(-0.42, 0.18, 0.42)   # caixa carregada à frente pela mão esquerda (fora do tronco)
    ang = -0.5 * sm(w(66), w(66) + 0.5, t) * (1 - sm(w(77), w(77) + 0.5, t))
    knob = lever(m, ang)
    if t < T["put0"]:
        u_ext = sm(w(9), w(14), t) * (1 - sm(w(41), w(43), t))
        mouth = case_c + A @ V(0.2, -0.1, 0.0)
        near = V(mouth[0] + 0.25, 0.012, mouth[2] + 0.1) + A @ V(0, 0, 0.3)
        if u_ext > 0:
            tape(m, case_c, lerpv(near, BASE_EDGE, u_ext), A)
        else:
            hero(m, "fita_caixa", case_c, A)
        hands[0] = case_c + A @ V(-grip, 0, 0)
        if t < w(44):
            exb = "determined" if w(8) <= t < w(40) else "neutral"
            if not walking:
                hands[1] = hip + A @ V(0.45, 0.25, 0.5) if u_ext > 0 else None
            if w(20) <= t < w(40):
                trn = 0.5 * sin((t - w(20)) * 1.3)
        if w(61) <= t < w(80) and not walking:   # mão na manopla da alavanca
            to_b = (o + V(0, 1.6, 0)) - knob
            to_b /= np.linalg.norm(to_b)
            g = sm(w(61), w(62), t) * (1 - sm(w(78), w(79), t))
            hands[1] = lerpv(rest_hand(bruno, o, yb, 1, t), knob + to_b * (0.13 + 0.083 - 0.02), g)
            exb = "determined"
        if w(78) <= t < w(94):
            exb, nod = "surprised", -0.35 * sm(w(79), w(80), t) * (1 - sm(w(82), w(83), t))
        hero(m, "prancheta", BOARD_REST, tilt(pi / 2))
    else:
        # pousa a fita na capa da parede (mão em cima da caixa), pega a prancheta, vira para a praça
        u_case = sm(T["put0"], T["put1"], t)
        A0 = rot(pi)
        c0 = BRU_PAREDE + V(0, 1.36, 0) + A0 @ V(-0.42, 0.18, 0.42)
        cc = lerpv(c0, CASE_REST, u_case) + V(0, 0.3 * sin(pi * u_case), 0)   # sobe por cima da quina da capa
        Pc = A0 @ tilt(pi / 2 * u_case)
        hero(m, "fita_caixa", cc, Pc)
        if t < T["put1"]:   # pega pela lateral do aro o tempo todo (gira junto com a caixa); sobe 3 cm para não tocar a capa
            hands[0] = cc + Pc @ V(-grip, 0, 0) + V(0, 0.03 * u_case, 0)
        u_reach = sm(T["put1"], T["reach"], t)
        u_lift = sm(T["reach"], T["lift"], t)
        u_low = sm(w(124), w(125), t)
        held = hip + A @ V(0, 0.62 - 0.45 * u_low, 0.70 - 0.05 * u_low)
        if u_lift < 1:
            c = lerpv(BOARD_REST, held, u_lift)
            Pw = A @ rot(pi) @ tilt(pi / 2 * (1 - u_lift))
        else:
            c, Pw = held, A @ rot(pi) @ tilt(-0.35 * u_low)
        hero(m, "prancheta", c, Pw)
        # mãos presas à prancheta (no referencial dela): na borda lateral, um pouco para o lado do papel enquanto ela está
        # deitada (não encostam na capa), depois centradas na espessura; nunca mudam de lugar em relação à tábua
        ex_x = 0.51 + 0.018 * u_lift
        e0, e1 = c + Pw @ V(ex_x, 0, -0.07 * (1 - u_lift)), c + Pw @ V(-ex_x, 0, -0.07 * (1 - u_lift))
        if t >= T["put1"]:
            arc = V(0, 0.3 * sin(pi * u_reach), 0)   # a mão sobe por cima da capa, não atravessa
            hands[0] = lerpv(cc + Pc @ V(-grip, 0, 0) + V(0, 0.03, 0), e0, u_reach) + arc
            hands[1] = lerpv(rest_hand(bruno, o, yb, 1, t), e1, u_reach) + arc
        one = sm(w(145), w(146), t)
        if one > 0:   # beat 9: aponta a linha marcadora com a mão livre
            hands[1] = lerpv(hands[1], point_at(bruno, o, yb, TP + V(0, BUILT + BLOCK_H, 0), 1), one)
            exb = "determined"
    pose(m, t, bruno, o, yb, feet=feet, bob=bob, nod=nod, turn=trn, hands=hands, id="bruno", expression=exb,
         lean=0.1 * sm(T["put1"], T["reach"], t) * (1 - sm(T["lift"] - 0.3, T["lift"], t)))


def rest_hand(spec, o, yaw, d, t):
    w_ = 0.36
    A = rot(yaw)
    hip = o + V(0, L_HIP.get(spec.style, 1.36), 0)
    return hip + A @ V(d * (w_ + 0.136), 0.036 + 0.05 * sin(5 * t + d), 0.094)


TESTE = bool(os.environ.get("TORRE_TESTE"))
if TESTE:
    scene = Scene(9.9, TEST_SHOTS, world, animate, shader=(HERE / "look.glsl").read_text(), music=0, cast=CAST)
else:
    scene = Scene(END, SHOTS, world, animate, shader=(HERE / "look.glsl").read_text(), music=0, cast=CAST)

# luz projetada (contorno tracejado e linha marcadora) não tem corpo; céu e fundo 2D distante também não
CONTACT_IGNORE_K = {178, 179, 195, 118}
