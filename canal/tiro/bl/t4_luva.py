# Tiro — quadro de teste T4 (beat 7, 20,40 s): "Por isso, o médico limpa a ferida."
# Mão DIREITA do personagem fixo (assets/personagem-raio-x.blend, MPFB 2 — rosto, proporções e rig intocados; só a mão e o
# antebraço aparecem) com luva de nitrilo azul, segurando uma seringa de irrigação de 35 mL: os dedos fecham em volta do
# cilindro medindo a MALHA real (nada atravessa), o polegar apoia no êmbolo. Jato de soro entrando na ferida de entrada,
# gotas de respingo com partículas e gravidade, filme de água escorrendo pela curva da coxa até a gaze.
#   blender -b -P t4_luva.py -- <saida> [spp] [res_scale]       NORENDER=1 só checagens
import bpy, bmesh, sys, os, math, time, json
sys.stdout.reconfigure(line_buffering=True)
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; SPP = int(argv[1]) if len(argv) > 1 else 32; RS = float(argv[2]) if len(argv) > 2 else 1.0
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)
import coxa as X
sys.path.insert(0, '/home/user/Teste/.claude/skills/zack-history-short/scripts'); import doc_pose as D
T0 = time.time(); sc = bpy.context.scene; sc.render.fps = 30
def upd(): bpy.context.view_layer.update()

# ---------------- personagem fixo: só o rig e o corpo (a mão e o antebraço direitos; o resto some pelo MASK)
with bpy.data.libraries.load('/home/user/Teste/assets/personagem-raio-x.blend', link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n in ('Raio_rig', 'Raio_body')]
for o in dst.objects: sc.collection.objects.link(o)
arm, body = bpy.data.objects['Raio_rig'], bpy.data.objects['Raio_body']; P = arm.pose.bones
ESCALA = 1.70 / 1.975; arm.scale = (ESCALA,) * 3; arm.location = (0, 0, arm.location.z * ESCALA)     # mesma escala da flecha
gid = {g.index: g.name for g in body.vertex_groups}
OSSOS = set(arm.data.bones.keys())
def _dom(v):
    gs = [g for g in v.groups if g.weight > 0.0 and gid[g.group] in OSSOS]
    return gid[max(gs, key=lambda g: g.weight).group] if gs else ''
DOM = [_dom(v) for v in body.data.vertices]
gvis = body.vertex_groups.new(name='T4vis')
keep = [v.index for v in body.data.vertices if any(g.weight > 0.15 and gid[g.group].endswith('.R') and gid[g.group].split('.')[0].rstrip('0123456789-') in ('finger', 'metacarpal', 'wrist', 'lowerarm') for g in v.groups)]
gvis.add(keep, 1.0, 'REPLACE')
mk = body.modifiers.new('SoMao', 'MASK'); mk.vertex_group = 'T4vis'
while body.modifiers.find('SoMao') > 0: body.modifiers.move(body.modifiers.find('SoMao'), 0)
SUB = body.modifiers.get('Subdivision'); LV_SUB = SUB.levels if SUB else 0
for m in body.modifiers:
    if m.type == 'MASK' and m.name != 'SoMao': m.show_viewport = m.show_render = False
def W(b, tail=False): upd(); pb = P[b]; return arm.matrix_world @ (pb.tail if tail else pb.head)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
D.pose_arms(arm, elbow=14, shoulder_drop=6, out=0.30, fore_out=0.22); D.relaxed_hands(arm); upd()
for f_ in '12345':
    for j in (1, 2, 3):
        pb = P['finger%s-%d.R' % (f_, j)]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(6 if f_ != '1' else 0), 0, 0)
upd()

# ---------------- malha da mão (avaliada, sem subdivisão durante a busca = rápido)
IDX_MAO = [i for i in keep if DOM[i].endswith('.R') and DOM[i].split('.')[0].rstrip('0123456789-') in ('finger', 'metacarpal', 'wrist')]
def verts_mao(sub=False):
    if SUB: SUB.levels = LV_SUB if sub else 0
    dg = bpy.context.evaluated_depsgraph_get(); eb = body.evaluated_get(dg); me = eb.to_mesh()
    M = body.matrix_world; out = [(M @ v.co, v.index) for v in me.vertices]
    eb.to_mesh_clear(); return out
# MASK tira vértices -> os índices avaliados mudam. Mapa: índice original -> posição na malha mascarada (sem subdivisão)
_ks = sorted(keep); ORIG = {k: i for i, k in enumerate(_ks)}
def pos_orig():
    if SUB: SUB.levels = 0
    dg = bpy.context.evaluated_depsgraph_get(); eb = body.evaluated_get(dg); me = eb.to_mesh()
    M = body.matrix_world; co = np.array([(M @ v.co)[:] for v in me.vertices]); eb.to_mesh_clear(); return co
co0 = pos_orig(); assert len(co0) == len(_ks), (len(co0), len(_ks))
def grupo(pref):          # índices (na malha mascarada) dos vértices cujo osso dominante começa com pref
    return np.array([ORIG[i] for i in _ks if DOM[i].startswith(pref)], dtype=int)
G_DEDO = {(f_, j): grupo('finger%s-%d.R' % (f_, j)) for f_ in '12345' for j in (1, 2, 3)}
G_PALMA = np.concatenate([grupo('metacarpal%d.R' % k) for k in (1, 2, 3, 4)] + [grupo('wrist.R')])

# ---------------- seringa de irrigação (60 mL): eixo local +Z do bico (z=0) para o êmbolo. Medidas reais aproximadas.
RB = 0.0145                  # raio externo do cilindro (29 mm de diâmetro — seringa de irrigação de 60 mL)
Z_BICO, Z_OMBRO, Z_ABA, Z_ROLHA, Z_TAMPA = 0.010, 0.017, 0.132, 0.060, 0.156
def _rev(name, prof, seg=64, mats=None):
    """sólido de revolução em volta de Z a partir do perfil [(r, z)] (fechado no eixo nas pontas)."""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        if r < 1e-6: rings.append([bm.verts.new((0, 0, z))]); continue
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1: [bm.faces.new((a[0], b[(k + 1) % seg], b[k])) for k in range(seg)]
        elif len(b) == 1: [bm.faces.new((a[k], a[(k + 1) % seg], b[0])) for k in range(seg)]
        else: [bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])) for k in range(seg)]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for p in o.data.polygons: p.use_smooth = True
    for m in (mats or []): o.data.materials.append(m)
    return o
