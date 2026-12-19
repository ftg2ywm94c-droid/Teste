"""Portas no cume · shot `queda`: the crow lands, the cornice breaks, the snow jumps the wall and buries the hotel.

Scene time = narration time - 31.0 (audio_start). Key words, in scene time (from words.json, locked):
corvo 1.263 · pousa 1.600 · ponta 1.995 · quebra 3.074 · voa 3.678 · muro 4.398 · hotel 5.083 · chaminé 5.652 · vez 6.488
"""

from math import cos, pi, sin

import numpy as np

from engine.camera import Shot
from engine.characters.presets import fur, guest
from engine.core import V, ease, rot, roll, tilt, up
from engine.effects import chunks, slab
from engine.environments import pine
from engine.scene import Scene
from examples.avalanche.scene import base, hotel, tourist

# ---------------------------------------------------------------- timing (scene seconds)
T_CORVO, T_POUSA, T_QUEBRA, T_MURO, T_HOTEL, T_CHAMINE = 1.263, 1.95, 3.074, 4.398, 5.083, 5.652
LENGTH = 7.2

# ---------------------------------------------------------------- geography (x: valley -> ridge)
WALL_X, WALL_H, WALL_Z = 22.5, 11.0, (34.0, 100.0)
RIDGE_X, RIDGE_H = 58.0, 32.0
Z0, Z1 = 50.0, 84.0  # width of the cornice and of the avalanche
CHIMNEY = V(9.6, base + 17.95, 74.0)
TIP = V(51.0, base + RIDGE_H + 0.75, 67.0)  # where the crow lands


def slope(x):
    """Ground height above base: flat valley, steep face from x=25 up to the ridge, back side beyond."""
    x = np.asarray(x, float)
    up_face = RIDGE_H * np.clip((x - 25) / (RIDGE_X - 25), 0, 1) ** 1.15
    back = np.clip((x - RIDGE_X) / 30, 0, 1) ** 1.3 * 14
    return up_face - back


# ---------------------------------------------------------------- the avalanche front
def front_x(t):
    return np.interp(t, [3.10, 3.42, 3.80, 4.15, 4.40, 4.75, 5.10], [53.0, 48.0, 38.0, 28.0, 22.0, 14.0, 7.0])


def front_y(t):
    """Height above base of the dense snow: falls off the cornice, rides the face, is thrown over the wall."""
    x = front_x(t)
    drop = np.interp(t, [3.10, 3.42], [RIDGE_H - 1.0, float(slope(48.0)) + 1.0])
    ride = slope(x) + 1.0 + 13.5 * np.exp(-(((x - 21.0) / 6.0) ** 2))
    return np.where(t < 3.42, drop, ride)


def deposit(x, z, t):
    """Snow left behind: fills the back of the wall, then buries the hotel up to the chimney."""
    fill = ease(4.15, 4.45, t) * WALL_H * np.clip(1 - (x - WALL_X) / 9, 0, 1) * (x > WALL_X)
    px = np.clip((x + 9) / 10, 0, 1) * np.clip((33 - x) / 9, 0, 1)
    pz = np.clip((z - 40) / 9, 0, 1) * np.clip((94 - z) / 9, 0, 1)
    px, pz = px * px * (3 - 2 * px), pz * pz * (3 - 2 * pz)
    ripple = 0.35 * np.sin(0.31 * x + 0.17 * z) + 0.25 * np.sin(0.53 * z - 0.2 * x)
    dome = ease(5.3, 5.7, t) * (15.55 + ripple) * px * pz
    return np.maximum(fill, dome)


