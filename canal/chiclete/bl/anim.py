# Animação do Short do chiclete (43,7 s, 30 fps) no Blender/Cycles. Tudo é função do tempo t.
# Uso: blender -b -P anim.py -- F0 F1 [STEP]     env: RES=WxH, SPP, OUTA (pasta); TT="2.0,12.0" renderiza só esses tempos.
import os, sys, math, json
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
HERE = os.path.dirname(os.path.abspath(__file__))
__file__ = os.path.join(HERE, 'cena.py'); exec(open(__file__).read())
DUR, FPS = 43.7, 30
def win(t, a, b, c, d): return sstep(a, b, t) * (1 - sstep(c, d, t))
def keys(t, K):
    """interpolação com easing entre chaves (t, valor) — cada trecho começa e termina devagar."""
    if t <= K[0][0]: return K[0][1]
    for (t0, v0), (t1, v1) in zip(K, K[1:]):
        if t <= t1: return lerp(v0, v1, sstep(t0, t1, t))
    return K[-1][1]
# ---------------- linha do tempo (âncoras palavra por palavra, ver storyboard) ----------------
T_GULP = 2.35        # "engole"
T_S2, T_S3, T_S4, T_S5, T_S6, T_S7, T_S8, T_S9, T_S10 = 3.86, 7.62, 12.39, 19.47, 24.11, 29.36, 36.05, 38.77, 41.02

# ---------------- personagem ----------------
def rot(b, axis, a):
    pb = RIG.pose.bones.get(b)
    if pb: pb.rotation_quaternion = Quaternion(Vector(axis), a)
def body_state(t):
    # braços relaxados ao lado do corpo
    for side, sg in (('l', 1), ('r', -1)): rot('upperarm_' + side, (0, 1, 0), 0.9 * sg)
    # mastigar: mandíbula em arco, ritmo irregular (nunca um metrônomo), para antes de engolir
    ph = 2 * math.pi * (1.55 * t + 0.08 * vnoise(t * 0.9, 3))
    amp = (0.55 + 0.25 * vnoise(t * 1.3, 5)) * (1 - sstep(T_GULP - 0.45, T_GULP - 0.2, t))
    SK_JAW.value = amp * 0.5 * (1 - math.cos(ph)); SK_GRIND.value = amp * 0.6 * math.sin(ph - 0.6)
    # engolir: antecipação (cabeça abaixa um pouco), garganta sobe e desce, susto (sobrancelhas)
    dip = win(t, T_GULP - 0.3, T_GULP - 0.05, T_GULP + 0.25, T_GULP + 0.7)
    SK_THROAT.value = win(t, T_GULP - 0.05, T_GULP + 0.2, T_GULP + 0.35, T_GULP + 0.65)
    SK_BROW.value = win(t, T_GULP + 0.2, T_GULP + 0.45, T_S2 - 0.2, T_S2 + 0.4)
    back = win(t, T_GULP + 0.3, T_GULP + 0.6, T_S2, T_S2 + 0.6)           # depois do susto a cabeça recua um pouco
    rot('neck_01', (1, 0, 0), 0.06 * dip - 0.04 * back)
    rot('head', (1, 0, 0), 0.05 * dip - 0.03 * back + 0.015 * math.sin(t * 1.1))
    sh = 0.03 * win(t, T_GULP + 0.05, T_GULP + 0.2, T_GULP + 0.3, T_GULP + 0.7)   # tranco nos ombros
    for side, sg in (('l', 1), ('r', -1)): rot('clavicle_' + side, (0, 1, 0), sh * sg)
    rot('spine_03', (1, 0, 0), 0.01 * math.sin(t * 2.0))                   # respiração
    for o in BROWS: o.location.z = 0.5 * SK_BROW.value

# ---------------- chiclete ----------------
def place_gum(p, T=None, stretch=1.0, scale=1.0):
    if T is None: R = Matrix.Identity(3)
    else: R = T.to_track_quat('X', 'Z').to_matrix()
    S = Matrix.Diagonal((stretch * scale, scale / math.sqrt(stretch), scale / math.sqrt(stretch)))
    GUM.matrix_world = Matrix.Translation(p) @ (R @ S).to_4x4()
def path_at(path, L, s):
    n = len(path); x = max(0.0, min(n - 1.001, s / L * (n - 1))); i = int(x); u = x - i
    p = path[i].lerp(path[i + 1], u); T = (path[min(n - 1, i + 1)] - path[i]).normalized(); return p, T

# ---------------- intestino: a bolinha avança em empurrões, cada um com uma onda de aperto atrás ----------------
BALL_K = [(T_S7, 4.0), (30.9, 8.5), (31.65, 13.0), (32.45, 17.5), (33.35, 22.0), (34.45, 26.5), (T_S8, 33.0)]
def ball_s(t): return keys(t, BALL_K)
def peri(t):
    s = ball_s(t); waves = [(s - 1.85, 1.0)]
    for (t0, s0), (t1, s1) in zip(BALL_K, BALL_K[1:]):
        if t > t1: waves.append((s1 - 1.85, math.exp(-(t - t1) / 0.5)))     # anéis que já empurraram relaxam
    PERI['ball'] = s; PERI['waves'] = [w for w in waves if w[1] > 0.02]; GCUT.update()

