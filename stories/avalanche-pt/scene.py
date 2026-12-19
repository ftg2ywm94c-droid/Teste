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
SILL, ROOF = 1.25, 2.5


def car(m, o, R, pitch=0.0, wheel_turn=0.0, roof_snow=0.0, cabin=True):
    P = R @ tilt(pitch)

    def at(x, y, z):
        return o + P @ V(x, y, z)

    def box(x, y, z, w, h, d, k, c=0):
        m.box(at(x, y, z), (w, h, d), k, c, P)

    # body
    box(0, 0.78, 0.0, 2.3, 0.95, 4.4, 32)
    box(0, 0.62, 2.28, 2.2, 0.62, 0.3, 32)
    box(0, 0.62, -2.28, 2.2, 0.62, 0.3, 32)
    for z in (2.5, -2.5):
        box(0, 0.42, z, 2.36, 0.22, 0.18, 31)  # bumpers
    box(0, SILL + 0.01, 1.55, 2.24, 0.04, 1.6, 32, 0.4)  # hood top
    box(0, 0.98, 0, 2.34, 0.12, 4.42, 31)  # cream stripe
    # fenders + wheels
    for x in (-1, 1):
        for z in (1.45, -1.45):
            m.ball(at(1.02 * x, 0.62, z), (0.3, 0.55, 0.75), 32, n=14, R=P)
            Rw = P @ np.array([[cos(wheel_turn), -sin(wheel_turn), 0], [sin(wheel_turn), cos(wheel_turn), 0], [0, 0, 1]]).T
            m.ball(at(1.08 * x, 0.46, z), (0.24, 0.46, 0.46), 8, n=16, R=P)
            m.ball(at(1.27 * x, 0.46, z), (0.06, 0.2, 0.2), 48, n=10, R=Rw)
    # lights
    for x in (-0.72, 0.72):
        m.ball(at(x, 0.86, 2.44), (0.24, 0.2, 0.08), 46, n=12, R=P)
        m.ball(at(x, 0.86, -2.44), (0.2, 0.14, 0.06), 34, n=10, R=P)
    box(0, 0.7, 2.45, 0.9, 0.22, 0.05, 48)  # grille
    if not cabin:
        return at
    # cabin: four pillars, roof, back panel, dashboard and steering wheel
    for x in (-1.02, 1.02):
        m.rod(at(x, SILL, 0.85), at(x * 0.96, ROOF, 0.55), 0.09, 32, n=10)
        m.rod(at(x, SILL, -1.15), at(x * 0.96, ROOF, -1.05), 0.11, 32, n=10)
    box(0, ROOF + 0.06, -0.25, 2.1, 0.14, 1.75, 32)
    box(0, (SILL + ROOF) / 2, -1.13, 2.0, ROOF - SILL, 0.1, 32, 0.6)
    box(0, SILL + 0.14, 0.72, 2.0, 0.3, 0.32, 35)
    m.rod(at(0.5, SILL + 0.2, 0.55), at(0.5, SILL + 0.42, 0.32), 0.04, 8, n=8)
    m.ball(at(0.5, SILL + 0.45, 0.3), (0.26, 0.26, 0.07), 8, n=14, R=P @ tilt(-0.7))
    box(0.5, SILL + 0.2, -0.85, 0.8, 0.9, 0.2, 35)  # seat back
    if roof_snow > 0:
        box(0, ROOF + 0.13 + roof_snow / 2, -0.25, 2.0, roof_snow, 1.65, 24)
    return at


def seated_driver(m, t, at, P, look=0.0, expression=None, key="dr"):
    """Head and shoulders above the sill; feet are swinging (no plant: the car moves)."""
    o = at(0.5, -1.02, -0.35)
    feet = ((at(0.3, -1.02, 0.1), None), (at(0.7, -1.02, 0.1), None))
    hands = (at(0.28, SILL + 0.45, 0.3), at(0.72, SILL + 0.45, 0.3))
    yaw = float(np.arctan2(P[0, 2], P[2, 2]))
    return pose(m, t, driver, o, yaw=yaw, turn=look, feet=feet, hands=hands, id=key, expression=expression)


def snow_block(m, c, R, s=1.0):
    """The week of snow: a fat pillow-shaped block, 1.4 tall."""
    m.box(c, V(2.15, 1.25, 1.85) * s, 24, 0.3, R)
    for i, (x, z) in enumerate([(-0.6, -0.5), (0.5, -0.45), (-0.55, 0.45), (0.55, 0.5), (0, 0)]):
        m.ball(c + R @ V(x, 0.55, z) * s, V(0.7, 0.32, 0.62) * s, 24, n=14, m=8, R=R)
    for x in (-1.06, 1.06):
        m.ball(c + R @ V(x, -0.1, 0) * s, V(0.16, 0.6, 0.95) * s, 24, n=12, m=6, R=R)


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
        a = lerp(0.55, 1.45, u)
        r = lerp(6.0, 8.2, u)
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
            m.box(pad, (0.26 if j else 0.18, 0.06, 0.3), 25, 0.1, tilt(-0.9 + 0.35 * press * j))
        heel = o + V(0.8, 0.42, 1.0)
        toe = lerp(heel + V(0, 0.5, 0.55), heel + V(0, 0.25, 0.72), press)
        lift = 1 - press
        boot = lerp(toe + V(0, 0.18 * lift, -0.25), toe + V(0, 0.02, -0.2), press)
        m.rod(boot + V(0, 0.1, -0.2), boot + V(0, 0.8, -0.85), 0.16, 35, n=12)
        m.ball(boot, (0.17, 0.15, 0.32), 8, n=14, R=tilt(-0.45 + 0.25 * press))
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

    dz, drop, bp = slide(T)
    c = at(0, ROOF + 0.8 - drop, -0.25 + dz)
    snow_block(m, c, R @ tilt(pitch + bp))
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
            for i in range(14):
                d = rng.uniform(-1, 1, 3)
                p = at(d[0] * 1.1, 1.5, 2.0 + 0.4 * d[2]) + V(d[0] * 1.6, 2.2 - 4.5 * impact, 1.2 + d[2]) * impact
                if p[1] > B + 0.1:
                    slab(m, i * 9 % 129, p, V(0.22, 0.16, 0.2) * (1 - 0.4 * impact), rot(i + 6 * impact) @ tilt(3 * impact))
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