# ---------------------------------------------------------------- world (static)
def world_mesh(m):
    x = np.r_[np.linspace(-160, -20, 60, endpoint=False), np.linspace(-20, 95, 260), np.linspace(96, 220, 40)]
    z = np.r_[np.linspace(-120, 20, 50, endpoint=False), np.linspace(20, 120, 200), np.linspace(121, 260, 40)]
    X, Z = np.meshgrid(x, z)
    Y = base + slope(X) + 0.25 * np.sin(0.21 * X + 0.13 * Z) * (X > 25)
    # far mountains on the valley side so the sky is not empty behind the opening frame
    Y += np.clip((-X - 40) / 60, 0, 1) ** 1.6 * (60 + 18 * np.sin(0.05 * Z))
    q = np.stack((X, Y, Z), 2)
    from engine.core import normals

    m.add(q, 20, n=-normals(q, False))

    hotel(m)
    # The new wall: grey concrete with a darker cap, longer than the hotel so its ends show.
    zc = (WALL_Z[0] + WALL_Z[1]) / 2
    m.box(V(WALL_X, base + WALL_H / 2, zc), V(1.6, WALL_H, WALL_Z[1] - WALL_Z[0]), 25)
    m.box(V(WALL_X, base + WALL_H + 0.15, zc), V(2.0, 0.3, WALL_Z[1] - WALL_Z[0] + 0.4), 35)
    for zz in np.arange(WALL_Z[0] + 3, WALL_Z[1], 6):
        m.box(V(WALL_X - 0.85, base + WALL_H / 2, zz), V(0.12, WALL_H - 0.6, 0.12), 35)

    rng = np.random.default_rng(7)
    for _ in range(140):
        px, pz = rng.uniform(-90, 50), rng.uniform(-40, 180)
        if -45 < px < 34 and 15 < pz < 100:
            continue
        pine(m, V(px, base + float(slope(px)), pz), rng.uniform(5, 9), rng.uniform(0, 6))


# ---------------------------------------------------------------- the cornice (before the break)
def cornice(m, t):
    sag = 0.32 * ease(T_POUSA, T_POUSA + 0.35, t) + 0.12 * ease(2.6, T_QUEBRA, t)
    zs = np.linspace(Z0, Z1, 48)
    # closed cross-section in (x, y) above base: ridge top -> tip -> curled lip -> underside -> back into the face
    sec = np.array(
        [
            (RIDGE_X + 3, RIDGE_H - 0.2),
            (RIDGE_X - 1, RIDGE_H + 0.6),
            (53.0, RIDGE_H + 0.75),
            (51.0, RIDGE_H + 0.35),
            (50.2, RIDGE_H - 0.6),
            (51.0, RIDGE_H - 1.5),
            (53.5, RIDGE_H - 1.9),
            (56.5, RIDGE_H - 1.3),
            (RIDGE_X + 0.5, RIDGE_H - 2.6),
            (RIDGE_X + 3, RIDGE_H - 1.0),
        ]
    )
    rows = []
    for z in zs:
        wave = 0.6 * sin(0.37 * z) + 0.3 * sin(1.1 * z)
        reach = 1 - 0.55 * ((z - (Z0 + Z1) / 2) / ((Z1 - Z0) / 2)) ** 4  # thinner at both ends
        p = sec.copy()
        p[:, 0] = RIDGE_X + (p[:, 0] - RIDGE_X) * reach + wave * (p[:, 0] < RIDGE_X)
        tipness = np.clip((RIDGE_X - p[:, 0]) / 7, 0, 1) ** 2
        p[:, 1] -= sag * tipness * np.exp(-(((z - TIP[2]) / 9) ** 2))
        rows.append(np.column_stack((p[:, 0], base + p[:, 1], np.full(len(p), z))))
    q = np.array(rows)
    m.add(q, 24)
    # the crack along the root, drawn just before it lets go
    if t > T_QUEBRA - 0.12:
        grow = ease(T_QUEBRA - 0.12, T_QUEBRA, t)
        zz = np.linspace(TIP[2] - 17 * grow, TIP[2] + 17 * grow, 60)
        xx = RIDGE_X - 1.6 + 0.25 * np.sin(2.3 * zz) + 0.12 * np.sin(7.1 * zz)
        pts = np.column_stack((xx, np.full_like(zz, base + RIDGE_H + 0.62), zz))
        for a, b in zip(pts[:-1], pts[1:]):
            m.rod(a, b, 0.09, 41, 0, 6)


