# Arrepio — quadro de teste T1: personagem fixo no frio (beat 1, frame-herói 2,50 s).
# Abre assets/personagem-raio-x.blend (MPFB 2, aprovado), pose de frio: ombros encolhidos, antebraço esquerdo na frente do peito,
# mão direita apoiada no antebraço (a pele cede sob a palma e os dedos), rosto apertado de frio.
#   blender -b -P t1_personagem.py -- <saida_dir> [spp] [res_scale] [close]
import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; SPP = int(argv[1]) if len(argv) > 1 else 32; RS = float(argv[2]) if len(argv) > 2 else 0.5
CLOSE = len(argv) > 3 and argv[3] == 'close'
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='/home/user/Teste/assets/personagem-raio-x.blend')
sys.path.insert(0, '/home/user/Teste/.claude/skills/zack-history-short/scripts'); import doc_pose as D
sc = bpy.context.scene; arm = bpy.data.objects['Raio_rig']; body = bpy.data.objects['Raio_body']; P = arm.pose.bones
def upd(): bpy.context.view_layer.update()
def W(b, tail=False): upd(); pb = P[b]; return arm.matrix_world @ (pb.tail if tail else pb.head)

# ---------------- rosto de frio: olhos apertados, boca fechada e pressionada, nariz franzido de leve
FACE = {'eyeSquintLeft': 0.65, 'eyeSquintRight': 0.65, 'cheekSquintLeft': 0.35, 'cheekSquintRight': 0.35, 'browDownLeft': 0.35, 'browDownRight': 0.35,
        'mouthPressLeft': 0.6, 'mouthPressRight': 0.6, 'mouthRollLower': 0.25, 'noseSneerLeft': 0.2, 'noseSneerRight': 0.2, 'mouthStretchLeft': 0.15, 'mouthStretchRight': 0.15}
for ob in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys]:
    for kb in ob.data.shape_keys.key_blocks:
        if kb.name.startswith('!ex-'): kb.value = FACE.get(kb.name[4:], 0.0)
nd = body.material_slots[0].material.node_tree.nodes
if 'wrinkle_crow' in nd: nd['wrinkle_crow'].outputs[0].default_value = 0.55; nd['wrinkle_fold'].outputs[0].default_value = 0.3

# ---------------- pose de frio
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
for s, sg in (('L', 1), ('R', -1)):                                            # ombros encolhidos (antecipação do arrepio)
    D.rot_world(arm, P['clavicle.' + s], Vector((0, 1, 0)), -14 * sg)
D.rot_world(arm, P['spine02'], Vector((1, 0, 0)), 5); D.rot_world(arm, P['neck01'], Vector((1, 0, 0)), -4)    # tronco fecha um pouco
D.rot_world(arm, P['head'], Vector((1, 0, 0)), -6); D.rot_world(arm, P['head'], Vector((0, 0, 1)), 8)        # olha para o antebraço
# braço esquerdo: cotovelo junto ao corpo, antebraço atravessando a frente do peito (palma para baixo)
# (regra do Bruno 27/12: nada atravessa — o antebraço tem de passar NA FRENTE da camiseta, com folga)
exec(open('/home/user/Teste/tools/check_corpo.py').read())
SUIT = bpy.data.objects['Human.male_casualsuit06']
bpy.ops.object.mode_set(mode='OBJECT'); upd()
_TV, _TF = [], []
for ob_ in (SUIT, body):
    for k_, (V_, F_, T_) in _malha_partes(ob_, arm).items():
        if k_ in ('tronco', 'ombro_L', 'ombro_R', 'cabeca'):
            o_ = len(_TV); _TV += V_; _TF += [tuple(i + o_ for i in f) for f in F_]
TORSO = BVHTree.FromPolygons(_TV, _TF)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
def sd_torso(p):
    loc, n, i_, d_ = TORSO.find_nearest(p, 0.5)
    return (p - loc).dot(n) if loc is not None else 1.0
def capsula(s, sub=True):
    """amostras (ponto, raio) do antebraço + mão do lado s (raios medidos na malha do personagem, com sobra)."""
    e_, w_, f_ = W('lowerarm01.' + s), W('wrist.' + s), W('finger3-3.' + s, tail=True)
    pts = [(e_.lerp(w_, t), 0.040 - 0.014 * t) for t in np.linspace(0.08, 1.0, 9)]
    pts += [(w_.lerp(f_, t), 0.020 - 0.008 * t) for t in np.linspace(0.15, 1.0, 5)]
    return pts
