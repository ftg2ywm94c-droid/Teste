"""E se? · A vila do silêncio. Calibração privada (NÃO POSTAR).

Tempo da cena = tempo da narração (audio_start 0). Voz fixa Luciano, 57,99 s. Âncoras (words.json, travadas):
ponte 2.90 · Bruno 5.75 · dispara 7.23 · desce 10.23 · prefeito 13.12 · estrondo 14.50 · proíbe 16.20 ·
silêncio 20.00 · sinos 20.99 · portas 22.18 · hotel 23.78 · frear 28.76 · fracas 32.22 · carro 34.60 ·
punhado 36.76 · freada 39.74 · para-brisa 41.28 · escova 43.27 · freou 48.40 · avalanche 49.65 ·
hotel 53.94 · canhão 55.64 · pijama 57.27

Mundo: examples/avalanche (vila, desfiladeiro, ponte, hotel, torre, padaria) + a estrada do teste do carro.
Reaproveitado: o voo da avalanche da referência (retemporizado) e a sequência do carro já aprovada
(stories/avalanche-pt, retemporizada). O resto é novo.
"""

import json
import os
import runpy
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

import examples.avalanche.scene as A
from engine.animation import gesture, walk
from engine.camera import Shot
from engine.characters import pose
from engine.characters.presets import driver, fur, guest, gunner, mayor, owner
from engine.core import V, align, ease, lerp, rot, tilt, unit, up
from engine.effects import slab
from engine.environments import bell
from engine.scene import Scene

HERE = Path(__file__).parent
CAR = runpy.run_path(str(HERE.parent / "avalanche-pt" / "scene.py"))
B = A.base
LENGTH = 58.6

# ---------------------------------------------------------------- places
TOWER = V(-82.0, B + 12.0, 94.0)  # top deck of the clock tower
BRIDGE = V(-41.0, B + 0.24, 94.0)
HIT = A.world(-8.0, 0.3, 8.0)  # across the gorge: the slope above the hotel, far from the houses
T_FIRE, T_HIT = 0.83, 3.7  # hook: "dispara" 0.83; the impact lands with "desce" (3.83), far above the houses
SQUARE = V(-12.0, B, 88.0)
OWNER_O = V(-15.0, B, 89.6)
BELL_O = V(-6.5, B, 94.5)
DOOR_O = V(-8.0, B, 76.0)
MAYOR_HOME = V(-11.8, B, 71.8)
LAYERS_O = A.world(-70.0, 0.0, 38.0)
TABLE_O = V(-9.0, B, 93.0)


def warp(pairs):
    """Monotone smooth map between two clocks (new narration time <-> old clip time)."""
    a, b = np.array(pairs, float).T
    f = PchipInterpolator(a, b)
    s0 = (b[1] - b[0]) / (a[1] - a[0])
    s1 = (b[-1] - b[-2]) / (a[-1] - a[-2])

    def g(x):
        if x < a[0]:
            return float(b[0] + (x - a[0]) * s0)
        if x > a[-1]:
            return float(b[-1] + (x - a[-1]) * s1)
        return float(f(x))

    return g


# ---------------------------------------------------------------- props
def suitcase(m, hand, R, k=32):
    m.box(hand + R @ V(0, -0.45, 0), V(0.64, 0.5, 0.24), k, 0, R)
    m.box(hand + R @ V(0, -0.45, 0), V(0.66, 0.06, 0.25), 35, 0, R)
    m.rod(hand + R @ V(-0.1, -0.18, 0), hand + R @ V(0.1, -0.18, 0), 0.03, 35, 0, 6)


def tourist_walk(m, t, o, yaw, key, spec, k, cadence=2.1, stride=0.8, tiptoe=False):
    """walk() with a suitcase in the right hand (hand position recomputed exactly as walk() does)."""
    A_ = rot(yaw)
    phase = t * cadence
    pos = o + A_[:, 2] * phase * stride
    swing = cos(phase * pi)
    hand = pos + A_ @ V(0.476, 1.52 + 0.13 * swing**2, 0.12 + swing * 0.48)
    walk(m, t, spec, o, yaw=yaw, stride=stride, cadence=cadence, id=key,
         expression="squint" if tiptoe else "smile", nod=0.12 if tiptoe else 0)
    suitcase(m, hand, A_, k)


CS = 1.4  # cannon scale: wheel up to Bruno's waist
TRUNNION = TOWER + V(0.2, 0.62 * CS, -1.6)
BARREL = 1.7 * CS


def cannon_dir():
    return unit(HIT - (TRUNNION + V(0.0, 0.6, 0.0)) + up * 40.0)


def muzzle():
    return TRUNNION + cannon_dir() * BARREL


def cannon(m, T, fire=T_FIRE, banned=False):
    """A real cannon: banded barrel on a wooden carriage with two spoked wheels."""
    k = CS
    d = cannon_dir()
    flat = unit(V(d[0], 0, d[2]))
    side = unit(np.cross(up, flat))
    F = np.column_stack((side, up, flat))
    kick = 0.25 * k * np.exp(-10 * max(T - fire, 0)) * (T > fire)
    o = TRUNNION - flat * kick
    R = align(d)
    m.shape(o - d * 0.55 * k, [k * r for r in (0.22, 0.33, 0.33, 0.29, 0.25, 0.23, 0.27, 0.27, 0.16)],
            [k * h for h in (0.0, 0.08, 0.35, 0.6, 1.2, 2.05, 2.1, 2.25, 2.25)], 8, 0, R, 20)
    for y in (0.3, 0.95, 1.65):
        m.shape(o - d * 0.55 * k + d * y * k, [k * (0.34 - 0.04 * y)] * 2, [0.0, 0.07 * k], 48, 0, R, 20)
    m.ball(o - d * 0.62 * k, 0.13 * k, 48, n=10)  # cascabel knob
    CAR["hero"](m, "cannon_carriage", o, F, scale=k)  # stepped cheeks, spoked wheels, trail: modelled in Blender
    if banned:  # red ring with a slash, hung on the barrel
        c = muzzle() - d * 0.3 + V(0, 0.12, 0)
        Rr = align(unit(d * 0.3 + V(0, 0.15, 0) - flat))
        Rr = align(-flat)
        for j in range(24):
            a0, a1 = 2 * pi * j / 24, 2 * pi * (j + 1) / 24
            m.rod(c + Rr @ V(0.5 * cos(a0), 0, 0.5 * sin(a0)), c + Rr @ V(0.5 * cos(a1), 0, 0.5 * sin(a1)), 0.065, 32, 0, 6)
        m.rod(c + Rr @ V(-0.35, 0, -0.35), c + Rr @ V(0.35, 0, 0.35), 0.065, 32, 0, 6)
        m.ball(c, (0.45, 0.01, 0.45), 13, R=Rr, n=16)
    return muzzle()