# ---------------- câmera ----------------
def cam_hook(t):
    K = [(0.0, ((5, -82, 162), (0, 0, 157.5))), (2.1, ((4, -70, 160), (0, 0, 156.5))), (2.9, ((3, -55, 154), (0, 0, 151))), (T_S2, ((3, -50, 134), (1, 0, 129)))]
    if t <= K[0][0]: return K[0][1]
    for (t0, a), (t1, b) in zip(K, K[1:]):
        if t <= t1:
            u = sstep(t0, t1, t); return tuple(Vector(x).lerp(Vector(y), u) for x, y in zip(a, b))
    return K[-1][1]

LABELS = []
def proj(p):
    from bpy_extras.object_utils import world_to_camera_view
    c = world_to_camera_view(sc, CAM, Vector(p)); return c.x, 1 - c.y
def lights(room, inside):
    KEY.data.energy = 6.0e5 * room; RIM.data.energy = 2.5e5 * room; FILL.data.energy = 1.6e5 * room
    INL.data.energy = 2600 * inside; INL2.data.energy = 900 * inside
    for l in (SKEY, SRIM, SFILL): l.data.energy = 0.0
    EXITL.data.energy = 0.0

# ---------------- visibilidade: cada quadro liga só o que a cena usa ----------------
BOKEH = [o for o in bpy.data.objects if o.name.startswith('Sphere')]
MANAGED = [ESO.ob, STO.ob, GUT_A.ob, GUT_B.ob, GCUT_FULL.ob, GCUT.ob, STOC.ob, ESOC.ob, GUTA_C.ob, GUTB_C.ob, JUICE, GUM, GUM_B, GUM_F, FIB,
           EXITD, STG, BACKW, WALL, CAL_BACK, *CAL_PAGES, *DROPS, *ENZ, *SUGAR, *SMOKE, *CHAR, *BOKEH]
def show(*objs):
    on = set()
    for o in objs:
        if isinstance(o, (list, tuple)): on.update(o)
        else: on.add(o)
    for o in MANAGED: o.hide_render = o not in on
ROOM = [WALL, CAL_BACK, *CAL_PAGES, *BOKEH]
XR_ORG = [ESO.ob, STO.ob, GUT_A.ob, GUT_B.ob, GCUT_FULL.ob]
CUT_ORG = [STOC.ob, ESOC.ob, GUTA_C.ob, GCUT.ob, GUTB_C.ob]

# ---------------- calendário ----------------
def cal_set(c, angles, s=1.0):
    CAL_BACK.location = c + Vector((0, 0.6 * s, 0)); CAL_BACK.scale = (s, s, s)
    for k, o in enumerate(CAL_PAGES):
        o.location = c + Vector((0, -0.02 * k * s, CAL_H / 2 * s)); o.rotation_euler = (angles.get(k, 0.0), 0, 0); o.scale = (s, s, s)
CAL_IN, CAL_IN_S = Vector((1.2, -6.0, 113.0)), 0.17      # dentro do corpo (cenas 2 e 3): pequeno, na parede do fundo, ao lado do estômago
FLIP_T = [4.89 + 2.42 * (j / 11) ** 0.62 for j in range(12)]       # folhas viram cada vez mais rápido ("sete anos" … "estômago")
def flips_s2(t):
    A = {}
    for j, t0 in enumerate(FLIP_T):
        d = max(0.12, 0.34 * (1 - j / 13)); A[13 - j] = -math.radians(174 - 0.6 * j) * sstep(t0, t0 + d, t)
    return A
CAL_S2 = Vector((-16.0, 118.0, 120.0))

# ---------------- bolinha no estômago: encostada na parede (gravidade puxa para baixo e para fora) ----------------
def r_in(s): return r_stoc(s, 0) - STO_WALL
def hug_dir(s):
    p, T, Fv, Bv = sto_at(s); v = Vector((0.6, 0, -1)); v = v - T * v.dot(T); v = v - Fv * v.dot(Fv)
    return v.normalized() if v.length > 1e-3 else -Bv
def hug(s, w):
    p, T, Fv, Bv = sto_at(s); return p + hug_dir(s) * (w * max(0.0, r_in(s) - 0.8)) + Fv * 0.05
S_ST = 0.36 * STO_LEN
S_E = next(S_ST + k * 0.05 for k in range(2000) if hug(S_ST + k * 0.05, 1).z < JZ0 + 0.1)
REST_B = hug(S_REST, 1.0)
E_PT = hug(S_E, 1.0)
def place_gum_n(p, n, sq, scale=1.0, rq=None):
    """bolinha achatada ao longo da normal n (sq = quanto achata)."""
    R = n.to_track_quat('Z', 'Y').to_matrix()
    if rq is not None: R = rq.to_matrix() @ R
    a = 1 / math.sqrt(max(0.3, 1 - sq)); S = Matrix.Diagonal((scale * a, scale * a, scale * (1 - sq)))
    GUM.matrix_world = Matrix.Translation(p) @ (R @ S).to_4x4()
