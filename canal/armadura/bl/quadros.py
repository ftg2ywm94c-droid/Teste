# Armadura — quadros de teste do storyboard (personagem fixo com a armadura aprovada).
#   blender -b -P quadros.py -- <saida> <gancho|climax|manopla|axila> [spp] [res_scale]
# gancho  = beat 1 (2,45 s): fio da lâmina no peitoral, campo desfocado atrás.
# climax  = beat 5 (14,45 s): corte transversal do peito, placa / acolchoado / pele / músculo / costelas.
# manopla = beat 7 (22,00 s): manopla do atacante fechada no meio da lâmina.
# axila   = beat 9 (30,45 s): corte na altura da axila, a ponta encostada na malha da fresta.
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
argv = sys.argv[sys.argv.index('--') + 1:]
OUT, SHOT = argv[0], argv[1]; SPP = int(argv[2]) if len(argv) > 2 else 32; RS = float(argv[3]) if len(argv) > 3 else 0.5
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='/home/user/Teste/assets/personagem-raio-x.blend')
sys.path.insert(0, '/home/user/Teste/.claude/skills/zack-history-short/scripts'); import doc_pose as D
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'armadura_personagem.py')).read())
sc = bpy.context.scene; arm = bpy.data.objects['Raio_rig']; body = bpy.data.objects['Raio_body']; P = arm.pose.bones
def upd(): bpy.context.view_layer.update()
def nrm(*v): return Vector(v).normalized()
def dg(): return bpy.context.evaluated_depsgraph_get()
A = vestir()
PEC = A['pecas'] + A['bordas']; GB = A['gambeson']; COU = A['couraca']

# ------------------------------------------------------------------ pose
BRACO_SOBE = SHOT in ('axila',)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
for s, sg in (('L', 1), ('R', -1)):
    if BRACO_SOBE and s == 'R':
        D.aim(arm, P['upperarm01.' + s], nrm(-0.86, -0.18, 0.48)); D.aim(arm, P['upperarm02.' + s], nrm(-0.86, -0.18, 0.48))
        D.aim(arm, P['lowerarm01.' + s], nrm(-0.45, -0.55, 0.70)); D.aim(arm, P['lowerarm02.' + s], nrm(-0.45, -0.55, 0.70))
    else:
        D.aim(arm, P['upperarm01.' + s], nrm(0.52 * sg, 0.02, -0.85)); D.aim(arm, P['upperarm02.' + s], nrm(0.52 * sg, 0.02, -0.85))
        D.aim(arm, P['lowerarm01.' + s], nrm(0.14 * sg, -0.30, -0.94)); D.aim(arm, P['lowerarm02.' + s], nrm(0.14 * sg, -0.30, -0.94))
upd(); bpy.ops.object.mode_set(mode='OBJECT'); upd()
pc = arm.matrix_world @ P['spine01'].head

# ------------------------------------------------------------------ espada (modelada aqui: lâmina losangular, guarda, cabo de couro, pomo)
L_LAM = 0.80
def larg(x):   # largura da lâmina (m) em x (0 = guarda, L = ponta)
    w = 0.042 * (1 - 0.45 * x / L_LAM); f = (L_LAM - x) / (0.10 * L_LAM)
    return w * (min(1.0, max(0.0, f)) ** 0.75 if f < 1 else 1.0)