# ---------------------------------------------------------------- the falling snow
rng = np.random.default_rng(311)
CH = rng.random((6, 40))
PUFF = rng.random((7, 2200))


def falling(m, t):
    if t < T_QUEBRA:
        return
    n = len(chunks())
    a, b, c, d, e, g = CH
    for i in range(40):
        lag = 0.12 * a[i] + (0.25 if i >= 16 else 0)
        tt = t - lag
        if tt < T_QUEBRA:
            continue
        z = Z0 + 2 + (Z1 - Z0 - 4) * (i / 39 if i < 16 else b[i])
        x = float(front_x(tt)) + 3 * (c[i] - 0.5)
        y = float(front_y(tt)) + 2.5 * d[i] - 4.0 * (i >= 16) * ease(4.5, 5.2, tt)
        big = 1.0 if i < 16 else 0.45
        shrink = 1 - ease(4.9 + 0.2 * e[i], 5.5 + 0.2 * e[i], tt)
        size = V(2.6, 1.0, 2.2) * big * (0.75 + 0.5 * e[i]) * shrink
        if shrink <= 0.02:
            continue
        spin = (tt - T_QUEBRA) * (1.5 + 3 * g[i])
        R = rot(g[i] * 6) @ tilt(spin) @ roll(0.7 * sin(spin + i))
        slab(m, i % n, V(x, base + y, z), size, R)


def cloud(fx, t):
    """Powder: a front that grows as it falls, rolls over the wall and swallows the hotel, then settles."""
    if t < T_QUEBRA:
        # wind spindrift streaming off the cornice lip
        a, b, c, d, e, g, h = PUFF[:, :260]
        age = (t * 0.7 + a) % 1
        pos = np.stack((52.5 - age * 9 + b, base + RIDGE_H + 0.4 + age * 2.2 * c, Z0 + (Z1 - Z0) * d), 1)
        near = np.exp(-(((pos[:, 2] - TIP[2]) / 7) ** 2)) * ease(1.4, 1.9, t)
        fx.emit(pos, 0.25 + 0.8 * age * e, 0.16 * np.sin(pi * age) * (1 - 0.9 * near), 1, g)
        return
    a, b, c, d, e, g, h = PUFF
    born = T_QUEBRA + 2.0 * a
    age = np.clip(t - born, 0, None)
    alive = (t > born)
    fx_x = front_x(born) + 2.5 * (b - 0.5)
    fx_y = front_y(born)
    size = 2.5 + 7.0 * np.clip((born - T_QUEBRA) / 1.6, 0, 1)
    x = fx_x - age * (1.0 + 2 * c) + size * (c - 0.5)
    y = base + fx_y + size * (0.2 + 0.9 * d) + age * 1.2
    z = Z0 - 4 + (Z1 - Z0 + 8) * e
    r = (0.9 + 2.6 * g) * (0.6 + 0.35 * size / 4) * (1 + 0.6 * age)
    fade = np.clip(1.2 - age / 1.6, 0, 1) * ease(6.95, 6.2, t)
    hold = np.where(x < 20.5, ease(5.3, 5.6, t), 1.0)
    fx.emit(np.stack((x, y, z), 1)[alive], r[alive], (0.55 * fade * hold * (0.5 + 0.5 * h))[alive], 1, h[alive])
    # the big burst that hides the hotel, then thins out so the buried hotel appears
    if t > 5.3:
        grow = ease(5.3, 5.75, t)
        clear = ease(6.9, 5.75, t)
        k = 700
        a, b, c, d, e, g, h = PUFF[:, :k]
        pos = np.stack(
            (12 + (a - 0.5) * 34 * grow, base + 2 + 19 * b * grow - (t - 5.75) * 1.5 * (t > 5.75), 67 + (c - 0.5) * 48), 1
        )
        fx.emit(pos, (1.6 + 3.6 * d) * (0.4 + 0.6 * grow), 0.62 * grow * clear * (0.5 + 0.5 * e), 1, g)
        # fine flakes drifting down as it settles
        if t > 5.6:
            a, b, c, d, e, g, h = PUFF[:, 700:1500]
            fall = ease(5.6, 6.0, t) * ease(7.4, 6.6, t)
            pos = np.stack((9.6 + (a - 0.5) * 30, base + 14 + 9 * b - (t - 5.6) * (1.5 + 2 * c), 70 + (d - 0.5) * 24), 1)
            fx.emit(pos, 0.03 + 0.08 * e**3, 0.8 * fall, 0, g)


