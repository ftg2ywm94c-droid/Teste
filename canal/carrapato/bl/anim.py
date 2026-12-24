# Animação do carrapato: state(t, mundo) posiciona tudo no tempo t (s) e grava os rótulos projetados.
# Um mundo só com dois lugares: A = o antebraço no pasto (com o relógio de pulso), B = o corte da pele (em BX).
# A câmera viaja entre eles mergulhando na pele (fusões de 0,4 a 0,5 s, nunca corte duro).
# 'A7' é o mesmo antebraço na cena 7 em diante (o carrapato de novo pequeno, antes de inchar).
import bpy, os, sys, json, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
__file__ = os.path.join(HERE, 'cena.py'); exec(open(__file__).read())
from mathutils import Vector, Quaternion, Matrix
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FPS = 30; DUR = 50.4
LABELS = []
def V(*a): return Vector(a)
def proj(p):
    from bpy_extras.object_utils import world_to_camera_view
    c = world_to_camera_view(sc, CAM, Vector(p)); return c.x, 1 - c.y
def look(cam_loc, tgt, lens, focus=None, fstop=4.0):
    CAM.location = cam_loc; CAM.rotation_euler = (Vector(tgt) - Vector(cam_loc)).to_track_quat('-Z', 'Y').to_euler()
    CAM.data.lens = lens; CAM.data.dof.focus_distance = ((Vector(focus) if focus else Vector(tgt)) - Vector(cam_loc)).length; CAM.data.dof.aperture_fstop = fstop
def aim(l, loc, tgt):
    l.location = Vector(loc); l.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def label(txt, p, a):
    if a <= 0.01: return
    bpy.context.view_layer.update(); u, v = proj(p); LABELS.append([txt, u, v, a])
def herm(keys, t):
    """Curva de câmera: Hermite cúbica pelos pontos-chave (t, valor); tangente zero no primeiro e no último (sai e chega devagar)."""
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    for i in range(len(keys) - 1):
        if keys[i][0] <= t <= keys[i + 1][0]: break
    (t0, p0), (t1, p1) = keys[i], keys[i + 1]; h = t1 - t0; u = (t - t0) / h
    def tan(j):
        if j == 0 or j == len(keys) - 1: return p0 * 0.0
        return (keys[j + 1][1] - keys[j - 1][1]) / (keys[j + 1][0] - keys[j - 1][0])
    m0, m1 = tan(i) * h, tan(i + 1) * h
    h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
    return p0 * h00 + m0 * h10 + p1 * h01 + m1 * h11
def cam_path(keys, t, fstop, focus=None):
    loc = herm([(k[0], k[1]) for k in keys], t); tgt = herm([(k[0], k[2]) for k in keys], t)
    lens = herm([(k[0], Vector((k[3], 0, 0))) for k in keys], t).x
    look(loc, tgt, lens, focus if focus is not None else tgt, fstop)
def hide(o, h):
    o.hide_render = h
    for ch in o.children: hide(ch, h)
def win(t, a, b, c, d): return sstep(a, b, t) * (1 - sstep(c, d, t))
def simple_mat(name, col, rough=0.4, sss=0.0, emit=0.0, ecol=None, coat=0.0, metal=0.0, trans=0.0):
    m, nt, out = node_mat(name)
    b_ = P(nt, **{'Base Color': (*L3(col), 1), 'Roughness': rough, 'Subsurface Weight': sss, 'Subsurface Radius': (1, 0.5, 0.3), 'Subsurface Scale': 0.02,
                  'Coat Weight': coat, 'Metallic': metal, 'Transmission Weight': trans, 'Emission Color': (*L3(ecol or col), 1), 'Emission Strength': emit})
    nt.links.new(b_.outputs[0], out.inputs[0]); return m
def uvsphere(seg=(16, 8)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=1)
    SV = [v.co.copy() for v in bm.verts]; SF = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); return SV, SF
def blob(name, mat, r=(1, 1, 1), seg=(16, 8)):
    SV, SF = uvsphere(seg); return mesh_obj(name, [Vector((c.x * r[0], c.y * r[1], c.z * r[2])) for c in SV], SF, mat)
def cloud(name, pts, mat, seg=(10, 6)):
    SV, SF = uvsphere(seg); Vv = []; Ff = []
    for p, r in pts:
        o = len(Vv); Vv += [p + Vector((c.x * r[0], c.y * r[1], c.z * r[2])) for c in SV]; Ff += [[o + k for k in f] for f in SF]
    return mesh_obj(name, Vv, Ff, mat)
def box(name, mat, sx, sy, sz, cx=0.0, cy=0.0, cz=0.0):
    Vb = [(cx + sx * a, cy + sy * b_, cz + sz * c) for a in (-0.5, 0.5) for b_ in (-0.5, 0.5) for c in (-0.5, 0.5)]
    Fb = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return mesh_obj(name, Vb, Fb, mat, smooth=False)

