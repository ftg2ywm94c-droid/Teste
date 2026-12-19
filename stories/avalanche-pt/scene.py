"""Avalanche PT · sequência do carro ("Pensa na neve no teto do seu carro ... cai tudo no para-brisa").

Teste: só a sequência do carro. Tempo da cena t = tempo da narração T - OFF (audio_start).
Palavras (narração Luciano, travadas): Pensa 15.5 · carro 17.1 · Tirando 18.0 · punhado 19.4 ·
Deixando 20.5 · freada 22.2 · cai 23.1 · para-brisa 23.7 · "O canhão" 24.8.

Mundo: o mesmo da referência (examples/avalanche): vila, desfiladeiro, montanhas, luz alpine, slope.glsl.
O carro anda em +Z pela faixa livre entre o desfiladeiro e as casas (x = -22.5).
"""

from math import cos, pi, sin
from pathlib import Path

import numpy as np

import examples.avalanche.scene as A
from engine.camera import Shot
from engine.characters import pose
from engine.characters.presets import driver
from engine.core import V, ease, lerp, rot, tilt, up
from engine.effects import slab
from engine.scene import Scene

OFF = 15.3
END = 24.75
B = A.base
ROAD_X = -22.5

# ---------------------------------------------------------------- narration times (seconds)
T_PENSA, T_CARRO, T_TIRANDO, T_PUNHADO = 15.5, 17.1, 18.0, 19.4
T_DEIXANDO, T_FREADA, T_CAI, T_PARABRISA = 20.5, 22.2, 23.1, 23.7
CUT_PUNHADO, CUT_BLOCO, CUT_FREIO, CUT_PARABRISA = 17.95, 20.45, 22.1, 23.0

# ---------------------------------------------------------------- car kinematics
DRIVE_V = 6.0


def drive_z(T):
    """Shot 1: the car drives along the road."""
    return 60.0 + DRIVE_V * (T - OFF)


_grid = np.linspace(CUT_BLOCO - 1, END + 1, 2400)


def _speed(T):
    go = ease(20.85, 21.85, T) * 5.2
    stop = ease(T_FREADA - 0.02, T_CAI + 0.05, T)
    return go * (1 - stop) ** 1.6


_v = np.array([_speed(T) for T in _grid])
_z = np.concatenate(([0.0], np.cumsum((_v[1:] + _v[:-1]) / 2 * np.diff(_grid))))


def block_z(T):
    """Shots 3-5: from the parked spot, accelerates, brakes hard on "freada"."""
    return 63.0 + float(np.interp(T, _grid, _z))


def block_v(T):
    return float(np.interp(T, _grid, _v))


# ---------------------------------------------------------------- car model (local: +Z forward, +X = driver side)
SILL, ROOF = 1.25, 2.45
WS_LO, WS_HI = 0.85, 0.42  # windshield: z at the sill and at the roof (it leans back)