def viol_torso(s, margem=0.012, ate=None):
    c = capsula(s)[:ate] if ate else capsula(s)
    return sum(max(0.0, r + margem - sd_torso(p)) ** 2 for p, r in c)
def dir_(az, el): return Vector((math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)))
def pose_L(u_az, u_el, l_az, l_el):
    D.aim(arm, P['upperarm01.L'], dir_(u_az, u_el)); D.aim(arm, P['upperarm02.L'], dir_(u_az, u_el)); D.aim(arm, P['lowerarm01.L'], dir_(l_az, l_el)); upd()
# alvo de pose: cotovelo junto ao corpo, um pouco à frente; antebraço quase horizontal atravessando a frente do peito
XL0 = [math.radians(v) for v in (23, -67, -15, 6)]   # antebraço esquerdo à frente do corpo (ele olha o arrepio no braço), longe do peito
def cost_L(x):
    pose_L(*x); dv = sum((a - b) ** 2 for a, b in zip(x, XL0))
    return viol_torso('L') * 4e4 + dv * 0.6
xL = list(XL0); stp = math.radians(8); bc = cost_L(xL)
for it in range(120):
    imp = False
    for k in range(4):
        for sg in (1, -1):
            y = list(xL); y[k] += sg * stp; c = cost_L(y)
            if c < bc: xL, bc, imp = y, c, True
    if not imp:
        stp *= 0.6
        if stp < math.radians(0.3): break
pose_L(*xL); print('BRACO_L graus', [round(math.degrees(v), 1) for v in xL], 'violacao', round(viol_torso('L') * 1e6, 2))
la2L = P['lowerarm02.L']; la2L.rotation_mode = 'XYZ'
def palm_back(s):
    a_, b_, c_ = W('finger2-1.' + s), W('finger5-1.' + s), W('wrist.' + s); n = (b_ - c_).cross(a_ - c_).normalized()
    return n if s == 'R' else -n
best = min(range(-180, 180, 5), key=lambda a: (setattr(la2L, 'rotation_euler', (0, math.radians(a), 0)), upd(), -palm_back('L').dot(Vector((0, -0.3, 1)).normalized()))[2])
la2L.rotation_euler = (0, math.radians(best), 0); upd()
for f, ang in {'1': (5, 10, 8), '2': (12, 18, 10), '3': (14, 20, 12), '4': (16, 22, 12), '5': (18, 24, 14)}.items():   # mão esquerda solta, meio fechada
    for j, a in zip((1, 2, 3), ang):
        pb = P.get('finger%s-%d.L' % (f, j)); pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(a), 0, 0)
upd()
bpy.ops.object.mode_set(mode='OBJECT')

# ---------------- grupos de vértices: mão direita e antebraço esquerdo (para contato e para a pele ceder)
def group_sum(names):
    idx = [body.vertex_groups[n].index for n in names if n in body.vertex_groups]; w = np.zeros(len(body.data.vertices))
    for v in body.data.vertices:
        for g in v.groups:
            if g.group in idx: w[v.index] += g.weight
    return w
hand_names = ['wrist.R'] + ['finger%d-%d.R' % (f, j) for f in range(1, 6) for j in range(1, 4)] + ['metacarpal%d.R' % k for k in range(1, 5)]
WH = group_sum(hand_names); WF = group_sum(['lowerarm01.L', 'lowerarm02.L'])
for nm, w in (('mao_R', WH), ('antebraco_L', WF)):
    g = body.vertex_groups.new(name=nm)
    for i in np.nonzero(w > 0.35)[0]: g.add([int(i)], float(min(1.0, w[i])), 'REPLACE')