# ================= MATERIAIS NOVOS =================
simple_mat('tgut', (0.42, 0.03, 0.04), 0.3, 0.5, 0.15, (0.6, 0.05, 0.05), 0.4)            # intestino cheio de sangue
simple_mat('tgland', (0.93, 0.84, 0.74), 0.4, 0.7, 0.2, (1.0, 0.9, 0.75))                  # glândulas de saliva
simple_mat('bact', (0.85, 0.08, 0.6), 0.35, 0.2, 1.2, (0.95, 0.15, 0.7))                   # bactéria (código visual magenta)
m, nt, out = node_mat('saliva')                                                            # saliva: azul-claro translúcido (código visual)
sb = P(nt, **{'Base Color': (*L3((0.62, 0.84, 1.0)), 1), 'Roughness': 0.08, 'Transmission Weight': 0.75, 'IOR': 1.34, 'Emission Color': (*L3((0.55, 0.8, 1.0)), 1), 'Emission Strength': 0.5})
nt.links.new(sb.outputs[0], out.inputs[0])
simple_mat('npulse', (1.0, 0.8, 0.45), 0.3, 0.0, 6.0, (1.0, 0.72, 0.3))                   # pulso de luz no nervo
simple_mat('bead', (0.55, 0.03, 0.04), 0.15, 0.4, 0.2, (0.6, 0.05, 0.05), 0.8)             # sangue subindo pela boca
simple_mat('strap', (0.27, 0.15, 0.08), 0.55, 0.1, 0.0, None, 0.1)                         # pulseira de couro
simple_mat('wface', (0.93, 0.91, 0.85), 0.35)                                              # mostrador creme, sem texto
simple_mat('whand', (0.06, 0.06, 0.07), 0.3, 0.0, 0.0, None, 0.0, 0.6)
simple_mat('wsec', (0.75, 0.08, 0.06), 0.35)
simple_mat('dot', (0.5, 0.03, 0.03), 0.25, 0.4, 0.0, None, 0.6)                             # pontinho vermelho
simple_mat('jar', (0.93, 0.93, 0.9), 0.35, 0.35, 0.0, None, 0.2)                          # potinho de plástico branco
TICKN = bpy.data.materials['tick'].node_tree.nodes
# raio-X do carrapato: casca transparente com brilho leve (sem refração), para os órgãos lerem nítidos
_tnt = bpy.data.materials['tick'].node_tree
for n in list(TICKN):
    if n.type == 'BSDF_GLASS':
        _mx = [l.to_node for l in n.outputs[0].links][0]; _sock = n.outputs[0].links[0].to_socket
        _tr = TICKN.new('ShaderNodeBsdfTransparent'); _tr.inputs['Color'].default_value = (0.96, 0.92, 0.88, 1)
        _gy = TICKN.new('ShaderNodeBsdfGlossy'); _gy.inputs['Roughness'].default_value = 0.3
        _m2 = TICKN.new('ShaderNodeMixShader'); _m2.inputs[0].default_value = 0.06
        _tnt.links.new(_tr.outputs[0], _m2.inputs[1]); _tnt.links.new(_gy.outputs[0], _m2.inputs[2]); _tnt.links.new(_m2.outputs[0], _sock)
        TICKN.remove(n)
NERVEN = bpy.data.materials['nerve'].node_tree.nodes

# ================= O RELÓGIO DE PULSO (mundo A) =================
W_X, W_A = 2.65, -0.15                         # centro do relógio no braço (perto do punho) e ângulo em volta do braço (virado para a câmera)
W_N = V(0, math.sin(W_A), math.cos(W_A)); W_S = V(W_X, RARM * math.sin(W_A), RARM * math.cos(W_A) - RARM)
# pulseira: faixa curva em volta do braço
Vs = []; Fs = []; na = 60; xs_ = [W_X - 0.95, W_X + 0.95]
for ia in range(na + 1):
    a = -1.25 + 2.5 * ia / na
    for x in xs_:
        for rr in (RARM + 0.012, RARM + 0.075):
            Vs.append((x, rr * math.sin(a), rr * math.cos(a) - RARM))
for ia in range(na):
    o = ia * 4; p_ = o + 4
    Fs += [(o + 1, o + 3, p_ + 3, p_ + 1), (o + 0, p_ + 0, p_ + 2, o + 2), (o + 0, o + 1, p_ + 1, p_ + 0), (o + 2, p_ + 2, p_ + 3, o + 3)]
STRAP = mesh_obj('strap', Vs, Fs, 'strap')
WATCH = bpy.data.objects.new('watch', None); COL.objects.link(WATCH)
WATCH.matrix_world = Matrix.Translation(W_S + W_N * 0.07) @ Vector((0, 0, 1)).rotation_difference(W_N).to_matrix().to_4x4()
def cyl(name, mat, r, z0, z1, n=64, r1=None):
    r1 = r if r1 is None else r1; Vc = []; Fc = []
    for k in range(n):
        th = 2 * math.pi * k / n; Vc += [(r * math.cos(th), r * math.sin(th), z0), (r1 * math.cos(th), r1 * math.sin(th), z1)]
    for k in range(n):
        a0, a1 = 2 * k, 2 * ((k + 1) % n); Fc.append((a0, a1, a1 + 1, a0 + 1))
    c0 = len(Vc); Vc.append((0, 0, z0)); c1 = len(Vc); Vc.append((0, 0, z1))
    for k in range(n):
        a0, a1 = 2 * k, 2 * ((k + 1) % n); Fc += [(a1, a0, c0), (a0 + 1, a1 + 1, c1)]
    ob = mesh_obj(name, Vc, Fc, mat, smooth=False); ob.parent = WATCH; return ob
cyl('wcase', 'steel', 1.75, 0.0, 0.42, r1=1.68)
cyl('wbezel', 'steel', 1.68, 0.42, 0.5, r1=1.5)
cyl('wface', 'wface', 1.5, 0.3, 0.44)
for k in range(12):                          # índices: barrinhas, sem números
    th = 2 * math.pi * k / 12; ln = 0.26 if k % 3 == 0 else 0.15
    b_ = box('widx%d' % k, 'whand', ln, 0.07 if k % 3 == 0 else 0.045, 0.02, 1.28, 0, 0.45); b_.parent = WATCH; b_.rotation_euler = (0, 0, th)
