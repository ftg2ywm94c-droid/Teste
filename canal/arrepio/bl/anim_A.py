# Arrepio — mundo A: personagem fixo no frio (0,00–3,40 s, quadros 0–102). Fusão com o macro da pele em 2,80–3,40.
#   blender -b -P anim_A.py -- <saida> <f0> <f1> [passo]   (CHECK / CAMTEST / TT / RES / SPP: ver anim_comum.py)
# Poses de contato resolvidas como no quadro de teste T1 aprovado (t1_personagem.py: antebraço E à frente, palma D apoiada,
# pele cedendo sob a mão, check_corpo); a animação interpola entre poses-chave com easing, antecipação e follow-through.
import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'anim_comum.py')).read())
CACHE = os.path.join(os.environ.get('CACHE_DIR', A_OUT), 'poses_A.blend')
def snap(): return {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
if os.path.exists(CACHE):                                          # poses já resolvidas (a busca leva ~30 min): abre o arquivo salvo
    bpy.ops.wm.open_mainfile(filepath=CACHE)
    sys.path.insert(0, '/home/user/Teste/.claude/skills/zack-history-short/scripts'); import doc_pose as D
    sc = bpy.context.scene; arm = bpy.data.objects['Raio_rig']; body = bpy.data.objects['Raio_body']; P = arm.pose.bones
    def upd(): bpy.context.view_layer.update()
    def W(b, tail=False): upd(); pb = P[b]; return arm.matrix_world @ (pb.tail if tail else pb.head)
    nd = body.material_slots[0].material.node_tree.nodes
    J = json.loads(arm['poses_A']); FACE_FINAL = J['face']; TP_A = Vector(J['TP_A'])
    POSE_0, POSE_A, POSE_B = [{n: Matrix(m) for n, m in J[k].items()} for k in ('0', 'A', 'B')]
else:
    _argv = sys.argv; sys.argv = ['blender', '--', os.path.join(A_OUT, '_t1'), '8', '0.5']
    _src = open(os.path.join(HERE, 't1_personagem.py')).read(); exec(_src[:_src.index('# ---------------- luz fria')])
    sys.argv = _argv
    FACE_FINAL = dict(FACE)
    def snap(): return {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
    POSE_A = snap()                                                   # mão D no meio do antebraço (T1 aprovado)
    # ---------------- pose B: a mão desliza 3 cm para o punho (esfregar), resolvida com a mesma busca e o mesmo encaixe da palma
    gm.show_viewport = False; SUB.levels = 0; SUB.show_viewport = False; upd()
    TP_A, TN_A = TP.copy(), TN.copy()
    T2 = w0.lerp(w1, 0.62); hit = TREE_F.ray_cast(T2 + Vector((0, -0.06, 0.12)), (T2 - (T2 + Vector((0, -0.06, 0.12)))).normalized(), 0.5)
    TP, TN = hit[0], hit[1].normalized()
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
    xB, cB = desce(list(x), math.radians(3)); pose_R(*xB)
    for k in range(6):
        g = hand_gap()
        if abs(g + 0.0008) < 0.0002: break
        D.rot_world(arm, P['clavicle.R'], (W('upperarm01.R') - W('clavicle.R')).cross(TN).normalized(), math.degrees((g + 0.0008) / max(0.05, (W('wrist.R') - W('clavicle.R')).length)))
    bpy.ops.object.mode_set(mode='OBJECT'); print('POSE B folga mm', round(hand_gap() * 1000, 2), 'custo', round(cB, 4))
    POSE_B = snap()
    SUB.levels, SUB.render_levels = lv; SUB.show_viewport = True; gm.show_viewport = True
    # ---------------- pose de partida: em pé, braços soltos ao lado do corpo, rosto neutro
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
    for pb in arm.pose.bones: pb.matrix_basis = Matrix()
    upd(); D.pose_arms(arm, elbow=10, shoulder_drop=6); D.relaxed_hands(arm, twist=30); upd()
    bpy.ops.object.mode_set(mode='OBJECT')
    POSE_0 = snap()

    J = dict(face=FACE_FINAL, TP_A=list(TP_A), **{k: {n: [list(r) for r in m] for n, m in P_.items()} for k, P_ in (('0', POSE_0), ('A', POSE_A), ('B', POSE_B))})
    arm['poses_A'] = json.dumps(J); bpy.ops.wm.save_as_mainfile(filepath=CACHE, copy=True)
# ---------------- pose de partida com os braços afastados das coxas (as mãos não podem entrar no calção) e
#                  pose intermediária da mão D acima do antebraço (chega por cima, sem atravessar o braço E)
def aplica(Pz):
    for n, M in Pz.items(): arm.pose.bones[n].matrix_basis = M
    upd()
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
for pb in arm.pose.bones: pb.matrix_basis = Matrix()
upd(); D.pose_arms(arm, elbow=14, shoulder_drop=6, out=0.34, fore_out=0.26); D.relaxed_hands(arm, twist=30); upd()
POSE_0 = snap()
aplica(POSE_A)
_h = W('wrist.R'); _s = W('upperarm01.R'); _up = Vector((0, -0.35, 1.0)).normalized()
_ax = (_h - _s).cross(_up).normalized(); _ang = math.degrees(0.11 / max(0.1, (_h - _s).length))
D.rot_world(arm, P['upperarm01.R'], _ax, -_ang); upd()
if W('wrist.R').z < _h.z: D.rot_world(arm, P['upperarm01.R'], _ax, 2 * _ang); upd()
POSE_PRE = snap()
bpy.ops.object.mode_set(mode='OBJECT'); aplica(POSE_A)
# grupos de ossos (cada um com seu tempo: overlapping action)
def side_bones(s):
    return [n for n in POSE_0 if n.endswith('.' + s) and any(k in n for k in ('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'))]
G_L, G_R = side_bones('L'), side_bones('R')
G_T = [n for n in POSE_0 if n not in G_L and n not in G_R]          # tronco, pescoço, cabeça, clavículas, ombros
def dec(M): l, q, s = M.decompose(); return l, q, s
DEC = {k: {n: dec(M) for n, M in P_.items()} for k, P_ in (('0', POSE_0), ('A', POSE_A), ('B', POSE_B), ('PRE', POSE_PRE))}
def mix(n, a, b, k):
    la, qa, sa = DEC[a][n]; lb, qb, sb = DEC[b][n]
    q = qa.slerp(qb, k) if 0.0 <= k <= 1.0 else (qa.slerp(qb, 1.0) if k > 1 else qa)
    if k > 1.0 or k < 0.0:                                          # overshoot/antecipação: estende a rotação além da pose
        d = qa.rotation_difference(qb); ang = d.angle * k; q = qa @ Quaternion(d.axis, ang) if d.angle > 1e-6 else qa
    return Matrix.LocRotScale(la.lerp(lb, k), q, sa.lerp(sb, max(0, min(1, k))))
def k_tronco(t):   # inspira e encolhe os ombros (antecipação 0,2 s antes dos braços), passa 6 % e assenta
    return 1.06 * E('freio', 0.25, 0.85, t) - 0.06 * E('pico_suave', 0.85, 1.35, t)
def k_L(t):        # antebraço E vem para a frente do corpo
    return 1.03 * E('freio', 0.55, 1.30, t) - 0.03 * E('pico_suave', 1.30, 1.60, t)
def k_R(t):        # mão D sobe primeiro (0,35–1,15), o antebraço E passa por baixo dela, hesita no ar e pousa antes de "arrepia" (2,01 s)
    return E('pico_suave', 0.35, 1.15, t)
def k_pousa(t):     # antecipação/hesitação (Seção 16): desce 35 %, para no ar ~0,25 s tremendo de frio, e só então pousa antes de "arrepia"
    tr = 0.010 * math.sin(2 * math.pi * 9.0 * t) * E('pico_suave', 1.38, 1.44, t) * (1 - E('pico_suave', 1.50, 1.56, t))
    return 0.35 * E('pico_suave', 1.10, 1.42, t) + 0.65 * E('pico_suave', 1.52, 1.95, t) + tr
def k_esfrega(t):  # esfrega: A -> B -> A -> B (cada passada com slow-in/slow-out)
    return E('pico_suave', 1.97, 2.50, t) - E('pico_suave', 2.50, 3.05, t) + E('pico_suave', 3.05, 3.55, t)
def poe_corpo(t):
    kt, kl, kr, ke = k_tronco(t), k_L(t), k_R(t), k_esfrega(t)
    for n in G_T:
        M = mix(n, '0', 'A', kt)
        if n == 'clavicle.R' and ke > 0: M = mix(n, 'A', 'B', ke)
        arm.pose.bones[n].matrix_basis = M
    for n in G_L: arm.pose.bones[n].matrix_basis = mix(n, '0', 'A', kl)
    kp = k_pousa(t)
    for n in G_R:
        if ke > 0: M = mix(n, 'A', 'B', ke)
        elif kp > 0:
            M = mix(n, 'PRE', 'A', kp) if kr >= 1.0 else mix(n, '0', 'PRE', kr)
            if kr < 1.0:                                              # sobreposição: termina a subida enquanto já começa a pousar
                la, qa, sa = dec(M); lb, qb, sb = DEC['A'][n]; M = Matrix.LocRotScale(la.lerp(lb, kp), qa.slerp(qb, kp), sa)
        else: M = mix(n, '0', 'PRE', kr)
        arm.pose.bones[n].matrix_basis = M
    kf_ = E('pico_suave', 0.30, 1.05, t)                           # rosto aperta de frio
    for ob in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys]:
        for kb in ob.data.shape_keys.key_blocks:
            if kb.name.startswith('!ex-'): kb.value = FACE_FINAL.get(kb.name[4:], 0.0) * kf_
    if 'wrinkle_crow' in nd: nd['wrinkle_crow'].outputs[0].default_value = 0.55 * kf_; nd['wrinkle_fold'].outputs[0].default_value = 0.3 * kf_
poe_corpo(2.5); upd()
# ---------------- luz fria de dia nublado + fundo azul-acinzentado desfocado (iguais ao T1 aprovado)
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
HEAD = W('head'); C0 = (HEAD * 0.45 + TP_A * 0.55)
area('Key', C0 + Vector((-1.0, -1.4, 1.4)), 1.6, 300, (0.92, 0.95, 1.0), C0)
area('Fill', C0 + Vector((1.4, -1.2, 0.3)), 2.0, 110, (0.82, 0.88, 1.0), C0)
area('Rim', C0 + Vector((0.9, 1.3, 1.0)), 0.9, 200, (1.0, 0.97, 0.94), C0)
cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_start = 0.005
# ---------------- câmera numérica: chega no quadro T1 aprovado em "arrepia" e empurra para o antebraço (fusão com o macro)
tg = HEAD * 0.45 + TP_A * 0.55 + Vector((0, 0, 0.07))
F_T1 = (tg + Vector((0.24, -1.15, 0.55)), tg.copy(), 45.0)
dirc = (F_T1[0] - TP_A).normalized()
F_P = (TP_A + dirc * 0.42 + Vector((0, 0, 0.02)), TP_A.copy(), 50.0)
S0 = (tg + Vector((0.24, -1.15, 0.55)) * 1.18 + Vector((0.18, 0, 0.10)), tg + Vector((0.06, 0, 0.06)), 45.0)
MOVES = [
    Move(-0.60, 2.01, 'pico_suave', 'push-in descendo e deslizando', 'arrepia', to=F_T1),
    Move(1.20, 3.60, 'pico_suave', 'push-in para o antebraço (entra no macro)', '(fusão)', to=F_P),
]
CAM = Rig(*S0, MOVES)
def poe_cam(t):
    L_, T_, N_ = CAM.at(t); cam.location = L_; cam.rotation_euler = (T_ - L_).to_track_quat('-Z', 'Y').to_euler(); cd.lens = N_
    cd.dof.use_dof = True; cd.dof.focus_distance = (TP_A - L_).length; cd.dof.aperture_fstop = 4.0
if CAMTEST:
    camtest_md('A', [('A (personagem no frio)', 0.0, 3.40, CAM)]); raise SystemExit
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = A_SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8
r.resolution_x, r.resolution_y = A_RES; r.resolution_percentage = 100; r.use_persistent_data = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 4))
r.image_settings.file_format = 'PNG'
if CHECK:
    exec(open(os.path.join(ROOT, 'tools', 'check_contact.py')).read()); exec(open(os.path.join(ROOT, 'tools', 'check_corpo.py')).read())
    CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000)
    ROUPA = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm and o.name.startswith('Human.') and any(k in o.name for k in ('suit', 'shoes', 'short'))]
    LOG = []
