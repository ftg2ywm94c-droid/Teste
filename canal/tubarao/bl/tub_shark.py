# Tubarão-branco procedural (1 unidade = 1 cm). Eixo do corpo em +x (focinho em x=0, cauda em x~400), dorso +z, lado direito -y.
# Peças: corpo/cabeça superior (loft com palato), mandíbula inferior (loft), gengivas, dentes (fileira da frente + fileira de reserva
# deitada), olhos que rolam para trás, nadadeiras, fendas branquiais. Tudo em coordenadas locais do tubarão; o rig é feito com empties.
import numpy as np, math
from mathutils import Vector, Matrix

def spl(xs, ys):
    xs = np.asarray(xs, float); ys = np.asarray(ys, float)
    def f(x):
        x = np.asarray(x, float)
        # Catmull-Rom monotônico simples (pchip-like) via interpolação cúbica de Hermite
        i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
        h = xs[i + 1] - xs[i]; t = (x - xs[i]) / h
        d = np.gradient(ys, xs)
        y0, y1, d0, d1 = ys[i], ys[i + 1], d[i] * h, d[i + 1] * h
        t2, t3 = t * t, t * t * t
        return (2 * t3 - 3 * t2 + 1) * y0 + (t3 - 2 * t2 + t) * d0 + (-2 * t3 + 3 * t2) * y1 + (t3 - t2) * d1
    return f

SH_L = 400.0
_X = [0, 2, 6, 12, 20, 30, 42, 52, 64, 80, 100, 130, 165, 210, 255, 295, 325, 345, 362]
W = spl(_X, [0, 3.0, 6.8, 11.3, 17.0, 23.5, 28.5, 32, 35.5, 39.5, 44, 48, 47, 41, 31, 20, 11, 6.5, 5])
HT = spl(_X, [0, 2.4, 5.0, 8.4, 12.4, 17.0, 21.5, 25, 29, 34, 40, 46, 47, 41, 31, 20, 11, 6.5, 5.5])
HB = spl(_X, [0, 1.9, 4.0, 6.2, 8.3, 10.0, 11.4, 13.5, 21, 27, 33, 40, 40, 34, 25, 16, 9, 5.5, 4.5])
ZC = spl(_X, [1.5, 1.5, 1.4, 1.2, 1.0, 0.8, 0.6, 0.4, 0, -1, -2, -2, -1, 0, 1, 2, 2.5, 3, 3])   # linha central (o focinho fica um pouco acima)
NEXP = 2.3

# ---------------- boca: fileira da frente em U achatado na frente (para o corte), cantos em X_S1
X_AP, D_U, Y_C, P_U = 19.0, 27.0, 16.5, 4.0
X_S1 = X_AP + D_U * (17.2 / Y_C) ** P_U          # ~ canto da boca
def x_row(y): return X_AP + D_U * (np.abs(y) / Y_C) ** P_U
def y_edge(x): return Y_C * np.clip((np.asarray(x, float) - X_AP) / D_U, 0, None) ** (1.0 / P_U)

def se_z(y, w, h):  # z da superellipse na largura y (meia-largura w, altura h)
    r = np.clip(np.abs(y) / np.maximum(w, 1e-6), 0, 1)
    return h * (1 - r ** NEXP) ** (1.0 / NEXP)
def z_mouth(x):    # altura da borda da boca (sobre a superfície do loft), negativa
    x = np.asarray(x, float)
    return ZC(x) - se_z(y_edge(x), W(x), HB(x))

def ring(x, n):
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c, s = np.cos(th), np.sin(th)
    y = W(x) * np.sign(c) * np.abs(c) ** (2 / NEXP)
    h = np.where(s >= 0, HT(x), HB(x))
    z = ZC(x) + h * np.sign(s) * np.abs(s) ** (2 / NEXP)
    return y, z

