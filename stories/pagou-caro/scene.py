"""Ele pagou caro pra perder. Ficção. Calibração privada (NÃO POSTAR).

Tempo da cena = tempo da narração (voz Luciano, fala até 59,91 s; words.json travado). Âncoras:
perder 1.21 · rodovia 3.85 · 2.314 5.93 · sozinho 11.48 · pedágio 12.76 · riu 16.30 · "Medo" 17.61 · guardou 20.38 ·
sorriu 21.36 · assinou 22.78 · Beijou 24.04 · máquinas 26.57 · mata 28.04 · pedra 28.61 · rio 29.37 · placa 30.55 ·
ria 31.38 · inauguração 32.79 · caminhões 33.95 · Gritou 35.99 · Você 38.52 · cachorro 40.23 · foto 43.56 ·
comida 44.70 · remédio 45.12 · depósito 46.67 · chuva 49.02 · rachaduras 49.60 · Contas 50.75 · mesa 52.13 ·
rival 52.66 · devolver 53.98 · aceitou 55.74 · único 56.73 · posto 57.11 · Rafael 59.30

Personagens: bonecos da engine, iguais aos da vila (decisão do Bruno). Rodovia, posto, placas e objetos: Blender 5.2.6
(blender/models.py -> assets/*.npz). Visual pintado: look.glsl. O cachorro gigante é feito aqui, no mesmo traço.
Postinho apagado nos beats 5 e 6 no MESMO ângulo do beat 9 (POSTO_KEYS).
"""

import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from engine.camera import Shot  # noqa: E402
from engine.characters import pose  # noqa: E402
from engine.characters.presets import CharacterSpec, fur, guest, owner  # noqa: E402
from engine.core import V, ease, lerp, rot, roundmesh, tilt, unit  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from engine.scene import Scene  # noqa: E402

# sol dourado baixo, atrás-à-esquerda: as sombras se alongam em direção à câmera
SUNS["golden"] = ((-0.60, 0.42, -0.68), 1.0, 0.0)
SUNS["chuva"] = ((-0.60, 0.42, -0.68), 0.55, 0.35)

# Personagens no mesmo estilo do vídeo da vila do silêncio (bonecos da engine), pedido do Bruno.
rafael = CharacterSpec("Rafael", "waiter", expression="smile")  # camisa clara, colete, óculos: calmo
rival = CharacterSpec("Rival", "swept", "#ffe0cc", "#8e2a7e", "#ffc23a", hair="#1e1830",
                      expression="smile", ratio=1.05, band=(1.01, 1.09))
clerk = owner  # o "cartório" da disputa
CAST = (rafael, rival, clerk)  # guest e fur ficam fora do quadro o filme todo (sem rosto para o check)

ROAD_W = 7.0
ASSETS = HERE / "assets"
_HERO = {}


def crown(x):
    return 0.10 + 0.045 * (1 - (2 * min(abs(x), ROAD_W / 2) / ROAD_W) ** 2)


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


def pop(t, t0, d=0.35):
    """Escala com elástico: 0 antes de t0, passa de 1 e assenta."""
    u = (t - t0) / d
    if u <= 0:
        return 0.0
    if u >= 1.6:
        return 1.0
    return float(1 - np.exp(-5 * u) * np.cos(7 * u))


def pivot_feet(t, o, yaw0, turns):
    """Giro no lugar com passos de verdade: cada giro (ta, tb, yaw_fim) é feito em dois passos, primeiro o pé
    d=-1 (levanta, gira, planta), depois o d=+1. O pé plantado guarda posição E direção (não gira colado no chão)."""
    out = []
    for i, d in enumerate((-1, 1)):
        y_prev, anchor = yaw0, 0
        pos, yaw_f = o + rot(yaw0) @ V(0.17 * d, 0, 0), yaw0
        for j, (ta, tb, y1) in enumerate(turns):
            s0 = ta + i * (tb - ta) / 2
            w = ease(s0, s0 + (tb - ta) / 2, t)
            if w <= 0:
                break
            p0, p1 = o + rot(y_prev) @ V(0.17 * d, 0, 0), o + rot(y1) @ V(0.17 * d, 0, 0)
            if w < 1:
                pos, anchor, yaw_f = lerp(p0, p1, w) + V(0, 0.25 * sin(pi * w), 0), None, lerp(y_prev, y1, w)
                break
            pos, anchor, yaw_f, y_prev = p1, j + 1, y1, y1
        out.append((pos, anchor, rot(yaw_f)))
    return tuple(out)


def env(t, a, b, c, d):
    return ease(a, b, t) * (1 - ease(c, d, t))


# ------------------------------------------------------------------ mapa do mundo (pista ao longo de z, viagem para -z)
STATION = V(13.0, 0.0, -12.0)
TABLE = V(0.0, crown(0), 50.0)      # mesa da disputa, no começo da rodovia
KM = V(-5.6, 0, -16.0)
TOLL = V(0.0, crown(0), -170.0)
ALONE = V(0.0, crown(0), -212.0)
ARCH_Z = 16.0
YARD = V(-24.0, 0.0, 18.0)
RIVER_Z = -90.0
ROCK_Z = -70.0


def ground_y(x, z):
    flat = np.exp(-((((x - YARD[0]) ** 2 + (z - YARD[2]) ** 2) / 16.0 ** 2) ** 2))  # quintal plano (pés e móveis em y=0)
    y = -0.02 + 0.05 * np.maximum(np.abs(x) - 12, 0) ** 1.1 * 0.25 * (1 - flat)
    river = np.exp(-(((z - RIVER_Z) / 7.0) ** 2))
    return y - 3.2 * river * (np.abs(x) > 4.8)


