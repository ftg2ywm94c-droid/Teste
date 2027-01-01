# Flecha — mundo W2: personagem fixo (assets/personagem-raio-x.blend, MPFB 2, aprovado; rosto, proporções e rig intocados)
# com a camiseta branca "Raio X / Curioso" em tecido simulado (cloth com colisão no corpo e na haste) e a flecha cravada
# no ombro esquerdo. Usado pelos quadros de teste T2 (impacto, 2,15 s) e T6 (payoff, 32,70 s).
#   blender -b -P personagem_flecha.py -- <saida_dir> <T2|T6> [spp] [res_scale]
# Variáveis: NORENDER=1 (só checagens), THREADS, CLOSE=1 (zoom no contato).
import bpy, bmesh, sys, os, math, json, time
sys.stdout.reconfigure(line_buffering=True)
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
# o arquivo do personagem tem ~1,97 m; o pedido é ~1,70 m: escala UNIFORME só nesta cena (proporções e rosto intactos, arquivo intocado)
ESCALA = 1.70 / 1.975; arm.scale = (ESCALA,) * 3; arm.location = (0, 0, arm.location.z * ESCALA)
def upd(): bpy.context.view_layer.update()
def W(b, tail=False): upd(); pb = P[b]; return arm.matrix_world @ (pb.tail if tail else pb.head)
T0 = time.time()
SIMPLES = os.environ.get('SIMPLES', '1') == '1'   # decidido: proposta B   # proposta: pano livre só na barra e nas mangas; ombro/furo presos ao corpo, furo cortado onde a haste está no quadro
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
atf = body.data.attributes.new('ferida', 'FLOAT', 'POINT')
for i_, p_ in enumerate(BV): atf.data[i_].value = max(0.0, 1.0 - (p_ - E).length / 0.032) ** 1.4
mskin = body.material_slots[0].material; nts = mskin.node_tree; bs_ = next(n for n in nts.nodes if n.type == 'BSDF_PRINCIPLED')
src_ = bs_.inputs['Base Color'].links[0].from_socket
af_ = nts.nodes.new('ShaderNodeAttribute'); af_.attribute_name = 'ferida'
mf_ = nts.nodes.new('ShaderNodeMix'); mf_.data_type = 'RGBA'; mf_.clamp_factor = True
fm_ = nts.nodes.new('ShaderNodeMath'); fm_.operation = 'MULTIPLY'; fm_.inputs[1].default_value = 0.85; nts.links.new(af_.outputs['Fac'], fm_.inputs[0])
nts.links.new(fm_.outputs[0], mf_.inputs['Factor']); nts.links.new(src_, mf_.inputs['A']); mf_.inputs['B'].default_value = (0.30, 0.012, 0.016, 1)
nts.links.new(mf_.outputs['Result'], bs_.inputs['Base Color'])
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
_ord = sorted(range(len(BV)), key=lambda i: (BV[i] - E).length)
_tri = [_ord[0]]
for i in _ord[1:]:
    if len(_tri) == 1 and (BV[i] - BV[_tri[0]]).length > 0.008: _tri.append(i)
    elif len(_tri) == 2 and (BV[i] - BV[_tri[0]]).cross(BV[_tri[1]] - BV[_tri[0]]).length > 0.00006: _tri.append(i); break
arrow.parent = arm; arrow.parent_type = 'BONE'; arrow.parent_bone = 'upperarm01.L'; upd()
arrow.matrix_world = mw; upd()
SHAFT = bpy.data.objects['Flecha_haste']

# ---------------- furo rasgado na camiseta em volta da haste + fios soltos
upd(); es0 = shirt.evaluated_get(bpy.context.evaluated_depsgraph_get()); ms0 = es0.to_mesh()
SV0 = [shirt.matrix_world @ v.co for v in ms0.vertices]; es0.to_mesh_clear()
bm = bmesh.new(); bm.from_mesh(shirt.data); bm.verts.ensure_lookup_table()
perto = {e for f in bm.faces if min((SV0[v.index] - E).length for v in f.verts) < 0.045 for e in f.edges}
bmesh.ops.subdivide_edges(bm, edges=list(perto), cuts=3, use_grid_fill=True)
bm.to_mesh(shirt.data); bm.free(); print('CAMISETA: malha refinada em volta da entrada,', len(perto), 'arestas')
bm = bmesh.new(); bm.from_mesh(shirt.data)
dgs = bpy.context.evaluated_depsgraph_get()
# posição de repouso deformada pela pose base (armature): usa a malha avaliada sem subdivisão para achar as faces do furo
SUBS = shirt.modifiers.get('Subdivision') or next((m for m in shirt.modifiers if m.type == 'SUBSURF'), None)
lvs = SUBS.levels if SUBS else 0
if SUBS: SUBS.levels = 0
upd(); es = shirt.evaluated_get(bpy.context.evaluated_depsgraph_get()); ms = es.to_mesh()
SV = np.array([tuple(shirt.matrix_world @ v.co) for v in ms.vertices]); es.to_mesh_clear()
if SUBS: SUBS.levels = lvs
HOLE_OFF = Vector(json.loads(os.environ.get('HOLE_OFF', '[0,0,0]')))
def dist_axis(p):          # distância de p à reta da haste (centro do furo corrigido pelo deslize medido no quadro final)
    v = Vector(p) - (E + HOLE_OFF); return (v - ADIR * v.dot(ADIR)).length
R_HOLE = 0.0085   # a ponta de 3 lâminas (31 mm de corte) rasga o algodão num furo maior que a haste
bm.verts.ensure_lookup_table()
kill = [] if SIMPLES else [f for f in bm.faces if any(dist_axis(SV[v.index]) < R_HOLE for v in f.verts) and min((Vector(SV[v.index]) - E).length for v in f.verts) < 0.05]
bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(shirt.data); bm.free()
print('FURO: faces removidas', len(kill))

