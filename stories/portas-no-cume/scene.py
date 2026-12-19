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
    back = np.clip((x - RIDGE_X - 3.5) / 30, 0, 1) ** 1.3 * 14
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
def queda_world(m):
    x = np.r_[np.linspace(-160, -20, 60, endpoint=False), np.linspace(-20, 95, 260), np.linspace(96, 220, 40)]
    z = np.r_[np.linspace(-140, -60, 30, endpoint=False), np.linspace(-60, 20, 60, endpoint=False), np.linspace(20, 120, 200), np.linspace(121, 330, 90)]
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
        if -45 < px < 34 and 15 < pz < 100 or px < 6 and pz < -20:
            continue
        pine(m, V(px, base + float(slope(px)), pz), rng.uniform(5, 9), rng.uniform(0, 6))


# ---------------------------------------------------------------- the cornice (before the break)
def cornice(m, t, grow=1.0):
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
        p[:, 0] = RIDGE_X + (p[:, 0] - RIDGE_X) * reach * grow + wave * grow * (p[:, 0] < RIDGE_X)
        p[:, 1] = RIDGE_H + (p[:, 1] - RIDGE_H) * (0.35 + 0.65 * grow)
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
    draw_crow(m, o, yaw, perched, t)


def draw_crow(m, o, yaw, perched, t, wink=0.0, cock=0.0, S=1.7):
    """S: cartoon scale so it reads in the wide frames. wink 0..1 closes the eyes, cock tilts the head."""
    R = rot(yaw)
    k = 8
    hop = 0.0 if perched else 0.0
    body = o + R @ V(0, 0.42 * S + hop, 0)
    m.ball(body, V(0.2, 0.2, 0.36) * S, k, 0, R @ tilt(-0.25), 14, 10)
    head = body + R @ V(0, 0.2 * S, 0.3 * S)
    nod = 0.15 * sin(9 * t) if perched else 0
    R = R @ roll(cock)
    m.ball(head, V(0.15, 0.15, 0.16) * S, k, 0, R, 12, 9)
    # beak, eye, the messy tuft
    beak = head + R @ V(0, -0.02 * S, 0.15 * S)
    m.shape(beak, [0.06 * S, 0.035 * S, 0.003], [0, 0.11 * S, 0.2 * S], 11, 1, R @ tilt(pi / 2 + 0.2 + nod), 10)
    for d in (-1, 1):
        eye = head + R @ V(0.1 * S * d, 0.05 * S, 0.08 * S)
        lid = 1 - 0.9 * wink
        m.ball(eye, V(0.04, 0.04 * lid, 0.04) * S, 13, 0, R, 8, 6)
        if lid > 0.3:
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
def animate_queda(m, t):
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




# ================================================================ the whole film (narration time = scene time)
from engine.animation import gesture, walk  # noqa: E402
from engine.characters import pose  # noqa: E402
from engine.characters.presets import gunner, mayor, owner  # noqa: E402
from engine.core import lerp, unit  # noqa: E402
from engine.environments import bridge, house, tower  # noqa: E402

Q = 31.0  # the queda shot starts here; its functions run on local time (t - Q)
CREST_Y = base + RIDGE_H
FENCE_X = 59.8
OUR_Z = np.arange(236.0, 277.0, 2.5)  # our doors along the crest (17)
THEIR_Z = np.arange(51.0, 84.0, 2.5)  # their doors, next winter
TOWER = V(6.0, base + 12.0, 262.0)  # top deck of our bell tower
CANNON = TOWER + V(0.6, 0.45, -0.4)
AIM = unit(V(1.0, 0.42, 0.0))
BRIDGE = V(-14.0, base + 0.45, 40.0)
GARDEN = V(-10.0, base, -70.0)
SHOP = V(-20.0, base, -100.0)
DOOR_COLOURS = [(32, 0), (35, 0), (44, 0), (31, 0), (30, 0), (44, 1)]


def door(m, o, R=None, i=0, sign=False):
    """A door standing on o (bottom centre). Local Y up, X across, Z through."""
    R = rot(0) if R is None else R
    k, c = DOOR_COLOURS[i % len(DOOR_COLOURS)]
    m.box(o + R @ V(0, 1.05, 0), V(1.0, 2.1, 0.09), k, c, R)
    for y in (0.55, 1.5):
        m.box(o + R @ V(0, y, 0.05), V(0.72, 0.62, 0.02), k, c + 0.4, R)
    m.ball(o + R @ V(0.36, 1.0, 0.09), 0.055, 48, 0, n=8, m=6)
    if sign:
        m.box(o + R @ V(0, 1.86, 0.07), V(0.84, 0.22, 0.03), 51, 0, R)


