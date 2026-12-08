# Animação do Short do escorpião (38,0 s, 30 fps). Tudo é função do tempo t.
# Uso: blender -b -P anim.py -- F0 F1 [STEP]     env: RES=WxH, SPP, OUTA; TT="1.2,3.9" renderiza só esses tempos; CHECK=1 confere o pé x tênis.
import os, sys, math, json
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
HERE = os.path.dirname(os.path.abspath(__file__))
__file__ = os.path.join(HERE, 'cena.py'); exec(open(__file__).read())
DUR, FPS = 38.0, 30
def win(t, a, b, c, d): return sstep(a, b, t) * (1 - sstep(c, d, t))
def keys(t, K):
    if t <= K[0][0]: return K[0][1]
    for (t0, v0), (t1, v1) in zip(K, K[1:]):
        if t <= t1: return lerp(v0, v1, sstep(t0, t1, t))
    return K[-1][1]
def cam_keys(t, K):
    if t <= K[0][0]: return K[0][1]
    for (t0, a), (t1, b) in zip(K, K[1:]):
        if t <= t1:
            u = sstep(t0, t1, t); return tuple(Vector(x).lerp(Vector(y), u) for x, y in zip(a, b))
    return K[-1][1]
T_S2, T_S3, T_S4, T_S5, T_S6, T_S7, T_S8, T_S9, T_S10 = 4.58, 7.02, 12.33, 15.24, 20.60, 23.41, 28.58, 31.90, 34.47
T_PICA = 3.84
LABELS = []
def proj(p):
    from bpy_extras.object_utils import world_to_camera_view
    c = world_to_camera_view(sc, CAM, Vector(p)); return c.x, 1 - c.y
def rot(b, axis, a):
    pb = RIG.pose.bones.get(b)
    if pb: pb.rotation_quaternion = Quaternion(Vector(axis), a)
ALL = CHAR + SHOE_PARTS + SCPARTS + [FLOOR, BED, BEDF, WALL, HEART, *LUNGS, *VESS, *CLOCK_PARTS, *KSHOE]
def show(*objs):
    on = set()
    for o in objs:
        if isinstance(o, (list, tuple)): on.update(o)
        elif o is not None: on.add(o)
    for o in ALL: o.hide_render = o not in on
ROOM = [FLOOR, BED, BEDF, WALL]

# ---------------- escorpião dentro do bico do tênis ----------------
# espaço "de pé" do pé: o bico fica em y = TOE_Y - TOE_SPACE; o escorpião olha para o calcanhar (+Y)
SC_LOCAL = Matrix.Translation(Vector((FR_C.x + 0.3, TOE_Y - TOE_SPACE + 4.6, ZB + 0.02))) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Diagonal((SC_SCALE, SC_SCALE, SC_SCALE, 1.0))
def scorp_hook(t):
    SCORP.matrix_world = SHOE_M @ SC_LOCAL
    # cauda: encolhe (antecipação) e chicoteia no "pica", depois volta devagar
    ant = win(t, T_PICA - 0.3, T_PICA - 0.08, T_PICA - 0.05, T_PICA + 0.02)
    hit = sstep(T_PICA - 0.05, T_PICA + 0.02, t) * (1 - sstep(T_PICA + 0.25, T_PICA + 0.9, t))
    curl = [0.35, 0.6, 0.65, 0.65, 0.7, 0.8]
    tail = [a - 0.1 * ant for a in curl]
    palp = 0.6 * sstep(2.6, 3.2, t)              # pinças abrem quando o pé chega perto (defesa)
    ph = {(s_, k): 0.4 * k + (0.0 if s_ > 0 else math.pi) for s_ in (1, -1) for k in range(4)}
    sc_pose(tail=tail, palp=palp, legs_ph=ph, strike=hit); sc_ground()

def sc_ground():
    """apoia as pontas das patas no chão (nada flutua, nada atravessa)."""
    bpy.context.view_layer.update(); tips = []
    for (cx, fe, pa, ti, ta) in LEGS.values(): tips.append((ta.matrix_world @ Vector((0.3, 0, 0))).z)
    floor = (SHOE_M @ Vector((0, 0, ZB))).z; SCORP.location.z += floor - min(tips) + 0.01
# ---------------- pé entrando no tênis ----------------
def foot_k(t):
    """0 = pé no alto; 1 = parado na picada (com freio no fim, sem ir até o escorpião)."""
    return keys(t, [(1.6, 0.0), (T_PICA - 0.05, 1.0)])