# grupo de pino do tecido (força de goal): gola/ombros firmes, borda do furo presa, barra e mangas soltas
upd(); es = shirt.evaluated_get(bpy.context.evaluated_depsgraph_get()); ms = es.to_mesh()
SV = np.array([tuple(shirt.matrix_world @ v.co) for v in ms.vertices]); es.to_mesh_clear()
pin = shirt.vertex_groups.new(name='pino')
# mancha de sangue embebendo o algodão em volta do furo (atributo por vértice, calculado antes do tecido simulado)
R_MANCHA = {'T2': 0.016, 'T6': 0.055}[MODE]
at = shirt.data.attributes.new('mancha', 'FLOAT', 'POINT')
for i, p in enumerate(SV):
    d = Vector(p) - E; dz = d.z * (0.35 if d.z < 0 else 1.3)          # escorre para baixo, quase nada para cima
    at.data[i].value = max(0.0, 1.0 - math.sqrt(d.x * d.x + d.y * d.y + dz * dz) / R_MANCHA)
zc = W('neck01').z
for i, p in enumerate(SV):
    z = p[2]; w = np.clip((z - (zc - 0.30)) / 0.25, 0, 1) * 0.55
    d = (Vector(p) - E).length; w = max(w, np.clip(1 - (d - 0.012) / 0.03, 0, 1))   # borda do furo presa ao ombro
    if z > zc - 0.06: w = 0.85 if abs(p[0]) < 0.075 else max(w, 0.6)
    if SIMPLES:      # região do furo (7 cm) presa ao corpo; o resto do tecido continua simulado
        w = max(w, float(np.clip(1 - (d - 0.05) / 0.025, 0, 1)))     # gola rígida; ombros seguem o corpo mas a colisão ainda empurra o tecido
    pin.add([i], float(w), 'REPLACE')

# ---------------- proxy de colisão do corpo (malha inteira, sem as máscaras de roupa), invisível no render
proxy = body.copy(); proxy.data = body.data.copy(); sc.collection.objects.link(proxy); proxy.name = 'CorpoColisao'
for m in list(proxy.modifiers):          # tira as máscaras de roupa e a subdivisão; MANTÉM 'Hide helpers' (a malha-ajudante do MPFB fica na altura da roupa)
    if (m.type == 'MASK' and m.name != 'Hide helpers') or m.type in ('SUBSURF', 'NODES'): proxy.modifiers.remove(m)
proxy.hide_render = True; proxy.visible_camera = False
proxy.modifiers.new('Colisao', 'COLLISION'); proxy.collision.thickness_outer = 0.004; proxy.collision.cloth_friction = 6
SHAFT.modifiers.new('Colisao', 'COLLISION'); SHAFT.collision.thickness_outer = 0.0028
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
recuo(1.0 if MODE == 'T2' else 0.4); POSE_REC = snap()      # T6: minutos depois, corpo menos torcido, olhando para a câmera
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
HT = None
if MODE == 'T2':
    _A = arrow.matrix_world.translation; _X = (arrow.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized(); _E = _A - _X * DEPTH
    _dn = Vector((0, 0, -1)); _dn = (_dn - _X * _dn.dot(_X)).normalized(); _sd = _X.cross(_dn).normalized()
    if _sd.x > 0: _sd = -_sd
    HT = _E - _X * 0.11 + (_dn * 0.8 + _sd * 0.6).normalized() * 0.115     # palma ~7,5 cm do eixo → pele da mão a ~6 cm da haste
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
        x = [math.radians(v) for v in x]; stp = math.radians(10); t_ = time.time(); bc = cost(x, tgt, want_touch); print('  1 custo = %.3f s' % (time.time() - t_))
        for it in range(160):
            imp = False
            for k in range(5):
                for sg in (1, -1):
                    y = list(x); y[k] += sg * stp; c = cost(y, tgt, want_touch)
                    if c < bc: x, bc, imp = y, c, True
            if it % 10 == 0: print('  it', it, round(bc, 4), round(time.time() - T0))
            if not imp:
                stp *= 0.6
                if stp < math.radians(0.3): break
        if best is None or bc < best[1]: best = (x, bc)
    return best
_ocultos = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_viewport]
for o in _ocultos: o.hide_viewport = True          # a busca só usa ossos: malhas fora do depsgraph = ~50x mais rápido
CADEIA_R = ['upperarm01.R', 'upperarm02.R', 'lowerarm01.R', 'lowerarm02.R', 'wrist.R']
def ik_mao(tgt, pole_off, pole_ang):
    """IK nativo (1 avaliação) da mão direita até tgt; depois grava a pose visual nos ossos e remove o IK."""
    e = bpy.data.objects.new('IKalvo', None); sc.collection.objects.link(e); e.location = tgt
    pl = bpy.data.objects.new('IKpolo', None); sc.collection.objects.link(pl); pl.location = W('upperarm02.R') + Vector(pole_off)
    c = P['wrist.R'].constraints.new('IK'); c.target = e; c.pole_target = pl; c.pole_angle = math.radians(pole_ang); c.chain_count = 5; c.use_tail = True
    upd(); M_ = {b: P[b].matrix.copy() for b in CADEIA_R}
    P['wrist.R'].constraints.remove(c); bpy.data.objects.remove(e); bpy.data.objects.remove(pl)
    for b in CADEIA_R: P[b].matrix = M_[b]; upd()
def avalia(tgt):
    pc, n = palm_c(); caps = capsula()
    pen = max(max(0.0, r + 0.004 - sd_torso(p)) for p, r in caps)
    ds = min(d_shaft(p) - r for p, r in caps)
    return (pc - tgt).length, pen, ds