# ---------------- camiseta com pano de verdade (Seção 16): mangas soltas, frente com folga para ondular na rajada; o resto
#                  segue o corpo. Simulado uma vez do quadro 0 ao 102 e guardado (cloth_A.npy) para o render por cena retomável.
SHIRT = bpy.data.objects['Human.male_casualsuit06']
CLOTH_NPY = os.path.join(os.environ.get('CACHE_DIR', A_OUT), 'cloth_A.npy')
def rajada(t): return 900.0 * (E('pico_suave', 0.00, 0.45, t) - E('freio', 0.70, 1.60, t)) + 120.0 * E('pico_suave', 0.10, 0.60, t) * (1 - E('freio', 2.0, 3.2, t))
if not os.path.exists(CLOTH_NPY) and not CAMTEST:
    import bmesh as _bm
    vg = SHIRT.vertex_groups.new(name='PinoPano'); c_ = [v.co.copy() for v in SHIRT.data.vertices]
    for i, p in enumerate(c_):
        w = 1.0
        if p.z > 1.15: w = 0.9                                                   # frente/costas do tronco: folga pequena
        if p.z > 1.30 and abs(p.x) > 0.185: _mn = float(os.environ.get('MANGA_MIN', '0.15')); w = max(_mn, 0.88 - (abs(p.x) - 0.185) / 0.12 * (0.88 - _mn))   # mangas: soltas até a barra
        if abs(p.x) < 0.16 and p.y < -0.06 and p.z > 1.15: w = 1.0              # peito: o antebraço D descansa aqui (pano solto entrava no antebraço)
        if p.z > 1.62: w = 1.0                                                   # gola presa
        if 0.12 < abs(p.x) < 0.27 and 1.40 < p.z < 1.56 and p.y < -0.04: w = max(w, 0.85)   # frente da axila: o braço cruza o peito aqui (o pano entrava no braço)
        vg.add([i], w, 'REPLACE')
    prox = body.copy(); prox.data = body.data.copy(); prox.name = 'CorpoColisaoA'; sc.collection.objects.link(prox)
    for m in list(prox.modifiers):
        if m.type in ('SUBSURF', 'NODES') or (m.type == 'MASK' and m.name != 'Hide helpers'): prox.modifiers.remove(m)
    prox.modifiers.new('Col', 'COLLISION'); prox.collision.thickness_outer = 0.008; prox.collision.cloth_friction = 5; prox.hide_render = True
    for ob in bpy.data.objects:
        if ob.type == 'MESH' and ob is not prox and ob is not SHIRT: ob.hide_viewport = True
    sub_ = SHIRT.modifiers['Subdivision']; sub_.show_viewport = False; SHIRT.modifiers['ClothOut'].show_viewport = False
    cm = SHIRT.modifiers.new('Tecido', 'CLOTH')
    SHIRT.modifiers.move(SHIRT.modifiers.find('Tecido'), 1)                     # Armature -> Tecido -> Subdivision -> ClothOut
    cs = cm.settings; cs.quality = 16; cs.mass = 0.15; cs.tension_stiffness = cs.compression_stiffness = 15; cs.shear_stiffness = 5; cs.bending_stiffness = 0.05
    cs.air_damping = float(os.environ.get('AR', '3.5')); cs.vertex_group_mass = 'PinoPano'; cs.pin_stiffness = float(os.environ.get('PINO', '0.2'))
    cm.collision_settings.distance_min = 0.0035; cm.collision_settings.collision_quality = 10
    cm.point_cache.frame_start = 0; cm.point_cache.frame_end = 103
    bpy.ops.object.effector_add(type='WIND', location=W('head') + Vector((-0.9, -0.5, -0.2))); wo = bpy.context.object; wo.name = 'Rajada'
    wo.rotation_euler = Vector((1.0, 0.45, 0.05)).to_track_quat('Z', 'Y').to_euler(); wo.field.flow = 0.6; wo.field.noise = 1.2
    sc.frame_start = 0; sc.frame_end = 103; arm.animation_data_clear() if arm.animation_data else None
    OUTC = []
    for f in range(0, 103):
        t = f / FPS; poe_corpo(t); wo.field.strength = rajada(t); sc.frame_set(f)
        es_ = SHIRT.evaluated_get(bpy.context.evaluated_depsgraph_get()); ms_ = es_.to_mesh()
        a_ = np.empty(len(ms_.vertices) * 3, np.float32); ms_.vertices.foreach_get('co', a_); es_.to_mesh_clear(); OUTC.append(a_.reshape(-1, 3))
        if f % 10 == 0: print('  pano quadro', f, flush=True)
    # limpeza de colisão: nenhum ponto do pano pode ficar mais dentro do corpo do que a camiseta original (armature) já ficava;
    # o que entrar volta para fora pela normal da pele, a 1,5 mm (ou à profundidade original, onde a malha do MPFB já fica escondida)
    SHIRT.modifiers.remove(cm); upd(); NFIX = 0
    for f in range(0, 103):
        poe_corpo(f / FPS); upd(); dg_ = bpy.context.evaluated_depsgraph_get(); ep = prox.evaluated_get(dg_); mp = ep.to_mesh()
        bvh = BVHTree.FromPolygons([prox.matrix_world @ v.co for v in mp.vertices], [tuple(p.vertices) for p in mp.polygons]); ep.to_mesh_clear()
        es_ = SHIRT.evaluated_get(dg_); ms_ = es_.to_mesh(); base = [SHIRT.matrix_world @ v.co for v in ms_.vertices]; es_.to_mesh_clear()
        mwi = SHIRT.matrix_world.inverted()
        for i in range(len(base)):
            pp = SHIRT.matrix_world @ Vector(OUTC[f][i]); loc, n, _, _ = bvh.find_nearest(pp, 0.08)
            if loc is None: continue
            dp_ = (pp - loc).dot(n)
            if dp_ >= 0.0015: continue
            lb, nb, _, _ = bvh.find_nearest(base[i], 0.08); db_ = (base[i] - lb).dot(nb) if lb is not None else 1.0
            alvo = 0.0015 if db_ >= 0.0015 else db_
            if dp_ < alvo - 0.0003: OUTC[f][i] = (mwi @ (loc + n * alvo))[:]; NFIX += 1
    print('PANO limpeza de colisão: %d correções (vértice×quadro)' % NFIX)
    np.save(CLOTH_NPY, np.array(OUTC)); print('PANO salvo', CLOTH_NPY)
    if os.environ.get('SO_PANO'): raise SystemExit
    for ob in bpy.data.objects: ob.hide_viewport = False
    bpy.data.objects.remove(prox); bpy.data.objects.remove(wo); sub_.show_viewport = True; SHIRT.modifiers['ClothOut'].show_viewport = True