def ball_state(t):
    """(posição, normal da parede, achatamento) da bolinha nas cenas 2 e 3."""
    if t < 4.6:
        s = keys(t, [(T_S2, 0.72 * ESO_LEN), (4.6, ESO_LEN)]); p, T = path_at(ESO_PATH, ESO_LEN, s); return p, T, 0.0, 'eso', T
    if t < 5.82:                                   # cai pelo estômago (aceleração constante) e encosta na parede
        u = (t - 4.6) / (5.82 - 4.6); s = S_ST * u * u; w = sstep(0.0, 0.3 * STO_LEN, s)
        return hug(s, w), hug_dir(s), 0.0, 'fall', None
    if t < 9.16:                                   # bate, achata e gruda (achatamento com mola amortecida)
        dt = t - 5.82; sq = 0.17 + 0.2 * math.exp(-dt / 0.12) * math.cos(dt * 22) * (1 if dt < 0.6 else 0)
        sq += 0.06 * math.sin(2 * math.pi * 3.0 * t) * win(t, T_S3, T_S3 + 0.3, 9.0, 9.16)          # balança antes de soltar (antecipação)
        return hug(S_ST, 1.0), hug_dir(S_ST), sq, 'stick', None
    if t < 10.43:                                  # desgruda e escorrega pela parede até o suco, acelerando
        u = (t - 9.16) / (10.43 - 9.16); s = lerp(S_ST, S_E, u * u)
        sq = 0.17 * math.exp(-(t - 9.16) / 0.15)
        return hug(s, 1.0), hug_dir(s), sq, 'slide', None
    s = keys(t, [(10.43, S_E), (11.9, S_REST)])     # dentro do suco: freia e rola até o fundo
    return hug(s, 1.0), hug_dir(s), 0.05 * math.exp(-(t - 10.43) / 0.2), 'juice', None
def ball_rot(t):
    """balanço (cena 3) e rolamento no suco."""
    a = 0.22 * math.sin(2 * math.pi * 2.2 * t) * win(t, T_S3, T_S3 + 0.4, 8.9, 9.2)
    roll = 0.0
    if t > 9.16: roll = 2.2 * sstep(9.16, 10.43, t) + 1.6 * sstep(10.43, 11.9, t)
    return Quaternion((0, 1, 0), roll) @ Quaternion((1, 0, 0), a)

# ---------------- enzimas: nadam até a bolinha, batem e ricocheteiam (nunca arrancam nada) ----------------
_rng = random.Random(5)
ENZD = []
for i in range(NENZ):
    if i == 0: hs = [11.44, 13.95, 16.68, 18.95, 21.2]
    else:
        hs = [11.44 + 0.035 * i + _rng.uniform(0, 0.25)]
        while hs[-1] < 22.2: hs.append(hs[-1] + _rng.uniform(1.5, 2.4))
    out = []
    for h in hs:
        if 12.75 < h < 13.9: h = 13.9 + _rng.uniform(0, 0.4)
        if 18.7 < h < 19.6: h = 19.6 + _rng.uniform(0, 0.4)
        if out and h <= out[-1][0] + 0.6: h = out[-1][0] + 0.6
        kind = 'cap' if 13.9 <= h <= 18.7 else 'ball'
        if kind == 'cap':
            a = _rng.uniform(0, 2 * math.pi); r = 0.55 * math.sqrt(_rng.random()); off = Vector((r * math.cos(a), -0.07, 0.8 * r * math.sin(a)))
            if i == 0 and abs(h - 16.68) < 0.01: off = Vector((0.05, -0.07, 0.0))
        else:
            while True:
                off = Vector((_rng.uniform(-1, 1), _rng.uniform(-1, 0.15), _rng.uniform(-0.6, 1)))
                if 0.2 < off.length <= 1: break
            off = off.normalized()
        out.append((h, kind, off))
    side = 1 if i % 2 else -1
    wand = []
    for j in range(len(out)):
        nxt_cap = j + 1 < len(out) and out[j + 1][1] == 'cap'; cur_cap = out[j][1] == 'cap'
        dy = _rng.uniform(-1.7, -0.7) if (nxt_cap or cur_cap) else _rng.uniform(-1.3, 0.9)
        wand.append(Vector((_rng.choice((-1, 1)) * _rng.uniform(0.9, 2.3), dy, _rng.uniform(-0.4, 2.0))))
    if i == 0: wand[2] = Vector((-2.4, -1.9, 0.9))                 # a enzima que a câmera segue ricocheteia para a esquerda
    ENZD.append({'hits': out, 'wand': wand, 'start': Vector((side * _rng.uniform(4.5, 6.5), _rng.uniform(-1.0, 0.6), _rng.uniform(-0.2, 1.8))),
                 't0': 10.9 + 0.012 * i, 'far': Vector((side * _rng.uniform(3.5, 5.5), _rng.uniform(-0.8, 1.2), _rng.uniform(0.0, 2.0))),
                 'size': 0.075 * _rng.uniform(0.8, 1.25)})
def ball_center(t):
    if t < 11.9: return ball_state(t)[0]
    return REST_B
def gum_scale(t): return keys(t, [(20.0, 1.0), (23.2, 0.92)])
def hit_point(h, kind, off):
    c = ball_center(h)
    if kind == 'cap': return c + off * gum_scale(h)
    return c + off * 0.86 * gum_scale(h)
def clampj(p):
    return Vector((p.x, p.y, min(p.z, JZ0 - 0.25)))