def m_plastico():
    m = bpy.data.materials.new('SeringaPlastico'); b = m.node_tree.nodes['Principled BSDF']; N = m.node_tree.nodes; L = m.node_tree.links.new
    b.inputs['Base Color'].default_value = (0.96, 0.97, 0.98, 1); b.inputs['Transmission Weight'].default_value = 0.92
    b.inputs['IOR'].default_value = 1.49; b.inputs['Roughness'].default_value = 0.10
    # graduação impressa (traços pretos a cada 1 mL ≈ 2,2 mm, traço longo a cada 5), só numa faixa de 100° do cilindro
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sp.inputs[0])
    def mt(op, a, b_=None, v=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        L(a, n.inputs[0]) if not isinstance(a, float) else n.inputs[0].__setattr__('default_value', a)
        if b_ is not None: L(b_, n.inputs[1])
        elif v is not None: n.inputs[1].default_value = v
        return n.outputs[0]
    ang = mt('ARCTAN2', sp.outputs['Y']); n_ = N.new('ShaderNodeMath'); n_.operation = 'ARCTAN2'; L(sp.outputs['Y'], n_.inputs[0]); L(sp.outputs['X'], n_.inputs[1]); ang = n_.outputs[0]
    faixa = mt('LESS_THAN', mt('ABSOLUTE', mt('SUBTRACT', ang, v=-0.6)), v=0.85)
    zz = mt('DIVIDE', mt('SUBTRACT', sp.outputs['Z'], v=Z_OMBRO), v=0.0022)
    tr = mt('LESS_THAN', mt('FRACT', zz), v=0.12)
    lg = mt('LESS_THAN', mt('ABSOLUTE', mt('SUBTRACT', ang, v=-0.6)), v=0.45)
    cinco = mt('LESS_THAN', mt('FRACT', mt('DIVIDE', zz, v=5.0)), v=0.024)
    traco = mt('MAXIMUM', mt('MULTIPLY', tr, lg), cinco)
    dentro = mt('MULTIPLY', mt('GREATER_THAN', sp.outputs['Z'], v=Z_OMBRO + 0.002), mt('LESS_THAN', sp.outputs['Z'], v=Z_ABA - 0.006))
    mask = mt('MULTIPLY', mt('MULTIPLY', traco, faixa), dentro)
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L(mask, mx.inputs[0]); mx.inputs[6].default_value = (0.96, 0.97, 0.98, 1); mx.inputs[7].default_value = (0.02, 0.02, 0.03, 1)
    L(mx.outputs[2], b.inputs['Base Color'])
    tw = N.new('ShaderNodeMath'); tw.operation = 'SUBTRACT'; tw.inputs[0].default_value = 0.92; L(mask, tw.inputs[1]); L(tw.outputs[0], b.inputs['Transmission Weight'])
    return m
def mat_agua(name):
    m = bpy.data.materials.new(name); b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.97, 0.99, 1.0, 1); b.inputs['Transmission Weight'].default_value = 1.0
    b.inputs['IOR'].default_value = 1.333; b.inputs['Roughness'].default_value = 0.0
    return m
def m_solido(name, c, rough, coat=0.0):
    m = bpy.data.materials.new(name); b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat
    return m
M_PL = m_plastico(); M_SORO = mat_agua('Soro'); M_BORR = m_solido('Borracha', (0.05, 0.05, 0.055), 0.55)
M_HASTE = m_solido('HasteEmbolo', (0.93, 0.94, 0.95), 0.35)
SER = bpy.data.objects.new('Seringa', None); sc.collection.objects.link(SER)
parts = []
cil = _rev('SerCilindro', [(0.0, 0.0), (0.0009, 0.0), (0.0011, 0.0005), (0.0019, Z_BICO), (0.0032, Z_BICO + 0.0005), (RB - 0.0008, Z_OMBRO - 0.001),
                           (RB, Z_OMBRO + 0.001), (RB, Z_ABA - 0.0005), (RB - 0.0008, Z_ABA), (RB - 0.0008, Z_ABA + 0.0001)], mats=[M_PL])
so = cil.modifiers.new('Parede', 'SOLIDIFY'); so.thickness = 0.0009; so.offset = -1; parts.append(cil)
# aba (apoio dos dedos): oval achatada 38 x 22 mm, 2 mm
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=1.0)
for v in bm.verts: v.co = Vector((v.co.x * 0.023, v.co.y * 0.0150, Z_ABA))
r_ = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:]); [setattr(v, 'co', v.co + Vector((0, 0, 0.002))) for v in r_['geom'] if isinstance(v, bmesh.types.BMVert)]
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new('SerAba'); bm.to_mesh(me); aba = bpy.data.objects.new('SerAba', me); sc.collection.objects.link(aba)
bo = aba.modifiers.new('Furo', 'BOOLEAN'); cf = _rev('_furoAba', [(0, Z_ABA - 0.01), (RB - 0.0009, Z_ABA - 0.01), (RB - 0.0009, Z_ABA + 0.01), (0, Z_ABA + 0.01)]); cf.hide_render = cf.hide_viewport = True
bo.object = cf; aba.data.materials.append(M_PL); bv = aba.modifiers.new('Bev', 'BEVEL'); bv.width = 0.0006; bv.segments = 2; parts.append(aba)
# soro dentro (do ombro até a rolha), rolha de borracha e haste em cruz até a tampa
soro = _rev('SerSoro', [(0.0, Z_OMBRO - 0.0035), (RB - 0.0014, Z_OMBRO + 0.0002), (RB - 0.0011, Z_ROLHA - 0.0002), (0.0, Z_ROLHA - 0.0002)], mats=[M_SORO]); parts.append(soro)
rolha = _rev('SerRolha', [(0.0, Z_ROLHA - 0.0015), (RB - 0.0018, Z_ROLHA - 0.0012), (RB - 0.00095, Z_ROLHA), (RB - 0.00095, Z_ROLHA + 0.0018), (RB - 0.0016, Z_ROLHA + 0.0026),
                          (RB - 0.00095, Z_ROLHA + 0.0034), (RB - 0.00095, Z_ROLHA + 0.0052), (RB - 0.0030, Z_ROLHA + 0.0068), (0.0, Z_ROLHA + 0.0068)], mats=[M_BORR]); parts.append(rolha)
bm = bmesh.new()
for sx, sy in ((RB - 0.0030, 0.0009), (0.0009, RB - 0.0030)):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, (Z_ROLHA + 0.0068 + Z_TAMPA) / 2)) @ Matrix.Diagonal((2 * sx, 2 * sy, Z_TAMPA - Z_ROLHA - 0.0068, 1)))
me = bpy.data.meshes.new('SerHaste'); bm.to_mesh(me); haste = bpy.data.objects.new('SerHaste', me); sc.collection.objects.link(haste); haste.data.materials.append(M_HASTE); parts.append(haste)
tampa = _rev('SerTampa', [(0.0, Z_TAMPA), (0.0128, Z_TAMPA), (0.0135, Z_TAMPA + 0.0006), (0.0135, Z_TAMPA + 0.0016), (0.0128, Z_TAMPA + 0.0022), (0.0, Z_TAMPA + 0.0022)], mats=[M_HASTE]); parts.append(tampa)
for o in parts + [cf]: o.parent = SER
def _seg_dist(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared)); return (p - (a + ab * t)).length

# ---------------- pegada: o cilindro atravessa a palma na base dos dedos, do lado do mindinho (bico) para o lado do polegar (êmbolo)
def palm_c():
    a_, b_, c_ = W('finger2-1.R'), W('finger5-1.R'), W('wrist.R'); n = (b_ - c_).cross(a_ - c_).normalized()
    return (W('wrist.R') + W('finger3-1.R')) / 2, n
pc, n = palm_c()
# lado da palma = para onde a ponta do dedo vai quando ele fecha
t_a = W('finger3-3.R', tail=True); P['finger3-1.R'].rotation_euler = (math.radians(40), 0, 0); t_b = W('finger3-3.R', tail=True); P['finger3-1.R'].rotation_euler = (math.radians(6), 0, 0); upd()
if (t_b - t_a).dot(n) < 0: n = -n
FD = (W('finger3-1.R') - W('wrist.R')).normalized()
AX = (W('finger2-1.R') - W('finger5-1.R')); AX = (AX - n * AX.dot(n)).normalized()
AX = (Quaternion(n, math.radians(float(os.environ.get('DIAG', '-10')))) @ AX).normalized()     # pegada de força: cilindro um pouco na diagonal da palma
Q = W('wrist.R').lerp(W('finger3-1.R'), 0.80)
co = pos_orig()
def folga_palma(C):          # menor distância (pele da palma/base dos dedos → superfície do cilindro); C = ponto do eixo
    pts = co[np.concatenate([G_PALMA] + [G_DEDO[(f_, 1)] for f_ in '2345'])]
    v = pts - np.array(C[:]); a = np.array(AX[:]); s = v @ a; d = np.linalg.norm(v - np.outer(s, a), axis=1)
    return float((d - RB)[np.abs(s) < 0.07].min())
lo, hi = 0.0, 0.08
for _ in range(30):
    mid = (lo + hi) / 2
    if folga_palma(Q + n * mid) > 0.0004: hi = mid
    else: lo = mid
