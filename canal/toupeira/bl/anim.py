# Animação da toupeira (31,2 s = narração 0,60–30,50 s + respiro). state(t, mundo) posa tudo no tempo t.
#   A = montinho + toupeira (cenas 1–4: sai da terra, a mão vira raio-X, osso âmbar, dedos dobram)
#   C = mãozinha do embrião no líquido (cenas 5–6)
#   D = terra em corte com a mão em raio-X cavando (cenas 7–8)
#   E = volta ao montinho (fim da cena 8, fecha o loop com a 1ª imagem) — mesmo mundo A, outra câmera
# Passagens A→C, C→D, D→E por fusão (as duas câmeras andando), nunca corte seco.
# Uso:  RES=540x960 SPP=8 blender -b -P anim.py -- <saida> <quadro_ini> <quadro_fim> [passo]
#       CHECK=1 ... -> não renderiza; mede contato (tools/check_contact.py) e grava contato_<ini>_<fim>.md
#       TT=3.9,23.14 ... -> renderiza só esses instantes (quadros de conferência)
import bpy, os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '..')
exec(open(os.path.join(HERE, 'base.py')).read())
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
exec(open(os.path.join(HERE, 'mundo_a.py')).read())
exec(open(os.path.join(HERE, 'toupeira.py')).read())
exec(open(os.path.join(ROOT, 'tools', 'check_contact.py')).read())
exec(open(os.path.join(ROOT, 'tools', 'camera_num.py')).read())
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FPS = 30; DUR = 31.2; NF = int(round(DUR * FPS))
CHECK = bool(os.environ.get('CHECK'))
sc.render.use_persistent_data = True
UP = Vector((0, 0, 1))
def E(curve, a, b, t): return bezier(curve, (t - a) / (b - a))
def kf(t, keys):
    """pontos-chave escalares com slow-in/slow-out (smoothstep) entre eles — nunca linear."""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1: return v0 + (v1 - v0) * sstep(t0, t1, t)
    return keys[-1][1]
def rot_about(v, axis, deg): return Matrix.Rotation(math.radians(deg), 3, Vector(axis).normalized()) @ Vector(v)
PERM = set()                                          # objetos que nunca aparecem
def perm_hide(o): PERM.add(o.name); hideo(o)

# =====================================================================================  MUNDO A
# superfície visível do montinho (a malha fica 3 mm abaixo de mound_h) — a mão encosta NELA
def surf0(x, y): return max(mound_h(x, y) - 0.003, ground_h(x, y) - 0.004)
MOLE.rotation_euler = (0, math.radians(-10), math.radians(214)); MOLE.location = (0.0, 0.02, MH + 0.004)
bpy.context.view_layer.update()
_MW = MOLE.matrix_world.to_3x3(); _f = (_MW @ Vector((1, 0, 0))).normalized(); _l = (_MW @ Vector((0, 1, 0))).normalized()
def wpts(ob, step=1):
    me = ob.data; n = len(me.vertices); co = np.empty(n * 3, np.float64); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[::step]
    M = np.array(ob.matrix_world); return co @ M[:3, :3].T + M[:3, 3]
def hand_obs(): return [h['skin'] for h in HANDS.values()] + [c for h in HANDS.values() for c in h['claws']]
def hand_gap():
    bpy.context.view_layer.update(); worst = 1.0
    for ob in hand_obs():
        P_ = wpts(ob, 3)
        for p in P_: worst = min(worst, p[2] - surf0(p[0], p[1]))
    return worst
for _ in range(4):
    g = hand_gap(); MOLE.location.z -= g - 0.0004                                # a mão (pele e garras) encosta no montinho a 0,4 mm
PF = MOLE.location.copy(); RISE = 0.035
print('MAO-TERRA folga final mm', round(hand_gap() * 1000, 2))
def mole_e(t): return E('freio', 0.15, 1.35, t)                                  # sai da terra: arranca e freia longo
def mole_at(e): MOLE.location = PF - _f * (RISE * (1.0 - e))

# ---- montinho fino (1,6 mm) com o buraco por onde a toupeira sai, paredes de terra no buraco e borda que estufa
_old = MOUNDO; _om = _old.data; bpy.data.objects.remove(_old); bpy.data.meshes.remove(_om)
GN = 440; G0 = -0.36; GC = 0.72 / GN
gx = np.linspace(G0, -G0, GN + 1)
Z0 = np.array([[surf0(x, y) for x in gx] for y in gx])                          # Z0[j, i] em (gx[i], gx[j])
def zbil(Z, px, py):
    fx = (np.asarray(px) - G0) / GC; fy = (np.asarray(py) - G0) / GC
    i = np.clip(np.floor(fx).astype(int), 0, GN - 1); j = np.clip(np.floor(fy).astype(int), 0, GN - 1); ux = fx - i; uy = fy - j
    return Z[j, i] * (1 - ux) * (1 - uy) + Z[j, i + 1] * ux * (1 - uy) + Z[j + 1, i] * (1 - ux) * uy + Z[j + 1, i + 1] * ux * uy
def cells(P_):
    i = np.rint((P_[:, 0] - G0) / GC).astype(int); j = np.rint((P_[:, 1] - G0) / GC).astype(int)
    ok = (i >= 0) & (i <= GN) & (j >= 0) & (j <= GN); return j[ok], i[ok]