cr = cyl('wcrown', 'steel', 0.14, 0.0, 0.3); cr.rotation_euler = (0, math.pi / 2, 0); cr.location = (1.72, 0, 0.22)
def hand(name, mat, L, w, z, tail=0.0):
    Vh = [(-tail, -w * 0.7, z), (-tail, w * 0.7, z), (L * 0.85, w * 0.5, z), (L, 0, z), (L * 0.85, -w * 0.5, z),
          (-tail, -w * 0.7, z + 0.02), (-tail, w * 0.7, z + 0.02), (L * 0.85, w * 0.5, z + 0.02), (L, 0, z + 0.02), (L * 0.85, -w * 0.5, z + 0.02)]
    Fh = [(0, 4, 3, 2, 1), (5, 6, 7, 8, 9), (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (4, 0, 5, 9)]
    ob = mesh_obj(name, Vh, Fh, mat, smooth=False); ob.parent = WATCH; return ob
H_HOUR = hand('whour', 'whand', 0.82, 0.13, 0.46, 0.12)
H_MIN = hand('wmin', 'whand', 1.3, 0.085, 0.49, 0.15)
H_SEC = hand('wsec', 'wsec', 1.38, 0.028, 0.52, 0.3)
cyl('wcap', 'steel', 0.07, 0.44, 0.56)
def clock_hours(t):
    h = 8.2 + 4.0 * sstep(23.4, 24.7, t) + 12.0 * sstep(31.3, 35.6, t)
    return h
def set_watch(t):
    h = clock_hours(t)
    H_HOUR.rotation_euler = (0, 0, math.pi / 2 - 2 * math.pi * (h % 12) / 12)
    H_MIN.rotation_euler = (0, 0, math.pi / 2 - 2 * math.pi * (h % 1))
    H_SEC.rotation_euler = (0, 0, math.pi / 2 - 2 * math.pi * (math.floor(t) % 60) / 60)

# ================= PINÇA E POTINHO (mundo A) =================
TW = bpy.data.objects.new('pinca', None); COL.objects.link(TW)
TW_ARMS = []
for sd in (-1, 1):
    a_ = tweezer_arm('pinca%d' % sd, sd); a_.parent = TW; a_.modifiers.new('bev', 'BEVEL').width = 0.015; TW_ARMS.append((a_, sd))
TW_S = 0.55                                    # tamanho: a pinça inteira tem ~4,7 cm
def set_tweezers(tip, d, lat, gap):
    """tip: ponto entre as pontas; d: direção do cabo para a ponta; lat: eixo de abertura; gap: abertura total nas pontas."""
    x = d.normalized(); y = (lat - x * lat.dot(x)).normalized(); z = x.cross(y)
    R = Matrix((x, y, z)).transposed().to_4x4()
    TW.matrix_world = Matrix.Translation(tip) @ R @ Matrix.Diagonal((TW_S, TW_S, TW_S, 1))
    ang = (gap / TW_S / 2 - 0.03) / 8.5        # gira cada braço em volta da dobradiça para abrir/fechar as pontas
    for a_, sd in TW_ARMS:
        Hn = V(-8.5, sd * (0.03 + 0.6 * 0.92 ** 1.4), 0); Rz = Matrix.Rotation(sd * ang, 4, 'Z')
        a_.matrix_basis = Matrix.Translation(Hn) @ Rz @ Matrix.Translation(-Hn)
JAR_P = V(0.2, 1.4, arm_z(0.2, 1.4) - 0.02)   # do lado oposto ao relógio, para o relógio não tampar o pote
def jar_mesh(r=0.42, h=0.42, n=48):
    Vj = [(0, 0, 0)]; Fj = []
    for k in range(n):
        th = 2 * math.pi * k / n; Vj += [(r * math.cos(th), r * math.sin(th), 0), (r * math.cos(th), r * math.sin(th), h)]
    for k in range(n):
        a0, a1 = 1 + 2 * k, 1 + 2 * ((k + 1) % n); Fj += [(a0, a1, a1 + 1, a0 + 1), (a1, a0, 0)]
    ob = mesh_obj('jar', Vj, Fj, 'jar', smooth=True); sm = ob.modifiers.new('sol', 'SOLIDIFY'); sm.thickness = 0.03; sm.offset = -1
    return ob
JAR = jar_mesh(); JAR.location = JAR_P                # potinho de vidro aberto em cima, apoiado no braço atrás do carrapato

# ================= CARRAPATO A: inchaço (shape key) e pontinho vermelho =================
tk = TICK_A
tmp = tick_body('tmp_eng', 1.0)
tk.body.shape_key_add(name='basis'); KENG = tk.body.shape_key_add(name='eng')
k_ = 1.3; shift = 0.5 - 0.75 * k_
for i, vv in enumerate(tmp.data.vertices):
    c = vv.co; x1 = c.x * k_ + shift; y1 = c.y * k_; z1 = c.z * k_
    if z1 < 0: z1 *= 0.15 + 0.85 * min(1.0, max(0.0, (0.5 - x1) / 1.4))      # barriga achatada na frente, funda atrás
    z1 += max(0.0, 0.3 - x1) * 0.3                                             # a traseira levanta
    KENG.data[i].co = (x1, y1, z1)
kill(tmp)
TA_LOC0 = TICK_A.root.location.copy(); TA_ROT0 = TICK_A.root.rotation_euler.copy()
bpy.context.view_layer.update()
MB_L = V(0.6, 0.0, -0.02)                                     # base do capítulo (local)
BITE = TICK_A.root.matrix_world @ MB_L; BITE.z = arm_z(BITE.x, BITE.y)
DOT = blob('dot', 'dot', (0.022, 0.018, 0.006)); DOT.location = BITE + V(0, 0, 0.001); DOT.hide_render = True
# a pele estica no puxão: shape key 'tent' no braço
ARM.shape_key_add(name='basis'); KTENT = ARM.shape_key_add(name='tent')
for i, vv in enumerate(ARM.data.vertices):
    d2 = (vv.co.x - BITE.x) ** 2 + (vv.co.y - BITE.y) ** 2
    KTENT.data[i].co = vv.co + V(0, 0, 0.09 * math.exp(-d2 / 0.018))

# ================= CARRAPATO B: órgãos por dentro (raio-X), bactérias, saliva, pulsos, sangue =================
rs = random.Random(5); RB = TICK_B.root
gut = [(V(0.0, 0.0, 0.02), (0.17, 0.09, 0.022))]
for az in (25, 60, 100, 140, -25, -60, -100, -140):
    a = math.radians(az); gut.append((V(0.2 * math.cos(a), 0.15 * math.sin(a), 0.018), (0.11, 0.045, 0.02)))
GUT = cloud('tgut', gut, 'tgut', (16, 8)); GUT.parent = RB
glands = []
GL_C = [V(0.22, 0.11, 0.025), V(0.22, -0.11, 0.025)]
for c in GL_C:
    for _ in range(26):
        p = c + V(rs.uniform(-0.07, 0.07), rs.uniform(-0.045, 0.045), rs.uniform(-0.012, 0.012)); glands.append((p, (0.018, 0.018, 0.012)))
GLAND = cloud('tgland', glands, 'tgland'); GLAND.parent = RB
SVr, SFr = uvsphere((8, 4))
def rod(name, L=0.034, r=0.008):
    return mesh_obj(name, [Vector((c.x * L / 2 / (1 + 0 * c.x), c.y * r, c.z * r)) for c in SVr], SFr, 'bact')
NB = 30; BACT = [rod('bact%02d' % k) for k in range(NB)]
B_HOME = []
for k in range(NB):
    g = glands[rs.randrange(len(glands))][0]; B_HOME.append(g + V(rs.uniform(-0.01, 0.01), rs.uniform(-0.01, 0.01), 0.012))
NS = 14; SAL = [blob('sal%02d' % k, 'saliva', (0.03, 0.03, 0.03), (12, 6)) for k in range(NS)]
S_DIR = []
for k in range(NS):
    a = rs.uniform(math.radians(95), math.radians(250)); S_DIR.append((V(math.cos(a), 0, math.sin(a) * 0.8), rs.uniform(0.18, 0.5), rs.uniform(0.0, 0.9)))
NP = 7; PULSE = [blob('pulse%d' % k, 'npulse', (0.03, 0.03, 0.03), (12, 6)) for k in range(NP)]
NBD = 6; BEADS = [blob('bead%d' % k, 'bead', (0.028, 0.022, 0.028), (12, 6)) for k in range(NBD)]
VES_W = BX + V(VES[0], -0.03, VES[1])
# inchaço leve do carrapato B no raio-X (começa a encher enquanto bebe): a frente fica parada, a traseira enche e sobe
TICK_B.body.shape_key_add(name='basis'); KENGB = TICK_B.body.shape_key_add(name='engB')
for i, vv in enumerate(TICK_B.body.data.vertices):
    c = vv.co; w = min(1.0, max(0.0, (0.45 - c.x) / 0.7))
    KENGB.data[i].co = (c.x - 0.05 * w, c.y * (1 + 0.22 * w), c.z * (1 + 0.3 * w) + (0.015 * w if c.z > 0 else 0.0))
TB_W = TICK_B.tip_world()
def path_pt(pts, u):
    """Ponto ao longo de uma polilinha (u de 0 a 1, por comprimento)."""
    Ls = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]; tot = sum(Ls); s = max(0.0, min(1.0, u)) * tot
    for i, L in enumerate(Ls):
        if s <= L or i == len(Ls) - 1: return pts[i].lerp(pts[i + 1], min(1.0, s / L if L > 0 else 0))
        s -= L