def shell_pos(T):
    s = (T - T_FIRE) / (T_HIT - T_FIRE)
    return lerp(muzzle(), HIT, s) + up * 40.0 * s * (1 - s)


def shell_vel(T):
    e = 1e-3
    return (shell_pos(T + e) - shell_pos(T - e)) / (2 * e)


def shell(m, T):
    """Matte black cannonball, sized to the barrel (radius 0.24)."""
    m.ball(shell_pos(T), 0.24, 8, 0.1, n=18)


def mayor_pose(m, t, o, yaw, key, expression=None, hands=None, turn=0.0, bob=0.0, nod=0.0):
    return pose(m, t, mayor, o, yaw, turn=turn, nod=nod, bob=bob, hands=hands, id=key, expression=expression)


def padded_door(m, T):
    o = DOOR_O
    m.box(o + V(0, 2.6, -0.3), (5.2, 5.2, 0.5), 47, 0.6)  # wall
    m.box(o + V(0, 1.7, 0.0), (2.0, 3.4, 0.18), 44, 0.3)  # frame
    for i in range(3):
        for j in range(5):
            c = o + V(-0.58 + 0.58 * i, 0.45 + 0.6 * j, 0.18)
            puff = 1 + 0.06 * sin(6 * T + i + 2 * j)
            m.ball(c, V(0.32, 0.32, 0.14) * puff, 32, 0.2 * ((i + j) % 2), n=12)
            m.ball(c + V(0.29, 0.3, 0.08), 0.04, 48, n=6)
    m.ball(o + V(0.7, 1.6, 0.36), 0.08, 48, n=8)
    m.box(o + V(0, 3.62, 0.05), (2.3, 0.22, 0.4), 32)


CUT_Z = np.linspace(-7.0, 7.0, 57)  # along the cut face (local z)
FACE_N = np.broadcast_to(np.array([-1.0, 0.0, 0.0]), (2, len(CUT_Z), 3))  # the cut faces -x, toward the alpine sun


def stratum_y(i, z):
    """Height of the top of layer i along the cut: strata follow the slope (down toward +z) with a soft wave."""
    base = 0.62 * i + 0.1 * np.sin(i * 2.3)
    return base - 0.16 * z + 0.11 * np.sin(0.85 * z + i * 1.7) + 0.05 * np.sin(2.1 * z + i)


def strata(m, o, n_layers, crack=0.0, grow=0.0, weak_i=2):
    """Mountain cut seen from the side: wavy layers (white / blue snow), the weak one orange and granular.
    crack 0..1 runs a dark zigzag along the weak layer; grow 0..1 builds the next layer on top."""
    o = np.asarray(o, float)
    lo = stratum_y(0, CUT_Z) - 1.6
    top = None
    for i in range(n_layers + 1):
        hi = stratum_y(i + 1, CUT_Z) - (0.3 if i == weak_i else 0.0)
        if i == weak_i:
            hi = lo + 0.34
        if i == n_layers:
            if grow < 0.02:
                break
            hi = lo + (hi - lo) * grow
        p = np.stack([np.stack([np.zeros_like(CUT_Z), lo, CUT_Z], 1), np.stack([np.zeros_like(CUT_Z), hi, CUT_Z], 1)])
        k, c = (14, 0.5) if i == weak_i else ((13, 0.0) if i % 2 else (24, 0.25 + 0.5 * (i % 3) / 2))
        m.add(p + o, k, c, n=FACE_N.copy())
        m.add(np.stack([p[1], p[1] + [0.0, -0.035, 0.0]]) + o + [-0.01, 0, 0], 35, 0.3, n=FACE_N.copy())  # thin seam
        if i == weak_i:  # grains in the weak layer
            rng = np.random.default_rng(3)
            for g in range(70):
                z = rng.uniform(-6.5, 6.5)
                y = np.interp(z, CUT_Z, lo) + rng.uniform(0.06, 0.28)
                m.ball(o + V(-0.04, y, z), (0.03, 0.055, 0.055), 31 if g % 3 else 44, 0.3, n=6, m=4)
            weak_mid = (lo + hi) / 2
        lo, top = hi, hi
    # snow surface on top of the cut, receding into the mountain (+x)
    xs = np.linspace(0.0, 9.0, 6)
    surf = np.stack([np.stack([np.full_like(CUT_Z, x), top + 0.02 + 0.25 * np.sin(0.5 * x + CUT_Z * 0.3) * x / 9, CUT_Z], 1)
                     for x in xs])
    m.add(surf + o, 24, 0.15)
    for z in np.linspace(-6, 6, 7):  # soft pillow lip along the edge
        m.ball(o + V(0.2, np.interp(z, CUT_Z, top) + 0.05, z), (0.35, 0.18, 1.2), 24, 0.15, n=10, m=6)
    if crack > 0:  # zigzag crack along the weak layer, opening from the left
        zz = np.linspace(-3.2, -3.2 + 6.8 * crack, max(2, int(26 * crack)))  # runs across the framed part of the cut
        ys = np.interp(zz, CUT_Z, weak_mid) + 0.11 * np.where(np.arange(len(zz)) % 2, 1, -1)
        for j in range(len(zz) - 1):
            m.rod(o + V(-0.06, ys[j], zz[j]), o + V(-0.06, ys[j + 1], zz[j + 1]), 0.045, 35, 0, 6)
        return o + V(-0.1, ys[-1], zz[-1]), top
    return None, top


