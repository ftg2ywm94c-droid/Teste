# Flecha — mundo W2: personagem fixo (assets/personagem-raio-x.blend, MPFB 2, aprovado; rosto, proporções e rig intocados)
# com a camiseta branca "Raio X / Curioso" em tecido simulado (cloth com colisão no corpo e na haste) e a flecha cravada
# no ombro esquerdo. Usado pelos quadros de teste T2 (impacto, 2,15 s) e T6 (payoff, 32,70 s).
#   blender -b -P personagem_flecha.py -- <saida_dir> <T2|T6> [spp] [res_scale]
# Variáveis: NORENDER=1 (só checagens), THREADS, CLOSE=1 (zoom no contato).
import bpy, bmesh, sys, os, math, json, time
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; MODE = argv[1]; SPP = int(argv[2]) if len(argv) > 2 else 32; RS = float(argv[3]) if len(argv) > 3 else 1.0
CLOSE = os.environ.get('CLOSE') == '1'
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
bpy.ops.wm.open_mainfile(filepath='/home/user/Teste/assets/personagem-raio-x.blend')
sys.path.insert(0, '/home/user/Teste/.claude/skills/zack-history-short/scripts'); import doc_pose as D
import flecha_obj as F
sc = bpy.context.scene; sc.render.fps = 30
arm = bpy.data.objects['Raio_rig']; body = bpy.data.objects['Raio_body']; P = arm.pose.bones
SUIT = bpy.data.objects['Human.male_casualsuit06']
def upd(): bpy.context.view_layer.update()
def W(b, tail=False): upd(); pb = P[b]; return arm.matrix_world @ (pb.tail if tail else pb.head)
T0 = time.time()
F_IMP = 47                      # quadro do impacto (1,55 s)
F_T = {'T2': 65, 'T6': 120}[MODE]   # quadro renderizado (T2 = 2,15 s; T6 = estado final segurando a haste)

# ---------------- camiseta: separa a parte de cima do conjunto (material Camiseta) num objeto próprio para o tecido simulado
shirt = SUIT.copy(); shirt.data = SUIT.data.copy(); sc.collection.objects.link(shirt); shirt.name = 'Camiseta'
def keep_material(ob, idx):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != idx], context='FACES'); bm.to_mesh(ob.data); bm.free()
keep_material(shirt, 0); keep_material(SUIT, 1); SUIT.name = 'Calca'
for o in (shirt, SUIT):
    for m in o.modifiers:
        if m.type == 'DISPLACE': m.show_render = m.show_viewport = False     # o deslocamento original empurra o tecido para fora da colisão

# ---------------- pose base: em pé, braços relaxados
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
D.pose_arms(arm, elbow=14, shoulder_drop=6, out=0.30, fore_out=0.22); D.relaxed_hands(arm)
upd(); bpy.ops.object.mode_set(mode='OBJECT')
def snap(): return {pb.name: pb.matrix_basis.copy() for pb in P}
def apply(S):
    for n, m in S.items(): P[n].matrix_basis = m
    upd()
POSE_BASE = snap()

# ---------------- ponto de entrada: frente do ombro esquerdo (deltoide anterior), achado na malha real do corpo
SUBB = body.modifiers['Subdivision']; lvb = SUBB.levels; SUBB.levels = 0
MASKS = [m for m in body.modifiers if m.type == 'MASK']
for m in MASKS: m.show_viewport = False
upd()
dg = bpy.context.evaluated_depsgraph_get(); eb = body.evaluated_get(dg); mb = eb.to_mesh()
BV = [body.matrix_world @ v.co for v in mb.vertices]; BF = [tuple(p.vertices) for p in mb.polygons]; eb.to_mesh_clear()
TREE_B = BVHTree.FromPolygons(BV, BF)
SH = W('upperarm01.L'); CL = W('shoulder01.L')
P0 = SH.lerp(CL, 0.25) + Vector((-0.015, 0, -0.035))
ADIR = Vector((0.06, 1.0, -0.035)).normalized()                 # a flecha veio de frente, quase horizontal, caindo 2°
hit = TREE_B.ray_cast(P0 - ADIR * 0.5, ADIR, 1.0)
E, EN = hit[0].copy(), hit[1].normalized()
DEPTH = 0.062                                                    # ponta 6,2 cm para dentro da pele (fica no deltoide)
TIP = E + ADIR * DEPTH
print('ENTRADA', tuple(round(x, 3) for x in E), 'normal', tuple(round(x, 2) for x in EN))
for m in MASKS: m.show_viewport = True
SUBB.levels = lvb