def snowbed(m, t):
    if t < 4.15:
        return
    x = np.linspace(-12, 36, 97)
    z = np.linspace(34, 100, 111)
    X, Z = np.meshgrid(x, z)
    H = deposit(X, Z, t)
    ground = slope(X)
    Y = base + np.maximum(H, ground) + 0.02
    q = np.stack((X, Y, Z), 2)
    from engine.core import normals

    m.add(q, 24, n=-normals(q, False))


# ---------------------------------------------------------------- the crow
def crow_path(t):
    """Position, heading (yaw) and whether it is perched."""
    if t < T_POUSA:
        u = ease(0.6, T_POUSA, t)
        start = TIP + V(-14, 9, 22)
        p = start + (TIP - start) * u + V(0, 2.5 * sin(pi * u), 0)
        return p, -2.4, False, u
    if t < T_QUEBRA + 0.08:
        return TIP - V(0, 0.32 * ease(T_POUSA, T_POUSA + 0.35, t), 0), -2.2, True, 1.0
    if t < 4.2:
        u = (t - T_QUEBRA - 0.08) / 1.1
        return TIP + V(-6 * u, 7 * u + 3 * u * u, -10 * u), -2.7, False, u
    if t < 6.0:
        return None
    if t < 6.75:
        u = ease(6.0, 6.75, t)
        start = CHIMNEY + V(-10, 7, -14)
        return start + (CHIMNEY - start) * u + V(0, 1.5 * sin(pi * u), 0), 0.6, False, u
    return CHIMNEY, 0.6 - 0.5 * ease(6.75, 7.1, t), True, 1.0


def crow(m, t):
    state = crow_path(t)
    if state is None:
        return
    o, yaw, perched, _ = state
    S = 1.7  # cartoon scale so it reads in the wide frames
    R = rot(yaw)
    k = 8
    hop = 0.0 if perched else 0.0
    body = o + R @ V(0, 0.42 * S + hop, 0)
    m.ball(body, V(0.2, 0.2, 0.36) * S, k, 0, R @ tilt(-0.25), 14, 10)
    head = body + R @ V(0, 0.2 * S, 0.3 * S)
    nod = 0.15 * sin(9 * t) if perched else 0
    m.ball(head, V(0.15, 0.15, 0.16) * S, k, 0, R, 12, 9)
    # beak, eye, the messy tuft
    beak = head + R @ V(0, -0.02 * S, 0.15 * S)
    m.shape(beak, [0.06 * S, 0.035 * S, 0.003], [0, 0.11 * S, 0.2 * S], 11, 1, R @ tilt(pi / 2 + 0.2 + nod), 10)
    for d in (-1, 1):
        eye = head + R @ V(0.1 * S * d, 0.05 * S, 0.08 * S)
        m.ball(eye, 0.04 * S, 13, 0, n=8, m=6)
        m.ball(eye + R @ V(0.012 * d * S, 0, 0.025 * S), 0.022 * S, 35, 0, n=7, m=5)
    for j in range(3):
        m.ball(head + R @ V(0.03 * (j - 1) * S, 0.15 * S, -0.02 * S), V(0.025, 0.08, 0.025) * S, k, 0, R @ roll(0.4 * (j - 1)), 7, 5)
    # wings: flapping in flight, folded when perched
    for d in (-1, 1):
        if perched:
            W = R @ roll(d * 1.35) @ tilt(-0.25)
            m.ball(body + R @ V(0.19 * d * S, 0.02 * S, -0.06 * S), V(0.2, 0.035, 0.3) * S, k, 0, W, 10, 6)
        else:
            W = R @ roll(d * (0.25 + 1.1 * sin(t * 26)))
            m.ball(body + R @ V(0.16 * d * S, 0.05 * S, -0.02 * S) + W @ V(0.22 * d * S, 0, 0), V(0.28, 0.035, 0.2) * S, k, 0, W, 10, 6)
    m.box(body + R @ V(0, 0.02 * S, -0.42 * S), V(0.16, 0.03, 0.26) * S, k, 0, R @ tilt(0.25))
    if perched:
        for d in (-1, 1):
            hip = body + R @ V(0.07 * d * S, -0.15 * S, 0)
            foot = o + R @ V(0.07 * d * S, 0, 0.05 * S)
            m.rod(foot, hip, 0.018 * S, 11, 1, 6)