def grid_faces(nr, nc, wrap=True):
    F = []
    for i in range(nr - 1):
        for j in range(nc if wrap else nc - 1):
            a = i * nc + j; b = i * nc + (j + 1) % nc
            F.append((a, b, b + nc, a + nc))
    return F

def upper_loft(nx=260, na=120, npal=40):
    """Cabeça + corpo. Em cada x, contorno = arco de cima (de -y_edge para +y_edge passando pelo dorso) + palato.
    Fora da boca o 'palato' encosta no arco de baixo (corpo fechado)."""
    xs = np.concatenate([np.linspace(0, 1, 10) ** 2 * 6, np.linspace(6.3, X_S1 + 10, 190), np.linspace(X_S1 + 10.6, 135, 130), np.linspace(137, 362, 115)])
    V = []; ATT = []
    for x in xs:
        w, ht, hb, zc = W(x), HT(x), HB(x), ZC(x)
        ye = float(y_edge(x)) if X_AP < x < X_S1 else 0.0
        # mistura de saída da boca atrás do canto: borda volta para o fundo em 9 cm
        fback = 1.0 if x <= X_S1 else max(0.0, 1 - (x - X_S1) / 9.0)
        fback = fback * fback * (3 - 2 * fback)
        ye_eff = ye if x <= X_S1 else float(y_edge(X_S1)) * fback
        if x < X_AP: ye_eff = 0.0
        # ângulo da borda (lado direito y<0 ... usamos parâmetro em y)
        # arco de cima: de y=+ye até -ye pelo dorso, passando pelos lados; amostrado por ângulo
        r = min(1.0, ye_eff / max(w, 1e-6))
        # ângulo (no espaço da superellipse) onde fica a borda, abaixo do equador
        th_e = -math.asin(max(0.0, (1 - r ** NEXP)) ** (1 / NEXP) ** 1) if r > 0 else -math.pi / 2
        th_e = -math.acos(min(1.0, r ** (NEXP / 2)))
        tha = np.linspace(th_e, math.pi - th_e, na)      # vai do lado +y (direita na tela) por cima até o outro lado
        c, s = np.cos(tha), np.sin(tha)
        y = w * np.sign(c) * np.abs(c) ** (2 / NEXP)
        h = np.where(s >= 0, ht, hb)
        z = zc + h * np.sign(s) * np.abs(s) ** (2 / NEXP)
        # palato: de -ye volta até +ye, um pouco abaulado para cima (céu da boca)
        u = np.linspace(0, 1, npal + 2)[1:-1]
        yp = -y[-1] + (2 * y[-1]) * u if False else y[-1] + (y[0] - y[-1]) * u
        zedge = z[0]
        arch = 2.2 * min(1.0, ye_eff / 4.0) * np.sin(np.pi * u)
        if ye_eff > 0.05:
            zp = zedge + arch
        else:
            # corpo fechado: palato segue o arco de baixo
            cc = np.cos(np.linspace(math.pi - th_e, 2 * math.pi + th_e, npal + 2)[1:-1])
            ss = np.sin(np.linspace(math.pi - th_e, 2 * math.pi + th_e, npal + 2)[1:-1])
            yp = w * np.sign(cc) * np.abs(cc) ** (2 / NEXP)
            zp = zc + hb * np.sign(ss) * np.abs(ss) ** (2 / NEXP)
        # transição suave entre palato reto e arco de baixo atrás do canto
        if X_S1 < x < X_S1 + 9 and ye_eff > 0.05:
            cc = np.cos(np.linspace(math.pi - th_e, 2 * math.pi + th_e, npal + 2)[1:-1])
            ss = np.sin(np.linspace(math.pi - th_e, 2 * math.pi + th_e, npal + 2)[1:-1])
            yb = w * np.sign(cc) * np.abs(cc) ** (2 / NEXP); zb = zc + hb * np.sign(ss) * np.abs(ss) ** (2 / NEXP)
            k = 1 - fback
            yp = yp * (1 - k) + yb * k; zp = zp * (1 - k) + zb * k
        ys = np.concatenate([y, yp]); zs = np.concatenate([z, zp])
        pal = np.concatenate([np.zeros(na), np.ones(npal) * (1.0 if ye_eff > 0.05 else 0.0)])
        for k in range(len(ys)):
            V.append((x, ys[k], zs[k])); ATT.append(pal[k])
    nc = na + npal
    F = grid_faces(len(xs), nc)
    # tampa do focinho e da cauda
    V.append((0.0, 0.0, ZC(0.0))); tip = len(V) - 1
    for j in range(nc): F.append((tip, (j + 1) % nc, j))
    V.append((362.0, 0.0, ZC(362.0))); tl = len(V) - 1; o = (len(xs) - 1) * nc
    for j in range(nc): F.append((tl, o + j, o + (j + 1) % nc))
    ATT += [0.0, 0.0]
    return np.array(V), F, np.array(ATT), xs, nc, na

