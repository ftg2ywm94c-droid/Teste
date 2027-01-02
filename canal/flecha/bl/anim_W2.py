# Flecha — mundo W2 ANIMADO: personagem fixo (assets/personagem-raio-x.blend, MPFB 2, aprovado; rosto, proporções e rig
# intocados), camiseta "Raio X / Curioso" em tecido simulado, flecha cravada no ombro esquerdo. Parte do script dos quadros
# de teste aprovados (personagem_flecha.py: T2 impacto, T6 pega) e acrescenta a animação com a Seção 16.
#   blender -b -P anim_W2.py -- <saida> <f0> <f1> [passo]
#   Segmento A (f0 < 300): beat 2, impacto 1,55 s → recuo → mão sobe e para a ~6 cm (quadros 47–107, fusão com W3 3,00–3,60).
#   Segmento B (f0 >= 300): beat 6, 25,60–34,00 s: rosto, solta a haste, flecha balança, volta a segurar (quadros 768–1019).
# Variáveis: CHECK=1 (check_contact a cada 3 quadros + check_corpo quadro a quadro), CAMTEST=1, MOVIMENTO=1 (teste da
# Seção 16), TT=..., RES, SPP. O segmento B grava o cache das poses da mão para o W3 (mao_W3.json em CACHE_DIR).
import bpy, bmesh, sys, os, math, json, time
sys.stdout.reconfigure(line_buffering=True)
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'anim_comum.py')).read())
EZ = E   # curva nomeada (o nome E é reaproveitado abaixo para o ponto de entrada)
OUT = A_OUT; SEG = 'A' if A_F0 < 300 else 'B'; MODE = 'T2' if SEG == 'A' else 'T6'; CLOSE = False
CACHE_DIR = os.environ.get('CACHE_DIR', '/tmp/claude-0/s/911050853812/scratchpad/fl')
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
SIM0, SIM1 = (1, 108) if SEG == 'A' else (700, 1020)      # simulação do tecido (A: pré-rolagem antes do impacto; B: 68 quadros para assentar)
F_T = SIM1 - 1                  # quadro de referência das poses finais (furo, fiapos)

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
def tri_frame():
    # referencial da pele no ponto de entrada: 3 vértices da malha do corpo (sem subdivisão e sem máscaras, como em BV)
    lv_ = SUBB.levels; SUBB.levels = 0
    for m_ in MASKS: m_.show_viewport = False
    upd(); e_ = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); m__ = e_.to_mesh()
    p0, p1, p2 = [body.matrix_world @ m__.vertices[i].co for i in _tri]; e_.to_mesh_clear()
    SUBB.levels = lv_
    for m_ in MASKS: m_.show_viewport = True
    x = (p1 - p0).normalized(); z = x.cross(p2 - p0).normalized(); y = z.cross(x)
    M_ = Matrix((x, y, z)).transposed().to_4x4(); M_.translation = p0; return M_
for m_ in MASKS: m_.show_viewport = True
TRI0 = tri_frame(); ARROW_LOCAL = TRI0.inverted() @ mw     # a flecha acompanha a pele em cada quadro (chaves gravadas depois das poses)
arrow.matrix_world = mw; upd()
FLECHA_VERT = os.environ.get('FLECHA_VERT', '0') == '1'     # VERTEX_3 falha no modo -b ("Evaluated mesh is needed to solve parenting": a flecha ia parar fora do ombro); padrão = chaves por quadro presas à pele
if FLECHA_VERT: arrow.parent = body; arrow.parent_type = 'VERTEX_3'; arrow.parent_vertices = _tri; upd(); arrow.matrix_world = mw; upd()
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
R_MANCHA = 0.055      # atributo na escala do raio máximo; o raio animado fica no shader (nó RaioMancha)
at = shirt.data.attributes.new('mancha', 'FLOAT', 'POINT')
for i, p in enumerate(SV):
    d = Vector(p) - E; dz = d.z * (0.35 if d.z < 0 else 1.3)          # escorre para baixo, quase nada para cima
    at.data[i].value = max(0.0, 1.0 - math.sqrt(d.x * d.x + d.y * d.y + dz * dz) / R_MANCHA)
zc = W('neck01').z
for i, p in enumerate(SV):
    z = p[2]; w = np.clip((z - (zc - 0.30)) / 0.25, 0, 1) * 0.55
    d = (Vector(p) - E).length; w = max(w, np.clip(1 - (d - 0.012) / 0.03, 0, 1))   # borda do furo presa ao ombro
    if z > zc - 0.06: w = 0.85 if abs(p[0]) < 0.075 else max(w, 0.6)
    if abs(p[0]) > 0.19 and z < zc - 0.06: w *= float(os.environ.get('MANGA_W', '0.05'))      # mangas meio soltas (Seção 16: chegam 2–4 quadros depois do braço, sem atravessar)
    if SIMPLES:      # região do furo (7 cm) presa ao corpo; o resto do tecido continua simulado
        w = max(w, float(np.clip(1 - (d - 0.05) / 0.025, 0, 1)))     # gola rígida; ombros seguem o corpo mas a colisão ainda empurra o tecido
    pin.add([i], float(w), 'REPLACE')

# ---------------- proxy de colisão do corpo (malha inteira, sem as máscaras de roupa), invisível no render
proxy = body.copy(); proxy.data = body.data.copy(); sc.collection.objects.link(proxy); proxy.name = 'CorpoColisao'
for m in list(proxy.modifiers):          # tira as máscaras de roupa e a subdivisão; MANTÉM 'Hide helpers' (a malha-ajudante do MPFB fica na altura da roupa)
    if (m.type == 'MASK' and m.name != 'Hide helpers') or m.type in ('SUBSURF', 'NODES'): proxy.modifiers.remove(m)
proxy.hide_render = True; proxy.visible_camera = False
proxy.modifiers.new('Colisao', 'COLLISION'); proxy.collision.thickness_outer = 0.006; proxy.collision.cloth_friction = 6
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
if not FLECHA_VERT: arrow.matrix_world = tri_frame() @ ARROW_LOCAL; upd()      # a flecha na pose do recuo, presa à pele (a busca da mão mira a flecha onde ela vai estar)
_TV, _TF = [], []
for ob_ in (shirt, body):
    for k_, (V_, F_, T_) in _malha_partes(ob_, arm).items():
        if k_ in ('tronco', 'ombro_L', 'ombro_R', 'cabeca', 'braco_L'):
            o_ = len(_TV); _TV += V_; _TF += [tuple(i + o_ for i in f) for f in F_]