def car(m, o, R, pitch=0.0, wheel_turn=0.0, roof_snow=0.0, cabin=True):
    """Closed miniature car: body, cabin with roof, pillars, framed windshield and side windows, wipers,
    mirrors, lights, bumpers and wheels. Glass is suggested by white glints so the driver stays visible."""
    P = R @ tilt(pitch)

    def at(x, y, z):
        return o + P @ V(x, y, z)

    def box(x, y, z, w, h, d, k, c=0, Q=None):
        m.box(at(x, y, z), (w, h, d), k, c, P if Q is None else P @ Q)

    def bar(a, b, r, k, c=0):
        m.rod(at(*a), at(*b), r, k, c, 10)

    # body
    box(0, 0.8, 0.0, 2.3, 0.95, 4.4, 32)
    box(0, 0.64, 2.3, 2.2, 0.62, 0.28, 32)
    box(0, 0.64, -2.3, 2.2, 0.62, 0.28, 32)
    box(0, SILL + 0.02, 1.62, 2.22, 0.06, 1.5, 32, 0.4)  # hood
    box(0, SILL + 0.02, -1.75, 2.22, 0.06, 1.2, 32, 0.4)  # trunk lid
    box(0, 0.98, 0, 2.34, 0.1, 4.42, 31)  # cream stripe
    for z in (2.52, -2.52):
        box(0, 0.42, z, 2.4, 0.24, 0.2, 31)  # bumpers
    for side in (-1, 1):  # door seams and handles
        box(1.155 * side, 0.85, 0.2, 0.02, 0.8, 0.04, 35)
        box(1.155 * side, 0.85, -1.15, 0.02, 0.8, 0.04, 35)
        box(1.17 * side, 1.08, -0.15, 0.04, 0.06, 0.28, 48)
    # fenders + wheels
    for x in (-1, 1):
        for z in (1.45, -1.45):
            m.ball(at(1.02 * x, 0.64, z), (0.3, 0.55, 0.75), 32, n=14, R=P)
            m.ball(at(1.08 * x, 0.46, z), (0.24, 0.46, 0.46), 8, n=16, R=P)
            m.ball(at(1.27 * x, 0.46, z), (0.06, 0.22, 0.22), 48, n=10, R=P)
            for j in range(4):
                a = wheel_turn + j * pi / 2
                bar((1.3 * x, 0.46, z), (1.3 * x, 0.46 + 0.2 * cos(a), z + 0.2 * sin(a)), 0.025, 31)
    # lights and grille
    for x in (-0.72, 0.72):
        m.ball(at(x, 0.88, 2.45), (0.25, 0.22, 0.08), 46, n=12, R=P)
        m.ball(at(x, 0.88, 2.47), (0.29, 0.26, 0.05), 48, n=12, R=P)
        m.ball(at(x, 0.86, -2.45), (0.2, 0.14, 0.06), 34, n=10, R=P)
    box(0, 0.74, 2.46, 0.86, 0.32, 0.05, 48)
    for i in range(5):
        box(-0.32 + 0.16 * i, 0.74, 2.49, 0.04, 0.28, 0.03, 35)
    if not cabin:
        return at
    # cabin: thick pillars, roof, windshield frame, side window frames, rear window
    for x in (-1.0, 1.0):
        bar((x, SILL, WS_LO), (x * 0.95, ROOF, WS_HI), 0.11, 32)  # A pillars
        bar((x, SILL, -0.3), (x * 0.95, ROOF, -0.3), 0.09, 32)  # B pillars
        bar((x, SILL, -1.2), (x * 0.95, ROOF, -1.05), 0.12, 32)  # C pillars
        bar((x * 0.97, ROOF - 0.04, WS_HI), (x * 0.97, ROOF - 0.04, -1.05), 0.07, 32)  # roof rails
        bar((x * 1.01, SILL + 0.03, WS_LO), (x * 1.01, SILL + 0.03, -1.2), 0.05, 31)  # window sills
        box(x * 1.12, SILL + 0.25, WS_LO + 0.05, 0.22, 0.14, 0.12, 32)  # mirrors
        box(x * 1.2, SILL + 0.25, WS_LO + 0.05, 0.04, 0.12, 0.1, 13)
    box(0, ROOF + 0.07, -0.31, 2.06, 0.14, 1.6, 32)  # roof
    bar((-0.98, ROOF - 0.02, WS_HI), (0.98, ROOF - 0.02, WS_HI), 0.07, 32)  # windshield header
    bar((-0.99, SILL + 0.06, WS_LO), (0.99, SILL + 0.06, WS_LO), 0.06, 31)  # windshield base
    for x, a in ((-0.35, 0.5), (0.45, 0.42)):  # wipers resting at the base
        bar((x, SILL + 0.1, WS_LO + 0.02), (x - 0.6 * cos(a), SILL + 0.1 + 0.55 * sin(a), WS_LO - 0.2 * sin(a)), 0.02, 35)
    for gx, gy in ((-0.55, 0.0), (-0.38, 0.15), (0.62, 0.55)):  # glass glints on the windshield
        q0 = V(gx, SILL + 0.35 + gy, lerp(WS_LO, WS_HI, (0.35 + gy) / (ROOF - SILL)))
        q1 = V(gx + 0.28, SILL + 0.75 + gy, lerp(WS_LO, WS_HI, (0.75 + gy) / (ROOF - SILL)))
        if q1[1] < ROOF - 0.08:
            m.rod(at(*q0), at(*q1), 0.022, 13, 0, 6)
    for x in (-1.0, 1.0):  # side-window glints
        m.rod(at(x * 1.0, SILL + 0.3, 0.3), at(x * 0.98, SILL + 0.7, 0.05), 0.02, 13, 0, 6)
    box(0, (SILL + ROOF) / 2, -1.14, 1.9, ROOF - SILL - 0.05, 0.08, 35, 0.4)  # rear window (dark glass)
    box(0, SILL + 0.14, 0.7, 2.0, 0.3, 0.34, 35)  # dashboard
    bar((0.5, SILL + 0.2, 0.55), (0.5, SILL + 0.4, 0.34), 0.04, 8)
    m.ball(at(0.5, SILL + 0.43, 0.32), (0.25, 0.25, 0.06), 8, n=14, R=P @ tilt(-0.7))
    box(0.5, SILL + 0.25, -0.85, 0.8, 1.0, 0.2, 35)  # seat back
    if roof_snow > 0:
        box(0, ROOF + 0.14 + roof_snow / 2, -0.3, 1.98, roof_snow, 1.55, 13)
    return at