def lower_jaw(nx=80, na=60, nfl=30):
    """Mandíbula inferior: meia-superellipse sob a borda da boca (um pouco para dentro da fileira de cima) + assoalho (língua)."""
    x0, x1 = X_AP + 0.35, X_S1 + 4.0
    xs = x0 + (x1 - x0) * np.linspace(0, 1, nx) ** 1.35
    V = []; ATT = []
    for x in xs:
        xe = min(x, X_S1)
        ye = max(0.2, float(y_edge(xe)) - 0.75)
        ze = float(z_mouth(xe)) + 0.2
        J = 3.8 + 6.0 * min(1.0, (x - x0) / (X_S1 - x0)) ** 0.8
        taper = 1.0
        if x > X_S1: taper = max(0.6, 1 - (x - X_S1) / 4.0 * 0.4)
        # frente arredondada: largura e profundidade crescem nos primeiros 1,5 cm
        fr = min(1.0, (x - x0) / 1.6) ** 0.5
        tha = np.linspace(0, -math.pi, na)
        c, s = np.cos(tha), np.sin(tha)
        y = ye * taper * fr * np.sign(c) * np.abs(c) ** (2 / NEXP)
        z = ze + J * taper * fr * np.sign(s) * np.abs(s) ** (2 / NEXP)
        u = np.linspace(0, 1, nfl + 2)[1:-1]
        yf = y[-1] + (y[0] - y[-1]) * u
        zf = ze - 0.6 * fr * np.sin(np.pi * u)  # língua levemente abaixo da borda
        ys = np.concatenate([y, yf]); zs = np.concatenate([z, zf])
        pal = np.concatenate([np.zeros(na), np.ones(nfl)])
        for k in range(len(ys)): V.append((x, ys[k], zs[k])); ATT.append(pal[k])
    nc = na + nfl
    F = grid_faces(len(xs), nc)
    V.append((x0 - 0.05, 0.0, float(z_mouth(x0)) - 0.5)); tip = len(V) - 1
    for j in range(nc): F.append((tip, (j + 1) % nc, j))
    V.append((x1 + 0.3, 0.0, float(z_mouth(X_S1)) - 3)); tl = len(V) - 1; o = (len(xs) - 1) * nc
    for j in range(nc): F.append((tl, o + j, o + (j + 1) % nc))
    ATT += [1.0, 0.0]
    return np.array(V), F, np.array(ATT)