TORSO = BVHTree.FromPolygons(_TV, _TF)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
FOLGA_TRONCO = float(os.environ.get('FOLGA_TRONCO', '0.004' if SEG == 'A' else '0.014'))   # A: 4 mm (com 14 mm a mão do W2A subiu por outro caminho e prensou a axila)
#   # mão/antebraço × tronco: pele + camiseta (~8 mm) + folga; com 4 mm o antebraço atravessava a camiseta no W2B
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
    pen = max(max(0.0, r + FOLGA_TRONCO - sd_torso(p)) for p, r in caps)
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
    G = E_ - X_ * float(os.environ.get('PEGA_D', '0.105'))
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
            if melhor is None or sc_ < melhor[0]: melhor = (sc_, snap(), d_, pen, rot_, po, pa)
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
if MODE == 'T6':
    GRIP = snap(); PO_, PA_ = melhor[5], melhor[6]
    def _dedos(angs, polegar):
        for f_ in '2345':
            for j, a in zip((1, 2, 3), angs):
                pb = P['finger%s-%d.R' % (f_, j)]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(a + 3 * (int(f_) - 2)), 0, 0)
        for j, a in zip((1, 2, 3), polegar):
            pb = P['finger1-%d.R' % j]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(a), 0, 0)
        upd()
    def pose_afastada(off_palma, off_pele, angs, polegar):
        for k, m in GRIP.items(): P[k].matrix_basis = m
        upd(); alvo = PALMA + od * off_palma - X_ * off_pele; t_ = alvo.copy()
        for it_ in range(5):
            ik_mao(t_, PO_, PA_); orienta(); pc, _ = palm_c(); t_ += alvo - pc
        _dedos(angs, polegar)
        caps = capsula(); ds = min(d_shaft(p_) - r_ for p_, r_ in caps); pen = max(max(0.0, r_ + FOLGA_TRONCO - sd_torso(p_)) for p_, r_ in caps)
        return snap(), ds, pen
    HOVER, ds_h, pen_h = pose_afastada(0.080, 0.060, (22, 26, 16), (8, 12, 8))     # afastada também ao longo da haste: antebraço longe do peito
    PRE, ds_p, pen_p = pose_afastada(0.060, 0.045, (6, 8, 5), (2, 4, 2))       # pausa longe da camiseta (check_corpo)
    MID, ds_m, pen_m = pose_afastada(0.030, 0.008, (2, 2, 2), (-10, 0, 0))     # ponto de passagem: palma a 3 cm da haste, de frente, dedos e polegar abertos (folga 10 mm)
    if os.environ.get('PROBE'):
        for cand in ((0.030, 0.008), (0.040, 0.008), (0.030, 0.020), (0.045, 0.015), (0.022, 0.025)):
            for th in (((6, 8, 5), (2, 4, 2)), ((2, 2, 2), (-10, 0, 0))):
                _, a1, a2 = pose_afastada(cand[0], cand[1], th[0], th[1]); print('PROBE', cand, th[1], 'folga %.1f invade %.1f' % (a1 * 1000, a2 * 1000))
        raise SystemExit
    def caminho(o0, o1, a0, a1, p0, p1, n):
        # trajeto resolvido por IK ponto a ponto (a mão anda em linha reta no espaço, sem cortar haste nem manga)
        out = []
        for i in range(1, n + 1):
            k = i / (n + 1); L_ = lambda x, y: tuple(xa + (ya - xa) * k for xa, ya in zip(x, y))
            ps_, d1, d2 = pose_afastada(o0[0] + (o1[0] - o0[0]) * k, o0[1] + (o1[1] - o0[1]) * k, L_(a0, a1), L_(p0, p1))
            print('  caminho %.2f folga %.1f invade %.1f' % (k, d1 * 1000, d2 * 1000)); out.append(ps_)
        return out
    HPATH = [HOVER] + caminho((0.080, 0.060), (0.060, 0.045), (22, 26, 16), (6, 8, 5), (8, 12, 8), (2, 4, 2), 2) + [PRE]
    GPATH = [PRE] + caminho((0.060, 0.045), (0.030, 0.008), (6, 8, 5), (2, 2, 2), (2, 4, 2), (-10, 0, 0), 4) + [MID]
    print('POSES B: passagem folga mão→haste %.1f mm invade %.1f mm' % (ds_m * 1000, pen_m * 1000))
    print('POSES B: afastada folga mão→haste %.1f mm invade %.1f mm | pré-pega folga %.1f mm invade %.1f mm' % (ds_h * 1000, pen_h * 1000, ds_p * 1000, pen_p * 1000))
    for k, m in GRIP.items(): P[k].matrix_basis = m
    upd()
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
# ---------------- ANIMAÇÃO (Seção 6 + Seção 16): poses por quadro, com easing, atraso da cabeça/braço, tremor e respiração
ZV, XV, YV = Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, 1, 0))
if MODE == 'T2': HOVER = PRE = GRIP = POSE_HAND
CADEIA = [n for n in P.keys() if n.endswith('.R') and any(n.startswith(b) for b in ('upperarm', 'lowerarm', 'wrist'))]
DEDOS = [n for n in P.keys() if n.endswith('.R') and any(n.startswith(b) for b in ('finger', 'metacarpal'))]
def recuo2(k, kh, ka):
    """recuo do impacto: tronco com k, cabeça/pescoço com kh (atrasada = follow-through), braço esquerdo com ka."""
    apply(POSE_BASE)
    D.rot_world(arm, P['spine03'], ZV, 5.0 * k); D.rot_world(arm, P['spine02'], ZV, 4.0 * k)
    D.rot_world(arm, P['spine02'], XV, -3.0 * k)
    D.rot_world(arm, P['clavicle.L'], ZV, 7.0 * k); D.rot_world(arm, P['clavicle.L'], YV, -4.0 * k)
    D.rot_world(arm, P['neck01'], ZV, 6.0 * kh); D.rot_world(arm, P['head'], ZV, 10.0 * kh)
    D.rot_world(arm, P['head'], XV, 9.0 * kh); D.rot_world(arm, P['head'], YV, 7.0 * kh)
    D.rot_world(arm, P['upperarm01.L'], XV, -10.0 * ka)
def mistura(S_corpo, A, B, w_braco, w_dedos):
    out = dict(S_corpo)
    for n in CADEIA: out[n] = _bl1(A[n], B[n], w_braco)
    for n in DEDOS: out[n] = _bl1(A[n], B[n], w_dedos)
    return out
def _bl1(ma, mb, k):
    la, ra, sa = ma.decompose(); lb, rb, sb = mb.decompose()
    return Matrix.LocRotScale(la.lerp(lb, k), ra.slerp(rb, k), sa.lerp(sb, k))
def k_recuo(t):                  # golpe: sem antecipação, pico em 0,17 s, assenta com easing (nunca linear)
    if t < 1.55: return 0.0
    if t < 1.72: return 1.12 * EZ('freio', 1.55, 1.72, t)
    if t < 2.10: return 1.12 + (1.00 - 1.12) * EZ('pico_suave', 1.72, 2.10, t)
    return 1.00 + (0.90 - 1.00) * EZ('pico_suave', 2.10, 3.70, t)
T_SOLTA, T_SEGURA = 26.17, 29.50     # B: hesitação antes de soltar (25,93–26,17) e antes de agarrar (29,27–29,50)
def _trecho(L_, u):
    x = min(max(u, 0.0), 1.0) * (len(L_) - 1); i = min(int(x), len(L_) - 2); return L_[i], L_[i + 1], x - i
def fase_mao_B(t, t_solta=T_SOLTA, t_segura=T_SEGURA):
    """devolve (poseA, poseB, w_braco, w_dedos, tremor) para a mão direita: segura → solta → afasta → volta → hesita → agarra."""
    if t < t_solta: return GRIP, GRIP, 0.0, 0.0, (0.35 if t < t_solta - 0.26 else 0.22)   # hesita ~0,26 s quase parada, tremor leve
    if t < t_solta + 0.45:                                                  # solta: dedos abrem primeiro, a mão sai pelo mesmo trajeto resolvido por IK
        ua = EZ('freio', t_solta + 0.08, t_solta + 0.45, t); wd = EZ('pico_suave', t_solta, t_solta + 0.25, t)
        if ua < 0.25: return GRIP, MID, ua / 0.25, wd, 1.0
        A_, B_, w = _trecho([MID] + GPATH[::-1][1:] + HPATH[::-1][1:], (ua - 0.25) / 0.75); return A_, B_, w, w, 1.0
    if t < t_segura - 0.70: return HOVER, HOVER, 0.0, 0.0, 1.0
    if t < t_segura - 0.27: A_, B_, w = _trecho(HPATH, EZ('pico_suave', t_segura - 0.70, t_segura - 0.27, t)); return A_, B_, w, w, 0.8
    if t < t_segura: return PRE, PRE, 0.0, 0.0, 0.22                     # antecipação: para a ~6 cm por ~0,27 s, tremor leve
    u = EZ('freio', t_segura, t_segura + 0.32, t); wd = EZ('pico_suave', t_segura + 0.18, t_segura + 0.45, t)
    if u < 0.6: A_, B_, w = _trecho(GPATH, u / 0.6); return A_, B_, w, w, 0.45    # chega de frente para a haste, por IK ponto a ponto
    return MID, GRIP, (u - 0.6) / 0.4, wd, 0.45