def dilate(m, n):
    m = m.copy()
    for _ in range(n):
        k = m.copy(); k[1:] |= m[:-1]; k[:-1] |= m[1:]; k[:, 1:] |= m[:, :-1]; k[:, :-1] |= m[:, 1:]; m = k
    return m
def dist_cells(m, n):
    d = np.full(m.shape, n + 1, np.int32); cur = m.copy(); d[cur] = 0
    for s in range(1, n + 1):
        nx_ = dilate(cur, 1); d[nx_ & ~cur] = s; cur = nx_
    return d
HOLE = np.zeros((GN + 1, GN + 1), bool); NEARBODY = np.zeros_like(HOLE)
for e in list(np.linspace(0.0, 0.97, 16)) + [1.0]:
    mole_at(e); bpy.context.view_layer.update()
    obs = [(MOLE, 2)] + ([(o, 1) for o in hand_obs()] if e < 0.999 else [])
    for ob, st in obs:
        P_ = wpts(ob, st); z = zbil(Z0, P_[:, 0], P_[:, 1])
        j, i = cells(P_[P_[:, 2] < z + 0.0015]); HOLE[j, i] = True
        if ob is MOLE and e > 0.45:
            j, i = cells(P_[P_[:, 2] < z + 0.012]); NEARBODY[j, i] = True
HOLE = dilate(HOLE, 2)
mole_at(1.0); bpy.context.view_layer.update()
FOOT = np.zeros_like(HOLE)
for ob in hand_obs():
    P_ = wpts(ob); z = zbil(Z0, P_[:, 0], P_[:, 1]); j, i = cells(P_[P_[:, 2] < z + 0.006]); FOOT[j, i] = True
d_hole = dist_cells(HOLE, 16); d_foot = dist_cells(dilate(FOOT, 1), 10); d_body = dist_cells(NEARBODY, 8)
W_RIM = np.where((d_hole >= 1) & (d_hole <= 16), (1 - d_hole / 17.0) ** 1.5, 0.0)
W_RIM *= np.clip((d_foot - 3) / 6.0, 0, 1) ** 2 * np.clip((d_body - 2) / 5.0, 0, 1) ** 2
_nzf = np.array([[_nz.noise(Vector((x * 500, y * 500, 4.2))) for x in gx] for y in gx])
BULGE = W_RIM * (0.0060 + 0.0016 * _nzf)                                         # terra fofa estufando (até 6–8 mm)
def bulge_t(t): return sstep(0.05, 0.95, t) * (1.0 - 0.30 * sstep(1.0, 1.9, t))   # sobe com o empurrão e assenta quando esfarela
removed = HOLE[:-1, :-1] | HOLE[1:, :-1] | HOLE[:-1, 1:] | HOLE[1:, 1:]          # face (j, i) some se algum canto é buraco
def vid(j, i): return j * (GN + 1) + i
VERTS = [(gx[i], gx[j], Z0[j, i]) for j in range(GN + 1) for i in range(GN + 1)]
FACES = []; BOT = {}; SKIRT_TOP = []
def bot(v):
    if v not in BOT: BOT[v] = len(VERTS); x, y, z = VERTS[v]; VERTS.append((x, y, z - 0.12)); SKIRT_TOP.append(v)
    return BOT[v]
for j in range(GN):
    for i in range(GN):
        if removed[j, i]: continue
        FACES.append((vid(j, i), vid(j, i + 1), vid(j + 1, i + 1), vid(j + 1, i)))
        for dj, di, a, b in ((0, 1, vid(j, i + 1), vid(j + 1, i + 1)), (0, -1, vid(j + 1, i), vid(j, i)), (1, 0, vid(j + 1, i + 1), vid(j + 1, i)), (-1, 0, vid(j, i), vid(j, i + 1))):
            jj, ii = j + dj, i + di
            if 0 <= jj < GN and 0 <= ii < GN and removed[jj, ii]:
                FACES.append((a, bot(a), bot(b), b))                          # parede de terra para dentro do buraco
MOUNDO = mesh_obj('montinho', VERTS, FACES, 'terra_fresca')
SKIRT_TOP = np.array(SKIRT_TOP, np.int64); NTOP = (GN + 1) ** 2
_MV = np.array(VERTS, np.float64)
print('MONTINHO: faces', len(FACES), 'buraco', int(removed.sum()), 'células; parede', len(SKIRT_TOP))
ZCUR = [Z0.copy()]
def mound_pose(t):
    Zc = Z0 + BULGE * bulge_t(t); ZCUR[0] = Zc
    V_ = _MV.copy(); V_[:NTOP, 2] = Zc.ravel(); V_[NTOP:, 2] = Zc.ravel()[SKIRT_TOP] - 0.12
    MOUNDO.data.vertices.foreach_set('co', V_.astype(np.float32).ravel()); MOUNDO.data.update()

# ---- torrões: os que cairiam no buraco ou tocariam o bicho somem; os da borda sobem com a terra fofa
def clod_low(ob):
    me = ob.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    return co
BODY_TREES = []
for e in (0.0, 0.3, 0.6, 0.85, 1.0):
    mole_at(e); bpy.context.view_layer.update()
    BODY_TREES.append(BVHTree.FromPolygons([MOLE.matrix_world @ v.co for v in MOLE.data.vertices], [tuple(p.vertices) for p in MOLE.data.polygons]))