def fence(m, zs, count, drift=0.0, t=0.0, tilt_last=0.0):
    """A row of doors across the wind on the crest; snow piles up on the lee (-X) side."""
    R = rot(pi / 2)  # door faces the wind (+X)
    for i, z in enumerate(zs[: int(count)]):
        lean = tilt_last if i == int(count) - 1 else 0.0
        door(m, V(FENCE_X, CREST_Y, z), R @ tilt(lean), i)
        if drift > 0:
            h = drift * (0.8 + 0.25 * sin(1.7 * i))
            m.ball(V(FENCE_X - 0.9, CREST_Y, z), V(1.3 * drift + 0.2, h, 1.35), 24, 0, n=14, m=8)


def spindrift(fx, t, z0, z1, stop_x=None, n=500, seed=0):
    """Wind-blown snow crossing the crest from +X; with stop_x it settles there (behind the doors)."""
    a, b, c, d, e, g, h = PUFF[:, seed : seed + n]
    age = (t * 0.55 + a) % 1
    x = FENCE_X + 9 - age * 22
    if stop_x is not None:
        x = np.maximum(x, stop_x - 0.6 * b)
    y = CREST_Y + 0.25 + 1.6 * c * (1 - 0.6 * age) + 0.4 * np.sin(6 * age + 9 * d)
    fx.emit(np.stack((x, y, z0 + (z1 - z0) * d), 1), 0.12 + 0.5 * e, 0.38 * np.sin(pi * age), 1, g)


def suitcase(m, hand, R):
    m.box(hand + R @ V(0, -0.42, 0), V(0.62, 0.46, 0.22), 32, 0, R)
    m.box(hand + R @ V(0, -0.42, 0), V(0.64, 0.05, 0.23), 35, 0, R)
    m.rod(hand + R @ V(-0.1, -0.18, 0), hand + R @ V(0.1, -0.18, 0), 0.03, 35, 0, 6)


def cannon(m, t, fire):
    o = CANNON
    R = np.column_stack((unit(np.cross(up, AIM)), np.cross(AIM, unit(np.cross(up, AIM))), AIM))
    kick = 0.25 * np.exp(-12 * max(t - fire, 0)) * (t > fire)
    base_o = o - AIM * kick
    m.shape(base_o, [0.34, 0.36, 0.3, 0.27, 0.3, 0.3, 0.01], [-0.4, -0.2, 0.1, 1.6, 1.65, 1.8, 1.8], 35, 0, np.column_stack((R[:, 0], R[:, 2], -R[:, 1])), 18)
    for d in (-1, 1):
        w = o + V(0, -0.15, 0.36 * d)
        m.shape(w, [0.33, 0.33, 0.01], [-0.06, 0.06, 0.06], 44, 0, np.column_stack((V(1, 0, 0), V(0, 0, d), V(0, d, 0))), 16)
    return base_o + AIM * 1.85


def village(m):
    tower(m, TOWER)
    house(m, V(-6, base, 248), 8, 7.4, 0.45, True)  # the bakery
    for x, z, w, h, c in [(18, 282, 7.5, 6.8, 0.2), (-10, 281, 8.2, 7.6, 0.7), (20, 240, 7.0, 6.2, 0.9), (-14, 262, 7.4, 7.0, 0.3)]:
        house(m, V(x, base, z), w, h, c)
    rng = np.random.default_rng(31)
    for _ in range(60):
        px, pz = rng.uniform(-60, 50), rng.uniform(200, 320)
        if -24 < px < 30 and 228 < pz < 296:
            continue
        pine(m, V(px, base + float(slope(px)), pz), rng.uniform(5, 9), rng.uniform(0, 6))


def creek_and_bridge(m):
    m.box(V(BRIDGE[0], base + 0.02, 40), V(4.0, 0.04, 140), 49)
    bridge(m, BRIDGE)


def garden(m):
    o = GARDEN
    for z in np.arange(-6, 6.1, 1.5):  # a picket fence across the wind
        m.box(o + V(0, 0.55, z), V(0.12, 1.1, 0.12), 44)
        m.ball(o + V(0, 1.12, z), V(0.07, 0.04, 0.07), 24, n=8, m=5)
    for y in (0.35, 0.85):
        m.box(o + V(0, y, 0), V(0.06, 0.1, 12.2), 44)
    house(m, o + V(-9, 0, 2), 7, 6, 0.6)
    for x, z in [(-4, -9), (-6, 8), (5, 9), (8, -8)]:
        pine(m, o + V(x, 0, z), 6, x)