def enz_pos(i, t):
    d = ENZD[i]; H = d['hits']
    if t < d['t0']: return None
    def wp(j): return clampj(REST_B + d['wand'][j])
    if t < H[0][0]:
        u = sstep(d['t0'], H[0][0], t) ** 1.5; return clampj(REST_B + d['start']).lerp(hit_point(*H[0]), u)
    for j in range(len(H) - 1):
        h0, h1 = H[j][0], H[j + 1][0]
        if t < h1:
            u = (t - h0) / (h1 - h0); q0 = hit_point(*H[j]); q1 = hit_point(*H[j + 1]); w = wp(j)
            if u < 0.5: x = 2 * u; return q0.lerp(w, 1 - (1 - x) ** 2)       # ricochete: sai rápido e freia
            x = 2 * u - 1; return w.lerp(q1, x * x)                         # volta acelerando
    u = sstep(H[-1][0], H[-1][0] + 1.6, t); q = hit_point(*H[-1])
    return q.lerp(clampj(REST_B + d['far']), 1 - (1 - u) ** 2)
def enzymes(t):
    on = []
    for i, o in enumerate(ENZ):
        p = enz_pos(i, t)
        if p is None: continue
        sw = Vector((math.sin(t * 9 + i), math.cos(t * 7 + 2 * i), math.sin(t * 8 + 3 * i))) * 0.03   # nadar: tremidinha
        s = ENZD[i]['size'] * sstep(ENZD[i]['t0'], ENZD[i]['t0'] + 0.2, t)
        o.location = p + sw; o.rotation_euler = (t * 1.3 + i, t * 0.9 + 2 * i, t * 1.1 + i * 0.7); o.scale = (s, s, s); on.append(o)
    return on

# ---------------- açúcar e sabor (cena 5): saem, se desmancham e são puxados para a parede ----------------
_rs = random.Random(9)
SUGD = []
for k in range(NSUG):
    while True:
        dv = Vector((_rs.uniform(-1, 1), _rs.uniform(-1, 0.4), _rs.uniform(-0.3, 1)))
        if 0.3 < dv.length <= 1: break
    dv.normalize(); SUGD.append((19.54 + 0.07 * k, dv, _rs.uniform(2.2, 3.4), _rs.uniform(0.09, 0.14), _rs.uniform(0, 6)))
SMKD = []
for k in range(NSMK):
    dv = Vector((_rs.uniform(-1, 1), _rs.uniform(-0.6, 0.6), _rs.uniform(0.2, 1))).normalized(); SMKD.append((20.23 + 0.16 * k, dv, _rs.uniform(2.4, 3.4)))
def sugar_smoke(t):
    on = []
    for o, (t0, dv, dist, sz, ph) in zip(SUGAR, SUGD):
        if t < t0: continue
        u = (t - t0) / 2.6
        if u >= 1: continue
        p0 = REST_B + dv * 0.8 * gum_scale(t0); p = p0 + (dv + Vector((0, 0.5, 0.25))) * dist * (1 - (1 - u) ** 2)
        s = sz * (1 - sstep(0.15, 1.0, u)) * sstep(0.0, 0.06, u)
        o.location = clampj(p); o.rotation_euler = (ph + t * 2, ph * 0.7 + t * 1.5, t); o.scale = (s, s, s); on.append(o)
    for o, (t0, dv, dist) in zip(SMOKE, SMKD):
        if t < t0: continue
        u = (t - t0) / 2.8
        if u >= 1: continue
        p = REST_B + dv * (0.7 + dist * (1 - (1 - u) ** 2)); s = 0.35 + 1.2 * u
        o.location = clampj(p); o.scale = (s, s, s * 0.8); o.color = (win(u, 0.0, 0.15, 0.45, 1.0), 0, 0, 1); on.append(o)
    return on

# ---------------- respingo ----------------
_rd = random.Random(3)
DROPD = [(Vector((_rd.uniform(-14, 14), _rd.uniform(-7, 3), _rd.uniform(15, 27))), _rd.uniform(0.1, 0.18)) for _ in DROPS]
T_SPL = 10.43
def splash(t):
    on = []
    for o, (v, r) in zip(DROPS, DROPD):
        dt = t - T_SPL
        if dt <= 0: continue
        p = E_PT + Vector((0, 0, 0.6)) + v * dt + Vector((0, 0, -0.5 * 150 * dt * dt))
        if p.z < JZ0 and dt > 0.05: continue
        o.location = p; o.scale = (r, r, r * 1.3); on.append(o)
    return on

# ---------------- câmera e luzes do interior ----------------
def cam_keys(t, K):
    if t <= K[0][0]: return K[0][1]
    for (t0, a), (t1, b) in zip(K, K[1:]):
        if t <= t1:
            u = sstep(t0, t1, t); return tuple(Vector(x).lerp(Vector(y), u) for x, y in zip(a, b))
    return K[-1][1]
UP = Vector((0, 0, 1))
def cam7(t, s):
    pc, Tc, Fc, Bc = gut_at(s + 0.8); drift = 0.6 * math.sin(t * 0.7)
    return pc + Fc * 13.0 + UP * (1.6 + drift) - Tc * 1.2, pc + Tc * 0.6 + UP * 0.2, pc, Fc, Tc
def inl7(pc, Fc, Tc): return pc + Fc * 9 + UP * 6, pc, pc + Fc * 6 - UP * 5 + Tc * 4
INL_STO = (REST_B + Vector((-3, -15, 9)), REST_B + Vector((0, 0, 2)), REST_B + Vector((-12, -11, -2)))
def set_inl(a, aim_at, b):
    aim(INL, a, aim_at); aim(INL2, b, aim_at)