# ---------------------------------------------------------------- per frame
def animate(m, t):
    fx = m.air
    fx.smoke(V(9.6, base + 17.89, 74), t, 1.17)
    if t < T_QUEBRA + 0.03:
        cornice(m, t)
    falling(m, t)
    snowbed(m, t)
    # the guests stay on the balconies until the snow is over their heads
    for i, z in enumerate([58.5, 62.5, 66.5, 70.5, 74.5]):
        if deposit(5.58, z, t) < 6.289 + 3.0:
            tourist(m, t + 1.45, z, 6.289, 1 + i % 2)
    for i, z in enumerate([62.5, 66.5, 70.5]):
        if deposit(5.58, z, t) < 1.939 + 3.0:
            tourist(m, t + 1.45, z, 1.939, 2 - i % 2)
    crow(m, t)
    cloud(fx, t)


B = base
queda = Shot(
    "queda",
    0,
    [
        (-0.5, (-36, B + 2, 14), (34, B + 21, 66), 60),
        (0.0, (-35, B + 2.2, 15), (34, B + 21, 66), 60),
        (T_CORVO, (6, B + 19, 40), (49, B + 30, 66), 46),
        (1.95, (37, B + 31, 57), (51.5, B + 32.6, 67), 36),
        (2.7, (38, B + 31.2, 58), (51.5, B + 32.4, 67), 35),
        (T_QUEBRA, (37.5, B + 31, 58), (51.5, B + 31.5, 67), 38),
        (3.65, (30, B + 26, 26), (42, B + 17, 62), 54),
        (4.02, (14, B + 15, 16), (28, B + 14, 58), 58),
        (T_MURO, (4, B + 7, 20), (25, B + 12.5, 56), 60),
        (4.95, (-7.5, B + 7, 46.5), (5.5, B + 7.6, 63), 50),
        (5.35, (-6.6, B + 7.2, 47.4), (5.5, B + 7.7, 63.4), 49),
        (T_CHAMINE, (-30, B + 13, 52), (8, B + 12, 70), 60),
        (6.6, (-20, B + 20, 60), (9.6, B + 16.6, 74), 32),
        (7.2, (-19, B + 20.5, 61), (9.6, B + 16.8, 74), 28),
        (7.7, (-19, B + 20.5, 61), (9.6, B + 16.8, 74), 28),
    ],
    light="alpine",
    shadow=((25, B + 10, 67), 70),
    sd=0.14,
    fast=((3.0, 5.9),),
    rush=((3.6, 4.6),),
)

scene = Scene(
    length=LENGTH,
    fps=30,
    shots=[queda],
    audio_start=31.0,
    world=world_mesh,
    animate=animate,
    cast=(guest, fur),
    signs=("•   G R A N D   H O T E L   •", "SILENCE", "BAKERY"),
    cues=[
        (0.0, "wind"),
        (T_POUSA, "step"),
        (T_QUEBRA - 0.05, "crack"),
        (T_QUEBRA, "thump"),
        (3.3, "rumble"),
        (T_MURO, "thump"),
        (T_HOTEL, "thump"),
        (6.75, "step"),
    ],
)