if MODE == 'T2':
    print('IK mão D...', round(time.time() - T0)); base_ = snap(); melhor = None
    for po in ((-0.10, -0.40, -0.30), (-0.20, -0.35, -0.40), (0.0, -0.45, -0.35), (-0.15, -0.10, -0.45)):
        for pa in (-90, 0, 90, 180):
            for k, m in base_.items(): P[k].matrix_basis = m
            upd(); ik_mao(HT, po, pa); d_, pen, ds = avalia(HT)
            cot = W('lowerarm01.R'); sc_ = d_ * 10 + pen * 400 + max(0.0, 0.035 - ds) * 200 + abs(ds - 0.06) * 30 + max(0.0, cot.z - (E.z - 0.20)) * 6   # cotovelo baixo, junto do peito (gesto natural)
            print('  polo', po, pa, 'cotovelo z %.3f' % cot.z, 'palma→alvo %.1f mm  invade %.1f mm  folga haste %.1f mm' % (d_ * 1000, pen * 1000, ds * 1000))
            if melhor is None or sc_ < melhor[0]: melhor = (sc_, po, pa, snap(), d_, pen, ds)
    for k, m in melhor[3].items(): P[k].matrix_basis = m
    upd()
    for f_ in ('2', '3', '4', '5'):     # mão que hesita: dedos semiabertos, relaxados (não esticados apontando para a haste)
        for j, a in zip((1, 2, 3), (34, 42, 28)):
            pb = P['finger%s-%d.R' % (f_, j)]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(a + 4 * (int(f_) - 2)), 0, 0)
    upd(); print('MAO_D polo %s %d  palma→alvo %.1f mm  invade torso %.1f mm  folga mão→haste %.1f mm' % (melhor[1], melhor[2], melhor[4] * 1000, melhor[5] * 1000, melhor[6] * 1000))
if MODE == 'T6':
    # pega cuidadosa: a palma por baixo da haste, a 5 cm da pele, dedos fechando por cima até encostar (sem atravessar)
    A_ = arrow.matrix_world.translation; X_ = (arrow.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized(); E_ = A_ - X_ * DEPTH
    G = E_ - X_ * float(os.environ.get('PEGA_D', '0.085'))
    dn = Vector((0, 0, -1)); dn = (dn - X_ * dn.dot(X_)).normalized(); sd = X_.cross(dn).normalized()
    if sd.x > 0: sd = -sd                                            # lado de dentro (para o centro do corpo)
    od = (dn * 0.85 + sd * 0.5).normalized(); PALMA = G + od * float(os.environ.get('PALMA_OFF', '0.0235')); n_des = -od * float(os.environ.get('PSIGN', '-1'))
    def orienta():
        pc, n = palm_c(); f_cur = (W('finger3-1.R') - W('wrist.R')).normalized()
        q1 = n.rotation_difference(n_des); f1 = q1 @ f_cur
        best_ = None
        for sg in (1, -1):
            fd = (X_.cross(n_des) * sg).normalized()
            a_ = (f1 - n_des * f1.dot(n_des)).normalized(); ang = a_.angle(fd)
            if a_.cross(fd).dot(n_des) < 0: ang = -ang
            if best_ is None or abs(ang) < abs(best_): best_ = ang
        R = Quaternion(n_des, best_) @ q1
        pb = P['wrist.R']; Mw = arm.matrix_world @ pb.matrix; h_ = Mw.translation
        pb.matrix = arm.matrix_world.inverted() @ (Matrix.Translation(h_) @ R.to_matrix().to_4x4() @ Matrix.Translation(-h_) @ Mw); upd()
        return math.degrees(R.angle)
    print('PEGA T6...', round(time.time() - T0)); base_ = snap(); melhor = None
    for po in ((-0.10, -0.40, -0.30), (-0.20, -0.35, -0.40), (-0.15, -0.10, -0.45)):
        for pa in (-90, 180):
            for k, m in base_.items(): P[k].matrix_basis = m
            upd(); tgt = PALMA.copy()
            for it_ in range(5):
                ik_mao(tgt, po, pa); rot_ = orienta(); pc, n = palm_c(); tgt += PALMA - pc
            d_, pen, ds = avalia(PALMA); cot = W('lowerarm01.R')
            sc_ = d_ * 10 + pen * 400 + max(0.0, cot.z - (E.z - 0.15)) * 4 + rot_ / 900
            print('  polo', po, pa, 'palma→alvo %.1f mm  invade %.1f mm  giro punho %.0f°  cotovelo z %.3f' % (d_ * 1000, pen * 1000, rot_, cot.z))
            if melhor is None or sc_ < melhor[0]: melhor = (sc_, snap(), d_, pen, rot_)
    for k, m in melhor[1].items(): P[k].matrix_basis = m
    upd(); pcf, _ = palm_c(); print('PALMA folga à haste (centro−raio−10 mm): %.1f mm' % ((d_shaft(pcf) - 0.0037 - 0.010) * 1000)); print('PEGA palma→alvo %.1f mm  invade torso %.1f mm  giro punho %.0f°' % (melhor[2] * 1000, melhor[3] * 1000, melhor[4]))
    # dedos fecham em volta da haste: maior curvatura sem atravessar (bissecção por dedo)
    RF = (0.0115, 0.0105, 0.0095)      # meia-espessura do dedo + folga (medido na malha: o osso fica fora do centro do dedo)
    def folga_dedo(f_):
        g_ = 1.0
        for j, rf in zip((1, 2, 3), RF):
            for t_ in (0.5, 1.0):
                p_ = W('finger%s-%d.R' % (f_, j)).lerp(W('finger%s-%d.R' % (f_, j), tail=True), t_); g_ = min(g_, d_shaft(p_) - 0.0037 - rf)
        return g_
    def curva(f_, k):
        for j, (a0, a1) in zip((1, 2, 3), ((15, 85), (20, 100), (15, 70))):
            pb = P['finger%s-%d.R' % (f_, j)]; pb.rotation_mode = 'XYZ'; ang_ = math.radians(a0 + (a1 - a0) * k); ca_ = os.environ.get('CURL_AXIS', 'X')
            sg_ = -1 if ca_.startswith('-') else 1; ix_ = 'XYZ'.index(ca_[-1]); e_ = [0.0, 0.0, 0.0]; e_[ix_] = sg_ * ang_; pb.rotation_euler = e_
        upd()
    # fechar = girar cada falange em volta de um eixo PARALELO à haste (é assim que a mão abraça um cilindro), da base para a ponta
    def gap_seg(f_, j, rf):
        h_ = W('finger%s-%d.R' % (f_, j)); t_ = W('finger%s-%d.R' % (f_, j), tail=True)
        return min(d_shaft(h_.lerp(t_, u)) - 0.0037 - rf for u in ((0.5, 1.0, 1.35) if j == 3 else (0.5, 1.0)))   # a polpa passa da ponta do osso
    def gap_cadeia(f_, j):       # da falange j até a ponta (as de baixo acompanham o giro)
        return min(gap_seg(f_, jj, RF[jj - 1]) for jj in range(j, 4))
    SGN = {}
    for f_ in ('2', '3', '4', '5', '1'):
        for j, rf in zip((1, 2, 3), RF):
            pb = P['finger%s-%d.R' % (f_, j)]; M0 = pb.matrix_basis.copy()
            g_0 = gap_cadeia(f_, j)
            D.rot_world(arm, pb, X_, 8.0); upd(); g_p = gap_cadeia(f_, j); pb.matrix_basis = M0; upd()
            sg = 1.0 if g_p < g_0 else -1.0; SGN[(f_, j)] = sg
            if g_0 <= 0: continue
            lo, hi = 0.0, 110.0
            D.rot_world(arm, pb, X_, sg * hi); upd(); g_hi = gap_cadeia(f_, j); pb.matrix_basis = M0; upd()
            if g_hi > 0:     # não alcança: gira até o ponto mais perto
                best_t, best_g = 0.0, g_0
                for t_ in range(10, 111, 10):
                    D.rot_world(arm, pb, X_, sg * t_); upd(); g_ = gap_cadeia(f_, j); pb.matrix_basis = M0; upd()
                    if 0 <= g_ < best_g: best_t, best_g = t_, g_
                ang_ = best_t
            else:
                for _ in range(9):
                    mid = (lo + hi) / 2; D.rot_world(arm, pb, X_, sg * mid); upd(); g_ = gap_cadeia(f_, j); pb.matrix_basis = M0; upd()
                    if g_ >= 0: lo = mid
                    else: hi = mid
                ang_ = lo
            D.rot_world(arm, pb, X_, sg * ang_); upd()
        print('  dedo %s folgas %s mm' % (f_, [round(gap_seg(f_, j, rf) * 1000, 1) for j, rf in zip((1, 2, 3), RF)]))
if MODE == 'T6':
    # correção final pela MALHA real da mão (o osso não é o dedo): abre a falange que encosta demais até não atravessar
    gi_ = {g.name: g.index for g in body.vertex_groups}; gn_ = {v: k for k, v in gi_.items()}
    def gaps_malha():
        body.hide_viewport = False; upd(); eb_ = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); mb_ = eb_.to_mesh(); out_ = {}
        for v in mb_.vertices:
            gs = [g for g in v.groups if g.weight > 0.4 and gn_[g.group].endswith('.R') and (gn_[g.group].startswith('finger') or gn_[g.group].startswith('metacarpal'))]
            if not gs: continue
            nm = gn_[max(gs, key=lambda g: g.weight).group]; dd = d_shaft(body.matrix_world @ v.co) - 0.0037
            out_[nm] = min(out_.get(nm, 1.0), dd)
        eb_.to_mesh_clear(); body.hide_viewport = True; return out_
    for rnd in range(8):
        gm_ = gaps_malha(); ruim = {k: v for k, v in gm_.items() if v < 0.0003}
        print('  malha rodada %d: %s' % (rnd, {k: round(v * 1000, 1) for k, v in ruim.items()}))
        if not ruim: break
        for nm, v in ruim.items():
            if not nm.startswith('finger'): continue
            f_, j = nm[6], int(nm[8]); sg = SGN.get((f_, j), 1.0)
            D.rot_world(arm, P[nm], X_, -sg * max(2.0, math.degrees((0.0006 - v) / 0.018))); upd()