C_AX = Q + n * hi; print('cilindro: centro a %.1f mm da linha dos ossos, folga na palma %.2f mm' % (hi * 1000, folga_palma(C_AX) * 1000))
# z do eixo local: o dedo indicador fica logo abaixo da aba
z_ind = (W('finger2-1.R') - C_AX).dot(AX); Z_OFF = Z_ABA - float(os.environ.get('IND_ABA', '0.017')) - z_ind          # posição (no eixo) do ponto C_AX em coordenadas da seringa
ORIG_S = C_AX - AX * Z_OFF                                                           # bico (z=0) no mundo
_y = n.cross(AX).normalized(); _x = _y.cross(AX).normalized()
SER.matrix_world = Matrix.Translation(ORIG_S) @ Matrix((_x, _y, AX)).transposed().to_4x4(); upd()
A0, A1 = ORIG_S + AX * Z_OMBRO, ORIG_S + AX * Z_ABA
def _cil_gap(pts, z0=None, z1=None, r=RB):
    z0 = Z_OMBRO if z0 is None else z0; z1 = Z_ABA if z1 is None else z1
    v = pts - np.array(ORIG_S[:]); a = np.array(AX[:]); s = v @ a; d = np.linalg.norm(v - np.outer(s, a), axis=1)
    dz = np.maximum(0, np.maximum(z0 - s, s - z1)); dr = d - r
    return np.where(dz > 0, np.sqrt(np.maximum(dr, 0) ** 2 + dz ** 2), dr)
def gap_pts(idx):
    return float(_cil_gap(co[idx]).min()) if len(idx) else 1.0

# fechar os dedos 2..5: cada falange gira em volta de um eixo paralelo ao cilindro (como a mão abraça um cano), da base para a ponta
def gap_cadeia(f_, j):
    global co; co = pos_orig(); return min(gap_pts(G_DEDO[(f_, jj)]) for jj in range(j, 4))
SGN = {}
for f_ in ('2', '3', '4', '5'):
    for j in (1, 2, 3):
        pb = P['finger%s-%d.R' % (f_, j)]; M0 = pb.matrix_basis.copy(); g0 = gap_cadeia(f_, j)
        D.rot_world(arm, pb, AX, 8.0); upd(); gp = gap_cadeia(f_, j); pb.matrix_basis = M0; upd()
        sg = 1.0 if gp < g0 else -1.0; SGN[(f_, j)] = sg
        if g0 <= 0.0003:          # já encosta/atravessa: abre (gira ao contrário) até a folga voltar
            k_ = 0
            while gap_cadeia(f_, j) < 0.0003 and k_ < 40: D.rot_world(arm, pb, AX, -sg * 2.0); upd(); k_ += 1
            continue
        lo, hi = 0.0, 100.0; D.rot_world(arm, pb, AX, sg * hi); upd(); ghi = gap_cadeia(f_, j); pb.matrix_basis = M0; upd()
        if ghi > 0.0003: ang = hi
        else:
            for _ in range(10):
                mid = (lo + hi) / 2; D.rot_world(arm, pb, AX, sg * mid); upd(); g_ = gap_cadeia(f_, j); pb.matrix_basis = M0; upd()
                if g_ >= 0.0003: lo = mid
                else: hi = mid
            ang = lo
        lim = {1: 80, 2: 100, 3: 75}[j]; ang = min(ang, lim)
        D.rot_world(arm, pb, AX, sg * ang); upd()
    co = pos_orig(); print('  dedo %s folgas (mm):' % f_, [round(gap_pts(G_DEDO[(f_, j)]) * 1000, 2) for j in (1, 2, 3)])

# polegar: ponta da polpa apoiada no centro da tampa do êmbolo (sem atravessar)
TH = ['finger1-1.R', 'finger1-2.R', 'finger1-3.R']
for b in TH: P[b].rotation_mode = 'QUATERNION'
def custo_pol():
    global co; co = pos_orig(); pts = co[np.concatenate([G_DEDO[('1', j)] for j in (1, 2, 3)])]; a = np.array(AX[:])
    v = pts - np.array(ORIG_S[:]); s = v @ a; r = np.linalg.norm(v - np.outer(s, a), axis=1)
    pen = np.where((s > Z_OMBRO) & (s < Z_ABA + 0.002), np.maximum(0, RB + 0.0006 - r), 0).max()          # cilindro
    pen = max(pen, np.where((r < 0.0240) & (s > Z_ABA - 0.0008) & (s < Z_ABA + 0.0030), 0.0015, 0).max())  # aba
    pen = max(pen, np.where((r < 0.0028) & (s > Z_ABA) & (s < Z_ABA + 0.010), np.maximum(0, 0.0028 - r), 0).max())   # haste logo acima da aba
    # polpa (falange da ponta) o mais perto possível do eixo, 12–32 mm acima da aba (onde a tampa pode ficar)
    pd = co[G_DEDO[('1', 3)]]; vp = pd - np.array(ORIG_S[:]); sp_ = vp @ a; rp = np.linalg.norm(vp - np.outer(sp_, a), axis=1)
    k = rp.argmin(); fora = max(0.0, (Z_ABA + 0.012) - sp_[k]) + max(0.0, sp_[k] - (Z_ABA + 0.032))
    return rp[k] * 40 + fora * 40 + pen * 400, rp[k], pen
ROT_AX = [AX, n, AX.cross(n).normalized()]
best = custo_pol(); stp = 16.0; print('polegar início: polpa a %.1f mm do eixo  pen %.2f mm' % (best[1] * 1000, best[2] * 1000))
while stp > 0.4:
    imp = False
    for b in TH:
        for ax in ROT_AX:
            for sg in (1, -1):
                M0 = P[b].matrix_basis.copy(); D.rot_world(arm, P[b], ax, sg * stp); upd(); c_ = custo_pol()
                if c_[0] < best[0]: best = c_; imp = True
                else: P[b].matrix_basis = M0; upd()
    if not imp: stp *= 0.6
print('polegar: polpa a %.1f mm do eixo  penetração %.2f mm  (%.0f s)' % (best[1] * 1000, best[2] * 1000, time.time() - T0))
# o êmbolo fica na altura do polegar: a tampa encosta 0,25 mm abaixo da polpa (o êmbolo corre dentro do cilindro; a haste não muda)
co = pos_orig(); a_ = np.array(AX[:])
pd = co[np.concatenate([G_DEDO[('1', j)] for j in (1, 2, 3)])]; vp = pd - np.array(ORIG_S[:]); sp_ = vp @ a_; rp = np.linalg.norm(vp - np.outer(sp_, a_), axis=1)
sob = sp_[(rp < 0.0142) & (sp_ > Z_ABA + 0.004)]
if len(sob):
    DZ = float(sob.min()) - 0.00025 - (Z_TAMPA + 0.0022); DZ = max(DZ, -(Z_ROLHA - Z_OMBRO - 0.008))
    for o_ in (rolha, haste, tampa): o_.location.z += DZ
    for v in soro.data.vertices:
        if v.co.z > Z_OMBRO + 0.001: v.co.z += DZ
    Z_ROLHA += DZ; Z_TAMPA += DZ; upd()
    print('êmbolo: tampa movida %.1f mm para encostar no polegar (soro de %.0f a %.0f mm)' % (DZ * 1000, Z_OMBRO * 1000, Z_ROLHA * 1000))
