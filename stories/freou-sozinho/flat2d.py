"""Personagem 2D chapado, construído à parte da engine (decisão do Bruno; o mesmo recorte da rodovia, com ajustes finos).

Um recorte plano dentro do cenário 3D: camadas finas empilhadas a milímetros umas das outras, voltadas para a câmera
(guinada suavizada), com contorno escuro grosso atrás de cada peça. Recebe a luz do sol (normais "almofadadas" dão
um meio-tom chapado no lado oposto ao sol) e projeta sombra real no chão (o recorte entra no mapa de sombra).
Proporções: cabeça 45 % · corpo 25 % · pernas-palito 30 % terminando em bolinhas. Rosto mínimo.

Coordenadas locais do recorte: x à direita na tela, y para cima, z para a câmera. Os pés ficam fixos no mundo
(sem patinar); quadril e tronco balançam por cima deles.
"""

from math import cos, pi, sin

import numpy as np

from engine.core import V, unit, up

INK, WHITE, MOUTH, DARK = 80, 88, 89, 92
OUTER, INNER = 0.034, 0.016  # espessura do contorno (fração da altura)


def ellipse(cx, cy, rx, ry, e=0.0, n=40):
    a = np.linspace(0, 2 * pi, n)
    return np.stack([cx + (rx + e) * np.cos(a), cy + (ry + e) * np.sin(a)], 1)


def capsule(a, b, r, e=0.0, n=10):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = np.linalg.norm(d) or 1e-6
    u = d / L
    ang = np.arctan2(u[1], u[0])
    t1 = np.linspace(ang - pi / 2, ang + pi / 2, n)
    t2 = np.linspace(ang + pi / 2, ang + 3 * pi / 2, n)
    R = r + e
    p1 = b + R * np.stack([np.cos(t1), np.sin(t1)], 1)
    p2 = a + R * np.stack([np.cos(t2), np.sin(t2)], 1)
    p = np.vstack([p1, p2])
    return np.vstack([p, p[:1]])


def torso(cx, y0, y1, wtop, wbot, e=0.0, n=44):
    """Tronco: trapézio arredondado (superelipse esticada)."""
    a = np.linspace(0, 2 * pi, n)
    c, s = np.cos(a), np.sin(a)
    sx = np.sign(c) * np.abs(c) ** 0.45
    sy = np.sign(s) * np.abs(s) ** 0.45
    h = (y1 - y0) / 2
    y = (y0 + y1) / 2 + sy * (h + e)
    w = np.interp(sy, [-1, 1], [wbot, wtop]) / 2
    return np.stack([cx + sx * (w + e), y], 1)


class Frame:
    """Base do recorte: origem no chão entre os pés, eixos na tela."""

    def __init__(self, o, face_dir, H):
        f = unit(V(face_dir[0], 0, face_dir[2]))
        self.o, self.f, self.r, self.H = np.asarray(o, float), f, unit(np.cross(up, f)), H

    def w(self, x, y, z=0.0):
        return self.o + self.H * (x * self.r + y * up) + z * self.f


def fill(m, F, pts, k, z, bulge=0.55, center=None):
    """Polígono chapado preenchido, com normais almofadadas (meio-tom chapado no lado longe do sol)."""
    pts = np.asarray(pts, float)
    c = pts[:-1].mean(0) if center is None else np.asarray(center, float)
    rings = np.array([0.0, 0.5, 0.82, 1.0])[:, None, None]
    q = c + rings * (pts[None] - c)  # rows x cols x 2
    g = q - c
    span = np.abs(pts - c).max(0) + 1e-6
    g = g / span * rings ** 1.6 * bulge
    x, y = q[..., 0:1], q[..., 1:2]
    pos = F.o + F.H * (x * F.r + y * up) + z * F.f
    nrm = unit(F.f + g[..., 0:1] * F.r + g[..., 1:2] * up)
    m.add(pos, k, n=nrm, closed=True)


def part(m, F, shape, k, z, e_in=INNER, e_out=None, bulge=0.55):
    """Peça com contorno próprio: tinta (um pouco maior) atrás, cor na frente."""
    ink = shape(e_out if e_out is not None else e_in)
    fill(m, F, ink, INK, z, 0.0)
    fill(m, F, shape(0.0), k, z + 0.0035, bulge)