# ================= LUZES DOS DOIS LUGARES =================
L0 = {l.name: (l.location.copy(), tuple(l.data.color), l.data.energy) for l in (SUN, TRIM, TFILL, BKEY, BFILL, BRIM)}
def lights_A(on):
    for l in (SUN, TRIM, TFILL): l.data.energy = L0[l.name][2] * on; l.data.color = L0[l.name][1]
    for l in (BKEY, BFILL, BRIM): l.data.energy = L0[l.name][2] * (1 - on); l.data.color = L0[l.name][1]
    aim(SUN, L0['sun'][0], V(0, 0, 0))

# ---------------- tempos das passagens ----------------
SEGS = [('A', 0.0, 5.9), ('B', 5.4, 23.0), ('A', 22.55, 25.25), ('B', 24.8, 30.45), ('A', 30.0, 37.0), ('A7', 36.5, 99.0)]
def worlds_at(t):
    on = [s for s in SEGS if s[1] <= t < s[2]]
    if len(on) == 1: return [(on[0][0], 1.0)]
    out_, in_ = on[0], on[1]
    return [(out_[0], 1.0), (in_[0], sstep(in_[1], out_[2], t))]
def b(x, y, z): return BX + Vector((x, y, z))
SP = surf_pt

# ================= MUNDO A =================
LEG_ORDER = [(1, 0), (-1, 2), (1, 3), (-1, 1), (1, 2), (-1, 0), (1, 1), (-1, 3)]
def leg_lifts(t, amp=0.07, period=0.55, phase=0.0):
    """Uma pata de cada vez, em arco (sobe e desce com easing), em ordem alternada."""
    L = {}
    for j, key in enumerate(LEG_ORDER):
        t0 = phase + j * period * 0.62
        u = ((t - t0) % (period * 0.62 * len(LEG_ORDER))) / period
        if 0 <= u <= 1: L[key] = amp * math.sin(math.pi * u) ** 2
    return L