else: print('êmbolo: o polegar não ficou sobre a tampa')
POSE = {pb.name: [list(r) for r in pb.matrix_basis] for pb in P if pb.name.endswith('.R')}
json.dump({'pose': POSE}, open(os.path.join(OUT, 'pose_t4.json'), 'w'))
bpy.ops.object.mode_set(mode='OBJECT')
if os.environ.get('SO_PEGA'):
    if SUB: SUB.levels = LV_SUB
    cam_d = bpy.data.cameras.new('C'); cam = bpy.data.objects.new('C', cam_d); sc.collection.objects.link(cam); sc.camera = cam
    c = C_AX; cam.location = c - n * 0.0 + Vector((0, -0.30, 0.05)); cam.rotation_euler = (Vector(c) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = 60
    w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.5, 0.5, 0.5)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.use_denoising = True; w.color = (0.6, 0.6, 0.6)
    sc.render.resolution_x, sc.render.resolution_y = 540, 540
    for k_, loc in (('a', c + Vector((0, -0.30, 0.0))), ('b', c + Vector((0.30, 0, 0.0))), ('c', c + Vector((0, 0, 0.30)))):
        cam.location = loc; cam.rotation_euler = (Vector(c) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, 'pega_%s.png' % k_); bpy.ops.render.render(write_still=True)
    sys.exit(0)

# ======================================================================================================================
# CENA: coxa (pele de fora, mesma do W1/T1) com a ferida de entrada; a mão+seringa levadas para cima dela
# eixo da bala +X (entra na pele em x=0); "para cima" = -X; gravidade = +X.
# ======================================================================================================================
HOLE = Vector((0.0, 0.0, 0.0))
TILT = math.radians(float(os.environ.get('TILT', '24')))           # jato inclinado em relação à normal da pele
DW = Vector((math.cos(TILT), -0.55 * math.sin(TILT), -0.84 * math.sin(TILT))).normalized()   # jato vindo de trás/lado (+Y,+Z): a mão fica atrás da ferida, longe da câmera
BICO_D = 0.016                                                      # bico a 1,6 cm da pele
T_W = HOLE - DW * BICO_D
A_W = -DW                                                           # eixo da seringa no mundo (bico → êmbolo)
# giro em volta do eixo: o dorso da mão para a câmera (-Y) e o antebraço saindo para cima (-X)
dorso_s = -n; dorso_s = (dorso_s - AX * dorso_s.dot(AX)).normalized()
EL = math.radians(float(os.environ.get('ELEV', '18'))); AZ = math.radians(float(os.environ.get('AZ', '0')))
NP = DW.cross(Vector((1, 0, 0))).normalized()
if NP.y > 0: NP = -NP                                          # lado da câmera (−Y)
NP = (Quaternion(Vector((1, 0, 0)), AZ) @ NP).normalized()
C_DIR = (NP * math.cos(EL) + Vector((-1, 0, 0)) * math.sin(EL)).normalized()    # de frente para o plano jato×normal: a seringa aparece inteira, em diagonal
melhor = None
for k in range(72):
    ang = 2 * math.pi * k / 72
    ref = Vector((0, -1, 0)); b_w = (ref - A_W * ref.dot(A_W)).normalized(); b_w = (Quaternion(A_W, ang) @ b_w).normalized()
    Rs = Matrix((AX, dorso_s, AX.cross(dorso_s))).transposed(); Rw = Matrix((A_W, b_w, A_W.cross(b_w))).transposed()
    R = (Rw @ Rs.inverted()).to_4x4(); M = Matrix.Translation(T_W) @ R @ Matrix.Translation(-ORIG_S)
    cot = M @ W('lowerarm01.R'); pun = M @ W('wrist.R')
    sc_ = cot.x * 3 + max(0.0, pun.x + 0.03) * 10 - cot.y * 1.5 - b_w.dot(C_DIR) * 0.6      # cotovelo alto (−X) e para trás; dorso da mão virado para a câmera
    if melhor is None or sc_ < melhor[0]: melhor = (sc_, M, ang)
M_LEVA = melhor[1]; print('giro em volta do eixo: %.0f°' % math.degrees(melhor[2]))
arm.matrix_world = M_LEVA @ arm.matrix_world; SER.matrix_world = M_LEVA @ SER.matrix_world; upd()
ORIG_S = M_LEVA @ ORIG_S; AX = (M_LEVA.to_3x3() @ AX).normalized(); co = pos_orig()
print('punho em x = %.1f mm, cotovelo em x = %.1f mm (acima da pele = negativo)' % (W('wrist.R').x * 1000, W('lowerarm01.R').x * 1000))

# ---------------- luva de nitrilo azul: material nas faces da mão até ~5 cm acima do punho + punho enrolado (anel fino por fora)
WR0, EL0 = W('wrist.R'), W('lowerarm01.R'); FA = (WR0 - EL0).normalized()
def m_luva():
    m = bpy.data.materials.new('LuvaNitrilo'); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.03, 0.11, 0.42, 1); b.inputs['Roughness'].default_value = 0.40
    b.inputs['Subsurface Weight'].default_value = 0.12; b.inputs['Subsurface Radius'].default_value = (0.002, 0.003, 0.006)
    b.inputs['Sheen Weight'].default_value = 0.0
    b.inputs['Specular IOR Level'].default_value = 0.45; b.inputs['Coat Weight'].default_value = 0.08
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2600; nz.inputs['Detail'].default_value = 4
    L(tc.outputs['Object'], nz.inputs['Vector']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12; bp.inputs['Distance'].default_value = 0.00008
    L(nz.outputs['Fac'], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    # rugas finas nos nós dos dedos (onde a luva estica e dobra): onda anisotrópica bem fraca
    return m
M_LUVA = m_luva(); body.data.materials.append(M_LUVA); ML = len(body.data.materials) - 1
me0 = body.data; Mw = body.matrix_world
# posição pousada (rest) não serve: usa a posição avaliada de cada vértice (mesma ordem da malha original, sem MASK/SUB)
for m in body.modifiers:
    if m.name == 'SoMao': m.show_viewport = False
if SUB: SUB.levels = 0
dg = bpy.context.evaluated_depsgraph_get(); eb = body.evaluated_get(dg); mev = eb.to_mesh()
PV = [Mw @ v.co for v in mev.vertices]; eb.to_mesh_clear()
body.modifiers['SoMao'].show_viewport = True
CUF = 0.050
def na_luva(p): return (p - WR0).dot(-FA) < CUF
for pl in me0.polygons:
    if all(i in ORIG for i in pl.vertices) and na_luva(sum((PV[i] for i in pl.vertices), Vector()) / len(pl.vertices)): pl.material_index = ML
if SUB: SUB.levels = LV_SUB
# punho da luva: faixa de 7 mm da pele na borda, copiada da malha final e inflada 0,7 mm (não encosta por dentro)
dg = bpy.context.evaluated_depsgraph_get(); eb = body.evaluated_get(dg); mf = eb.to_mesh()
bm = bmesh.new(); bm.from_mesh(mf); eb.to_mesh_clear(); bm.transform(Mw)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (CUF - 0.007 < (f.calc_center_median() - WR0).dot(-FA) < CUF + 0.0005)], context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.normal_update()
for v in bm.verts: v.co = v.co + v.normal * 0.0007
me = bpy.data.meshes.new('PunhoLuva'); bm.to_mesh(me); cuff = bpy.data.objects.new('PunhoLuva', me); sc.collection.objects.link(cuff)
sl = cuff.modifiers.new('Esp', 'SOLIDIFY'); sl.thickness = 0.0009; sl.offset = 1; sl.use_even_offset = True; sl.use_quality_normals = True; cuff.data.materials.append(M_LUVA)
for p_ in cuff.data.polygons: p_.use_smooth = True
print('punho da luva: %d faces' % len(cuff.data.polygons))

# ---------------- pele da coxa com a ferida de entrada (furo 3,6 mm + anel de abrasão vermelho-escuro) e o túnel escuro por baixo
pele = X.pele_externa(dent=0.0, tip_x=None, size=0.30, n=520)
bm = bmesh.new(); bm.from_mesh(pele.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if math.hypot(f.calc_center_median().y, f.calc_center_median().z) < 0.0036], context='FACES')
bm.to_mesh(pele.data); bm.free()
pm = pele.data.materials[0]; nt = pm.node_tree; N = nt.nodes; L = nt.links.new; bp_ = N['Principled BSDF']
src_ = bp_.inputs['Base Color'].links[0].from_socket if bp_.inputs['Base Color'].links else None
tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sp.inputs[0])
def _m(op, a, b_=None, v=None):
    n_ = N.new('ShaderNodeMath'); n_.operation = op
    if isinstance(a, float): n_.inputs[0].default_value = a
    else: L(a, n_.inputs[0])
    if b_ is not None: L(b_, n_.inputs[1])
    elif v is not None: n_.inputs[1].default_value = v
    return n_.outputs[0]