def shop(m):
    o = SHOP
    m.box(o + V(2, 3.2, 0), V(4, 6.4, 9), 31)
    for z in (-2.6, 2.6):
        m.box(o + V(-0.02, 2.0, z), V(0.1, 2.0, 2.2), 34)
    m.box(o + V(-0.02, 1.4, 0), V(0.12, 2.8, 1.4), 44)
    m.box(o + V(2, 6.5, 0), V(4.4, 0.3, 9.4), 24)
    for x, z in [(-6, -8), (-8, 7), (4, -9), (3, 10)]:
        pine(m, o + V(x, 0, z), 7, z)


def world_mesh(m):
    queda_world(m)
    village(m)
    creek_and_bridge(m)
    garden(m)
    shop(m)


def awning(m, t, spill):
    """Striped awning sagging under a pool of water; after `spill` it empties and springs back."""
    o = SHOP + V(0, 3.6, 0)
    empty = ease(spill, spill + 0.45, t)
    sag = 0.75 * (1 - empty) + 0.08 * sin(9 * max(t - spill, 0)) * np.exp(-3 * max(t - spill, 0)) * (t > spill)
    us = np.linspace(0, 1, 14)
    for j, z0 in enumerate(np.arange(-2.4, 2.4, 0.6)):
        zs = np.linspace(z0, z0 + 0.6, 4)
        U, Z = np.meshgrid(us, zs)
        bow = np.sin(pi * U) * np.cos(Z / 2.6 * pi / 2) ** 2
        X = o[0] - 2.3 * U
        Y = o[1] - 0.55 * U - sag * bow
        q = np.stack((X, Y, o[2] + Z), 2)
        m.add(q, 36, j % 2, closed=False)
        m.add(q[:, ::-1] - V(0, 0.01, 0), 36, j % 2, closed=False)
    if empty < 1:
        m.ball(o + V(-1.15, -0.27 - sag * 0.55, 0), V(0.75, 0.13, 1.5) * (1 - empty), 49, 0, n=16, m=8)
    if t > spill:
        a, b, c, d, e, g, h = PUFF[:, 1500:1550]
        age = t - spill - 0.3 * a
        ok = (age > 0) & (age < 1.1)
        pos = np.stack((o[0] - 2.35 - 0.3 * b, o[1] - 0.6 - 6 * age**2, o[2] + (c - 0.5) * 3.6), 1)[ok]
        for p, r in zip(pos, (0.03 + 0.03 * d)[ok]):
            m.ball(p, V(r, r * 1.6, r), 49, 0, n=7, m=5)


def leaves(m, t, t0):
    """Leaves blown across the snow from +X; each one stops against the fence and stays."""
    rng = np.random.default_rng(55)
    for i in range(46):
        born = t0 + rng.uniform(-1.5, 2.6)
        speed = rng.uniform(2.2, 3.6)
        z = rng.uniform(-2.5, 5.5)
        x = GARDEN[0] + 11 - speed * max(t - born, 0)
        stopped = x <= GARDEN[0] + 0.12
        x = max(x, GARDEN[0] + 0.12 + 0.05 * (i % 5))
        hop = 0 if stopped else abs(sin((t - born) * 7 + i)) * 0.35
        y = base + 0.05 + hop + (0.06 * (i % 6) if stopped else 0)
        spin = 0 if stopped else (t - born) * 9
        R = rot(i + spin) @ roll(0.6 if stopped else sin(spin))
        k, c = [(14, 0), (32, 0), (11, 1), (46, 0)][i % 4]
        m.ball(V(x, y, GARDEN[2] + z), V(0.3, 0.035, 0.19), k, c, R, 8, 5)


def mayor_with_doors(m, t, t0, z0):
    """The mayor walking along the crest towards -Z, three doors on his back."""
    head, axes = walk(m, t - t0, mayor, V(FENCE_X + 0.9, CREST_Y, z0), yaw=pi, stride=0.55, cadence=1.9, id="mayor-climb", expression="determined", nod=0.12 * sin(5 * t))
    R = axes @ tilt(0.12)
    for j in range(3):
        door(m, head + axes @ V(0.05 * (j - 1), -2.15, -0.42 - 0.11 * j), R @ rot(pi) @ roll(0.05 * (j - 1)), j + 1)
    return head