def pose_tick_A(t, eng, crav, grab=None, lifts=None, ground=None):
    """Posiciona o carrapato do braço: cravada (antecipação), inchaço com a boca parada na pele, ou preso na pinça."""
    KENG.value = eng; TICKN['ENG'].outputs[0].default_value = eng; TICKN['TXR'].outputs[0].default_value = 0.0
    back = (1 - crav)                                        # antes da cravada a boca está só encostada (corpo um pouco atrás e acima)
    rec = math.exp(-((t - 4.45) / 0.09) ** 2) * 0.6          # antecipação: recua um pouco logo antes de empurrar
    loc = TA_LOC0 + V(-0.012, 0.005, 0.01) * (back + rec)
    rot = (TA_ROT0.x, TA_ROT0.y + math.radians(6) * eng, TA_ROT0.z)
    TICK_A.root.location = loc; TICK_A.root.rotation_euler = rot
    br = 1 + 0.035 * math.sin(t * 2 * math.pi / 2.6) * (1 - eng)      # respiração: a borda sobe e desce
    TICK_A.body.scale = (1, 1, br)
    bpy.context.view_layer.update()
    if eng > 0:                                              # gira em volta da boca: a boca fica cravada, a traseira sobe
        pre = TICK_A.root.matrix_world @ MB_L
        TICK_A.root.rotation_euler = (TA_ROT0.x, TA_ROT0.y, TA_ROT0.z); bpy.context.view_layer.update()
        base = TICK_A.root.matrix_world @ MB_L
        TICK_A.root.rotation_euler = rot; bpy.context.view_layer.update()
        TICK_A.root.location = loc + (base - (TICK_A.root.matrix_world @ MB_L)) + V(0, 0, 0.05 * eng)
        bpy.context.view_layer.update()
    if grab is not None:
        TICK_A.root.location = TICK_A.root.location + grab; bpy.context.view_layer.update()
    TICK_A.ground = ground or arm_z
    TICK_A.update_legs(lifts)
def state_A(t, w7=False):
    lights_A(1.0); hide(TICK_B.root, True); hide(TICK_A.root, False)
    for o in BACT + SAL + PULSE + BEADS: o.hide_render = True
    GUT.hide_render = True; GLAND.hide_render = True
    hide(TW, True); DOT.hide_render = True; KTENT.value = 0.0; set_watch(t)
    hide(TICK_A.legs, False)
    if not w7 and t < 23.5 and t < 30:
        # ---------- cena 1: carrapato grudado no braço; patas se mexem uma de cada vez; cravada no "crava" ----------
        crav = sstep(4.5, 4.75, t)
        pose_tick_A(t, 0.0, crav, lifts=leg_lifts(t))
        if t < 6.0:
            dive = sstep(4.95, 5.9, t)
            c0 = V(1.25, -1.75, 0.8).lerp(V(0.85, -1.2, 0.5), sstep(0.0, 4.4, t)); g0 = V(0.1, 0.0, 0.0).lerp(V(0.18, -0.06, 0.01), sstep(0.0, 4.4, t))
            c1 = BITE + V(0.16, -0.24, 0.07); g1 = BITE
            look(c0.lerp(c1, dive), g0.lerp(g1, dive), 58, g0.lerp(g1, dive), 2.2 + 1.0 * dive)
            label('carrapato', TICK_A.root.matrix_world @ V(-0.1, 0, 0.35), win(t, 2.35, 2.7, 3.9, 4.3))
        else:
            mini_A_cam(t)
    elif not w7 and t < 30:
        # ---------- cena 5 (inserto): algumas horas no relógio, com o carrapato grudado ----------
        pose_tick_A(t, 0.0, 1.0, lifts=leg_lifts(t, 0.05, 0.7))
        mini_A_cam(t)
    elif not w7:
        # ---------- cena 6: o corpo incha dia após dia; o sol varre 3 vezes ----------
        e = 0.0
        for j, (t0, amt) in enumerate(((30.92, 0.22), (31.74, 0.2), (32.2, 0.2), (32.7, 0.2), (33.6, 0.18))):
            u = max(0.0, t - t0); e += amt * (1 - math.exp(-u / 0.18) * (math.cos(u * 9) + 0.5 * math.sin(u * 9))) * (t > t0)
        e = min(1.0, max(0.0, e))
        pose_tick_A(t, e, 1.0, lifts=leg_lifts(t, 0.04, 0.8))
        sw = 0.0
        for j, ts in enumerate((31.74, 32.2, 32.7)):
            sw += (1 if j % 2 == 0 else -1) * sstep(ts - 0.2, ts + 0.25, t)
        aim(SUN, V(-6 + 12 * sw, -3, 5 - 1.5 * math.sin(math.pi * sw)), V(0, 0, 0))
        SUN.data.energy = L0['sun'][2] * (1 - 0.25 * math.sin(math.pi * min(1, max(0, sw))))
        keys = [(30.0, BITE + V(0.16, -0.24, 0.07), BITE, 58), (30.45, V(0.75, -1.05, 0.45), V(0.05, -0.02, 0.06), 50),
                (33.0, WCAM[0] + V(-0.15, 0.0, 0.15), WCAM[1], 34), (37.0, WCAM[0] + V(-0.25, 0.0, 0.2), WCAM[1], 34)]
        cam_path(keys, t, 4.0, V(0.0, 0.0, 0.12) if t > 30.6 else None)
    else:
        state_A7(t)
WCAM = (V(-1.45, -0.2, 2.65), V(0.95, -0.28, -0.02))
def mini_A_cam(t):
    keys = [(22.55, BITE + V(0.16, -0.24, 0.07), BITE, 58), (23.1, WCAM[0], WCAM[1], 34),
            (25.25, WCAM[0] + V(0.15, 0.0, -0.1), WCAM[1], 34)]
    u = sstep(24.7, 25.25, t)
    loc = herm([(k[0], k[1]) for k in keys], t).lerp(BITE + V(0.16, -0.24, 0.07), u); tgt = herm([(k[0], k[2]) for k in keys], t).lerp(BITE, u)
    look(loc, tgt, 34 + 24 * u, V(0.05, 0.0, 0.05).lerp(BITE, u), 4.0)