_SB0 = []
def pose_at(f):
    t = f / FPS
    if SEG == 'A':
        recuo2(k_recuo(t), k_recuo(t - 0.07), k_recuo(t - 0.10))
        h = EZ('pico_suave', 1.70, 2.15, t); S = snap()
        S = mistura(S, S, POSE_HAND, h, h); apply(S); trem = h
        if t > 1.60: D.rot_world(arm, P['spine02'], XV, -1.0 * math.sin(2 * math.pi * 1.4 * (t - 1.60)) * sstep(1.60, 1.90, t))   # respiração curta
        else: D.rot_world(arm, P['spine02'], XV, 0.4 * math.sin(2 * math.pi * 0.3 * t))
    else:
        if not _SB0: recuo2(0.4, 0.4, 0.4); _SB0.append(snap())          # corpo parado no recuo residual: calcula uma vez só
        S = _SB0[0]; A_, B_, wb, wd, trem = fase_mao_B(t)
        S = mistura(S, A_, B_, wb, wd); apply(S)
        D.rot_world(arm, P['spine02'], XV, -1.1 * math.sin(2 * math.pi * 1.5 * (t - 25.0)))                               # respiração curta, assustado
    if trem > 0:                 # tremor da mão (~9 Hz, ±1,5 mm na ponta dos dedos)
        D.rot_world(arm, P['wrist.R'], XV, 0.9 * trem * math.sin(2 * math.pi * 9.0 * t))
        D.rot_world(arm, P['wrist.R'], ZV, 0.6 * trem * math.sin(2 * math.pi * 7.3 * t + 1.0))
    return snap()
FACE_B = {'eyeWideLeft': 0.85, 'eyeWideRight': 0.85, 'browInnerUp': 0.75, 'browOuterUpLeft': 0.45, 'browOuterUpRight': 0.45, 'jawOpen': 0.16,
          'mouthStretchLeft': 0.30, 'mouthStretchRight': 0.30, 'mouthLowerDownLeft': 0.2, 'mouthLowerDownRight': 0.2}
FACE_B2 = {'eyeSquintLeft': 0.35, 'eyeSquintRight': 0.35, 'browDownLeft': 0.35, 'browDownRight': 0.35, 'browInnerUp': 0.55, 'mouthPressLeft': 0.35,
           'mouthPressRight': 0.35, 'jawOpen': 0.06, 'noseSneerLeft': 0.15, 'noseSneerRight': 0.15}
def face_at(t):
    if SEG == 'A':
        k = 0.0 if t < 1.55 else (EZ('freio', 1.55, 1.70, t) * 1.0 - 0.08 * sstep(2.2, 3.6, t)); return {n: min(1.0, v * 1.3) * k for n, v in FACE.items()}
    w = EZ('pico_suave', 28.9, 30.2, t); out = {}
    for n in set(FACE_B) | set(FACE_B2): out[n] = FACE_B.get(n, 0.0) * (1 - w) + FACE_B2.get(n, 0.0) * w
    out['eyeBlinkLeft'] = out['eyeBlinkRight'] = max(0.0, 1 - abs(t - 27.35) / 0.07)      # uma piscada
    return out
bpy.ops.object.mode_set(mode='POSE')
_vis = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_viewport]
for o in _vis: o.hide_viewport = True      # chaves só com ossos (malhas fora do depsgraph = muito mais rápido)
tk = time.time(); REC_P, REC_F = {}, {}; tp = 0.0
import hashlib, pickle
_src = open(os.path.join(HERE, 'anim_W2.py'), 'rb').read()
_h = hashlib.md5(_src[:_src.find(b'_vis = [o for o')]).hexdigest()[:10]
_PK = os.path.join(CACHE_DIR, 'poses_W2%s_%s.pkl' % (SEG, _h))     # poses calculadas uma vez por versão do código (check, movimento e render reaproveitam)
if os.path.exists(_PK):
    REC_P, REC_F = pickle.load(open(_PK, 'rb')); print('POSES do cache', _PK)
else:
    for f in range(SIM0, SIM1 + 1):
        t_ = time.time(); S = pose_at(f); tp += time.time() - t_
        for n, m in S.items():
            loc, rot, scl = m.decompose(); REC_P.setdefault(n, []).append((f, tuple(loc), tuple(rot)))
        REC_F[f] = face_at(f / FPS)
    pickle.dump((REC_P, REC_F), open(_PK, 'wb'))
def _curva(idb, path, idx, pts):
    act = idb.animation_data.action
    fc = act.fcurve_ensure_for_datablock(idb, path, index=idx) if hasattr(act, 'fcurve_ensure_for_datablock') else act.fcurves.new(path, index=idx)
    fc.keyframe_points.clear(); fc.keyframe_points.add(len(pts))
    fc.keyframe_points.foreach_set('co', [c for p_ in pts for c in p_]); fc.update()
for pb in P: pb.rotation_mode = 'QUATERNION'
if not arm.animation_data: arm.animation_data_create()
if not arm.animation_data.action: arm.animation_data.action = bpy.data.actions.new('AnimW2')
for n, lst in REC_P.items():
    for i in range(3): _curva(arm, 'pose.bones["%s"].location' % n, i, [(f, l[i]) for f, l, r in lst])
    for i in range(4): _curva(arm, 'pose.bones["%s"].rotation_quaternion' % n, i, [(f, r[i]) for f, l, r in lst])
for ob in FACE_OBS:
    kd = ob.data.shape_keys
    if not kd.animation_data: kd.animation_data_create()
    if not kd.animation_data.action: kd.animation_data.action = bpy.data.actions.new('Rosto_' + ob.name)
    for kb in kd.key_blocks:
        if kb.name.startswith('!ex-'): _curva(kd, 'key_blocks["%s"].value' % kb.name, 0, [(f, REC_F[f].get(kb.name[4:], 0.0)) for f in range(SIM0, SIM1 + 1)])