# pele visível dentro do furo da camiseta: tira do grupo que esconde o corpo sob a roupa os vértices perto da entrada
gdel = body.vertex_groups.get('Delete.male_casualsuit06')
if gdel:
    near = [i for i, v in enumerate(BV) if (v - E).length < 0.045]
    gdel.remove(near)

# ---------------- a flecha, presa ao osso do braço (acompanha o recuo)
arrow = F.flecha(vane_colors=((0.95, 0.35, 0.05), (0.95, 0.35, 0.05), (0.92, 0.92, 0.90)))
arrow.matrix_world = Matrix.Translation(TIP) @ ADIR.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(math.radians(20), 4, 'X')
upd(); mw = arrow.matrix_world.copy()
arrow.parent = arm; arrow.parent_type = 'BONE'; arrow.parent_bone = 'upperarm01.L'; upd()
arrow.matrix_world = mw; upd()
SHAFT = bpy.data.objects['Flecha_haste']

# ---------------- furo rasgado na camiseta em volta da haste + fios soltos
bm = bmesh.new(); bm.from_mesh(shirt.data)
dgs = bpy.context.evaluated_depsgraph_get()
# posição de repouso deformada pela pose base (armature): usa a malha avaliada sem subdivisão para achar as faces do furo
SUBS = shirt.modifiers.get('Subdivision') or next((m for m in shirt.modifiers if m.type == 'SUBSURF'), None)
lvs = SUBS.levels if SUBS else 0
if SUBS: SUBS.levels = 0
upd(); es = shirt.evaluated_get(bpy.context.evaluated_depsgraph_get()); ms = es.to_mesh()
SV = np.array([tuple(shirt.matrix_world @ v.co) for v in ms.vertices]); es.to_mesh_clear()
if SUBS: SUBS.levels = lvs
def dist_axis(p):          # distância de p à reta da haste
    v = Vector(p) - E; return (v - ADIR * v.dot(ADIR)).length
R_HOLE = 0.0085
bm.verts.ensure_lookup_table()
kill = [f for f in bm.faces if any(dist_axis(SV[v.index]) < R_HOLE for v in f.verts) and min((Vector(SV[v.index]) - E).length for v in f.verts) < 0.05]
bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(shirt.data); bm.free()
print('FURO: faces removidas', len(kill))

# grupo de pino do tecido (força de goal): gola/ombros firmes, borda do furo presa, barra e mangas soltas
upd(); es = shirt.evaluated_get(bpy.context.evaluated_depsgraph_get()); ms = es.to_mesh()
SV = np.array([tuple(shirt.matrix_world @ v.co) for v in ms.vertices]); es.to_mesh_clear()
pin = shirt.vertex_groups.new(name='pino')
zc = W('neck01').z
for i, p in enumerate(SV):
    z = p[2]; w = np.clip((z - (zc - 0.30)) / 0.25, 0, 1) * 0.55
    d = (Vector(p) - E).length; w = max(w, np.clip(1 - (d - 0.012) / 0.03, 0, 1))
    if z > zc - 0.06: w = 1.0
    pin.add([i], float(w), 'REPLACE')