def esp_(x): return 0.0065 * (1 - 0.55 * x / L_LAM) * (1 if (L_LAM - x) > 0.10 * L_LAM else max(0.15, (L_LAM - x) / (0.10 * L_LAM)))
def mat_aco_polido(nome, base=(0.62, 0.64, 0.67), rmin=0.10, rmax=0.22):
    m = bpy.data.materials.new(nome); nt = m.node_tree; N = nt.nodes; Lk = nt.links.new; b = N['Principled BSDF']
    b.inputs['Metallic'].default_value = 1.0; b.inputs['Base Color'].default_value = (*base, 1)
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (900, 6, 6); Lk(tc.outputs['Object'], mp.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 4; Lk(mp.outputs[0], nz.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rmin; mr.inputs['To Max'].default_value = rmax; Lk(nz.outputs['Fac'], mr.inputs['Value']); Lk(mr.outputs[0], b.inputs['Roughness'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.05; Lk(nz.outputs['Fac'], bp.inputs['Height']); Lk(bp.outputs[0], b.inputs['Normal'])
    return m
def mat_couro():
    m = bpy.data.materials.new('couro_cabo'); nt = m.node_tree; N = nt.nodes; Lk = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 40; wv.inputs['Distortion'].default_value = 2
    Lk(tc.outputs['Object'], wv.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.10, 0.05, 0.025, 1); cr.color_ramp.elements[1].color = (0.24, 0.13, 0.06, 1); Lk(wv.outputs['Fac'], cr.inputs['Fac'])
    Lk(cr.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.62
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.4; Lk(wv.outputs['Fac'], bp.inputs['Height']); Lk(bp.outputs[0], b.inputs['Normal'])
    return m
def espada():
    bm = bmesh.new(); n = 90; rows = []
    for i in range(n):
        x = L_LAM * i / n; w = larg(x) / 2; t = esp_(x) / 2
        sec = [(w, 0), (w * 0.34, t), (-w * 0.34, t), (-w, 0), (-w * 0.34, -t), (w * 0.34, -t)]
        rows.append([bm.verts.new((x, y, z)) for y, z in sec])
    tip = bm.verts.new((L_LAM, 0, 0))
    for i in range(n - 1):
        for j in range(6):
            bm.faces.new((rows[i][j], rows[i][(j + 1) % 6], rows[i + 1][(j + 1) % 6], rows[i + 1][j]))
    for j in range(6): bm.faces.new((rows[n - 1][j], rows[n - 1][(j + 1) % 6], tip))
    bm.faces.new(list(reversed(rows[0])))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('lamina'); bm.to_mesh(me); bm.free(); lam = bpy.data.objects.new('lamina', me); sc.collection.objects.link(lam)
    lam.data.materials.append(mat_aco_polido('aco_lamina'))
    # guarda, cabo, pomo
    bpy.ops.mesh.primitive_cube_add(size=1); g = bpy.context.object; g.name = 'guarda'; g.scale = (0.022, 0.20, 0.020); g.location = (-0.011, 0, 0)
    bv = g.modifiers.new('bv', 'BEVEL'); bv.width = 0.004; bv.segments = 3
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.015, depth=0.19); c = bpy.context.object; c.name = 'cabo'; c.rotation_euler = (0, math.pi / 2, 0); c.location = (-0.022 - 0.095, 0, 0)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.028); p = bpy.context.object; p.name = 'pomo'; p.scale = (0.75, 1, 1); p.location = (-0.022 - 0.19 - 0.018, 0, 0)
    for o in (g, p): o.data.materials.append(mat_aco_polido('aco_guarda', (0.45, 0.46, 0.48), 0.25, 0.42)); [setattr(f, 'use_smooth', True) for f in o.data.polygons]
    c.data.materials.append(mat_couro()); [setattr(f, 'use_smooth', True) for f in c.data.polygons]
    for o in (g, c, p): o.parent = lam
    return lam, [g, c, p]
LAM, PUNHO = espada()

def mesh_bvh(obs):
    V, F = [], []
    for o in obs:
        e = o.evaluated_get(dg()); m = e.to_mesh(); k = len(V)
        V += [o.matrix_world @ v.co for v in m.vertices]; F += [tuple(k + q for q in p.vertices) for p in m.polygons]; e.to_mesh_clear()
    return BVHTree.FromPolygons(V, F)
def pousa_lamina(P_, n_, d_, s_, folga=0.0012, alvos=None):
    """Põe o fio (+y local) da lâmina encostado em P_ (normal n_ para fora), eixo da lâmina na direção d_ (perpendicular a n_),
    com o ponto a s_ m da guarda no contato. Depois afasta pela normal até nenhum ponto da lâmina ficar a menos de `folga`."""
    d_ = (d_ - n_ * d_.dot(n_)).normalized(); y_ = -n_; z_ = d_.cross(y_).normalized()
    R = Matrix((d_, y_, z_)).transposed()
    O = P_ + n_ * (folga + larg(s_) / 2) - d_ * s_
    LAM.matrix_world = Matrix.Translation(O) @ R.to_4x4(); upd()
    bv = mesh_bvh(alvos)
    for _ in range(25):
        pior = 1.0
        for v in LAM.data.vertices:
            q = LAM.matrix_world @ v.co; h = bv.find_nearest(q, 0.05)
            if h[0] is None: continue
            sd = (q - h[0]).dot(h[1]) if (q - h[0]).length > 1e-9 else 0.0
            pior = min(pior, sd)
        if pior >= folga - 1e-5: break
        LAM.matrix_world = Matrix.Translation(n_ * (folga - pior + 0.0002)) @ LAM.matrix_world; upd()
    return pior

# ------------------------------------------------------------------ mundo, luz, câmera
w = bpy.data.worlds.new('W'); sc.world = w; nt = w.node_tree; bg = nt.nodes['Background']
env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(HERE, 'tex', 'campo_meadow_2_2k.hdr'))
mp_ = nt.nodes.new('ShaderNodeMapping'); tcw = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tcw.outputs['Generated'], mp_.inputs['Vector']); nt.links.new(mp_.outputs[0], env.inputs['Vector'])
mp_.inputs['Rotation'].default_value = (0, 0, math.radians(110))
nt.links.new(env.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.9
def luz(n, k, loc, tgt, e, col, size=1.0, ang=None):
    l = bpy.data.lights.new(n, k); l.energy = e; l.color = col
    if k == 'AREA': l.size = size
    if k == 'SUN': l.angle = math.radians(ang or 3)
    o = bpy.data.objects.new(n, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
luz('Sol', 'SUN', pc + Vector((-3, -2, 1.4)), pc, 3.2, (1.0, 0.92, 0.80), ang=2)
luz('Fill', 'AREA', pc + Vector((2.2, -2.5, 0.3)), pc, 150, (0.85, 0.90, 1.0), 2.5)
luz('Rim', 'AREA', pc + Vector((1.2, 2.2, 0.9)), pc, 260, (1.0, 0.95, 0.9), 1.5)
cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.clip_start = 0.01
def look(loc, tgt, lens, foco=None, fstop=4.0):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    if foco is not None:
        cd.dof.use_dof = True; cd.dof.focus_distance = (Vector(foco) - Vector(loc)).length; cd.dof.aperture_fstop = fstop


# ------------------------------------------------------------------ corte transversal horizontal (clímax e axila)
def congela(o, nome=None):
    e = o.evaluated_get(dg()); me = bpy.data.meshes.new_from_object(e)
    me.transform(o.matrix_world); ob = bpy.data.objects.new(nome or (o.name + '_corte'), me); sc.collection.objects.link(ob)
    return ob
def corta(ob, z, manter_baixo=True):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_outer=manter_baixo, clear_inner=not manter_baixo)
    bm.to_mesh(ob.data); bm.free(); ob.data.update(); return ob
def rampa_mat(nome, pares, attr='prof', escala=1.0, rough=0.45, bump=0.3, ruido=40.0, ss=None, voro=False, ruido_mix=1.0, fibra=0.25, fibra_esc=(400, 400, 4000), costura=0.0, alveolo=0.0, camadas=0):
    m = bpy.data.materials.new(nome); nt = m.node_tree; N = nt.nodes; Lk = nt.links.new; b = N['Principled BSDF']
    at = N.new('ShaderNodeAttribute'); at.attribute_name = attr
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexVoronoi' if voro else 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = ruido
    if voro:
        wn = N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = ruido * 0.5; wn.inputs['Detail'].default_value = 5; Lk(tc.outputs['Object'], wn.inputs['Vector'])
        sb = N.new('ShaderNodeVectorMath'); sb.operation = 'SUBTRACT'; Lk(wn.outputs['Color'], sb.inputs[0]); sb.inputs[1].default_value = (0.5, 0.5, 0.5)
        sk = N.new('ShaderNodeVectorMath'); sk.operation = 'SCALE'; Lk(sb.outputs[0], sk.inputs[0]); sk.inputs['Scale'].default_value = 1.2 / ruido
        ad = N.new('ShaderNodeVectorMath'); ad.operation = 'ADD'; Lk(tc.outputs['Object'], ad.inputs[0]); Lk(sk.outputs[0], ad.inputs[1]); Lk(ad.outputs[0], nz.inputs['Vector'])
        nz.inputs['Randomness'].default_value = 1.0
    else: Lk(tc.outputs['Object'], nz.inputs['Vector'])
    mt = N.new('ShaderNodeMath'); mt.operation = 'MULTIPLY_ADD'; Lk(at.outputs['Fac'], mt.inputs[0]); mt.inputs[1].default_value = escala
    mn = N.new('ShaderNodeMath'); mn.operation = 'MULTIPLY'; Lk(nz.outputs[0] if not voro else nz.outputs['Distance'], mn.inputs[0]); mn.inputs[1].default_value = 0.0006 * ruido_mix
    Lk(mn.outputs[0], mt.inputs[2])
    cr = N.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements
    E[0].position, E[0].color = pares[0][0], (*pares[0][1], 1); E[1].position, E[1].color = pares[1][0], (*pares[1][1], 1)
    for pos, col in pares[2:]:
        e_ = E.new(pos); e_.color = (*col, 1)
    cr.color_ramp.interpolation = 'CONSTANT' if len(pares) > 2 else 'LINEAR'
    Lk(mt.outputs[0], cr.inputs['Fac'])
    mpf = N.new('ShaderNodeMapping'); mpf.inputs['Scale'].default_value = fibra_esc; Lk(tc.outputs['Object'], mpf.inputs['Vector'])
    fz = N.new('ShaderNodeTexNoise'); fz.inputs['Scale'].default_value = 1.0; fz.inputs['Detail'].default_value = 8; fz.inputs['Roughness'].default_value = 0.7; Lk(mpf.outputs[0], fz.inputs['Vector'])
    fm = N.new('ShaderNodeMapRange'); fm.inputs['To Min'].default_value = 1 - fibra; fm.inputs['To Max'].default_value = 1.0; Lk(fz.outputs['Fac'], fm.inputs['Value'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    Lk(cr.outputs[0], mx.inputs[6]); cm = N.new('ShaderNodeCombineColor'); Lk(fm.outputs[0], cm.inputs[0]); Lk(fm.outputs[0], cm.inputs[1]); Lk(fm.outputs[0], cm.inputs[2]); Lk(cm.outputs[0], mx.inputs[7])
    at2 = N.new('ShaderNodeAttribute'); at2.attribute_name = 'comp'
    m2 = N.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; Lk(at2.outputs['Fac'], m2.inputs['Factor']); Lk(mx.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (0.55, 0.48, 0.42, 1)
    saida = m2.outputs[2]
    if costura:
        wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.wave_profile = 'SAW'; wv.inputs['Scale'].default_value = costura
        Lk(tc.outputs['Object'], wv.inputs['Vector'])
        cs = N.new('ShaderNodeMapRange'); cs.inputs['From Min'].default_value = 0.0; cs.inputs['From Max'].default_value = 0.06; cs.inputs['To Min'].default_value = 0.70; cs.inputs['To Max'].default_value = 1.0
        cs.clamp = True; Lk(wv.outputs['Fac'], cs.inputs['Value'])
        m3 = N.new('ShaderNodeMix'); m3.data_type = 'RGBA'; m3.blend_type = 'MULTIPLY'; m3.inputs['Factor'].default_value = 1.0
        cc = N.new('ShaderNodeCombineColor'); [Lk(cs.outputs[0], cc.inputs[k]) for k in range(3)]
        Lk(saida, m3.inputs[6]); Lk(cc.outputs[0], m3.inputs[7]); saida = m3.outputs[2]
    if alveolo:
        vr = N.new('ShaderNodeTexVoronoi'); vr.feature = 'DISTANCE_TO_EDGE'; vr.inputs['Scale'].default_value = alveolo; Lk(tc.outputs['Object'], vr.inputs['Vector'])
        am = N.new('ShaderNodeMapRange'); am.inputs['From Max'].default_value = 0.12; am.inputs['To Min'].default_value = 0.45; am.clamp = True; Lk(vr.outputs['Distance'], am.inputs['Value'])
        # só no pulmão (prof > 4 cm)
        gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.042; Lk(at.outputs['Fac'], gt.inputs[0])
        mm = N.new('ShaderNodeMix'); mm.data_type = 'FLOAT'; Lk(gt.outputs[0], mm.inputs['Factor']); mm.inputs[2].default_value = 1.0; Lk(am.outputs[0], mm.inputs[3])
        m4 = N.new('ShaderNodeMix'); m4.data_type = 'RGBA'; m4.blend_type = 'MULTIPLY'; m4.inputs['Factor'].default_value = 1.0
        cc2 = N.new('ShaderNodeCombineColor'); [Lk(mm.outputs[0], cc2.inputs[k]) for k in range(3)]
        Lk(saida, m4.inputs[6]); Lk(cc2.outputs[0], m4.inputs[7]); saida = m4.outputs[2]
    if camadas:
        lc = N.new('ShaderNodeMath'); lc.operation = 'MULTIPLY'; Lk(mt.outputs[0], lc.inputs[0]); lc.inputs[1].default_value = camadas * 6.2832
        wq = N.new('ShaderNodeTexNoise'); wq.inputs['Scale'].default_value = 60; wq.inputs['Detail'].default_value = 4; Lk(tc.outputs['Object'], wq.inputs['Vector'])
        lw = N.new('ShaderNodeMath'); lw.operation = 'MULTIPLY_ADD'; Lk(wq.outputs['Fac'], lw.inputs[0]); lw.inputs[1].default_value = 1.8; Lk(lc.outputs[0], lw.inputs[2])
        sn = N.new('ShaderNodeMath'); sn.operation = 'SINE'; Lk(lw.outputs[0], sn.inputs[0])
        ln_ = N.new('ShaderNodeMapRange'); ln_.inputs['From Min'].default_value = 0.80; ln_.inputs['From Max'].default_value = 1.0; ln_.inputs['To Min'].default_value = 1.0; ln_.inputs['To Max'].default_value = 0.62; ln_.clamp = True; Lk(sn.outputs[0], ln_.inputs['Value'])
        fw = N.new('ShaderNodeTexNoise'); fw.inputs['Scale'].default_value = 900; fw.inputs['Detail'].default_value = 8; fw.inputs['Roughness'].default_value = 0.8; Lk(tc.outputs['Object'], fw.inputs['Vector'])
        fwm = N.new('ShaderNodeMapRange'); fwm.inputs['To Min'].default_value = 0.78; fwm.inputs['To Max'].default_value = 1.08; Lk(fw.outputs['Fac'], fwm.inputs['Value'])
        mlt = N.new('ShaderNodeMath'); mlt.operation = 'MULTIPLY'; Lk(ln_.outputs[0], mlt.inputs[0]); Lk(fwm.outputs[0], mlt.inputs[1])
        m5 = N.new('ShaderNodeMix'); m5.data_type = 'RGBA'; m5.blend_type = 'MULTIPLY'; m5.inputs['Factor'].default_value = 1.0
        cc3 = N.new('ShaderNodeCombineColor'); [Lk(mlt.outputs[0], cc3.inputs[k]) for k in range(3)]
        Lk(saida, m5.inputs[6]); Lk(cc3.outputs[0], m5.inputs[7]); saida = m5.outputs[2]
    Lk(saida, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; Lk(nz.outputs[0] if not voro else nz.outputs['Distance'], bp.inputs['Height']); Lk(bp.outputs[0], b.inputs['Normal'])
    if ss: b.inputs['Subsurface Weight'].default_value = ss; b.inputs['Subsurface Radius'].default_value = (0.004, 0.0015, 0.001)
    return m
def anel(nome, z, c, ths, rin, rout, mat, nr=3, attr=None, attr2=None):
    """faixa polar no plano z entre rin(θ) e rout(θ); attr(r_i, θ_i, r) -> valor do atributo 'prof'"""
    bm = bmesh.new(); n = len(ths); VV = []
    for k in range(nr + 1):
        f = k / nr; linha = []
        for i, th in enumerate(ths):
            r = rin[i] + (rout[i] - rin[i]) * f
            linha.append(bm.verts.new((c.x + r * math.cos(th), c.y + r * math.sin(th), z)))
        VV.append(linha)
    for k in range(nr):
        for i in range(n):
            j = (i + 1) % n
            try: bm.faces.new((VV[k][i], VV[k][j], VV[k + 1][j], VV[k + 1][i]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    for f in bm.faces:
        if f.normal.z < 0: f.normal_flip()
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    if attr is not None:
        at = me.attributes.new('prof', 'FLOAT', 'POINT')
        for v in me.vertices:
            d_ = Vector((v.co.x - c.x, v.co.y - c.y)); th = math.atan2(d_.y, d_.x) % (2 * math.pi)
            at.data[v.index].value = attr(d_.length, th)
    if attr2 is not None:
        a2 = me.attributes.new('comp', 'FLOAT', 'POINT')
        for v in me.vertices:
            d_ = Vector((v.co.x - c.x, v.co.y - c.y)); a2.data[v.index].value = attr2(d_.length, math.atan2(d_.y, d_.x) % (2 * math.pi))
    ob = bpy.data.objects.new(nome, me); sc.collection.objects.link(ob); me.materials.append(mat); return ob
def oval(nome, z, ctr, ang, a_, b_, mat, alt=0.012):
    bm = bmesh.new(); vs = []
    for k in range(32):
        t = 2 * math.pi * k / 32; x, y = a_ * math.cos(t), b_ * math.sin(t)
        vs.append(bm.verts.new((ctr.x + x * math.cos(ang) - y * math.sin(ang), ctr.y + x * math.sin(ang) + y * math.cos(ang), z)))
    f = bm.faces.new(vs)
    if f.normal.z < 0: f.normal_flip()
    ex = bmesh.ops.extrude_face_region(bm, geom=[f]); vv = [g for g in ex['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=vv, vec=(0, 0, -alt)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(nome, me); sc.collection.objects.link(ob); me.materials.append(mat); return ob
def hits(bv, o, d, maxd=0.6):
    out = []; p = o.copy(); t0 = 0.0
    for _ in range(12):
        h = bv.ray_cast(p, d, maxd)
        if h[0] is None: break
        t0 += (h[0] - p).length; out.append(t0); p = h[0] + d * 1e-5; t0 += 1e-5
    return out
M_PELE_C = M_GAMB_C = M_ACO_C = M_OSSO = M_CORACAO = None
def mat_tecidos(nome='corte_corpo'):
    """Corte do tronco por profundidade 'prof' (m, a partir da pele): epiderme fina, derme rosada, gordura em lóbulos amarelos com septos,
    fáscia branca, músculo vermelho em feixes (perimísio), pleura e pulmão esponjoso com vasinhos. Bordas onduladas, superfície úmida."""
    m = bpy.data.materials.new(nome); nt = m.node_tree; N = nt.nodes; Lk = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); at = N.new('ShaderNodeAttribute'); at.attribute_name = 'prof'
    _warp = {}
    def nz(sc_, det=4.0, tipo='ShaderNodeTexNoise'):
        n_ = N.new(tipo); n_.inputs['Scale'].default_value = sc_
        if tipo == 'ShaderNodeTexNoise': n_.inputs['Detail'].default_value = det; Lk(tc.outputs['Object'], n_.inputs['Vector'])
        else:                                                                # voronoi distorcido: células irregulares, nunca azulejo
            n_.inputs['Randomness'].default_value = 1.0
            if sc_ not in _warp:
                wn = N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = sc_ * 0.45; wn.inputs['Detail'].default_value = 5; Lk(tc.outputs['Object'], wn.inputs['Vector'])
                sb = N.new('ShaderNodeVectorMath'); sb.operation = 'SUBTRACT'; Lk(wn.outputs['Color'], sb.inputs[0]); sb.inputs[1].default_value = (0.5, 0.5, 0.5)
                sk = N.new('ShaderNodeVectorMath'); sk.operation = 'SCALE'; Lk(sb.outputs[0], sk.inputs[0]); sk.inputs['Scale'].default_value = 1.1 / sc_
                ad = N.new('ShaderNodeVectorMath'); ad.operation = 'ADD'; Lk(tc.outputs['Object'], ad.inputs[0]); Lk(sk.outputs[0], ad.inputs[1]); _warp[sc_] = ad.outputs[0]
            Lk(_warp[sc_], n_.inputs['Vector'])
        return n_
    def math(op, a, b_=None, v=None):
        n_ = N.new('ShaderNodeMath'); n_.operation = op
        (Lk(a, n_.inputs[0]) if not isinstance(a, float) else n_.inputs[0].__setattr__('default_value', a))
        if b_ is not None: (Lk(b_, n_.inputs[1]) if not isinstance(b_, float) else n_.inputs[1].__setattr__('default_value', b_))
        return n_.outputs[0]
    def rgb(c): n_ = N.new('ShaderNodeRGB'); n_.outputs[0].default_value = (*c, 1); return n_.outputs[0]
    def mix(fac, a, b_, tipo='MIX'):
        n_ = N.new('ShaderNodeMix'); n_.data_type = 'RGBA'; n_.blend_type = tipo
        (Lk(fac, n_.inputs['Factor']) if not isinstance(fac, float) else n_.inputs['Factor'].__setattr__('default_value', fac))
        Lk(a, n_.inputs[6]); Lk(b_, n_.inputs[7]); return n_.outputs[2]
    def faixa(v, a, b_):   # 0 → 1 entre a e b_
        n_ = N.new('ShaderNodeMapRange'); n_.inputs['From Min'].default_value = a; n_.inputs['From Max'].default_value = b_; n_.clamp = True; Lk(v, n_.inputs['Value']); return n_.outputs[0]
    # profundidade com borda ondulada (±0,5 mm)
    w_ = nz(70.0, 3.0); pr = math('ADD', at.outputs['Fac'], math('MULTIPLY', math('SUBTRACT', w_.outputs['Fac'], 0.5), 0.0011))
    # pele: epiderme (0–0,35 mm) mais escura, derme rosada com papilas
    n_d = nz(900.0, 6.0); derme = mix(n_d.outputs['Fac'], rgb((0.70, 0.40, 0.33)), rgb((0.80, 0.50, 0.42)))
    pele = mix(faixa(pr, 0.0003, 0.0005), rgb((0.55, 0.33, 0.25)), derme)
    # gordura: lóbulos (Voronoi) amarelos com variação + septos finos rosados
    vg = nz(380.0, tipo='ShaderNodeTexVoronoi'); vg.feature = 'DISTANCE_TO_EDGE'
    vgc = nz(380.0, tipo='ShaderNodeTexVoronoi'); lob = mix(vgc.outputs['Color'], rgb((0.80, 0.52, 0.10)), rgb((0.95, 0.72, 0.22)))
    gord = mix(faixa(vg.outputs['Distance'], 0.0, 0.035), rgb((0.70, 0.36, 0.26)), lob)
    # músculo: feixes (perimísio claro e fino), fibras com variação de vermelho
    vm = nz(260.0, tipo='ShaderNodeTexVoronoi'); vm.feature = 'DISTANCE_TO_EDGE'; vm.inputs['Randomness'].default_value = 0.85
    vmc = nz(260.0, tipo='ShaderNodeTexVoronoi'); fib = nz(2600.0, 2.0)
    feixe = mix(vmc.outputs['Color'], rgb((0.26, 0.018, 0.016)), rgb((0.40, 0.040, 0.032)))
    feixe = mix(0.5, feixe, rgb((0.38, 0.03, 0.025)))
    feixe = mix(fib.outputs['Fac'], mix(1.0, feixe, rgb((0.70, 0.70, 0.70)), 'MULTIPLY'), feixe)
    vw = nz(90.0, 3.0); musc = mix(faixa(math('MULTIPLY', vm.outputs['Distance'], math('ADD', math('MULTIPLY', vw.outputs['Fac'], 1.6), 0.4)), 0.0, 0.012), rgb((0.40, 0.085, 0.07)), feixe)
    mv_ = nz(110.0, 5.0); mvr = N.new('ShaderNodeMapRange'); mvr.inputs['From Min'].default_value = 0.35; mvr.inputs['From Max'].default_value = 0.65; Lk(mv_.outputs['Fac'], mvr.inputs['Value'])
    musc = mix(mvr.outputs[0], mix(1.0, musc, rgb((0.62, 0.55, 0.55)), 'MULTIPLY'), musc)                  # tom desigual (mais escuro em manchas)
    mpm = N.new('ShaderNodeMapping'); mpm.inputs['Scale'].default_value = (90.0, 1100.0, 90.0); Lk(tc.outputs['Object'], mpm.inputs['Vector'])
    fsm = N.new('ShaderNodeTexNoise'); fsm.inputs['Scale'].default_value = 1.0; fsm.inputs['Detail'].default_value = 6; fsm.inputs['Roughness'].default_value = 0.65; Lk(mpm.outputs[0], fsm.inputs['Vector'])
    fsr = N.new('ShaderNodeMapRange'); fsr.inputs['From Min'].default_value = 0.3; fsr.inputs['From Max'].default_value = 0.7; fsr.inputs['To Min'].default_value = 0.72; fsr.inputs['To Max'].default_value = 1.12; Lk(fsm.outputs['Fac'], fsr.inputs['Value'])
    fcc = N.new('ShaderNodeCombineColor'); [Lk(fsr.outputs[0], fcc.inputs[k]) for k in range(3)]
    musc = mix(1.0, musc, fcc.outputs[0], 'MULTIPLY')                                                       # fibras visíveis
    # pulmão: rosado esponjoso (alvéolos) com vasinhos escuros
    va = nz(420.0, tipo='ShaderNodeTexVoronoi'); va.feature = 'DISTANCE_TO_EDGE'
    pul = mix(faixa(va.outputs['Distance'], 0.0, 0.10), rgb((0.62, 0.26, 0.29)), rgb((0.76, 0.38, 0.41)))
    pm_ = nz(70.0, 5.0); pmr = N.new('ShaderNodeMapRange'); pmr.inputs['From Min'].default_value = 0.4; pmr.inputs['From Max'].default_value = 0.62; Lk(pm_.outputs['Fac'], pmr.inputs['Value'])
    pul = mix(pmr.outputs[0], mix(1.0, pul, rgb((0.70, 0.58, 0.60)), 'MULTIPLY'), pul)                      # pulmão manchado, úmido
    vs = nz(55.0, 8.0); vaso = faixa(math('ABSOLUTE', math('SUBTRACT', vs.outputs['Fac'], 0.5)), 0.012, 0.0)
    pul = mix(vaso, pul, rgb((0.45, 0.06, 0.08)))
    # empilha por profundidade, com membranas finas (fáscia e pleura brancas)
    c = mix(faixa(pr, 0.0024, 0.0027), pele, gord)
    c = mix(faixa(pr, 0.0098, 0.0101), c, rgb((0.90, 0.86, 0.80)))          # fáscia
    c = mix(faixa(pr, 0.0106, 0.0110), c, musc)
    c = mix(faixa(pr, 0.0395, 0.0399), c, rgb((0.92, 0.80, 0.80)))          # pleura
    c = mix(faixa(pr, 0.0405, 0.0410), c, pul)
    at2 = N.new('ShaderNodeAttribute'); at2.attribute_name = 'comp'
    c = mix(at2.outputs['Fac'], c, mix(1.0, c, rgb((0.62, 0.52, 0.48)), 'MULTIPLY'))
    Lk(c, b.inputs['Base Color'])
    # úmido: rugosidade baixa no músculo/pulmão, verniz fino
    rg = N.new('ShaderNodeMapRange'); Lk(pr, rg.inputs['Value']); rg.inputs['From Min'].default_value = 0.002; rg.inputs['From Max'].default_value = 0.011
    rg.inputs['To Min'].default_value = 0.45; rg.inputs['To Max'].default_value = 0.30; Lk(rg.outputs[0], b.inputs['Roughness'])
    b.inputs['Coat Weight'].default_value = 0.35; b.inputs['Coat Roughness'].default_value = 0.18
    b.inputs['Subsurface Weight'].default_value = 0.12; b.inputs['Subsurface Radius'].default_value = (0.003, 0.0012, 0.0008)
    hb = math('ADD', math('MULTIPLY', vm.outputs['Distance'], 0.6), math('MULTIPLY', vg.outputs['Distance'], 0.4))
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.0004; Lk(hb, bp.inputs['Height']); Lk(bp.outputs[0], b.inputs['Normal'])
    return m
def materiais_corte():
    global M_PELE_C, M_GAMB_C, M_ACO_C, M_OSSO, M_CORACAO
    # prof em metros a partir da pele: pele 0–2,5 mm, gordura –9 mm, músculo –28 mm, depois pulmão (rosado, esponjoso)
    M_PELE_C = mat_tecidos()
    M_GAMB_C = rampa_mat('corte_gambeson', [(0.0, (0.30, 0.24, 0.15)), (0.06, (0.62, 0.54, 0.40)), (0.94, (0.30, 0.24, 0.15))], attr='prof', escala=1.0, rough=0.95, bump=0.9, ruido=380.0, ruido_mix=30.0, fibra=0.55, fibra_esc=(420, 420, 90), costura=30.0)
    M_ACO_C = mat_aco_polido('aco_corte', (0.66, 0.68, 0.72), 0.22, 0.34)
    M_OSSO = rampa_mat('osso', [(0.0, (0.88, 0.82, 0.66)), (1.0, (0.95, 0.91, 0.80))], attr='prof', escala=0.0, rough=0.55, bump=0.6, ruido=260.0, voro=True)
    global M_MEDULA
    M_MEDULA = rampa_mat('medula', [(0.0, (0.62, 0.36, 0.26)), (1.0, (0.72, 0.48, 0.34))], attr='prof', escala=0.0, rough=0.5, bump=0.8, ruido=500.0, voro=True)
    M_CORACAO = rampa_mat('coracao', [(0.0, (0.26, 0.018, 0.025)), (1.0, (0.50, 0.07, 0.06))], attr='prof', escala=0.0, rough=0.22, bump=0.45, ruido=35.0, ss=0.15, ruido_mix=2500.0, fibra=0.55, fibra_esc=(320, 30, 320))
SECAO = {}
def corte(z_cut, th_dent=None, dent=0.0020, larg_dent=0.035, objs_esconder=(), comp_mm=0.0):
    """Troca corpo, gambeson e couraça por cópias cortadas no plano z_cut e preenche a seção em camadas."""
    materiais_corte()
    cx = 0.0; cy = (arm.matrix_world @ P['spine01'].head).y + 0.01; c = Vector((cx, cy, z_cut))
    # cópias congeladas e cortadas (corpo sem os braços, que ficam fora do quadro)
    def sem_braco(o, nome):
        gi_ = {g.index: g.name for g in o.vertex_groups}
        vg = o.vertex_groups.new(name='_braco_tmp')
        vg.add([v.index for v in o.data.vertices if sum(g.weight for g in v.groups if gi_[g.group].startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal', 'shoulder'))) > 0.35], 1.0, 'REPLACE')
        mk = o.modifiers.new('_mk_tmp', 'MASK'); mk.vertex_group = vg.name; mk.invert_vertex_group = True
        off = [m for m in o.modifiers if m.type == 'MASK' and m.name.startswith('Delete.') and m.show_viewport]   # a pele por baixo do gambeson existe na seção
        for m in off: m.show_viewport = False
        upd(); cp = congela(o, nome)
        for m in off: m.show_viewport = True
        o.modifiers.remove(mk); o.vertex_groups.remove(vg); upd(); return cp
    bc = corta(sem_braco(body, 'corpo_corte'), z_cut)
    gc = corta(sem_braco(GB, 'gambeson_corte'), z_cut)
    pc_ = [corta(congela(o), z_cut) for o in PEC if o.name.startswith(('couraca', 'fralda'))]
    for o in [body, GB] + PEC + list(objs_esconder): o.hide_render = True
    for o in bpy.data.objects:
        if o.name.startswith('Human.') and not o.name.startswith('Human.male_casualsuit'): o.hide_render = True
    for o in bpy.data.objects:
        if o.type in ('CURVES', 'CURVE') or o.name.startswith(('Human.male_casualsuit', 'Raio_Barba', 'Raio_Cabelo')) or 'eyebrow' in o.name.lower() or 'eyelash' in o.name.lower() or 'teeth' in o.name.lower() or 'tongue' in o.name.lower():
            if o.name.startswith('Human.male_casualsuit'): continue
            o.hide_render = True
    upd()
    ring = [v.co for v in bc.data.vertices if abs(v.co.z - z_cut) < 0.002 and abs(v.co.x) < 0.25]
    if ring: cx = (min(p.x for p in ring) + max(p.x for p in ring)) / 2; cy = (min(p.y for p in ring) + max(p.y for p in ring)) / 2; c = Vector((cx, cy, z_cut))
    bvb, bvg, bvp = mesh_bvh([bc]), mesh_bvh([gc]), mesh_bvh([o for o in pc_ if o.name.startswith('couraca')])
    n = 360; ths = [2 * math.pi * i / n for i in range(n)]; zr = z_cut - 0.0012
    rs, rg, rpi, rpo = [], [], [], []
    for th in ths:
        d_ = Vector((math.cos(th), math.sin(th), 0)); o_ = Vector((cx, cy, zr))
        hb = hits(bvb, o_, d_); hg = hits(bvg, o_, d_); hp = hits(bvp, o_, d_)
        r_s = hb[0] if hb else 0.10
        gg = [h for h in hg if h > r_s - 0.003 and h < r_s + 0.06]; r_g = max(gg) if gg else r_s + 0.014
        pp = [h for h in hp if h > r_s]; r_i = pp[0] if pp else None; r_o = pp[1] if len(pp) > 1 else None
        rs.append(r_s); rg.append(r_g); rpi.append(r_i); rpo.append(r_o)
    rs = np.array(rs); rg = np.array(rg)
    print('DBG c', tuple(round(x,3) for x in c), 'rs', rs.min(), rs.max(), 'rg', rg.min(), rg.max(), 'rpi', [round(x,3) if x else None for x in rpi[::30]])
    print('DBG bc', len(bc.data.vertices), [tuple(round(x,3) for x in v) for v in (Vector(bc.bound_box[0]), Vector(bc.bound_box[6]))], 'gc', [tuple(round(x,3) for x in v) for v in (Vector(gc.bound_box[0]), Vector(gc.bound_box[6]))])
    # amassado do golpe (1,6 mm) na placa e o acolchoado comprimido por baixo
    def gauss(i):
        if th_dent is None: return 0.0
        dth = (ths[i] - th_dent + math.pi) % (2 * math.pi) - math.pi; return math.exp(-(dth * rs[i] / larg_dent) ** 2)
    RI = np.array([(x if x is not None else rg[i]) for i, x in enumerate(rpi)]); RO = np.array([(x if x is not None else rg[i]) for i, x in enumerate(rpo)])
    tem_p = np.array([x is not None for x in rpi])
    for i in range(n):
        g_ = gauss(i) * dent; RI[i] -= g_; RO[i] -= g_
    COMP = np.array([gauss(i) for i in range(n)]) * comp_mm   # acolchoado mais fino sob o golpe: a placa inteira entra nele
    RI -= COMP; RO -= COMP
    RIc = np.where(tem_p, np.maximum(rs + 0.012, RO - 0.006), RI)              # placa mais grossa só na seção (6 mm, para dentro)
    gfora = np.where(tem_p, RIc - 0.0004, rg)
    rs_vis = rs.copy()
    zc = z_cut + 0.0001
    # corpo: disco com profundidade a partir da pele
    corpo_cap = anel('secao_corpo', zc, c, ths, [0.0] * n, list(rs), M_PELE_C, nr=40, attr=lambda r, th: max(0.0, np.interp(th, ths + [2 * math.pi], list(rs) + [rs[0]]) - r))
    def comp_(r, th):
        if th_dent is None: return 0.0
        dth = (th - th_dent + math.pi) % (2 * math.pi) - math.pi; return math.exp(-(dth * r / (larg_dent * 0.8)) ** 2)
    gamb_cap = anel('secao_gambeson', zc, c, ths, list(rs + 0.0003), list(gfora), M_GAMB_C, nr=6, attr2=comp_,
                    attr=lambda r, th: (r - np.interp(th, ths + [2 * math.pi], list(rs) + [rs[0]])) / max(1e-4, np.interp(th, ths + [2 * math.pi], list(gfora) + [gfora[0]]) - np.interp(th, ths + [2 * math.pi], list(rs) + [rs[0]])))
    # placa: só onde há couraça
    ths_p = [ths[i] for i in range(n) if tem_p[i]]
    aco_cap = anel('secao_couraca', zc + 0.0001, c, ths, list(RIc), list(np.where(tem_p, RO, RIc)), M_ACO_C, nr=1)
    # amassa também a placa 3D logo abaixo do corte (mesmo amassado)
    if th_dent is not None:
        pdent = Vector((cx + math.cos(th_dent) * (RO + COMP)[int(round(th_dent / (2 * math.pi) * n)) % n], cy + math.sin(th_dent) * (RO + COMP)[int(round(th_dent / (2 * math.pi) * n)) % n], z_cut))
        nd_ = Vector((math.cos(th_dent), math.sin(th_dent), 0))
        for o in pc_:
            for v in o.data.vertices:
                dd = (v.co - pdent); dd2 = Vector((dd.x, dd.y, dd.z * 0.6)).length
                if dd2 < 0.10: v.co -= nd_ * (dent + comp_mm) * math.exp(-(dd2 / larg_dent) ** 2)
            o.data.update()
    # costelas (segmentos ovais: o plano corta a costela inclinada), esterno e vértebra
    ossos = []
    def raio_em(th): return float(np.interp(th % (2 * math.pi), ths + [2 * math.pi], list(rs) + [rs[0]]))
    frente = 1.5 * math.pi
    for lado in (-1, 1):
        for k in range(6):
            th = frente + lado * math.radians(27 + 23 * k); rr = raio_em(th) - 0.036
            ctr = Vector((cx + rr * math.cos(th), cy + rr * math.sin(th)))
            ossos.append(oval('costela_%d_%d' % (lado, k), zc + 0.0003, ctr, th + math.pi / 2, 0.026 - 0.002 * k, 0.0055, M_OSSO))
            ossos.append(oval('medula_%d_%d' % (lado, k), zc + 0.0005, ctr, th + math.pi / 2, 0.020 - 0.002 * k, 0.0028, M_MEDULA, alt=0.004))
    rr = raio_em(frente) - 0.022; ossos.append(oval('esterno', zc + 0.0003, Vector((cx, cy + rr * math.sin(frente))), 0, 0.014, 0.0055, M_OSSO))
    rr = raio_em(math.pi / 2) - 0.055; ossos.append(oval('vertebra', zc + 0.0003, Vector((cx, cy + rr)), 0, 0.021, 0.017, M_OSSO))
    ossos.append(oval('coracao', zc + 0.0002, Vector((cx + 0.035, cy - 0.025)), 0.5, 0.055, 0.042, M_CORACAO))
    SECAO.update(c=c, rs=rs, RO=RO, RI=RI, ths=ths, corpo=bc, gamb=gc, placas=pc_, caps=[corpo_cap, gamb_cap, aco_cap], ossos=ossos)
    return SECAO

def ponto_couraca(x, z, y0=-1.0):
    bv = mesh_bvh([COU]); h = bv.ray_cast(Vector((x, y0, z)), Vector((0, 1, 0)))
    return h[0], h[1]

checar_lamina = True
if SHOT == 'gancho':
    P0, N0 = ponto_couraca(0.0, pc.z - 0.14)
    t_ = Vector((1, 0, 0)); t_ = (t_ - N0 * t_.dot(N0)).normalized()
    d0 = (t_ * math.cos(math.radians(38)) + Vector((0, 0, -1)) * math.sin(math.radians(38)))   # diagonal: cabo no alto à esquerda, ponta embaixo à direita
    d0 = (d0 - N0 * d0.dot(N0)).normalized(); d0 = (d0 - N0 * math.tan(math.radians(30))).normalized()   # o cabo sai para a frente (atacante na frente)
    folga = pousa_lamina(P0, N0, d0, 0.66, alvos=PEC + [GB, body])
    print('FOLGA_LAMINA_mm', round(folga * 1000, 2))
    zl = LAM.matrix_world.to_3x3() @ Vector((0, 0, 1)); zl = zl if zl.y < 0 else -zl          # normal da face chata da lâmina, para o lado da câmera
    vd = (zl * 0.55 + N0 * 0.85 + Vector((0, 0, 0.25))).normalized()
    alvo = P0 + Vector((-0.06, 0, 0.09))
    look(alvo + vd * 0.95, alvo, 32, foco=P0, fstop=4.5)
    bg.inputs['Strength'].default_value = 0.55
if SHOT == 'climax':
    z_cut = pc.z - 0.11
    P0, N0 = ponto_couraca(0.03, z_cut)
    t_ = Vector((1, 0, 0)); t_ = (t_ - N0 * t_.dot(N0)).normalized()
    d0 = (t_ * math.cos(math.radians(38)) + Vector((0, 0, -1)) * math.sin(math.radians(38))); d0 = (d0 - N0 * d0.dot(N0)).normalized()
    folga = pousa_lamina(P0, N0, d0, 0.50, alvos=PEC + [GB, body]); print('FOLGA_LAMINA_mm', round(folga * 1000, 2))
    cy0 = (arm.matrix_world @ P['spine01'].head).y + 0.01
    th0 = math.atan2(P0.y - cy0, P0.x - 0.0) % (2 * math.pi)
    S_ = corte(z_cut, th_dent=th0, comp_mm=0.006)
    # lâmina também cortada no plano (seção losangular encostada na placa amassada)
    lc = congela(LAM, 'lamina_corte'); corta(lc, z_cut)
    bm = bmesh.new(); bm.from_mesh(lc.data); bnd = [e for e in bm.edges if e.is_boundary]
    if bnd: bmesh.ops.holes_fill(bm, edges=bnd, sides=0)
    bm.to_mesh(lc.data); bm.free()
    LAM.hide_render = True
    for o in PUNHO: o.hide_render = True
    lc.matrix_world = Matrix.Translation(-N0 * (0.0020 + 0.006 + max(0.0, folga) - 0.0021)) @ lc.matrix_world   # acompanha o amassado
    LAM_C = lc
    alvo = P0 + Vector((-0.012, 0.040, 0.0))
    look(alvo + Vector((0.03, -0.055, 0.235)), alvo + Vector((0, -0.01, 0)), 30, foco=alvo, fstop=8.0)
    bg.inputs['Strength'].default_value = 0.5
    LAM_C.data.materials.clear(); LAM_C.data.materials.append(mat_aco_polido('aco_lamina_c', (0.60, 0.62, 0.64), 0.16, 0.28))

if SHOT == 'manopla':
    # atacante: só a manopla e o antebraço, feitos da mão do próprio personagem fixo (cópia do rig, fora do quadro o resto)
    arm2 = arm.copy(); arm2.data = arm.data.copy(); arm2.name = 'rig_atacante'; sc.collection.objects.link(arm2)
    arm2.matrix_world = Matrix.Translation((0.30, -1.12, 0.0)) @ Matrix.Rotation(math.pi, 4, 'Z'); upd()
    P2 = arm2.pose.bones
    bpy.context.view_layer.objects.active = arm2; bpy.ops.object.mode_set(mode='POSE')
    D.aim(arm2, P2['upperarm01.L'], nrm(-0.30, 0.55, -0.55)); D.aim(arm2, P2['upperarm02.L'], nrm(-0.30, 0.55, -0.55))
    D.aim(arm2, P2['lowerarm01.L'], nrm(-0.55, 0.80, 0.05)); D.aim(arm2, P2['lowerarm02.L'], nrm(-0.55, 0.80, 0.05)); upd()
    bpy.ops.object.mode_set(mode='OBJECT'); upd()
    # manopla = casca de aço sobre mão e antebraço (cópia da malha do corpo, só a região da mão)
    gm = body.copy(); gm.data = body.data.copy(); gm.name = 'manopla'; sc.collection.objects.link(gm)
    gim = {g.index: g.name for g in gm.vertex_groups}
    def pm(v, pref): return sum(g.weight for g in v.groups if gim[g.group].startswith(pref))
    mao = ('finger', 'metacarpal', 'wrist', 'lowerarm')
    keep = set(v.index for v in gm.data.vertices if pm(v, mao) > 0.3 and gim and v.co.x > 0)
    if gm.data.shape_keys:
        for kb in list(gm.data.shape_keys.key_blocks)[1:]:
            if kb.name.startswith('!ex-'): kb.value = 0.0
    bm = bmesh.new(); bm.from_mesh(gm.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context='VERTS'); bm.to_mesh(gm.data); bm.free()
    for m in list(gm.modifiers):
        if m.type != 'ARMATURE': gm.modifiers.remove(m)
    gm.modifiers['Armature'].object = arm2
    gm.matrix_world = arm2.matrix_world @ arm.matrix_world.inverted() @ body.matrix_world   # a malha acompanha o rig do atacante
    dsp = gm.modifiers.new('folga', 'DISPLACE'); dsp.strength = 0.0035; dsp.mid_level = 0.0
    sol = gm.modifiers.new('espessura', 'SOLIDIFY'); sol.thickness = 0.0015; sol.offset = -1.0
    at_l = gm.data.attributes.new('lame', 'FLOAT', 'POINT'); gim2 = {g.index: g.name for g in gm.vertex_groups}
    nb = {'finger%d-%d.L' % (f, j): 2 for f in range(1, 6) for j in (1, 2, 3)}; nb.update({'metacarpal%d.L' % k: 3 for k in range(1, 5)}); nb.update({'wrist.L': 2, 'lowerarm02.L': 4, 'lowerarm01.L': 4})
    for v in gm.data.vertices:
        gs = [(x.weight, gim2[x.group]) for x in v.groups if gim2[x.group] in nb]
        if not gs: at_l.data[v.index].value = 0.5; continue
        w_, bn = max(gs); bb = arm.data.bones[bn]; h_, t_ = bb.head_local, bb.tail_local
        tt = (v.co - h_).dot(t_ - h_) / max(1e-6, (t_ - h_).length_squared)
        at_l.data[v.index].value = (tt * nb[bn]) % 1.0
    M_MAN = mat_aco_polido('aco_manopla', (0.48, 0.50, 0.53), 0.22, 0.40)
    ntm = M_MAN.node_tree; atn = ntm.nodes.new('ShaderNodeAttribute'); atn.attribute_name = 'lame'
    sg_ = ntm.nodes.new('ShaderNodeMapRange'); sg_.inputs['From Min'].default_value = 0.0; sg_.inputs['From Max'].default_value = 0.12; sg_.clamp = True; ntm.links.new(atn.outputs['Fac'], sg_.inputs['Value'])
    sg2 = ntm.nodes.new('ShaderNodeMapRange'); sg2.inputs['From Min'].default_value = 1.0; sg2.inputs['From Max'].default_value = 0.88; sg2.clamp = True; ntm.links.new(atn.outputs['Fac'], sg2.inputs['Value'])
    mn_ = ntm.nodes.new('ShaderNodeMath'); mn_.operation = 'MINIMUM'; ntm.links.new(sg_.outputs[0], mn_.inputs[0]); ntm.links.new(sg2.outputs[0], mn_.inputs[1])
    bsdf = ntm.nodes['Principled BSDF']; mxc = ntm.nodes.new('ShaderNodeMix'); mxc.data_type = 'RGBA'; ntm.links.new(mn_.outputs[0], mxc.inputs['Factor'])
    mxc.inputs[6].default_value = (0.05, 0.05, 0.055, 1); mxc.inputs[7].default_value = (0.48, 0.50, 0.53, 1); ntm.links.new(mxc.outputs[2], bsdf.inputs['Base Color'])
    bp2 = ntm.nodes.new('ShaderNodeBump'); bp2.inputs['Strength'].default_value = 0.8; bp2.inputs['Distance'].default_value = 0.002; ntm.links.new(mn_.outputs[0], bp2.inputs['Height']); ntm.links.new(bp2.outputs[0], bsdf.inputs['Normal'])
    # luva de couro por baixo (palma e entre as placas)
    M_COURO = bpy.data.materials.new('couro_luva'); ntc = M_COURO.node_tree; bc_ = ntc.nodes['Principled BSDF']
    tcc = ntc.nodes.new('ShaderNodeTexCoord'); vz = ntc.nodes.new('ShaderNodeTexVoronoi'); vz.inputs['Scale'].default_value = 900; ntc.links.new(tcc.outputs['Object'], vz.inputs['Vector'])
    nzc = ntc.nodes.new('ShaderNodeTexNoise'); nzc.inputs['Scale'].default_value = 120; ntc.links.new(tcc.outputs['Object'], nzc.inputs['Vector'])
    crc = ntc.nodes.new('ShaderNodeValToRGB'); crc.color_ramp.elements[0].color = (0.018, 0.014, 0.011, 1); crc.color_ramp.elements[1].color = (0.05, 0.036, 0.026, 1)
    ntc.links.new(nzc.outputs['Fac'], crc.inputs['Fac']); ntc.links.new(crc.outputs[0], bc_.inputs['Base Color']); bc_.inputs['Roughness'].default_value = 0.42
    bpc = ntc.nodes.new('ShaderNodeBump'); bpc.inputs['Strength'].default_value = 0.35; ntc.links.new(vz.outputs['Distance'], bpc.inputs['Height']); ntc.links.new(bpc.outputs[0], bc_.inputs['Normal'])
    dsp.strength = 0.0022
    gm.data.materials.clear(); gm.data.materials.append(M_COURO)
    for f in gm.data.polygons: f.use_smooth = True
    # placas articuladas de aço por cima (lâminas dos dedos, placa dos nós, dorso da mão, punho em sino), cada uma rígida no seu osso
    GVr, GFr = _rest_coords_full(gm, arm2)
    gw = {g.index: g.name for g in gm.vertex_groups}
    def bvh_ossos(nomes, wmin=0.35):
        ok = [sum(x.weight for x in gm.data.vertices[i].groups if gw.get(x.group) in nomes) > wmin for i in range(len(gm.data.vertices))]
        nvb = len(gm.data.vertices)
        F_ = [f for f in GFr if all(q < nvb and ok[q] for q in f)]
        return BVHTree.FromPolygons(GVr, F_)
    M2w = arm2.matrix_world
    def rh2(n): return M2w @ arm2.data.bones[n].head_local
    def rt2(n): return M2w @ arm2.data.bones[n].tail_local
    def dorso(n): return -(M2w.to_3x3() @ arm2.data.bones[n].matrix_local.col[2].xyz).normalized()
    PLACAS_M = []; PLACA_DEDO = {f: [] for f in range(1, 6)}; PL_NOMES = {}
    M_PL = mat_aco_polido('aco_placas_manopla', (0.56, 0.58, 0.61), 0.18, 0.34)
    def placa(nome, p0, p1, nomes_bvh, osso, u_ref, folga, corte_cos, n_ang=40, dz=0.0022, esp=0.0011, borda=0.0007, flare=0.0, rmax=0.035):
        bv_ = bvh_ossos(nomes_bvh)
        ob_ = casca(nome, p0, p1, bv_, u_ref, osso, arm2, folga=folga, n_ang=n_ang, dz=dz, manter=lambda t, th: math.cos(th) > corte_cos,
                    esp=esp, conv=4, liso=3, rmin=0.004, borda=borda, rmax=rmax)
        if flare:
            R0_ = _ULTIMO_R.copy(); bpy.data.objects.remove(ob_)
            tt_ = np.linspace(0, 1, R0_.shape[0])[:, None]
            ob_ = casca(nome, p0, p1, None, u_ref, osso, arm2, n_ang=n_ang, dz=dz, manter=lambda t, th: math.cos(th) > corte_cos, esp=esp, conv=0, liso=0, borda=borda, R_in=R0_ + flare * tt_ ** 2)
        _bt = bvh_ossos(nomes_bvh, 0.05)                        # empurra para fora o que a suavização da borda puxou para dentro da luva
        for v_ in ob_.data.vertices:
            hh_ = _bt.find_nearest(v_.co, 0.03)
            if hh_[0] is None: continue
            dd_ = (v_.co - hh_[0]).dot(hh_[1])
            if dd_ < folga * 0.85: v_.co = v_.co + hh_[1] * (folga * 0.85 - dd_)
        if 'borda' in ob_:
            rb_ = bpy.data.objects[ob_['borda']]
            for v_ in rb_.data.vertices:
                hh_ = _bt.find_nearest(v_.co, 0.03)
                if hh_[0] is None: continue
                dd_ = (v_.co - hh_[0]).dot(hh_[1])
                if dd_ < folga * 0.85: v_.co = v_.co + hh_[1] * (folga * 0.85 - dd_)
        sd_ = ob_.modifiers.get('espessura'); sd_.use_even_offset = False; sd_.use_quality_normals = True   # sem espinhos em vértice agudo
        bv_ = ob_.modifiers.get('borda'); bv_.use_clamp_overlap = True; bv_.width = 0.0004
        obs_ = [ob_] + ([bpy.data.objects[ob_['borda']]] if 'borda' in ob_ else [])
        for o_ in obs_: o_.data.materials.clear(); o_.data.materials.append(M_PL)
        PLACAS_M.extend(obs_); PL_NOMES[ob_.name] = set(nomes_bvh); return obs_
    for f in range(1, 6):
        for j in ((2, 3) if f == 1 else (1, 2, 3)):
            n_ = 'finger%d-%d.L' % (f, j); h_, t_ = rh2(n_), rt2(n_); ax_ = t_ - h_
            p0_ = h_ + ax_ * 0.14; p1_ = t_ - ax_ * (0.02 if j == 3 else 0.12)
            PLACA_DEDO[f] += placa('lame_%d_%d' % (f, j), p0_, p1_, {n_}, n_, dorso(n_), 0.0034, (0.55 if f == 5 else (0.45 if j == 1 else 0.30)), n_ang=48)
    k0, k1 = rh2('finger2-1.L'), rh2('finger5-1.L'); kax = (k1 - k0).normalized()
    placa('placa_nos', k0 - kax * 0.010, k1 + kax * 0.008, {'metacarpal1.L', 'metacarpal2.L', 'metacarpal3.L', 'metacarpal4.L', 'finger2-1.L', 'finger3-1.L', 'finger4-1.L', 'finger5-1.L'},
          'metacarpal3.L', dorso('metacarpal3.L'), 0.0062, 0.30, n_ang=56, dz=0.0025)
    placa('placa_dorso', rh2('wrist.L') + (rh2('metacarpal3.L') - rh2('wrist.L')) * 0.6, rh2('metacarpal3.L') + (rt2('metacarpal3.L') - rh2('metacarpal3.L')) * 0.40,
          {'metacarpal2.L', 'metacarpal3.L', 'metacarpal4.L'}, 'metacarpal3.L', dorso('metacarpal3.L'), 0.0044, 0.40, n_ang=56, dz=0.003)
    w0 = rt2('lowerarm02.L'); fa = (rh2('lowerarm02.L') - w0).normalized()
    placa('punho', w0 + fa * 0.014, w0 + fa * 0.125, {'lowerarm02.L', 'lowerarm01.L', 'wrist.L'}, 'lowerarm02.L', dorso('wrist.L'), 0.0110, -1.1, n_ang=64, dz=0.004, esp=0.0016, borda=0.0012, flare=0.016)
    NG = len(gm.data.vertices); upd(); _e = gm.evaluated_get(dg()); print('DBG_MAN', NG, len(keep), len(_e.data.vertices), [m.name for m in gm.modifiers], tuple(round(x,3) for x in (arm2.matrix_world @ P2['wrist.L'].head)))
    def manopla_verts():
        e = gm.evaluated_get(dg()); m = e.to_mesh(); V = [gm.matrix_world @ v.co for v in m.vertices[:NG]]; e.to_mesh_clear(); return V
    def bw(n): return arm2.matrix_world @ P2[n].head
    def bt(n): return arm2.matrix_world @ P2[n].tail
    # lado da palma: para onde a ponta do dedo médio anda quando dobra
    _ids = [v.index for v in gm.data.vertices if any(gim.get(x.group, '_').startswith(('finger2-3', 'finger3-3', 'finger4-3')) and x.weight > 0.5 for x in v.groups)]
    def _cent(): V = manopla_verts(); return sum((V[i] for i in _ids), Vector()) / max(1, len(_ids))
    c0_ = _cent()
    for f in (2, 3, 4):
        for j in (1, 2):
            pb = P2['finger%d-%d.L' % (f, j)]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(35), 0, 0)
    upd(); dlt = _cent() - c0_
    for f in (2, 3, 4):
        for j in (1, 2): P2['finger%d-%d.L' % (f, j)].rotation_euler = (0, 0, 0)
    upd(); print('DBG_DLT', tuple(round(x, 4) for x in dlt))
    vf = (bt('metacarpal3.L') - bw('metacarpal3.L')).normalized()
    va = (bw('finger5-1.L') - bw('finger2-1.L')).normalized()
    npalm = (dlt - vf * dlt.dot(vf)); npalm = (npalm - va * npalm.dot(va)).normalized()
    # a espada atravessa o punho: eixo = de um lado a outro da palma; a ponta aponta para o defensor
    alvo_pt = pc + Vector((-0.05, -0.12, -0.02))
    dirD = va if va.dot(alvo_pt - bw('metacarpal3.L')) > 0 else -va
    # palma da manopla: raio de fora para dentro
    Vg = manopla_verts(); BVG = BVHTree.FromPolygons(Vg, [tuple(q for q in p.vertices) for p in gm.data.polygons])
    mid = bw('metacarpal3.L') * 0.25 + bt('metacarpal3.L') * 0.75   # vinco da palma, perto da base dos dedos
    h = BVG.ray_cast(mid + npalm * 0.10, -npalm, 0.2)
    Ppalm = h[0] if h[0] is not None else mid + npalm * 0.017
    S_POS = 0.46
    folga = pousa_lamina(Ppalm, npalm, dirD, S_POS, folga=0.0012, alvos=[gm])
    print('FOLGA_PALMA_mm', round(folga * 1000, 2)); _g = LAM.matrix_world.translation; print('DBG_G', [tuple(round(x,3) for x in v) for v in (Ppalm, npalm, dirD, va, vf, mid, _g, LAM.matrix_world @ Vector((S_POS,0,0)), bt('finger3-3.L'), bw('finger3-1.L'))], h[0] is not None)
    # dedos fecham até encostar (sem atravessar): busca por ângulo, dedo por dedo
    bvL = mesh_bvh([LAM])
    def dist_dedo(f, so_luva=False, so_placa=False):
        vg = gm.vertex_groups.get('finger%d-1.L' % f); ids = []
        for gname in ('finger%d-%d.L' % (f, j) for j in (1, 2, 3)):
            g = gm.vertex_groups.get(gname)
            if g: ids += [v.index for v in gm.data.vertices if any(x.group == g.index and x.weight > 0.5 for x in v.groups)]
        V = manopla_verts(); V = [] if so_placa else [V[i] for i in ids]
        for o_ in ([] if so_luva else PLACA_DEDO[f]):
            e_ = o_.evaluated_get(dg()); m_ = e_.to_mesh(); V += [o_.matrix_world @ v.co for v in m_.vertices]; e_.to_mesh_clear()
        best = 1.0
        for q in V:
            hh = bvL.find_nearest(q, 0.03)
            if hh[0] is None: continue
            dd = (q - hh[0]).length
            if dd < 0.004:
                n_in = 0
                for dv in (Vector((0, 0, 1)), Vector((0.31, 0.83, 0.46)), Vector((-0.7, 0.1, -0.7))):
                    o_ = q.copy(); c_ = 0
                    for _ in range(8):
                        hr = bvL.ray_cast(o_, dv)
                        if hr[0] is None: break
                        c_ += 1; o_ = hr[0] + dv * 1e-5
                    n_in += c_ % 2
                if n_in >= 2: dd = -dd
            best = min(best, dd)
        return best
    for f in (2, 3, 4, 5, 1):
        k = (0.72, 1.30, 1.05) if f != 1 else (0.3, 0.9, 0.8)
        ok_a = 0
        for a_ in range(5, 125, 4):
            for j in (1, 2, 3):
                pb = P2['finger%d-%d.L' % (f, j)]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(a_ * k[j - 1]), 0, 0)
            upd()
            if dist_dedo(f) < 0.0012:
                for b_ in [ok_a + 0.5 * i for i in range(1, 8)]:          # refina em 0,5°
                    for j in (1, 2, 3):
                        P2['finger%d-%d.L' % (f, j)].rotation_euler = (math.radians(b_ * k[j - 1]), 0, 0)
                    upd()
                    if dist_dedo(f) < 0.0012: break
                    ok_a = b_
                break
            ok_a = a_
        for j in (1, 2, 3):
            pb = P2['finger%d-%d.L' % (f, j)]; pb.rotation_euler = (math.radians(ok_a * k[j - 1]), 0, 0)
        upd(); print('DEDO', f, ok_a, round(dist_dedo(f) * 1000, 2))
    # sob o dorso e o punho (onde o pulso dobra e a pele estufa) a luva fica 1,4 mm mais fina — escondida pelo aço
    vgf = gm.vertex_groups.new(name='_fina'); _sel = []
    _bvf = BVHTree.FromPolygons(*(lambda obs: (sum([[o.matrix_world @ v.co for v in o.data.vertices] for o in obs], []), (lambda off: sum([[tuple(off[k] + q for q in f_.vertices) for f_ in o.data.polygons] for k, o in enumerate(obs)], []))([sum(len(x.data.vertices) for x in obs[:k]) for k in range(len(obs))])))([bpy.data.objects['placa_dorso'], bpy.data.objects['punho']]))
    for i_, q_ in enumerate(GVr[:len(gm.data.vertices)]):
        hh_ = _bvf.find_nearest(q_, 0.012)
        if hh_[0] is not None: _sel.append((i_, max(0.0, min(1.0, (0.012 - (q_ - hh_[0]).length) / 0.006))))
    for i_, w_ in _sel: vgf.add([i_], w_, 'REPLACE')
    dfn = gm.modifiers.new('fina', 'DISPLACE'); dfn.strength = -0.0014; dfn.mid_level = 0.0; dfn.vertex_group = '_fina'
    while gm.modifiers.find('fina') > gm.modifiers.find('folga') + 1: bpy.context.view_layer.objects.active = gm; bpy.ops.object.modifier_move_up(modifier='fina')
    upd()
    # cópia de conferência da luva na pose final: só a superfície de fora (sem a casca interna do solidify), para medir pela normal
    _sol = gm.modifiers['espessura']; _sol.show_viewport = False; upd()
    _e = gm.evaluated_get(dg()); LUVA_CK = bpy.data.objects.new('_luva_ck', bpy.data.meshes.new_from_object(_e)); LUVA_CK.matrix_world = gm.matrix_world.copy()
    sc.collection.objects.link(LUVA_CK); LUVA_CK.hide_render = True; _sol.show_viewport = True; upd()
    if os.environ.get('DBGP'):
        bvc = mesh_bvh([LUVA_CK]); gmw = gm.matrix_world.inverted()
        for nm_ in ('placa_dorso', 'punho', 'lame_5_2'):
            o_ = bpy.data.objects[nm_]; e_ = o_.evaluated_get(dg()); m_ = e_.to_mesh(); P_ = [o_.matrix_world @ v.co for v in m_.vertices]; e_.to_mesh_clear()
            W = sorted((-(q - h_[0]).dot(h_[1]), q, h_[0], h_[1]) for q in P_ for h_ in [bvc.find_nearest(q, 0.05)] if h_[0] is not None)[-2:]
            for d_, q, h0, h1 in W: print('DP', nm_, round(d_ * 1000, 2), tuple(round(x, 4) for x in q), tuple(round(x, 4) for x in h0), tuple(round(x, 2) for x in h1), round((q - bw('wrist.L')).length, 3))
    sub = gm.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
    MAN = gm
    foco = Ppalm
    zl = LAM.matrix_world.to_3x3() @ Vector((0, 0, 1)); zl = zl if zl.dot(vf) > 0 else -zl
    vcam = (zl * 0.80 + Vector((0, 0, 0.45)) - dirD * 0.30).normalized()
    cf = foco + npalm * 0.02
    look(cf - dirD * 0.34 + zl * 0.26 + Vector((0, 0, 0.12)), cf + dirD * 0.07, 30, foco=cf, fstop=4.0)
    if os.environ.get('CAMDBG'):
        _w = bw('wrist.L'); _n = dorso('metacarpal3.L'); _s = (bw('finger5-1.L') - bw('finger2-1.L')).normalized()
        _d = {'dorso': _n, 'lado': _s, 'lado2': -_s, 'palma': -_n}[os.environ['CAMDBG']]
        look(_w + _d * 0.30 + Vector((0, 0, 0.02)), _w, 50, foco=_w, fstop=16)

def malha_aneis(c, ths_, rg_, th0, th1, z0, z1, mat, passo=0.0052, R=0.0034, fio=0.0007, saida=0.0022, bv_placa=None):
    """anéis de verdade (toros) cobrindo a fresta, por fora do acolchoado; fileiras alternadas inclinadas"""
    bm = bmesh.new(); nseg, nfio = 14, 6
    def raio(th): return float(np.interp(th % (2 * math.pi), ths_ + [2 * math.pi], list(rg_) + [rg_[0]]))
    z = z0; lin = 0
    while z < z1:
        th = th0 + (passo * 0.5 / raio(th0) if lin % 2 else 0.0)
        while th < th1:
            r = raio(th) + saida; ctr = Vector((c.x + r * math.cos(th), c.y + r * math.sin(th), z))
            if bv_placa is not None:   # onde a placa existe nessa altura, não há anel à mostra (a malha fica só na fresta)
                hp_ = bv_placa.ray_cast(Vector((c.x, c.y, z)), Vector((math.cos(th), math.sin(th), 0)), r + 0.05)
                hn_ = bv_placa.find_nearest(ctr, R + fio + 0.0015)
                if hp_[0] is not None or hn_[0] is not None: th += passo / raio(th); continue
            nr = Vector((math.cos(th), math.sin(th), 0)); tg = Vector((-math.sin(th), math.cos(th), 0)); up = Vector((0, 0, 1))
            ang = math.radians(28 if lin % 2 else -28)
            ax = (nr * math.cos(ang) + tg * math.sin(ang)).normalized(); u_ = up; v_ = ax.cross(u_).normalized()
            rows = []
            for i in range(nseg):
                a_ = 2 * math.pi * i / nseg; cc = ctr + (u_ * math.cos(a_) + v_ * math.sin(a_)) * R
                dr = (cc - ctr).normalized(); rw = []
                for j in range(nfio):
                    b_ = 2 * math.pi * j / nfio; rw.append(bm.verts.new(cc + (dr * math.cos(b_) + ax * math.sin(b_)) * fio))
                rows.append(rw)
            for i in range(nseg):
                for j in range(nfio):
                    bm.faces.new((rows[i][j], rows[(i + 1) % nseg][j], rows[(i + 1) % nseg][(j + 1) % nfio], rows[i][(j + 1) % nfio]))
            th += passo / raio(th)
        z += passo * 0.62; lin += 1
    me = bpy.data.meshes.new('malha_aneis'); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    ob = bpy.data.objects.new('malha_aneis', me); sc.collection.objects.link(ob); me.materials.append(mat); return ob

if SHOT == 'axila':
    z_cut = pc.z - 0.07
    S_ = corte(z_cut, objs_esconder=())
    c_ = S_['c']; ths_ = S_['ths']; RO_ = S_['RO']; RI_ = S_['RI']; rs_ = S_['rs']
    bvg_ = mesh_bvh([S_['gamb']])
    # fresta: ângulos do lado direito (x < 0) sem placa
    sem = [i for i, t in enumerate(ths_) if abs(t - math.pi) < math.radians(60) and abs(RO_[i] - RI_[i]) < 1e-6]
    th_a, th_b = ths_[min(sem)], ths_[max(sem)]; th_m = (th_a + th_b) / 2
    print('FRESTA graus', round(math.degrees(th_a), 1), round(math.degrees(th_b), 1))
    rg_ = []
    for t in ths_:
        hh = hits(bvg_, Vector((c_.x, c_.y, z_cut - 0.004)), Vector((math.cos(t), math.sin(t), 0)))
        gg = [h for h in hh if h > rs_[ths_.index(t)] - 0.003 and h < rs_[ths_.index(t)] + 0.08]
        rg_.append(max(gg) if gg else rs_[ths_.index(t)] + 0.016)
    M_MALHA = mat_aco_polido('aco_malha', (0.30, 0.31, 0.33), 0.30, 0.45)
    MAL = malha_aneis(c_, ths_, rg_, th_a + 0.02, th_b - 0.02, z_cut - 0.07, z_cut - 0.0045, M_MALHA, bv_placa=mesh_bvh(S_['placas']))
    # a ponta: lâmina deitada logo abaixo do plano, entrando reto na fresta; para no contato com os anéis
    rr = float(np.interp(th_m, ths_ + [2 * math.pi], rg_ + [rg_[0]])) + 0.0022 + 0.0034 + 0.0007
    nd = Vector((math.cos(th_m), math.sin(th_m), 0)); zt = z_cut - 0.012
    tipP = Vector((c_.x, c_.y, zt)) + nd * (rr + 0.0012)
    dd = -nd; up_ = Vector((0, 0, 1)); y_ = up_.cross(dd).normalized()
    R3 = Matrix((dd, y_, dd.cross(y_))).transposed()
    LAM.matrix_world = Matrix.Translation(tipP - dd * L_LAM) @ R3.to_4x4(); upd()
    # afasta pela direção da lâmina até nenhum ponto dela tocar anel ou acolchoado
    bvm = mesh_bvh([MAL, S_['gamb']] + S_['placas'])
    def _pior():
        pr = 1.0
        for v in LAM.data.vertices:
            q = LAM.matrix_world @ v.co; hh = bvm.find_nearest(q, 0.02)
            if hh[0] is not None: pr = min(pr, (q - hh[0]).length)
        return pr
    pior = _pior()
    while pior > 0.0010:                                            # avança até encostar (≤ 1 mm)
        LAM.matrix_world = Matrix.Translation(dd * 0.0002) @ LAM.matrix_world; upd(); pior = _pior()
    while pior < 0.0005:                                            # sem entrar
        LAM.matrix_world = Matrix.Translation(-dd * 0.0001) @ LAM.matrix_world; upd(); pior = _pior()
    print('FOLGA_PONTA_mm', round(pior * 1000, 2))
    for o in PUNHO: o.hide_render = True
    alvo = tipP + Vector((0, 0, 0.004))
    look(alvo + nd * 0.13 + Vector((0, -0.10, 0.12)), alvo - nd * 0.015 + Vector((0, 0, -0.01)), 34, foco=alvo, fstop=6.0)

# ------------------------------------------------------------------ render
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y = int(1080 * RS), int(1920 * RS); r.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
if SHOT in ('climax', 'axila'):
    sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = -0.55
    # luz de preenchimento baixa na parede de aço por baixo do corte (nunca preto)
    cc_ = S_['c']; luz('FillBaixo', 'AREA', cc_ + Vector((0.0, -0.9, -0.35)), cc_ + Vector((0, 0, -0.10)), 160, (0.92, 0.95, 1.0), 1.6)
    luz('FillLado', 'AREA', cc_ + Vector((-0.9, -0.3, -0.25)), cc_ + Vector((0, 0, -0.10)), 110, (1.0, 0.96, 0.9), 1.4)
    bg.inputs['Strength'].default_value = 0.8
# ------------------------------------------------------------------ conferências
exec(open('/home/user/Teste/tools/check_corpo.py').read())
RC = corpo_check(arm, [body, GB], tol_mm=0.3); LC, OKC = corpo_relatorio(RC, 'armadura %s' % SHOT)
exec(open('/home/user/Teste/tools/check_contact.py').read())
CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000)
CK.pair('corpo x placas', body, PEC, mode='ray'); CK.pair('gambeson x placas', GB, PEC, mode='ray'); CK.pair('corpo x gambeson', body, [GB], mode='ray')
if SHOT == 'axila': checar_lamina = False
if checar_lamina and SHOT == 'climax':
    CK.pair('lâmina cortada x placa cortada', LAM_C, S_['placas'] + [S_['gamb'], S_['corpo']], mode='ray')
    CK.pair('placa cortada x lâmina', [o for o in S_['placas'] if o.name.startswith('couraca')][0], [LAM_C], mode='ray')
elif checar_lamina:
    CK.pair('lâmina x armadura/corpo', LAM, PEC + [GB, body], mode='ray')
    CK.pair('armadura x lâmina', COU, [LAM], mode='ray')
if SHOT == 'axila':
    CK.pair('ponta x malha/acolchoado/placa', LAM, [MAL, S_['gamb']] + S_['placas'], mode='ray'); CK.pair('malha x acolchoado', MAL, [S_['gamb']], mode='ray'); CK.pair('malha x placas', MAL, S_['placas'], mode='ray')
if SHOT == 'manopla':
    CK.pair('luva x lâmina', MAN, [LAM], mode='ray'); CK.pair('lâmina x luva/placas', LAM, [MAN] + PLACAS_M, mode='ray')
    for o_ in PLACAS_M:
        if '_borda' in o_.name: continue
        CK.pair('%s x lâmina' % o_.name, o_, [LAM], mode='ray')
        CK.pair('%s x luva' % o_.name, o_, [LUVA_CK], mode='normal')
        if o_.get('borda'): CK.pair('%s x luva' % o_['borda'], bpy.data.objects[o_['borda']], [LUVA_CK], mode='normal')
        outras_ = [x for x in PLACAS_M if x.name.split('_borda')[0] != o_.name]
        CK.pair('%s x outras placas' % o_.name, o_, outras_, mode='ray')
CK.camera(cam, ([S_['corpo'], S_['gamb'], LAM_C] + S_['placas'] + S_['caps']) if SHOT == 'climax' else ([S_['corpo'], S_['gamb'], LAM, MAL] + S_['placas'] + S_['caps']) if SHOT == 'axila' else ([body, GB, LAM] + PUNHO + PEC + ([MAN] + PLACAS_M if SHOT == 'manopla' else []))); CK.frame(1)
rel = os.path.join(OUT, 'contato_q_%s.md' % SHOT)
CK.report(rel, title='Contato — quadro de teste %s' % SHOT)
with open(rel, 'a') as fh: fh.write('\n' + '\n'.join(LC) + '\n')
print('\n'.join(LC))
r.filepath = os.path.join(OUT, 'q_%s.png' % SHOT); bpy.ops.render.render(write_still=True); print('OK')
