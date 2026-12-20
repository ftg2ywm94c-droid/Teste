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
from engine.core import V, ease, lerp, rot, roll, tilt  # noqa: E402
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
# ----------------------------------------------------------------- mapa do filme (um mundo só; a câmera viaja)
def ground(x, z):
    return V(x, sand_y(x, z), z)


HOSP = V(22.0, max(sand_y(22.0 + dx, 70.0 + dz) for dx in (-5, 0, 5) for dz in (-5, 0, 5)) + 0.04, 70.0)
WINDOW = HOSP + V(0.0, 2.8, -4.55)           # centro do vão da janela do quarto
BED_HIP = HOSP + V(1.0, 1.15 + 0.08, -0.35)  # quadril do Rafael no colchão, encostado na cabeceira levantada
TABLE = ground(-14.0, 15.0)
BENCH = ground(-6.0, 25.5)
R0 = ground(4.0, 9.0)        # zombador na areia
RSIT = ground(-3.0, 11.0)    # Rafael sentado olhando a água
R2 = ground(0.5, 3.2)        # zombador na beira (onda)
FINAL = ground(-4.2, 24.0)   # Rafael de pé, muleta, prancha fincada, troféus atrás
BODY = V(-8.0, 0.0, -14.0)   # surfe de corpo (19 anos)
SURF = V(4.0, 0.0, -16.0)    # surfe adaptado
D1 = V(-6.0, 0.0, -38.0)     # nado com tubarões + bióloga
D2 = V(8.0, 0.0, -34.0)      # nado entre barbatanas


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
    # clínica na encosta (janela do quarto de frente para a baía), mesa da bióloga e banco dos troféus
    hero(m, "hospital", HOSP)
    hero(m, "hose_table", TABLE, rot(pi))
    hero(m, "bench", BENCH, rot(pi))
    for i in range(7):
        x = BENCH[0] - 2.1 + 0.7 * i
        hero(m, "trophy", V(x, BENCH[1] + 1.2, BENCH[2] - 0.05 * (i % 2)), rot(pi), scale=TROPHY_S * (1.0 + 0.06 * (i == 3)))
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
    for i in range(90):  # espuma da beira: partículas com rastro (nunca sólido tipo isopor)
        x = -52 + 1.2 * i
        z = 0.25 + 0.35 * sin(0.7 * i + 1.5 * t) + 0.15 * sin(2.3 * i)
        m.air.emit(V(x, sand_y(x, z) + 0.06, z), 0.55 + 0.15 * sin(1.7 * i), 0.38 + 0.12 * sin(i + t), 2, (i % 9) / 9)


def env(t, a, b, c, d):
    return ease(a, b, t) * (1 - ease(c, d, t))


def foot_at(o, yaw, d, fwd=0.0):
    p = o + rot(yaw) @ V(0.17 * d, 0, fwd)
    return ground(p[0], p[2])


def stand(m, t, spec, o, yaw, **k):
    """De pé na areia com os dois pés assentados no relevo."""
    o = ground(o[0], o[2])
    feet = k.pop("feet", None) or ((foot_at(o, yaw, -1, 0.05), 0), (foot_at(o, yaw, 1, -0.05), 0))
    return pose(m, t, spec, o, yaw, feet=feet, **k)


def swimmer(m, t, spec, o, yaw, kick=1.0, rafa=False, **k):
    """Nadando de bruços na superfície: tronco deitado (lean), cabeça fora d'água, braçada lenta, pernas batendo."""
    A = rot(yaw)
    ph = t * 1.6
    hip = o + V(0, -0.35, 0)
    base = hip - V(0, L_HIP.get(spec.style, 1.36), 0)
    feet = tuple((hip + A @ V(0.17 * d, -0.15 + 0.12 * kick * sin(5 * t + d), -1.45), None) for d in (-1, 1))
    hands = [hip + A @ V(0.6 * d, 0.1 + 0.25 * max(0, sin(ph + (d > 0) * pi)), 1.8 + 0.6 * cos(ph + (d > 0) * pi))
             for d in (-1, 1)]
    f = pose_rafael if rafa else (lambda m_, t_, o_, y_, **kk: pose(m_, t_, spec, o_, y_, **kk))
    return f(m, t, base, yaw, feet=feet, hands=hands, lean=1.25, **k)