def seated_driver(m, t, at, P, look=0.0, expression=None, key="dr"):
    """Seated low: head centre 1.70, top ~2.25, below the roof (2.45); feet swing (the car moves)."""
    o = at(0.5, -1.16, -0.35)
    feet = ((at(0.3, -1.16, 0.1), None), (at(0.7, -1.16, 0.1), None))
    hands = (at(0.3, SILL + 0.43, 0.32), at(0.7, SILL + 0.43, 0.32))
    yaw = float(np.arctan2(P[0, 2], P[2, 2]))
    return pose(m, t, driver, o, yaw=yaw, turn=look, feet=feet, hands=hands, id=key, expression=expression)


PLATES = [  # (z on the roof, final centre, final pitch, final depth): front -> hood, middle -> windshield, back -> roof edge
    (0.27, (0.0, SILL + 0.27, 1.72), 0.10, 0.72),
    (-0.31, (0.0, 1.93, 0.86), 1.22, 1.15),
    (-0.89, (0.0, ROOF + 0.36, WS_HI + 0.05), 0.45, 0.62),
]
PLATE_T = 0.42  # thickness of the snow layer


def snow_plate(m, c, R, w=2.0, h=PLATE_T, d=0.58):
    """A flat white plate of packed snow (local y = thickness, z = along the car) with a pillowy top."""
    m.box(c, V(w * 0.96, h * 0.8, d * 0.92), 24, 0.15, R)
    n = max(2, int(round(d / 0.3)))
    for x in (-0.66, 0.0, 0.66):
        for j in range(n):
            z = (j + 0.5) / n * d - d / 2
            m.ball(c + R @ V(x, h * 0.3, z), V(0.4, h * 0.42, d / n * 0.62), 13, n=12, m=6, R=R)


def plate_state(k, T):
    z0, end, pend, dend = PLATES[k]
    s = ease(T_CAI - 0.08 + 0.09 * k, T_PARABRISA + 0.02 + 0.07 * k, T)
    start = V(0.0, ROOF + 0.14 + PLATE_T / 2, z0)
    c = lerp(start, V(*end), s) + V(0, 0.3 * sin(pi * s), 0)
    return c, pend * s, lerp(0.58, dend, s)


def snow_block(m, c, R, s=1.0):
    """The week of snow on the roof: three white plates side by side (centre c is the roof middle)."""
    for z0, _, _, _ in PLATES:
        snow_plate(m, c + R @ V(0, 0, z0 + 0.25), R)


# ---------------------------------------------------------------- the road
def road(m):
    m.box(V(ROAD_X, B + 0.025, 76), (4.6, 0.05, 32), 25, 0.15)
    for x in (-1.2, 1.2):
        m.box(V(ROAD_X + x, B + 0.055, 76), (0.42, 0.02, 32), 24, 0.6)
    for i, z in enumerate(np.arange(62, 92, 3.1)):
        for side in (-1, 1):
            c = V(ROAD_X + side * 2.75, B + 0.25, z + 0.7 * sin(i * 2.3))
            m.ball(c, (0.55, 0.32 + 0.08 * sin(i), 0.75), 24, n=10, m=6)


def world(m):
    A.world_mesh(m)
    road(m)


# ---------------------------------------------------------------- shots
def chase_keys():
    keys = []
    for T in np.arange(OFF - 0.3, CUT_PUNHADO + 0.35, 0.15):
        z = drive_z(T)
        u = ease(16.2, 17.6, T)
        side = lerp(V(-6.8, 1.6, -2.6), V(-2.8, 6.4, -4.6), u)
        eye = V(ROAD_X, B, z) + side
        aim = V(ROAD_X + lerp(-0.2, 0, u), B + lerp(1.6, 2.2, u), z + lerp(0.9, 0.9, u))
        keys.append((T - OFF, tuple(eye), tuple(aim), lerp(48, 44, u)))
    return keys