# ---------------- fileiras de dentes
def row_points(n_side, inset=0.0, lower=False):
    """Posições ao longo do U (por comprimento de arco), da frente para os cantos, dos dois lados.
    Retorna lista de (pos, tangente, normal_para_fora, tamanho, índice)"""
    ys = np.linspace(0, 17.0, 600)
    xs = x_row(ys)
    seg = np.sqrt(np.diff(xs) ** 2 + np.diff(ys) ** 2); arc = np.concatenate([[0], np.cumsum(seg)])
    out = []
    first = 1.25 if not lower else 0.0     # de cima: dois dentes centrais lado a lado; de baixo: um dente central
    spacing = 2.55 if not lower else 2.35
    k = 0; a = first if not lower else 0.0
    while a < arc[-1] - 0.6:
        y = np.interp(a, arc, ys); x = np.interp(a, arc, xs)
        dy = np.interp(a + 0.01, arc, ys) - y; dx = np.interp(a + 0.01, arc, xs) - x
        t = Vector((dx, dy, 0)).normalized()          # tangente (para o lado +y)
        nrm = Vector((-t.y, t.x, 0))                   # normal (aponta -x = para fora/frente)
        if nrm.x > 0: nrm = -nrm
        size = 1.0 - 0.42 * min(1.0, a / arc[-1]) ** 1.3
        for side in ((1, -1) if (a > 1e-6) else (1,)):
            p = Vector((x, side * y, 0)); tt = Vector((t.x, side * t.y, 0)) * side; nn = Vector((nrm.x, side * nrm.y, 0))
            p = p - nn * inset
            out.append((p, tt, nn, size, k, side))
        k += 1
        a += spacing * (0.95 + 0.05 * size) * (1.0 - 0.18 * min(1.0, a / arc[-1]))
    return out

def tooth_mesh(Hc, Wb, T, lower=False, nv=170, nu=14, seed=0, serr=True, root=True):
    """Dente: z = eixo (base 0 -> ponta Hc), x = largura, y = espessura (+y = face de fora/labial).
    Serrilha modelada na borda (deslocamento no plano). Raiz bilobada abaixo de z=0."""
    rng = np.random.RandomState(seed)
    vs = np.linspace(-0.30 if root else 0.0, 1.0, nv)
    us = np.linspace(-1, 1, nu * 2 + 1)
    tilt = rng.uniform(-0.04, 0.04)
    V = []; UV = []
    rows = []
    for side in (1, -1):    # labial (+y) e lingual (-y)
        idx = []
        for v in vs:
            if v >= 0:
                if lower:
                    hw = Wb * (1 - v) ** 1.25 * (1 + 0.35 * v * (1 - v))
                else:
                    hw = Wb * (1 - v) ** 0.93 * (1 + 0.22 * np.sin(np.pi * v) * (1 - v))
                if serr and 0.03 < v < 0.985:
                    per = 0.115 if not lower else 0.09
                    ph = (v * Hc) / per
                    saw = (ph % 1.0); saw = (1 - saw) ** 1.6 - 0.38
                    hw = hw + 0.022 * saw * (1 if not lower else 0.8) * min(1, (1 - v) * 6)
                th = T * (1 - 0.86 * v) ** 1.05
            else:
                q = -v / 0.30
                hw = Wb * (1.05 + 0.12 * q - 0.25 * q ** 3)
                th = T * (1.25 + 0.25 * q)
            row = []
            for u in us:
                xx = u * hw + tilt * v * Hc
                if v < 0:   # raiz bilobada: reentrância no meio embaixo
                    q = -v / 0.30
                    zz = v * Hc + 0.09 * Hc * max(0, q - 0.55) * np.exp(-(u / 0.3) ** 2) * 4
                else:
                    zz = v * Hc
                prof = (1 - u * u) ** 0.62 if abs(u) < 1 else 0.0
                yy = side * th * 0.5 * prof * (0.85 if side > 0 else 1.15) + side * 0.0
                row.append(len(V)); V.append((xx, yy, zz)); UV.append((u, v))
            idx.append(row)
        rows.append(idx)
    F = []
    L, Li = rows
    for i in range(len(vs) - 1):
        for j in range(len(us) - 1):
            F.append((L[i][j], L[i][j + 1], L[i + 1][j + 1], L[i + 1][j]))
            F.append((Li[i][j + 1], Li[i][j], Li[i + 1][j], Li[i + 1][j + 1]))
    # costura das bordas (u=-1 e u=1 coincidem nos dois lados): soldamos usando os mesmos índices
    V = np.array(V)
    # tampa de baixo da raiz
    nb = len(us)
    F.append(tuple([L[0][j] for j in range(nb)] + [Li[0][j] for j in range(nb)][::-1]))
    return V, F, np.array(UV)

