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
def interior(on):
    BACKW.hide_render = not on
    for o in (WALL, CAL_BACK, *CAL_PAGES): o.hide_render = on
    for g in GUTS: g.ob.data.materials[0] = M['gut_out'] if on else M['gut_xr']

def state(t):
    LABELS.clear(); body_state(t)
    if t < T_S2:                                   # ---- cena 1: gancho ----
        interior(False); lights(1.0, 0.0)
        loc, tgt = cam_hook(t); cam_set(loc, tgt, 50, 2.8)
        a = sstep(T_GULP + 0.05, T_GULP + 0.35, t)
        sb = keys(t, [(T_GULP + 0.1, 0.0), (T_S2, 0.72 * ESO_LEN)])
        p, T = path_at(ESO_PATH, ESO_LEN, sb)
        w = keys(t, [(T_GULP + 0.1, 5.0), (T_S2, 11.0)])
        set_g(XRA=a, XRC=p.z - 2.0, XRW=w, XALL=0.0, HIDE=0.0, ORG=1.0 if a > 0 else 0.0, GUMCOL=0.0)
        GUM.hide_render = t < T_GULP + 0.1; place_gum(p, T, 1.3, 1.15)
        GCUT.ob.hide_render = True; GCUT_FULL.ob.hide_render = False
        for o in (ESO.ob, STO.ob): o.hide_render = False
    elif T_S7 <= t < T_S8:                          # ---- cena 7: viagem pelo intestino ----
        interior(True); lights(0.0, 1.0)
        set_g(XRA=0.0, XALL=0.0, HIDE=1.0, ORG=0.0, GUMCOL=1.0)
        for o in (ESO.ob, STO.ob, GCUT_FULL.ob): o.hide_render = True
        GCUT.ob.hide_render = False; GUM.hide_render = False
        peri(t); s = ball_s(t); p, T, Fv, Bv = gut_at(s)
        place_gum(p, T, 1.15, 0.92)
        pc, Tc, Fc, Bc = gut_at(s + 0.8)
        up = Vector((0, 0, 1)); drift = 0.6 * math.sin(t * 0.7)
        cam_set(pc + Fc * 13.0 + up * (1.6 + drift) - Tc * 1.2, pc + Tc * 0.6 + up * 0.2, 50, 5.6)
        INL.location = pc + Fc * 9 + up * 6; aim(INL, INL.location, pc); INL2.location = pc + Fc * 6 - up * 5 + Tc * 4; aim(INL2, INL2.location, pc)
        bpy.context.view_layer.update()
        a = win(t, 30.0, 30.3, 33.6, 34.0)
        if a > 0.01:
            q, _, _, _ = gut_at(s + 2.5); u, v = proj(q + up * (GUT_R + 1.6)); LABELS.append(['intestino', u, v, a])
    bpy.context.view_layer.update()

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
