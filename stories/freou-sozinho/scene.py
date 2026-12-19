"""Ele freou sozinho e passou primeiro. Ficção. Calibração privada (NÃO POSTAR).

CENA DE TESTE (antes dos trechos e antes da voz): hatch-herói, personagens e a avenida modular inteira com os
47 carros parados à frente do Rafa, mais os de trás. Ferramentas: animation-engine + Blender 5.2.6 LTS
(blender/models.py -> assets/*.npz). Personagens: os bonecos fixos do E se? (regra do Bruno, docs/personagens-e-se.md):
Rafa = Rafael (waiter), zombador = Rival (swept, terno ameixa). Motoristas sentados como no carro da vila: o boneco
fica com a cabeça na altura da janela e o vidro do hatch é translúcido (só reflexos), então ele aparece de todo ângulo.

Faixas (sentido -z): Rafa na esquerda, zombador no meio, terceira faixa à direita (avenida alargada 1,25x).
LOD: rodas detalhadas e motoristas só perto da câmera; longe, roda leve e cabine vazia (o gargalo é a malha por quadro).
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
from engine.characters.presets import CharacterSpec, driver, fur, guest, owner  # noqa: E402
from engine.core import V, rot, tilt, unit  # noqa: E402
from engine.lighting import SUNS  # noqa: E402
from engine.scene import Scene  # noqa: E402

SUNS["golden"] = ((-0.60, 0.42, -0.68), 1.0, 0.0)
ASSETS = HERE / "assets"
_HERO = {}
CAR_S = 1.7           # hatch na escala dos bonecos: cabine com teto interno a 2,96 m (boneco sentado cabe)
AVE_SX = 1.25         # avenida alargada para os carros maiores
LANES = (-4.4, 0.0, 4.4)
RAFA_Z = 0.0
DETAIL_R = 26.0        # raio de detalhe (rodas detalhadas, motoristas)


def hero(m, name, o, P=np.eye(3), scale=1.0, recolor=None):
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
    STATS["tris"] += len(tri)


STATS = {"tris": 0, "cars": 0, "drivers": 0}

# ------------------------------------------------------------------ fila: 47 carros à frente do Rafa
rng = np.random.default_rng(47)
PALETTE = (107, 122, 132, 134, 143, 144, 146, 123, 145)
QUEUE = []  # (x, z, cor, aro, quem)
for lane, (z0, step, n) in zip(LANES, ((-28.0, 8.4, 15), (-14.0, 7.4, 16), (-6.0, 8.3, 16))):
    for j in range(n):
        QUEUE.append((lane, z0 - step * j + rng.uniform(-0.3, 0.3), int(rng.choice(PALETTE)), 108, "fila"))
assert len(QUEUE) == 47
BEHIND = [(lane, z, int(rng.choice(PALETTE)), 108, "atras") for lane in LANES for z in (9.0, 17.4, 25.8, 34.2)]
RAFA = (LANES[0], RAFA_Z, 142, 108, "rafa")
ZOMB = (LANES[1], -1.4, 133, 147, "zombador")
ALL_CARS = QUEUE + BEHIND + [RAFA, ZOMB]
rafael = CharacterSpec("Rafael", "waiter", expression="smile")
rival = CharacterSpec("Rival", "swept", "#ffe0cc", "#8e2a7e", "#ffc23a", hair="#1e1830",
                      expression="smile", ratio=1.05, band=(1.01, 1.09))
LOOKS = (guest, fur, owner, driver)
CAST = (rafael, rival, guest, fur, owner, driver)


def brake_on(t, z, lane):
    """Onda de freios: pulsos que andam para trás pela fila (de -z para +z), ~9 m/s; na faixa do Rafa a onda
    morre dentro do vão (não passa do carro da frente dele)."""
    if lane == LANES[0] and z > -26:
        return False
    ph = (t * 9.0 + z) / 38.0 + 0.13 * lane
    return (ph % 1.0) < 0.42


def car(m, t, x, z, color, rim, who, eye, speed=0.0):
    o = V(x, 0.0, z)
    near = np.linalg.norm(o - eye) < DETAIL_R
    brake = who == "rafa" and t > 1.0 or brake_on(t, z, x) and who != "rafa"
    rec = {123: color, 140: 141 if brake else 140, 111: 148}
    hero(m, "hatch" if near else "hatch_lo", o, np.eye(3), scale=CAR_S, recolor=rec)
    W = tilt(-speed * t / (0.34 * CAR_S))
    for sx in (-1, 1):
        for wz in (-1.22, 1.18):
            p = o + V(sx * 0.74, 0.34, wz) * CAR_S
            hero(m, "hatch_wheel" if near else "hatch_wheel_lo", p, W, scale=CAR_S, recolor={108: rim})
    STATS["cars"] += 1
    if near:
        seated_driver(m, t, o, who, z)


L_HIP = {"mayor": 1.184, "owner": 1.59, "waiter": 1.48}


def M(x, y, z):
    """Ponto do modelo do hatch (Blender: x, y frente=-y, z cima) em metros da engine a partir da origem do carro."""
    return V(x, z, y) * CAR_S


def seated_driver(m, t, o, who, z):
    """Motorista SENTADO de verdade (regra de física de contato): quadril no assento (z 0,52 do modelo), costas a um
    dedo do encosto, mãos fechadas no aro do volante, pés no assoalho sob o painel. Nada afunda na lataria."""
    spec = rafael if who == "rafa" else rival if who == "zombador" else LOOKS[int(abs(z) * 7) % 4]
    hip = o + M(-0.36, 0.25, 0.52)
    po = hip - V(0, L_HIP.get(spec.style, 1.36), 0)
    wheel_c, rim = o + M(-0.36, -0.08, 0.84), 0.13 * CAR_S
    toward = V(0, -0.43, 0.9) / np.linalg.norm(V(0, -0.43, 0.9))  # normal do aro, voltada para o motorista
    grip = 0.083 + 0.025 * CAR_S - 0.018  # mão encostada no aro (contato de ~2 cm, sem entrar)
    hands = [wheel_c + V(d * rim * 0.93, 0.03, 0) + toward * grip for d in (-1, 1)]
    laugh = who == "zombador"
    if laugh:  # uma mão no volante, a outra solta no ar, batendo de rir
        hands[1] = hip + V(0.55, 1.05 + 0.1 * abs(sin(9 * t)), -0.35)
    feet = tuple((o + M(-0.36 + d * 0.11, -0.31, 0.42), None) for d in (-1, 1))  # pontas nos pedais
    pose(m, t, spec, po, pi, turn=-0.45 if laugh else 0.0, id=f"m{who}{int(z * 10)}", feet=feet, hands=tuple(hands),
         expression="squint" if laugh else ("smile" if who == "rafa" else "neutral"),
         nod=-0.15 * abs(sin(8 * t)) if laugh else 0.0)
    seatbelt(m, hip, o)
    STATS["drivers"] += 1


TORSO_R = np.array([0.009, 0.54, 0.78, 0.953, 1.056, 1.01, 0.934, 0.87, 0.61, 0.001]) * 0.36
TORSO_H = np.array([0, 0.003, 0.026, 0.067, 0.25, 0.53, 0.9, 1.02, 1.1, 1.136])


def seatbelt(m, hip, o):
    """Cinto de três pontos por FORA do tronco (perfil do feijão da engine + 4 cm): do ombro esquerdo à fivela no
    quadril direito, e do ombro até a coluna B."""
    pts = []
    for s_ in np.linspace(0, 1, 14):
        h = 0.98 - 0.8 * s_
        phi = 0.95 - 1.9 * s_  # do lado da porta (x local + com yaw pi) ao lado de dentro, passando pela frente
        r = float(np.interp(h, TORSO_H, TORSO_R)) + 0.04
        pts.append(hip + rot(pi) @ V(r * sin(phi), h, (r - 0.04) * 0.84 * cos(phi) + 0.04))
    pts.insert(0, o + M(-0.68, 0.5, 1.4))  # ancoragem na coluna B
    for a_, b_ in zip(pts, pts[1:]):
        m.rod(a_, b_, 0.022, 109)


def world(m):
    STATS["tris"] = 0
    for i in range(18):
        hero(m, "avenue", V(0, 0, 80 - 20 * i), np.diag([AVE_SX, 1.0, 1.0]))
    cols = (152, 153, 154, 155, 156)
    for side in (-1, 1):
        for i in range(44):
            z = 82 - 8 * i
            hero(m, "facade", V(side * 9.0 * AVE_SX, 0.17, z), rot(side * pi / 2), recolor={152: cols[(i * 3 + side) % 5]})
    # chão além das fachadas e fundo 2D distante (silhueta de cidade, desfocada pela lente)
    X, Z = np.meshgrid(np.linspace(-120, 120, 9), np.linspace(-400, 160, 15))
    m.add(np.stack([X, np.full_like(X, -0.05), Z], 2), 101)
    xs = np.linspace(-90, 90, 46)
    hts = 18 + 16 * np.abs(np.sin(xs * 0.37)) + 10 * (np.sin(xs * 1.7) > 0.4)
    for zb in (-345.0, 175.0):
        for a, b, h in zip(xs[:-1], xs[1:], hts):
            P = np.array([[[a, -1, zb], [b, -1, zb]], [[a, h, zb], [b, h, zb]]], float)
            m.add(P, 118, n=np.broadcast_to(V(0, 0, 1 if zb < 0 else -1), P.shape).copy())
    # piso do mercado (teste de andar/segurar): lajotas e duas gôndolas com produtos
    X, Z = np.meshgrid(np.linspace(MKT[0] - 9, MKT[0] + 9, 10), np.linspace(MKT[2] - 14, MKT[2] + 14, 15))
    m.add(np.stack([X, np.zeros_like(X), Z], 2), 150, n=np.broadcast_to(V(0, 1, 0), (*X.shape, 3)).copy())
    for gx in (3.2, -9.5):
        for lvl in range(4):
            m.box(MKT + V(gx, 0.1 + 0.7 * lvl, 0), (1.0, 0.06, 18.0), 109)
            for j in range(22):
                m.box(MKT + V(gx + 0.05 * (j % 3), 0.42 + 0.7 * lvl, -8.6 + 0.8 * j),
                      (0.7, 0.55 - 0.08 * ((j * 7 + lvl) % 3), 0.6), 152 + (j * 3 + lvl) % 5)
    STATS["world_tris"] = STATS["tris"]


MKT = V(70.0, 0.0, 0.0)  # mercado do teste de contato, longe da avenida


def push_cart(m, t, spec, origin, yaw, stride, cadence, id):
    """Boneco empurrando carrinho: pés plantados pelo steps() da engine, corpo andando um passo por meia fase
    (velocidade = passo x cadência), mãos fechadas na alça, rodízios girando pela distância andada."""
    phase = t * cadence
    A = rot(yaw)
    feet = steps(phase, lambda j, d: origin + A @ V(0.17 * d, 0, (j + 0.5) * stride))
    o = origin + A[:, 2] * phase * stride
    fwd = A[:, 2]
    cpos = o + fwd * 0.62
    Rc = rot(yaw - pi)
    hero(m, "cart", cpos, Rc)
    spin = tilt(-(phase * stride) / 0.12)
    for sx in (-1, 1):
        for wz in (-0.2, -1.55):
            hero(m, "cart_wheel", cpos + Rc @ V(sx * 0.4, 0.12, wz), Rc @ spin)
    grip = 0.083 + 0.03 - 0.02
    hands = [cpos + Rc @ V(d * 0.42, 1.75, 0) - fwd * grip for d in (-1, 1)]
    return pose(m, t, spec, o, yaw, feet=feet, hands=hands, bob=0.07 * sin(phase * pi) ** 2, lean=0.12,
                bank=0.054 * cos(phase * pi), id=id)


def market(m, t):
    tl = t - 8.0 + 1.0
    push_cart(m, tl, rafael, MKT + V(0, 0, 6.0), pi, 0.75, 2.0, "rafa_carrinho")
    push_cart(m, tl + 0.37, guest, MKT + V(-1.4, 0, 9.4), pi, 0.75, 2.0, "cliente_carrinho")


def standing(m, t):
    """Personagens de corpo inteiro na calçada (teste de pé plantado, sombra de contato e proporções)."""
    a, b = V(-9.1, 0.19, -10.0), V(-7.4, 0.19, -10.3)
    pose(m, t, rafael, a, 0.25, id="rafa_pe", expression="smile")
    pose(m, t, rival, b, -0.25, id="zomb_pe", expression="squint", hands=[b + V(-0.6, 1.8, 0.3), b + V(-1.4, 2.5, 0.8)],
         nod=-0.2 * abs(sin(8 * t)))


def animate(m, t):
    eye = np.asarray(m.eye, float)
    STATS.update(tris=0, cars=0, drivers=0)
    for x, z, c, rim, who in ALL_CARS:
        car(m, t, x, z, c, rim, who, eye)
    if m.shot == "personagens":
        standing(m, t)
    if m.shot == "mercado":
        market(m, t)
    feet = np.zeros((16, 3), "f4")
    fp = [p for sl in m.soles[:8] for p in sl]
    if fp:
        feet[: len(fp)] = np.array(fp)
    m.uniforms.update(dict(crack=0.0, stationOn=0.0, rainy=0.0, pool=np.array([0, 0, 0.0, 0.0], "f4"),
                           feet=feet, nfeet=len(fp) // 2))


def T(x):
    return tuple(float(v) for v in x)


def shot(name, t0, eye, aim, fov, shadow, drift=(0, 0, 0)):
    e2 = V(*eye) + V(*drift)
    return Shot(name, t0, [(t0, T(eye), T(aim), fov), (t0 + 1.0, T(e2), T(aim), fov)], light="golden",
                shadow=shadow, sd=0.3)


R = V(LANES[0], 0, RAFA_Z)
SHOTS = [
    shot("hatch", 0.0, R + V(-2.2, 1.9, -11.5), R + V(0.0, 1.55, 0.0), 38, (T(R), 14), (0.2, 0, 0.1)),
    shot("traseira", 1.0, R + V(-4.6, 1.6, 12.5), R + V(0.6, 1.4, 0.0), 38, (T(R), 14)),
    shot("zombador", 2.0, V(-1.7, 2.3, -9.6), V(-0.66, 1.95, -1.3), 26, ((0, 0, -1.4), 12)),
    shot("personagens", 3.0, V(-8.3, 1.6, -0.5), V(-8.3, 1.7, -10.2), 40, ((-9, 0, -10), 10)),
    shot("avenida", 4.0, V(-2.6, 2.2, -12.0), V(0.3, 1.4, -110.0), 44, ((0, 0, -60), 80), (0.3, 0, -1.0)),
    shot("contagem", 5.0, V(22.0, 36.0, 30.0), V(0.0, 0.0, -65.0), 50, ((0, 0, -60), 95)),
    shot("carro_lado", 6.0, R + V(-6.4, 2.2, -1.8), R + V(-0.5, 1.8, 0.3), 42, (T(R), 10)),
    shot("carro_frente", 7.0, R + V(0.4, 2.3, -8.5), R + V(-0.55, 2.0, 0.2), 28, (T(R), 10)),
    shot("mercado", 8.0, MKT + V(-6.6, 2.4, 0.6), MKT + V(-0.7, 1.4, 3.2), 44, (T(MKT), 12)),
]
scene = Scene(9.0, SHOTS, world, animate, shader=(HERE / "look.glsl").read_text(), music=0, cast=CAST)
scene.glass = 160  # vidro translúcido das janelas (passada alfa da engine; ver tools/engine-patches)