def arrow(m, tail, head, k=32):
    d = unit(head - tail)
    m.rod(tail, head - d * 0.45, 0.09, k, 0, 10)
    m.shape(head - d * 0.5, [0.25, 0.01], [0, 0.5], k, 0, align(d), 14)


def diorama(m, T):
    o = TABLE_O
    m.box(o + V(0, 2.3, 0), (9.5, 0.25, 7.0), 44, 0.2)  # table top
    for x in (-4.4, 4.4):
        for z in (-3.1, 3.1):
            m.box(o + V(x, 1.1, z), (0.3, 2.2, 0.3), 44, 0.5)
    top = o + V(0, 2.43, 0)
    # layered block (scaled-down cross-section)
    y = 0.0
    for i, (h, k, c) in enumerate([(0.35, 24, 0.1), (0.3, 24, 0.7), (0.16, 14, 0.5), (0.3, 24, 0.35), (0.34, 24, 0.85)]):
        m.box(top + V(0, y + h / 2, 0), (7.0, h, 5.0), k, c)
        y += h
    g = top + V(0, y, 0)
    # mini village: houses, the tower, the hotel and the bridge
    rng = np.random.default_rng(11)
    for i in range(9):
        x, z = rng.uniform(-3, 2.6), rng.uniform(-1.9, 1.9)
        hw = rng.uniform(0.38, 0.55)
        m.box(g + V(x, hw * 0.6, z), (hw * 1.4, hw * 1.2, hw * 1.2), 47, rng.random())
        m.box(g + V(x, hw * 1.25, z), (hw * 1.5, hw * 0.25, hw * 1.3), 24, 0.2)
        m.box(g + V(x + 0.15, hw * 0.65, z + hw * 0.61), (0.14, 0.18, 0.02), 34)
    m.shape(g + V(-2.6, 0, -1.4), [0.32, 0.32, 0.38, 0.01], [0, 1.5, 1.55, 1.95], 44, 0, rot(0), 14)
    m.box(g + V(2.7, 0.6, 0.5), (0.9, 1.2, 1.8), 31)
    m.box(g + V(2.7, 1.25, 0.5), (1.0, 0.12, 1.9), 32)
    for k in range(3):
        m.box(g + V(2.25, 0.45 + 0.3 * k, 0.5), (0.02, 0.12, 1.5), 34)
    for i in range(16):
        m.ball(g + V(rng.uniform(-3.3, 3.3), 0.12, rng.uniform(-2.3, 2.3)), (0.12, 0.35, 0.12), 23, n=8)
    for i in range(int(14 * ease(56.0, 57.0, T))):
        a = i * 2.39
        m.ball(g + V(3.2 * cos(a) * 0.9, 0.05, 2.2 * sin(a) * 0.9), 0.08, 24, n=6)


# ---------------------------------------------------------------- reused clips
# Avalanche flight of the reference (local 0..8.7), retimed to "até o dia em que o esquiador freou ... sobre o hotel"
AV = warp([(47.0, 2.3), (48.40, 3.60), (49.65, 4.41), (53.94, 7.19), (54.6, 7.9)])
AV_INV = warp([(2.3, 47.0), (3.60, 48.40), (4.41, 49.65), (7.19, 53.94), (7.9, 54.6)])
# Skier carving (local 1.5..3.4) for "Nem o esquiador estrela pode frear"
SK = warp([(27.2, 0.8), (28.76, 1.9), (29.62, 2.5)])
SK_INV = warp([(0.8, 27.2), (1.9, 28.76), (2.5, 29.62)])
# Car sequence (old narration clock of stories/avalanche-pt) -> new narration
_car_old = [15.3, 15.5, 17.1, 18.0, 19.4, 20.5, 22.2, 23.1, 23.7, 24.75]
_car_new = [33.15, 33.31, 34.60, 35.19, 36.76, 37.59, 39.74, 40.54, 41.28, 42.32]
CAR_OLD = warp(list(zip(_car_new, _car_old)))
CAR_NEW = warp(list(zip(_car_old, _car_new)))


def clip_keys(keys, inv, t0, t1):
    out = []
    for k in sorted(keys, key=lambda k: k[0]):
        nt = inv(k[0])
        if t0 - 0.6 <= nt <= t1 + 0.6 and (not out or nt > out[-1][0] + 1e-4):
            out.append((nt,) + tuple(k[1:]))
    return out


GUEST_MOVE = {(66.5, 1.939): (58.5, 1.939), (70.5, 1.939): (74.5, 1.939),  # guests moved to windows clear of the captions
              (70.5, 6.289): None, (74.5, 6.289): None}  # two upper guests left out of this film


def run_reference(m, t_local):
    real = m.shot
    m.shot = "flight"
    orig = A.tourist

    def moved(m_, t_, z, floor, who):
        new = GUEST_MOVE.get((z, floor), (z, floor))
        if new is None:  # not drawn; its cup steam goes under the ground, out of sight
            return V(5.58, B - 60.0, z)
        return orig(m_, t_, new[0], new[1], who)

    A.tourist = moved
    try:
        A.animate(m, t_local)
    finally:
        A.tourist = orig
        m.shot = real