P_PARK = V(ROAD_X, B, 70.0)
HAND_A = P_PARK + V(0.85, ROOF + 0.32, -0.95)


def brush_hand(T):
    """Right hand sweeps the thin layer toward the front, then lifts the handful to the camera."""
    sweep = ease(T_TIRANDO, 19.0, T)
    lift = ease(19.0, T_PUNHADO + 0.1, T)
    roof = HAND_A + V(-0.25 * sin(sweep * pi), 0, 1.25 * sweep)
    show = P_PARK + V(2.05, 2.15, 1.35)
    return lerp(roof, show, lift)


def punhado_keys():
    keys = []
    for T in np.arange(CUT_PUNHADO - 0.3, CUT_BLOCO + 0.35, 0.15):
        a = lerp(-0.55, 0.85, ease(CUT_PUNHADO - 0.3, CUT_BLOCO + 0.35, T))
        wide = 1 - ease(CUT_PUNHADO, 18.9, T)
        focus = lerp(P_PARK + V(1.2, 2.7, -0.2), P_PARK + V(1.7, 2.7, 0.7), ease(18.8, 19.6, T)) - V(0, 1.1 * wide, 0)
        r = lerp(3.8, 3.0, ease(18.6, 19.6, T)) + 4.2 * wide
        eye = focus + V(sin(a) * r * 0.55 - 0.6, 0.55 - 0.25 * a, cos(a) * r) + V(2.6, 1.6, 0) * wide
        keys.append((T - OFF, tuple(eye), tuple(focus), 46))
    return keys


def bloco_keys():
    keys = []
    for T in np.arange(CUT_BLOCO - 0.3, CUT_FREIO + 0.35, 0.15):
        z = block_z(T)
        u = ease(CUT_BLOCO - 0.3, CUT_FREIO + 0.35, T)
        a = lerp(0.45, 0.9, u)
        r = lerp(6.0, 7.6, u)
        c = V(ROAD_X, B + 2.2, z + 0.4)
        eye = c + V(sin(a) * r, lerp(1.2, 2.4, u), cos(a) * r)
        keys.append((T - OFF, tuple(eye), tuple(c + V(0, 0.2, 0)), 48))
    return keys


PEDAL = V(ROAD_X + 0.62, B + 0.55, 0.0)  # z set per frame from block_z


def freio_keys():
    keys = []
    for T in np.arange(CUT_FREIO - 0.3, CUT_PARABRISA + 0.35, 0.1):
        u = ease(CUT_FREIO - 0.3, CUT_PARABRISA + 0.35, T)
        c = V(PEDAL[0], PEDAL[1] + 0.05, block_z(T) + 1.2)
        eye = c + V(lerp(-1.25, -0.95, u), lerp(0.85, 0.6, u), lerp(-0.9, -0.55, u))
        keys.append((T - OFF, tuple(eye), tuple(c), 44))
    return keys


def slide(T):
    """Block offset along the car (forward) and its pitch as it rolls over the front."""
    s = ease(22.95, 23.62, T) ** 1.7
    dz = 2.15 * s
    drop = 0.95 * ease(23.3, 23.7, T)
    pitch = 0.5 * ease(23.25, 23.68, T)
    return dz, drop, pitch


def parabrisa_keys():
    keys = []
    for T in np.arange(CUT_PARABRISA - 0.3, END + 0.35, 0.1):
        z = block_z(T)
        dz, drop, _ = slide(T)
        u = ease(CUT_PARABRISA, 23.9, T)
        follow = V(ROAD_X, B + ROOF + 0.9 - drop, z - 0.25 + dz)
        front = V(ROAD_X - 0.1, B + 1.6, z + 2.0)
        aim = lerp(follow, front, ease(23.55, 24.0, T))
        eye = V(ROAD_X, B, z) + lerp(V(-4.4, 5.2, -5.4), V(-4.6, 3.1, 8.6), u ** 1.15)
        eye = eye + V(0, 0, -0.5 * ease(24.0, END + 0.3, T))
        keys.append((T - OFF, tuple(eye), tuple(aim), lerp(50, 46, u)))
    return keys