# ---------------- proxy de colisão do corpo (malha inteira, sem as máscaras de roupa), invisível no render
proxy = body.copy(); proxy.data = body.data.copy(); sc.collection.objects.link(proxy); proxy.name = 'CorpoColisao'
for m in list(proxy.modifiers):
    if m.type in ('MASK', 'SUBSURF', 'NODES'): proxy.modifiers.remove(m)
proxy.hide_render = True; proxy.visible_camera = False
proxy.modifiers.new('Colisao', 'COLLISION'); proxy.collision.thickness_outer = 0.004; proxy.collision.cloth_friction = 6
SHAFT.modifiers.new('Colisao', 'COLLISION'); SHAFT.collision.thickness_outer = 0.0015
for o in (SUIT,):
    o.modifiers.new('Colisao', 'COLLISION'); o.collision.thickness_outer = 0.002

# ---------------- poses do impacto: recuo do ombro esquerdo, tronco gira, cabeça acompanha; mão direita sobe até ~6 cm da haste
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
apply(POSE_BASE)
def recuo(k):
    apply(POSE_BASE)
    D.rot_world(arm, P['spine03'], Vector((0, 0, 1)), 5.0 * k); D.rot_world(arm, P['spine02'], Vector((0, 0, 1)), 4.0 * k)
    D.rot_world(arm, P['spine02'], Vector((1, 0, 0)), -3.0 * k)                                     # o peito abre para trás
    D.rot_world(arm, P['clavicle.L'], Vector((0, 0, 1)), 7.0 * k); D.rot_world(arm, P['clavicle.L'], Vector((0, 1, 0)), -4.0 * k)
    D.rot_world(arm, P['neck01'], Vector((0, 0, 1)), 6.0 * k); D.rot_world(arm, P['head'], Vector((0, 0, 1)), 10.0 * k)
    D.rot_world(arm, P['head'], Vector((1, 0, 0)), 9.0 * k); D.rot_world(arm, P['head'], Vector((0, 1, 0)), 7.0 * k)   # olha para o ombro
    D.rot_world(arm, P['upperarm01.L'], Vector((1, 0, 0)), -10.0 * k)                             # braço esquerdo cai para trás
recuo(1.0); POSE_REC = snap()
recuo(1.12); POSE_REC_OVER = snap()

# mão direita: busca das direções do braço até o meio da palma chegar ao alvo, a ~6 cm da haste, sem atravessar o tronco
exec(open('/home/user/Teste/tools/check_corpo.py').read())
apply(POSE_REC)
bpy.ops.object.mode_set(mode='OBJECT'); upd()
_TV, _TF = [], []
for ob_ in (shirt, body):
    for k_, (V_, F_, T_) in _malha_partes(ob_, arm).items():
        if k_ in ('tronco', 'ombro_L', 'ombro_R', 'cabeca', 'braco_L'):
            o_ = len(_TV); _TV += V_; _TF += [tuple(i + o_ for i in f) for f in F_]
TORSO = BVHTree.FromPolygons(_TV, _TF)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
def sd_torso(p):
    loc, n, i_, d_ = TORSO.find_nearest(p, 0.5)
    return (p - loc).dot(n) if loc is not None else 1.0
def palm_c():
    a_, b_, c_ = W('finger2-1.R'), W('finger5-1.R'), W('wrist.R'); n = (b_ - c_).cross(a_ - c_).normalized()
    return (W('wrist.R') + W('finger3-1.R')) / 2 + n * 0.012, n
def capsula():
    e_, w_, f_ = W('lowerarm01.R'), W('wrist.R'), W('finger3-3.R', tail=True)
    return [(e_.lerp(w_, t), 0.040 - 0.014 * t) for t in np.linspace(0.08, 1.0, 9)] + [(w_.lerp(f_, t), 0.020 - 0.008 * t) for t in np.linspace(0.15, 1.0, 5)]