# ---------------------------------------------------------------- shot timing (narration seconds)
CUTS = [
    ("torre", 0.0),
    ("projetil", 1.05),
    ("encosta", 4.85),
    ("abertura", 6.38),
    ("bruno", 11.9),
    ("prefeito", 12.62),
    ("proibe", 15.05),
    ("irmao", 17.25),
    ("sinos", 20.85),
    ("portas", 22.05),
    ("hotel", 23.62),
    ("quieto", 25.0),
    ("estrela", 27.2),
    ("camadas", 29.5),
    ("carro", CAR_NEW(15.3)),
    ("punhado", CAR_NEW(17.95)),
    ("bloco", CAR_NEW(20.45)),
    ("freio", CAR_NEW(22.1)),
    ("parabrisa", CAR_NEW(23.0)),
    ("escova", 42.32),
    ("inverno", 44.25),
    ("avalanche", 47.0),
    ("culpado", 54.6),
    ("maquete", 56.35),
]
CAR_SHOTS = {"carro", "punhado", "bloco", "freio", "parabrisa"}
START = dict(CUTS)
END = {n: (CUTS[i + 1][1] if i + 1 < len(CUTS) else LENGTH) for i, (n, _) in enumerate(CUTS)}


def span(name, step=0.12):
    return np.arange(START[name] - 0.4, END[name] + 0.45, step)


# ---------------------------------------------------------------- camera keys
def walker_at(T):
    return BRIDGE + V(-14.0 + 2.1 * 0.8 * T, 1.0, 0)


def k_abertura():
    keys = []
    for T in span("abertura"):
        u = ease(6.38, 9.0, T)
        e0 = BRIDGE + V(-28.0, 21.0, -20.0)
        a0 = BRIDGE + V(-6.0, 0.0, 4.0)
        walker = walker_at(T)
        e1 = walker + V(4.2 - 0.3 * (T - 6.38), 1.3, -5.8 + 0.2 * (T - 6.38))
        mid = lerp(e0, e1, u) + up * 3.0 * sin(pi * u)
        keys.append((T, tuple(mid), tuple(lerp(a0, walker, ease(6.6, 8.8, T))), lerp(52, 48, u)))
    return keys


def k_torre():
    """0.00-1.05: already at the cannon, Bruno beside it, sunset; slight push-in through the shot."""
    keys = []
    for T in span("torre"):
        u = ease(-0.4, 1.4, T)
        c = TOWER + V(0.7, lerp(0.5, 0.6, u), -1.0)
        eye = TOWER + lerp(V(-3.6, 3.3, -8.4), V(-3.0, 3.0, -7.4), u)  # from the open south side, clear of the posts
        keys.append((T, tuple(eye), tuple(c), 46))
    return keys


def k_bruno():
    """11.9-12.62: back to the tower on "é o Bruno"."""
    keys = []
    for T in span("bruno"):
        u = ease(START["bruno"] - 0.4, END["bruno"] + 0.45, T)
        a = lerp(-0.95, -0.6, u)
        c = TOWER + V(1.3, 2.4, -0.3)
        eye = c + V(sin(a) * lerp(5.0, 3.8, u), lerp(0.6, 0.3, u), -cos(a) * lerp(5.0, 3.8, u))
        keys.append((T, tuple(eye), tuple(c), 48))
    return keys


def k_projetil():
    """Behind the ball, then brakes (soft minimum) ~23 m before the impact and rises: the ball always stays ahead of
    the camera and flies away from it into the slope, the impact reads whole, far from the houses."""
    keys = []
    span_m = float(np.linalg.norm(HIT - muzzle()))
    lead, stop, k = 4.4 / span_m, 1.0 - 23.0 / span_m, 0.035
    for T in span("projetil", 0.08):
        sb = (max(T, T_FIRE + 0.15) - T_FIRE) / (T_HIT - T_FIRE)
        a_, b_ = sb - lead, stop
        sc = -k * np.log(np.exp(-a_ / k) + np.exp(-b_ / k))
        path = lerp(muzzle(), HIT, sc) + up * 40.0 * sc * (1 - sc)
        v = unit(shell_vel(T_FIRE + 0.15 + sc * (T_HIT - T_FIRE - 0.15)))
        side = -unit(np.cross(v, up))
        rise = ease(T_HIT - 1.3, T_HIT + 0.2, T)
        eye = path + side * lerp(0.5, 3.0, rise) + up * lerp(1.25, 9.0, rise)
        p = shell_pos(min(T, T_HIT))
        aim = lerp(p + v * 4.0 - up * 0.1, HIT + V(0, 0.6, 0), ease(T_HIT - 1.4, T_HIT - 0.2, T))
        aim = aim + V(0, -1.2, -4.0) * ease(T_HIT + 0.3, T_HIT + 2.6, T)  # follow the loose snow down
        keys.append((T, tuple(eye), tuple(aim), lerp(46, 50, rise)))
    return keys


def k_encosta():
    """'longe das casas': from up the slope, beyond the impact, looking down the slide to the hotel and the
    village far below; the loose snow runs in the foreground and stops well short of the houses."""
    keys = []
    for T in span("encosta"):
        u = ease(START["encosta"], END["encosta"], T)
        eye = HIT + lerp(V(-8.0, 15.0, -15.0), V(-7.0, 13.0, -12.5), u)
        aim = HIT + lerp(V(3.0, -7.0, 24.0), V(4.0, -8.5, 27.0), u)
        keys.append((T, tuple(eye), tuple(aim), 50))
    return keys


def k_prefeito():
    keys = []
    for T in span("prefeito"):
        u = ease(START["prefeito"], END["prefeito"], T)
        c = MAYOR_HOME + V(0, 2.6, 0)
        a = lerp(-0.5, 0.25, u)
        r = lerp(7.5, 4.2, u)
        shake = 0.0
        eye = c + V(sin(a) * r + shake, lerp(1.6, 0.4, u), cos(a) * r)
        keys.append((T, tuple(eye), tuple(c), 48))
    return keys


def k_proibe():
    keys = []
    for T in span("proibe"):
        u = ease(START["proibe"], END["proibe"], T)
        a = lerp(-0.35, 0.25, u)
        c = TOWER + V(0.0, 2.0, -0.6)
        eye = c + V(sin(a) * 6.2, lerp(1.6, 0.7, u), -cos(a) * 6.2)
        keys.append((T, tuple(eye), tuple(c), 50))
    return keys