def eval_pts(mask):
    dg = bpy.context.evaluated_depsgraph_get(); e = body.evaluated_get(dg); m = e.to_mesh()
    co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    M = np.array(body.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
    gi = body.vertex_groups[mask].index
    sel = np.array([any(g.group == gi and g.weight > 0.35 for g in v.groups) for v in m.vertices])
    faces = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return co, sel, faces
# subdivisão desligada só para posicionar (índices iguais aos da malha base)
SUB = body.modifiers['Subdivision']; lv = (SUB.levels, SUB.render_levels); SUB.levels = 0; SUB.show_viewport = False
co, selF, faces = eval_pts('antebraco_L')
fa = [f for f in faces if all(selF[i] for i in f)]
TREE_F = BVHTree.FromPolygons([Vector(c) for c in co], fa)
w0, w1 = W('lowerarm01.L'), W('wrist.L'); T = w0.lerp(w1, 0.48)   # meio do antebraço, que está à frente do corpo
hit = TREE_F.ray_cast(T + Vector((0, -0.06, 0.12)), (T - (T + Vector((0, -0.06, 0.12)))).normalized(), 0.5)
TP, TN = hit[0], hit[1].normalized()                                         # ponto do antebraço onde a palma apoia (lado de cima/fora)
print('ANTEBRACO alvo', tuple(round(x, 3) for x in TP), 'normal', tuple(round(x, 2) for x in TN))

# ---------------- mão direita: busca de direção do braço até a palma pousar no alvo (palma virada para o antebraço)
bpy.ops.object.mode_set(mode='POSE')
la2R = P['lowerarm02.R']; la2R.rotation_mode = 'XYZ'; wr = P['wrist.R']; wr.rotation_mode = 'XYZ'
for f, ang in {'1': (6, 10, 8), '2': (8, 12, 8), '3': (8, 12, 8), '4': (9, 13, 9), '5': (10, 14, 10)}.items():   # dedos quase retos, acompanhando o braço
    for j, a in zip((1, 2, 3), ang):
        pb = P.get('finger%s-%d.R' % (f, j)); pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(a), 0, 0)
def pose_R(u_az, u_el, l_az, l_el, tw):
    def d(az, el): return Vector((math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)))
    D.aim(arm, P['upperarm01.R'], d(u_az, u_el)); D.aim(arm, P['upperarm02.R'], d(u_az, u_el)); D.aim(arm, P['lowerarm01.R'], d(l_az, l_el))
    la2R.rotation_euler = (0, tw, 0); upd()
def cost(x):
    pose_R(*x)
    pc = (W('wrist.R') + W('finger3-1.R')) / 2 - palm_back('R') * 0.012     # meio da palma (lado da palma)
    fd = (W('finger3-1.R') - W('wrist.R')).normalized(); ad = (w1 - w0).normalized()
    base = (pc - (TP + TN * 0.004)).length * 10 + (1 + palm_back('R').dot(-TN)) * 0.6 + abs(fd.dot(ad)) * 0.25 + max(0, -fd.dot(Vector((0, 0, 1)))) * 0.1
    # nada atravessa: antebraço e mão D na frente da camiseta; antebraço D nunca dentro do antebraço E (a mão pode apoiar)
    cR = capsula('R'); cL = capsula('L')
    v = sum(max(0.0, r + 0.010 - sd_torso(p)) ** 2 for p, r in cR)
    for p, r in cR[:9]:
        for q, rq in cL: v += max(0.0, r + rq + 0.006 - (p - q).length) ** 2
    return base + v * 4e4
def desce(x, step):
    best_c = cost(x)
    for it in range(140):
        imp = False
        for k in range(5):
            for sg in (1, -1):
                y = list(x); y[k] += sg * step; c = cost(y)
                if c < best_c: x, best_c, imp = y, c, True
        if not imp:
            step *= 0.6
            if step < math.radians(0.3): break
    return x, best_c
cands = []
for u0 in (-30, 0):
    for l0 in (40, 80):
        cands.append(desce([math.radians(v) for v in (u0, -60, l0, 15, -60)], math.radians(10)))
x, best_c = min(cands, key=lambda c: c[1]); print('MULTI', sorted(round(c[1], 3) for c in cands))
step = math.radians(2)
for it in range(0):
    imp = False
    for k in range(5):
        for sg in (1, -1):
            y = list(x); y[k] += sg * step; c = cost(y)
            if c < best_c: x, best_c, imp = y, c, True
    if not imp:
        step *= 0.6
        if step < math.radians(0.3): break
pose_R(*x); print('BUSCA custo', round(best_c, 4), 'graus', [round(math.degrees(v), 1) for v in x])
bpy.ops.object.mode_set(mode='OBJECT')
# encosta a mão: desce a palma ao longo de -normal até a pele da mão encostar no antebraço (+0,8 mm de compressão)
def hand_gap():
    co, selH, _ = eval_pts('mao_R'); H = co[selH]
    best = 1.0
    for p in H[::2]:
        loc, n, i, dd = TREE_F.find_nearest(Vector(p), 0.05)
        if loc is None: continue
        s = (Vector(p) - loc).dot(n); best = min(best, s)
    return best