# ---------------- nadadeiras: planta (bordo de ataque/fuga por envergadura) + perfil com espessura
def fin_mesh(le, te, t0, base, span_dir, chord_dir, ns=28, nc=24, thick_dir=None, droop=None):
    """le(s), te(s): posição ao longo da corda (cm) do bordo de ataque e de fuga para s em [0,1]; envergadura via span(s).
    base: ponto de raiz (Vector); span_dir/chord_dir: eixos (Vector). Retorna V, F."""
    span_dir = Vector(span_dir).normalized(); chord_dir = Vector(chord_dir).normalized()
    nrm = Vector(thick_dir).normalized() if thick_dir is not None else chord_dir.cross(span_dir).normalized()
    V = []; rows = []
    for i in range(ns):
        s = i / (ns - 1)
        a, b, sp = le(s), te(s), None
        L = b - a
        for side in (1, -1):
            pass
        rows.append((s, a, b))
    idxU = []; idxL = []
    for (s, a, b) in rows:
        ru = []; rl = []
        sp = span_len_cache[0] * s
        for j in range(nc):
            c = 0.5 - 0.5 * math.cos(math.pi * j / (nc - 1))
            x = a + (b - a) * c
            th = t0 * (1 - 0.82 * s) * 5 * 0.12 * (0.2969 * math.sqrt(c) - 0.126 * c - 0.3516 * c * c + 0.2843 * c ** 3 - 0.1015 * c ** 4)
            dr = droop(s, c) if droop else 0.0
            p = base + span_dir * sp + chord_dir * x
            ru.append(len(V)); V.append(tuple(p + nrm * (th + dr)))
            rl.append(len(V)); V.append(tuple(p + nrm * (-th + dr)))
        idxU.append(ru); idxL.append(rl)
    F = []
    for i in range(ns - 1):
        for j in range(nc - 1):
            F.append((idxU[i][j], idxU[i][j + 1], idxU[i + 1][j + 1], idxU[i + 1][j]))
            F.append((idxL[i][j + 1], idxL[i][j], idxL[i + 1][j], idxL[i + 1][j + 1]))
    # ponta
    i = ns - 1
    for j in range(nc - 1): F.append((idxU[i][j], idxL[i][j], idxL[i][j + 1], idxU[i][j + 1]))
    return np.array(V), F