def k_irmao():
    keys = []
    for T in span("irmao"):
        u = ease(START["irmao"], 20.4, T)
        c = OWNER_O + V(lerp(0.4, 1.3, ease(19.4, 20.3, T)), lerp(2.4, 3.3, ease(19.4, 20.3, T)), 0)
        eye = OWNER_O + V(lerp(3.5, 1.2, u), lerp(2.2, 2.7, u), lerp(8.6, 6.0, u))
        keys.append((T, tuple(eye), tuple(c), 50))
    return keys


def k_sinos():
    keys = []
    for T in span("sinos"):
        u = ease(START["sinos"], END["sinos"], T)
        a = lerp(-0.7, 0.6, u)
        c = BELL_O + V(0, 2.4, 0)
        eye = c + V(sin(a) * 3.4, lerp(0.6, 0.2, u), cos(a) * 3.4)
        keys.append((T, tuple(eye), tuple(c), 46))
    return keys


def k_portas():
    keys = []
    for T in span("portas"):
        u = ease(START["portas"], END["portas"], T)
        c = DOOR_O + V(lerp(0.3, 0.6, u), 1.7, 0.2)
        eye = DOOR_O + V(lerp(-1.8, 1.4, u), lerp(2.6, 2.3, u), lerp(7.3, 7.5, u))  # pulled back: the whole padded door reads
        keys.append((T, tuple(eye), tuple(c), 54))
    return keys


HOTEL_SIGN = V(2.9, B + 7.4, 58.6)


def k_hotel():
    keys = []
    for T in span("hotel"):
        u = ease(START["hotel"], END["hotel"], T)
        eye = HOTEL_SIGN + V(lerp(-6.5, -4.4, u), lerp(-3.4, -1.0, u), lerp(-9.5, -6.6, u))
        aim = lerp(HOTEL_SIGN + V(1.5, 1.0, 4.0), HOTEL_SIGN + V(0.3, 0, 0), u)
        keys.append((T, tuple(eye), tuple(aim), 50))
    return keys


def k_quieto():
    keys = []
    for T in span("quieto"):
        lead = BRIDGE + V(-6.0 + 0.45 * 1.3 * (T - 25.0), 1.3, 0)
        u = ease(START["quieto"], END["quieto"], T)
        eye = lead + V(lerp(4.5, 2.4, u), lerp(0.2, 0.9, u), lerp(3.8, 4.6, u))
        keys.append((T, tuple(eye), tuple(lead + V(-0.6, 0.4, 0)), 48))
    return keys


def k_camadas():
    """29.5-33.15: from above the slope down to the cut face; the crack runs along the weak layer."""
    keys = []
    for T in span("camadas"):
        u = ease(START["camadas"], 31.8, T)
        v = ease(31.8, END["camadas"], T)
        aim = LAYERS_O + lerp(lerp(V(2.0, 3.0, 0.5), V(0.0, 1.8, 0.0), u), V(0.0, 1.35, 1.2), v)
        eye = LAYERS_O + lerp(lerp(V(-9.5, 9.0, -7.0), V(-9.0, 3.2, -2.5), u), V(-7.4, 2.2, -0.6), v)
        keys.append((T, tuple(eye), tuple(aim), lerp(52, 46, u)))
    return keys


def k_escova():
    keys = []
    for T in span("escova"):
        u = ease(START["escova"], END["escova"], T)
        c = muzzle() + V(0, -0.2, 0)
        a = lerp(-1.4, -0.75, u)
        eye = c + V(sin(a) * lerp(6.5, 3.4, u), lerp(1.8, 0.7, u), -cos(a) * lerp(6.5, 3.4, u))
        keys.append((T, tuple(eye), tuple(c), 48))
    return keys


def k_inverno():
    """44.25-47.0: the same cut, new layers piling up night after night; the camera rises with the pile."""
    keys = []
    for T in span("inverno"):
        u = ease(START["inverno"], END["inverno"] + 0.6, T)
        aim = LAYERS_O + V(0.0, lerp(2.4, 4.6, u), lerp(0.8, 0.0, u))
        eye = LAYERS_O + V(lerp(-10.0, -11.0, u), lerp(3.4, 6.4, u), lerp(-2.5, 1.5, u))
        keys.append((T, tuple(eye), tuple(aim), 52))
    return keys


CROWD = MAYOR_HOME + V(0, 0, 5.0)


def k_culpado():
    keys = []
    for T in span("culpado"):
        u = ease(START["culpado"], END["culpado"], T)
        c = CROWD + V(0, 2.6, 0)
        eye = CROWD + V(lerp(-2.0, 0.6, u), lerp(3.4, 2.9, u), lerp(6.8, 4.2, u))
        keys.append((T, tuple(eye), tuple(c), 48))
    return keys


MAQ_HOLD = 57.75  # the camera settles here and holds the last image to the end


def maquete_cam(T):
    u = ease(START["maquete"], MAQ_HOLD, T)
    c = TABLE_O + V(lerp(0.3, -2.0, u), lerp(0.1, 2.2, u), lerp(3.9, 3.0, u))  # low aim first: body above captions
    a = lerp(-1.25, np.radians(-75.0), u)  # ends on the west side, high, clear of the houses: the whole mayor (~24 %
    r = lerp(7.8, 8.4, u ** 0.8)  # of the frame, feet above the caption band), the diorama village on his left
    return c + V(sin(a) * r, lerp(1.4, 10.0, u), cos(a) * r), c, lerp(46, 46, u)


def k_maquete():
    return [(T,) + tuple(tuple(x) if np.ndim(x) else x for x in maquete_cam(T)) for T in span("maquete")]