mole_at(1.0); bpy.context.view_layer.update()
HAND_TREES = []
for ob in hand_obs():
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); m_ = ev.to_mesh()
    HAND_TREES.append(BVHTree.FromPolygons([ob.matrix_world @ v.co for v in m_.vertices], [tuple(p.vertices) for p in m_.polygons])); ev.to_mesh_clear()
CLOD_V = {}; CLOD_STATIC = []
for cl in CLODS:
    p = cl.location; j, i = int(round((p.y - G0) / GC)), int(round((p.x - G0) / GC))
    if not (0 <= i <= GN and 0 <= j <= GN): CLOD_STATIC.append((cl, p.z, 0.0)); continue
    r = max(cl.dimensions) * 0.5
    bad = HOLE[max(0, j - 2):j + 3, max(0, i - 2):i + 3].any()
    if not bad and (p - PF).length < 0.15:
        for tr in BODY_TREES + HAND_TREES:
            loc, nrm, _i, d = tr.find_nearest(p, 0.05)
            if loc is not None and d < r + 0.0012: bad = True; break
    if bad: perm_hide(cl); continue
    co = clod_low(cl); R0 = np.array(cl.matrix_world.to_3x3()); low = co @ R0.T
    k = np.argmin(low[:, 2]); lp = np.array(cl.location) + low[k]
    zs = float(zbil(Z0, lp[0], lp[1])); gap = lp[2] - zs
    if gap > 0.0002: cl.location.z -= gap - 0.0002                               # assenta na malha fina
    CLOD_STATIC.append((cl, cl.location.z, float(zbil(BULGE, p.x, p.y))))
print('TORROES visiveis', len(CLOD_STATIC), 'escondidos', len(PERM))
# torrões que rolam da borda estufada (terra esfarelando) — acelera ladeira abaixo e freia na terra
TUMB = []
_cand = np.argwhere((W_RIM > 0.45) & ~dilate(FOOT, 8) & ~HOLE)
hc = np.argwhere(HOLE).mean(axis=0) if HOLE.any() else np.array([GN / 2, GN / 2])
RT2 = random.Random(77)
_cam_side = Vector((0.55, -1.0, 0.0)).normalized()
tries = 0
while len(TUMB) < 26 and tries < 4000 and len(_cand):
    tries += 1; j, i = _cand[RT2.randrange(len(_cand))]
    x, y = gx[i], gx[j]; dvec = Vector((i - hc[1], j - hc[0], 0.0)).normalized()
    dvec = rot_about(dvec, UP, RT2.uniform(-25, 25)); D = RT2.uniform(0.010, 0.030)
    ok = True
    for s in np.linspace(0, 1, 12):
        q = Vector((x, y, 0)) + dvec * (D * s); jj, ii = int(round((q.y - G0) / GC)), int(round((q.x - G0) / GC))
        if not (0 <= ii <= GN and 0 <= jj <= GN) or HOLE[jj, ii] or NEARBODY[jj, ii] or FOOT[max(0, jj - 5):jj + 6, max(0, ii - 5):ii + 6].any():
            ok = False; break
    if not ok: continue
    r = RT2.uniform(0.0022, 0.0045)
    ob = clod('rola%02d' % len(TUMB), (x, y, Z0[j, i] + r), r)
    co = clod_low(ob); R0 = ob.rotation_euler.to_matrix()
    TUMB.append(dict(ob=ob, p0=Vector((x, y, 0)), dv=dvec, D=D, r=r, tk=RT2.uniform(0.45, 1.85), dur=RT2.uniform(0.55, 0.95), co=co, R0=R0))
print('TORROES que rolam', len(TUMB))
def tumble_pose(t):
    Zc = ZCUR[0]
    for T in TUMB:
        u = min(1.0, max(0.0, (t - T['tk']) / T['dur']))
        d = T['D'] * bezier('pico_suave', u)                                          # acelera e freia (atrito na terra)
        hop = 0.0018 * math.sin(math.pi * u / 0.30) if 0.0 < u < 0.30 else 0.0       # pulinho ao se soltar da borda
        q = T['p0'] + T['dv'] * d
        ax = Vector((-T['dv'].y, T['dv'].x, 0.0)); R = Matrix.Rotation(d / T['r'], 3, ax) @ T['R0']
        P_ = T['co'] @ np.array(R).T; zs = zbil(Zc, q.x + P_[:, 0], q.y + P_[:, 1])
        z = float(np.max(zs - P_[:, 2])) + 0.0002 + hop                              # o vértice mais baixo em relação à terra encosta a 0,2 mm
        T['ob'].location = (q.x, q.y, z); T['ob'].rotation_euler = R.to_euler()
def clods_pose(t):
    b = bulge_t(t)
    for cl, z0, bz in CLOD_STATIC:
        if bz: cl.location.z = z0 + bz * b

# ---- mãos: remontadas quando os dedos dobram (cena 4); o osso âmbar não tem juntas e fica reto
HB = {s: HANDS[s]['root'].matrix_basis.copy() for s in HANDS}
CURL_NOW = [None]
def rebuild_hands(cv):
    key = tuple(round(c, 2) for c in cv)
    if CURL_NOW[0] == key: return
    for side in ('R', 'L'):
        h = HANDS[side]; objs = [h['skin'], h['falc']] + h['bones'] + h['claws']
        mes = [o.data for o in objs]
        for o in objs: bpy.data.objects.remove(o)
        for m_ in mes: bpy.data.meshes.remove(m_)
        bpy.data.objects.remove(h['root'])
        nh = build_hand('mao_' + side, curl=list(cv)); nh['root'].parent = MOLE; nh['root'].matrix_basis = HB[side]
        HANDS[side] = nh
    CURL_NOW[0] = key; bpy.context.view_layer.update()