# ---------------------------------------------------------------- animation
def animate(m, t):
    T = t + OFF
    fx = m.air
    A.background(m, fx, T)
    m.uniforms.update(front=A.front(0))
    fx.snow(m.eye, T, count=260, span=14)
    shot = m.shot

    if shot == "carro":
        z = drive_z(T)
        at = car(m, V(ROAD_X, B, z), rot(0), wheel_turn=-z / 0.46, roof_snow=0.12)
        seated_driver(m, t, at, rot(0), look=0.15, key="dr1")
        for k in range(3):  # spray from the rear wheels
            age = ((T * 3.1 + k / 3) % 1)
            fx.powder(V(ROAD_X + (k - 1) * 0.9, B + 0.1, z - 2.5 - 1.8 * age), age, 0.8)
        return

    if shot == "punhado":
        sweep = ease(T_TIRANDO, 19.0, T)
        at = car(m, P_PARK, rot(0), roof_snow=0.0)
        if sweep < 1:  # the thin daily layer, pushed to the front edge
            length = 1.65 * (1 - sweep)
            m.box(P_PARK + V(0, ROOF + 0.18, -1.1 + length / 2 + 1.65 * sweep * 0.0), (2.0, 0.1, length), 24, 0.3)
        hand = brush_hand(T)
        ball = 0.08 + 0.2 * ease(T_TIRANDO, 19.05, T)
        m.ball(hand + V(0, 0.05, 0.12), (ball, ball * 0.9, ball), 24, n=12, m=8)
        o = P_PARK + V(2.15, 0, 0.15)
        look = lerp(0.0, 0.8, ease(19.0, 19.5, T))
        other = o + V(-0.35, 1.55, 0.3)
        pose(m, t, driver, o, yaw=-pi / 2, turn=look, nod=-0.08, hands=(other, hand), id="dr2",
             expression="smile" if T > T_PUNHADO - 0.1 else "neutral")
        return

    z = block_z(T)
    v = block_v(T)
    brake = ease(T_FREADA, T_FREADA + 0.15, T) * (1 - ease(T_CAI, T_CAI + 0.4, T))
    pitch = -0.035 * brake  # the nose dips
    o = V(ROAD_X, B, z)

    if shot == "freio":
        # footwell set (no car body: the camera is inside it): floor, door panel, pedals, the driver's boot
        m.box(o + V(1.2, 0.85, 1.0), (0.08, 1.0, 2.2), 32, 0.3)
        m.box(o + V(1.17, 1.05, 1.0), (0.04, 0.08, 2.2), 31)
        floor = o + V(0.55, 0.36, 1.0)
        m.box(floor, (1.2, 0.04, 1.6), 8, 0.2)
        m.box(o + V(0.55, 0.9, 1.85), (1.2, 1.1, 0.08), 35)
        press = ease(T_FREADA - 0.08, T_FREADA + 0.06, T)
        for j, x in enumerate((0.35, 0.78)):
            hinge = o + V(x, 1.05, 1.78)
            ang = 0.55 + (0.42 * press if j == 1 else 0)
            pad = hinge + V(0, -0.55 * cos(ang - 0.4), -0.55 * sin(ang - 0.4) - 0.05)
            m.rod(hinge, pad, 0.035, 48, n=8)
            m.box(pad, (0.26 if j else 0.18, 0.06, 0.3), 32, 0.1, tilt(-0.9 + 0.35 * press * j))
            for g in (-0.08, 0.0, 0.08):
                m.box(pad + tilt(-0.9 + 0.35 * press * j) @ V(0, 0.035, g), (0.22 if j else 0.15, 0.02, 0.03), 31, 0, tilt(-0.9 + 0.35 * press * j))
        heel = o + V(0.8, 0.42, 1.0)
        toe = lerp(heel + V(0, 0.5, 0.55), heel + V(0, 0.25, 0.72), press)
        lift = 1 - press
        boot = lerp(toe + V(0, 0.18 * lift, -0.25), toe + V(0, 0.02, -0.2), press)
        m.rod(boot + V(0, 0.1, -0.2), boot + V(0, 0.8, -0.85), 0.16, 35, n=12)
        m.ball(boot, (0.17, 0.15, 0.32), 44, 0.8, n=14, R=tilt(-0.45 + 0.25 * press))
        for lace in range(3):
            m.rod(boot + tilt(-0.45 + 0.25 * press) @ V(-0.1, 0.13, 0.05 - 0.07 * lace), boot + tilt(-0.45 + 0.25 * press) @ V(0.1, 0.13, 0.05 - 0.07 * lace), 0.015, 31, 0, 6)
        if 0 < T - T_FREADA < 0.5:
            fx.emit(o + V(0.78, 0.7, 1.55), 0.06 + 0.25 * (T - T_FREADA), 0.35 * (1 - 2 * (T - T_FREADA)), 2, 0.3)
        return

    R = rot(0)
    at = car(m, o, R, pitch=pitch, wheel_turn=-(z - 63) / 0.46)
    look = 0.0
    expr = None
    if shot == "parabrisa":
        look = -0.1
        expr = "surprised" if T > T_CAI + 0.1 else "determined"
    seated_driver(m, t, at, R @ tilt(pitch), look=look, expression=expr, key="dr3" if shot == "bloco" else "dr4")

    P = R @ tilt(pitch)
    for k in range(3):
        cl, pk, dk = plate_state(k, T)
        snow_plate(m, at(*cl), P @ tilt(pk), d=dk)
    c = at(0, ROOF + 0.7, -0.4)
    if shot == "bloco" and v > 0.5:
        for k in range(3):
            age = ((T * 3.1 + k / 3) % 1)
            fx.powder(o + V((k - 1) * 0.9, 0.1, -2.5 - 1.8 * age), age, 0.8 * min(1, v / 3))
        # loose flakes blowing off the block
        age = (T * 1.7) % 1
        fx.powder(c + V(0, 0.6, -0.9 - 1.5 * age), age, 0.7)
    if shot == "parabrisa":
        impact = T - (T_PARABRISA - 0.02)
        if 0 <= impact < 1.0:
            fx.powder(at(0, 1.6, 2.2), impact, 2.6)
            fx.powder(at(-1.0, 1.2, 1.4), min(0.99, impact * 1.2), 1.8)
            fx.powder(at(1.0, 1.2, 1.4), min(0.99, impact * 1.1), 1.8)
            rng = np.random.default_rng(7)
            for i in range(18):  # white snow clumps thrown off the hood (no grey rock)
                d = rng.uniform(-1, 1, 3)
                p = at(d[0] * 1.1, 1.5, 2.0 + 0.4 * d[2]) + V(d[0] * 1.8, 2.4 - 4.8 * impact, 1.4 + d[2]) * impact
                if p[1] > B + 0.1:
                    r = (0.12 + 0.08 * abs(d[1])) * (1 - 0.3 * impact)
                    m.ball(p, V(r * 1.3, r, r * 1.1), 13 if i % 2 else 24, n=10, m=6, R=rot(i + 4 * impact))
        if T > T_CAI - 0.1:  # small crumbs leaving the roof while it slides
            age = (T * 2.3) % 1
            fx.powder(c + V(0, -0.5, -1.0), age, 0.9)