def d_shaft(p):          # distância de p até o segmento da haste fora do corpo
    a = arrow.matrix_world.translation; ax = (arrow.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
    v = p - a; s = max(-0.74, min(0.0, v.dot(ax))); return (v - ax * s).length
la2R = P['lowerarm02.R']; la2R.rotation_mode = 'XYZ'
for f_, ang in {'1': (10, 14, 10), '2': (22, 30, 18), '3': (26, 34, 20), '4': (30, 38, 22), '5': (34, 42, 24)}.items():   # dedos meio fechados, tensos
    for j, a in zip((1, 2, 3), ang):
        pb = P.get('finger%s-%d.R' % (f_, j)); pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(a), 0, 0)
HT = {'T2': E + Vector((-0.045, -0.085, -0.035)), 'T6': None}[MODE]
def dir_(az, el): return Vector((math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)))
def pose_R(x):
    D.aim(arm, P['upperarm01.R'], dir_(x[0], x[1])); D.aim(arm, P['upperarm02.R'], dir_(x[0], x[1])); D.aim(arm, P['lowerarm01.R'], dir_(x[2], x[3]))
    la2R.rotation_euler = (0, x[4], 0); upd()
def cost(x, tgt, want_touch=False):
    pose_R(x); pc, n = palm_c()
    c = (pc - tgt).length * 10
    v = sum(max(0.0, r + 0.010 - sd_torso(p)) ** 2 for p, r in capsula())
    ds = min(d_shaft(p) - r for p, r in capsula())
    if not want_touch: v += max(0.0, 0.035 - ds) ** 2
    return c + v * 4e4
def busca(tgt, x0s, want_touch=False):
    best = None
    for x in x0s:
        x = [math.radians(v) for v in x]; stp = math.radians(10); bc = cost(x, tgt, want_touch)
        for it in range(160):
            imp = False
            for k in range(5):
                for sg in (1, -1):
                    y = list(x); y[k] += sg * stp; c = cost(y, tgt, want_touch)
                    if c < bc: x, bc, imp = y, c, True
            if not imp:
                stp *= 0.6
                if stp < math.radians(0.3): break
        if best is None or bc < best[1]: best = (x, bc)
    return best
if MODE == 'T2':
    xR, cR = busca(HT, [(-20, -40, 30, 25, -40), (10, -30, 60, 35, -60), (-35, -55, 10, 30, -20)])
    pose_R(xR); pc, n = palm_c()
    print('MAO_D custo %.4f  palma→alvo %.1f mm  folga mão→haste %.1f mm' % (cR, (pc - HT).length * 1000, min(d_shaft(p) - r for p, r in capsula()) * 1000))
POSE_HAND = snap()
bpy.ops.object.mode_set(mode='OBJECT')

# ---------------- rosto de dor
FACE = {'eyeSquintLeft': 0.85, 'eyeSquintRight': 0.85, 'browDownLeft': 0.55, 'browDownRight': 0.55, 'browInnerUp': 0.45, 'cheekSquintLeft': 0.55,
        'cheekSquintRight': 0.55, 'noseSneerLeft': 0.45, 'noseSneerRight': 0.45, 'mouthStretchLeft': 0.45, 'mouthStretchRight': 0.45,
        'mouthUpperUpLeft': 0.45, 'mouthUpperUpRight': 0.45, 'jawOpen': 0.22, 'mouthLowerDownLeft': 0.25, 'mouthLowerDownRight': 0.25}
FACE_OBS = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys]
def set_face(k, frame=None):
    for ob in FACE_OBS:
        for kb in ob.data.shape_keys.key_blocks:
            if kb.name.startswith('!ex-'):
                kb.value = FACE.get(kb.name[4:], 0.0) * k
                if frame is not None: kb.keyframe_insert('value', frame=frame)
nd = body.material_slots[0].material.node_tree.nodes