def world(m):
    xs = np.linspace(-90, 90, 121)
    zs = np.linspace(-260, 90, 176)
    X, Z = np.meshgrid(xs, zs)
    m.add(np.stack([X, ground_y(X, Z), Z], 2), 100)
    # rio: espelho d'água no fundo do vale
    wx = np.linspace(-90, 90, 30)
    wz = np.linspace(RIVER_Z - 9, RIVER_Z + 9, 6)
    WX, WZ = np.meshgrid(wx, wz)
    m.add(np.stack([WX, np.full_like(WX, -1.9), WZ], 2), 115, n=np.broadcast_to(V(0, 1, 0), WX.shape + (3,)).copy())
    for i in range(18):  # rodovia modular (Blender), módulos de 20 m; ponte sobre o rio
        z = 70 - 20 * i
        hero(m, "bridge" if abs(z - RIVER_Z) < 1 else "road_module", V(0, 0, z))
    hero(m, "rock_cut", V(0, 0, ROCK_Z))
    hero(m, "station", STATION, rot(np.pi / 2))
    B = rot(np.pi)  # placas fixas: frente para +z (quem vem pela pista)
    hero(m, "km_sign", KM, B)
    hero(m, "toll", TOLL)
    hero(m, "toll_ahead_sign", V(5.9, 0, -150.0), B)
    hero(m, "station_ahead_sign", V(5.4, 0, 22.0), B)
    hero(m, "table", TABLE)
    hero(m, "house", YARD + V(-4.0, 0, -4.0), rot(0.25))
    hero(m, "sofa", YARD + V(1.5, 0, -1.0), rot(0.4))
    # mata: árvores dos dois lados entre z -40 e -60, e espalhadas longe da pista
    rng = np.random.default_rng(11)
    for i in range(46):
        side = 1 if i % 2 else -1
        z = rng.uniform(-62, -38) if i < 26 else rng.uniform(-250, 80)
        x = side * (rng.uniform(7, 16) if i < 26 else rng.uniform(18, 60))
        if i >= 26 and (abs(x - STATION[0]) < 14 and abs(z - STATION[2]) < 16 or abs(z - YARD[2]) < 14 and abs(x - YARD[0]) < 12):
            continue
        hero(m, "tree", V(x, float(ground_y(x, z)), z), rot(rng.uniform(0, 6)), scale=rng.uniform(0.8, 1.4))
    # fundo 2D distante: morros pintados (desfocados pela lente)
    for i, (x, h, w) in enumerate([(-80, 30, 70), (-20, 22, 60), (40, 34, 80), (100, 26, 60)]):
        a = np.linspace(-1, 1, 30)
        top = h * (1 - a ** 2) ** 0.7 + 3 * np.sin(a * 7 + i)
        for zb in (-330.0, 150.0):
            P = np.stack([np.stack([x + a * w, np.zeros_like(a) - 2, np.full_like(a, zb)], 1),
                          np.stack([x + a * w, top, np.full_like(a, zb)], 1)])
            m.add(P, 118, n=np.broadcast_to(V(0, 0, 1 if zb < 0 else -1), P.shape).copy())


# ------------------------------------------------------------------ peças animadas
def ink_part(m, pos, size, k, R=np.eye(3), w=0.06, n=18, mm=12):
    """Bola com contorno de tinta (casca invertida k=3), no traço dos bonecos."""
    q = roundmesh(n, mm)
    p = (q * size) @ R.T + pos
    nr = unit(q / size) @ R.T
    m.add(p, k, n=nr, uv=q)
    if w > 0:
        m.add(p + w * nr, 3, n=nr)


def dog(m, t, o, yaw, s=1.0, guilty=0.0, happy=1.0):
    """Cachorro gigante sentado (~4,8 m), traço dos bonecos: cabeção, bochechas, olhos com brilho, sobrancelhas,
    orelhas caídas marrons, mancha no olho, coleira com plaquinha, patas com dedinhos, rabo abanando."""
    R = rot(yaw)

    def at(x, y, z):
        return o + R @ (V(x, y, z) * s)

    br = 0.035 * sin(2 * pi * t / 1.6)
    # corpo em pera, barriga clara, ancas e patas traseiras com sola
    ink_part(m, at(0, 1.45 + br, 0.0), np.array([1.2, 1.45, 1.2]) * s, 90, R)
    ink_part(m, at(0, 2.35 + br, 0.35), np.array([0.85, 0.75, 0.75]) * s, 90, R)              # ombros
    ink_part(m, at(0, 1.55 + br, 0.72), np.array([0.72, 1.0, 0.55]) * s, 91, R, w=0.0)        # barriga
    for sx in (-1, 1):
        ink_part(m, at(sx * 1.0, 0.62, -0.2), np.array([0.62, 0.6, 0.85]) * s, 90, R)          # ancas
        ink_part(m, at(sx * 1.2, 0.16, 0.55), np.array([0.34, 0.17, 0.55]) * s, 91, R, w=0.04)  # pé traseiro
        # pata da frente: braço comprido + mão redonda com três dedinhos
        top, low = at(sx * 0.55, 2.2 + br, 0.75), at(sx * 0.62, 0.35, 1.05)
        m.rod(top, low, 0.3 * s, 90, 0, 16)
        m.rod(top + R @ V(0, 0, -0.05 * s), low + R @ V(0, 0, -0.05 * s), 0.34 * s, 3, 0, 16)
        ink_part(m, at(sx * 0.64, 0.22, 1.2), np.array([0.38, 0.22, 0.42]) * s, 91, R, w=0.04)
        for d in (-1, 0, 1):
            p0 = at(sx * 0.64 + d * 0.12, 0.3, 1.55)
            m.rod(p0, p0 + R @ V(0, 0.12 * s, -0.08 * s), 0.018 * s, 80, 0, 6)
    hy = 3.75 + br - 0.4 * guilty
    nod = 0.1 * sin(2 * pi * t / 2.2) * happy - 0.42 * guilty
    tiltz = 0.12 * sin(2 * pi * t / 3.1) * happy
    H = R @ tilt(nod) @ np.array([[cos(tiltz), -sin(tiltz), 0], [sin(tiltz), cos(tiltz), 0], [0, 0, 1]])

    def head(x, y, z):
        return at(0, hy, 0.6) + H @ (V(x, y, z) * s)

    # coleira + plaquinha "TOTÓ" (dourada)
    ink_part(m, at(0, 2.95 + br, 0.42), np.array([0.82, 0.16, 0.7]) * s, 94, R, w=0.04)
    ink_part(m, at(0, 2.72 + br, 1.12), np.array([0.17, 0.17, 0.05]) * s, 95, R, w=0.03)
    ink_part(m, head(0, 0, 0), np.array([1.15, 1.0, 0.98]) * s, 90, H)                        # cabeção
    for sx in (-1, 1):
        ink_part(m, head(0.55 * sx, -0.42, 0.55), np.array([0.5, 0.38, 0.45]) * s, 91, H)      # bochechas
    ink_part(m, head(0, -0.3, 0.88), np.array([0.42, 0.32, 0.38]) * s, 91, H)                 # focinho
    ink_part(m, head(0, -0.08, 1.24), np.array([0.24, 0.17, 0.15]) * s, 80, H, w=0.03)        # nariz
    ink_part(m, head(0.07, -0.02, 1.36), np.array([0.06, 0.04, 0.03]) * s, 88, H, w=0.0)      # brilho do nariz
    ink_part(m, head(-0.45, 0.32, 0.62), np.array([0.36, 0.34, 0.2]) * s, 93, H, w=0.0)       # mancha no olho
    for sx in (-1, 1):
        ex = 0.4 * sx
        ink_part(m, head(ex, 0.3, 0.8), np.array([0.17, 0.21 - 0.06 * guilty, 0.08]) * s, 88, H, w=0.025)  # olho
        ink_part(m, head(ex + 0.02 * sx * guilty, 0.27 - 0.04 * guilty, 0.87), np.array([0.1, 0.13, 0.05]) * s, 80, H, w=0.0)
        ink_part(m, head(ex + 0.04, 0.33 - 0.04 * guilty, 0.91), np.array([0.035, 0.035, 0.02]) * s, 88, H, w=0.0)
        # sobrancelha: sobe no meio quando culpado
        b0 = head(ex - 0.13 * sx, 0.58 + 0.12 * guilty, 0.8)
        b1 = head(ex + 0.13 * sx, 0.58 - 0.05 * guilty, 0.8)
        m.rod(b0, b1, 0.035 * s, 80, 0, 8)
        ear = H @ rot(0.15 * sx) @ tilt(-0.25 + 1.2 * guilty + 0.15 * sin(2 * pi * t * 1.3) * happy)
        ink_part(m, head(1.0 * sx, 0.05 - 0.35 * guilty, -0.1), np.array([0.3, 0.85, 0.18]) * s, 93, ear, w=0.045)
    if happy > 0.2:
        ink_part(m, head(0, -0.62, 1.0), np.array([0.22, 0.12, 0.22]) * s, 89, H, w=0.03)      # boca aberta
        ink_part(m, head(0, -0.78, 1.1), np.array([0.16, 0.24, 0.07]) * s, 89, H, w=0.025)     # língua
    else:
        m.rod(head(-0.18, -0.58, 1.08), head(0.18, -0.6, 1.08), 0.025 * s, 80, 0, 8)
    wag = sin(2 * pi * t * 2.6) * (0.75 * happy + 0.1)
    prev = None
    for i in range(7):
        u = i / 6
        p = at(0.95 * u * sin(wag), 0.4 + 1.1 * u ** 1.3, -1.15 - 0.35 * u)
        ink_part(m, p, V(0.2, 0.2, 0.2) * s * (1.0 - 0.3 * u), 90 if i < 6 else 91, R, w=0.04)