def curl_at(t):
    out = []
    for d in range(5):
        a = -6.0 * kf(t, [(10.85, 0), (11.10, 1), (11.30, 0)])                       # antecipação: abre um pouco antes de fechar
        a += 36.0 * E('pico_suave', 11.15 + 0.10 * d, 12.45 + 0.10 * d, t) * (1 - E('pico_suave', 13.85 + 0.06 * d, 14.75 + 0.06 * d, t))
        out.append(a if abs(a) > 0.05 else 0.0)
    return out

# ---- pontos de referência (pose final, mão aberta)
bpy.context.view_layer.update()
HR = HANDS['L']['root'].matrix_world.copy()
P_PALM = HR @ Vector((-0.002, 0.011, 0.0))
P_AMB = Vector(np.mean(wpts(HANDS['L']['falc']), axis=0))
pn = (HR.to_3x3() @ Vector((0, 0, -1))).normalized()
NRM = (pn * 0.7 + _l * 0.3); NRM.z = max(NRM.z, 0.25); NRM.normalize()
VD = (pn * 0.55 + _l * 0.45); VD.z = 0.22; VD.normalize()
FDIR = (HR.to_3x3() @ Vector((0, 1, 0))).normalized()
HEAD = MOLE.matrix_world @ Vector((0.060, 0, 0.004))
MID = (HR @ Vector((0.0, 0.006, 0.0))).lerp(HEAD, 0.55) + Vector((0, 0, 0.004))
TSIDE = (P_AMB - P_PALM); TSIDE = (TSIDE - NRM * TSIDE.dot(NRM)).normalized()
# luzes do mundo A: as do quadro T1 (aprovado) + as do raio-X (T2, sobem com o raio-X) + luz própria dentro da mão
sd_ = VD.cross(UP).normalized()
LA = [light('AREA', 'key', tuple(MID + VD * 0.30 + sd_ * 0.18 + Vector((0, 0, 0.28))), 16, 0.4, (1.0, 0.97, 0.92), tuple(MID)),
      light('AREA', 'fill', tuple(MID + VD * 0.30 - sd_ * 0.25 + Vector((0, 0, 0.05))), 6, 0.5, (0.92, 0.95, 1.0), tuple(MID)),
      light('AREA', 'rim', tuple(MID - VD * 0.25 + Vector((0, 0, 0.18))), 10, 0.25, (0.95, 0.97, 1.0), tuple(MID))]
LX = [(light('AREA', 'key_x', tuple(P_PALM + NRM * 0.12 + Vector((-0.05, 0, 0.12))), 1.0, 0.12, (1.0, 0.97, 0.92), tuple(P_PALM)), 4.0),
      (light('AREA', 'rim_x', tuple(P_PALM - NRM * 0.06 + Vector((0.05, 0.03, 0.06))), 1.0, 0.08, (1.0, 0.92, 0.85), tuple(P_PALM)), 2.5)]
L_IN = light('POINT', 'luz_dentro', tuple(HR @ Vector((0, 0.005, 0.0012))), 0.06, 0, (1.0, 0.85, 0.7), (0, 0, 0)); L_IN.data.shadow_soft_size = 0.002
LA_E = [l.data.energy for l in LA]
def xr_at(t, end=False):
    if end: return 1.0 - sstep(29.95, 30.75, t)
    return sstep(1.75, 2.75, t)
def amber_at(t, end=False):
    if end: return 0.9 * (1.0 - sstep(29.95, 30.75, t))
    return kf(t, [(3.15, 0.0), (3.55, 1.4), (4.20, 0.9)])                         # "acende" no "dedo a mais"
def state_A(t, end=False):
    mole_at(mole_e(t)); mound_pose(t); clods_pose(t)
    rebuild_hands(curl_at(t) if not end else [0.0] * 5)
    tumble_pose(t)
    x = xr_at(t, end); set_xr(x); set_glow(bone=0.08 * x, amber=amber_at(t, end) * min(1.0, x * 1.5))
    for l, e in LX: l.data.energy = e * x
    kq = 1.0 if end else sstep(0.9, 1.9, t)                                    # luzes de estúdio da toupeira só acendem quando a câmera chega (no plano aberto do quintal não aparece círculo de luz)
    for l, e in zip(LA, LA_E): l.data.energy = e * kq
    L_IN.data.energy = 0.06 * x
    bpy.context.view_layer.update()
    loc, tg, lens = (CAM_E if end else CAM_A).at(t)
    look(loc, tg, lens, tg, min(14.0, max(5.0, 6.3 * (lens / 50.0) ** 0.85)))
A_NAMES = None

# =====================================================================================  MUNDO C (embrião)
exec(open(os.path.join(HERE, 'mundo_c.py')).read())
def state_Cw(t):
    state_C(t); set_glow(bone=0.0, amber=0.6)
    bpy.context.view_layer.update()
    loc, tg, lens = CAM_C.at(t); look(loc, tg, lens, tg, min(14.0, max(5.0, 6.3 * (lens / 50.0) ** 0.85)))