PANO = np.load(CLOTH_NPY) if os.path.exists(CLOTH_NPY) and not os.environ.get('SEM_PANO') else None
if PANO is not None:
    SHIRT.modifiers['Armature'].show_viewport = SHIRT.modifiers['Armature'].show_render = False      # a forma vem do pano simulado
if os.environ.get('MOVIMENTO') and PANO is not None:     # teste automático da Seção 16 (roupa atrasada + antecipação da mão)
    c0 = np.array([v.co[:] for v in SHIRT.data.vertices]); manga = [i for i, p in enumerate(c0) if p[2] > 1.30 and abs(p[0]) > float(os.environ.get('MANGA_X', '0.21'))]
    arm_mod = SHIRT.modifiers['Armature']; arm_mod.show_viewport = True; ARMT, PAN, MAO = [], [], []
    for f in range(len(PANO)):
        poe_corpo(f / FPS); upd(); es_ = SHIRT.evaluated_get(bpy.context.evaluated_depsgraph_get()); ms_ = es_.to_mesh()
        ARMT.append(np.mean([ms_.vertices[i].co[:] for i in manga], 0)); es_.to_mesh_clear(); PAN.append(PANO[f][manga].mean(0)); MAO.append(W('wrist.R')[:])
    ARMT, PAN, MAO = map(np.array, (ARMT, PAN, MAO)); va = np.linalg.norm(np.diff(ARMT, axis=0), axis=1); vp = np.linalg.norm(np.diff(PAN, axis=0), axis=1)
    np.savez(os.path.join(A_OUT, 'movimento_A.npz'), ARMT=ARMT, PAN=PAN, MAO=MAO)
    fb = int(np.argmax(va[int(0.45 * FPS):int(1.40 * FPS)])) + int(0.45 * FPS)       # pico do braço (depois da rajada)
    def para(v, f0, frac=0.15):                                       # 1º quadro, depois de f0, em que a velocidade fica abaixo de frac do pico por 3 quadros
        pk = v[f0 - 3:f0 + 4].max()
        for f in range(f0, len(v) - 3):
            if (v[f:f + 3] < frac * pk).all(): return f
        return len(v)
    sb = para(va, fb); scl = para(vp, fb); lag = scl - sb; cc = {lag: sb / FPS}   # roupa assenta quantos quadros depois do corpo parar
    vm = np.linalg.norm(np.diff(MAO, axis=0), axis=1) * FPS
    thr = 0.20 * vm[int(1.66 * FPS):int(1.95 * FPS)].max(); run, best = [], []        # parada = abaixo de 20 % da velocidade do pouso final
    for f in range(int(1.20 * FPS), int(1.95 * FPS)):
        if vm[f] < thr: run.append((f + 0.5) / FPS)
        else:
            if len(run) > len(best): best = run
            run = []
    if len(run) > len(best): best = run
    jan = best; dur = (max(jan) - min(jan) + 1 / FPS) if jan else 0.0
    L = ['# Movimento — arrepio mundo A (teste automático da Seção 16)', '',
         '- Roupa atrasada: atraso da manga em relação ao corpo = **%d quadros** (corpo para em %.2f s) — %s' % (lag, cc[lag], 'PASSOU' if 2 <= lag <= 4 else 'FALHOU'),
         '- Antecipação da mão D antes de pousar no antebraço (pouso 1,95 s): mão quase parada de %.2f a %.2f s = **%.2f s** — %s' % (min(jan) if jan else 0, max(jan) if jan else 0, dur, 'PASSOU' if 0.15 <= dur <= 0.30 else 'FALHOU'),
         '- Peso no recuo: não se aplica (cena sem impacto).', '', '| quadro | t (s) | vel. corpo na manga (mm/q) | vel. manga com pano (mm/q) | vel. mão D (m/s) |', '|---|---|---|---|---|']
    L += ['| %d | %.2f | %.1f | %.1f | %.2f |' % (f, f / FPS, va[f] * 1000, vp[f] * 1000, vm[f]) for f in range(0, len(va), 5)]
    open(os.path.join(A_OUT, 'movimento_A.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[:5])); arm_mod.show_viewport = False; raise SystemExit
if os.environ.get('DIAG_PANO') and PANO is not None:
    PX = body.copy(); PX.data = body.data.copy(); sc.collection.objects.link(PX)
    for m in list(PX.modifiers):
        if m.type == 'SUBSURF' or (m.type == 'MASK' and m.name != 'Hide helpers'): PX.modifiers.remove(m)
    SHIRT.modifiers['Armature'].show_viewport = True; sub_ = SHIRT.modifiers['Subdivision']; sub_.show_viewport = False; SHIRT.modifiers['ClothOut'].show_viewport = False
    c0 = [v.co.copy() for v in SHIRT.data.vertices]
    LD = []; _fl = range(0, len(PANO), 3) if os.environ['DIAG_PANO'] == 'todos' else [int(x) for x in os.environ['DIAG_PANO'].split(',')]
    for f in _fl:
        poe_corpo(f / FPS); upd(); dg_ = bpy.context.evaluated_depsgraph_get(); ep = PX.evaluated_get(dg_); mp = ep.to_mesh()
        bvh = BVHTree.FromPolygons([PX.matrix_world @ v.co for v in mp.vertices], [tuple(p.vertices) for p in mp.polygons]); ep.to_mesh_clear()
        es_ = SHIRT.evaluated_get(dg_); ms_ = es_.to_mesh(); base = [SHIRT.matrix_world @ v.co for v in ms_.vertices]; es_.to_mesh_clear()
        def dep(p):
            loc, n, _, _ = bvh.find_nearest(p, 0.08)
            return (p - loc).dot(n) if loc is not None else 1.0
        ruim = []
        for i in range(len(base)):
            pp = SHIRT.matrix_world @ Vector(PANO[f][i]); dp_ = dep(pp)
            if dp_ < -0.001 and dp_ < dep(base[i]) - 0.001: ruim.append((dp_, i, c0[i]))
        ruim.sort(); LD.append('- %.2f s (quadro %d): %d pontos do pano mais dentro do corpo que a camiseta original%s' % (f / FPS, f, len(ruim), (' — pior %.1f mm' % (ruim[0][0] * 1000)) if ruim else ' — ok')); print(LD[-1])
    with open(os.path.join(A_OUT, 'pano_corpo_A.md'), 'w') as fh:
        fh.write('# Camiseta com pano × corpo — arrepio mundo A\n\nCompara cada ponto do pano com a camiseta original (só armature). A malha do MPFB já fica escondida dentro do corpo em algumas regiões (máscara da roupa); o critério é o pano NÃO entrar mais do que isso.\n\n' + '\n'.join(LD) + '\n\nResultado: **%s**\n' % ('PASSOU' if all(x.endswith('ok') for x in LD) else 'FALHOU'))
    raise SystemExit
def poe_pano(f):
    if PANO is None: return
    SHIRT.data.vertices.foreach_set('co', PANO[max(0, min(len(PANO) - 1, f))].ravel()); SHIRT.data.update()
for f in lista_quadros():
    t = f / FPS
    poe_corpo(t); poe_pano(f); poe_cam(t); upd()
    if CHECK:
        if f % CHECK_STEP: continue
        CK.camera(cam, [body] + ROUPA); CK.frame(f)
        RC = corpo_check(arm, [body] + ROUPA, liberado={('mao_R', 'antebraco_L'): 0.3}, tol_mm=0.3)
        LC, OKC = corpo_relatorio(RC, '%.2f s' % t); LOG.append('- %.2f s: autocolisão %s' % (t, 'ok' if OKC else 'FALHA')); print(LOG[-1])
        if not OKC: LOG += LC
        continue
    r.filepath = os.path.join(A_OUT, ('tt_%05.2f.png' % t) if TT else ('f_%04d.png' % f))
    if os.path.exists(r.filepath) and not TT: continue
    bpy.ops.render.render(write_still=True)
if CHECK:
    rel = os.path.join(A_OUT, 'check_A_%d_%d.md' % (A_F0, A_F1)); CK.report(rel, title='Contato — arrepio mundo A')
    with open(rel, 'a') as fh: fh.write('\n' + '\n'.join(LOG) + '\n')