# ---------------- chaves de animação (pré-rolagem para o tecido assentar; o vídeo começa no corte, quadro 47)
def key_pose(S, f):
    apply(S)
    for pb in P:
        pb.rotation_mode = 'QUATERNION'
    for n, m in S.items():
        pb = P[n]; loc, rot, scl = m.decompose(); pb.location = loc; pb.rotation_quaternion = rot; pb.scale = scl
        pb.keyframe_insert('location', frame=f); pb.keyframe_insert('rotation_quaternion', frame=f)
def blend(A, B, k):
    out = {}
    for n in A:
        la, ra, sa = A[n].decompose(); lb, rb, sb = B[n].decompose()
        out[n] = Matrix.LocRotScale(la.lerp(lb, k), ra.slerp(rb, k), sa.lerp(sb, k))
    return out
def merge(S_tronco, S_mao):          # tronco/braço E do recuo + braço D da busca
    out = dict(S_tronco)
    for n in S_mao:
        if n.endswith('.R') and any(n.startswith(b) for b in ('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal')): out[n] = S_mao[n]
    return out
POSE_HAND_RAISE = merge(POSE_REC, POSE_HAND)
POSE_MID = merge(POSE_REC_OVER, blend(POSE_REC, POSE_HAND, 0.35))
keys = [(1, POSE_BASE), (F_IMP, POSE_BASE), (F_IMP + 5, POSE_MID), (F_IMP + 11, merge(POSE_REC, blend(POSE_REC, POSE_HAND, 0.8))), (F_IMP + 17, POSE_HAND_RAISE), (200, POSE_HAND_RAISE)]
for f, S in keys: key_pose(S, f)
set_face(0, 1); set_face(0, F_IMP); set_face(1.0, F_IMP + 4); set_face(0.92, 200)
sc.frame_start, sc.frame_end = 1, F_T

# ---------------- tecido simulado
order = [m.name for m in shirt.modifiers]
cl = shirt.modifiers.new('Tecido', 'CLOTH'); bpy.context.view_layer.objects.active = shirt
while shirt.modifiers.find('Tecido') > shirt.modifiers.find('Armature') + 1: bpy.ops.object.modifier_move_up(modifier='Tecido')
cs = cl.settings; cs.quality = 8; cs.mass = 0.15; cs.tension_stiffness = 15; cs.compression_stiffness = 15; cs.shear_stiffness = 5; cs.bending_stiffness = 0.05
cs.air_damping = 1.0; cs.vertex_group_mass = 'pino'; cs.pin_stiffness = 0.6
cc = cl.collision_settings; cc.distance_min = 0.0035; cc.use_self_collision = False; cc.collision_quality = 4
cl.point_cache.frame_start = 1; cl.point_cache.frame_end = F_T
t0 = time.time()
for f in range(1, F_T + 1): sc.frame_set(f)
TCLOTH = (time.time() - t0) / F_T
print('TECIDO: %.2f s por quadro de simulação (%d quadros)' % (TCLOTH, F_T))
sc.frame_set(F_T); upd()

# ---------------- sangue contido: anel fino em volta da haste na pele + filete curto escorrendo (gravidade)
mbl = bpy.data.materials.new('Sangue'); mbl.use_nodes = True; bb = mbl.node_tree.nodes['Principled BSDF']
bb.inputs['Base Color'].default_value = (0.32, 0.012, 0.012, 1); bb.inputs['Roughness'].default_value = 0.12; bb.inputs['Coat Weight'].default_value = 0.6
bb.inputs['Subsurface Weight'].default_value = 0.3; bb.inputs['Subsurface Radius'].default_value = (0.002, 0.0005, 0.0003)
ax = (arrow.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized(); E_now = arrow.matrix_world.translation - ax * DEPTH
bm = bmesh.new()
bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=0.0072)
for v in bm.verts: v.co.z += 0.0
blood = F._obj('SangueAnel', bm, [mbl]); blood.matrix_world = Matrix.Translation(E_now) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4()
sw = blood.modifiers.new('Cola', 'SHRINKWRAP'); sw.target = body; sw.wrap_method = 'PROJECT'; sw.use_negative_direction = True; sw.use_project_z = True; sw.offset = 0.0004
blood.modifiers.new('Esp', 'SOLIDIFY').thickness = 0.0008
# filete: segue a pele para baixo a partir da borda do anel (projetado no corpo, 1,8 cm)
bm = bmesh.new(); pts = []
for k in range(10):
    u = k / 9; pts.append(E_now + Vector((0.0015 * math.sin(u * 3), -0.004, -0.007 - 0.018 * u)))