def legs_seated(t, k):
    foot_world('l', Matrix.Translation(Vector((24.0, -44.0, -FOOT_ZMIN))) @ Matrix.Translation(-FR_C) @ FOOT_REST @ Matrix.Identity(4))
    foot_world('r', SHOE_M @ foot_off(k) @ FOOT_REST)
def body_hook(t):
    for side, sg in (('l', 1), ('r', -1)): rot('upperarm_' + side, (0, 1, 0), 0.9 * sg)
    rot('spine_03', (1, 0, 0), 0.25)          # inclinado para a frente, calçando o tênis
    legs_seated(t, foot_k(t))

# ---------------- criança (cena 7) ----------------
def kid(t):
    # o mesmo modelo, de pé e menor, no espaço da criança; sem rosto no quadro
    IKC['l'].influence = 0.0; IKC['r'].influence = 0.0
    for pb in RIG.pose.bones: pb.rotation_quaternion = Quaternion()
    for side, sg in (('l', 1), ('r', -1)): rot('upperarm_' + side, (0, 1, 0), 1.05 * sg)
    rot('spine_03', (1, 0, 0), 0.012 * math.sin(t * 2.4))                   # respiração
    RIG.location = KID; RIG.scale = (KS, KS, KS)

def state(t):
    LABELS.clear(); sc.view_settings.exposure = 0.0
    for l in (KEY, RIM, FILL): l.data.energy = 0.0
    for l in (KL, KR): l.data.energy = 0.0
    RIG.location = (0, 0, SEAT_DZ); RIG.scale = (1, 1, 1); IKC['l'].influence = 1.0; IKC['r'].influence = 1.0
    set_g(XRA=0.0, XALL=0.0, HIDE=0.0, ZCH=157.5 + SEAT_DZ, SXA=0.0, SXALL=0.0, BFO=1.0, VF1=0.0, VF2=0.0, HA=0.0, LA=0.0)
    if t < T_S2:                                   # ---- cena 1: gancho ----
        KEY.data.energy = 5.0e5; RIM.data.energy = 1.2e5; FILL.data.energy = 1.4e5
        show(CHAR, ROOM, SHOE_PARTS, SCPARTS)
        body_hook(t); scorp_hook(t)
        # faixa de raio-X percorre o tênis do bico para trás e fica (revela o escorpião no "dentro")
        c = keys(t, [(1.45, TOE_Y - 4.0), (2.4, TOE_Y + 9.0)])
        set_g(SXA=sstep(1.4, 1.65, t), SXC=c, SXW=keys(t, [(1.45, 3.0), (2.4, 9.0)]), SXALL=sstep(2.1, 2.6, t))
        toe = SHOE_M @ Vector((FR_C.x, TOE_Y + 1.0, ZB + 2.0)); scc = SHOE_M @ Vector((FR_C.x + 0.3, TOE_Y + 3.2, ZB + 0.5))
        loc, tgt = cam_keys(t, [(0.0, (toe + Vector((-26, -40, 30)), toe + Vector((0, 9, -4.5)))), (2.0, (toe + Vector((-20, -30, 21)), toe + Vector((0, 6.0, -3.5)))),
                                (T_PICA, (scc + Vector((-9, -13.5, 9.5)), scc + Vector((0, 1.2, -2.6)))), (T_S2, (scc + Vector((-8.5, -12.5, 9.0)), scc + Vector((0, 1.2, -2.5))))])
        cam_set(loc, tgt, 50, 4.0, focus=(Vector(loc) - toe).length)
        if os.environ.get('CAMSIDE'):      # vista de lado só para conferir a anatomia
            c = SCORP.matrix_world.to_translation() + Vector((0, 0, 1.0)); cam_set(c + Vector((-float(os.environ['CAMSIDE']), -2.0, 3.0)), c, 50, 8.0)
    elif T_S7 <= t < T_S8:                         # ---- cena 7: tronco pequeno, o veneno chega ao coração e ao pulmão ----
        kid(t); KL.data.energy = 3.0e5; KR.data.energy = 1.5e5
        show(CHAR, HEART, LUNGS, VESS, CLOCK_PARTS, KSHOE)
        set_g(XALL=1.0, XRA=1.0, XRC=110.0, XRW=60.0, ZCH=KID.z + KS * 157.5, BFO=0.55,
              VF1=keys(t, [(23.5, 0.0), (25.74, 1.04)]), HA=keys(t, [(25.3, 0.0), (26.2, 1.0)]), VF2=keys(t, [(25.9, 0.0), (26.64, 1.04)]), LA=keys(t, [(26.4, 0.0), (28.3, 1.0)]))
        hrs = 7.0 + 0.6 * (t - T_S7) + 3.0 * sstep(27.2, 28.58, t) ** 1.5      # ponteiros aceleram no "poucas horas"
        clock_set(KID + Vector((6.0, 45.0, 66.0)), 26.0, hrs)
        for o in KSHOE: o.matrix_world = Matrix.Translation(KID + Vector((-13.0, 26.0, 47.0))) @ Matrix.Rotation(0.5, 4, 'Z') @ Matrix.Diagonal((0.6, 0.6, 0.6, 1.0)) @ Matrix.Translation(-SH_POS) @ SHOE_M
        z = keys(t, [(T_S7, 59.0), (25.6, 70.0), (27.0, 72.0), (T_S8, 72.5)])
        cam_set(KID + Vector((3.0 + 1.2 * math.sin(t * 0.4), -50.0, z + 1.0)), KID + Vector((0.5, 0.0, z)), 50, 4.0)
    bpy.context.view_layer.update()