class Look:
    def __init__(self, skin, shirt, hair, style="rafael", tie=None, legs=DARK):
        self.skin, self.shirt, self.hair, self.style, self.tie, self.legs = skin, shirt, hair, style, tie, legs


RAFAEL = Look(81, 82, 83, "rafael")
RIVAL = Look(84, 85, 87, "rival", tie=86)


def blink_at(t, seed):
    """Piscadas irregulares (~3,4 s), cada uma 0,13 s."""
    rng = np.random.default_rng(seed)
    times = np.cumsum(rng.uniform(2.4, 4.4, 40)) - 1.0
    d = np.min(np.abs(t - times))
    return max(0.0, 1 - d / 0.065)


def draw(m, t, look, o, face_dir, H=1.7, seed=1, foot_ids=("a", "b"), arms=None, mood="calm",
         lean=0.0, mouth_open=0.0, eyes_dir=0.0, contacts=True, squash=0.0, seated=False, shake=0.0):
    """Desenha o personagem. arms: dict opcional {'L': (x,y), 'R': (x,y)} posições locais das mãos (frações de H).
    seated: motorista no banco (o pelo quadril fica em o; sem pernas nem pés no chão). shake: ombros sacudindo (riso).
    Retorna o Frame e o centro da cabeça no mundo."""
    F = Frame(o, face_dir, H)
    br = sin(2 * pi * t / 3.6 + seed)  # respiração
    sw = sin(2 * pi * t / 5.3 + 2 * seed) + shake * 2.2 * sin(2 * pi * t * 7.0)  # balanço de ombros (+ riso)
    hip_x = 0.012 * sw + lean * 0.12
    stretch = 1 + 0.012 * br - squash
    L0 = 0.0 if seated else 0.30  # pernas até 30 % (sentado: quadril na origem)
    hip_y = L0 * stretch
    body_top = hip_y + 0.25 * (1 + 0.018 * br)
    sh_x = hip_x + 0.018 * sw + lean * 0.22
    head_c = (sh_x + 0.006 * sw + lean * 0.06, body_top + 0.215 - 0.012)
    head_rx, head_ry = 0.215, 0.225

    # pés fixos no mundo
    feet = [(-0.085, 0.032), (0.085, 0.032)]
    z = 0.0
    # contorno externo geral: uma silhueta mais grossa atrás de tudo
    sil = [
        lambda e: ellipse(head_c[0], head_c[1], head_rx, head_ry, e),
        lambda e: torso((hip_x + sh_x) / 2, hip_y - 0.01, body_top, 0.27, 0.31, e),
    ]
    for fx, fy in ([] if seated else feet):
        sil.append(lambda e, fx=fx, fy=fy: capsule((hip_x + fx * 0.55, hip_y), (fx, fy), 0.016, e))
        sil.append(lambda e, fx=fx, fy=fy: ellipse(fx, fy, 0.036, 0.032, e))
    for s in sil:
        fill(m, F, s(OUTER), INK, z, 0.0)
    z += 0.004

    # pernas-palito + bolinhas
    for fx, fy in ([] if seated else feet):
        part(m, F, lambda e, fx=fx: capsule((hip_x + fx * 0.55, hip_y + 0.02), (fx, fy), 0.016, e), look.legs, z)
        z += 0.008
        part(m, F, lambda e, fx=fx, fy=fy: ellipse(fx, fy, 0.036, 0.032, e), look.legs, z)
        z += 0.008

    # braços atrás do tronco não; braços na frente depois do tronco
    sh_y = body_top - 0.04
    shoulders = {"L": (sh_x - 0.12, sh_y), "R": (sh_x + 0.12, sh_y)}
    hands = {"L": (sh_x - 0.17 + 0.006 * br, hip_y + 0.02), "R": (sh_x + 0.17 - 0.006 * br, hip_y + 0.02)}
    if seated:  # mãos no volante
        hands = {"L": (sh_x - 0.13, hip_y + 0.13 + 0.004 * br), "R": (sh_x + 0.13, hip_y + 0.13 - 0.004 * br)}
    if arms:
        hands.update(arms)

    # tronco
    tx = (hip_x + sh_x) / 2
    part(m, F, lambda e: torso(tx, hip_y - 0.01, body_top, 0.27, 0.31, e), look.shirt, z)
    z += 0.008
    if look.style == "rafael":  # gola e botões
        part(m, F, lambda e: np.vstack([[sh_x - 0.06, body_top - 0.005], [sh_x, body_top - 0.06],
                                        [sh_x + 0.06, body_top - 0.005], [sh_x - 0.06, body_top - 0.005]])
             if e == 0 else ellipse(sh_x, body_top - 0.03, 0.065 + e, 0.03 + e), WHITE, z, e_out=0.008)
        z += 0.008
    else:  # camisa branca em V, gravata dourada, lapelas
        fill(m, F, np.array([[sh_x - 0.075, body_top - 0.002], [sh_x, body_top - 0.13], [sh_x + 0.075, body_top - 0.002],
                             [sh_x - 0.075, body_top - 0.002]]), INK, z, 0.0)
        fill(m, F, np.array([[sh_x - 0.06, body_top - 0.004], [sh_x, body_top - 0.115], [sh_x + 0.06, body_top - 0.004],
                             [sh_x - 0.06, body_top - 0.004]]), WHITE, z + 0.003, 0.2)
        z += 0.008
        part(m, F, lambda e: np.vstack([[sh_x - 0.018 - e, body_top - 0.02], [sh_x + 0.018 + e, body_top - 0.02],
                                        [sh_x + 0.026 + e, body_top - 0.13], [sh_x, body_top - 0.16 - e],
                                        [sh_x - 0.026 - e, body_top - 0.13], [sh_x - 0.018 - e, body_top - 0.02]]),
             look.tie, z, e_in=0.008)
        z += 0.008

    # braços (palito) + mãos bolinha
    for side in ("L", "R"):
        a, b = shoulders[side], hands[side]
        part(m, F, lambda e, a=a, b=b: capsule(a, b, 0.017, e), look.shirt if look.style == "rafael" else look.shirt, z)
        z += 0.008
        part(m, F, lambda e, b=b: ellipse(b[0], b[1], 0.032, 0.032, e), look.skin, z)
        z += 0.008

    # cabeça
    hx, hy = head_c
    part(m, F, lambda e: ellipse(hx, hy, head_rx, head_ry, e), look.skin, z)
    z += 0.008
    # orelhas ficam escondidas: recorte simples
    # cabelo
    if look.style == "rafael":
        def hair_shape(e):
            arc_pts = ellipse(hx, hy + 0.015, head_rx + 0.014 + e, head_ry + 0.014 + e, 0, 41)[0:21]
            fringe = np.array([[hx - head_rx * 0.95, hy + 0.06], [hx - head_rx * 0.45, hy + 0.115 - e * 0.5],
                               [hx + head_rx * 0.05, hy + 0.135 - e * 0.5], [hx + head_rx * 0.55, hy + 0.105 - e * 0.5],
                               [hx + head_rx * 0.97, hy + 0.05]])
            p = np.vstack([arc_pts, fringe[::-1]])
            return np.vstack([p, p[:1]])
        part(m, F, hair_shape, look.hair, z, bulge=0.3)
    else:
        def hair_shape(e):
            arc_pts = ellipse(hx + 0.02, hy + 0.03, head_rx + 0.02 + e, head_ry + 0.02 + e, 0, 41)[0:21]
            arc_pts[:, 1] += np.linspace(0, 0.05, 21) * np.sin(np.linspace(0, pi, 21))  # topete
            side = np.array([[hx - head_rx * 1.0, hy + 0.05], [hx - head_rx * 0.3, hy + 0.14 - e * 0.5],
                             [hx + head_rx * 0.9, hy + 0.11 - e * 0.5]])
            p = np.vstack([arc_pts, side[::-1]])
            return np.vstack([p, p[:1]])
        part(m, F, hair_shape, look.hair, z, bulge=0.3)
    z += 0.008

    # rosto mínimo: olhos ovais escuros, sobrancelhas, boca
    bl = blink_at(t, seed)
    ey = hy - 0.01
    ex = 0.075
    lx = eyes_dir * 0.03
    for s in (-1, 1):
        cx = hx + s * ex + lx
        if mood == "laugh":  # olhos apertados de riso: ^ ^
            fill(m, F, capsule((cx - 0.028, ey - 0.008), (cx, ey + 0.016), 0.008), INK, z, 0.0)
            fill(m, F, capsule((cx, ey + 0.016), (cx + 0.028, ey - 0.008), 0.008), INK, z, 0.0)
        elif bl > 0.5:
            fill(m, F, capsule((cx - 0.026, ey), (cx + 0.026, ey), 0.008), INK, z, 0.0)
        else:
            fill(m, F, ellipse(cx, ey, 0.022, 0.036 * (1 - bl)), INK, z, 0.0)
            fill(m, F, ellipse(cx + 0.007, ey + 0.013, 0.007, 0.008), WHITE, z + 0.003, 0.0)
        # sobrancelhas
        raise_ = 0.0
        tilt_ = 0.0
        if mood == "smug":
            raise_, tilt_ = (0.02 if s == 1 else -0.004), (0.02 * s)
        if mood == "worried":
            raise_, tilt_ = 0.012, -0.022 * s
        if mood == "laugh":
            raise_, tilt_ = 0.016, 0.0
        if mood == "shout":
            raise_, tilt_ = -0.006, -0.03 * s
        b0 = (cx - 0.032, ey + 0.065 + raise_ - tilt_ * 0.5 * s)
        b1 = (cx + 0.032, ey + 0.065 + raise_ + tilt_ * 0.5 * s)
        fill(m, F, capsule(b0, b1, 0.009), INK, z, 0.0)
    z += 0.006
    my = hy - 0.105
    if mood == "smug":
        pts = capsule((hx - 0.05, my + 0.006), (hx + 0.065, my + 0.02), 0.009)
        fill(m, F, pts, INK, z, 0.0)
        fill(m, F, ellipse(hx + 0.07, my + 0.024, 0.01, 0.01), INK, z, 0.0)
    elif mood in ("shout", "talk", "laugh") or mouth_open > 0.05:
        op = max(mouth_open, 0.6 if mood in ("shout", "laugh") else 0.3)
        fill(m, F, ellipse(hx, my, 0.05, 0.012 + 0.05 * op, 0.008), INK, z, 0.0)
        fill(m, F, ellipse(hx, my, 0.05, 0.012 + 0.05 * op), MOUTH, z + 0.003, 0.0)
        fill(m, F, ellipse(hx, my + 0.012 + 0.03 * op, 0.035, 0.012), WHITE, z + 0.006, 0.0)
    elif mood == "worried":
        t_ = np.linspace(0.15 * pi, 0.85 * pi, 10)
        for i in range(len(t_) - 1):
            fill(m, F, capsule((hx + 0.045 * cos(t_[i]), my - 0.012 + 0.018 * sin(t_[i])),
                               (hx + 0.045 * cos(t_[i + 1]), my - 0.012 + 0.018 * sin(t_[i + 1])), 0.008), INK, z, 0.0)
    else:  # calmo: sorriso discreto
        t_ = np.linspace(1.15 * pi, 1.85 * pi, 10)
        for i in range(len(t_) - 1):
            fill(m, F, capsule((hx + 0.05 * cos(t_[i]), my + 0.022 + 0.026 * sin(t_[i])),
                               (hx + 0.05 * cos(t_[i + 1]), my + 0.022 + 0.026 * sin(t_[i + 1])), 0.008), INK, z, 0.0)

    # sombra de contato e registro dos pés plantados
    for i, (fx, fy) in enumerate([] if seated else feet):
        heel = F.w(fx - 0.03, 0.0) + 0.0 * up
        toe = F.w(fx + 0.03, 0.0)
        m.soles.append((heel, toe))
        m.feet_pairs = getattr(m, "feet_pairs", []) + [heel, toe]
        if contacts:
            m.contacts.append((look.style, -1 if i == 0 else 1, foot_ids[i], heel, toe))
    return F, F.w(hx, hy)