shots = [
    Shot("carro", 0, chase_keys(), light="alpine", shadow=((ROAD_X, B, 70), 26), sd=0.15),
    Shot("punhado", CUT_PUNHADO - OFF, punhado_keys(), light="alpine", shadow=(tuple(P_PARK), 12), sd=0.16),
    Shot("bloco", CUT_BLOCO - OFF, bloco_keys(), light="alpine", shadow=((ROAD_X, B, 66), 16), sd=0.16),
    Shot("freio", CUT_FREIO - OFF, freio_keys(), light="alpine", shadow=((ROAD_X, B, 70), 14), sd=0.12),
    Shot("parabrisa", CUT_PARABRISA - OFF, parabrisa_keys(), light="alpine", shadow=((ROAD_X, B, 72), 16), sd=0.13,
         fast=((T_CAI - OFF, T_PARABRISA - OFF + 0.4),)),
]

scene = Scene(
    length=END - OFF,
    fps=30,
    shots=shots,
    audio_start=OFF,
    world=world,
    animate=animate,
    cast=(driver,),
    signs=("•   G R A N D   H O T E L   •", "SILENCE", "BAKERY"),
    shader=Path(A.__file__).with_name("slope.glsl").read_text(encoding="utf-8"),
    cues=[
        (0.05, "pass"),
        (1.2, "wind"),
        (T_TIRANDO - OFF, "ski"),
        (T_PUNHADO - OFF, "click"),
        (21.0 - OFF, "pass"),
        (T_FREADA - OFF, "click"),
        (T_CAI - OFF, "rumble"),
        (T_PARABRISA - OFF, "thump"),
        (T_PARABRISA - OFF + 0.12, "thump"),
    ],
)