def coin(m, p, R=np.eye(3)):
    m.rod(p - R @ V(0, 0.03, 0), p + R @ V(0, 0.03, 0), 0.2, 120, 0, 16)


def sheet(m, p, R, k=121, w=0.55, h=0.75):
    """Folha de conta: papel com linhas e carimbo vermelho."""
    m.box(p, (w, 0.012, h), k, 0, R)
    for i in range(3):
        m.box(p + R @ V(0, 0.008, 0.2 - 0.14 * i), (w * 0.7, 0.004, 0.035), 109, 0, R)
    m.box(p + R @ V(0.12, 0.009, -0.25), (0.18, 0.004, 0.1), 107, 0, R)


TRUCK_S, CAR_S = 1.35, 1.5   # escala dos veículos perto dos bonecos (~3,3 m)


def truck(m, t, o, yaw, color=123, speed=0.0):
    R = rot(yaw)
    S = TRUCK_S
    hero(m, "truck", o, R, scale=S, recolor={123: color})
    W = R @ tilt(-speed * t / (0.48 * S))
    for sx in (-1, 1):
        hero(m, "wheel", o + R @ V(sx * 1.0, 0.48, -2.6) * S, W, scale=S)
        for z in (1.8, 2.9):
            for x in (0.8, 1.15):
                hero(m, "wheel", o + R @ V(sx * x, 0.48, z) * S, W, scale=S)


def car(m, t, o, yaw, color=132, speed=0.0, bounce=0.0):
    R = rot(yaw)
    S = CAR_S
    lift = V(0, 0.02 * sin(t * 13.0 + bounce) * (speed > 0), 0)
    hero(m, "car", o + lift, R, scale=S, recolor={123: color})
    W = R @ tilt(-speed * t / (0.33 * S))
    for sx in (-1, 1):
        for z in (-1.3, 1.35):
            hero(m, "car_wheel", o + R @ V(sx * 0.8, 0.33, z) * S, W, scale=S)


def roller(m, t, o, yaw, speed=0.0):
    R = rot(yaw)
    hero(m, "roller_body", o, R)
    hero(m, "roller_drum", o + R @ V(0, 0.6, -1.1), R @ tilt(-speed * t / 0.6))


def excavator(m, t, o, yaw, dig=1.0):
    R = rot(yaw)
    hero(m, "excavator_base", o, R)
    a = 0.55 + dig * 0.28 * sin(2 * pi * t / 1.7)
    hero(m, "excavator_arm", o + R @ V(0.4, 1.5, -0.8), R @ tilt(-a))


def sign_pop(m, t, name, o, t0):
    s = pop(t, t0)
    if s > 0:
        hero(m, name, o, rot(np.pi), scale=s)


_STATIC = {}


def floor_at(x, z):
    """Altura da superfície fixa mais alta sob (x, z): raio para baixo no mundo estático (cacheado)."""
    key = (round(x, 2), round(z, 2))
    if key in _STATIC:
        return _STATIC[key]
    if "T" not in _STATIC:
        from engine.core import Mesh
        mm = Mesh()
        mm.eye = np.zeros(3)
        world(mm)
        v, i = mm.pack()
        _STATIC["T"] = np.asarray(v[:, :3], float)[np.asarray(i).reshape(-1, 3)]
    T3 = _STATIC["T"]
    near_ = np.all((T3[:, :, [0, 2]].min(1) <= (x, z)) & (T3[:, :, [0, 2]].max(1) >= (x, z)), axis=1)
    best = float(ground_y(x, z))
    for a, b, c in T3[near_]:
        e1, e2 = b - a, c - a
        det = e1[0] * e2[2] - e2[0] * e1[2]
        if abs(det) < 1e-12:
            continue
        u = ((x - a[0]) * e2[2] - e2[0] * (z - a[2])) / det
        w = (e1[0] * (z - a[2]) - (x - a[0]) * e1[2]) / det
        if u >= 0 and w >= 0 and u + w <= 1 and a[1] + u * e1[1] + w * e2[1] < 6:
            best = max(best, a[1] + u * e1[1] + w * e2[1])
    _STATIC[key] = best
    return best