# ---------------------------------------------------------------- animation
def animate(m, T):
    fx = m.air
    shot = m.shot

    if shot in CAR_SHOTS:
        CAR["animate"](m, CAR_OLD(T) - CAR["OFF"])
        return
    if shot == "avalanche":
        run_reference(m, AV(T))
        return
    if shot == "estrela":
        run_reference(m, SK(T))
        return

    A.background(m, fx, T)
    m.uniforms.update(front=A.front(0))
    night = shot in ("escova", "inverno")
    fx.snow(m.eye, T, count=520 if night else 260, span=15 if night else 14)

    if shot in ("torre", "projetil", "bruno", "proibe", "escova"):
        cannon(m, T, banned=shot == "escova" or (shot == "proibe" and T > 16.2))

    if shot == "abertura":
        for i, (dz, spec, k) in enumerate([(-0.7, guest, 32), (0.75, fur, 35), (0.0, guest, 48)]):
            o = BRIDGE + V(-14.0 - 2.6 * i, 0, dz)
            tourist_walk(m, T, o, pi / 2, f"tur{i}", spec, k)
        return

    if shot == "bruno":
        wave = gesture(T, 12.0, 12.6)
        hand = TOWER + V(1.9, lerp(1.6, 2.9, wave), -0.2 + 0.25 * sin(14 * T) * wave)
        pose(m, T, gunner, TOWER + V(1.45, 0, -0.25), -2.6, turn=0.2, hands=(TOWER + V(0.9, 1.5, -0.6), hand),
             id="bruno5", expression="smile")
        return

    if shot == "torre":
        fire = ease(T_FIRE - 0.35, T_FIRE - 0.05, T)
        hand = TOWER + V(0.9, 1.2 + 0.3 * fire, -0.4)
        pose(m, T, gunner, TOWER + V(1.45, 0, -0.25), -2.3, turn=-0.2 * fire, hands=(hand + V(0, 0.9, 0), hand),
             id="bruno1", expression="determined" if T < T_FIRE else "smile")
        if T > T_FIRE:
            age = (T - T_FIRE) / 1.2
            fx.powder(muzzle() + cannon_dir() * 1.2, min(age, 0.99), 2.2)
            fx.smoke(muzzle() + cannon_dir() * 0.8, T - T_FIRE, 0.9)
            m.uniforms.update(flash=max(0.0, 1 - (T - T_FIRE) * 6), burst=tuple(muzzle()))
            if T < T_FIRE + 0.6:
                shell(m, T)
        return

    if shot in ("projetil", "encosta"):
        if T < T_HIT:
            shell(m, T)
            for j in range(14):  # trail of snow and smoke behind the ball
                q = shell_pos(T - 0.03 * (j + 1)) + V(0.08 * sin(j * 2.1), 0.08 * cos(j * 1.7), 0.08 * sin(j * 3.3))
                fx.emit(q, 0.1 + 0.035 * j, max(0.05, 0.55 - 0.035 * j), 1 if j % 3 else 2, j * 0.37)
        else:
            age = (T - T_HIT) / 1.8
            if age < 1:
                fx.powder(HIT, age, 6.0)
            # the small controlled slide: a powder river running down, far from the houses
            for j in range(10):
                s = (T - T_HIT - 0.08 * j) / 3.2
                if 0 < s < 1:
                    q = HIT + V(2.0 * sin(j * 1.7), 0, 0) + V(0, -4.0 * s, 10.0 * s)
                    q[1] = float(A.height(q[2])) + 0.6
                    fx.powder(q, min(0.98, 0.35 + 0.5 * s), 3.6)
            for i in range(8):
                s = (T - T_HIT) / 3.0
                if 0 < s < 1:
                    q = HIT + V(1.6 * sin(i * 2.1), 0, 9.0 * s * (0.7 + 0.06 * i))
                    q[1] = float(A.height(q[2])) + 0.35
                    slab(m, i * 13 % 129, q, V(0.5, 0.35, 0.45), rot(i + 3 * s) @ tilt(4 * s))
        return

    if shot == "prefeito":
        boom = ease(14.45, 14.62, T)
        jump = 0.45 * sin(pi * min(1, max(0, (T - 14.5) / 0.35)))
        ears = None
        o = MAYOR_HOME
        if T > 14.55:
            ears = (o + V(-0.55, 2.9, 0.25), o + V(0.55, 2.9, 0.25))
        mayor_pose(m, T, o, 0.0, "pref1", expression="surprised" if boom > 0.5 else "sad",
                   hands=ears, bob=jump, turn=0.15 * sin(3 * T))
        for j in range(3):  # the boom rattles the village: flakes shaken off the roof
            age = (T - 14.5 - 0.1 * j) / 1.2
            if 0 <= age < 1:
                fx.powder(o + V(-3.0 + 3.0 * j, 6.5, -2.5), age, 1.6)
        return

    if shot == "proibe":
        slap = ease(16.0, 16.25, T)
        hand = lerp(TOWER + V(-1.0, 2.0, -0.8), muzzle() + V(-0.35, 0.2, 0.1), slap)
        mayor_pose(m, T, TOWER + V(-1.5, 0, -0.9), 1.9, "pref2", expression="determined",
                   hands=(TOWER + V(-1.9, 1.5, -0.4), hand))
        pose(m, T, gunner, TOWER + V(1.6, 0, 0.3), -2.0, turn=-0.3, id="bruno2",
             expression="sad" if T > 16.3 else "surprised")
        return

    if shot == "irmao":
        rub = 0.12 * sin(14 * T)
        hands = (OWNER_O + V(-0.2 + rub, 1.7, 0.55), OWNER_O + V(0.2 - rub, 1.75, 0.55))
        pose(m, T, owner, OWNER_O, 0.0, nod=0.05, hands=hands, id="irmao1", expression="smile")
        return

    if shot == "sinos":
        o = BELL_O
        for s in (-1, 1):
            m.rod(o + V(1.3 * s, 0, 0), o + V(1.3 * s, 3.9, 0), 0.12, 44, 0, 10)
        m.rod(o + V(-1.5, 3.9, 0), o + V(1.5, 3.9, 0), 0.14, 44, 0, 10)
        bell(m, o + V(0, 3.9 - 1.61, 0), wool=True)
        pose(m, T, owner, o + V(1.9, 0, 1.4), -2.4, turn=0.3, nod=0.1,
             hands=(o + V(1.0, 2.6, 0.9), o + V(1.4, 2.3, 1.2)), id="irmao2", expression="smile")
        return

    if shot == "portas":
        padded_door(m, T)
        pat = gesture(T, 22.5, 23.3)
        pose(m, T, owner, DOOR_O + V(1.75, 0, 0.95), -2.1, turn=0.25,
             hands=(DOOR_O + V(1.05, 2.0, 0.55), lerp(DOOR_O + V(1.25, 1.6, 0.75), DOOR_O + V(0.6, 1.9, 0.3), pat)),
             id="irmao3", expression="smile")
        return

    if shot == "hotel":
        m.box(HOTEL_SIGN, (2.9, 0.85, 0.14), 50, 0, rot(pi))
        m.box(HOTEL_SIGN + V(0, 0, 0.03), (3.05, 1.0, 0.1), 35)
        for s in (-1, 1):
            m.rod(V(4.4, HOTEL_SIGN[1] + 0.9, HOTEL_SIGN[2]), HOTEL_SIGN + V(1.1 * s, 0.42, 0), 0.03, 48, 0, 6)
        m.rod(V(4.4, HOTEL_SIGN[1] + 0.9, HOTEL_SIGN[2]), HOTEL_SIGN + V(-1.6, 0.9, 0), 0.06, 48, 0, 8)
        for i, z in enumerate([58.5, 62.5, 66.5]):
            A.tourist(m, 0.0, z, 6.289, 1 + i % 2)
        return

    if shot == "quieto":
        for i, (dz, spec, k) in enumerate([(-0.6, guest, 32), (0.6, fur, 48)]):
            o = BRIDGE + V(-6.0 - 1.6 * i, 0, dz)
            tourist_walk(m, T - 25.0, o, pi / 2, f"tip{i}", spec, k, cadence=1.3, stride=0.45, tiptoe=True)
        return

    if shot == "camadas":
        crack = ease(32.15, 33.6, T)  # "algumas fracas": the weak layer starts to crack
        tip, top = strata(m, LAYERS_O, 7, crack=crack)
        if tip is not None and crack < 1:
            age = (T * 2.2) % 1
            fx.powder(tip + V(-0.2, 0.1 * age, 0.3 * age), age, 0.45)  # dust puffing out of the crack tip
        point = ease(31.9, 32.3, T)
        if point > 0:  # arrows close in on the weak layer
            for sz in (-1, 1):
                zt = 1.2 + 1.3 * sz
                tip_a = LAYERS_O + V(-0.4, float(np.interp(zt, CUT_Z, stratum_y(2, CUT_Z))) - 0.05, zt)
                tail = tip_a + V(-0.3, 1.4, 0.5 * sz)
                arrow(m, tail, lerp(tail, tip_a, point))
        return

    if shot == "escova":
        pose(m, T, gunner, TOWER + V(1.5, 0, 0.1), -2.2, turn=-0.2, nod=0.25, id="bruno3", expression="sad")
        return

    if shot == "inverno":
        nights = ease(44.4, 47.9, T) * 5  # five nights, a new layer each one, over the cracked weak layer
        n = 7 + int(nights)
        grow = nights % 1 if nights < 5 else 1.0
        _, top = strata(m, LAYERS_O, n, crack=1.0, grow=ease(0.0, 0.8, grow))
        for j in range(4):  # fresh snow settling on the growing layer
            z = -4.5 + 3.0 * j
            age = ((T * 1.6 + j / 4) % 1)
            fx.powder(LAYERS_O + V(1.0, float(np.interp(z, CUT_Z, top)) + 0.6 - 0.5 * age, z), age, 0.5)
        return

    if shot == "culpado":
        mayor_pose(m, T, CROWD, 0.0, "pref3", expression="squint" if T < 55.6 else "smile",
                   turn=0.25 * sin(2 * T), nod=-0.05)
        pose(m, T, gunner, CROWD + V(-3.0, 0, 1.4), 1.1, id="bruno4", expression="squint")
        pose(m, T, owner, CROWD + V(3.0, 0, 1.2), -1.1, id="irmao4", expression="squint")
        return

    if shot == "maquete":
        diorama(m, T)
        o = TABLE_O + V(0.6, 0, 4.4)
        look = ease(57.0, 57.7, T)  # on "pijama" he turns to face the camera
        final_eye = maquete_cam(LENGTH)[0]
        yaw = float(np.arctan2(final_eye[0] - o[0], final_eye[2] - o[2]))  # body faces the last camera (feet planted)
        face = 0.0
        grip = (TABLE_O + V(0.2, 2.55, 3.45), TABLE_O + V(1.1, 2.55, 3.45))
        rest = (o + rot(yaw) @ V(-0.75, 1.15, 0.25), o + rot(yaw) @ V(0.75, 1.15, 0.25))
        hands = tuple(lerp(np.asarray(g), np.asarray(r), look) for g, r in zip(grip, rest))
        mayor_pose(m, T, o, yaw, "pref4", expression="smile", hands=hands, turn=lerp(-0.9, face, look), nod=-0.35 * look)  # looks at the diorama, then at us
        return