if os.environ.get('DIAG_PEGA'): sys.exit(0)
for o in _ocultos: o.hide_viewport = False
upd()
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
                kb.value = min(1.0, FACE.get(kb.name[4:], 0.0) * 1.3) * k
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

# ---------------- proposta SIMPLES: furo cortado na posição real da haste no quadro final (camiseta presa ao corpo ali)
R_CUT = 0.0064
if SIMPLES:
    SUBS3 = next((m for m in shirt.modifiers if m.type == 'SUBSURF'), None); lv3 = SUBS3.levels if SUBS3 else 0
    if SUBS3: SUBS3.levels = 0
    sc.frame_set(F_T); upd(); es3 = shirt.evaluated_get(bpy.context.evaluated_depsgraph_get()); ms3 = es3.to_mesh()
    P3 = [shirt.matrix_world @ v.co for v in ms3.vertices]; es3.to_mesh_clear()
    A3 = arrow.matrix_world.translation; X3 = (arrow.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized(); E3 = A3 - X3 * DEPTH
    def r3(p): v = p - A3; return (v - X3 * v.dot(X3)).length
    bm = bmesh.new(); bm.from_mesh(shirt.data); bm.verts.ensure_lookup_table()
    oid = bm.verts.layers.int.new('oid')
    for v in bm.verts: v[oid] = v.index          # índice original (o delete renumera os vértices)
    kill = [f for f in bm.faces if any(r3(P3[v.index]) < R_CUT for v in f.verts) and min((P3[v.index] - E3).length for v in f.verts) < 0.03]
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.verts.ensure_lookup_table()
    imat = shirt.matrix_world.inverted().to_3x3()
    for v in bm.verts:
        if not v.is_boundary: continue
        p = P3[v[oid]]
        if (p - E3).length > 0.03: continue
        vv = p - A3; t_ = vv.dot(X3); rad = vv - X3 * t_
        alvo = A3 + X3 * t_ + rad.normalized() * (R_CUT + 0.0004 * math.sin(7 * math.atan2(rad.z, rad.x)))   # borda rasgada levemente irregular
        v.co += imat @ (alvo - p)
    bm.verts.layers.int.remove(oid); bm.to_mesh(shirt.data); bm.free()
    if SUBS3: SUBS3.levels = lv3
    print('FURO (SIMPLES, no quadro final): faces removidas', len(kill)); sc.frame_set(1); upd()

# ---------------- tecido simulado
order = [m.name for m in shirt.modifiers]
bpy.context.view_layer.objects.active = shirt
fol = shirt.modifiers.new('Folga', 'DISPLACE'); fol.strength = 0.005; fol.mid_level = 0.0; fol.direction = 'NORMAL'   # camiseta folgada 5 mm sobre a pele (tecido real não cola)
while shirt.modifiers.find('Folga') > shirt.modifiers.find('Armature') + 1: bpy.ops.object.modifier_move_up(modifier='Folga')
cl = shirt.modifiers.new('Tecido', 'CLOTH')
while shirt.modifiers.find('Tecido') > shirt.modifiers.find('Folga') + 1: bpy.ops.object.modifier_move_up(modifier='Tecido')
cs = cl.settings; cs.quality = 8; cs.mass = 0.15; cs.tension_stiffness = 15; cs.compression_stiffness = 15; cs.shear_stiffness = 5; cs.bending_stiffness = 0.05
cs.air_damping = 1.0; cs.vertex_group_mass = 'pino'; cs.pin_stiffness = 0.6
cc = cl.collision_settings; cc.distance_min = 0.0035; cc.use_self_collision = False; cc.collision_quality = 6
cl.point_cache.frame_start = 1; cl.point_cache.frame_end = F_T
t0 = time.time()
for f in range(1, F_T + 1):
    sc.frame_set(f)
    if f % 10 == 0: print('  tecido quadro', f, round(time.time() - t0))
TCLOTH = (time.time() - t0) / F_T
print('TECIDO: %.2f s por quadro de simulação (%d quadros)' % (TCLOTH, F_T))
sc.frame_set(F_T); upd()

# ---------------- sangue contido: anel fino em volta da haste na pele + filete curto escorrendo (gravidade)
mbl = bpy.data.materials.new('Sangue'); mbl.use_nodes = True; bb = mbl.node_tree.nodes['Principled BSDF']
bb.inputs['Base Color'].default_value = (0.16, 0.0009, 0.0018, 1); bb.inputs['Roughness'].default_value = 0.16; bb.inputs['Coat Weight'].default_value = 0.25; bb.inputs['Coat Roughness'].default_value = 0.08; bb.inputs['Specular IOR Level'].default_value = 0.35
bb.inputs['Subsurface Weight'].default_value = 0.5; bb.inputs['Subsurface Radius'].default_value = (0.003, 0.0004, 0.0002)
ax = (arrow.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized(); E_now = arrow.matrix_world.translation - ax * DEPTH
bm = bmesh.new()
bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=0.0068 if SIMPLES else 0.0072)
for v in bm.verts: v.co.z += 0.0
mpo = mbl.copy(); mpo.name = 'SanguePoca'; bp_ = mpo.node_tree.nodes['Principled BSDF']
bp_.inputs['Base Color'].default_value = (0.34, 0.002, 0.004, 1); bp_.inputs['Subsurface Weight'].default_value = 0.7; bp_.inputs['Subsurface Radius'].default_value = (0.004, 0.0003, 0.0002)
blood = F._obj('SangueAnel', bm, [mpo]); blood.matrix_world = Matrix.Translation(E_now) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4()
sw = blood.modifiers.new('Cola', 'SHRINKWRAP'); sw.target = body; sw.wrap_method = 'PROJECT'; sw.use_negative_direction = True; sw.use_project_z = True; sw.offset = 0.0004
_sb = blood.modifiers.new('Esp', 'SOLIDIFY'); _sb.thickness = 0.0034; _sb.offset = -1.0
blood.modifiers.new('Liso', 'SUBSURF').levels = 2      # poça de sangue abaulada enchendo o furo até a borda do tecido
# menisco: sangue abraçando a haste na boca do ferimento (não toca o metal: 0,1 mm de folga)
bpy.ops.mesh.primitive_torus_add(major_radius=0.0037 + 0.00045 + 0.00105, minor_radius=0.00105, major_segments=64, minor_segments=16)
tor = bpy.context.active_object; tor.name = 'SangueMenisco'; tor.data.materials.append(mpo)
tor.matrix_world = Matrix.Translation(E_now - ax * 0.0028) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, 2.6, 1))
tx_ = bpy.data.textures.new('SangueIrreg', 'CLOUDS'); tx_.noise_scale = 0.004
dsp_ = tor.modifiers.new('Irregular', 'DISPLACE'); dsp_.texture = tx_; dsp_.strength = 0.0003; dsp_.mid_level = 0.5; dsp_.texture_coords = 'GLOBAL'
tor.modifiers.new('Liso', 'SUBSURF').levels = 1
bpy.ops.object.shade_smooth()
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
# filete que transbordou pela borda de baixo do furo e escorre por cima do algodão (gravidade), terminando numa gota
bm = bmesh.new(); vs = []
for k in range(14):
    u = k / 13; p = E_now - ax * 0.007 + Vector((0.0012 * math.sin(u * 4.0), 0, -(R_CUT + 0.0005) - 0.024 * u))
    w_ = 0.0013 * (1 - 0.35 * u) + 0.0011 * max(0.0, (u - 0.82) / 0.18)
    vs += [bm.verts.new(p + Vector((-w_, 0, 0))), bm.verts.new(p + Vector((w_, 0, 0)))]