# =====================================================================================  MUNDO D (terra em corte)
exec(open(os.path.join(HERE, 'mundo_d.py')).read())
L_in_D = L_in; TGT_D = tgt.copy()                    # luz própria da mão no corte e alvo do quadro T3 (aprovado)
for o in bpy.data.objects:                                                        # mundo_d escondeu tudo: volta (cada mundo liga só o seu)
    if o.name not in PERM: o.hide_viewport = False
R0_D = R_.location.copy(); ROT0_D = R_.rotation_euler.to_matrix().copy()
# arrays da parede (vetorizado: só a borda de escavação anda)
def sst(a, b, x): u = np.clip((x - a) / (b - a), 0.0, 1.0); return u * u * (3 - 2 * u)
_wv = np.array([v.co[:] for v in WALL.data.vertices]); WX = _wv[:, 0] - DX.x; WZ = _wv[:, 2] - DX.z
_zu = np.unique(np.round(WZ, 7)); _nw = {z: 0.004 * _nz.noise(Vector((0.3, z * 40, 1.0))) for z in _zu}
WN = np.array([_nw[z] for z in np.round(WZ, 7)])
_xu = np.unique(np.round(WX, 7)); _z0 = {x: PZ0 + 0.005 * _nz.noise(Vector((x * 35, 0.7, 2.0))) for x in _xu}; _z1 = {x: PZ1 + 0.005 * _nz.noise(Vector((x * 30, 1.9, 3.0))) for x in _xu}
WZ0 = np.array([_z0[x] for x in np.round(WX, 7)]); WZ1 = np.array([_z1[x] for x in np.round(WX, 7)])
_win = sst(0.018, 0.026, WX) * (1.0 - sst(0.048, 0.056, WX))                   # o teto do bolsão sobe onde passa a garra de cima (não raspa o teto)
WZ1 = WZ1 + np.maximum(0.0, 0.0300 - WZ1) * _win
WR = np.array([0.0018 * _nz.noise(Vector((x * 90, z * 90, 2.0))) + 0.0007 * _nz.noise(Vector((x * 400, z * 400, 5.0))) for x, z in zip(WX, WZ)])
INZ = sst(WZ0 - 0.007, WZ0 + 0.004, WZ) * (1.0 - sst(WZ1 - 0.004, WZ1 + 0.007, WZ))
def adv_D(t):
    """avanço da mão (m, +X) e descida (m, -Z) na terra em corte."""
    a = -0.006 + 0.006 * E('freio', 22.00, 23.05, t)                             # entra e encosta na parede ("apoio")
    a += 0.0005 * E('pico_suave', 23.05, 23.35, t)                                # empurra: a terra afunda
    a += -0.0020 * E('pico', 24.55, 24.95, t)                                     # antecipação: recua antes da braçada
    a += 0.0110 * E('pico_suave', 24.95, 26.35, t)                                # braçada: as garras rasgam a terra
    a += -0.0065 * E('pico_suave', 26.35, 27.55, t)                               # puxa a terra para trás
    a += 0.0085 * E('freio', 27.55, 28.10, t)                                     # a terra abre ("caminho")
    a += 0.0020 * E('pico_suave', 28.30, 30.20, t)                                # segue para a próxima braçada (follow-through)
    dz = -0.0035 * E('pico_suave', 26.35, 27.55, t) * (1 - E('pico_suave', 27.55, 28.40, t))
    rot = 9.0 * E('pico_suave', 25.0, 26.3, t) * (1 - E('pico_suave', 26.4, 27.6, t))  # punho vira as garras para baixo na braçada
    return a, dz, rot
_TS = np.arange(21.3, 31.3, 1.0 / 120)
_AS = np.array([adv_D(x)[0] for x in _TS]); _RUN = np.maximum.accumulate(_AS)
def wall_retreat(t):
    k = min(len(_TS) - 1, max(0, int((t - _TS[0]) * 120)))
    return max(0.0, float(_RUN[k])) + 0.0042 * E('freio', 27.55, 28.10, t)      # a terra só recua (o que saiu não volta)
HD_TIPZ = None
def hand_D_pose(t):
    a, dz, rot = adv_D(t)
    R_.location = R0_D + Vector((a, 0.0, dz))
    R_.rotation_euler = (Matrix.Rotation(math.radians(-rot), 3, Vector((0, 1, 0))) @ ROT0_D).to_euler()
GROOVES = []                                          # riscos das garras: (z, profundidade) gravados na braçada
def wall_pose(t):
    xw = XW + WN + wall_retreat(t)
    for zc, dep in GROOVES: xw = xw + dep * sstep(25.0, 26.2, t) * np.exp(-((WZ - zc) / 0.0016) ** 2)
    inx = 1.0 - sst(xw - 0.0025, xw + 0.0010, WX)
    d = PD * inx * INZ + WR * (0.6 + 0.4 * inx * INZ)
    V_ = _wv.copy(); V_[:, 1] = DX.y + d
    WALL.data.vertices.foreach_set('co', V_.astype(np.float32).ravel()); WALL.data.update()
hand_D_pose(25.9); bpy.context.view_layer.update()
for c in HD['claws']:
    tip = max((c.matrix_world @ v.co for v in c.data.vertices), key=lambda q: q.x); GROOVES.append((tip.z - DX.z, 0.0030))