def world(m):
    CAR["world"](m)


FRAMING = {} if os.environ.get("E_SE_NOFRAME") else (
    json.loads((HERE / "framing.json").read_text()) if (HERE / "framing.json").exists() else {})


LOCAL_TILT = {"avalanche": ((51.9, 52.45, 6.0), (52.85, 54.1, 17.0))}


def reframe(name, keys):
    """Constant per-shot pull-back f and downward tilt theta (tools/autoframe.py) that keep bodies off the captions."""
    fr = FRAMING.get(name)
    if not fr:
        return keys
    f = fr["f"]
    out = []
    for k in keys:
        local = sum(dt * ease(a - 0.7, a, k[0]) * (1 - ease(b, b + 0.7, k[0])) for a, b, dt in LOCAL_TILT.get(name, ()))
        th = np.deg2rad(fr["theta"] + local)
        eye, aim = np.asarray(k[1], float), np.asarray(k[2], float)
        rest = tuple(k[3:])
        if fr.get("zoom"):  # widen the lens (fov) instead of moving the camera back into a wall
            rest = (float(np.rad2deg(2 * np.arctan(np.tan(np.deg2rad(k[3]) / 2) * f))),) + rest[1:]
        else:
            eye = aim + (eye - aim) * f
        v = aim - eye
        d = unit(v)
        right = unit(np.cross(d, up))
        d2 = d * cos(th) - np.cross(right, d) * sin(th)
        b = np.deg2rad(fr.get("pan", 0.0))
        d2 = d2 * cos(b) + np.cross(up, d2) * sin(b) + up * np.dot(up, d2) * (1 - cos(b))
        out.append((k[0], tuple(eye), tuple(eye + d2 * np.linalg.norm(v))) + rest)
    return out