def state_A7(t):
    # ---------- cena 7: a pinça tira o carrapato inteiro; cena 8: pele limpa, relógio normal, volta ao quadro 1 ----------
    capW0 = TA_LOC0  # placeholder
    pose_tick_A(t, 0.0, 1.0, lifts=leg_lifts(t, 0.06, 0.5))
    bpy.context.view_layer.update()
    capW = TICK_A.root.matrix_world @ V(0.56, 0.0, -0.005)
    lat = (TICK_A.root.matrix_world.to_3x3() @ V(0, 1, 0)).normalized()
    d_grip = V(-0.55, 0.25, -0.8).normalized()                      # o cabo vem de cima e da frente do carrapato
    T_IN, T_DOWN, T_PULL, T_OUT, T_DROP = 39.6, 40.89, 42.0, 44.3, 44.88
    up_d = V(0, 0, 1)
    if t < T_IN: tw_on = False
    else: tw_on = t < 46.6
    hide(TW, not tw_on)
    grab = V(0, 0, 0); tick_in_air = False
    if tw_on:
        # chegada em arco (slow in / slow out) até ficar acima da boca; desce rente à pele; fecha; puxa reto para cima
        far = capW - d_grip * 1.6 + V(0.6, 0.4, 0.5)
        hover = capW - d_grip * 0.22
        a = sstep(T_IN, 40.7, t); arc = V(0, 0, 0.25 * math.sin(math.pi * a))
        tip = far.lerp(hover, a) + arc
        tip = tip.lerp(capW, sstep(40.7, 41.4, t))
        gap = 0.16 * (1 - sstep(41.25, 41.6, t)) + 0.034
        pull = 0.0
        if t > T_PULL:
            tent = sstep(T_PULL, 42.35, t) * (1 - sstep(42.35, 42.6, t))     # a pele estica (antecipação) e cede
            KTENT.value = tent
            pull = 0.06 * sstep(T_PULL, 42.35, t) + 0.55 * sstep(42.35, 43.5, t)
        carry = sstep(T_OUT, 44.85, t)
        dest = JAR_P + V(0, 0, 0.8)
        tip = (tip + up_d * pull).lerp(dest + V(0, 0, 0.0), carry)
        if t > 45.0: gap = 0.034 + 0.18 * sstep(44.88, 45.1, t)
        tip = tip + V(1.2, 0.6, 1.0) * sstep(45.4, 46.6, t)                 # a pinça sai do quadro
        set_tweezers(tip, d_grip, lat, gap)
        if t > 42.35 and t < T_DROP + 0.05:
            grab = tip - capW; tick_in_air = True
        label('pinça', tip - d_grip * 1.1 * TW_S + V(0.0, 0, 0.12), win(t, 39.9, 40.3, 41.2, 41.6))
    if t >= T_DROP + 0.05:
        # o carrapato cai no potinho com gravidade e para no fundo
        g = 9.0; t0 = T_DROP + 0.05; z0 = 0.0
        dt = t - t0; zf = JAR_P.z + 0.06
        z = max(zf, (JAR_P + V(0, 0, 0.8)).z - 0.5 * g * dt * dt)
        grab = V(JAR_P.x, JAR_P.y, z) - capW + V(0.0, 0.0, 0.0)
        tick_in_air = True
    if tick_in_air:
        rz = (TA_LOC0 + grab).z
        lifts = {k: 0.04 * math.sin(t * 9 + i) for i, k in enumerate(LEG_ORDER)}
        pose_tick_A(t, 0.0, 1.0, grab=grab, lifts=lifts, ground=lambda x, y, rz=rz: rz - 0.06)
    if t > 42.6: DOT.hide_render = False
    # câmera
    keys = [(36.5, WCAM[0] + V(-0.25, 0.0, 0.2), WCAM[1], 34), (37.0, V(1.0, -1.45, 0.6), V(0.12, -0.03, 0.02), 50),
            (39.6, V(1.05, -1.5, 0.62), V(0.12, -0.03, 0.02), 50), (40.7, V(0.95, -1.15, 0.22), capW, 58),
            (42.0, V(0.85, -0.95, 0.13), capW, 58), (43.6, V(1.05, -1.45, 0.6), capW + V(0, 0, 0.55), 52),
            (44.6, V(0.95, -1.7, 1.05), capW.lerp(JAR_P, 0.45) + V(0, 0, 0.6), 46), (45.4, V(0.6, -1.5, 1.15), JAR_P + V(0, 0, 0.3), 48),
            (46.3, WCAM[0], WCAM[1], 34), (47.2, WCAM[0], WCAM[1], 34), (48.9, V(1.25, -1.75, 0.8), V(0.1, 0.0, 0.0), 58), (50.4, V(1.25, -1.75, 0.8), V(0.1, 0.0, 0.0), 58)]
    fs = 2.2 if (t < 39.4 or t > 48.2) else (4.0 if t > 45.8 else 2.6)
    foc = None
    if 44.5 < t < 45.8: foc = JAR_P + V(0, 0, 0.3)
    if t > 45.8: foc = V(0.1, -0.03, 0.04)
    cam_path(keys, t, fs, foc)