vs = [bm.verts.new(p + Vector((dx, 0, 0))) for p in pts for dx in (-0.0016 * (1 - 0.5 * (pts.index(p) / 9)), 0.0016 * (1 - 0.5 * (pts.index(p) / 9)))]
for k in range(9): bm.faces.new((vs[2 * k], vs[2 * k + 1], vs[2 * k + 3], vs[2 * k + 2]))
drip = F._obj('SangueFilete', bm, [mbl])
sw = drip.modifiers.new('Cola', 'SHRINKWRAP'); sw.target = body; sw.wrap_method = 'NEAREST_SURFACEPOINT'; sw.offset = 0.0004
drip.modifiers.new('Esp', 'SOLIDIFY').thickness = 0.0007
drip.modifiers.new('Liso', 'SUBSURF').levels = 2

# ---------------- estampa "Raio X / Curioso" (tinta no tecido, segue a dobra: coordenadas de repouso do próprio tecido)
mt = shirt.material_slots[0].material; nt = mt.node_tree; N = nt.nodes; L = nt.links.new; bsdf = N['Principled BSDF']
co0 = np.array([tuple(v.co) for v in shirt.data.vertices]); mn, mx = co0.min(0), co0.max(0)
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.vector_type = 'POINT'
mp.inputs['Location'].default_value = tuple(mn); mp.inputs['Scale'].default_value = tuple(mx - mn); L(tc.outputs['Generated'], mp.inputs[0])
sep = N.new('ShaderNodeSeparateXYZ'); L(mp.outputs[0], sep.inputs[0])
def uv_node(x0, w, z0, h, mirror=False):
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = (-1 if mirror else 1) / w; mu.inputs[2].default_value = (x0 / w if mirror else -x0 / w)
    L(sep.outputs['X'], mu.inputs[0])
    mv = N.new('ShaderNodeMath'); mv.operation = 'MULTIPLY_ADD'; mv.inputs[1].default_value = 1 / h; mv.inputs[2].default_value = -z0 / h; L(sep.outputs['Z'], mv.inputs[0])
    cmb = N.new('ShaderNodeCombineXYZ'); L(mu.outputs[0], cmb.inputs['X']); L(mv.outputs[0], cmb.inputs['Y']); return cmb