def confetti(m, t, center, t0, n=90, span=7.0, avoid=()):
    """Confete de papel: cai girando (o desfoque de movimento da engine faz o rastro), nunca passa por uma pessoa
    (colunas `avoid` (x, z) com raio 0,8 ficam de fora da queda) e ASSENTA deitado no chão, sem sumir."""
    if t < t0:
        return
    rng = np.random.default_rng(21)
    ks = (107, 124, 132, 125, 119, 135)
    for i in range(n):
        x0, z0 = rng.uniform(-span, span, 2)
        v = rng.uniform(0.9, 1.6)
        ph = rng.uniform(0, 6)
        y0 = 7.5 + rng.uniform(0, 4)
        y = y0 - v * (t - t0) * 1.6
        px, pz = center[0] + x0, center[2] + z0
        if any((px - ax) ** 2 + (pz - az) ** 2 < 0.8 ** 2 + 0.6 for ax, az in avoid):
            continue
        fl = floor_at(px, pz) + 0.008
        if y <= fl + 0.3:  # pousou: para no lugar onde tocou o chão, deitado
            tl = t0 + (y0 - fl - 0.3) / (v * 1.6)
            p = V(px + 0.3 * sin(2.3 * tl + ph), fl, pz + 0.3 * cos(1.9 * tl + ph))
            m.box(p, (0.16, 0.012, 0.1), ks[i % len(ks)], 0, rot(3 * tl + ph))
            continue
        p = V(px + 0.3 * sin(2.3 * t + ph), center[1] + y, pz + 0.3 * cos(1.9 * t + ph))
        m.box(p, (0.16, 0.012, 0.1), ks[i % len(ks)], 0, rot(3 * t + ph) @ tilt(2.1 * t + ph))


def rain(m, t, eye, amount):
    if amount <= 0:
        return
    rng = np.random.default_rng(7)
    n = int(420 * amount)
    base = rng.uniform(-1, 1, (n, 3)) * V(9, 1, 9)
    vel = 14.0
    for i in range(n):
        y = (base[i, 1] * 4 + 6 - vel * t) % 9.0
        p = eye + V(base[i, 0], y - 3.0, base[i, 2] - 6.0)
        m.rod(p, p + V(0.03, -0.55, 0.0), 0.008, 136, 0, 4)


# ------------------------------------------------------------------ câmera: planos amarrados às palavras
POSTO_KEYS_BASE = ((3.2, 2.1, 8.0), (11.0, 2.0, -10.5), 44)  # ângulo do beat 9 (também beats 5 e 6)


def posto_keys(t0, t1, n=6):
    """Mesmo enquadramento nos beats 5, 6 e 9; deriva suave com saída e chegada amaciadas (sem tranco no check)."""
    e, a, f = POSTO_KEYS_BASE
    out = []
    for i in range(n + 1):
        u = i / n
        w = u * u * (3 - 2 * u)
        out.append((t0 + (t1 - t0) * u, (e[0] + 0.15 * w, e[1], e[2] - 0.1 * w), a, f))
    return out


def T(x):
    return tuple(float(v) for v in x)


SHOTS = []


def shot(name, start, keys, light="golden", shadow=((0, 0, 0), 22), sd=0.3, **k):
    SHOTS.append(Shot(name, start, [(t, T(e), T(a), f) for t, e, a, f in keys], light=light, shadow=shadow, sd=sd, **k))


tb = TABLE
# Regra de quadro: câmera baixa (~0,8 m), mirada perto da altura dela: pés na linha do horizonte (~0,6 da altura),
# acima da faixa da legenda (0,685); a rodovia fica no primeiro plano, embaixo.
# 1 gancho: a mesa da disputa; Rafael empurra o envelope em "perder" (1.21)
shot("gancho", 0.0, [(-0.4, tb + V(0.3, 0.8, 16.0), tb + V(0.0, 1.0, 0), 40),
                     (1.21, tb + V(0.15, 0.78, 15.0), tb + V(0.0, 0.98, 0), 40),
                     (2.8, tb + V(0.1, 0.78, 14.5), tb + V(0.0, 0.98, 0), 40)], shadow=(T(tb), 16))
# 2 a rodovia mais longa (3.85): planeio baixo descendo a pista
shot("rodovia", 2.62, [(2.62, V(-1.5, 1.2, 36.0), V(-0.5, 1.6, 10.0), 44),
                       (3.85, V(-2.2, 1.5, 22.0), V(-1.2, 1.4, -10.0), 46),
                       (5.6, V(-3.2, 1.7, 2.0), V(-5.0, 2.0, -16.0), 44)], shadow=((0, 0, 10), 30), rush=((2.62, 5.6),), sd=0.9)
# 3 km "2.314" (5.93) e "no meio do nada" (8.16): recua e sobe
shot("km", 5.6, [(5.3, V(-3.2, 1.7, 2.0), V(-5.0, 2.0, -16.0), 44),
                 (5.93, V(-3.6, 1.9, -6.0), V(-5.6, 2.35, -16.0), 40),
                 (7.11, V(-3.4, 2.0, -7.5), V(-5.6, 2.3, -16.0), 40),
                 (8.95, V(4.0, 4.5, -1.0), V(-5.0, 1.8, -18.0), 48)], shadow=(T(KM), 20))
# 4 "sozinho" (11.48): o rival isolado ao lado do contrato gigante; a câmera se afasta
al = ALONE
shot("sozinho", 8.95, [(8.95, al + V(0.8, 0.85, 11.5), al + V(0.5, 1.15, 0), 40),
                       (11.48, al + V(1.4, 1.0, 17.0), al + V(0.5, 1.15, 0), 42),
                       (12.5, al + V(1.8, 1.05, 19.0), al + V(0.5, 1.15, 0), 42)], shadow=(T(al), 18))
# 5 "pedágio" (12.76): cabine minúscula, moedas caindo; "ridículo" (14.77)
tl = TOLL
shot("pedagio", 12.5, [(12.5, tl + V(5.2, 0.75, 9.5), tl + V(0.7, 1.05, -0.8), 36),
                       (12.76, tl + V(4.9, 0.75, 8.8), tl + V(0.7, 1.05, -0.8), 36),
                       (15.7, tl + V(4.4, 0.75, 7.8), tl + V(0.7, 1.0, -0.9), 34)], shadow=(T(tl), 12))
# 6 o rival ri (16.30)
shot("riu", 15.7, [(15.7, tb + V(2.6, 0.72, 11.8), tb + V(1.5, 0.92, 0), 36),
                   (16.3, tb + V(2.5, 0.72, 11.0), tb + V(1.5, 0.92, 0), 36),
                   (17.5, tb + V(2.4, 0.72, 10.6), tb + V(1.5, 0.92, 0), 36)], shadow=(T(tb), 16))
# 7 close grande do rival por cima da mesa: "Medo de asfalto, campeão?" (17.61). A borda da mesa cobre a faixa da legenda.
shot("close", 17.5, [(17.5, tb + V(0.85, 1.2, 3.6), tb + V(0.95, 2.19, -1.0), 34),
                     (18.68, tb + V(0.9, 1.2, 3.3), tb + V(0.95, 2.19, -1.0), 33),
                     (19.78, tb + V(0.92, 1.2, 3.1), tb + V(0.95, 2.19, -1.0), 32)], shadow=(T(tb), 12), sd=0.9)