span_len_cache = [1.0]
def make_fin(kind):
    if kind == "dorsal":
        span_len_cache[0] = 50.0
        le = lambda s: 0 + 38 * s ** 1.15; te = lambda s: 62 - 14 * s - 12 * s ** 2.5 + 0 * s
        base = Vector((142, 0, ZC(160) + HT(160) - 2.5)); return fin_mesh(lambda s: le(s), lambda s: max(le(s) + 2.5, te(s) - (8 * s * (1 - s)) ), 14.0, base, (0.08, 0, 1), (1, 0, 0), thick_dir=(0, 1, 0))
    if kind in ("pecR", "pecL"):
        sd = -1 if kind == "pecR" else 1
        span_len_cache[0] = 78.0
        le = lambda s: 0 + 30 * s ** 1.2; te = lambda s: 44 - 4 * s - 10 * s ** 3
        base = Vector((106, sd * 33, ZC(110) - 0.45 * HB(110)))
        return fin_mesh(le, lambda s: max(le(s) + 3, te(s)), 13.0, base, (0.22, sd * 0.86, -0.46), (1, 0, -0.05),
                        droop=lambda s, c: -3.0 * s * s)
    if kind in ("pelR", "pelL"):
        sd = -1 if kind == "pelR" else 1
        span_len_cache[0] = 18.0
        le = lambda s: 10 * s; te = lambda s: 20 - 4 * s
        base = Vector((236, sd * 12, ZC(240) - HB(240) * 0.85)); return fin_mesh(le, lambda s: max(le(s) + 2, te(s)), 5.0, base, (0.35, sd * 0.5, -0.8), (1, 0, 0))
    if kind == "dorsal2":
        span_len_cache[0] = 7.0
        base = Vector((318, 0, ZC(320) + HT(320) - 1)); return fin_mesh(lambda s: 4 * s, lambda s: 8 - 3 * s, 2.5, base, (0.3, 0, 1), (1, 0, 0), thick_dir=(0, 1, 0))
    if kind == "anal":
        span_len_cache[0] = 7.0
        base = Vector((322, 0, ZC(322) - HB(322) + 1)); return fin_mesh(lambda s: 4 * s, lambda s: 8 - 3 * s, 2.5, base, (0.3, 0, -1), (1, 0, 0), thick_dir=(0, 1, 0))
    if kind == "caudU":
        span_len_cache[0] = 92.0
        base = Vector((350, 0, ZC(350) + 1)); return fin_mesh(lambda s: 0 + 10 * s, lambda s: 22 - 6 * s - 10 * s ** 3 + 0, 9.0, base, (0.62, 0, 0.78), (1, 0, -0.35), thick_dir=(0, 1, 0))
    if kind == "caudL":
        span_len_cache[0] = 76.0
        base = Vector((350, 0, ZC(350) - 1)); return fin_mesh(lambda s: 0 + 8 * s, lambda s: 20 - 6 * s - 9 * s ** 3, 8.0, base, (0.55, 0, -0.83), (1, 0, 0.35), thick_dir=(0, 1, 0))
    if kind in ("keelR", "keelL"):
        sd = -1 if kind == "keelR" else 1
        span_len_cache[0] = 3.0
        base = Vector((330, sd * (W(338) - 0.5), ZC(338))); return fin_mesh(lambda s: 2 * s, lambda s: 28 - 2 * s, 2.5, base, (0, sd, 0), (1, 0, 0), thick_dir=(0, 0, 1))
FINS = ["dorsal", "pecR", "pecL", "pelR", "pelL", "dorsal2", "anal", "caudU", "caudL", "keelR", "keelL"]

# ---------------- olho, fendas branquiais (deslocamento do loft)
EYE_X = 31.0
def eye_pos(side):
    x = EYE_X; w, ht, zc = W(x), HT(x), ZC(x)
    z = zc + 0.18 * ht
    y = w * (1 - ((z - zc) / ht) ** NEXP) ** (1 / NEXP)
    return Vector((x, side * y, z))
GILL_X = [76.0, 84.0, 92.0, 100.0, 108.0]
def sculpt_upper(V):
    """Encaixe do olho e sulcos das fendas branquiais (só nos lados)."""
    V = V.copy()
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    for side in (1, -1):
        e = eye_pos(side)
        d = np.sqrt((x - e.x) ** 2 + (z - e.z) ** 2)
        m = (np.sign(y) == side)
        V[:, 1] -= side * m * (0.9 * np.exp(-(d / 2.3) ** 2) - 0.25 * np.exp(-(d / 4.0) ** 2))
    for i, gx in enumerate(GILL_X):
        zc = ZC(gx); hh = (0.55 + 0.06 * i) * HT(gx)
        # fenda: linha quase vertical levemente inclinada para trás em baixo
        zr = (z - zc)
        xl = gx + 0.12 * zr
        inside = (zr > -0.62 * HB(gx)) & (zr < hh * 0.62)
        g = np.exp(-((x - xl) / 0.45) ** 2) * inside * np.clip(1 - (np.abs(zr) / (hh * 0.8)) ** 4, 0, 1)
        V[:, 1] -= np.sign(y) * g * 0.8 * (np.abs(y) > 0.5 * W(gx))
    return V