img = bpy.data.images.load(os.path.join(HERE, 'tex', 'estampa.png')); img.colorspace_settings.name = 'Non-Color'
WP = 0.27; HP = WP * 402 / 995; ZT = W('neck01').z - 0.115
front = N.new('ShaderNodeTexImage'); front.image = img; front.extension = 'CLIP'; L(uv_node(-WP / 2, WP, ZT - HP, HP).outputs[0], front.inputs[0])
WB = 0.085; HB = WB * 402 / 995; ZB = W('neck01').z - 0.075
back = N.new('ShaderNodeTexImage'); back.image = img; back.extension = 'CLIP'; L(uv_node(WB / 2, WB, ZB - HB, HB, mirror=True).outputs[0], back.inputs[0])
fy = N.new('ShaderNodeMath'); fy.operation = 'LESS_THAN'; fy.inputs[1].default_value = -0.03; L(sep.outputs['Y'], fy.inputs[0])
by = N.new('ShaderNodeMath'); by.operation = 'GREATER_THAN'; by.inputs[1].default_value = 0.03; L(sep.outputs['Y'], by.inputs[0])
m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L(front.outputs['Color'], m1.inputs[0]); L(fy.outputs[0], m1.inputs[1])
m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L(back.outputs['Color'], m2.inputs[0]); L(by.outputs[0], m2.inputs[1])
ink = N.new('ShaderNodeMath'); ink.operation = 'MAXIMUM'; L(m1.outputs[0], ink.inputs[0]); L(m2.outputs[0], ink.inputs[1])
# tinta gasta de leve pela trama (o tecido aparece um pouco através da tinta)
nzi = N.new('ShaderNodeTexNoise'); nzi.inputs['Scale'].default_value = 900; L(tc.outputs['Object'], nzi.inputs['Vector'])
inkg = N.new('ShaderNodeMapRange'); inkg.inputs['From Min'].default_value = 0.2; inkg.inputs['From Max'].default_value = 0.6; inkg.inputs['To Min'].default_value = 0.88; inkg.inputs['To Max'].default_value = 1.0
L(nzi.outputs['Fac'], inkg.inputs['Value']); ink2 = N.new('ShaderNodeMath'); ink2.operation = 'MULTIPLY'; L(ink.outputs[0], ink2.inputs[0]); L(inkg.outputs['Result'], ink2.inputs[1])
mixc = N.new('ShaderNodeMix'); mixc.data_type = 'RGBA'; L(ink2.outputs[0], mixc.inputs['Factor'])
mixc.inputs['A'].default_value = (0.86, 0.86, 0.845, 1); mixc.inputs['B'].default_value = (0.012, 0.012, 0.013, 1); L(mixc.outputs['Result'], bsdf.inputs['Base Color'])
rr = N.new('ShaderNodeMix'); rr.data_type = 'FLOAT'; L(ink2.outputs[0], rr.inputs['Factor']); rr.inputs['A'].default_value = 0.9; rr.inputs['B'].default_value = 0.62
L(rr.outputs['Result'], bsdf.inputs['Roughness'])
bsdf.inputs['Subsurface Weight'].default_value = 0.08
# fios soltos na borda do furo (algodão), 8 fiapos curtos
mfio = bpy.data.materials.new('Fio'); mfio.use_nodes = True; mfio.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.85, 0.85, 0.83, 1)
mfio.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
cu = bpy.data.curves.new('Fiapos', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.00018; cu.bevel_resolution = 2
side = ax.cross(Vector((0, 0, 1))).normalized(); up_ = side.cross(ax).normalized()
rng = np.random.default_rng(7)
for k in range(8):
    a = 2 * math.pi * k / 8 + rng.uniform(-0.3, 0.3); rdir = side * math.cos(a) + up_ * math.sin(a)
    p0 = E_now - ax * 0.0035 + rdir * (R_HOLE + 0.0005)
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    for j, bp in enumerate(sp.bezier_points):
        q = p0 + rdir * (-0.0018 * j) - ax * (0.0012 * j) + Vector((0, 0, -0.0012 * j * j))
        bp.co = q; bp.handle_left_type = bp.handle_right_type = 'AUTO'
fio = bpy.data.objects.new('Fiapos', cu); sc.collection.objects.link(fio); cu.materials.append(mfio)

# ---------------- mundo: campo de tiro, mesma luz de W1 (sol de fim de tarde a 12°, HDRI CC0)
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
sun, sdir = F.campo(sun_strength=4.5 * (0.85 if MODE == 'T6' else 1.0), hdri_strength=1.0, rot_z=math.radians(96), sun_elev=12)
if MODE == 'T6': sun.data.color = (1.0, 0.72, 0.48)
ch = bpy.data.objects['Chao']; ch.location.z = 0.0
def area(name, loc, size, energy, color, tgt):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = color
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
HEAD = W('head'); C0 = HEAD.lerp(E_now, 0.5)
area('Fill', C0 + Vector((1.3, -1.4, 0.2)), 1.6, 70, (0.80, 0.86, 1.0), C0)            # preenchimento frio do céu: sombra nunca preta
area('Rim', C0 + Vector((0.8, 1.4, 0.9)), 0.8, 160, (1.0, 0.85, 0.65), C0)

# ---------------- câmera
cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam; cam_d.clip_start = 0.01
def look(loc, tgt, lens, fstop, focus):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = lens
    cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = fstop; cam_d.dof.focus_distance = (Vector(focus) - Vector(loc)).length
if CLOSE:   # zoom no contato: furo da camiseta × haste × pele
    look(E_now + Vector((0.10, -0.16, 0.05)), E_now, 85, 8.0, E_now)
elif MODE == 'T2':
    tg = HEAD.lerp(E_now, 0.55) + Vector((0, 0, -0.02))
    look(tg + Vector((0.42, -1.05, 0.06)), tg, 50, 4.0, E_now.lerp(HEAD, 0.4))
else:
    tg = HEAD.lerp(E_now, 0.7) + Vector((0, 0, -0.10))
    look(tg + Vector((0.20, -1.55, 0.02)), tg, 45, 4.5, E_now.lerp(HEAD, 0.5))
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8
r.resolution_x, r.resolution_y = int(1080 * RS), int(1920 * RS); r.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.45 if MODE == 'T2' else 0.25
r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 2))