wall_pose(31.0); bpy.context.view_layer.update()                                 # chão das migalhas: a terra já escavada (o bolsão cresce, nunca encolhe)
_dgw = bpy.context.evaluated_depsgraph_get(); _mw = WALL.evaluated_get(_dgw).to_mesh()
WTF = BVHTree.FromPolygons([WALL.matrix_world @ v.co for v in _mw.vertices], [tuple(p.vertices) for p in _mw.polygons]); WALL.evaluated_get(_dgw).to_mesh_clear()
hand_D_pose(21.35); bpy.context.view_layer.update()
HAND_Y = (R_.matrix_world @ Vector((0, 0.006, 0))).y
# migalhas que caem com a gravidade (trajetória simulada a 600 Hz contra a terra inicial: chão do bolsão)
G = 9.81
FALL = []; RF = random.Random(91)
def spawn(n, t0, t1, zsel, big=1.0):
    for _ in range(n):
        ts = RF.uniform(t0, t1); hand_D_pose(ts); bpy.context.view_layer.update()
        tips = [max((c.matrix_world @ v.co for v in c.data.vertices), key=lambda q: q.x) for c in HD['claws']]
        if zsel == 'garras': zc = RF.choice(tips).z + RF.uniform(-0.0015, 0.0015)
        else: zc = DX.z + RF.uniform(PZ0 + 0.004, PZ1 - 0.004)
        zc = min(DX.z + PZ1 - 0.0090, max(DX.z + PZ0 + 0.0075, zc))                # sempre dentro do bolsão aberto, abaixo do teto
        xw_here = XW + 0.004 * _nz.noise(Vector((0.3, (zc - DX.z) * 40, 1.0))) + wall_retreat(ts)
        r = RF.uniform(0.0005, 0.0017) * big
        y = HAND_Y + RF.choice((-1, 1)) * RF.uniform(0.0055, 0.0100); y = min(DX.y + PD - 0.003, max(DX.y + 0.003, y))
        p = Vector((DX.x + xw_here - 0.0030 - r, y, zc)); v = Vector((-RF.uniform(0.015, 0.06), RF.uniform(-0.008, 0.008), RF.uniform(0.0, 0.03)))
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
        for vv in bm.verts: vv.co = vv.co * (0.75 + 0.5 * RF.random()); vv.co.z *= 0.8
        me = bpy.data.meshes.new('cai'); bm.to_mesh(me); bm.free()
        spin = Vector((RF.uniform(-1, 1), RF.uniform(-1, 1), RF.uniform(-1, 1))).normalized(); wsp = RF.uniform(8, 20)
        VC = np.array([v.co[:] for v in me.vertices]); rmax = float(np.linalg.norm(VC, axis=1).max())
        traj = []; tt = ts; bounces = 0; rest = False
        for _k in range(2400):
            traj.append((tt, p.copy()))
            if rest: break
            v.z -= G / 600.0; pn_ = p + v / 600.0
            hit = WTF.ray_cast(Vector((pn_.x, pn_.y, p.z + 0.0002)), Vector((0, 0, -1)))   # chão logo abaixo da migalha (nunca o teto)
            floor = hit[0].z if hit[0] is not None else DX.z - 0.2
            if pn_.z - rmax <= floor:
                pn_.z = floor + rmax; bounces += 1
                if bounces >= 2 or abs(v.z) < 0.05: rest = True
                v = Vector((v.x * 0.45, v.y * 0.45, -v.z * 0.28))
            p = pn_; tt += 1.0 / 600
        if rest:                                                                   # pousada: encosta pelo vértice mais baixo na rotação final
            tf = traj[-1][0] - ts; Rr = np.array(Matrix.Rotation(wsp * tf, 3, spin)); lowz = float((VC @ Rr.T)[:, 2].min())
            q = traj[-1][1].copy(); hit = WTF.ray_cast(Vector((q.x, q.y, q.z + 0.0002)), Vector((0, 0, -1)))
            if hit[0] is not None: q.z = hit[0].z - lowz + 0.0001; traj[-1] = (traj[-1][0], q)
        me.materials.append(matget('solo_corte')); me.shade_smooth()
        ob = bpy.data.objects.new('cai%03d' % len(FALL), me); COL.objects.link(ob)
        FALL.append(dict(ob=ob, ts=ts, traj=traj, spin=spin, w=wsp))
spawn(10, 23.05, 23.40, 'garras', 0.7)            # a terra trinca quando a mão escora
spawn(40, 25.10, 26.40, 'garras')                 # braçada: as garras rasgam
spawn(28, 26.40, 27.50, 'garras', 0.9)            # puxa a terra para trás
spawn(55, 27.55, 28.25, 'parede', 1.2)            # a terra abre caminho
hand_D_pose(21.35)
print('MIGALHAS caindo', len(FALL))
def falls_pose(t):
    for F_ in FALL:
        ob = F_['ob']
        if t < F_['ts']: ob.hide_render = True; ob.location = DX + Vector((0, -1, 0)); continue
        ob.hide_render = False; tr = F_['traj']; k = min(len(tr) - 1, int((t - F_['ts']) * 600))
        ob.location = tr[k][1]; tf = tr[k][0] - F_['ts']
        ob.rotation_euler = Matrix.Rotation(F_['w'] * tf, 3, F_['spin']).to_euler()