bpy.ops.object.mode_set(mode='POSE')
for k in range(6):
    g = hand_gap(); print('folga mão-antebraço mm', round(g * 1000, 2))
    if abs(g + 0.0008) < 0.0002: break
    D.rot_world(arm, P['wrist.R'], (W('finger3-1.R') - W('wrist.R')).cross(TN).normalized(), 0.0)  # (mantém)
    P['upperarm01.R'].location = P['upperarm01.R'].location   # no-op para manter o modo
    # move a mão inteira descendo o ombro levemente no sentido da normal: ajuste fino pela clavícula
    D.rot_world(arm, P['clavicle.R'], (W('upperarm01.R') - W('clavicle.R')).cross(TN).normalized(), math.degrees((g + 0.0008) / max(0.05, (W('wrist.R') - W('clavicle.R')).length)) * 1.0)
bpy.ops.object.mode_set(mode='OBJECT')
GAP = hand_gap(); print('FOLGA FINAL mão-antebraço mm', round(GAP * 1000, 2), '(negativo = a mão entra na pele, a pele cede pelo nó abaixo)')
SUB.levels, SUB.render_levels = lv; SUB.show_viewport = True

# ---------------- a pele do antebraço cede sob a mão (Geometry Nodes, antes da subdivisão): afunda até 1,6 mm junto da mão, some a 14 mm
ng = bpy.data.node_groups.new('PeleCede', 'GeometryNodeTree')
ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
N = ng.nodes; L = ng.links.new
gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
naH = N.new('GeometryNodeInputNamedAttribute'); naH.data_type = 'FLOAT'; naH.inputs['Name'].default_value = 'mao_R'
naF = N.new('GeometryNodeInputNamedAttribute'); naF.data_type = 'FLOAT'; naF.inputs['Name'].default_value = 'antebraco_L'
sepH = N.new('GeometryNodeSeparateGeometry'); sepH.domain = 'POINT'
cmpH = N.new('FunctionNodeCompare'); cmpH.data_type = 'FLOAT'; cmpH.operation = 'GREATER_THAN'; cmpH.inputs['B'].default_value = 0.35
L(naH.outputs['Attribute'], cmpH.inputs['A']); L(gi.outputs[0], sepH.inputs['Geometry']); L(cmpH.outputs['Result'], sepH.inputs['Selection'])
prox = N.new('GeometryNodeProximity'); prox.target_element = 'FACES'; L(sepH.outputs['Selection'], prox.inputs['Geometry'] if 'Geometry' in prox.inputs else prox.inputs[0])
mr = N.new('ShaderNodeMapRange'); mr.clamp = True; mr.interpolation_type = 'SMOOTHSTEP'
mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.014; mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
L(prox.outputs['Distance'], mr.inputs['Value'])
dep = N.new('ShaderNodeMath'); dep.operation = 'MULTIPLY'; dep.inputs[1].default_value = -0.0016; L(mr.outputs['Result'], dep.inputs[0])
msk = N.new('ShaderNodeMath'); msk.operation = 'MULTIPLY'; L(dep.outputs[0], msk.inputs[0]); L(naF.outputs['Attribute'], msk.inputs[1])
nrm = N.new('GeometryNodeInputNormal'); sv = N.new('ShaderNodeVectorMath'); sv.operation = 'SCALE'; L(nrm.outputs[0], sv.inputs[0]); L(msk.outputs[0], sv.inputs['Scale'])
sp = N.new('GeometryNodeSetPosition'); L(gi.outputs[0], sp.inputs['Geometry']); L(sv.outputs['Vector'], sp.inputs['Offset']); L(sp.outputs[0], go.inputs[0])
gm = body.modifiers.new('PeleCede', 'NODES'); gm.node_group = ng
order = [m.name for m in body.modifiers]; bpy.context.view_layer.objects.active = body
while body.modifiers.find('PeleCede') > body.modifiers.find('Subdivision'): bpy.ops.object.modifier_move_up(modifier='PeleCede')
upd()

# ---------------- luz fria de dia nublado + fundo simples azul-acinzentado desfocado
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.62, 0.68, 0.76, 1); world.node_tree.nodes['Background'].inputs[1].default_value = 0.55
mb = bpy.data.materials.new('Fundo'); mb.use_nodes = True; bb = mb.node_tree.nodes['Principled BSDF']; bb.inputs['Roughness'].default_value = 0.95
nt = mb.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); gr = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], gr.inputs[0]); nt.links.new(gr.outputs['Y'], cr.inputs[0])
cr.color_ramp.elements[0].color = (0.30, 0.36, 0.44, 1); cr.color_ramp.elements[1].color = (0.56, 0.62, 0.70, 1); nt.links.new(cr.outputs[0], bb.inputs['Base Color'])
bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 2.2, 1.0), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(mb)
def area(name, loc, size, energy, color, tgt):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = color
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
C0 = (W('head') * 0.45 + TP * 0.55)
area('Key', C0 + Vector((-1.0, -1.4, 1.4)), 1.6, 300, (0.92, 0.95, 1.0), C0)
area('Fill', C0 + Vector((1.4, -1.2, 0.3)), 2.0, 110, (0.82, 0.88, 1.0), C0)
area('Rim', C0 + Vector((0.9, 1.3, 1.0)), 0.9, 200, (1.0, 0.97, 0.94), C0)
cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam; cam_d.clip_start = 0.005
def look(loc, tgt, lens, fstop, focus):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = lens
    cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = fstop; cam_d.dof.focus_distance = (Vector(focus) - Vector(loc)).length