# ---------------- checagens (Seção 14): corpo inteiro, tecido × corpo, tecido × haste, mão × haste, câmera
TAG = MODE + ('_close' if CLOSE else '')
exec(open('/home/user/Teste/tools/check_contact.py').read())
CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000)
CK.pair('camiseta × corpo', shirt, [proxy])
CK.pair('camiseta × haste', shirt, [SHAFT], mode='ray')
CK.pair('fiapos × haste', fio, [SHAFT], mode='ray')
hand_obs = [body]
CK.camera(cam, [body, shirt, SUIT, SHAFT]); CK.frame(F_T)
ok_ck = CK.report(os.path.join(OUT, 'contato_%s.md' % TAG), 'Contato — %s (tecido, haste, câmera)' % TAG)
ROUPA = [shirt, SUIT] + [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm and o.name.startswith('Human.shoes')]
RC = corpo_check(arm, [body] + ROUPA, tol_mm=0.3)
LC, OKC = corpo_relatorio(RC, '%s (quadro %d)' % (TAG, F_T)); print('\n'.join(LC))
# folga mão D × haste (não pode tocar no T2)
dg = bpy.context.evaluated_depsgraph_get(); eb = body.evaluated_get(dg); mb = eb.to_mesh()
gi = {g.name: g.index for g in body.vertex_groups}
hand_idx = {gi[n] for n in gi if n.endswith('.R') and (n.startswith('finger') or n.startswith('wrist') or n.startswith('metacarpal'))}
co = [body.matrix_world @ v.co for v in mb.vertices if any(g.group in hand_idx and g.weight > 0.4 for g in v.groups)]; eb.to_mesh_clear()
gapH = min(d_shaft(p) for p in co) - 0.0037
LC += ['', '- Folga mão direita × haste: **%.1f mm** (%s)' % (gapH * 1000, 'não toca, como pede o beat' if gapH > 0.02 else 'perto demais')]
LC += ['- Tecido simulado: %.2f s por quadro de simulação; pino na gola/ombros e na borda do furo, barra e mangas livres' % TCLOTH]
open(os.path.join(OUT, 'contato_%s.md' % TAG), 'a').write('\n' + '\n'.join(LC) + '\n')
print('TEMPO preparo %.0f s' % (time.time() - T0))
if os.environ.get('NORENDER'): sys.exit(0)
t0 = time.time(); r.filepath = os.path.join(OUT, '%s.png' % TAG); bpy.ops.render.render(write_still=True)
print('OK %s render %.0f s' % (TAG, time.time() - t0))