def state_Dw(t):
    set_xr(1.0); set_glow(bone=0.08, amber=0.9)
    hand_D_pose(t); wall_pose(t); falls_pose(t)
    bpy.context.view_layer.update()
    L_in_D.location = R_.matrix_world @ Vector((0, 0.005, 0.0012))
    loc, tg, lens = CAM_D.at(t); look(loc, tg, lens, tg, min(14.0, max(5.0, 6.3 * (lens / 50.0) ** 0.85)))

# =====================================================================================  troca de mundo
def world_of(o):
    p = o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8.0) if o.type in ('MESH', 'CURVES') else o.matrix_world.translation
    if p.y < -40: return 'C'
    if p.x > 40: return 'D'
    return 'A'
for o in bpy.data.objects:
    if o.type == 'CAMERA': continue
WORLD_SET = {'A': (1.1, 0.0, True), 'C': (0.15, 0.0, False), 'D': (0.25, -0.4, False)}
def set_world(w):
    ww = 'A' if w == 'E' else w
    for o in bpy.data.objects:
        if o.type == 'CAMERA': continue
        if o.name in PERM: o.hide_render = True; continue
        mine = world_of(o) == ww
        if not mine: o.hide_render = True
        elif o.name.startswith(('cart_', 'carpo_c', 'cai')): pass                # quem aparece no tempo é decidido pelo state
        else: o.hide_render = False
    s, ex, sun = WORLD_SET[ww]
    WORLD_BG.inputs['Strength'].default_value = s; sc.view_settings.exposure = ex; SUN.hide_render = not sun

# =====================================================================================  câmera numérica (planos)
def fr(tgt, dirv, H, lens, up=0.0):
    """enquadramento: alvo, direção da câmera (do alvo para a câmera), altura do quadro H (m) e lente (mm)."""
    d = H * lens / 24.0; return (Vector(tgt) + Vector(dirv).normalized() * d + Vector((0, 0, up)), Vector(tgt), float(lens))
exec(open(os.path.join(HERE, 'quintal.py')).read())        # casa americana e quintal (abertura, pedido do Bruno)
exec(open(os.path.join(HERE, 'camplan.py')).read())

def state(t, w):
    set_world(w)
    if w == 'A': state_A(t)
    elif w == 'E': state_A(t, end=True)
    elif w == 'C': state_Cw(t)
    else: state_Dw(t)

SEGS = [('A', 0.0, 15.30), ('C', 14.70, 21.95), ('D', 21.35, 29.95), ('E', 29.35, 99.0)]
def worlds_at(t):
    on = [s for s in SEGS if s[1] <= t < s[2]]
    if len(on) == 1: return [(on[0][0], 1.0)]
    out_, in_ = on[0], on[1]
    return [(out_[0], 1.0), (in_[0], sstep(in_[1], out_[2], t))]