if CLOSE:                                                                    # zoom no contato mão × antebraço
    ax = (w1 - w0).normalized(); sd = ax.cross(TN).normalized()
    if sd.y > 0: sd = -sd                                                      # vista de lado, do lado da câmera: mostra a borda dos dedos apoiada na pele
    tg = TP + TN * 0.012; look(tg + (TN * 0.45 + sd + Vector((0, -0.2, 0))).normalized() * 0.42, tg, 85, 11.0, TP)
else:                                                                        # câmera alta, ~25° de cima, peito para cima + antebraço
    tg = W('head') * 0.45 + TP * 0.55 + Vector((0, 0, 0.07)); look(tg + Vector((0.24, -1.15, 0.55)), tg, 45, 4.0, TP * 0.6 + W('head') * 0.4)
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8
r.resolution_x, r.resolution_y = int(1080 * RS), int(1920 * RS); r.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 4))

# ---------------- contato (Seção 14): mão × antebraço pela malha final, câmera fora da geometria
dg = bpy.context.evaluated_depsgraph_get(); e = body.evaluated_get(dg); m = e.to_mesh()
co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3); Mw = np.array(body.matrix_world); co = co @ Mw[:3, :3].T + Mw[:3, 3]
giH = body.vertex_groups['mao_R'].index; giF = body.vertex_groups['antebraco_L'].index
hv = np.array([max([g.weight for g in v.groups if g.group == giH] + [0]) for v in m.vertices])
fv = np.array([max([g.weight for g in v.groups if g.group == giF] + [0]) for v in m.vertices])
fF = [tuple(p.vertices) for p in m.polygons if all(fv[i] > 0.35 for i in p.vertices)]
e.to_mesh_clear()
TF = BVHTree.FromPolygons([Vector(c) for c in co], fF)
pen = 0.0; gap = 1.0
for p in co[hv > 0.35]:
    loc, n, i, dd = TF.find_nearest(Vector(p), 0.03)
    if loc is None: continue
    s = (Vector(p) - loc).dot(n); pen = max(pen, -s); gap = min(gap, s)
rep = ['# Contato — T1 (mão direita × antebraço esquerdo, malha final com a pele cedendo)', '',
       '- Penetração máxima da mão na pele do antebraço: **%.2f mm** (tolerância 0,3 mm)' % (pen * 1000),
       '- Afundamento da pele sob a mão (nó PeleCede): até 1,6 mm junto da palma e dos dedos, some a 14 mm',
       '- Folga de partida antes de a pele ceder: %.2f mm (negativo = a mão comprime)' % (GAP * 1000),
       '- Resultado: **%s**' % ('PASSOU' if pen * 1000 <= 0.3 else 'FALHOU')]
exec(open('/home/user/Teste/tools/check_contact.py').read())
CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000); CK.camera(cam, [body]); CK.frame(75)
rep += ['- Câmera: %s' % ('fora da geometria' if not CK.fails else '; '.join(f[3] for f in CK.fails))]
open(os.path.join(OUT, 'contato_T1%s.md' % ('_close' if CLOSE else '')), 'w').write('\n'.join(rep) + '\n'); print('\n'.join(rep))
exec(open('/home/user/Teste/tools/check_corpo.py').read())
ROUPA = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm and o.name.startswith('Human.') and any(k in o.name for k in ('suit', 'shoes', 'short'))]
RC = corpo_check(arm, [body] + ROUPA, liberado={('mao_R', 'antebraco_L'): 0.3}, tol_mm=0.3)
LC, OKC = corpo_relatorio(RC, 'T1 (2,50 s)'); print('\n'.join(LC))
open(os.path.join(OUT, 'contato_T1%s.md' % ('_close' if CLOSE else '')), 'a').write('\n' + '\n'.join(LC) + '\n')
if os.environ.get('NORENDER'): sys.exit(0)
r.filepath = os.path.join(OUT, 'T1%s.png' % ('_close' if CLOSE else '')); bpy.ops.render.render(write_still=True); print('OK T1')