for k in range(13): bm.faces.new((vs[2 * k], vs[2 * k + 1], vs[2 * k + 3], vs[2 * k + 2]))
escorre = F._obj('SangueEscorre', bm, [mbl])
sw = escorre.modifiers.new('Cola', 'SHRINKWRAP'); sw.target = shirt; sw.wrap_method = 'NEAREST_SURFACEPOINT'; sw.offset = -0.0013   # normais da camiseta apontam para dentro aqui: offset negativo = para fora
_so = escorre.modifiers.new('Esp', 'SOLIDIFY'); _so.thickness = 0.0011; _so.offset = 0.0
escorre.modifiers.new('Liso', 'SUBSURF').levels = 2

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
# mancha de sangue embebendo o algodão em volta do furo (cresce e escorre para baixo com o tempo)
an = N.new('ShaderNodeAttribute'); an.attribute_name = 'mancha'
nzb = N.new('ShaderNodeTexNoise'); nzb.inputs['Scale'].default_value = 70; nzb.inputs['Detail'].default_value = 8; L(tc.outputs['Object'], nzb.inputs['Vector'])
ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.45; ad.inputs[2].default_value = -0.225; L(nzb.outputs['Fac'], ad.inputs[0])
gm = N.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; gm.use_clamp = True; gm.inputs[1].default_value = 6.0; L(an.outputs['Fac'], gm.inputs[0])
ad2 = N.new('ShaderNodeMath'); ad2.operation = 'MULTIPLY'; L(ad.outputs[0], ad2.inputs[0]); L(gm.outputs[0], ad2.inputs[1])
sm = N.new('ShaderNodeMath'); sm.operation = 'ADD'; L(an.outputs['Fac'], sm.inputs[0]); L(ad2.outputs[0], sm.inputs[1])
fb = N.new('ShaderNodeMapRange'); fb.inputs['From Min'].default_value = 0.05; fb.inputs['From Max'].default_value = 0.16; L(sm.outputs[0], fb.inputs['Value'])
def _mr(src, a0, a1, b0=0.0, b1=1.0):
    n_ = N.new('ShaderNodeMapRange'); n_.inputs['From Min'].default_value = a0; n_.inputs['From Max'].default_value = a1
    n_.inputs['To Min'].default_value = b0; n_.inputs['To Max'].default_value = b1; L(src, n_.inputs['Value']); return n_.outputs['Result']