# =====================================================================================  contato
def _bones_inside(skin, bones):
    dg = bpy.context.evaluated_depsgraph_get(); e = skin.evaluated_get(dg); m = e.to_mesh(); M = skin.matrix_world
    tree = BVHTree.FromPolygons([M @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear()
    out = 0; tot = 0; worst = 0.0
    for b in bones:
        if b.hide_render: continue
        Mb = b.matrix_world
        for v in list(b.data.vertices)[::4]:
            p = Mb @ v.co; tot += 1
            if not _inside_ray(tree, p): out += 1; worst = max(worst, tree.find_nearest(p)[3])
    return out, tot, worst
def mound_depth(ob):
    """Quanto o objeto entra no montinho: a malha é um campo de altura (440x440) com o buraco aberto; ponto sobre célula com face e abaixo da terra = dentro."""
    dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg); m = e.to_mesh()
    n = len(m.vertices); co = np.empty(n * 3); m.vertices.foreach_get('co', co); e.to_mesh_clear()
    M = np.array(ob.matrix_world); P_ = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    i = np.floor((P_[:, 0] - G0) / GC).astype(int); j = np.floor((P_[:, 1] - G0) / GC).astype(int)
    ok = (i >= 0) & (i < GN) & (j >= 0) & (j < GN); P_, i, j = P_[ok], i[ok], j[ok]
    keep = ~removed[j, i]; P_ = P_[keep]
    if not len(P_): return 0.0
    return max(0.0, float(np.max(zbil(ZCUR[0], P_[:, 0], P_[:, 1]) - P_[:, 2])))
EXTRA = []                                            # linhas extras do relatório (ossos dentro, torrões, migalhas)
def check_frame(f, w):
    t = f / FPS; CK = ContactCheck(fps=FPS, tol_mm=0.3, unit_mm=1000.0)
    if w in ('A', 'E'):
        HF = []
        for s, h in HANDS.items():
            HF.append(('mão %s pele x montinho' % s, h['skin']))
            HF += [('%s x montinho' % c.name, c) for c in h['claws']]
        cl = HANDS['L']['claws']
        for k in range(4): CK.pair('%s x %s' % (cl[k].name, cl[k + 1].name), cl[k], [cl[k + 1]], mode='ray')
        CK.pair('corpo x montinho', MOLE, [MOUNDO], mode='ray', sample=5)
        CK.camera(CAM, [MOUNDO, MOLE, GROUND] + [h['skin'] for h in HANDS.values()])
        CK.frame(f)
        for nm, ob in HF:
            dep = mound_depth(ob); CK.rows.append(('par', f, t, nm, round(dep * 1000, 2), 'montinho', ''))
            if dep * 1000 > 0.3: CK.fails.append((f, t, nm, '%.2f mm dentro de montinho (campo de altura)' % (dep * 1000)))
        o_, t_, w_ = _bones_inside(HANDS['L']['skin'], HANDS['L']['bones'] + [HANDS['L']['falc']])
        EXTRA.append((f, t, 'ossos fora da pele (mão L)', o_, round(w_ * 1000, 2)))
        flo = 0; sink = 0.0
        for T in TUMB:
            ob = T['ob']; R = np.array(ob.matrix_world.to_3x3()); P_ = T['co'] @ R.T + np.array(ob.location)
            gaps = P_[:, 2] - zbil(ZCUR[0], P_[:, 0], P_[:, 1])               # folga de cada vértice até a terra logo abaixo
            u = (t - T['tk']) / T['dur']
            if gaps.min() > 0.0004 and not (0.0 < u < 0.30): flo += 1        # fora do pulinho intencional ao se soltar
            sink = max(sink, -gaps.min())
        EXTRA.append((f, t, 'torrões rolando no ar (>0,4 mm)', flo, round(sink * 1000, 2)))
    elif w == 'C':
        o_, t_, w_ = _bones_inside(EMB[0], [o for o, _a, _b in CART] + [o for o, _a, _b in CARP_C] + ([FALC_C[0]] if FALC_C[0] else []))
        EXTRA.append((f, t, 'cartilagem/ossinho fora da placa', o_, round(w_ * 1000, 2)))
        CK.camera(CAM, [EMB[0]]); CK.frame(f)
    else:
        CK.pair('mão pele x terra', HD['skin'], [WALL], mode='normal')
        for c in HD['claws']: CK.pair('%s x terra' % c.name, c, [WALL], mode='normal')
        for F_ in FALL:
            if not F_['ob'].hide_render: CK.pair('%s x terra' % F_['ob'].name, F_['ob'], [WALL], mode='normal')
            if not F_['ob'].hide_render: CK.pair('%s x mão' % F_['ob'].name, F_['ob'], [HD['skin']], mode='ray')
        CK.camera(CAM, [WALL, HD['skin']]); CK.frame(f)
        o_, t_, w_ = _bones_inside(HD['skin'], HD['bones'] + [HD['falc']])
        EXTRA.append((f, t, 'ossos fora da pele (mão D)', o_, round(w_ * 1000, 2)))
    return CK

def run(f0, f1, step, out):
    os.makedirs(out, exist_ok=True); fails = []; rows = []
    for f in range(f0, min(f1, NF), step):
        t = f / FPS
        for j, (w, wt) in enumerate(worlds_at(t)):
            fp = os.path.join(out, 'f_%04d%s.png' % (f, '_b' if j else ''))
            if not CHECK and os.path.exists(fp) and not os.environ.get('FORCE'): continue
            state(t, w)
            if CHECK:
                CK = check_frame(f, w); fails += CK.fails; rows += CK.rows; continue
            sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
            if j: json.dump({'w': wt}, open(os.path.join(out, 'm_%04d.json' % f), 'w'))
            print('FRAME', w, f, flush=True)
    if CHECK:
        L = ['# Teste de contato — toupeira, quadros %d–%d (a cada %d)' % (f0, f1, step), '', 'Tolerância 0,3 mm. Ferramenta: tools/check_contact.py (+ ossos dentro da pele por paridade de raios, torrões e migalhas).', '']
        bad_extra = [e for e in EXTRA if e[3] > 0]
        L += ['**Resultado: %s**' % ('PASSOU' if not fails and not bad_extra else 'FALHOU em %d medições' % (len(fails) + len(bad_extra))), '']
        L += ['- %6.2f s (quadro %d): %s — %s' % (t, f, nm, msg) for f, t, nm, msg in fails[:150]]
        L += ['- %6.2f s (quadro %d): %s — %d (pior %.2f mm)' % (t, f, nm, n, wv) for f, t, nm, n, wv in bad_extra[:150]]
        worst = {}
        for r in rows:
            kk = (r[0], r[3].split(' x ')[0][:3] + ' x ' + r[3].split(' x ')[-1] if r[0] == 'par' else r[3]); v = r[4] if r[0] != 'cam' else -r[4]
            if kk not in worst or v > worst[kk][0]: worst[kk] = (v, r)
        L += ['', '## Pior valor por item', '', '| tipo | item | pior (mm) | quando |', '|---|---|---|---|']
        for (tp, nm), (v, r) in sorted(worst.items()):
            L.append('| %s | %s | %s %s | %.2f s |' % (tp, r[3], abs(r[4]), r[5] or '', r[2]))
        ex = {}
        for f, t, nm, n, wv in EXTRA:
            if nm not in ex or n > ex[nm][0]: ex[nm] = (n, wv, t)
        L += [''] + ['- %s: pior %d (%.2f mm) aos %.2f s' % (nm, n, wv, t) for nm, (n, wv, t) in ex.items()]
        open(os.path.join(out, 'contato_%d_%d.md' % (f0, f1)), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[:40]))
if os.environ.get('TT'):
    out = args[0] if args else os.path.join(HERE, 'out')
    for x in os.environ['TT'].split(','):
        f = int(round(float(x) * FPS)); run(f, f + 1, 1, out)
elif len(args) >= 3:
    run(int(args[1]), int(args[2]), int(args[3]) if len(args) > 3 else 1, args[0])