def gunner_laughing(m, t, o, look):
    nod = 0.1 + 0.13 * abs(sin(t * 11))
    yaw = float(np.arctan2(look[0] - o[0], look[2] - o[2]))
    A = rot(yaw)
    hands = [o + A @ V(-0.2, 2.62, 0.5), o + A @ V(0.2, 2.62, 0.5)]
    head, axes = pose(m, t, gunner, o, yaw, nod=-nod, hands=hands, id="gunner-tower", expression="smile")
    for d in (-1, 1):
        a = head + axes @ V(0.12 * d, 0.02, 0.38)
        m.rod(a, a + axes @ V(0, 0, 0.24), 0.07, 35, 0, 10)
        m.ball(a + axes @ V(0, 0, 0.25), V(0.075, 0.075, 0.02), 48, 0, axes, 8, 5)


def scenery_extras(m, t, shot):
    fx = m.air
    if shot in ("muro", "ponte", "cresce", "final", "ultima"):
        fx.smoke(V(9.6, base + 17.89, 74), t, 1.17)


def animate(m, t):
    shot, fx = m.shot, m.air
    scenery_extras(m, t, shot)

    if shot == "abertura":  # 0.00-3.95 the mayor climbs the crest with the town hall's doors
        mayor_with_doors(m, t, -1.0, 252.0)
        fence(m, OUR_Z[::-1], 7)
        spindrift(fx, t, 238, 262, n=260)

    elif shot == "canhao":  # 3.95-6.60 boom, a little river of snow slides down behind the bakery
        fire = 4.95
        muzzle = cannon(m, t, fire)
        pose(m, t, gunner, TOWER + V(-0.9, 0, 0.9), 1.9, turn=-0.3 * gesture(t, 4.3, 5.4), id="gunner-cannon", expression="determined" if t < fire else "smile")
        m.uniforms.update(flash=3.0 * np.exp(-9 * max(t - fire, 0)) * (t > fire), burst=muzzle)
        fx.powder(muzzle + AIM * 1.2, (t - fire) / 1.4, size=3.2)
        hit = V(40.0, base + float(slope(40.0)) + 0.5, 262.0)
        fx.powder(hit, (t - fire - 0.35) / 1.2, size=5.0)
        u = ease(fire + 0.5, fire + 1.6, t)
        if 0 < u < 1:
            for i in range(10):
                x = 40 - 14 * u - 0.6 * i
                slab(m, i, V(x, base + float(slope(x)) + 0.5, 258 + 0.9 * i), V(0.9, 0.35, 0.8) * (1 - 0.6 * u), rot(i + 4 * u) @ tilt(2 * u))
        fence(m, OUR_Z[::-1], 7)

    elif shot == "vento":  # 6.60-8.70 the danger is the snow the wind brings
        fence(m, OUR_Z[::-1], 7)
        spindrift(fx, t, 225, 285, n=900)
        spindrift(fx, t + 0.37, 225, 285, n=500, seed=900)

    elif shot == "turistas":  # 8.70-11.25 the tourists don't forgive another avalanche
        for i, (spec, z, ph) in enumerate([(guest, 160.0, 0.0), (fur, 161.6, 1.3), (guest, 163.2, 2.1)]):
            look = 0.85 * sin(1.9 * t + ph)
            A = rot(-pi / 2)
            o = V(-4.0 + 0.4 * i, base, z)
            hand = o + A @ V(0.5, 1.15, 0.15)
            pose(m, t, spec, o, -pi / 2, turn=look, hands=[o + A @ V(-0.48, 1.4, 0.1), hand], id=f"tourist-{i}", expression="squint")
            suitcase(m, hand, A)

    elif shot == "artilheiro":  # 11.25-14.25 the gunner laughs: "opening a door shop?"
        gunner_laughing(m, t, TOWER + V(-0.4, 0, -1.2), V(FENCE_X, CREST_Y, 252))
        cannon(m, t, 99)

    elif shot == "crava":  # 14.25-16.00 but the mayor plants one more (the bakery's)
        z = 258.5
        drop = ease(14.95, 15.2, t)
        o = V(FENCE_X, CREST_Y + 0.9 * (1 - drop) - 0.25 * drop, z)
        door(m, o, rot(pi / 2), 2, sign=True)
        up_h = 1 - ease(15.3, 15.7, t)
        A = rot(-pi / 2)
        mo = V(FENCE_X - 0.75, CREST_Y, z - 0.05)
        hands = [o + rot(pi / 2) @ V(-0.5, 1.6, -0.1) * up_h + mo * 0 + (1 - up_h) * (mo + A @ V(-0.4, 1.05, 0.15) - o * 1) * 0, o + rot(pi / 2) @ V(0.5, 1.6, -0.1)]
        if up_h < 1:
            hands = [lerp(mo + A @ V(-0.42, 1.0, 0.1), hands[0], up_h), lerp(mo + A @ V(0.42, 1.0, 0.1), hands[1], up_h)]
        pose(m, t, mayor, mo, -pi / 2, nod=-0.1, hands=hands, id="mayor-plant", expression="determined" if t < 15.3 else "smile")
        fence(m, OUR_Z[::-1], 7)
        fx.powder(V(FENCE_X, CREST_Y, z), (t - 15.2) / 0.8, size=1.0)

    elif shot == "muro":  # 16.00-19.75 the silent hotel builds a ten-metre wall
        o = V(17.5, base, 31.0)
        yaw = pi - 0.55
        A = rot(yaw)
        proud = gesture(t, 16.6, 19.4)
        hands = [o + A @ V(-0.35, 1.25, 0.25), lerp(o + A @ V(0.45, 1.3, 0.2), o + A @ V(1.1, 2.6, 0.7), proud)]
        pose(m, t, owner, o, yaw, turn=-0.5 * proud, nod=-0.08, hands=hands, id="owner-wall", expression="smile")

    elif shot == "ponte":  # 19.75-22.75 tourists cross to the hotel: "now that's safety"
        for i, (spec, dz, dx) in enumerate([(guest, -0.8, 0.0), (fur, 0.8, -1.6), (guest, -0.6, -3.2), (fur, 0.7, -4.8)]):
            wave = gesture(t, 21.15, 22.6) if i == 0 else 0
            head, axes = walk(m, t - 19.0, spec, BRIDGE + V(-6.5 + dx, 0, dz), yaw=pi / 2, stride=0.6, cadence=2.0, wave=wave, id=f"walker-{i}", expression="smile")
            hand = head + axes @ V(-0.48, -1.75, 0.1)
            suitcase(m, hand, rot(pi / 2))

    elif shot == "portas":  # 22.75-27.05 seven days of wind; on our side the snow stops behind the doors
        grow = ease(22.9, 26.9, t)
        fence(m, OUR_Z[::-1], 17, drift=0.3 + 1.3 * grow)
        spindrift(fx, t, 232, 280, stop_x=FENCE_X - 0.4, n=900)
        pose(m, t, mayor, V(FENCE_X - 2.4, CREST_Y, 268.0), -0.13, nod=0.05, id="mayor-proud", expression="smile")

    elif shot == "cresce":  # 27.05-31.00 on their side it grows out over the hotel
        cornice(m, 0.0, grow=ease(27.2, 30.8, t))
        spindrift(fx, t, Z0, Z1, n=700)
        for i, z in enumerate([58.5, 62.5, 66.5, 70.5, 74.5]):
            tourist(m, 2.0 + 0.2 * sin(t), z, 6.289, 1 + i % 2)
        for i, z in enumerate([62.5, 66.5, 70.5]):
            tourist(m, 2.0, z, 1.939, 2 - i % 2)

    elif shot == "queda":  # 31.00-38.20 the crow, the break, the wall, the chimney
        animate_queda(m, t - Q)

    elif shot == "espera":  # 38.20-39.65 "wait, a crow?"
        snowbed(m, 7.2)
        fx.smoke(V(9.6, base + 17.89, 74), t, 1.17)
        wink = gesture(t, 38.95, 39.3)
        draw_crow(m, CHIMNEY, 0.6 - 0.95 * ease(38.3, 38.7, t), True, t, wink=wink, cock=0.3 * ease(38.5, 38.8, t))

    elif shot == "folhas":  # 39.65-43.70 the wind drops what it carries where it loses strength
        leaves(m, t, 40.0)
        a, b, c, d, e, g, h = PUFF[:, 1700:1900]
        age = (t * 0.8 + a) % 1
        x = GARDEN[0] + 11 - age * 13
        x = np.maximum(x, GARDEN[0] + 0.2 + 0.4 * b)
        fx.emit(np.stack((x, base + 0.15 + 1.2 * c * (1 - age), GARDEN[2] + (d - 0.5) * 11), 1), 0.03 + 0.05 * e, 0.7 * np.sin(pi * age), 0, g)

    elif shot == "cornija":  # 43.70-45.95 without a fence it hangs over nothing
        cornice(m, 0.0)
        spindrift(fx, t, Z0, Z1, n=700)

    elif shot == "toldo":  # 45.95-50.05 like an awning full of water; the crow was only the push
        land, spill = 48.55, 49.05
        awning(m, t, spill)
        edge = SHOP + V(-2.3, 3.05, 0.4)
        if t < land:
            u = ease(47.6, land, t)
            p = edge + V(-6, 5, -5) * (1 - u) + V(0, 1.2 * sin(pi * u), 0)
            if t > 47.6:
                draw_crow(m, p, 0.9, False, t, S=1.0)
        else:
            dip = 0.25 * gesture(t, land, spill + 0.1)
            draw_crow(m, edge - V(0, dip + (0.75 if t < spill else 0.1 * (1 - ease(spill, spill + 0.4, t))), 0), 0.9, True, t, cock=0.3 * (t > spill), S=1.0)

    elif shot == "final":  # 50.05-53.80 next winter the silent village also has doors on the crest
        fence_their(m, len(THEIR_Z) - 1)
        spindrift(fx, t, Z0, Z1, stop_x=FENCE_X - 0.4, n=500)

    elif shot == "ultima":  # 53.80-56.20 finally, some that don't slam
        fence_their(m, len(THEIR_Z) - 1)
        z = THEIR_Z[-1]
        set_down = ease(53.95, 54.5, t)
        o = V(FENCE_X, CREST_Y + 0.5 * (1 - set_down), z)
        wobble = 0.06 * sin(14 * max(t - 54.5, 0)) * np.exp(-2.5 * max(t - 54.5, 0)) * (t > 54.5)
        door(m, o, rot(pi / 2) @ tilt(wobble), 0)
        A = rot(-pi / 2)
        mo = V(FENCE_X - 0.8, CREST_Y, z + 0.1)
        lean = ease(54.6, 55.1, t)
        hands = [lerp(o + rot(pi / 2) @ V(-0.5, 1.3, -0.1), mo + A @ V(-0.42, 1.05, 0.15), lean), o + rot(pi / 2) @ V(0.45, 1.5 - 0.3 * lean, -0.1)]
        pose(m, t, owner, mo, -pi / 2, lean=0.12 * lean, hands=hands, id="owner-door", expression="smile" if t > 55.0 else "neutral")
        spindrift(fx, t, z - 8, z + 3, stop_x=FENCE_X - 0.4, n=200)