R0 = REST_B
CAM_S2 = ((8.5, -60, 117), (8.5, -5, 115))
def follow_ball(t, loc, tgt):
    """cenas 2 e 3: a câmera chega perto da bolinha quando ela gruda e acompanha a queda até o suco."""
    w = sstep(7.5, 8.5, t) * (1 - sstep(10.9, 11.8, t))     # até "Mas" a câmera fica aberta (estômago inteiro + calendário)
    if w <= 0: return loc, tgt
    pb = ball_state(min(t, 11.89))[0]
    t2 = Vector(tgt).lerp(pb, 0.8 * w); off = (Vector(loc) - Vector(tgt)) * (1 - 0.45 * w)
    return t2 + off, t2
CAM_S3 = ((R0.x + 1.0, R0.y - 15, R0.z + 3.0), (R0.x + 0.5, R0.y, R0.z - 1.0))
CAM_S6 = ((2.5, -38, 112), (2.5, -7, 107.5))

# ---------------- alívio (cena 9) ----------------
def relief(t):
    inh = win(t, T_S9, T_S9 + 0.3, T_S9 + 0.35, T_S9 + 0.6)          # inspira (antecipação)
    exh = sstep(T_S9 + 0.35, T_S9 + 1.0, t)                          # solta o ar
    ovs = 0.25 * math.sin(max(0.0, t - T_S9 - 1.0) * 7) * math.exp(-max(0.0, t - T_S9 - 1.0) / 0.35) * (t > T_S9 + 1.0)
    sh = 0.035 * inh - 0.03 * exh - 0.01 * ovs
    for side, sg in (('l', 1), ('r', -1)): rot('clavicle_' + side, (0, 1, 0), -sh * sg)
    rot('spine_03', (1, 0, 0), -0.02 * inh + 0.03 * exh + 0.01 * math.sin(t * 2.0))
    rot('head', (1, 0, 0), -0.05 * exh + 0.01 * ovs)
    rot('neck_01', (0, 1, 0), 0.05 * exh)
    SK_JAW.value = 0.0; SK_GRIND.value = 0.0      # solta o ar pelo nariz: a boca fica fechada e natural
    SK_BROW.value = 0.25 * win(t, T_S9 + 0.3, T_S9 + 0.6, T_S9 + 1.2, T_S9 + 1.8)
    for o in BROWS: o.location.z = 0.5 * SK_BROW.value
HAND_BELLY = Vector((12.0, -20.0, 117.0))