# 8 Rafael guarda a caneta (20.38) e sorri (21.36)
shot("caneta", 19.7, [(19.7, tb + V(-2.6, 0.72, 11.4), tb + V(-1.5, 0.85, 0), 36),
                      (20.38, tb + V(-2.5, 0.72, 10.8), tb + V(-1.5, 0.82, 0), 36),
                      (22.3, tb + V(-2.4, 0.72, 10.4), tb + V(-1.5, 0.74, 0), 35)], shadow=(T(tb), 16))
# 9 assinatura com flashes (22.78) e o beijo na planta (24.04)
shot("assina", 22.2, [(22.2, tb + V(1.6, 0.72, 12.6), tb + V(1.4, 0.92, 0), 40),
                      (22.78, tb + V(1.7, 0.72, 12.0), tb + V(1.5, 0.92, 0), 40),
                      (24.04, tb + V(2.0, 0.72, 11.0), tb + V(1.8, 0.92, 0), 38),
                      (26.4, tb + V(2.1, 0.72, 10.6), tb + V(1.8, 0.92, 0), 38)], shadow=(T(tb), 16), sd=0.6)
# 10 obra: travelling pela pista; mata (28.04), pedra (28.61), rio (29.37)
shot("obra", 26.2, [(26.2, V(-3.6, 1.6, -26.0), V(-1.0, 1.4, -48.0), 46),
                    (26.57, V(-3.6, 1.6, -28.0), V(-1.5, 1.4, -50.0), 46),
                    (28.04, V(-3.4, 1.7, -40.0), V(-3.0, 1.6, -52.0), 46),
                    (28.61, V(-2.8, 3.2, -56.0), V(1.0, 1.2, -72.0), 46),
                    (28.98, V(-2.0, 7.6, -64.0), V(-2.5, 0.2, -86.0), 46),  # sobe por cima da pedra (sem colar na rocha)
                    (29.37, V(-9.5, 6.4, -81.5), V(-1.0, -0.6, -94.0), 46),
                    (30.3, V(-11.0, 3.6, -83.0), V(-1.0, -0.6, -95.0), 46)], shadow=((0, 0, -60), 34),
     rush=((27.2, 30.1),))
# 11 placas (30.55) e o riso mais alto (31.38): ÂNGULO DO BEAT 9, posto apagado ao fundo
shot("placas", 30.1, posto_keys(30.1, 32.5), shadow=(T(STATION), 24))
# 12 inauguração (32.79): arco, caminhões cruzando (33.95), confete, aplausos
shot("inauguracao", 32.5, [(32.5, V(-3.8, 0.85, 36.0), V(0.4, 1.6, 14.0), 46),
                           (33.95, V(-3.6, 0.85, 34.5), V(0.4, 1.6, 14.0), 46),
                           (35.9, V(-3.5, 0.85, 33.5), V(0.4, 1.65, 14.0), 46)], shadow=((0, 0, 20), 24))
# 13 "Gritou" (35.99): ÂNGULO DO BEAT 9, posto apagado ao fundo
shot("gritou", 35.9, posto_keys(35.9, 38.4), shadow=(T(STATION), 24))
# 14 o cachorro gigante: "Você vê" (38.52), "cachorro" (40.23), "foto" (43.56)
yd = YARD
shot("cachorro", 38.4, [(38.4, yd + V(1.0, 1.0, 16.0), yd + V(0.0, 1.15, 0), 46),
                        (40.23, yd + V(0.8, 1.0, 14.5), yd + V(0.0, 1.15, 0), 46),
                        (44.1, yd + V(0.6, 1.0, 13.5), yd + V(0.0, 1.1, 0), 46)], shadow=(T(yd), 16))
# 15 comida (44.70), remédio (45.12), sofá rasgado; Rafael entrega o depósito (46.67)
shot("custos", 44.1, [(44.1, yd + V(5.5, 0.8, 11.5), yd + V(1.8, 0.85, 0), 44),
                      (45.12, yd + V(5.4, 0.8, 11.0), yd + V(2.2, 0.85, 0), 44),
                      (46.67, yd + V(7.3, 0.85, 12.0), yd + V(7.5, 0.9, 1.1), 44),
                      (48.7, yd + V(7.3, 0.85, 11.6), yd + V(7.5, 0.9, 1.1), 44)], shadow=(T(yd), 16))
# 16 chuva (49.02) e rachaduras (49.60) sob a mesa
shot("rachaduras", 48.6, [(48.6, tb + V(-1.5, 1.0, 9.0), tb + V(0.6, 0.8, 1.0), 42),
                          (49.6, tb + V(-1.3, 1.1, 8.0), tb + V(0.8, 0.75, 1.0), 42),
                          (50.8, tb + V(-1.1, 1.1, 7.4), tb + V(0.9, 0.8, 0.5), 42)], light="chuva", shadow=(T(tb), 16))
# 17 close grande da virada: contas cobrem a mesa (52.13) e o rival (52.66)
shot("contas", 50.7, [(50.7, tb + V(0.85, 1.2, 3.7), tb + V(0.95, 2.19, -1.0), 34),
                      (52.13, tb + V(0.9, 1.2, 3.3), tb + V(0.95, 2.19, -1.0), 33),
                      (53.5, tb + V(0.92, 1.2, 3.1), tb + V(0.95, 2.19, -1.0), 32)], light="chuva", shadow=(T(tb), 12))
# 18 tenta devolver (53.98); ninguém aceita (55.74)
shot("devolver", 53.4, [(53.4, tb + V(0.0, 0.9, 11.0), tb + V(0.0, 0.85, 0), 44),
                        (53.98, tb + V(0.05, 0.9, 10.6), tb + V(0.05, 0.85, 0), 44),
                        (56.6, tb + V(0.1, 0.9, 10.1), tb + V(0.0, 0.85, 0), 44)], light="chuva", shadow=(T(tb), 16))
# 19 revelação: ÂNGULO DO BEAT 9, posto aceso, fila de caminhões, Rafael na bomba; sino em "Rafael" (59.30)
shot("revelacao", 56.5, posto_keys(56.5, 60.2), shadow=(T(STATION), 24))

# ------------------------------------------------------------------ animação


def flash_at(t, times, width=0.07):
    return max([float(np.exp(-(((t - x) / width) ** 2))) for x in times] + [0.0])