rr = _m('SQRT', _m('ADD', _m('MULTIPLY', sp.outputs['Y'], sp.outputs['Y']), _m('MULTIPLY', sp.outputs['Z'], sp.outputs['Z'])))
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900; L(tc.outputs['Object'], nz.inputs['Vector'])
rr2 = _m('ADD', rr, _m('MULTIPLY', _m('SUBTRACT', nz.outputs['Fac'], v=0.5), v=0.0012))
anel = _m('SUBTRACT', 1.0, _m('SMOOTHSTEP' if False else 'GREATER_THAN', rr2, v=0.0052))
mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L(anel, mx.inputs[0]); mx.inputs[7].default_value = (0.24, 0.05, 0.035, 1)
if src_: L(src_, mx.inputs[6])
else: mx.inputs[6].default_value = bp_.inputs['Base Color'].default_value
L(mx.outputs[2], bp_.inputs['Base Color'])
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=0.0033, radius2=0.0030, depth=0.028)
bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'Y')); bmesh.ops.translate(bm, verts=bm.verts, vec=(0.0012 + 0.014, 0, 0))
c_ = bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=0.0030); bmesh.ops.rotate(bm, verts=c_['verts'], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'Y'))
bmesh.ops.translate(bm, verts=c_['verts'], vec=(0.0292, 0, 0)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
for f in bm.faces: f.normal_flip()                       # vista de dentro
me = bpy.data.meshes.new('TunelFora'); bm.to_mesh(me); tun = bpy.data.objects.new('TunelFora', me); sc.collection.objects.link(tun); tun.data.materials.append(X.mat_tunel())

# ---------------- água: jato (coluna coerente do bico até dentro da ferida), poça na boca da ferida e filete descendo a curva da coxa
def xs(y, z): return y * y / (2 * 0.085)               # superfície da pele (topo) — mesma fórmula de coxa.pele_externa
M_AGUA = mat_agua('AguaSoro')
a0 = ORIG_S + AX * 0.0; a1 = HOLE + DW * 0.0025        # do bico até 2,5 mm dentro do túnel
bm = bmesh.new(); nseg, nr = 60, 20; rings = []; rng = np.random.default_rng(7)
for i in range(nseg + 1):
    t = i / nseg; c = a0.lerp(a1, t); r = 0.00100 * (1 - 0.15 * t) * (1 + 0.06 * math.sin(t * 31 + 1.2))
    u = DW.cross(Vector((0, 0, 1))).normalized(); v = DW.cross(u).normalized()
    rings.append([bm.verts.new(c + (u * math.cos(2 * math.pi * k / nr) + v * math.sin(2 * math.pi * k / nr)) * r) for k in range(nr)])
for ra, rb in zip(rings, rings[1:]):
    for k in range(nr): bm.faces.new((ra[k], ra[(k + 1) % nr], rb[(k + 1) % nr], rb[k]))
bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
me = bpy.data.meshes.new('Jato'); bm.to_mesh(me); jato = bpy.data.objects.new('Jato', me); sc.collection.objects.link(jato); jato.data.materials.append(M_AGUA)
for p_ in jato.data.polygons: p_.use_smooth = True
def mat_filme(name, tint=(1, 1, 1)):
    """película fina de água sobre a pele: transparente (a pele aparece igual) + reflexo especular pelo Fresnel."""
    m = bpy.data.materials.new(name); nt = m.node_tree; N = nt.nodes; L = nt.links.new
    for n_ in list(N):
        if n_.type != 'OUTPUT_MATERIAL': N.remove(n_)
    out = [n_ for n_ in N if n_.type == 'OUTPUT_MATERIAL'][0]
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*tint, 1)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.12
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.05
    mx = N.new('ShaderNodeMixShader'); L(lw.outputs['Fresnel'], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(gl.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs['Surface'])
    return m
M_FILME = mat_filme('FilmeAgua'); M_FILME_R = mat_filme('FilmeAguaRosado', (1.0, 0.80, 0.78))
def lamina(name, h_fn, nu=90, nv=90, y0=-0.01, y1=0.01, z0=-0.01, z1=0.01, folga=0.00005):
    """lâmina de água sobre a pele (superfície de cima): x = pele − folga − h(y,z); onde h acaba a borda encosta 50 µm acima da pele."""
    bm = bmesh.new(); T = {}
    for i in range(nu + 1):
        for j in range(nv + 1):
            y = y0 + (y1 - y0) * i / nu; z = z0 + (z1 - z0) * j / nv; h = h_fn(y, z)
            if h <= 0.0: continue
            T[i, j] = bm.verts.new((xs(y, z) - folga - h, y, z))
    for i in range(nu):
        for j in range(nv):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if all(k in T for k in q): bm.faces.new([T[k] for k in q])
    for f in bm.faces:
        if f.normal.x > 0: f.normal_flip()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(M_AGUA)
    for p_ in o.data.polygons: p_.use_smooth = True
    return o
def h_poca(y, z):
    r = math.hypot(y, z); R = 0.0060 + 0.0009 * math.sin(math.atan2(z, y) * 3 + 0.5) + 0.0006 * math.sin(math.atan2(z, y) * 5)
    if r >= R: return 0.0
    u = r / R; dip = 0.00025 * math.exp(-(r / 0.0022) ** 2)            # o jato afunda o centro
    return max(0.00002, 0.00030 * math.sqrt(1 - u * u) - dip + 0.00002)
def h_filete(y, z):
    if y > -0.004 or y < -0.031: return 0.0
    t = (-0.004 - y) / 0.027; zc = 0.0012 * math.sin(t * 4.0) + 0.0006 * t; w = 0.0026 * (1 - 0.35 * t) + 0.0003 * math.sin(t * 17)
    d = abs(z - zc) / w
    if d >= 1: return 0.0
    return 0.00022 * math.sqrt(1 - d * d) * (1 - 0.2 * t) + 0.00002
M_ROSA = mat_agua('SoroRosado'); _b = M_ROSA.node_tree.nodes['Principled BSDF']; _b.inputs['Base Color'].default_value = (1.0, 0.70, 0.68, 1)
poca = lamina('Poca', h_poca, y0=-0.008, y1=0.008, z0=-0.008, z1=0.008, nu=120, nv=120)
poca.data.materials[0] = M_FILME_R
filete = lamina('Filete', h_filete, y0=-0.032, y1=-0.003, z0=-0.004, z1=0.005, nu=150, nv=70); filete.data.materials[0] = M_FILME

# ---------------- gaze dobrada encostada na pele, recebendo o filete (mancha molhada na borda)
def m_gaze():
    m = bpy.data.materials.new('Gaze'); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.85; b.inputs['Subsurface Weight'].default_value = 0.35; b.inputs['Subsurface Radius'].default_value = (0.002, 0.002, 0.002)
    b.inputs['Sheen Weight'].default_value = 0.5
    tc = N.new('ShaderNodeTexCoord'); w1 = N.new('ShaderNodeTexWave'); w2 = N.new('ShaderNodeTexWave')
    for w_, d_ in ((w1, 'Y'), (w2, 'Z')):
        w_.wave_type = 'BANDS'; w_.bands_direction = d_; w_.inputs['Scale'].default_value = 900; w_.inputs['Distortion'].default_value = 1.5; L(tc.outputs['Object'], w_.inputs['Vector'])
    mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L(w1.outputs['Fac'], mx.inputs[0]); L(w2.outputs['Fac'], mx.inputs[1])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5; bp.inputs['Distance'].default_value = 0.0002; L(mx.outputs[0], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    # molhado: perto da borda onde o filete chega (y ≈ -0,029, z ≈ 0,002)
    sp = N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sp.inputs[0])
    def mt(op, a, b_=None, v=None):
        n_ = N.new('ShaderNodeMath'); n_.operation = op; L(a, n_.inputs[0])
        if b_ is not None: L(b_, n_.inputs[1])
        elif v is not None: n_.inputs[1].default_value = v
        return n_.outputs[0]
    dy = mt('SUBTRACT', sp.outputs['Y'], v=-0.029); dz = mt('SUBTRACT', sp.outputs['Z'], v=0.002)
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 300; L(tc.outputs['Object'], nz.inputs['Vector'])
    dd = mt('ADD', mt('SQRT', mt('ADD', mt('MULTIPLY', dy, dy), mt('MULTIPLY', dz, dz))), mt('MULTIPLY', mt('SUBTRACT', nz.outputs['Fac'], v=0.5), v=0.004))
    mol = mt('LESS_THAN', dd, v=0.0085)
    cm = N.new('ShaderNodeMix'); cm.data_type = 'RGBA'; L(mol, cm.inputs[0]); cm.inputs[6].default_value = (0.90, 0.89, 0.86, 1); cm.inputs[7].default_value = (0.70, 0.71, 0.72, 1)
    L(cm.outputs[2], b.inputs['Base Color'])
    rg = N.new('ShaderNodeMath'); rg.operation = 'SUBTRACT'; rg.inputs[0].default_value = 0.85; L(mt('MULTIPLY', mol, v=0.55), rg.inputs[1]); L(rg.outputs[0], b.inputs['Roughness'])
    return m
bm = bmesh.new(); nu_, nv_ = 90, 90; G2 = {}; rng = np.random.default_rng(3)
for i in range(nu_ + 1):
    for j in range(nv_ + 1):
        y = -0.0295 - 0.042 * i / nu_; z = -0.024 + 0.046 * j / nv_
        ruga = 0.0006 * max(0, math.sin(i * 0.21 + j * 0.05)) ** 3 + 0.0004 * max(0, math.sin(j * 0.17 - i * 0.03 + 1)) ** 3
        G2[i, j] = bm.verts.new((xs(y, z) - 0.00025 - ruga, y, z))
for i in range(nu_):
    for j in range(nv_): bm.faces.new((G2[i, j], G2[i + 1, j], G2[i + 1, j + 1], G2[i, j + 1]))
for f in bm.faces:
    if f.normal.x > 0: f.normal_flip()
me = bpy.data.meshes.new('Gaze'); bm.to_mesh(me); gaze = bpy.data.objects.new('Gaze', me); sc.collection.objects.link(gaze); gaze.data.materials.append(m_gaze())
sg_ = gaze.modifiers.new('Esp', 'SOLIDIFY'); sg_.thickness = 0.0022; sg_.offset = 1
bvg = gaze.modifiers.new('Borda', 'BEVEL'); bvg.width = 0.0008; bvg.segments = 3; bvg.limit_method = 'ANGLE'
for p_ in gaze.data.polygons: p_.use_smooth = True

# ---------------- respingos: partículas com gravidade (+X) saindo da boca da ferida, colidindo com a pele
sc.gravity = (9.81, 0.0, 0.0)
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=16, radius=0.0025)
bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, 'Y'))
bmesh.ops.translate(bm, verts=bm.verts, vec=(-0.0006, 0, 0))
me = bpy.data.meshes.new('Emissor'); bm.to_mesh(me); emi = bpy.data.objects.new('Emissor', me); sc.collection.objects.link(emi)
for f in emi.data.polygons: pass
emi.hide_render = True
ps = emi.modifiers.new('Resp', 'PARTICLE_SYSTEM').particle_system.settings
ps.count = 22; ps.frame_start = 8; ps.frame_end = 16; ps.lifetime = 40; ps.emit_from = 'FACE'
ps.normal_factor = 0.50; ps.factor_random = 0.30; ps.mass = 0.00001; ps.particle_size = 0.00035; ps.size_random = 0.6
ps.render_type = 'NONE'; ps.use_rotations = False; ps.physics_type = 'NEWTON'; ps.timestep = 0.002; ps.subframes = 4
emi.particle_systems[0].seed = 11
co_ = pele.modifiers.new('Colisao', 'COLLISION'); pele.collision.thickness_outer = 0.0004; pele.collision.damping = 0.9; pele.collision.friction_factor = 0.9
if emi.data.polygons[0].normal.x > 0: emi.data.flip_normals()
F_T = 16
for f in range(1, F_T + 1): sc.frame_set(f)
pss = emi.evaluated_get(bpy.context.evaluated_depsgraph_get()).particle_systems[0]
got = [(Vector(p.location), p.size, Vector(p.velocity)) for p in pss.particles if p.alive_state == 'ALIVE']
print('respingos vivos no quadro %d: %d' % (F_T, len(got)))
bm = bmesh.new()
for c, r, vel in got:
    if c.x > xs(c.y, c.z) - r - 0.0002: continue                   # pousou na pele: vira parte da poça (não desenha bolinha enterrada)
    e = 1 + min(2.5, vel.length * 0.9)                              # gota alongada na direção do movimento
    M = Matrix.Translation(c) @ Vector((0, 0, 1)).rotation_difference(vel.normalized() if vel.length > 1e-6 else Vector((0, 0, 1))).to_matrix().to_4x4() @ Matrix.Diagonal((r, r, r * e, 1))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=M)