def state(t):
    LABELS.clear(); body_state(t); IK.influence = 0.0; HTRK.influence = 0.0; sc.view_settings.exposure = 0.0
    set_g(BFO=1.0, STOA=1.0, CUTA=1.0); STW['a'] = 0.0; RIP['src'] = []
    BACKW.location.y = -1.0; BACKW.scale = (1.4, 1.4, 1.0); BACKW.location.z = 100.0
    if t < T_S2:                                   # ---- cena 1: gancho ----
        BACKW.location.z = 95.0; BACKW.scale = (1, 1, 1)
        show(CHAR, ROOM, ESO.ob, STO.ob, GUT_A.ob, GUT_B.ob, GCUT_FULL.ob, GUM if t >= T_GULP + 0.1 else None)
        for g in GUTS: g.ob.data.materials[0] = M['gut_xr']
        cal_set(CAL_C, {}); lights(1.0, 0.0)
        loc, tgt = cam_hook(t); cam_set(loc, tgt, 50, 2.8)
        a = sstep(T_GULP + 0.05, T_GULP + 0.35, t)
        sb = keys(t, [(T_GULP + 0.1, 0.0), (T_S2, 0.72 * ESO_LEN)])
        p, T = path_at(ESO_PATH, ESO_LEN, sb)
        w = keys(t, [(T_GULP + 0.1, 5.0), (T_S2, 11.0)])
        set_g(XRA=a, XRC=p.z - 2.0, XRW=w, XALL=0.0, HIDE=0.0, ORG=1.0 if a > 0 else 0.0, GUMCOL=0.0)
        place_gum(p, T, 1.3, 1.15)
    elif t < T_S3:                                 # ---- cena 2: cai no estômago e "gruda"; o calendário dispara ----
        for g in GUTS: g.ob.data.materials[0] = M['gut_xr']
        sta = sstep(T_S2 + 0.05, T_S2 + 0.7, t)
        hd = sstep(5.0, 5.7, t)                      # o corpo some quando a câmera entra no estômago: a mucosa fica com a cor real
        xr = [ESO.ob, GUT_A.ob, GUT_B.ob, GCUT_FULL.ob] if hd < 1 else []
        cut = [ESOC.ob, GUTA_C.ob, GCUT.ob, GUTB_C.ob, BACKW] if hd > 0 else []
        if hd > 0: BACKW.location.y = 3.0
        CAL = [CAL_BACK, *CAL_PAGES] if hd > 0 else []
        if hd > 0: cal_set(CAL_IN, flips_s2(t), CAL_IN_S)
        else: cal_set(CAL_S2, flips_s2(t))
        show(CHAR if hd < 1 else None, ROOM if hd < 0.6 else None, xr, cut, STO.ob if sta < 1 else None, STOC.ob, JUICE if sta > 0.5 else None, GUM, CAL)
        lights(1.0 - hd, lerp(0.55, 1.0, sstep(4.4, 5.4, t)) * sta)
        set_inl(*INL_STO)
        p, n, sq, ph, T = ball_state(t)
        w = keys(t, [(T_S2, 11.0), (4.4, 14.0)])
        set_g(XRA=1.0, XRC=keys(t, [(T_S2, p.z - 2.0), (4.4, 120.0)]), XRW=w, XALL=sstep(T_S2, 4.5, t) * (1 - hd), HIDE=hd, ORG=1.0 - hd, CUTA=hd, GUMCOL=0.0,
              STOA=sta, BFO=lerp(1.0, 0.3, sstep(T_S2, 4.8, t)))
        if ph == 'eso': place_gum(p, T, lerp(1.3, 1.0, sstep(T_S2, 4.6, t)), lerp(1.15, 1.0, sstep(T_S2, 4.6, t)))
        else: place_gum_n(p, n, sq)
        juice_update(t)
        loc, tgt = cam_keys(t, [(T_S2, ((3, -50, 134), (1, 0, 129))), (5.0, CAM_S2), (T_S3, ((8.8, -58, 116.5), (8.8, -5, 114.8)))])
        loc, tgt = follow_ball(t, loc, tgt); cam_set(loc, tgt, 50, 4.0)
    elif t < T_S6:                                 # ---- cenas 3 a 5: suco, enzimas, corte da bolinha, açúcar e sabor ----
        hd = 1.0
        room = 1.0 - hd
        for g in GUTS: g.ob.data.materials[0] = M['gut_xr']
        xr = [ESO.ob, GUT_A.ob, GUT_B.ob, GCUT_FULL.ob] if hd < 1 else []
        cut = [ESOC.ob, GUTA_C.ob, GCUT.ob, GUTB_C.ob, BACKW] if hd > 0 else []
        objs = [CHAR if hd < 1 else None, ROOM if hd < 0.6 else None, STOC.ob, JUICE, xr, cut]
        cal_set(CAL_IN, flips_s2(T_S3), CAL_IN_S); objs += [CAL_BACK, *CAL_PAGES] if t < 8.6 else []
        set_g(XRA=1.0 - hd, XRC=120.0, XRW=14.0, XALL=1.0, HIDE=hd, ORG=1.0 - hd, CUTA=hd, BFO=lerp(0.3, 1.0, sstep(T_S3, 8.2, t)),
              GUMCOL=keys(t, [(20.0, 0.0), (23.2, 1.0)]))
        BACKW.location.y = 3.0
        PERI['ball'] = -99.0; PERI['waves'] = []; GCUT.update()
        lights(room, 1.0); set_inl(*INL_STO)
        if t >= 10.43: RIP['src'] = [(E_PT, 10.43, 0.22)]
        if t < 12.85 or t >= 19.47:                # bolinha inteira
            p, n, sq, ph, _ = ball_state(t) if t < 11.9 else (REST_B, hug_dir(S_REST), 0.0, 'rest', None)
            place_gum_n(p, n, sq, gum_scale(t), ball_rot(t)); objs.append(GUM)
        else:                                      # corte: a metade da frente sai e mostra as fibras; volta no fim da cena 4
            sc_ = gum_scale(t); Mb = Matrix.Translation(REST_B) @ Matrix.Diagonal((sc_, sc_, sc_, 1.0))
            GUM_B.matrix_world = Mb
            d = sstep(12.85, 13.75, t) - sstep(18.85, 19.45, t)
            GUM_F.matrix_world = Matrix.Translation(REST_B + Vector((-4.5, -2.0, 3.5)) * d) @ Matrix.Rotation(0.9 * d, 4, 'Z') @ Matrix.Diagonal((sc_, sc_, sc_, 1.0))
            objs += [GUM_B, GUM_F, FIB]
        objs += splash(t) + enzymes(t) + sugar_smoke(t)
        show(*objs); juice_update(t)
        # câmera: segue a queda até o suco, entra no corte da bolinha, segue uma enzima, recua para ver o açúcar e o sabor
        B_ = REST_B
        K = [(T_S3, ((8.8, -58, 116.5), (8.8, -5, 114.8))), (9.1, ((9, -36, 114.5), (9.5, -6, 111.5))), (11.0, CAM_S3), (T_S4, ((B_.x + 0.5, B_.y - 13, B_.z + 2.4), (B_.x + 0.4, B_.y, B_.z - 0.9))),
             (14.2, ((B_.x + 0.6, B_.y - 7.5, B_.z + 1.2), (B_.x + 0.1, B_.y, B_.z - 0.55))), (16.0, ((B_.x + 0.3, B_.y - 5.6, B_.z + 0.7), (B_.x + 0.05, B_.y, B_.z - 0.5))),
             (17.3, ((B_.x - 0.7, B_.y - 6.0, B_.z + 0.8), (B_.x - 0.45, B_.y, B_.z - 0.45))), (19.2, ((B_.x - 0.3, B_.y - 8.5, B_.z + 1.5), (B_.x, B_.y, B_.z - 0.7))),
             (21.4, ((B_.x + 0.2, B_.y - 15, B_.z + 3.2), (B_.x + 0.3, B_.y + 0.5, B_.z + 0.1))), (T_S6, ((B_.x + 0.9, B_.y - 16, B_.z + 3.4), (B_.x + 0.6, B_.y + 0.5, B_.z + 0.2)))]
        loc, tgt = cam_keys(t, K); loc, tgt = follow_ball(t, loc, tgt); cam_set(loc, tgt, 50, lerp(4.0, 5.6, hd))
        a = win(t, 12.95, 13.25, 15.9, 16.3)
        if a > 0.01:
            bpy.context.view_layer.update(); u, v = proj(REST_B + Vector((0, 0, 1.2))); LABELS.append(['base do chiclete', u, v, a])
    elif t < T_S7:                                 # ---- cena 6: a onda do estômago empurra a bolinha para o intestino ----
        set_g(XRA=0.0, XALL=0.0, HIDE=1.0, ORG=0.0, GUMCOL=1.0)
        lights(0.0, 1.0)
        STW['c'] = keys(t, [(24.57, 0.25 * STO_LEN), (27.51, STO_LEN - 2.6), (28.2, STO_LEN + 3.0)]); STW['a'] = sstep(24.57, 25.0, t) * (1 - sstep(27.6, 28.2, t))
        STOC.update(); juice_update(t); PERI['ball'] = -99.0; PERI['waves'] = []; GCUT.update()
        objs = [CUT_ORG, BACKW, JUICE, GUM]
        if t < 27.51:
            s = max(S_REST, STW['c'] + 2.6) if t > 24.57 else S_REST
            w = 1 - sstep(0.85 * STO_LEN, STO_LEN, s); p = hug(s, w)
            pT = sto_at(min(s, STO_LEN))[1]
            q0 = ball_rot(24.0) @ hug_dir(S_REST).to_track_quat('Z', 'Y')
            q = q0.slerp(pT.to_track_quat('X', 'Z'), sstep(26.9, 27.5, t))
            st = lerp(1.0, 1.15, sstep(27.1, 27.51, t))
            S = Matrix.Diagonal((st * 0.92, 0.92 / math.sqrt(st), 0.92 / math.sqrt(st))) if sstep(26.9, 27.5, t) > 0 else Matrix.Diagonal((0.92, 0.92, 0.92))
            GUM.matrix_world = Matrix.Translation(p) @ (q.to_matrix() @ S).to_4x4()
        else:
            sg = keys(t, [(27.51, 0.0), (T_S7, GS0 + BALL_K[0][1])]); p, T, _, _ = gutfull_at(sg); place_gum(p, T, 1.15, 0.92)
        objs += enzymes(t) if t < 24.7 else []
        show(*objs)
        BACKW.location.y = lerp(3.0, -1.0, sstep(27.6, 29.2, t))
        # câmera: plano médio do estômago, depois segue a bolinha e chega no enquadramento da cena 7
        loc0, tgt0 = cam_keys(t, [(T_S6, ((R0.x + 0.9, R0.y - 16, R0.z + 3.4), (R0.x + 0.6, R0.y + 0.5, R0.z + 0.2))), (26.6, CAM_S6)])
        k = sstep(27.1, 28.3, t)
        tgt1 = Vector(tgt0).lerp(p, k); off = (Vector(loc0) - Vector(tgt0)).lerp(Vector((0, -14.0, 2.5)), sstep(27.1, T_S7, t))
        loc1 = tgt1 + off
        l7, t7, pc, Fc, Tc = cam7(T_S7, BALL_K[0][1]); e = sstep(28.4, T_S7, t)
        cam_set(Vector(loc1).lerp(l7, e), Vector(tgt1).lerp(t7, e), 50, 5.6)
        a1, aa, b1 = INL_STO; a2, aa2, b2 = inl7(pc, Fc, Tc); f = sstep(27.4, T_S7, t)
        set_inl(a1.lerp(a2, f), aa.lerp(aa2, f), b1.lerp(b2, f))
    elif t < T_S8:                                  # ---- cena 7: viagem pelo intestino ----
        set_g(XRA=0.0, XALL=0.0, HIDE=1.0, ORG=0.0, GUMCOL=1.0)
        lights(0.0, 1.0)
        show(GUTA_C.ob, GCUT.ob, GUTB_C.ob, BACKW, GUM)
        peri(t); s = ball_s(t); p, T, Fv, Bv = gut_at(s)
        place_gum(p, T, 1.15, 0.92)
        loc, tgt, pc, Fc, Tc = cam7(t, s); cam_set(loc, tgt, 50, 5.6)
        a, aa, b = inl7(pc, Fc, Tc); set_inl(a, aa, b)
        bpy.context.view_layer.update()
        a = win(t, 30.0, 30.3, 33.6, 34.0)
        if a > 0.01:
            q, _, _, _ = gut_at(s + 2.5); u, v = proj(q + UP * (GUT_R + 1.6)); LABELS.append(['intestino', u, v, a])
    elif t < T_S9:                                  # ---- cena 8: o fim do tubo vira luz branca ----
        set_g(XRA=0.0, XALL=0.0, HIDE=1.0, ORG=0.0, GUMCOL=1.0)
        lights(0.0, 1.0)
        show(GUTA_C.ob, GCUT.ob, BACKW, GUM, EXITD)
        BACKW.scale = (4.0, 4.0, 1.0)                 # a parede do fundo cobre todo o quadro no fim do tubo
        peri(t); s = ball_s(t); p, T, Fv, Bv = gut_at(s)
        place_gum(p, T, 1.15, 0.92)
        loc, tgt, pc, Fc, Tc = cam7(t, s)
        la = pc - Tc * 7.0 + UP * 0.9 + Fc * 1.8; ta = pc + Tc * 9.0 + UP * 0.1
        e = sstep(36.3, 37.7, t); cam_set(loc.lerp(la, e), tgt.lerp(ta, e), 50, 5.6)
        a, aa, b = inl7(pc, Fc, Tc); set_inl(a, aa, b)
        EXIT_EM.inputs['Strength'].default_value = lerp(3.0, 14.0, sstep(36.4, 38.6, t))
        EXITL.data.energy = 1800 * sstep(36.2, 38.4, t)
        sc.view_settings.exposure = 4.6 * sstep(37.3, 38.72, t) ** 1.6
    elif t < T_S10:                                 # ---- cena 9: de volta ao quarto, alívio, mão na barriga ----
        for g in GUTS: g.ob.data.materials[0] = M['gut_xr']
        BACKW.location.z = 95.0; BACKW.scale = (1, 1, 1)
        relief(t)
        # mão: parte da posição natural e vai até a barriga (IK), com acomodação no fim
        bpy.context.view_layer.update()
        hb = RIG.matrix_world @ RIG.pose.bones['lowerarm_l'].tail
        k = sstep(T_S9 + 0.25, T_S9 + 0.95, t)
        circ = Vector((0.9 * math.sin((t - 39.6) * 3.2), 0, 0.6 * math.cos((t - 39.6) * 3.2) - 0.6)) * sstep(39.6, 39.9, t)
        HAND_T.location = hb.lerp(HAND_BELLY, k) + circ + Vector((0, 0, 0.8)) * math.sin(k * math.pi) * (1 - k)
        IK.influence = sstep(T_S9 + 0.2, T_S9 + 0.6, t)
        HTRK.influence = 0.85 * sstep(T_S9 + 0.5, T_S9 + 1.0, t); HAND_A.location = HAND_BELLY + Vector((-20, -1.5, -2.0)) + circ
        xa = win(t, 39.6, 39.95, 40.75, 41.0)
        set_g(XRA=xa, XRC=116.0, XRW=7.5, XALL=0.0, HIDE=0.0, ORG=1.0 if xa > 0 else 0.0, GUMCOL=1.0)
        show(CHAR, ROOM, ESO.ob, STO.ob, GUT_A.ob, GUT_B.ob, GCUT_FULL.ob)
        cal_set(CAL_S9, {13: -math.radians(174), 12: -math.radians(173.4)})
        lights(1.0, 0.0)
        sc.view_settings.exposure = 2.6 * (1 - sstep(T_S9, T_S9 + 0.6, t))
        loc, tgt = cam_keys(t, [(T_S9, ((4, -60, 158), (0, 0, 155.5))), (40.4, ((5, -128, 141), (0, 0, 134))), (T_S10, ((6, -132, 141.5), (0, 0, 134)))])
        cam_set(loc, tgt, 50, 2.8)
    else:                                           # ---- cena 10: a bolinha inteira num palco branco ----
        set_g(XRA=0.0, XALL=0.0, HIDE=0.0, ORG=0.0, GUMCOL=1.0)
        show(STG, GUM)
        for l in (KEY, RIM, FILL, INL, INL2): l.data.energy = 0.0
        SKEY.data.energy = 4.0e4; SRIM.data.energy = 2.2e4; SFILL.data.energy = 1.6e4
        GUM.matrix_world = Matrix.Identity(4); place_gum_n(Vector((0, 0, 0)), Vector((0, 0, 1)), 0.04, 0.92)
        bpy.context.view_layer.update()
        zmin = min((GUM.matrix_world @ v.co).z for v in GUM.data.vertices)
        place_gum_n(STAGE + Vector((0, 0, -zmin)), Vector((0, 0, 1)), 0.04, 0.92)
        dr = sstep(T_S10, DUR, t)
        cam_set(STAGE + Vector((2.6 - 0.9 * dr, -9.0 + 0.6 * dr, 4.4 - 0.3 * dr)), STAGE + Vector((0, 0, 0.35)), 50, 3.2)
    bpy.context.view_layer.update()

CAL_S9 = Vector((44.0, 118.0, 172.0))
BALL_K += [(37.1, 37.0), (37.95, 40.0), (T_S9, 42.3)]

def render_frames(times, outdir, names):
    os.makedirs(outdir, exist_ok=True)
    for t, nm in zip(times, names):
        fp = os.path.join(outdir, nm + '.png')
        if os.path.exists(fp) and not os.environ.get('FORCE'): continue
        state(t); sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
        json.dump(LABELS, open(os.path.join(outdir, nm.replace('f_', 'l_') + '.json'), 'w'))
OUTA = os.environ.get('OUTA', os.path.join(HERE, 'out'))
if os.environ.get('TT'):
    ts = [float(x) for x in os.environ['TT'].split(',')]
    render_frames(ts, OUTA, ['t_%05.2f' % x for x in ts])
elif len(args) >= 2:
    f0, f1 = int(args[0]), int(args[1]); st = int(args[2]) if len(args) > 2 else 1
    fs = list(range(f0, min(f1, int(round(DUR * FPS))), st))
    render_frames([f / FPS for f in fs], OUTA, ['f_%04d' % f for f in fs])