def build_shots():
    shots = []
    keyfn = {
        "abertura": k_abertura, "torre": k_torre, "bruno": k_bruno, "projetil": k_projetil, "encosta": k_encosta, "prefeito": k_prefeito,
        "proibe": k_proibe, "irmao": k_irmao, "sinos": k_sinos, "portas": k_portas, "hotel": k_hotel,
        "quieto": k_quieto, "camadas": k_camadas, "escova": k_escova, "inverno": k_inverno,
        "culpado": k_culpado, "maquete": k_maquete,
    }
    light = {"abertura": "dusk", "torre": "dusk", "projetil": "dusk", "encosta": "dusk", "bruno": "dusk", "prefeito": "dawn", "proibe": "dawn",
             "escova": "dusk", "inverno": "dawn"}
    carshots = {s.name: s for s in CAR["shots"]}
    flight_keys = A.flight()
    for name, start in CUTS:
        if name in CAR_SHOTS:
            old = carshots[name]
            drop = {"carro": 0.9, "punhado": 0.5, "bloco": 1.3, "parabrisa": 0.5}.get(name, 0.0)
            keys = [(CAR_NEW(k[0] + CAR["OFF"]), k[1], tuple(np.asarray(k[2]) - up * drop)) + tuple(k[3:])
                    for k in old.keys]
            fast = tuple((CAR_NEW(a + CAR["OFF"]), CAR_NEW(b + CAR["OFF"])) for a, b in old.fast)
            keys = reframe(name, keys)
            shots.append(Shot(name, start, keys, light="alpine", shadow=old.shadow, sd=old.sd, fast=fast))
        elif name == "avalanche":
            keys = reframe(name, clip_keys(flight_keys, AV_INV, start, END[name]))
            shots.append(Shot(name, start, keys, light="alpine", shadow=((0, -8, 36), 62), sd=0.126,
                              fast=((AV_INV(2.13), AV_INV(3.44)), (AV_INV(4.92), AV_INV(7.35))),
                              rush=((AV_INV(170 / 30), AV_INV(213 / 30)),)))
        elif name == "estrela":
            keys = reframe(name, clip_keys(flight_keys, SK_INV, start, END[name]))
            shots.append(Shot(name, start, keys, light="alpine", shadow=((0, -8, 36), 62), sd=0.126,
                              fast=((SK_INV(2.13), SK_INV(2.5)),)))
        else:
            sh = {"abertura": ((-62, B, 94), 40), "torre": (tuple(TOWER), 10), "bruno": (tuple(TOWER), 10), "projetil": ((-45, B, 55), 70), "encosta": ((-4, B, 40), 40),
                  "prefeito": (tuple(MAYOR_HOME), 12), "proibe": (tuple(TOWER), 10), "irmao": (tuple(OWNER_O), 12),
                  "sinos": (tuple(BELL_O), 8), "portas": (tuple(DOOR_O), 8), "hotel": ((5, B, 62), 18),
                  "quieto": (tuple(BRIDGE), 14), "camadas": (tuple(LAYERS_O), 14), "escova": (tuple(TOWER), 10),
                  "inverno": (tuple(LAYERS_O), 16), "culpado": (tuple(CROWD), 10), "maquete": (tuple(TABLE_O), 14)}
            shots.append(Shot(name, start, reframe(name, keyfn[name]()), light=light.get(name, "alpine"), shadow=sh[name],
                              sd=0.14, fast=((T_FIRE, T_HIT),) if name == "projetil" else ()))
    return shots


scene = Scene(
    length=LENGTH,
    fps=30,
    shots=build_shots(),
    audio_start=0.0,
    world=world,
    animate=animate,
    cast=(gunner, mayor, owner, guest, fur, A.rider, driver),
    signs=("•   G R A N D E   H O T E L   •", "SILÊNCIO", "PADARIA"),
    shader=Path(A.__file__).with_name("slope.glsl").read_text(encoding="utf-8"),
    cues=[
        (0.05, "wind"), (T_FIRE, "thump"), (T_FIRE + 0.02, "crack"), (1.25, "pass"), (T_HIT, "thump"),
        (3.83, "rumble"), (6.5, "chime"), (9.28, "step"), (9.73, "step"), (10.2, "step"), (12.1, "chime"), (14.5, "thump"), (16.2, "click"), (20.0, "chime"),
        (21.0, "chime"), (22.6, "click"), (27.6, "ski"), (28.3, "pass"), (32.22, "click"),
        (CAR_NEW(15.35), "pass"), (35.2, "ski"), (36.76, "click"), (CAR_NEW(21.0), "pass"), (39.74, "click"),
        (40.54, "rumble"), (41.28, "thump"), (41.4, "thump"), (42.4, "wind"), (44.3, "wind"),
        (48.2, "ski"), (AV_INV(3.724), "crack"), (AV_INV(3.724), "thump"), (49.65, "rumble"), (AV_INV(4.81), "thump"),
        (AV_INV(7.193), "thump"), (55.64, "chime"), (57.27, "chime"),
    ],
)