for f in bm.faces: f.smooth = True
me = bpy.data.meshes.new('Respingos'); bm.to_mesh(me); resp = bpy.data.objects.new('Respingos', me); sc.collection.objects.link(resp); resp.data.materials.append(M_AGUA)
print('respingos desenhados: %d' % (len(resp.data.polygons) // 80))
pele.modifiers.remove(co_)

# ---------------- bermuda jeans desfocada (mesma do T1), luz, câmera
mj = bpy.data.materials.new('Jeans'); bb = mj.node_tree.nodes['Principled BSDF']; bb.inputs['Base Color'].default_value = (0.10, 0.16, 0.30, 1); bb.inputs['Roughness'].default_value = 0.9
jn = None
area = X.luzes((0, 0, 0))
w = sc.world; Nw = w.node_tree.nodes; env = Nw.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(X.HDRI_RUA); w.node_tree.links.new(env.outputs[0], Nw['Background'].inputs[0]); Nw['Background'].inputs[1].default_value = 1.1
area('Janela', (-0.16, -0.14, 0.10), 0.30, 6.0, (1.0, 0.92, 0.82)); area('Fill', (-0.10, -0.25, -0.15), 0.5, 3.0, (0.88, 0.92, 1.0))
area('Rim', (-0.12, 0.20, -0.05), 0.15, 5.0, (1.0, 0.96, 0.9)); area('Topo', (-0.30, 0.0, 0.0), 0.35, 3.5, (1.0, 0.98, 0.95))
cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam; cam_d.clip_start = 0.002
CONTRA = True
def look(loc, tgt, lens, fstop, foco=None, up=(-1, 0, 0)):
    f = (Vector(tgt) - Vector(loc)).normalized(); r_ = f.cross(Vector(up)).normalized(); u_ = r_.cross(f)
    cam.matrix_world = Matrix.Translation(loc) @ Matrix((r_, u_, -f)).transposed().to_4x4(); cam_d.lens = lens
    cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = fstop; cam_d.dof.focus_distance = foco or (Vector(tgt) - Vector(loc)).length
TG = HOLE.lerp(ORIG_S + AX * 0.030, float(os.environ.get('TGK', '0.38')))
DIST = float(os.environ.get('DIST', '0.17'))
CPOS = TG + C_DIR * DIST
look(CPOS, TG, float(os.environ.get('LENS', '50')), 9, foco=(CPOS - HOLE.lerp(ORIG_S, 0.5)).length)
ct = area('ContraJato', tuple(HOLE - C_DIR * 0.14 + Vector((-0.06, 0, 0))), 0.05, 2.5, (1.0, 0.98, 0.95))   # contraluz: o jato e as gotas brilham contra a pele
print('câmera: alvo %s  pos %s' % (tuple(round(v, 3) for v in TG), tuple(round(v, 3) for v in CPOS)))

# ---------------- checagens: contato (tools/check_contact.py) + autocolisão do corpo (tools/check_corpo.py) + dedos × dedos
upd()
exec(open('/home/user/Teste/tools/check_contact.py').read())
CK = ContactCheck(fps=30, tol_mm=0.05, unit_mm=1000)
SERP = [cil, aba, rolha, haste, tampa]
CK.pair('seringa × mão (luva)', cil, [body], mode='ray'); CK.pair('aba × mão', aba, [body], mode='ray'); CK.pair('tampa × polegar', tampa, [body], mode='ray')
CK.pair('mão × seringa', body, SERP, mode='ray')
CK.pair('seringa × pele', cil, [pele], mode='ray'); CK.pair('mão × pele', body, [pele], mode='ray')
CK.pair('jato × seringa/mão', jato, [body, aba, rolha, tampa], mode='ray')
CK.pair('poça × pele', poca, [pele], mode='ray'); CK.pair('filete × pele', filete, [pele], mode='ray'); CK.pair('gaze × pele', gaze, [pele], mode='ray')
CK.pair('respingos × pele', resp, [pele], mode='ray'); CK.pair('punho da luva × antebraço', body, [cuff], mode='ray')
CK.pair('túnel × pele', tun, [pele], mode='ray')
CK.camera(cam, [pele, body, gaze] + SERP); CK.frame(F_T)
CK.report(os.path.join(OUT, 'contato_T4.md'), 'Contato — T4 (20,40 s): mão de luva + seringa + soro + gaze × pele, câmera')
exec(open('/home/user/Teste/tools/check_corpo.py').read())
R = corpo_check(arm, [body], tol_mm=0.3); linhas, ok_c = corpo_relatorio(R, 'T4 (20,40 s) — mão direita de luva segurando a seringa')
# dedos × dedos (o check_corpo junta a mão inteira numa parte só): faces separadas por dedo, cruzamento + profundidade
if SUB: SUB.levels = LV_SUB
dg = bpy.context.evaluated_depsgraph_get(); eb = body.evaluated_get(dg); mf = eb.to_mesh()
gi_ = {g.name: g.index for g in body.vertex_groups}; oss_ = {gi_[b] for b in OSSOS if b in gi_}; gname = {v: k for k, v in gi_.items()}
def dedo_de(v):
    gs = [g for g in v.groups if g.group in oss_ and g.weight > 0]
    if not gs: return None
    nm = gname[max(gs, key=lambda g: g.weight).group]
    return ('d' + nm[6]) if nm.startswith('finger') and nm.endswith('.R') else None
VD = [dedo_de(v) for v in mf.vertices]; VW = [body.matrix_world @ v.co for v in mf.vertices]
PARTS = {}
for pl in mf.polygons:
    ds = {VD[i] for i in pl.vertices}
    if len(ds) == 1 and None not in ds: PARTS.setdefault(ds.pop(), []).append(tuple(pl.vertices))
eb.to_mesh_clear()
TREES = {k: BVHTree.FromPolygons(VW, fs) for k, fs in PARTS.items()}
dd_lin = []; dd_ok = True
for a_ in sorted(TREES):
    for b_ in sorted(TREES):
        if a_ >= b_: continue
        ov = TREES[a_].overlap(TREES[b_]); prof = 0.0
        if ov:
            vs_ = {i for f in PARTS[a_] for i in f}
            for i in vs_:
                loc, nn, fi, d = TREES[b_].find_nearest(VW[i], 0.01)
                if loc is not None and (VW[i] - loc).dot(nn) < 0: prof = max(prof, -(VW[i] - loc).dot(nn))
        ok_ = (not ov) or prof * 1000 <= 0.3
        dd_ok &= ok_; dd_lin.append('- dedo %s × dedo %s: %d faces cruzando, profundidade %.2f mm — %s' % (a_[1], b_[1], len(ov), prof * 1000, 'PASSOU' if ok_ else 'FALHOU'))
with open(os.path.join(OUT, 'corpo_T4.md'), 'w') as fh:
    fh.write('\n'.join(linhas) + '\n\n### Dedos × dedos (tolerância 0,3 mm: dedos vizinhos apertados na seringa encostam, a pele cede)\n' + '\n'.join(dd_lin) +
             '\n\n**Dedos × dedos: %s**\n' % ('PASSOU' if dd_ok else 'FALHOU'))
print('CORPO', 'PASSOU' if ok_c else 'FALHOU', '| DEDOS', 'PASSOU' if dd_ok else 'FALHOU')
print(open(os.path.join(OUT, 'contato_T4.md')).read()[-1500:])

r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 12; sc.cycles.transmission_bounces = 12
r.resolution_x, r.resolution_y = int(1080 * RS), int(1920 * RS); r.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = float(os.environ.get('EXPO', 0.0))
r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 2))
# ======================================================================================================================
# ANIM=1: beat 7 animado (18,40–21,35 s do vídeo = quadros 552–640), quadro a quadro, retomável. Saída OUT/f_%04d.png.
#   a mão+seringa chegam com freio, HESITAM 0,25 s tremendo (antecipação, Seção 16) e só então o jato sai; o jato cresce do bico
#   até a ferida, os respingos saem com gravidade e colidem com a pele, a poça se espalha, o filete desce e a gaze molha.
if os.environ.get('ANIM'):
    import importlib
    sys.path.insert(0, '/home/user/Teste/tools'); import camera_num as CN
    FA0, FA1 = int(os.environ.get('AF0', 552)), int(os.environ.get('AF1', 641))
    def ss_(a, b, x):
        x = min(1.0, max(0.0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
    T_CHEGA, T_HES, T_JATO, T_BATE = 19.05, 19.12, 19.12, 19.27
    rngt = np.random.default_rng(3); PERP = A_W.cross(Vector((1, 0, 0))).normalized()
    def off_mao(t):
        if t < T_CHEGA: d = 0.012 * (1 - CN.bezier('pico_suave', (t - 18.40) / (T_CHEGA - 18.40)))
        else: d = 0.0
        tr = 0.00022 * math.sin(2 * math.pi * 9.0 * t) * ss_(T_CHEGA - 0.15, T_CHEGA - 0.05, t) * (1 - ss_(T_HES - 0.04, T_HES + 0.02, t))
        return A_W * d + PERP * tr
    G = [arm, SER, cuff]; BASE = {o.name: o.matrix_world.copy() for o in G}
    # jato: anéis (nseg+1) x nr; guarda as posições de base
    JV = [v.co.copy() for v in jato.data.vertices]; NR_ = 20; NS_ = len(JV) // NR_ - 1
    # respingos vivos: troca o objeto estático pela simulação (instâncias de esfera), colisão na pele
    resp.hide_render = True; resp.hide_viewport = True
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(0, 0, -1)); gota = bpy.context.object; gota.name = 'GotaInst'; gota.data.materials.append(M_AGUA)
    for p_ in gota.data.polygons: p_.use_smooth = True
    gota.hide_render = True
    co_ = pele.modifiers.new('Colisao', 'COLLISION'); pele.collision.thickness_outer = 0.0004; pele.collision.damping = 0.9; pele.collision.friction_factor = 0.9
    LF_HIT = int(round(T_BATE * 30)) - FA0 + 1
    ps.frame_start = LF_HIT; ps.frame_end = LF_HIT + 8; ps.lifetime = 200; ps.render_type = 'OBJECT'; ps.instance_object = gota; ps.particle_size = 0.00035
    emi.particle_systems[0].point_cache.frame_end = 400
    gnode = [n_ for n_ in gaze.data.materials[0].node_tree.nodes if n_.type == 'MATH' and n_.operation == 'LESS_THAN'][0]
    def h_poca_k(k):
        return lambda y, z: h_poca(y / k, z / k) * (0.55 + 0.45 * k)
    def h_filete_k(k):
        yf = -0.004 - 0.027 * k
        return lambda y, z: 0.0 if y < yf else h_filete(y, z) * min(1.0, ((y - yf) / 0.0025)) ** 0.5
    # câmera: M10 chega no "ferida" (20,41) no enquadramento do T4; depois deriva 1,00→1,06 com deslize (pico_suave)
    RT_ = C_DIR.cross(Vector((-1, 0, 0))).normalized(); UPc = Vector((-1, 0, 0))
    def cam_t(t):
        e1 = CN.bezier('pico', (t - 18.00) / (20.41 - 18.00)); e2 = CN.bezier('pico_suave', (t - 20.10) / (21.60 - 20.10))
        dist = DIST * (0.80 + 0.20 * e1) / (1.0 + 0.06 * e2); L_ = TG + C_DIR * dist + UPc * 0.012 * (1 - e1) + RT_ * 0.006 * e2
        ph = 2 * math.pi * t / 6.5 + 0.35 * math.sin(0.55 * t); f_ = (TG - L_).normalized(); r_ = f_.cross(UPc).normalized(); u_ = r_.cross(f_)
        L_ = L_ + (r_ * math.cos(ph) + u_ * math.sin(ph)) * 0.004
        return L_, TG.copy(), 50.0
    if os.environ.get('CAMTEST'):
        ser = CN.speed_series(cam_t, 18.40, 21.35, 30); rows, vs, gap = CN.speed_test(ser)
        L = ['## luva (18,40–21,35 s)', '', '| pico A | pico B | vale | razão | resultado |', '|---|---|---|---|---|']
        for (ta, va, tb, vb, tj, vj, r_, okk) in rows: L.append('| %.2f s | %.2f s | %.2f s (%.3f) | %.0f%% | %s |' % (ta, tb, tj, vj, r_ * 100, 'PASSOU' if okk else 'FALHOU'))
        L.append('- velocidade mínima %.3f/s — **%s**' % (min(vs), 'PASSOU' if all(r_[7] for r_ in rows) and min(vs) > 0.005 else 'FALHOU'))
        open(os.path.join(OUT, 'camtest_luva.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
    os.makedirs(OUT, exist_ok=True); relA = open(os.path.join(OUT, 'contato_luva.md'), 'a'); MAOV = []
    pc_obj = [None, None]
    for f in range(FA0, FA1):
        t = f / 30.0; lf = f - FA0 + 1
        o_ = off_mao(t)
        for o in G: o.matrix_world = Matrix.Translation(o_) @ BASE[o.name]
        MAOV.append((t, tuple(o_)))
        kj = CN.bezier('freio', (t - T_JATO) / (T_BATE - T_JATO)); jato.hide_render = kj <= 0.0
        if kj > 0:
            for i in range(NS_ + 1):
                ti = i / NS_; src = min(ti, kj); ii = src * NS_; i0 = min(int(ii), NS_ - 1); u = ii - i0
                for k in range(NR_):
                    a = JV[i0 * NR_ + k]; b = JV[(i0 + 1) * NR_ + k]; c = a.lerp(b, u)
                    ax_c = ORIG_S.lerp(HOLE + DW * 0.0025, src) + o_
                    wob = 1.0 + 0.05 * math.sin(31 * ti - 40 * t) * min(1, ti * 5)
                    jato.data.vertices[i * NR_ + k].co = ax_c + (c - ORIG_S.lerp(HOLE + DW * 0.0025, src)) * wob
            jato.data.update()
        kp = ss_(T_BATE - 0.02, 20.10, t); kf = ss_(19.90, 20.95, t)
        for nm_, idx_ in (('Poca', 0), ('Filete', 1)):
            ob_ = bpy.data.objects.get(nm_)
            if ob_: bpy.data.objects.remove(ob_)
        poca = lamina('Poca', h_poca_k(max(kp, 0.02)), y0=-0.008, y1=0.008, z0=-0.008, z1=0.008, nu=120, nv=120) if kp > 0.02 else None
        if poca: poca.data.materials[0] = M_FILME_R
        filete = lamina('Filete', h_filete_k(kf), y0=-0.032, y1=-0.003, z0=-0.004, z1=0.005, nu=150, nv=70) if kf > 0.03 else None
        if filete: filete.data.materials[0] = M_FILME
        gnode.inputs[1].default_value = 0.0085 * ss_(20.80, 21.30, t)
        sc.frame_set(lf)
        Lc, Tc, Ln = cam_t(t); look(Lc, Tc, Ln, 9, foco=(Lc - HOLE.lerp(ORIG_S, 0.5)).length)
        upd()
        fp = os.path.join(OUT, 'f_%04d.png' % f)
        CKa = ContactCheck(fps=30, tol_mm=0.05, unit_mm=1000)
        CKa.pair('seringa × pele', cil, [pele], mode='ray'); CKa.pair('mão × pele', body, [pele], mode='ray'); CKa.pair('mão × gaze', body, [gaze], mode='ray')
        if kj > 0: CKa.pair('jato × seringa/mão', jato, [body, aba, rolha, tampa], mode='ray')
        if poca: CKa.pair('poça × pele', poca, [pele], mode='ray')
        if filete: CKa.pair('filete × pele', filete, [pele], mode='ray')
        CKa.camera(cam, [pele, body, gaze] + SERP); CKa.frame(f)
        ok = CKa.report(None, 'q%d' % f)
        relA.write('q%04d (%.2f s): %s\n' % (f, t, 'ok' if ok else 'FALHOU ' + '; '.join('%s %s' % (nm, msg) for _, _, nm, msg in CKa.fails[:4]))); relA.flush()
        if os.path.exists(fp) or os.environ.get('NORENDER'): continue
        sc.render.filepath = fp; bpy.ops.render.render(write_still=True); print('QUADRO %d (%.2f s)' % (f, t))
    relA.close()
    # Seção 16 — antecipação: velocidade da mão antes do jato
    ts_ = np.array([m[0] for m in MAOV]); P_ = np.array([m[1] for m in MAOV]); v_ = np.r_[0, np.linalg.norm(np.diff(P_, axis=0), axis=1)] * 30
    vmax = v_[ts_ < T_CHEGA].max() if (ts_ < T_CHEGA).any() else 0
    quase = ts_[(ts_ > T_CHEGA - 0.2) & (ts_ < T_JATO) & (v_ < 0.2 * max(vmax, 1e-9))]
    dur = (quase.max() - quase.min() + 1 / 30) if len(quase) else 0.0
    open(os.path.join(OUT, 'movimento_luva.md'), 'w').write('# Seção 16 — luva + seringa (beat 7)\n\n- Antecipação antes do jato (%.2f s): mão quase parada (abaixo de 20%% da velocidade de chegada, %.0f mm/s), tremendo 0,2 mm, de %.2f a %.2f s = **%.2f s** — %s\n- Roupa: só a luva (pano justo na mão, sem barra solta); recuo: não há impacto neste beat.\n' % (
        T_JATO, vmax * 1000, quase.min() if len(quase) else 0, quase.max() if len(quase) else 0, dur, 'PASSOU' if 0.15 <= dur <= 0.35 else 'FALHOU'))
    sys.exit(0)
if os.environ.get('NORENDER'): sys.exit(0)
t0 = time.time(); r.filepath = os.path.join(OUT, 'T4.png'); bpy.ops.render.render(write_still=True); print('OK T4 %.0f s' % (time.time() - t0))