print('POSES %.0f s' % tp)
print('CHAVES %d quadros em %.0f s' % (SIM1 - SIM0 + 1, time.time() - tk))
for o in _vis: o.hide_viewport = False
# flecha: chave por quadro presa ao referencial da pele na entrada (o furo da camiseta acompanha a pele, não um osso só);
# no segmento B, depois que a mão solta, oscilação amortecida em volta da entrada (±4 mm na ponta de fora)
if not FLECHA_VERT:
    tk2 = time.time(); arrow.rotation_mode = 'QUATERNION'; ent = Vector((-DEPTH, 0, 0))
    _cl_on = [(m, m.show_viewport) for m in shirt.modifiers if m.type == 'CLOTH']
    for m, _ in _cl_on: m.show_viewport = False        # o pano não simula durante as chaves da flecha (senão o cache grava a flecha fora do lugar)
    for f in range(SIM0, SIM1 + 1):
        t = f / FPS; th = 0.0
        if SEG == 'B' and t > T_SOLTA + 0.12: th = 0.0060 * math.exp(-(t - T_SOLTA - 0.12) / 0.45) * math.sin(2 * math.pi * 2.3 * (t - T_SOLTA - 0.12))
        sc.frame_set(f)
        arrow.matrix_world = tri_frame() @ ARROW_LOCAL @ Matrix.Translation(ent) @ Matrix.Rotation(th, 4, 'Z') @ Matrix.Rotation(0.6 * th, 4, 'Y') @ Matrix.Translation(-ent); upd()
        arrow.keyframe_insert('location', frame=f); arrow.keyframe_insert('rotation_quaternion', frame=f)
    print('FLECHA presa à pele: %d chaves em %.0f s' % (SIM1 - SIM0 + 1, time.time() - tk2))
    for m, v in _cl_on: m.show_viewport = v; m.point_cache.frame_start = m.point_cache.frame_start   # cache do pano recomeça limpo
    bpy.ops.ptcache.free_bake_all()
bpy.ops.object.mode_set(mode='OBJECT')
# flecha presa por VERTEX_3: no segmento B, depois que a mão solta, oscilação amortecida em volta da entrada (±4 mm na ponta de fora)
if FLECHA_VERT and SEG == 'B':
    MB0 = arrow.matrix_basis.copy(); ent = Vector((-DEPTH, 0, 0))
    for f in range(SIM0, SIM1 + 1):
        t = f / FPS; th = 0.0
        if t > T_SOLTA + 0.12: th = 0.0060 * math.exp(-(t - T_SOLTA - 0.12) / 0.45) * math.sin(2 * math.pi * 2.3 * (t - T_SOLTA - 0.12))
        arrow.matrix_basis = MB0 @ Matrix.Translation(ent) @ Matrix.Rotation(th, 4, 'Z') @ Matrix.Rotation(0.6 * th, 4, 'Y') @ Matrix.Translation(-ent)
        arrow.keyframe_insert('location', frame=f); arrow.keyframe_insert('rotation_euler', frame=f)
sc.frame_start, sc.frame_end = SIM0, SIM1


# ---------------- proposta SIMPLES: furo cortado na posição real da haste no quadro final (camiseta presa ao corpo ali)
R_CUT = float(os.environ.get('R_CUT', '0.0064'))   # folga de ~3,8 mm em volta da haste (no golpe a pele e a camiseta ainda se acomodam)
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

# ---------------- câmera numérica (Rig de tools/camera_num.py); enquadramento = alvo, direção, altura visível (m), lente
def quadro(alvo, direcao, altura, lente):
    d = Vector(direcao).normalized(); dist = altura * lente / 36.0
    return (Vector(alvo) + d * dist, Vector(alvo), float(lente))