def _mixc(fac, A, B):
    n_ = N.new('ShaderNodeMix'); n_.data_type = 'RGBA'; L(fac, n_.inputs['Factor'])
    for k_, v_ in (('A', A), ('B', B)):
        if isinstance(v_, tuple): n_.inputs[k_].default_value = v_
        else: L(v_, n_.inputs[k_])
    return n_.outputs['Result']
nzc = N.new('ShaderNodeTexNoise'); nzc.inputs['Scale'].default_value = 420; nzc.inputs['Detail'].default_value = 4; L(tc.outputs['Object'], nzc.inputs['Vector'])
halo = _mr(sm.outputs[0], -0.01, 0.06)                                    # sangue diluído que a trama puxou para fora da mancha
molhado = _mr(an.outputs['Fac'], 0.30, 0.85)                              # centro ainda encharcado, perto do furo
borda = N.new('ShaderNodeMath'); borda.operation = 'MULTIPLY'; L(fb.outputs['Result'], borda.inputs[0]); inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
L(fb.outputs['Result'], inv.inputs[1]); L(inv.outputs[0], borda.inputs[1])  # fb*(1-fb): anel de secagem na borda
cor_s = _mixc(an.outputs['Fac'], (0.135, 0.0009, 0.0018, 1), (0.045, 0.0003, 0.0006, 1))          # carmim vivo na borda → mais fundo no centro
cor_s = _mixc(_mr(nzc.outputs['Fac'], 0.3, 0.7, 0.0, 0.55), cor_s, (0.028, 0.0002, 0.0004, 1))  # fibras que absorveram mais
cor_s = _mixc(_mr(borda.outputs[0], 0.0, 0.25, 0.0, 0.55), cor_s, (0.12, 0.002, 0.003, 1))   # anel de secagem mais escuro
base_h = _mixc(_mr(halo, 0.0, 1.0, 0.0, 0.40), mixc.outputs['Result'], (0.42, 0.04, 0.045, 1))
L(_mixc(fb.outputs['Result'], base_h, cor_s), bsdf.inputs['Base Color'])
rb = N.new('ShaderNodeMix'); rb.data_type = 'FLOAT'; L(fb.outputs['Result'], rb.inputs['Factor']); L(rr.outputs['Result'], rb.inputs['A']); rb.inputs['B'].default_value = 0.48
rw = N.new('ShaderNodeMix'); rw.data_type = 'FLOAT'; L(molhado, rw.inputs['Factor']); L(rb.outputs['Result'], rw.inputs['A']); rw.inputs['B'].default_value = 0.28
L(rw.outputs['Result'], bsdf.inputs['Roughness'])
cw = N.new('ShaderNodeMath'); cw.operation = 'MULTIPLY'; cw.inputs[1].default_value = 0.18; L(molhado, cw.inputs[0]); L(cw.outputs[0], bsdf.inputs['Coat Weight'])
bsdf.inputs['Coat Roughness'].default_value = 0.10
sst = N.new('ShaderNodeMath'); sst.operation = 'MULTIPLY'; sst.use_clamp = True; inv2 = _mr(fb.outputs['Result'], 0.0, 1.0, 1.0, 0.0)
L(inv2, sst.inputs[0]); sst.inputs[1].default_value = 0.08; L(sst.outputs[0], bsdf.inputs['Subsurface Weight'])      # algodão encharcado não espalha luz branca
shw = N.new('ShaderNodeMath'); shw.operation = 'MULTIPLY'; L(inv2, shw.inputs[0]); shw.inputs[1].default_value = 0.075; L(shw.outputs[0], bsdf.inputs['Sheen Weight'])
# fios soltos na borda do furo (algodão), 8 fiapos curtos
mfio = bpy.data.materials.new('Fio'); mfio.use_nodes = True; mfio.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.85, 0.85, 0.83, 1)
mfio.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
cu = bpy.data.curves.new('Fiapos', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.00011; cu.bevel_resolution = 2
side = ax.cross(Vector((0, 0, 1))).normalized(); up_ = side.cross(ax).normalized()
rng = np.random.default_rng(7)
BORDA = []
if SIMPLES:
    sc.frame_set(F_T); es4 = shirt.evaluated_get(bpy.context.evaluated_depsgraph_get()); ms4 = es4.to_mesh()
    A4 = arrow.matrix_world.translation
    for v in ms4.vertices:
        p = shirt.matrix_world @ v.co; vv = p - A4; rr4 = (vv - ax * vv.dot(ax)).length
        if rr4 < R_CUT + 0.0022 and (p - E_now).length < 0.025: BORDA.append(p.copy())
    es4.to_mesh_clear()
for k in range(8):
    a = 2 * math.pi * k / 8 + rng.uniform(-0.3, 0.3); rdir = side * math.cos(a) + up_ * math.sin(a)
    p0 = E_now - ax * 0.0035 + rdir * (R_HOLE + 0.0005)
    if BORDA:
        p0 = min(BORDA, key=lambda q: -((q - E_now) - ax * (q - E_now).dot(ax)).normalized().dot(rdir))
        rr_ = (p0 - E_now) - ax * (p0 - E_now).dot(ax); rdir = rr_.normalized()
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    for j, bp in enumerate(sp.bezier_points):
        q = p0 + rdir * (0.0011 * j) - ax * (0.0004 * j) + Vector((0, 0, -0.00025 * j * j))
        sc.frame_set(F_T); A0 = arrow.matrix_world.translation; AX = (arrow.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
        v_ = q - A0; rad = v_ - AX * v_.dot(AX)
        if rad.length < 0.0037 + 0.0012: q = A0 + AX * v_.dot(AX) + rad.normalized() * (0.0037 + 0.0012)   # fiapo nunca entra na haste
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
if CLOSE and MODE == 'T6':   # zoom na pega: dedos × haste × furo, sem a mão tapar a câmera
    tgc = E_now.lerp(G, 0.45)          # mesmo eixo do plano médio (3/4 pela esquerda), aproximado: furo, mancha e dedos na haste
    look(tgc + Vector((0.55, -0.45, 0.70)).normalized() * 0.36, tgc, 55, 5.6, tgc)   # de cima: a haste sai do punho fechado e entra no furo
elif CLOSE:   # zoom no contato: furo da camiseta × haste × pele
    look(E_now + Vector((0.10, -0.16, 0.05)), E_now, 85, 8.0, E_now)
elif MODE == 'T2':
    tg = HEAD.lerp(E_now, 0.55) + Vector((0, 0, -0.02))
    look(tg + Vector((0.86, -0.58, 0.04)), tg, 50, 4.0, E_now.lerp(HEAD, 0.4))   # 3/4 de perfil pelo lado esquerdo: a haste sai para a esquerda do quadro, abaixo do rosto
else:
    tg = HEAD.lerp(E_now, 0.62) + Vector((0, 0, -0.07))
    look(tg + Vector((0.80, -0.78, 0.03)) * 0.97, tg, 45, 4.5, E_now.lerp(HEAD, 0.45))   # 3/4 pelo lado esquerdo, cintura para cima: a haste lê de lado
lf = bpy.data.lights.new('LuzFerida', 'AREA'); lf.size = 0.015; lf.energy = 0.15 if MODE == 'T2' else 0.0; lf.color = (1.0, 0.92, 0.85)
lfo = bpy.data.objects.new('LuzFerida', lf); sc.collection.objects.link(lfo); lfo.visible_camera = False; lfo.location = E_now - ax * 0.055 + Vector((0.012, 0, 0.022))
lfo.rotation_euler = (E_now - lfo.location).to_track_quat('-Z', 'Y').to_euler()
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
CK.pair('sangue escorrendo × camiseta', escorre, [shirt])
CK.pair('menisco de sangue × haste', tor, [SHAFT])
hand_obs = [body]
CK.camera(cam, [body, shirt, SUIT, SHAFT]); CK.frame(F_T)
ok_ck = CK.report(os.path.join(OUT, 'contato_%s.md' % TAG), 'Contato — %s (tecido, haste, câmera)' % TAG)
# diagnóstico: onde a camiseta fica dentro do proxy (quadro F_T e quadro 1)
def _diag(fr):
    sc.frame_set(fr); dg_ = bpy.context.evaluated_depsgraph_get()
    ep = proxy.evaluated_get(dg_); mp_ = ep.to_mesh(); bvp = BVHTree.FromPolygons([proxy.matrix_world @ v.co for v in mp_.vertices], [tuple(p.vertices) for p in mp_.polygons]); ep.to_mesh_clear()
    es_ = shirt.evaluated_get(dg_); ms_ = es_.to_mesh(); pts = [shirt.matrix_world @ v.co for v in ms_.vertices]; es_.to_mesh_clear()
    ruins = []
    for i, p in enumerate(pts):
        loc, n, _, d = bvp.find_nearest(p, 0.05)
        if loc is not None and (p - loc).dot(n) < -0.0003: ruins.append(((p - loc).dot(n), i, p))
    ruins.sort(); print('DIAG quadro', fr, 'vértices dentro:', len(ruins))
    for dd, i, p in ruins[:8]:
        w = SV_PIN[i]; print('   %.1f mm  v%d  (%.3f, %.3f, %.3f)  pino %.2f' % (dd * 1000, i, p.x, p.y, p.z, w))
SV_PIN = {}
for v in shirt.data.vertices:
    SV_PIN[v.index] = next((g.weight for g in v.groups if g.group == pin.index), 0.0)
_diag(1); _diag(F_T)
if MODE == 'T2': _diag(65)
# deslize do furo em relação à haste no quadro final (para centrar o furo): média da borda do furo × eixo da haste
sc.frame_set(F_T); dg_ = bpy.context.evaluated_depsgraph_get(); es_ = shirt.evaluated_get(dg_); ms_ = es_.to_mesh()
A0 = arrow.matrix_world.translation; AX = (arrow.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
borda = [shirt.matrix_world @ v.co for v in ms_.vertices if (shirt.matrix_world @ v.co - E_now).length < 0.016]
if borda:
    c_ = sum(borda, Vector()) / len(borda); vv = c_ - A0; drift = vv - AX * vv.dot(AX)
    print('DESLIZE furo × haste: %.1f mm  vetor %s' % (drift.length * 1000, [round(x, 4) for x in drift]))
for v in ms_.vertices:
    p = shirt.matrix_world @ v.co; vv = p - A0; t_ = vv.dot(AX); rr_ = (vv - AX * t_).length
    if rr_ < 0.0037 + 0.0003 and -0.75 < t_ < 0.0: print('  CAMISETA NA HASTE v%d raio %.2f mm  ao longo %.1f mm  da entrada %.1f mm' % (v.index, rr_ * 1000, t_ * 1000, (p - E_now).length * 1000))
_bd = []
for v in ms_.vertices:
    p = shirt.matrix_world @ v.co; vv = p - E_now; t_ = vv.dot(AX); rr_ = (vv - AX * t_).length
    if rr_ < 0.012 and abs(t_) < 0.02: _bd.append((rr_, t_))
_bd.sort(); print('BORDA FURO (raio mm, ao longo mm a partir da pele):', [(round(a * 1000, 1), round(b * 1000, 1)) for a, b in _bd[:10]])
es_.to_mesh_clear()
# menisco × camiseta: a camiseta é uma lâmina aberta (sem dentro/fora), então o teste é interseção real de triângulos (BVH overlap)
def _bvh(o):
    e_ = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m_ = e_.to_mesh()
    t_ = BVHTree.FromPolygons([o.matrix_world @ v.co for v in m_.vertices], [tuple(p.vertices) for p in m_.polygons]); e_.to_mesh_clear(); return t_
_ov = _bvh(tor).overlap(_bvh(shirt))
MEN_OK = len(_ov) == 0
print('MENISCO × CAMISETA: %d triângulos se cruzando -> %s' % (len(_ov), 'PASSOU' if MEN_OK else 'FALHOU'))
with open(os.path.join(OUT, 'contato_%s.md' % TAG), 'a') as fh_:
    fh_.write('\n- Menisco de sangue × camiseta (interseção de triângulos, lâmina aberta): **%d** cruzamentos — %s\n' % (len(_ov), 'PASSOU' if MEN_OK else 'FALHOU'))
ROUPA = [shirt, SUIT] + [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm and o.name.startswith('Human.shoes')]
RC = corpo_check(arm, [body] + ROUPA, tol_mm=0.3)
LC, OKC = corpo_relatorio(RC, '%s (quadro %d)' % (TAG, F_T)); print('\n'.join(LC))
# folga mão D × haste (não pode tocar no T2)
dg = bpy.context.evaluated_depsgraph_get(); eb = body.evaluated_get(dg); mb = eb.to_mesh()
gi = {g.name: g.index for g in body.vertex_groups}
hand_idx = {gi[n] for n in gi if n.endswith('.R') and (n.startswith('finger') or n.startswith('wrist') or n.startswith('metacarpal'))}
co = [body.matrix_world @ v.co for v in mb.vertices if any(g.group in hand_idx and g.weight > 0.4 for g in v.groups)]
gapH = min(d_shaft(p) for p in co) - 0.0037
_gn = {g.index: g.name for g in body.vertex_groups}; _pior = {}
for v in mb.vertices:
    gs = [g for g in v.groups if g.group in hand_idx and g.weight > 0.4]
    if not gs: continue
    p = body.matrix_world @ v.co; dd = d_shaft(p) - 0.0037
    if dd < 0.001:
        nm = _gn[max(gs, key=lambda g: g.weight).group]; _pior[nm] = min(_pior.get(nm, 1), dd)
print('MAO PIORES GRUPOS (mm):', {k: round(v * 1000, 1) for k, v in sorted(_pior.items(), key=lambda kv: kv[1])})
eb.to_mesh_clear()
if MODE == 'T6':
    OK_MAO = -0.0003 <= gapH <= 0.0030
    LC += ['', '- Mão direita × haste (pele da mão até a superfície da haste): **%.1f mm** — %s' % (gapH * 1000, 'segura encostando, sem atravessar: PASSOU' if OK_MAO else ('ATRAVESSA: FALHOU' if gapH < -0.0003 else 'não encosta: FALHOU'))]
else:
    LC += ['', '- Folga mão direita × haste: **%.1f mm** (%s)' % (gapH * 1000, 'não toca, como pede o beat' if gapH > 0.02 else 'perto demais')]
LC += ['- Tecido simulado: %.2f s por quadro de simulação; pino na gola/ombros e na borda do furo, barra e mangas livres' % TCLOTH]
open(os.path.join(OUT, 'contato_%s.md' % TAG), 'a').write('\n' + '\n'.join(LC) + '\n')
print('TEMPO preparo %.0f s' % (time.time() - T0))
if os.environ.get('NORENDER'): sys.exit(0)
t0 = time.time(); r.filepath = os.path.join(OUT, '%s.png' % TAG); bpy.ops.render.render(write_still=True)
print('OK %s render %.0f s' % (TAG, time.time() - t0))