# ================= MUNDO B: o corte =================
def lights_B(cool=0.0, deep=0.0):
    lights_A(0.0)
    BFILL.data.color = Vector(L0['bfill'][1]).lerp(Vector((0.62, 0.78, 1.0)), max(cool, deep * 0.7))
    BFILL.data.energy = L0['bfill'][2] * (1 + 0.5 * cool + 0.3 * deep); BKEY.data.energy = L0['bkey'][2] * (1 - 0.25 * cool)
    aim(BKEY, L0['bkey'][0], b(0, 0, -0.4)); aim(BFILL, L0['bfill'][0], b(0, 0, -0.4)); aim(BRIM, L0['brim'][0], b(0, 0, -0.3))
def state_B(t):
    hide(TICK_A.root, True); hide(TICK_A.legs, True); hide(TW, True); DOT.hide_render = True
    hide(TICK_B.root, False); KENG.value = 0.0; TICKN['ENG'].outputs[0].default_value = 0.0
    for o in BACT + SAL + PULSE + BEADS: o.hide_render = True
    xr = sstep(16.2, 16.9, t) * (1 - sstep(29.9, 30.4, t))
    TICKN['TXR'].outputs[0].default_value = 0.93 * xr
    GUT.hide_render = xr < 0.02; GLAND.hide_render = xr < 0.02
    for _o in (TICK_B.body, TICK_B.legs):                       # sem cerdas no raio-X (atrapalham a leitura dos órgãos)
        for _md in _o.modifiers:
            if _md.type == 'PARTICLE_SYSTEM': _md.show_render = xr < 0.3
    NERVEN['NERVE'].outputs[0].default_value = 0.0
    KENGB.value = sstep(16.6, 21.5, t) * 0.9                   # o corpo começa a inchar enquanto o sangue entra
    GUT.scale = (0.8 + 0.28 * sstep(16.4, 21.0, t),) * 3          # o intestino enche (começa vazio e termina cheio)
    GLAND.scale = (1 + 0.05 * math.sin(2 * math.pi * 1.4 * (t - 18.6)) * win(t, 18.6, 19.0, 22.6, 23.2),) * 3   # a glândula pulsa
    cool = sstep(16.14, 16.6, t) * (1 - sstep(21.0, 22.0, t)); deep = sstep(21.3, 22.0, t)
    lights_B(cool, deep)
    bpy.context.view_layer.update()
    # ---------- cena 2: sangue sobe pela boca em pulsos ----------
    if 7.0 < t < 16.5:
        a = sstep(7.0, 7.4, t) * (1 - sstep(15.6, 16.4, t))
        POOL.scale = (1 + 0.08 * math.sin(t * 2 * math.pi * 1.3),) * 3
        for k, bd in enumerate(BEADS):
            u = ((t - 7.19) * 0.55 + k / NBD) % 1.0
            p = TB_W.lerp(SP, u); p.y = TB_W.y - 0.075
            bd.location = p; bd.hide_render = a < 0.05 or t < 7.19 + (k / NBD) / 0.55 * 0.0
            sc_ = a * (0.7 + 0.3 * math.sin(math.pi * u)); bd.scale = (sc_, sc_, sc_)
    elif 16.5 <= t < 21.8:
        POOL.scale = (1 + 0.08 * math.sin(t * 2 * math.pi * 1.3),) * 3
        Mb = RB.matrix_world; mb = Mb @ V(0.56, 0, -0.02); gw = Mb @ V(0.0, 0.0, 0.02)
        bpts = [TB_W + V(0, -0.075, 0), SP + V(0, -0.075, 0), mb + V(0, -0.05, 0), gw + V(0.12, -0.05, 0.09), gw + V(-0.2, -0.05, 0.07)]
        a = (1 - sstep(21.2, 21.8, t))
        for k, bd in enumerate(BEADS):
            u = ((t - 16.5) * 0.42 + k / NBD) % 1.0
            bd.location = path_pt(bpts, u); sc_ = 1.8 * a * (0.75 + 0.35 * math.sin(math.pi * u)) * (1 - sstep(0.85, 1.0, u))
            bd.scale = (sc_, sc_, sc_); bd.hide_render = sc_ < 0.05
    else:
        POOL.scale = (1, 1, 1)
    # ---------- cena 3: saliva azul sai da ponta; pulsos do nervo param um por um ----------
    if 10.4 < t < 16.6:
        for k, s in enumerate(SAL):
            dr, dist, dl = S_DIR[k]; t0 = 10.63 + dl * 0.9
            u = sstep(t0, t0 + 1.6, t); fade = 1 - sstep(15.2, 16.3, t)
            p = TB_W + dr * dist * (1 - (1 - u) ** 2) + V(0, -0.06, 0)
            if k % 2 == 0: p = p.lerp(V(NV.x + 0.05, TB_W.y - 0.06, -0.25 + BX.z), 0.6 * u)       # metade vai até o nervo
            s.location = p; sz = (0.4 + 0.6 * sstep(t0, t0 + 0.3, t)) * fade * (1 - 0.35 * u)
            s.scale = (sz, sz, sz); s.hide_render = t < t0 or sz < 0.05
    if 9.6 < t < 14.5:
        npts = [Vector(p) for p in nerve_pts]
        for k, pl in enumerate(PULSE):
            t0 = 9.6 + 0.45 * k; u = (t - t0) / 1.1
            stop = 1.0 if t0 < 11.65 else max(0.15, 1.0 - 0.28 * (k - 4))          # depois do anestésico cada pulso sobe menos
            vis = 0 <= u <= stop
            if t0 > 13.1: vis = False
            pl.hide_render = not vis
            if vis:
                p = path_pt(npts, u); p.y = min(p.y, BX.y - 0.035); pl.location = p
                f = 1.0 if u < stop - 0.12 else max(0.0, (stop - u) / 0.12)
                pl.scale = (f, f, f)
        NERVEN['NERVE'].outputs[0].default_value = 0.35 * win(t, 9.6, 9.9, 11.8, 13.0)
    # ---------- cenas 4 e 5: bactérias nas glândulas, descem pela boca e entram no vaso ----------
    if xr > 0.02:
        Mb = RB.matrix_world; mouth_base = Mb @ V(0.56, 0, -0.02)
        for k, ob in enumerate(BACT):
            home = Mb @ B_HOME[k]
            wig = V(0.006 * math.sin(t * 7 + k), 0.004 * math.cos(t * 5 + k * 2), 0.006 * math.sin(t * 6.3 + k * 3))
            vis = t > 18.6
            t0 = 25.32 + 0.09 * k
            pts = [home, mouth_base + V(0, -0.2, 0), SP + V(0, -0.28, -0.03), TB_W + V(0, -0.27, 0), TB_W + (VES_W - TB_W) * 0.5 + V(0, -0.12, -0.04), VES_W + V(0, -0.03, 0)]
            if t < t0: p = home + wig
            else:
                u = (t - t0) / 2.4
                p = path_pt(pts, u * u * (3 - 2 * u) if u < 1 else 1.0) + wig * 0.5
                if u >= 1:                                             # dentro do vaso: o fluxo leva para dentro do bloco
                    du = (t - t0 - 2.4); p = VES_W + V(0.05 * math.sin(k), 0.12 * du + 0.03 * k % 0.1, 0.04 * math.cos(k * 1.7)) + wig * 0.3
                    vis = vis and du < 2.2
            ob.location = p
            dirv = V(math.sin(t * 2 + k), 0.2, math.cos(t * 1.7 + k)).normalized()
            ob.rotation_euler = V(1, 0, 0).rotation_difference(dirv).to_euler()
            gs = sstep(18.6, 19.6, t) * (0.8 if t < t0 else 0.8 + 1.2 * sstep(t0, t0 + 0.4, t))
            ob.scale = (gs,) * 3; ob.hide_render = not vis or gs < 0.05
    # ---------- câmera ----------
    if t < 23.2:
        G = RB.matrix_world @ V(0.22, -0.11, 0.03); GW = RB.matrix_world @ V(0.0, 0.0, 0.02)
        keys = [(5.4, SP + V(0.06, -0.42, 0.42), SP, 50), (6.6, SP + V(0.57, -2.2, 0.17), SP + V(0.12, 0, -0.18), 40),
                (9.0, SP + V(0.42, -2.0, 0.06), SP + V(0.06, 0, -0.2), 40), (10.55, SP + V(0.25, -1.65, -0.05), SP + V(0.1, 0, -0.26), 40),
                (11.2, TB_W + V(0.02, -1.05, 0.12), TB_W, 40), (12.6, b(-0.02, -1.35, -0.12), b(-0.08, 0, -0.32), 40),
                (15.9, b(0.08, -1.55, -0.04), b(0.0, 0, -0.28), 40),
                (16.95, b(-1.0, -2.2, 2.4), RB.location + V(0.35, 0, 0.0), 34), (18.3, GW + V(0.75, -1.75, 1.25), GW + V(0.1, 0, 0), 36),
                (19.6, GW + V(-0.55, -1.65, 1.15), GW.lerp(G, 0.5), 38), (20.6, G + V(0.3, -1.45, 0.85), G, 40), (22.0, G + V(0.18, -1.2, 0.7), G, 45), (23.2, G + V(0.15, -1.1, 0.65), G, 45)]
        cam_path(keys, t, 0.7 if t < 16.2 else (1.2 if t < 19.5 else 2.8))
        label_none = True
    else:
        G = RB.matrix_world @ V(0.22, -0.11, 0.03); Mb = RB.matrix_world; mouth_base = Mb @ V(0.56, 0, -0.02)
        keys = [(24.8, G + V(0.15, -1.1, 0.65), G, 45), (25.3, G + V(0.18, -1.2, 0.7), G, 45),
                (26.1, mouth_base + V(0.2, -1.4, 0.35), mouth_base.lerp(TB_W, 0.5), 40), (27.3, TB_W + V(0.2, -1.05, 0.05), TB_W + V(0.25, 0, -0.1), 40),
                (28.5, VES_W + V(-0.08, -1.05, 0.12), VES_W, 40), (30.45, VES_W + V(0.0, -0.95, 0.1), VES_W, 40)]
        cam_path(keys, t, 2.8 if t < 26.0 else 1.6)