def animate(m, t):
    s = m.shot
    eye = m.eye
    uni = dict(crack=0.0, stationOn=0.0, rainy=0.0, pool=np.array([STATION[0], STATION[2], 3.1, 4.6], "f4"))
    flash, burst = 0.0, V(0, 0, 0)
    tbx = TABLE
    rf_o = tbx + V(-1.95, 0, 0.35)
    rv_o = tbx + V(1.95, 0, 0.35)
    RFY, RVY = 0.75, -0.75  # três-quartos para a câmera, virados um para o outro

    if s == "gancho":
        u = ease(1.02, 1.36, t)
        env_p = tbx + V(lerp(-1.25, 0.95, u), 1.72, 0.2)
        hero(m, "envelope", env_p, rot(0.1))
        hand = env_p + V(-0.25, 0.08, 0) if t < 1.5 else rf_o + V(0.55, 1.75, 0.2)
        pose(m, t, rafael, rf_o, RFY, id="rf_g", expression="smile",
             hands=[None, hand], nod=0.05, lean=0.08 * env(t, 0.9, 1.2, 1.4, 1.8))
        pose(m, t, rival, rv_o, RVY, id="rv_g", expression="surprised" if t > 1.3 else "smile",
             hands=[tbx + V(2.75, 2.0, -0.7), None], turn=0.2 * ease(1.2, 1.6, t))
        hero(m, "contract", tbx + V(3.1, 0, -1.0), rot(-0.4))
    elif s in ("riu", "close", "caneta", "assina"):
        laugh = env(t, 16.2, 16.4, 17.3, 17.6)
        talk = env(t, 17.55, 17.7, 19.4, 19.7)
        hero(m, "contract", tbx + V(3.1, 0, -1.0), rot(-0.4))
        # caneta: sobre a mesa até "guardou" (20.38), depois no bolso do colete
        pen_u = ease(20.18, 20.5, t)
        pen = lerp(tbx + V(-1.2, 1.64, 0.25), rf_o + V(0.18, 2.05, 0.38), pen_u)
        if s != "assina":
            m.rod(pen, pen + V(0.22 * (1 - pen_u), 0.18 * pen_u, 0), 0.025, 109, 0, 8)
        grip_pen = 0.083 + 0.025 - 0.02  # mão por cima da caneta, dedos encostados (sem entrar na mesa)
        pd = V(0.22 * (1 - pen_u), 0.18 * pen_u, 0)
        pdn = pd / np.linalg.norm(pd)
        on_pen = pen + pd / 2 + V(-pdn[1], pdn[0], 0) * grip_pen  # mão no meio da caneta, do lado de fora dela
        rest_h = rf_o + V(0.55, 1.75, 0.3)
        # solta a caneta no bolso: primeiro sobe reto acima da ponta dela, depois volta ao lado do corpo
        lift = on_pen + V(0, 0.3 * ease(20.5, 20.66, t), 0)
        side = V(rest_h[0], lift[1], rest_h[2])  # afasta na altura de cima, e só então desce ao lado do corpo
        if t < 20.5:
            rf_hand = lerp(rest_h, on_pen, ease(19.9, 20.17, t))
        elif t < 20.8:
            rf_hand = lerp(lift, side, ease(20.66, 20.8, t))
        else:
            rf_hand = lerp(side, rest_h, ease(20.8, 21.0, t))
        pose(m, t, rafael, rf_o, RFY, id="rf_m", expression="smile" if t > 21.2 or t < 19.0 else "neutral",
             hands=[None, rf_hand], nod=-0.05 + 0.1 * env(t, 21.2, 21.4, 21.9, 22.2))
        sign_u = env(t, 22.6, 22.78, 23.3, 23.6)
        kiss = env(t, 23.8, 24.04, 24.6, 24.9)
        trophy = ease(25.0, 25.4, t)
        # planta: segurada pelas bordas, À FRENTE do corpo (nunca dentro dele); deitada acima da mesa, de pé no
        # beijo (encosta no rosto) e erguida acima da cabeça no troféu
        R_rv = rot(RVY)
        fwd_rv, lat_rv = R_rv @ V(0, 0, 1), R_rv @ V(1, 0, 0)
        up_ = max(kiss, trophy)
        bp = (rv_o + fwd_rv * lerp(0.95, lerp(0.62, 0.5, trophy), up_)
              + V(0, lerp(1.9, lerp(2.7, 3.85, trophy), up_), 0))
        R_bp = R_rv @ tilt(-pi / 2 * up_)
        if s == "assina" and t > 23.6:
            hero(m, "blueprint", bp, R_bp)
        hands = [rv_o + V(-0.7, 1.7 + 0.45 * laugh * abs(sin(9 * t)), 0.3), rv_o + V(0.6, 1.9 + 0.4 * laugh, 0.2)]
        if talk > 0:
            hands[0] = rv_o + V(-0.8, 2.1 + 0.15 * sin(7 * t), 0.5)
        if sign_u > 0:
            hands[1] = lerp(hands[1], tbx + V(2.85, 1.6 + 0.2 * sin(14 * t), -0.8), sign_u)
            pen2 = hands[1] + V(0, 0.1, 0)
            m.rod(pen2, pen2 + V(0.05, 0.25, 0.05), 0.025, 120, 0, 8)
        if s == "assina" and t > 23.6:  # pinça as laterais: esquerda na borda da folha, direita no rolo (r 0,05)
            roll = bp + R_bp @ V(0.52, 0.04, 0.0)
            hands = [bp - lat_rv * (0.5 + 0.083 - 0.02), roll + lat_rv * (0.05 + 0.083 - 0.02)]
        rvo, rvy, lean0 = (tbx + V(1.0, 0, -1.2), -0.15, 0.12) if s == "close" else (rv_o, RVY, 0.0)
        if s == "close":
            hands = [rvo + V(-0.7, 1.8, 0.9), rvo + V(0.55, 2.2 + 0.2 * sin(7 * t), 0.9)]
        pose(m, t, rival, rvo, rvy, id="rv_m" if s != "close" else "rv_cl",
             expression="squint" if laugh > 0.3 else ("determined" if talk > 0.3 else "smile"),
             hands=hands, nod=-0.25 * laugh * abs(sin(8 * t)) + 0.1 * talk, lean=lean0 - 0.1 * laugh + 0.08 * talk,
             turn=-0.25 * talk)
        if s == "assina":
            flash = flash_at(t, (22.82, 23.12, 23.5, 24.1, 25.42))
            burst = tbx + V(1.0, 3.0, 4.5)
            for x in (-0.6, 4.6):
                pose(m, t, guest if x < 0 else fur, tbx + V(x, 0, 3.4), pi - 0.3 * np.sign(x - 2), id=f"foto{x}",
                     hands=[tbx + V(x - 0.25, 2.55, 3.0), tbx + V(x + 0.25, 2.55, 3.0)], expression="smile")
    elif s == "sozinho":
        hero(m, "contract", ALONE + V(1.6, 0, -0.4), rot(-0.2), scale=1.35)
        pose(m, t, rival, ALONE + V(-0.4, 0, 0), 0.25, id="rv_s", expression="smile",
             hands=[None, ALONE + V(0.9, 2.2, -0.2)], turn=0.3 * ease(10.8, 11.5, t))
    elif s == "pedagio":
        box = TOLL + V(0.85, 1.15, -1.1)
        for i, t0 in enumerate((12.66, 12.82, 12.98, 14.77)):
            if t > t0 - 0.6:
                y = max(0.0, 1.4 - 4.9 * max(0.0, t - t0 + 0.6) ** 2)
                if y > 0:
                    coin(m, box + V(0.02 * i, 0.25 + y, 0.0), rot(i) @ tilt(0.3 + 4 * t))
        m.box(TOLL + V(0.85, 1.75, -1.1), (0.7, 0.02, 0.35), 125)
    elif s == "rodovia":
        for i, (x, z0, v, yaw, c) in enumerate(((-1.75, -60.0, 16.0, pi, 107), (1.75, 8.0, -14.0, 0.0, 134),
                                                (-1.75, -95.0, 16.0, pi, 132))):
            car(m, t, V(x, crown(x), z0 + v * (t - 2.62)), yaw, c, speed=abs(v), bounce=i)
    elif s == "obra":
        excavator(m, t, V(-6.5, float(ground_y(-6.5, -50)), -50.0), -0.7)
        roller(m, t, V(1.8, crown(1.8), -64.0 - 1.2 * (t - 26.2)), 0.0, speed=1.2)
        roller(m, t, V(-1.7, 0.17, -84.0 - 1.0 * (t - 26.2)), 0.0, speed=1.0)
        truck(m, t, V(1.8, crown(1.8), -100.0 - 3.0 * (t - 26.2)), 0.0, 133, speed=3.0)
    elif s in ("placas", "gritou"):
        sign_pop(m, t, "speed_sign", V(5.9, 0, -6.1), 30.55 if s == "placas" else -1)
        sign_pop(m, t, "km_sign", V(4.98, 0, -1.32), 30.75 if s == "placas" else -1)
        if s == "placas":
            roller(m, t, V(1.8, crown(1.8), 4.0 - 2.0 * (t - 30.1)), 0.0, speed=2.0)
            laugh = env(t, 31.2, 31.38, 32.2, 32.5)
            o = V(8.7, 0.08, -9.2)  # em cima da laje de concreto do posto
            pose(m, t, rival, o, 0.4, id="rv_p", expression="squint" if laugh > 0.3 else "smile",
                 hands=[o + V(-0.6, 1.8 + 0.6 * laugh, 0.3), o + V(0.6, 1.9 + 0.6 * laugh, 0.1)],
                 nod=-0.3 * laugh * abs(sin(9 * t)))
        else:
            shout = env(t, 35.9, 35.99, 37.6, 38.0)
            o = V(8.7, 0.08, -9.2)
            pose(m, t, rival, o, 0.4, id="rv_gr", expression="surprised" if shout > 0.3 else "smile",
                 hands=[o + V(-0.4, 2.9 * shout + 1.7 * (1 - shout), 0.4), o + V(0.6, 3.0 * shout + 1.8 * (1 - shout), 0.2)],
                 lean=-0.12 * shout, nod=0.2 * shout)
            confetti(m, t, V(8.7, 0, -9.2), 35.3, n=70, span=5.0, avoid=((8.7, -9.2),))
            for i, z in enumerate((-12.0, -24.0)):
                truck(m, t, V(1.75, crown(1.75), z + 1.5 * (t - 35.9)), np.pi, (132, 134)[i], speed=1.5)
    elif s == "inauguracao":
        hero(m, "arch", V(0, 0, ARCH_Z))
        confetti(m, t, V(0, 0, ARCH_Z + 3), 32.8, n=110, span=6.0,
                 avoid=((-6.2, 20.0), (-7.5, 17.0), (6.4, 19.0), (7.4, 22.0), (-5.65, 24.0)))
        for i, z0 in enumerate((-8.0, -20.0, -32.0)):
            z = z0 + 13.0 * max(0.0, t - 32.3)
            truck(m, t, V(1.75, crown(1.75), z), np.pi, (123, 132, 133)[i], speed=13.0)
        for i, (x, z) in enumerate(((-6.2, 20.0), (-7.5, 17.0), (6.4, 19.0), (7.4, 22.0))):
            spec = (guest, fur, clerk, guest)[i]
            clap = abs(sin(2 * pi * (t * 2.2 + 0.3 * i)))
            o = V(x, float(ground_y(x, z)), z)
            pose(m, t, spec, o, (pi / 2 if x < 0 else -pi / 2) + 0.4 * np.sign(-x), id=f"pub{i}", expression="smile",
                 hands=[o + V(-0.12 * clap - 0.05, 2.0, 0.45), o + V(0.12 * clap + 0.05, 2.0, 0.45)])
        for i, z0 in enumerate((-42.0, -50.0)):
            z = z0 + 13.0 * max(0.0, t - 32.3)
            car(m, t, V(1.75, crown(1.75), z), pi, (107, 122)[i], speed=13.0, bounce=i)
        o = V(-5.65, float(ground_y(-5.65, 24.0)), 24.0)  # fora da rampa do acostamento (x > -5,0)
        pose(m, t, rival, o, 2.4, id="rv_i", expression="smile", hands=[o + V(-0.5, 2.9, 0.2), o + V(0.5, 3.0, 0.2)])
    elif s in ("cachorro", "custos"):
        dsc = pop(t, 40.1, 0.45) if s == "cachorro" else 1.0
        guilty = ease(44.6, 45.4, t)
        if dsc > 0:
            dog(m, t, YARD + V(-1.5, 0, 0.5), 0.35, s=dsc, guilty=guilty, happy=1 - guilty)
        rv = YARD + V(2.2, 0, 2.2)
        photo = flash_at(t, (42.2, 43.56, 43.9))
        pose(m, t, rival, rv, -0.6, id="rv_c", expression="smile" if t < 44.4 else "sad",
             hands=[YARD + V(0.5, 2.2, 1.6), None] if t < 44.4 else None)
        if s == "cachorro":
            flash, burst = photo, YARD + V(3.0, 2.6, 7.0)
            for i, x in enumerate((-4.5, 4.8)):
                o = YARD + V(x, 0, 6.5)
                pose(m, t, guest if i == 0 else fur, o, pi + 0.4 * np.sign(x), id=f"fc{i}", expression="smile",
                     hands=[o + V(-0.25, 2.55, -0.4), o + V(0.25, 2.55, -0.4)])
        else:
            bs = pop(t, 44.62)
            if bs > 0:
                hero(m, "bowl", YARD + V(3.0, 0, 3.6), rot(-0.3), scale=1.6 * bs)
            ms = pop(t, 45.05)
            if ms > 0:
                hero(m, "medicine", YARD + V(4.4, 0, 3.0), rot(0.4), scale=2.0 * ms)
            o = YARD + V(6.6, 0, 1.6)
            give = env(t, 46.3, 46.67, 47.4, 47.8)
            cl = YARD + V(8.4, 0, 0.6)
            env_p = lerp(o + V(0.5, 1.75, 0.3), cl + V(-0.55, 1.75, 0.3), ease(46.4, 46.8, t))
            if t < 47.6:
                hero(m, "envelope", env_p, rot(1.2) @ tilt(pi / 2), scale=1.2)
            pose(m, t, rafael, o, pi / 2 - 0.5, id="rf_c", expression="smile",
                 hands=[None, env_p + V(-0.1, 0, 0) if t < 46.8 else o + V(0.45, 1.55, 0.2)], lean=0.08 * give)
            pose(m, t, clerk, cl, -pi / 2 - 0.4, id="cl_c", expression="surprised" if t > 46.8 else "neutral",
                 hands=[env_p + V(0.1, 0, 0) if t > 46.6 else None, None])
    elif s in ("rachaduras", "contas", "devolver"):
        rainy = ease(48.6, 49.2, t)
        uni["rainy"] = rainy
        uni["crack"] = ease(49.35, 50.3, t)
        rain(m, t, eye, rainy)
        hero(m, "contract", tbx + V(3.1, 0, -1.0), rot(-0.4))
        # contas caindo e empilhando na mesa e no rival
        rng = np.random.default_rng(31)
        for i in range(70):
            t0 = 50.75 + 0.022 * i if i < 30 else 52.45 + 0.02 * (i - 30)
            if t < t0:
                continue
            fall = max(0.0, 1.0 - (t - t0) / 0.5)
            # cada folha pousa por cima das anteriores (espaçamento maior que a inclinação: uma não entra na outra)
            if i < 30:  # pilha na mesa (cobre a faixa da legenda no close)
                p = tbx + V(rng.uniform(-1.3, 1.3), 1.625 + 0.02 * i + 5.0 * fall, rng.uniform(-0.4, 0.4) + 0.2)
            else:  # montanha de contas NA MESA, à frente do rival (sobe até o peito dele, sem atravessá-lo)
                p = tbx + V(rng.uniform(0.75, 1.25), 1.7 + 0.034 * (i - 30) + 5.0 * fall, -0.08 + rng.uniform(-0.06, 0.06))
            sheet(m, p, rot(rng.uniform(0, 6)) @ tilt(0.025 * rng.standard_normal() + 3 * fall), w=0.42, h=0.58)
        offer = env(t, 53.7, 53.98, 55.9, 56.4)
        sad = t > 50.7
        hands = [rv_o + V(-0.6, 1.7, 0.4), rv_o + V(0.6, 1.8, 0.3)]
        if s == "contas":
            hands = [rv_o + V(-0.55, 2.4 + 0.2 * sin(10 * t), 0.5), rv_o + V(0.55, 2.5 + 0.2 * cos(10 * t), 0.5)]
        if offer > 0:
            hands = [lerp(hands[0], rv_o + V(-1.1, 2.0, 0.6), offer), lerp(hands[1], rv_o + V(-1.1, 2.0, 0.2), offer)]
            hero(m, "contract", rv_o + V(-1.3, 0.55 * offer, 0.5), rot(-pi / 2 + 0.2), scale=0.6)
        if s == "contas":
            rvo = tbx + V(1.0, 0, -1.2)
            hands = [rvo + V(-0.8, 2.9 + 0.2 * sin(10 * t), 0.25), rvo + V(0.8, 3.0 + 0.2 * cos(10 * t), 0.25)]
            pose(m, t, rival, rvo, -0.15, id="rv_rc", expression="sad", hands=hands, nod=0.15, lean=-0.05)
        else:
            pose(m, t, rival, rv_o, RVY, id="rv_r", expression="sad" if sad else "surprised", hands=hands)
        no = env(t, 54.8, 55.2, 56.6, 57.0)
        if s != "contas":
            rest = tbx + V(-1.42, 1.61 + 0.075, 0.42)  # palma em cima do tampo (topo 1,61)
            free = rf_o + rot(RFY + 1.2 * no) @ V(-0.5, 1.5, 0.1)
            pose(m, t, rafael, rf_o, RFY + 1.2 * no, id="rf_r", expression="smile",
                 feet=pivot_feet(t, rf_o, RFY, ((54.8, 55.2, RFY + 1.2), (56.6, 57.0, RFY))),
                 hands=[None, lerp(rest, free, ease(54.6, 54.9, t))],
                 turn=0.35 * sin(9 * t) * env(t, 55.4, 55.6, 56.0, 56.3))
        if s == "devolver":
            o = tbx + V(-0.4, 0, -2.2)
            pose(m, t, clerk, o, 0.2 - 1.6 * no, id="cl_r", expression="squint",
                 feet=pivot_feet(t, o, 0.2, ((54.8, 55.2, 0.2 - 1.6), (56.6, 57.0, 0.2))),
                 turn=0.4 * sin(9 * t) * env(t, 55.4, 55.6, 56.0, 56.3))
    elif s == "revelacao":
        on = ease(56.6, 57.2, t)
        uni["stationOn"] = on
        for i, z in enumerate((-6.0, -19.0, -32.0)):  # fila na pista (longe da câmera)
            truck(m, t, V(1.75, crown(1.75), z), 0.0, (132, 133, 123)[i])
        truck(m, t, STATION + V(2.0, 0.08, 0.2), 0.0, 134)
        o = STATION + V(-0.9, 0.08, -1.4)
        nozzle = STATION + V(-1.0, 1.35, -0.3)
        pose(m, t, rafael, o, -0.9, id="rf_v", expression="smile", hands=[None, nozzle],
             nod=-0.12 * env(t, 59.1, 59.3, 59.8, 60.1))

    feet = np.zeros((16, 3), "f4")
    fp = [p for sl in m.soles[:8] for p in sl]
    if fp:
        feet[: len(fp)] = np.array(fp)
    uni.update(feet=feet, nfeet=len(fp) // 2)
    m.uniforms.update(uni)
    if flash > 0.01:
        m.uniforms.update(flash=0.3 * flash, burst=tuple(burst))


CONTACT_IGNORE_K = {136}  # fios de chuva: partícula, não corpo (tools/check_contact.py)

scene = Scene(60.2, SHOTS, world, animate, cast=CAST, shader=(HERE / "look.glsl").read_text(), music=0)