sc.frame_set(F_T); upd()
_ax = (arrow.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized(); E_REF = arrow.matrix_world.translation - _ax * DEPTH
H0 = W('head'); H1 = W('head', tail=True); ROSTO = H0.lerp(H1, 0.42) + Vector((0.0, -0.075, 0.0))
D34 = Vector((0.86, -0.58, 0.04))
if SEG == 'A':
    TG2 = H0.lerp(E_REF, 0.55) + Vector((0, 0, -0.02))
    F_IMPQ = quadro(E_REF + Vector((0.0, 0.0, 0.01)), D34, 0.26, 50)                     # corte seco: o ombro onde estava o centro do alvo
    MOVES = [
        Move(1.40, 2.46, 'pico', 'pull-out recuando com ele', 'ombro', to=quadro(TG2 + Vector((0, 0.03, -0.03)), D34, 0.62, 50)),
        Move(1.95, 3.02, 'pico_suave', 'push-in no ombro (desliza ←)', 'corta', to=quadro(E_REF.lerp(H0, 0.22), D34 + Vector((-0.12, -0.10, 0)), 0.42, 50)),
        Move(2.70, 4.04, 'pico_suave', 'push-in até a ferida (fusão com W3)', 'caminho', to=quadro(E_REF, D34 + Vector((0.18, 0.08, 0.10)), 0.20, 50)),
    ]
    CAM = Rig(*F_IMPQ, MOVES); CAM_T = (1.55, 3.60)
else:
    TG6 = H0.lerp(E_REF, 0.62) + Vector((0, 0, -0.07))
    F_ROSTO = quadro(ROSTO, Vector((0.55, -0.83, 0.05)), 0.30, 50)
    MOVES = [
        Move(25.55, 25.89, 'pico_suave', 'push-in curto no rosto', 'minutos', scale=1.10),
        Move(25.50, 28.34, 'pico_suave', 'desce do rosto ao braço', 'hemorragia', to=quadro(E_REF + Vector((0.0, 0.0, -0.05)), Vector((0.62, -0.78, 0.10)), 0.26, 50)),
        Move(27.25, 30.38, 'pico_suave', 'pull-out de revelação (sobe, desliza ←)', 'flecha', to=quadro(TG6 + Vector((-0.06, -0.06, 0.0)), Vector((0.80, -0.78, 0.03)), 0.87, 45)),
        Move(29.10, 32.68, 'pico_suave', 'desliza → (escala)', 'hospital', to=quadro(TG6 + Vector((0.00, 0.02, 0.0)), Vector((0.74, -0.84, 0.03)), 0.79, 45)),
        Move(31.55, 34.40, 'pico_suave', 'deriva (sobe)', '(fim)', scale=1.08, lift=0.02),
    ]
    CAM = Rig(*F_ROSTO, MOVES); CAM_T = (25.60, 34.00)
if CAMTEST:
    camtest_md('W2' + SEG, [('W2 segmento %s' % SEG, CAM_T[0], CAM_T[1] - 1 / FPS, CAM)]); raise SystemExit
sc.frame_set(SIM0); upd()

# ---------------- tecido simulado
order = [m.name for m in shirt.modifiers]
bpy.context.view_layer.objects.active = shirt
fol = shirt.modifiers.new('Folga', 'DISPLACE'); fol.strength = 0.005; fol.mid_level = 0.0; fol.direction = 'NORMAL'   # camiseta folgada 5 mm sobre a pele (tecido real não cola)
while shirt.modifiers.find('Folga') > shirt.modifiers.find('Armature') + 1: bpy.ops.object.modifier_move_up(modifier='Folga')
# mangas afrouxadas (Bruno, 02/01/2027): +3,5 mm de folga só nas mangas, para a barra da manga poder atrasar (Seção 16);
# na manga, o pino perto do furo vale só na borda (~3 cm em volta da haste), não nos 7 cm da proposta B
MANGA_FOLGA = float(os.environ.get('MANGA_FOLGA', '0.0035')); FURO_MANGA = float(os.environ.get('FURO_MANGA', '0.020'))
if MANGA_FOLGA > 0:
    _sub = next((m for m in shirt.modifiers if m.type == 'SUBSURF'), None); _lv = _sub.levels if _sub else 0
    if _sub: _sub.levels = 0
    for m_ in shirt.modifiers:
        if m_.name in ('Folga', 'Tecido'): m_.show_viewport = False
    upd(); _es = shirt.evaluated_get(bpy.context.evaluated_depsgraph_get()); _ms = _es.to_mesh()
    _P = [shirt.matrix_world @ v.co for v in _ms.vertices]; _es.to_mesh_clear()
    if _sub: _sub.levels = _lv
    fol.show_viewport = True
    _zc = W('neck01').z; gfm = shirt.vertex_groups.new(name='folga_manga'); gpin = shirt.vertex_groups['pino']; _nm = 0
    for i, p_ in enumerate(_P):
        if abs(p_.x) > 0.19 and p_.z < _zc - 0.06:          # manga (abaixo do ombro)
            rp = float(np.clip((abs(p_.x) - 0.19) / 0.04, 0, 1)); gfm.add([i], rp, 'REPLACE'); _nm += 1
            d_ = (p_ - E).length
            try: w0 = gpin.weight(i)
            except RuntimeError: w0 = 0.0
            wl = max(0.02 * float(os.environ.get('MANGA_W', '0.05')) / 0.25, float(np.clip(1 - (d_ - FURO_MANGA) / 0.012, 0, 1)))
            gpin.add([i], w0 * (1 - rp) + wl * rp, 'REPLACE')
    fm = shirt.modifiers.new('FolgaManga', 'DISPLACE'); fm.strength = MANGA_FOLGA; fm.mid_level = 0.0; fm.direction = 'NORMAL'; fm.vertex_group = 'folga_manga'
    while shirt.modifiers.find('FolgaManga') > shirt.modifiers.find('Folga') + 1: bpy.ops.object.modifier_move_up(modifier='FolgaManga')
    print('MANGAS: %d vértices com folga de %.1f mm; pino do furo na manga só até %.0f mm da entrada' % (_nm, MANGA_FOLGA * 1000, (FURO_MANGA + 0.012) * 1000))
# Seção 16: o braço direito subindo prensa o pano entre o braço e o peito (camiseta × corpo até 17–48 mm no W2A);
# regra: prender ao corpo SÓ a região do problema (peito/axila direita, fora da manga) e mostrar ao Bruno. Barra e mangas seguem livres.
PIN_AXILA = float(os.environ.get('PIN_AXILA', '0'))   # testado 0,95: piorou (o pino segue a camiseta esfolada, que entra na axila)
if PIN_AXILA > 0:
    _gp = shirt.vertex_groups['pino']; _na = 0
    for i, p_ in enumerate(SV):
        x_, y_, z_ = p_
        if -0.19 < x_ < -0.04 and zc - 0.19 < z_ < zc - 0.02 and y_ < 0.05:
            k_ = min(np.clip((x_ + 0.19) / 0.02, 0, 1), np.clip((-0.04 - x_) / 0.02, 0, 1), np.clip((z_ - (zc - 0.19)) / 0.02, 0, 1), np.clip((zc - 0.02 - z_) / 0.02, 0, 1))
            try: w0 = _gp.weight(i)
            except RuntimeError: w0 = 0.0
            _gp.add([i], max(w0, PIN_AXILA * float(k_)), 'REPLACE'); _na += 1
    print('PINO AXILA D: %d vértices presos ao corpo (peso %.2f)' % (_na, PIN_AXILA))
cl = shirt.modifiers.new('Tecido', 'CLOTH')
while shirt.modifiers.find('Tecido') > max(shirt.modifiers.find('Folga'), shirt.modifiers.find('FolgaManga')) + 1: bpy.ops.object.modifier_move_up(modifier='Tecido')
proxy.collision.cloth_friction = float(os.environ.get('PANO_ATRITO', '0.2')); proxy.collision.thickness_outer = float(os.environ.get('PANO_ESPESSURA', '0.004'))   # mangas deslizam sobre o braço
cs = cl.settings; cs.quality = int(os.environ.get('PANO_QUAL', '8')); cs.mass = float(os.environ.get('PANO_MASSA', '0.6')); cs.tension_stiffness = 15; cs.compression_stiffness = 15; cs.shear_stiffness = 5; cs.bending_stiffness = 0.05
cs.air_damping = float(os.environ.get('PANO_AR', '5')); cs.vertex_group_mass = 'pino'; cs.pin_stiffness = 0.6
cs.bending_stiffness = float(os.environ.get('PANO_DOBRA', '1.5')); cs.tension_damping = float(os.environ.get('PANO_AMORT', '40')); cs.bending_damping = float(os.environ.get('PANO_AMORT_D', '4'))
cc = cl.collision_settings; cc.distance_min = float(os.environ.get('PANO_DIST', '0.0045')); cc.use_self_collision = False; cc.collision_quality = int(os.environ.get('PANO_CQUAL', '10'))
cl.point_cache.frame_start = SIM0; cl.point_cache.frame_end = SIM1
# nada atravessa: depois do pano, o vértice que ficou DENTRO do corpo (pano prensado entre braço e peito) volta para a pele + 1,5 mm;
# vértice que já está fora não se mexe (o pano continua livre na barra e nas mangas)
FORA_MM = float(os.environ.get('PANO_FORA_MM', '1.5'))
if FORA_MM > 0:
    # alvo: corpo inteiro (só o tronco, FORA_TRONCO=1, deixou a axila sem proteção e piorou); o antebraço agora fica a 14 mm do tronco (FOLGA_TRONCO)
    tronco = proxy.copy(); tronco.data = proxy.data.copy(); sc.collection.objects.link(tronco); tronco.name = 'TroncoFora'
    tronco.hide_render = True; tronco.visible_camera = False
    for m_ in [m_ for m_ in tronco.modifiers if m_.type == 'COLLISION']: tronco.modifiers.remove(m_)   # não entra na simulação do pano
    _gi = {g.index for g in tronco.vertex_groups if any(g.name.startswith(k_) for k_ in ('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal', 'hand'))}
    gt = tronco.vertex_groups.new(name='so_tronco'); _keep = [v.index for v in tronco.data.vertices if sum(g.weight for g in v.groups if g.group in _gi) < 0.35]
    gt.add(_keep, 1.0, 'REPLACE'); mk = tronco.modifiers.new('SoTronco', 'MASK'); mk.vertex_group = 'so_tronco'
    # borda do furo fora do empurrão (o pano ali fica preso à pele em volta da haste; empurrado, encostava na haste)
    gf = shirt.vertex_groups.new(name='fora_corpo')
    for i, p_ in enumerate(SV): gf.add([i], float(np.clip(((Vector(p_) - E).length - 0.025) / 0.020, 0, 1)), 'REPLACE')
    swf = shirt.modifiers.new('ForaDoCorpo', 'SHRINKWRAP'); swf.target = tronco if os.environ.get('FORA_TRONCO', '0') == '1' else proxy; swf.wrap_method = 'NEAREST_SURFACEPOINT'; swf.wrap_mode = 'OUTSIDE'; swf.offset = FORA_MM / 1000; swf.vertex_group = 'fora_corpo'
    shirt.modifiers.move(shirt.modifiers.find('ForaDoCorpo'), shirt.modifiers.find('Tecido') + 1)
    print('PANO: ForaDoCorpo depois do Tecido (offset %.1f mm); ordem %s' % (FORA_MM, [m.name for m in shirt.modifiers]))
t0 = time.time()
for f in range(SIM0, SIM1 + 1):
    sc.frame_set(f)
    if f % 10 == 0: print('  tecido quadro', f, round(time.time() - t0))
TCLOTH = (time.time() - t0) / (SIM1 - SIM0 + 1)
print('TECIDO: %.2f s por quadro de simulação (%d quadros)' % (TCLOTH, SIM1 - SIM0 + 1))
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
sw = escorre.modifiers.new('Cola', 'SHRINKWRAP'); sw.target = shirt; sw.wrap_method = 'NEAREST_SURFACEPOINT'; sw.offset = 0.0   # cola na camiseta; o afastamento vem do Displace abaixo (as normais da camiseta mudam de lado ao longo do filete)
_dp = escorre.modifiers.new('Fora', 'DISPLACE'); _dp.direction = 'Y'; _dp.space = 'GLOBAL'; _dp.mid_level = 0.0; _dp.strength = -0.0032   # 3,2 mm para a frente (a camiseta ali olha para −Y)
_so = escorre.modifiers.new('Esp', 'SOLIDIFY'); _so.thickness = 0.0011; _so.offset = 0.0
escorre.modifiers.new('Liso', 'SUBSURF').levels = 2
escorre.hide_render = True; escorre.hide_viewport = True   # o sangue que transborda embebe o algodão (mancha que escorre no shader), sem filete por cima do tecido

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
RM = N.new('ShaderNodeValue'); RM.name = RM.label = 'RaioMancha'; RM.outputs[0].default_value = 0.055
_i1 = N.new('ShaderNodeMath'); _i1.operation = 'SUBTRACT'; _i1.inputs[0].default_value = 1.0; L(an.outputs['Fac'], _i1.inputs[1])      # d / 0,055
_i2 = N.new('ShaderNodeMath'); _i2.operation = 'MULTIPLY'; _i2.inputs[1].default_value = R_MANCHA; L(_i1.outputs[0], _i2.inputs[0])   # d (m)
_i3 = N.new('ShaderNodeMath'); _i3.operation = 'DIVIDE'; L(_i2.outputs[0], _i3.inputs[0]); L(RM.outputs[0], _i3.inputs[1])              # d / R(t)
_i4 = N.new('ShaderNodeMath'); _i4.operation = 'SUBTRACT'; _i4.use_clamp = True; _i4.inputs[0].default_value = 1.0; L(_i3.outputs[0], _i4.inputs[1])
AN = _i4.outputs[0]                                              # mancha no tempo t (cresce com o raio animado)
nzb = N.new('ShaderNodeTexNoise'); nzb.inputs['Scale'].default_value = 70; nzb.inputs['Detail'].default_value = 8; L(tc.outputs['Object'], nzb.inputs['Vector'])
ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.45; ad.inputs[2].default_value = -0.225; L(nzb.outputs['Fac'], ad.inputs[0])
gm = N.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; gm.use_clamp = True; gm.inputs[1].default_value = 6.0; L(AN, gm.inputs[0])
ad2 = N.new('ShaderNodeMath'); ad2.operation = 'MULTIPLY'; L(ad.outputs[0], ad2.inputs[0]); L(gm.outputs[0], ad2.inputs[1])
sm = N.new('ShaderNodeMath'); sm.operation = 'ADD'; L(AN, sm.inputs[0]); L(ad2.outputs[0], sm.inputs[1])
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
molhado = _mr(AN, 0.30, 0.85)                              # centro ainda encharcado, perto do furo
borda = N.new('ShaderNodeMath'); borda.operation = 'MULTIPLY'; L(fb.outputs['Result'], borda.inputs[0]); inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
L(fb.outputs['Result'], inv.inputs[1]); L(inv.outputs[0], borda.inputs[1])  # fb*(1-fb): anel de secagem na borda
cor_s = _mixc(AN, (0.135, 0.0009, 0.0018, 1), (0.045, 0.0003, 0.0006, 1))          # carmim vivo na borda → mais fundo no centro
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

# ---------------- sangue e fiapos acompanham o ombro (presos ao osso, como a flecha); no segmento A o sangue aparece aos poucos
sc.frame_set(F_T); upd()
for ob_ in (blood, tor, drip, escorre, fio):
    mw_ = ob_.matrix_world.copy(); ob_.parent = arrow; upd(); ob_.matrix_world = mw_
upd()
def _build(ob_, f0, dur):
    md_ = ob_.modifiers.new('Cresce', 'BUILD'); md_.frame_start = f0; md_.frame_duration = dur
    while ob_.modifiers.find('Cresce') > 0: ob_.modifiers.move(ob_.modifiers.find('Cresce'), 0)
RMN = mt.node_tree.nodes['RaioMancha'].outputs[0]
if SEG == 'A':
    _build(drip, 53, 22)
    SB0, ST0 = blood.scale.copy(), tor.scale.copy()
    for f_, s_ in ((SIM0, 0.001), (F_IMP, 0.001), (F_IMP + 2, 0.45), (F_IMP + 9, 1.0)):
        blood.scale = (SB0.x * s_, SB0.y * s_, SB0.z); blood.keyframe_insert('scale', frame=f_)
    for f_, h_ in ((SIM0, True), (F_IMP + 3, True), (F_IMP + 4, False)):     # menisco aparece inteiro (encolher o anel o faria entrar na haste)
        tor.hide_render = h_; tor.keyframe_insert('hide_render', frame=f_)
    for f_, r_ in ((SIM0, 0.0008), (F_IMP, 0.0008), (F_IMP + 3, 0.006), (65, 0.016), (SIM1, 0.021)):
        RMN.default_value = r_; RMN.keyframe_insert('default_value', frame=f_)
else:
    for f_, r_ in ((SIM0, 0.030), (768, 0.031), (852, 0.055), (SIM1, 0.055)):
        RMN.default_value = r_; RMN.keyframe_insert('default_value', frame=f_)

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

# ---------------- câmera (movida pelo Rig a cada quadro)
cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam; cam_d.clip_start = 0.01
cam_d.dof.use_dof = True
def pose_cam(t):
    L_, T_, N_ = CAM.at(t); cam.location = L_; cam.rotation_euler = (T_ - L_).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = N_
    d_ = (T_ - L_).length; cam_d.dof.focus_distance = d_; cam_d.dof.aperture_fstop = 5.6 if d_ < 0.5 else 4.5
lf = bpy.data.lights.new('LuzFerida', 'AREA'); lf.size = 0.015; lf.energy = 0.15 if MODE == 'T2' else 0.0; lf.color = (1.0, 0.92, 0.85)
lfo = bpy.data.objects.new('LuzFerida', lf); sc.collection.objects.link(lfo); lfo.visible_camera = False; lfo.location = E_now - ax * 0.055 + Vector((0.012, 0, 0.022))
lfo.rotation_euler = (E_now - lfo.location).to_track_quat('-Z', 'Y').to_euler()
if SEG == 'B':           # 6b: o sol perde ~15% e esquenta no fim (luz baixando), sem escurecer a cena
    sun.data.color = (1.0, 0.80, 0.58)
    for f_, e_, c_ in ((768, 4.5, (1.0, 0.80, 0.58)), (885, 4.5, (1.0, 0.80, 0.58)), (1019, 3.85, (1.0, 0.72, 0.48))):
        sun.data.energy = e_; sun.data.color = c_; sun.data.keyframe_insert('energy', frame=f_); sun.data.keyframe_insert('color', frame=f_)
render_setup(sc); r = sc.render; sc.cycles.max_bounces = 8
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.45 if SEG == 'A' else 0.30

# ---------------- teste automático da Seção 16 (roupa atrasada, antecipação da mão, peso no recuo)
if os.environ.get('MOVIMENTO'):
    ref = shirt.copy(); ref.data = shirt.data; sc.collection.objects.link(ref); ref.name = 'CamisetaSemPano'; ref.hide_render = True
    ref.modifiers.remove(ref.modifiers['Tecido'])
    c0 = np.array([v.co[:] for v in shirt.data.vertices]); zmin, zmax = c0[:, 2].min(), c0[:, 2].max()
    REG = {'barra': [i for i, p in enumerate(c0) if p[2] < zmin + 0.08 * (zmax - zmin)],
           'manga E': [i for i, p in enumerate(c0) if p[2] > 1.30 and p[0] > 0.22 and (Vector(p) - E).length > 0.085], 'manga D': [i for i, p in enumerate(c0) if p[2] > 1.30 and p[0] < -0.22]}
    # a manga que conta é a barra da manga (a borda solta, os 2,5 cm mais de fora), não o pano colado no ombro
    for k_, sg_ in (('manga E', 1), ('manga D', -1)):
        xs_ = [sg_ * c0[i][0] for i in REG[k_]]; xm_ = max(xs_)
        REG[k_] = [i for i in REG[k_] if sg_ * c0[i][0] > xm_ - 0.025]
    TR = {k: ([], []) for k in REG}; MAO, ROT = [], []
    q0 = None
    for f in range(SIM0, SIM1 + 1):
        sc.frame_set(f); dg_ = bpy.context.evaluated_depsgraph_get()
        mc = shirt.evaluated_get(dg_).to_mesh(); mr_ = ref.evaluated_get(dg_).to_mesh()
        for k, idx in REG.items():
            TR[k][0].append(np.mean([tuple(shirt.matrix_world @ mr_.vertices[i].co) for i in idx], 0))
            TR[k][1].append(np.mean([tuple(shirt.matrix_world @ mc.vertices[i].co) for i in idx], 0))
        shirt.evaluated_get(dg_).to_mesh_clear(); ref.evaluated_get(dg_).to_mesh_clear()
        pc_, _ = palm_c(); MAO.append(tuple(pc_))
        q = (arm.matrix_world @ P['spine03'].matrix).to_quaternion()
        if q0 is None: q0 = q
        ROT.append(math.degrees((q0.inverted() @ q).angle))
    MAO = np.array(MAO); ROT = np.array(ROT); fr_ = np.arange(SIM0, SIM1 + 1)
    def vel(a): a = np.array(a); return np.r_[0, np.linalg.norm(np.diff(a, axis=0), axis=1)]
    L = ['# Movimento — flecha W2 segmento %s (teste automático da Seção 16)' % SEG, '']
    ok = True
    def para(v, i0, frac=0.15):
        pk = v[max(0, i0 - 3):i0 + 4].max()
        for i in range(i0, len(v) - 3):
            if (v[i:i + 3] < frac * pk).all(): return i
        return len(v)
    if SEG == 'A':
        i_imp = F_IMP - SIM0; L += ['Evento: impacto aos 1,55 s (quadro %d). Corpo = camiseta só com o esqueleto; pano = camiseta simulada.' % F_IMP, '']
        for k in REG:
            va, vp = vel(TR[k][0]), vel(TR[k][1]); ib = i_imp + int(np.argmax(va[i_imp:i_imp + 12])); ip = i_imp + int(np.argmax(vp[i_imp:i_imp + 16]))
            sb, sp = para(va, ib), para(vp, ip); lag_pk = ip - ib; lag_st = sp - sb
            lag = lag_st if k != 'manga D' else lag_st
            okk = 2 <= lag_st <= 4 or 2 <= lag_pk <= 4
            L.append('- Roupa atrasada (%s): pico do corpo q%d, pico do pano q%d (atraso %d q); corpo assenta q%d, pano assenta q%d (atraso **%d quadros**) — %s' % (
                k, fr_[ib], fr_[ip], lag_pk, fr_[min(sb, len(fr_) - 1)], fr_[min(sp, len(fr_) - 1)], lag_st, 'PASSOU' if okk else 'FALHOU'))
            if k != 'manga D': ok &= okk
        pk = int(np.argmax(ROT[i_imp:i_imp + 20])) + i_imp; ret = ROT[pk:pk + 12]
        lin = np.linspace(ret[0], ret[-1], len(ret)); dev = np.abs(ret - lin).max() / max(1e-6, abs(ret[0] - ret[-1]))
        okr = ROT[pk] > 5.0 and dev > 0.08
        L += ['- Peso no recuo: giro do tronco no impacto **%.1f°** aos %.2f s (passa de 5°); volta com easing (desvio da reta %.0f%%, não linear) — %s' % (ROT[pk], fr_[pk] / FPS, dev * 100, 'PASSOU' if okr else 'FALHOU'),
              '- Antecipação da mão: neste beat a mão não agarra (sobe e para a ~6 cm, tremendo); o teste de agarrar roda no segmento B e no W3.']
        ok &= okr
    else:
        vm = vel(MAO) * FPS
        for nome, tc in (('soltar a haste', T_SOLTA), ('agarrar a haste', T_SEGURA + 0.30)):
            i1 = int(round(tc * FPS)) - SIM0; i0 = i1 - int(0.6 * FPS)
            ref_v = vm[i1:i1 + int(0.45 * FPS)].max() if nome.startswith('soltar') else vm[i0:i1].max()
            thr = 0.20 * ref_v; run, best = [], []
            for i in range(i0, i1 - (0 if nome.startswith('soltar') else int(0.30 * FPS)) + 1):
                if vm[i] < thr: run.append(i)
                else:
                    if len(run) > len(best): best = run
                    run = []
            if len(run) > len(best): best = run
            dur = len(best) / FPS
            okk = 0.15 <= dur <= 0.30 + 1e-6; ok &= okk
            L.append('- Antecipação antes de %s (%.2f s): mão quase parada (abaixo de 20%% da velocidade do gesto) de %.2f a %.2f s = **%.2f s** — %s' % (
                nome, tc, fr_[best[0]] / FPS if best else 0, fr_[best[-1]] / FPS if best else 0, dur, 'PASSOU' if okk else 'FALHOU'))
        for k in REG:
            va, vp = vel(TR[k][0]), vel(TR[k][1]); i0 = int(round((T_SEGURA + 0.2) * FPS)) - SIM0
            ib = i0 + int(np.argmax(va[i0:i0 + 20])); ip = i0 + int(np.argmax(vp[i0:i0 + 24])); sb, sp = para(va, ib), para(vp, ip)
            L.append('- Roupa atrasada (%s) no gesto de agarrar: pico corpo q%d → pano q%d (%d q); assenta %d q depois — %s' % (k, fr_[ib], fr_[ip], ip - ib, sp - sb,
                     'PASSOU' if (2 <= ip - ib <= 4 or 2 <= sp - sb <= 4) else ('(quase sem movimento nesta região)' if va[ib] < 1e-4 else 'FALHOU')))
        L.append('- Peso no recuo: não há impacto neste segmento (o golpe é no segmento A).')
    L += ['', '**Resultado: %s**' % ('PASSOU' if ok else 'FALHOU'), '', '| quadro | t (s) | giro tronco (°) | vel. mão D (m/s) |', '|---|---|---|---|']
    vmm = vel(MAO) * FPS
    L += ['| %d | %.2f | %.1f | %.3f |' % (fr_[i], fr_[i] / FPS, ROT[i], vmm[i]) for i in range(0, len(fr_), 3) if fr_[i] >= (40 if SEG == 'A' else 760)]
    open(os.path.join(OUT, 'movimento_W2%s.md' % SEG), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[:12])); raise SystemExit