def fence_their(m, count):
    R = rot(pi / 2)
    for i, z in enumerate(THEIR_Z[:count]):
        door(m, V(FENCE_X, CREST_Y, z), R, i + 2)
        m.ball(V(FENCE_X - 0.9, CREST_Y, z), V(1.1, 0.9 + 0.2 * sin(i), 1.3), 24, 0, n=14, m=8)


B = base
C = V(FENCE_X, CREST_Y, 0)


def at(z, dx=0, dy=0):
    return (FENCE_X + dx, CREST_Y + dy, z)


SHOTS = [
    Shot("abertura", 0.0, [
        (-0.5, at(242.5, -1.6, 2.7), at(249.5, 0.8, 2.3), 34),
        (0.0, at(242.8, -1.6, 2.7), at(249.4, 0.8, 2.3), 34),
        (2.2, at(240.5, -4.0, 3.4), at(248.4, 0.6, 1.9), 40),
        (3.95, at(236.5, -9.0, 5.0), at(250.0, 0.4, 1.2), 50),
        (4.4, at(235.8, -9.6, 5.4), at(250.0, 0.4, 1.2), 50),
    ], light="alpine", shadow=((FENCE_X, CREST_Y, 252), 26)),
    Shot("canhao", 3.95, [
        (3.6, (-4.5, B + 2.8, 235.5), (6, B + 12.8, 262), 50),
        (3.95, (-4.4, B + 2.9, 235.7), (6, B + 12.8, 262), 50),
        (4.95, (-3.6, B + 4.0, 237.0), (10, B + 14.5, 262), 52),
        (6.6, (-2.0, B + 7.0, 238.5), (30, B + 22, 262), 58),
        (7.0, (-1.9, B + 7.2, 238.6), (31, B + 22.5, 262), 58),
    ], light="dawn", shadow=((10, B + 10, 262), 45), fast=((4.9, 5.4),)),
    Shot("vento", 6.6, [
        (6.3, at(222.0, -3.0, 1.4), at(240.0, 1.0, 1.6), 50),
        (6.6, at(222.5, -3.0, 1.4), at(240.0, 1.0, 1.6), 50),
        (8.7, at(226.0, -2.0, 2.2), at(244.0, 1.0, 1.6), 46),
        (9.1, at(226.5, -2.0, 2.3), at(244.0, 1.0, 1.6), 46),
    ], light="alpine", shadow=((FENCE_X, CREST_Y, 245), 30)),
    Shot("turistas", 8.7, [
        (8.3, (-12.5, B + 1.9, 157.0), (-3.6, B + 1.8, 161.6), 40),
        (8.7, (-12.4, B + 1.9, 157.2), (-3.6, B + 1.8, 161.6), 40),
        (11.25, (-11.4, B + 1.9, 158.2), (-3.6, B + 1.8, 161.6), 36),
        (11.6, (-11.3, B + 1.9, 158.3), (-3.6, B + 1.8, 161.6), 36),
    ], light="alpine", shadow=((-4, B, 161), 10)),
    Shot("artilheiro", 11.25, [
        (10.9, (9.4, B + 14.4, 258.4), (5.6, B + 14.5, 260.8), 40),
        (11.25, (9.35, B + 14.4, 258.45), (5.6, B + 14.5, 260.8), 40),
        (14.25, (8.8, B + 14.3, 259.0), (5.6, B + 14.5, 260.8), 36),
        (14.6, (8.75, B + 14.3, 259.05), (5.6, B + 14.5, 260.8), 36),
    ], light="alpine", shadow=((6, B + 12, 262), 8)),
    Shot("crava", 14.25, [
        (13.9, at(250.0, -4.2, 1.6), at(258.5, -0.4, 1.5), 42),
        (14.25, at(250.1, -4.2, 1.6), at(258.5, -0.4, 1.5), 42),
        (16.0, at(251.0, -4.6, 1.5), at(258.5, -0.4, 1.3), 40),
        (16.4, at(251.1, -4.6, 1.5), at(258.5, -0.4, 1.3), 40),
    ], light="alpine", shadow=((FENCE_X, CREST_Y, 258), 10)),
    Shot("muro", 16.0, [
        (15.6, (4.0, B + 2.4, 20.5), (19.0, B + 4.0, 33.0), 46),
        (16.0, (4.2, B + 2.5, 20.6), (19.0, B + 4.0, 33.0), 46),
        (17.8, (5.5, B + 2.8, 22.0), (18.5, B + 3.0, 32.0), 38),
        (19.75, (-2.0, B + 4.5, 16.0), (21.0, B + 8.0, 46.0), 54),
        (20.2, (-2.4, B + 4.6, 15.6), (21.0, B + 8.0, 46.0), 54),
    ], light="alpine", shadow=((15, B + 5, 40), 30)),
    Shot("ponte", 19.75, [
        (19.4, (-4.5, B + 2.7, 37.5), (-17.0, B + 1.9, 40.0), 34),
        (19.75, (-4.6, B + 2.7, 37.55), (-17.0, B + 1.9, 40.0), 34),
        (22.75, (-6.0, B + 2.6, 38.2), (-16.0, B + 1.9, 40.0), 32),
        (23.1, (-6.1, B + 2.6, 38.25), (-16.0, B + 1.9, 40.0), 32),
    ], light="alpine", shadow=((-15, B, 40), 14)),
    Shot("portas", 22.75, [
        (22.4, at(284.0, -4.5, 2.2), at(262.0, 0.0, 0.8), 46),
        (22.75, at(283.8, -4.5, 2.2), at(262.0, 0.0, 0.8), 46),
        (27.05, at(281.5, -6.0, 3.4), at(258.0, 0.0, 0.6), 44),
        (27.4, at(281.3, -6.1, 3.5), at(258.0, 0.0, 0.6), 44),
    ], light="alpine", shadow=((FENCE_X, CREST_Y, 265), 30)),
    Shot("cresce", 27.05, [
        (26.7, (-38, B + 2.4, 13), (34, B + 21, 66), 60),
        (27.05, (-37.8, B + 2.4, 13.4), (34, B + 21, 66), 60),
        (31.0, (-35, B + 2.2, 15), (34, B + 21, 66), 60),
        (31.4, (-34.8, B + 2.2, 15.2), (34, B + 21, 66), 60),
    ], light="alpine", shadow=((25, B + 10, 67), 70)),
    Shot("queda", Q, [(k + Q, e, a, f) for k, e, a, f in [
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
        (5.9, (-22, B + 13, 53), (8, B + 12, 70), 58),
        (6.6, (-20, B + 20, 60), (9.6, B + 16.6, 74), 32),
        (7.2, (-19, B + 20.5, 61), (9.6, B + 16.8, 74), 28),
        (7.7, (-19, B + 20.5, 61), (9.6, B + 16.8, 74), 28),
    ]], light="alpine", shadow=((25, B + 10, 67), 70), sd=0.14, fast=((3.0 + Q, 5.9 + Q),), rush=((3.6 + Q, 4.6 + Q),)),
    Shot("espera", 38.2, [
        (37.8, (0.5, B + 19.6, 66.8), (9.6, B + 18.7, 74), 26),
        (38.2, (0.6, B + 19.6, 66.9), (9.6, B + 18.7, 74), 26),
        (39.65, (2.0, B + 19.3, 68.0), (9.6, B + 18.7, 74), 22),
        (40.0, (2.1, B + 19.3, 68.1), (9.6, B + 18.7, 74), 22),
    ], light="alpine", shadow=((9.6, B + 17, 74), 8)),
    Shot("folhas", 39.65, [
        (39.3, (-5.2, B + 1.2, -77.2), (-9.4, B + 0.35, -70.5), 44),
        (39.65, (-5.25, B + 1.2, -77.15), (-9.4, B + 0.35, -70.5), 44),
        (43.7, (-6.6, B + 0.9, -76.0), (-9.7, B + 0.3, -70.2), 38),
        (44.0, (-6.65, B + 0.9, -75.95), (-9.7, B + 0.3, -70.2), 38),
    ], light="alpine", shadow=((-10, B, -70), 10)),
    Shot("cornija", 43.7, [
        (43.3, (44.5, B + 30.0, 47.0), (52.0, B + 31.6, 66), 44),
        (43.7, (44.55, B + 30.0, 47.2), (52.0, B + 31.6, 66), 44),
        (45.95, (45.5, B + 30.4, 50.0), (52.0, B + 31.6, 66), 40),
        (46.3, (45.55, B + 30.4, 50.2), (52.0, B + 31.6, 66), 40),
    ], light="alpine", shadow=((52, CREST_Y, 67), 20)),
    Shot("toldo", 45.95, [
        (45.6, (-29.5, B + 6.6, -107.5), (-21.3, B + 3.2, -100.0), 42),
        (45.95, (-29.4, B + 6.6, -107.4), (-21.3, B + 3.2, -100.0), 42),
        (48.4, (-28.4, B + 6.0, -106.2), (-21.6, B + 3.0, -100.0), 40),
        (50.05, (-28.0, B + 5.8, -105.8), (-21.6, B + 2.9, -100.0), 40),
        (50.4, (-27.9, B + 5.8, -105.7), (-21.6, B + 2.9, -100.0), 40),
    ], light="alpine", shadow=((-21, B + 2, -100), 10)),
    Shot("final", 50.05, [
        (49.7, (-36, B + 2.2, 15), (34, B + 21, 66), 60),
        (50.05, (-35.6, B + 2.4, 15.4), (34, B + 21.5, 66), 60),
        (53.8, (-20.0, B + 9.0, 22.0), (45, B + 28, 66), 52),
        (54.2, (-19.0, B + 9.4, 22.5), (45, B + 28, 66), 52),
    ], light="alpine", shadow=((25, B + 10, 67), 70)),
    Shot("ultima", 53.8, [
        (53.4, at(75.0, -4.4, 1.6), at(83.0, -0.4, 1.4), 40),
        (53.8, at(75.1, -4.4, 1.6), at(83.0, -0.4, 1.4), 40),
        (56.2, at(76.4, -3.9, 1.5), at(83.0, -0.4, 1.4), 36),
        (56.6, at(76.5, -3.9, 1.5), at(83.0, -0.4, 1.4), 36),
    ], light="alpine", shadow=((FENCE_X, CREST_Y, 82), 10)),
]

scene = Scene(
    length=56.2,
    fps=30,
    shots=SHOTS,
    audio_start=0.0,
    world=world_mesh,
    animate=animate,
    cast=(mayor, gunner, owner, guest, fur),
    signs=("•   G R A N D   H O T E L   •", "SILENCE", "BAKERY"),
    cues=[
        (0.0, "wind"), (1.0, "step"), (2.0, "step"), (3.0, "step"),
        (4.95, "thump"), (5.3, "rumble"), (6.6, "wind"),
        (12.5, "chime"), (15.2, "thump"),
        (19.8, "step"), (20.6, "step"), (21.4, "step"), (22.2, "step"),
        (22.8, "wind"), (27.1, "wind"),
        (Q + 0.0, "wind"), (Q + T_POUSA, "step"), (Q + T_QUEBRA - 0.05, "crack"), (Q + T_QUEBRA, "thump"),
        (Q + 3.3, "rumble"), (Q + T_MURO, "thump"), (Q + T_HOTEL, "thump"), (Q + 6.75, "step"),
        (39.1, "click"), (39.8, "wind"), (43.8, "wind"),
        (48.55, "step"), (49.05, "pass"),
        (50.1, "wind"), (54.5, "step"), (55.2, "chime"),
    ],
)