def shark_circle(m, t, c, r, w, phase, depth=-1.6):
    a = phase + w * t
    p = c + V(r * cos(a), depth, r * sin(a))
    d = V(-sin(a), 0, cos(a)) * np.sign(w)   # direção do movimento
    yaw = np.arctan2(-d[0], -d[2])             # frente do modelo em -z
    shark(m, t, p, yaw, 1.0)


def hose_path(a, b, sag=0.25, n=14):
    return [lerp(a, b, i / (n - 1)) - V(0, sag * sin(pi * i / (n - 1)), 0) for i in range(n)]


def rods(m, pts, r, k):
    for a, b in zip(pts[:-1], pts[1:]):
        m.rod(a, b, r, k, 0, 8)


def animate(m, t):
    s = m.shot
    water(m, t)
    fx = m.air
    # ---------- mar: abertura (surfe adaptado + barbatana), surfe de corpo aos 19 anos e o ataque coberto pela espuma
    if s in ("gancho", "mar") and t < 3.15:
        b = SURF + V(1.2 * t - 3.0, 0, 0)
        hero(m, "board", b, rot(pi / 2 + 0.1), scale=BOARD_S)
        top = 0.035 * BOARD_S + 0.01
        foot = b + V(0, top, 0)
        o = foot - V(0.17, 0, 0)
        pose_rafael(m, t, o + V(0.17, 0, 0), pi / 2, id="rafa_hook", feet=((foot, None), (foot, 1000 + round(t * 30))), bob=-0.35,
                    hands=[o + V(-0.4, 2.2, 1.2), o + V(0.4, 2.2, -1.2)], lean=0.1, expression="determined")
        shark_circle(m, t, SURF + V(-2, 0, -12), 9.0, 0.35, 2.4)
    if s in ("gancho", "mar") and 3.15 <= t < 11.0:
        bb = BODY + V(0.25 * (t - 3.2), 0.04 * sin(2 * t), 0.35 * (t - 3.2))
        hero(m, "bodyboard", bb + V(0, 0.03, 0), rot(pi), scale=BOARD_S)
        if t < 7.8:  # antes do "arrancou" (7,89) ele já some dentro da espuma
            swimmer(m, t, rafael, bb + V(0, 0.66, 0.6), pi, rafa=False, id="rafa_19", expression="smile")
        # barbatana chega pelo fundo e afunda ANTES de chegar ao corpo (nunca encosta); a espuma cobre tudo
        u = ease(5.4, 7.9, t)
        fin_p = lerp(BODY + V(-6, 0, -16), bb + V(-1.5, 0, -4.2), u)
        dive = ease(7.4, 7.9, t)
        if t < 8.0:
            shark(m, t, fin_p + V(0, -1.6 - 2.5 * dive, 0), 0.35, 1.6)
        burst = env(t, 7.45, 7.75, 10.2, 10.9)
        if burst > 0:
            for j in range(5):  # nuvem central densa sobre ele: cobre o corpo inteiro antes dele sumir
                age = ((t - 7.45) * 0.7 + j / 5) % 1
                fx.emit(bb + V(0.4 * cos(j * 1.3), 0.5 + 0.9 * age, 0.4 * sin(j * 1.3) + 0.3), (1.5 + 1.0 * age) * burst,
                        0.95 * burst, 2, age)
            for j in range(9):
                age = ((t - 7.6) * 0.55 + j / 9) % 1
                q = bb + V(1.6 * cos(j * 2.1), 0.2, 1.6 * sin(j * 2.1) + 0.3)
                fx.emit(q + V(0, 1.2 * age, 0), (0.5 + 1.6 * age) * burst, 0.75 * (1 - age) * burst, 2, age)
            for j in range(26):  # lençol de espuma na água (partícula + rastro, não sólido)
                a_ = j * 0.9
                rr = (0.4 + 0.15 * j) * burst
                fx.emit(bb + V(rr * cos(a_), 0.15, rr * sin(a_) + 0.3), 0.7 + 0.5 * burst, 0.85 * burst, 2, j / 26)
    # ---------- areia: zombador ri; Rafael sentado olha a água
    if s in ("gancho", "mar") and 10.0 <= t < 17.95:
        laugh = env(t, 12.2, 12.5, 13.0, 13.3)
        talk = env(t, 13.0, 13.2, 15.3, 15.6)
        stand(m, t, rival, R0, pi, id="rv_a", expression="squint" if laugh > 0.3 else "smile",
              hands=[R0 + V(0.6, 1.8 + 0.5 * laugh, -0.3), R0 + V(-0.7 - 0.3 * talk, 1.9 + 0.4 * talk + 0.2 * sin(8 * t) * talk, -0.4)],
              nod=-0.25 * laugh * abs(sin(9 * t)))
        stand(m, t, praia, ground(8.0, 12.5), pi + 0.5, id="fig_a", expression="smile")
    if s in ("gancho", "mar") and 13.0 <= t < 18.5:
        hip = RSIT + V(0, 0.02, 0)
        o = hip - V(0, L_HIP["waiter"], 0)
        heel = ground(RSIT[0] - 0.3, RSIT[2] - 1.15)
        pose_rafael(m, t, o, pi, id="rafa_sit", feet=((hip + V(0.2, 0.06, -0.8), None), (heel, 0)),
                    hands=[hip + V(-0.55, 0.12, 0.25), ground(RSIT[0] + 0.6, RSIT[2] + 0.2) + V(0, 0.083, 0)],
                    expression="neutral", nod=0.12)
    # ---------- hospital: sentado na cama, pernas sob o cobertor, olhando a baía pela janela
    if s in ("gancho", "mar") and t >= 17.5:
        o = BED_HIP - V(0, L_HIP["waiter"], 0)
        knees = BED_HIP + V(0, 0.05, -1.3)
        pose_rafael(m, t, o, pi, id="rafa_cama", lean=-0.45,
                    feet=((knees + V(0.2, -0.1, 0.1), None), (BED_HIP + V(-0.2, -0.1, -1.3), None)),
                    hands=[BED_HIP + V(-0.75, 0.25, -0.6), BED_HIP + V(0.75, 0.25, -0.6)], expression="neutral",
                    nod=-0.05)
    # ---------- braços cruzados / surfe adaptado
    if s in ("bracos", "surfa"):
        cross = ease(22.2, 22.7, t)
        h_rest = [R0 + V(0.6, 1.7, -0.2), R0 + V(-0.6, 1.7, -0.2)]
        h_cross = [R0 + V(-0.35, 2.15, -0.45), R0 + V(0.35, 2.1, -0.45)]
        stand(m, t, rival, R0, pi, id="rv_b", expression="squint",
              hands=[lerp(h_rest[0], h_cross[0], cross), lerp(h_rest[1], h_cross[1], cross)], nod=0.08 * cross)
        if t > 23.2:
            b = SURF + V(1.4 * (t - 25.5), 0.05 * sin(1.7 * t), 0)
            hero(m, "board", b, rot(pi / 2 + 0.1), scale=BOARD_S)
            top = 0.035 * BOARD_S + 0.01
            foot = b + V(0, top, 0)
            o = foot - V(0.17, 0, 0)
            pose_rafael(m, t, o + V(0.17, 0, 0), pi / 2, id="rafa_surf", feet=((foot, None), (foot, 1000 + round(t * 30))), bob=-0.35,
                        hands=[o + V(-0.4, 2.2 + 0.1 * sin(2 * t), 1.2), o + V(0.4, 2.2, -1.2)], lean=0.1,
                        expression="determined")
            fx.emit(b + V(-1.8, 0.3, 0.0), 0.6, 0.5, 2, 0.3)  # borrifo atrás da rabeta
    # ---------- riu de novo / nado com tubarões e bióloga
    if s == "riu":
        laugh = env(t, 28.6, 28.8, 29.4, 29.8)
        stand(m, t, rival, R0, pi + 0.2, id="rv_c", expression="squint",
              hands=[R0 + V(0.7, 1.7 + 0.6 * laugh * abs(sin(10 * t)), -0.3), R0 + V(-0.6, 1.8 + 0.5 * laugh, -0.3)],
              nod=-0.3 * laugh * abs(sin(9 * t)))
        stand(m, t, praia, ground(6.6, 10.5), pi - 0.6, id="fig_c", expression="smile")
        if t > 30.0:
            swimmer(m, t, rafael, D1 + V(0.5 * (t - 30), 0, 0), pi / 2 + 0.3, rafa=True, id="rafa_d1", expression="smile")
            swimmer(m, t, biologa, D1 + V(0.5 * (t - 30) - 0.6, 0, 3.2), pi / 2 + 0.3, id="bio_d1", expression="smile")
            shark_circle(m, t, D1 + V(2, 0, 1.5), 9.5, 0.3, 0.5)
            shark_circle(m, t, D1 + V(2, 0, 1.5), 12.0, -0.22, 2.8, depth=-2.2)
    # ---------- apontou / mangueira / nado entre barbatanas
    if s == "explica":
        if t < 37.5:
            pt = ease(34.6, 35.0, t)
            stand(m, t, rival, R0, pi - 0.3, id="rv_d", expression="squint",
                  hands=[R0 + V(0.6, 1.75, -0.2), lerp(R0 + V(-0.6, 1.8, -0.2), R0 + V(-1.4, 2.9, -1.3), pt)],
                  nod=-0.2 * abs(sin(9 * t)) * env(t, 35.2, 35.4, 36.2, 36.5))
            for i in range(2):
                shark_circle(m, t, D1 + V(2, 0, 1.5), 9.5 + 2.5 * i, 0.3 - 0.52 * i, 0.5 + 2.3 * i, depth=-1.6 - 0.6 * i)
        if 36.0 <= t < 47.5:
            bo = TABLE + V(0, 0, 1.6)  # atrás da mesa (lado de terra), virada para o mar
            pinch = ease(43.3, 43.75, t)
            hl, hr = bo + V(1.2, 2.05, -1.05), bo + V(-0.55, 2.1, -1.05)
            HG = V(0, -0.135, 0)  # mangueira logo abaixo da palma (raio da mão + raio da mangueira): sem atravessar
            hole = lerp(hl, hr, 0.62) + HG + V(0, 0.06, 0)  # furo no topo da mangueira
            hr2 = lerp(hr, hole + V(0, 0.075, 0), pinch)  # aperta o furo com a palma por cima
            stand(m, t, biologa, bo, pi, id="bio_m", expression="smile", hands=[hl, hr2])
            tap = TABLE + V(2.6, 1.45, 0.3)
            rods(m, hose_path(tap, hl + HG, 0.6), 0.06, 211)
            rods(m, [hl + HG, hr + HG], 0.06, 211)
            rods(m, hose_path(hr + HG, TABLE + V(-1.2, 1.51, 0.2), 0.3, 8), 0.06, 211)
            jet = 1.0 - ease(43.25, 43.6, t)  # o jato some enquanto a palma cobre o furo
            if t > 38.2 and jet > 0:  # jato saindo do furo: gotas em arco (rastro curto), param quando ela aperta
                for j in range(36):
                    u = ((t * 1.8 + j / 36) % 1) * jet
                    p0 = hole + V(0, 0.07, 0) + V(0.1 * sin(j), 0, 0)
                    v = V(0.35 * sin(j * 1.7), 2.2, -1.1)
                    p = p0 + v * u + V(0, -2.6 * u * u, 0)
                    q = p0 + v * max(0, u - 0.06) + V(0, -2.6 * max(0, u - 0.06) ** 2, 0)
                    m.rod(q, p, 0.022, 213, 0, 8)
        if t >= 46.0:
            swimmer(m, t, rafael, D2 + V(0.4 * (t - 46), 0, 0), pi / 2, rafa=True, id="rafa_d2", expression="neutral")
            for i in range(3):
                shark_circle(m, t, D2 + V(1.5, 0, 0), 8.5 + 2.2 * i, (0.32, -0.26, 0.2)[i], 1.1 * i, depth=-1.6 - 0.3 * i)
    # ---------- a onda derruba o zombador sentado / final com os 7 títulos
    if s == "onda":
        if t < 55.5:
            fall = ease(51.95, 52.45, t)
            back = ease(51.0, 51.6, t)
            o = R2 + V(0, 0, 0.9 * back)
            o = ground(o[0], o[2])
            seat = V(o[0], o[1] + 0.03, o[2] + 0.35)
            stand_o = o
            sit_o = seat - V(0, L_HIP["swept"], 0)
            oo = lerp(stand_o, sit_o, fall)
            # recua em dois passos de verdade (pé direito, depois o esquerdo), corpo acompanha o passo
            oA, oB = ground(R2[0], R2[2]), ground(R2[0], R2[2] + 0.9)
            ua, ub = ease(51.0, 51.3, t), ease(51.3, 51.6, t)
            fa = lerp(foot_at(oA, pi, -1, 0.05), foot_at(oB, pi, -1, 0.05), ua) + V(0, 0.16 * sin(pi * ua), 0)
            fb = lerp(foot_at(oA, pi, 1, -0.05), foot_at(oB, pi, 1, -0.05), ub) + V(0, 0.16 * sin(pi * ub), 0)
            pa = 0 if ua == 0 else (1 if ua == 1 else None)
            pb = 0 if ub == 0 else (1 if ub == 1 else None)
            f1 = lerp(fa, ground(o[0] - 0.3, o[2] - 1.0), fall)
            f2 = lerp(fb, ground(o[0] + 0.3, o[2] - 1.0), fall)
            if 0 < fall < 1:
                pa = pb = None
            elif fall == 1:
                pa = pb = 2
            pose(m, t, rival, oo, pi, id="rv_e", expression="surprised" if t > 51.4 else "squint",
                 feet=((f1, pa), (f2, pb)),
                 hands=[lerp(o + V(0.7, 2.4, -0.3), seat + V(0.7, 0.083, 0.3), fall),
                        lerp(o + V(-0.7, 2.4, -0.3), seat + V(-0.7, 0.083, 0.3), fall)],
                 lean=-0.25 * back * (1 - fall))
            # lençol da onda subindo a areia e voltando (espuma = partículas com rastro)
            run = env(t, 50.6, 51.6, 52.6, 53.8)
            zf = -0.5 + 4.2 * run
            for j in range(40):
                x = R2[0] - 8 + 0.4 * j
                fx.emit(V(x, sand_y(x, zf) + 0.08, zf + 0.25 * sin(j * 1.3 + 3 * t)), 0.4, 0.8 * run, 2, j / 40)
        if t >= 53.8:
            fo = FINAL
            crutch_tip = ground(fo[0] + 0.85, fo[2] - 0.3)   # lado direito dele (sem a perna): muleta
            grip = crutch_tip + V(0, 1.5, -0.15)
            hero(m, "crutch", crutch_tip, rot(pi))
            b = ground(fo[0] - 1.6, fo[2] + 0.2)               # lado esquerdo: prancha fincada
            hero(m, "board", b + V(0, 1.55, 0), rot(pi + 0.15) @ tilt(pi / 2 - 0.06), scale=BOARD_S)
            foot = ground(fo[0] + 0.17, fo[2])
            pose_rafael(m, t, fo, pi, id="rafa_fim", feet=((foot, None), (foot, 0)),
                        hands=[grip, b + V(0.62, 2.1, -0.12)], expression="smile",
                        nod=-0.06 * env(t, 57.0, 57.3, 58.6, 59.0))
    feet = np.zeros((16, 3), "f4")
    fp = [p for sl in m.soles[:8] for p in sl]
    if fp:
        feet[: len(fp)] = np.array(fp)
    m.uniforms.update(dict(crack=0.0, stationOn=0.0, rainy=0.0, pool=np.array([0, 0, 0.0, 0.0], "f4"),
                           feet=feet, nfeet=len(fp) // 2))


def T(x):
    return tuple(float(v) for v in x)


TILT = 0.07  # ~4°: inclina todo enquadramento para baixo, corpos sobem no quadro (pés acima da faixa da legenda)


def tilt_aim(e, a):
    e, a = np.asarray(e, float), np.asarray(a, float)
    return a - V(0, np.linalg.norm(a - e) * TILT, 0)


def smoothstep(u):
    return u * u * (3 - 2 * u)


def split_turns(keys, max_deg=50.0):
    """Viradas grandes entre duas chaves (praia -> mar) ganham chaves intermediárias com a direção girando pelo lado
    (guinada uniforme), em vez de a mira passar pela vertical: sem pico de rotação."""
    out = [keys[0]]
    for k1 in keys[1:]:
        k0 = out[-1]
        d0, d1 = np.asarray(k0[2], float) - k0[1], np.asarray(k1[2], float) - k1[1]
        a0, a1 = np.arctan2(d0[0], d0[2]), np.arctan2(d1[0], d1[2])
        da = (a1 - a0 + pi) % (2 * pi) - pi
        n = int(abs(np.degrees(da)) // max_deg)
        for j in range(1, n + 1):
            u = j / (n + 1)
            e = lerp(np.asarray(k0[1], float), np.asarray(k1[1], float), u)
            h = lerp(np.linalg.norm(d0[[0, 2]]), np.linalg.norm(d1[[0, 2]]), u)
            ang = a0 + da * u
            d = V(np.sin(ang) * h, max(lerp(d0[1], d1[1], u), -0.6 * h), np.cos(ang) * h)  # no máx ~31° p/ baixo
            out.append((lerp(k0[0], k1[0], u), e, e + d, lerp(k0[3], k1[3], u)))
        out.append(k1)
    return out


def shot(name, t0, keys, shadow, sd=0.35, **k):
    keys = split_turns([(tt, np.asarray(e, float), tilt_aim(e, a), f) for tt, e, a, f in keys])
    return Shot(name, t0, [(tt, T(e), T(a), f) for tt, e, a, f in keys], light="golden", shadow=shadow,
                sd=sd, **k)


W = WINDOW


def cam(c, ang=0.0, dist=12.0, h=3.4, aimh=0.85, fov=40, t=None):
    """Enquadramento da regra nova: câmera alta (olho ~3,4) a `dist` do ponto c, do lado do mar (ang=0 -> -z),
    mirando baixo (aimh) para o corpo ficar no alto do quadro, acima da faixa da legenda."""
    eye = c + V(sin(ang) * dist, h, -cos(ang) * dist)
    eye = V(eye[0], max(eye[1], sand_y(eye[0], eye[2]) + 1.6) if eye[2] > 0.5 else eye[1], eye[2])
    return (t, eye, c + V(0, aimh, 0), fov)


def at(t, k):
    return (t,) + tuple(k[1:])


SHOTS = [
    # 0-22,1 viagem contínua: mar (abertura, 19 anos, ataque na espuma) -> areia (zombador, Rafael sentado)
    #        -> sobe a encosta -> entra pela janela da clínica
    # 0-3,15 gancho: surfista adaptado e a barbatana circulando (corte seco para a lembrança dos 19 anos)
    shot("gancho", 0.0, [
        # 1º quadro já é a imagem do gancho; órbita lenta com chaves suavizadas (sem tranco isolado)
        *[at(-0.6 + 4.2 * j / 6, cam(SURF + V(-3.6 + 4.2 * smoothstep(j / 6), 0, 0), -0.4 - 0.55 * smoothstep(j / 6),
                                     13.5 - 1.0 * smoothstep(j / 6), 4.6 - 0.4 * smoothstep(j / 6), 0.6)) for j in range(7)],
    ], ((0, 0, 0), 40)),
    shot("mar", 3.15, [
        (2.6, BODY + V(-8.5, 7.0, 4.5), BODY + V(-0.1, -1.2, 0.4), 44),
        (3.2, BODY + V(-9.5, 7.4, 3.0), BODY + V(0.05, -1.2, 0.6), 44),
        (4.2, V(-19.0, 7.6, -10.5), BODY + V(0.25, -1.2, 0.95), 42),  # contorna pelo lado, sem passar por cima dele
        at(5.2, cam(BODY + V(0.4, 0, 1.2), -0.5, 11, 4.0, 0.2)),
        at(7.0, cam(BODY + V(0.9, 0, 2.0), -0.4, 10.5, 4.0, 0.2)),
        (7.9, V(-17.5, 7.5, -12.0), BODY + V(1.0, 0, 1.6), 44),
        (8.6, BODY + V(8, 10.5, 15), BODY + V(1, -0.5, 1), 46),   # recua e sobe: a espuma cobre o ataque
        (10.0, V(3, 7.5, -6), R0 + V(-0.5, 0.2, -0.5), 46),
        at(12.3, cam(R0, 0.15, 12.0)),
        at(15.2, cam(R0, 0.05, 10.8)),
        at(16.4, cam(RSIT, 0.35, 9.0, 3.4, 0.4)),
        at(17.6, cam(RSIT, 0.25, 9.2, 3.6, 0.1)),
        (18.8, RSIT + V(4, 9.5, 4), W, 46),                        # grua: sobe e mira a clínica
        (20.0, W + V(-2, 3.5, -22), W, 44),
        (21.0, W + V(0, 0.2, -6), W + V(0.4, -1.3, 6), 42),
        (21.6, W + V(0.1, 0.1, -0.2), W + V(0.6, -1.4, 6), 44),    # passa pelo vão da janela
        (22.4, W + V(-0.7, 1.5, 0.35), BED_HIP + V(-0.1, -1.5, 0.4), 62),
    ], ((0, 0, 0), 40)),
    # 22,1 corte: braços cruzados -> viaja até o surfe adaptado
    shot("bracos", 22.12, [
        at(21.6, cam(R0, -0.2, 11.5)),
        at(22.9, cam(R0, -0.1, 10.8)),
        at(24.4, cam(R0, -0.02, 10.2)),
    ], ((0, 0, -4), 26)),
    # 23,9 corte seco no "Mas Rafael": o surfe adaptado, câmera orbitando e acompanhando
    shot("surfa", 23.92, [
        *[at(23.4 + 5.0 * j / 6, cam(SURF + V(-0.6 + 4.4 * smoothstep(j / 6), 0, 0), -0.75 + 0.45 * smoothstep(j / 6),
                                     12.5 - 0.5 * smoothstep(j / 6), 4.4 - 0.2 * smoothstep(j / 6), 0.6)) for j in range(7)],
    ], ((0, 0, -4), 26)),
    # 28,0 corte: riu de novo -> sobrevoa o mar até o nado com tubarões
    shot("riu", 28.07, [
        at(27.6, cam(R0 + V(1.0, 0, 0.6), 0.25, 11.5)),
        at(29.5, cam(R0 + V(1.0, 0, 0.6), 0.18, 10.5)),
        (30.45, D1 + V(5, 11.5, 15), D1 + V(0.0, -1.4, 1.6), 46),
        (32.8, D1 + V(6, 11, 11), D1 + V(1.1, -1.4, 1.6), 44),
        (34.8, D1 + V(5.5, 10, 9.5), D1 + V(2.1, -1.4, 1.6), 42),
    ], ((0, 0, -20), 30)),
    # 34,3 corte: apontou -> viaja pela praia até a mesa da mangueira -> sobrevoa até as barbatanas
    shot("explica", 34.35, [
        (33.8, R0 + V(3.4, 6.6, 12.0), R0 + V(-2, -2.6, -12), 44),
        (36.0, R0 + V(2.8, 6.4, 11.5), R0 + V(-3, -5.2, -14), 44),
        at(37.15, cam(TABLE + V(0, 0, 1.4), -0.7, 13, 4.0, 0.9)),
        at(39.0, cam(TABLE + V(0, 0, 1.4), -0.35, 11.5, 3.6, 0.9)),
        at(42.0, cam(TABLE + V(-0.2, 0, 1.4), -0.1, 10.5, 3.5, 0.9)),
        at(45.2, cam(TABLE + V(-0.2, 0, 1.4), 0.15, 10.5, 3.5, 0.9)),
        (46.3, D2 + V(-6, 9.5, 11), D2 + V(0.2, -1.4, 0), 46),
        (48.4, D2 + V(-3.0, 7.6, 6.8), D2 + V(1.0, -1.2, 0), 44),
        (50.8, D2 + V(-1.2, 7.2, 6.6), D2 + V(1.9, -1.2, 0), 42),
    ], ((0, 0, 0), 40)),
    # 50,4 corte: a onda derruba o zombador -> viaja pela praia até os 7 títulos
    shot("onda", 50.41, [
        at(49.9, cam(R2 + V(0, 0, 0.4), -0.3, 13.5, 4.2, 0.5)),
        at(52.0, cam(R2 + V(0, 0, 0.6), -0.7, 13.0, 4.0, 0.4)),
        at(53.6, cam(R2 + V(0, 0, 0.9), -1.25, 13.5, 3.8, 0.1)),
        (54.75, FINAL + V(7, 7.0, -13), FINAL + V(-0.5, 0.6, 0.8), 44),
        at(57.2, cam(FINAL + V(-0.2, 0, 0.8), 0.2, 13.0, 3.8, 0.9)),
        at(60.8, cam(FINAL + V(-0.3, 0, 0.8), 0.08, 12.0, 3.8, 0.9)),
    ], ((0, 0, 14), 20)),
]
scene = Scene(60.2, SHOTS, world, animate, shader=(HERE / "look.glsl").read_text(), music=0, cast=CAST)
scene.glass = 191  # água translúcida (patch tools/engine-patches/vidro-translucido.patch)
CONTACT_IGNORE_K = {195, 194}  # céu e mar aberto: longe de tudo
CONTACT_COVER = {("rafa_cama", 209): ("perna", "tronco")}  # pernas e quadril sob o cobertor (mãos testadas)
_ALL = ("cabeça", "tronco", "braço", "mão", "perna", "pé")
CONTACT_COVER.update({(w, 191): _ALL for w in ("rafa_19", "rafa_d1", "bio_d1", "rafa_d2")})  # nadando: água é fluido
CONTACT_SUPPORT_K = {180, 181, 182, 183}  # prancha de surfe: apoio animado dos pés (check_clipping)