def state(t, w):
    LABELS.clear()
    if w == 'B': state_B(t)
    else: state_A(t, w == 'A7')
def render_frames(times, outdir, names):
    os.makedirs(outdir, exist_ok=True)
    for t, nm in zip(times, names):
        for j, (w, wt) in enumerate(worlds_at(t)):
            fp = os.path.join(outdir, nm + ('_b' if j else '') + '.png')
            if os.path.exists(fp) and not os.environ.get('FORCE'): continue
            state(t, w); sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
            if j == 0: json.dump(LABELS, open(os.path.join(outdir, nm.replace('f_', 'l_') + '.json'), 'w'))
            else: json.dump({'w': wt}, open(os.path.join(outdir, nm.replace('f_', 'm_') + '.json'), 'w'))
OUTA = os.environ.get('OUTA', os.path.join(HERE, 'out'))
if os.environ.get('TT'):
    ts = [float(x) for x in os.environ['TT'].split(',')]
    render_frames(ts, OUTA, ['f_%04d' % round(x * FPS) for x in ts])
elif len(args) >= 2:
    f0, f1 = int(args[0]), int(args[1]); st = int(args[2]) if len(args) > 2 else 1
    fs = list(range(f0, min(f1, int(round(DUR * FPS))), st))
    render_frames([f / FPS for f in fs], OUTA, ['f_%04d' % f for f in fs])