def check_shoe(t0, t1, step):
    """conta vértices do pé que entram na malha do tênis (deve dar 0 em todos os quadros)."""
    worst = 0
    for f in range(int(t0 * FPS), int(t1 * FPS) + 1, step):
        t = f / FPS; state(t); bvhs = shoe_bvh(); dg = bpy.context.evaluated_depsgraph_get()
        ev = BODY.evaluated_get(dg); me = ev.to_mesh(); n = 0
        for i in FOOT_V:
            p = BODY.matrix_world @ me.vertices[i].co
            if any(inside(b, p) for b in bvhs):
                n += 1
                if os.environ.get('DBG') and n <= 12: q = SHOE_M.inverted() @ p; print('  X', round(q.x - FR_C.x, 2), round(q.y, 2), round(q.z - ZB, 2), [o.name for o, b in zip(SHOE_PARTS, bvhs) if inside(b, p)])
        ev.to_mesh_clear(); worst = max(worst, n); print('PE_X_TENIS t=%.2f atravessando=%d' % (t, n))
    print('PIOR', worst)
# narração regravada (08/12, "o animal peçonhento"): a animação foi cronometrada no áudio aprovado (som/v1).
# WARP leva o tempo do áudio novo para o tempo da animação, palavra por palavra, então cada ação continua na sua palavra.
def _anchors():
    nw = json.load(open(os.path.join(HERE, '..', 'words.json'))); ow = json.load(open(os.path.join(HERE, '..', 'som', 'v1', 'words.json')))
    nw = [w for w in nw if not w[0].lower().startswith('peçonhento')]
    assert len(nw) == len(ow), (len(nw), len(ow))
    A = [(0.0, 0.0)] + [(n[1], o[1]) for n, o in zip(nw, ow) if n[1] > 0] + [(nw[-1][2], ow[-1][2]), (DUR, DUR)]
    return sorted(set(A))
WARP_A = _anchors()
def warp(t):
    for (n0, o0), (n1, o1) in zip(WARP_A, WARP_A[1:]):
        if t <= n1: return o0 + (o1 - o0) * (t - n0) / max(1e-6, n1 - n0)
    return t
def render_frames(times, outdir, names):
    os.makedirs(outdir, exist_ok=True)
    for t, nm in zip(times, names):
        fp = os.path.join(outdir, nm + '.png')
        if os.path.exists(fp) and not os.environ.get('FORCE'): continue
        state(warp(t)); sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
        json.dump(LABELS, open(os.path.join(outdir, nm.replace('f_', 'l_') + '.json'), 'w'))
OUTA = os.environ.get('OUTA', os.path.join(HERE, 'out'))
if os.environ.get('CHECK'): check_shoe(float(os.environ.get('C0', 1.5)), float(os.environ.get('C1', T_S2)), int(os.environ.get('CST', 2)))
elif os.environ.get('TT'):
    ts = [float(x) for x in os.environ['TT'].split(',')]
    render_frames(ts, OUTA, ['t_%05.2f' % x for x in ts])
elif len(args) >= 2:
    f0, f1 = int(args[0]), int(args[1]); st = int(args[2]) if len(args) > 2 else 1
    fs = list(range(f0, min(f1, int(round(DUR * FPS))), st))
    render_frames([f / FPS for f in fs], OUTA, ['f_%04d' % f for f in fs])