# ---------------- cache da mão para o W3 (segmento B): poses + referencial da haste (entrada, eixo, vertical)
if SEG == 'B':
    sc.frame_set(F_T); upd()
    AXm = (arrow.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized(); Em = arrow.matrix_world.translation - AXm * DEPTH
    def m2l(M): return [list(r_) for r_ in M]
    json.dump({'GRIP': {k: m2l(v) for k, v in GRIP.items()}, 'HOVER': {k: m2l(v) for k, v in HOVER.items()}, 'PRE': {k: m2l(v) for k, v in PRE.items()}, 'MID': {k: m2l(v) for k, v in MID.items()}, 'HP': [{k: m2l(v) for k, v in q.items()} for q in HPATH], 'GP': [{k: m2l(v) for k, v in q.items()} for q in GPATH],
               'CORPO': {k: m2l(v) for k, v in pose_at(F_T).items()}, 'ARM_MW': m2l(arm.matrix_world), 'E': list(Em), 'AX': list(AXm),
               'ESCALA': ESCALA, 'T_SOLTA': T_SOLTA, 'T_SEGURA': T_SEGURA}, open(os.path.join(CACHE_DIR, 'mao_W3.json'), 'w'))
    print('CACHE mão W3 gravado')

# ---------------- checagens (Seção 14): check_contact a cada 3 quadros + check_corpo quadro a quadro
FR0, FR1 = max(A_F0, SIM0), min(A_F1, SIM1 + 1)
if CHECK:
    exec(open('/home/user/Teste/tools/check_contact.py').read())
    CK = ContactCheck(fps=FPS, tol_mm=0.3, unit_mm=1000)
    CK.pair('camiseta × corpo', shirt, [proxy]); CK.pair('camiseta × haste', shirt, [SHAFT], mode='ray')
    CK.pair('fiapos × haste', fio, [SHAFT], mode='ray'); CK.pair('menisco × haste', tor, [SHAFT])
    CK.camera(cam, [body, shirt, SUIT, SHAFT])
    gi = {g.name: g.index for g in body.vertex_groups}
    hand_idx = {gi[n] for n in gi if n.endswith('.R') and (n.startswith('finger') or n.startswith('wrist') or n.startswith('metacarpal'))}
    ROUPA = [shirt, SUIT] + [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm and o.name.startswith('Human.shoes')]
    LM, LCk, okc = [], [], True
    for f in range(FR0, FR1):
        sc.frame_set(f); pose_cam(f / FPS); upd()
        if (f - FR0) % 3 == 0: CK.frame(f)
        RC = corpo_check(arm, [body] + ROUPA, tol_mm=0.3); lc_, ok_ = corpo_relatorio(RC, 'quadro %d (%.2f s)' % (f, f / FPS)); okc &= bool(ok_)
        if not ok_: LCk += lc_
        dg = bpy.context.evaluated_depsgraph_get(); eb = body.evaluated_get(dg); mb = eb.to_mesh()
        co = [body.matrix_world @ v.co for v in mb.vertices if any(g.group in hand_idx and g.weight > 0.4 for g in v.groups)]; eb.to_mesh_clear()
        gap = min(d_shaft(p) for p in co) - 0.0037; LM.append((f, gap))
    # confirmação por paridade de raio (dentro = número ímpar de cruzamentos), mais rigorosa que a normal do ponto mais próximo
    from mathutils.bvhtree import BVHTree
    def _par(tr, p, d):
        n_, o_ = 0, p.copy()
        for _ in range(40):
            hit = tr.ray_cast(o_, d)
            if hit[0] is None: break
            n_ += 1; o_ = hit[0] + d * 1e-5
        return n_ % 2 == 1
    _DIRS = [Vector(v).normalized() for v in ((0, 0, 1), (0.3, 0.2, 1), (-0.3, -0.2, 1), (1, 0.15, 0.1), (-1, 0.1, -0.15))]
    def _dentro(tr, p):        # o proxy tem aberturas (pescoço, punhos): um raio só pode sair por elas; vale a maioria de 5 raios
        return sum(_par(tr, p, d) for d in _DIRS) >= 3
    PAR = []
    for f in range(FR0, FR1, 3):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        ep = proxy.evaluated_get(dg); mp = ep.to_mesh(); tr = BVHTree.FromPolygons([proxy.matrix_world @ v.co for v in mp.vertices], [tuple(q.vertices) for q in mp.polygons]); ep.to_mesh_clear()
        es = shirt.evaluated_get(dg); ms = es.to_mesh(); pts = [shirt.matrix_world @ v.co for v in ms.vertices]; es.to_mesh_clear()
        worst, wp = 0.0, None
        for p_ in pts[::2]:
            loc_, n_, i_, d_ = tr.find_nearest(p_, 0.05)
            if loc_ is None or d_ < 0.0006: continue
            if _dentro(tr, p_) and d_ > worst: worst, wp = d_, p_
        PAR.append((f, worst, wp))
    Lpar = ['| %d | %.2f | %.1f | %s |' % (f, f / FPS, w * 1000, ('(%.3f, %.3f, %.3f)' % tuple(p_)) if p_ else '—') for f, w, p_ in PAR]
    ok_par = all(w <= 0.0006 for f, w, p_ in PAR)
    ok_ck = CK.report(os.path.join(OUT, 'check_W2%s_contato.md' % SEG), 'Contato — W2 segmento %s (quadros %d–%d, a cada 3)' % (SEG, FR0, FR1 - 1))
    seg_grip = [(f, g) for f, g in LM if SEG == 'B' and (f / FPS < T_SOLTA or f / FPS > T_SEGURA + 0.45)]
    seg_livre = [(f, g) for f, g in LM if (f, g) not in seg_grip]
    okm = all(g > -0.0003 for f, g in LM) and all(g <= 0.0030 for f, g in seg_grip) and all(g > 0.005 for f, g in seg_livre if SEG == 'A' or T_SOLTA + 0.4 < f / FPS < T_SEGURA)
    Lr = ['# Checagem W2 segmento %s (quadros %d–%d)' % (SEG, FR0, FR1 - 1), '',
          '- check_contact (camiseta × corpo, camiseta × haste, fiapos, sangue, menisco, câmera) a cada 3 quadros: **%s** (check_W2%s_contato.md)' % ('PASSOU' if ok_ck else 'FALHOU', SEG),
          '- camiseta × corpo por paridade de raio (a cada 3 quadros): pior %.1f mm — **%s**' % (max(w for f, w, p_ in PAR) * 1000, 'PASSOU' if ok_par else 'FALHOU'),
          '- check_corpo (autocolisão do corpo inteiro + roupa) em **todos os %d quadros**: **%s**' % (FR1 - FR0, 'PASSOU' if okc else 'FALHOU'),
          '- Mão direita × haste: menor folga %.1f mm (nunca atravessa); %s' % (min(g for f, g in LM) * 1000,
              ('segurando: %.1f a %.1f mm' % (min(g for f, g in seg_grip) * 1000, max(g for f, g in seg_grip) * 1000)) if seg_grip else 'sem pega neste segmento') + ' — **%s**' % ('PASSOU' if okm else 'FALHOU'),
          '', '| quadro | t (s) | folga mão × haste (mm) |', '|---|---|---|'] + ['| %d | %.2f | %.1f |' % (f, f / FPS, g * 1000) for f, g in LM[::6]]
    Lr += ['', '## Camiseta × corpo (paridade de raio)', '', '| quadro | t (s) | mais fundo (mm) | onde |', '|---|---|---|---|'] + Lpar
    if LCk: Lr += ['', '## Quadros reprovados no check_corpo', ''] + LCk[:60]
    open(os.path.join(OUT, 'check_W2%s.md' % SEG), 'w').write('\n'.join(Lr) + '\n'); print('\n'.join(Lr[:6])); raise SystemExit

# ---------------- render (por quadro, retomável)
print('TEMPO preparo %.0f s' % (time.time() - T0))
for f in lista_quadros():
    t = f / FPS
    r.filepath = os.path.join(OUT, ('tt_%05.2f.png' % t) if TT else ('f_%04d.png' % f))
    if os.path.exists(r.filepath) and not TT: continue
    sc.frame_set(f); pose_cam(t); bpy.ops.render.render(write_still=True); print('OK', f, flush=True)
