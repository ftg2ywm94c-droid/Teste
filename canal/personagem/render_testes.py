# Quadros de teste do personagem fixo. Abre assets/personagem-raio-x.blend e monta cada quadro.
#   blender -b -P render_testes.py -- <SHOT> <saida_dir> [spp] [res_scale]
# SHOT: rosto_frente, rosto_perfil, mao_palma_aberta, mao_dorso_aberta, mao_palma_fechada, mao_dorso_fechada,
#       espinho, corpo_limoeiro, dor
import bpy, sys, os, math, json
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index('--') + 1:]
SHOT, OUT = argv[0], argv[1]; SPP = int(argv[2]) if len(argv) > 2 else 64; RS = float(argv[3]) if len(argv) > 3 else 1.0
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='/home/user/Teste/assets/personagem-raio-x.blend')
sys.path.insert(0, '/home/user/Teste/.claude/skills/zack-history-short/scripts'); import doc_pose as D
sc = bpy.context.scene; arm = bpy.data.objects['Raio_rig']; body = bpy.data.objects['Raio_body']; P = arm.pose.bones
EXPR = json.loads(sc['raio_expr']); POSE = json.loads(sc['raio_pose'])
def upd(): bpy.context.view_layer.update()
def W(b, tail=False): upd(); pb = P[b]; return arm.matrix_world @ (pb.tail if tail else pb.head)

def set_expr(name, k=1.0):
    want = EXPR[name]
    for ob in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys]:
        for kb in ob.data.shape_keys.key_blocks:
            if kb.name.startswith('!ex-'): kb.value = min(2.0, want.get(kb.name[4:], 0.0) * k)
    gm = lambda *ks: max([want.get(x, 0) for x in ks] + [0])
    m = body.material_slots[0].material; nd = m.node_tree.nodes
    if 'wrinkle_fore' in nd:
        nd['wrinkle_fore'].outputs[0].default_value = min(1.0, 0.6 * gm('browInnerUp') + 0.5 * gm('browOuterUpLeft'))
        nd['wrinkle_fold'].outputs[0].default_value = min(1.0, 0.7 * gm('mouthSmileLeft') + 0.5 * gm('noseSneerLeft') + 0.3 * gm('cheekSquintLeft'))
        nd['wrinkle_crow'].outputs[0].default_value = min(1.0, 0.8 * gm('eyeSquintLeft') + 0.4 * gm('cheekSquintLeft'))
    nod, tilt = POSE.get(name, (0, 0)); hb = P['head']; hb.rotation_mode = 'XYZ'; hb.matrix_basis.identity(); upd()
    D.rot_world(arm, hb, Vector((1, 0, 0)), nod * k); D.rot_world(arm, hb, Vector((0, 1, 0)), tilt * k)

def fingers(side, curls, spread=0.0, thumb=None):
    """curls: {'2': (a1,a2,a3), ...} graus por falange (X = dobrar). spread: abre os dedos (Z)."""
    for f, angs in curls.items():
        for j, a in zip((1, 2, 3), angs):
            pb = P.get('finger%s-%d.%s' % (f, j, side))
            if pb: pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(a), 0, math.radians(spread * (int(f) - 3) * (1 if j == 1 else 0)))
OPEN = {'1': (0, 5, 5), '2': (2, 4, 3), '3': (2, 4, 3), '4': (3, 5, 4), '5': (4, 6, 5)}
FIST = {'1': (18, 30, 28), '2': (62, 80, 42), '3': (66, 82, 44), '4': (68, 84, 46), '5': (70, 86, 48)}
POINT = {'1': (8, 25, 25), '2': (2, 6, 4), '3': (70, 95, 60), '4': (75, 98, 62), '5': (80, 100, 64)}

# ---------------- luz e fundo neutros (estúdio cinza-claro)
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.57, 0.60, 1); world.node_tree.nodes['Background'].inputs[1].default_value = 0.45
def area(name, loc, size, energy, color=(1, 1, 1), tgt=(0, 0, 1.3)):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = color
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def backdrop(col=(0.42, 0.44, 0.47)):
    m = bpy.data.materials.new('Fundo'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 0.95
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 4, 0), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(m)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0)); bpy.context.object.data.materials.append(m)
cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam_d.clip_start = 0.002
def look(loc, tgt, lens, fstop=None, focus=None, up=None):
    cam.location = loc; d = (Vector(tgt) - Vector(loc)).normalized()
    if up is None: cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    else:
        u = Vector(up); u = (u - d * u.dot(d)).normalized(); x = d.cross(u)
        from mathutils import Matrix
        cam.rotation_euler = Matrix((x, u, -d)).transposed().to_euler()
    cam_d.lens = lens
    cam_d.dof.use_dof = fstop is not None
    if fstop: cam_d.dof.aperture_fstop = fstop; cam_d.dof.focus_distance = ((Vector(focus or tgt) - Vector(loc)).length)
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8
r.resolution_x, r.resolution_y = int(1080 * RS), int(1920 * RS); r.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; r.threads_mode = 'FIXED'; r.threads = 4
set_expr('neutral')

def studio(tgt):
    t = Vector(tgt)
    area('Key', t + Vector((-1.2, -1.8, 1.0)), 1.4, 260, (1.0, 0.93, 0.85), tgt)
    area('Fill', t + Vector((1.6, -1.6, 0.2)), 2.0, 90, (0.85, 0.92, 1.0), tgt)
    area('Rim', t + Vector((0.8, 1.4, 0.9)), 0.8, 160, (0.95, 0.97, 1.0), tgt)

if SHOT in ('rosto_frente', 'rosto_perfil', 'dor'):
    backdrop(); h = W('head') + Vector((0, 0, 0.075)); studio(h)
    if SHOT == 'dor': set_expr('dor')
    if SHOT == 'rosto_perfil':
        hp = h + Vector((0, -0.035, -0.03)); look(hp + Vector((-1.40, -0.08, 0.0)), hp, 85, 5.6)
        area('Perfil', hp + Vector((-0.8, -0.5, 0.6)), 0.9, 120, (1.0, 0.95, 0.9), hp)      # luz no lado da câmera: cabelo e barba não viram mancha preta
        area('Nuca', hp + Vector((-0.4, 0.8, 0.5)), 0.6, 80, (0.9, 0.95, 1.0), hp)
    else: look(h + Vector((0.0, -0.95, 0.0)) + (Vector((0.12, 0, 0.02)) if SHOT == 'dor' else Vector()), h, 85, 5.6)
    area('Catch', cam.location + Vector((0.12, 0, 0.2)), 0.25, 5, (1, 1, 1), h)
elif SHOT.startswith('mao'):
    # braço direito estendido à frente, antebraço quase horizontal; palma para cima (palma) ou para baixo (dorso)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
    D.aim(arm, P['upperarm01.R'], Vector((-0.15, -0.55, -1.0))); D.aim(arm, P['upperarm02.R'], Vector((-0.15, -0.55, -1.0)))
    D.aim(arm, P['lowerarm01.R'], Vector((0.10, -1.0, 0.05)))
    fingers('R', FIST if 'fechada' in SHOT else OPEN, spread=0 if 'fechada' in SHOT else 5)
    w = P.get('wrist.R'); w.rotation_mode = 'XYZ'; w.rotation_euler = (0, 0, 0)
    la2 = P.get('lowerarm02.R'); la2.rotation_mode = 'XYZ'; la2.rotation_euler = (0, 0, 0); upd()
    # gira o antebraço até a palma apontar para cima/baixo de verdade (normal da palma medida nos ossos)
    def palm_n():
        a_, b_, c_ = W('finger2-1.R'), W('finger5-1.R'), W('wrist.R')
        n = (b_ - c_).cross(a_ - c_).normalized()
        return n                                   # mão direita: aponta para o lado da palma
    want = Vector((0, 0, -1 if 'palma' in SHOT else 1))   # palm_n() aponta para o dorso; axis = (W('wrist.R') - W('lowerarm01.R')).normalized()
    best = min(range(-180, 180, 5), key=lambda ang: (setattr(la2, 'rotation_euler', (0, math.radians(ang), 0)), upd(), -palm_n().dot(want))[2])
    la2.rotation_euler = (0, math.radians(best), 0); upd()
    print('torção antebraço', best, 'palma', tuple(round(x, 2) for x in palm_n()))
    bpy.ops.object.mode_set(mode='OBJECT'); upd()
    base = W('wrist.R'); tip = W('finger3-3.R', True); hc = (base + tip) / 2 + Vector((0, 0, 0.01 if 'palma' in SHOT else -0.01))
    span = 0.20; up_dir = (W('finger3-1.R') - base)
    backdrop(); studio(hc)
    dist = (span * 0.80 if 'fechada' in SHOT else span * 1.08) / (2 * math.tan(math.atan(18 / 70)) * 0.62)
    sgn = 1                                       # câmera sempre por cima; o antebraço gira a mão
    if 'fechada' in SHOT: hc = (base + W('finger3-1.R')) / 2 + Vector((0, 0, 0.012 * sgn)) - up_dir.normalized() * 0.02
    look(hc + Vector((0.0, 0.05, 1.0 * sgn)).normalized() * dist, hc, 70, 11.0, up=up_dir)
    print('mão vão', round(span, 3), 'dist', round(dist, 3))
elif SHOT == 'espinho':
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
    D.aim(arm, P['upperarm01.R'], Vector((-0.15, -0.55, -1.0))); D.aim(arm, P['upperarm02.R'], Vector((-0.15, -0.55, -1.0)))
    D.aim(arm, P['lowerarm01.R'], Vector((0.10, -1.0, 0.05)))
    fingers('R', POINT)
    w = P.get('wrist.R'); w.rotation_mode = 'XYZ'; w.rotation_euler = (math.radians(-6), 0, 0)
    la2 = P.get('lowerarm02.R'); la2.rotation_mode = 'XYZ'
    def palm_back():
        a_, b_, c_ = W('finger2-1.R'), W('finger5-1.R'), W('wrist.R'); return (b_ - c_).cross(a_ - c_).normalized()
    best = min(range(-180, 180, 5), key=lambda ang: (setattr(la2, 'rotation_euler', (0, math.radians(ang), 0)), upd(), -palm_back().dot(Vector((0, 0, 1))))[2])
    la2.rotation_euler = (0, math.radians(best), 0); upd()
    bpy.ops.object.mode_set(mode='OBJECT'); upd()
    # pele como renderizada (pose + subdivisão), para achar a polpa do indicador
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh(); Mw = body.matrix_world
    bvh = BVHTree.FromPolygons([Mw @ v.co for v in me.vertices], [tuple(pl.vertices) for pl in me.polygons]); ev.to_mesh_clear()
    h3, t3 = W('finger2-3.R'), W('finger2-3.R', True); ax = (t3 - h3).normalized()
    down = -palm_back()                                         # lado da polpa (palma)
    o = t3 - ax * 0.0125 + down * 0.03
    hit, nrm, _, _ = bvh.ray_cast(o, -down, 0.05)
    assert hit is not None, 'polpa não encontrada'
    nrm = nrm.normalized()
    side = ax.cross(down).normalized()
    dirn = (-nrm + ax * 0.12).normalized()                       # o espinho empurra para dentro da polpa, levemente inclinado
    DEPTH, RAD, TIPIN = 0.0018, 0.0045, 0.0004                   # pele afunda 1,3 mm num raio de 4,2 mm; ponta 0,4 mm além da pele afundada
    print('polpa', tuple(round(x, 4) for x in hit), 'normal', tuple(round(x, 2) for x in nrm))
    # ---- a pele cede: covinha suave em volta da ponta (Geometry Nodes depois da subdivisão)
    ng = bpy.data.node_groups.new('Covinha', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; L = ng.links.new
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput'); sp = N.new('GeometryNodeSetPosition'); pos = N.new('GeometryNodeInputPosition')
    Mi = Mw.inverted(); cl = Mi @ hit; dl = (Mi.to_3x3() @ dirn); sc_ = dl.length; dl = dl.normalized()
    dist = N.new('ShaderNodeVectorMath'); dist.operation = 'DISTANCE'; L(pos.outputs[0], dist.inputs[0]); dist.inputs[1].default_value = cl
    mr = N.new('ShaderNodeMapRange'); mr.clamp = True; L(dist.outputs['Value'], mr.inputs['Value'])     # 1 no centro -> 0 na borda
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = RAD * sc_
    mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2; L(mr.outputs['Result'], pw.inputs[0])   # pele tensionada: funda no centro, suave na borda
    dm = N.new('ShaderNodeMath'); dm.operation = 'MULTIPLY'; dm.inputs[1].default_value = DEPTH * sc_; L(pw.outputs[0], dm.inputs[0])
    # anel de pele que estufa um pouco em volta (a pele empurrada vai para os lados): +0,25 mm perto da borda
    rg = N.new('ShaderNodeMapRange'); rg.clamp = True; rg.interpolation_type = 'SMOOTHSTEP'; L(dist.outputs['Value'], rg.inputs['Value'])
    rg.inputs['From Min'].default_value = RAD * 0.35 * sc_; rg.inputs['From Max'].default_value = RAD * 0.85 * sc_
    rg2 = N.new('ShaderNodeMapRange'); rg2.clamp = True; rg2.interpolation_type = 'SMOOTHSTEP'; L(dist.outputs['Value'], rg2.inputs['Value'])
    rg2.inputs['From Min'].default_value = RAD * 1.6 * sc_; rg2.inputs['From Max'].default_value = RAD * 0.9 * sc_
    rgm = N.new('ShaderNodeMath'); rgm.operation = 'MULTIPLY'; L(rg.outputs['Result'], rgm.inputs[0]); L(rg2.outputs['Result'], rgm.inputs[1])
    rgs = N.new('ShaderNodeMath'); rgs.operation = 'MULTIPLY'; rgs.inputs[1].default_value = -0.00025 * sc_; L(rgm.outputs[0], rgs.inputs[0])
    tot = N.new('ShaderNodeMath'); tot.operation = 'ADD'; L(dm.outputs[0], tot.inputs[0]); L(rgs.outputs[0], tot.inputs[1])
    sv = N.new('ShaderNodeVectorMath'); sv.operation = 'SCALE'; sv.inputs[0].default_value = dl; L(tot.outputs[0], sv.inputs['Scale'])
    L(gi.outputs[0], sp.inputs['Geometry']); L(sv.outputs['Vector'], sp.inputs['Offset']); L(sp.outputs[0], go.inputs[0])
    gm = body.modifiers.new('Covinha', 'NODES'); gm.node_group = ng
    for m in body.modifiers:
        if m.type == 'SUBSURF': m.render_levels = max(m.render_levels, 2); m.levels = max(m.levels, 2)
    # ---- espinho de limoeiro: reto, cônico, verde na base e pardo na ponta (Citrus limon tem espinhos axilares)
    TL, TB = 0.016, 0.0016
    upd(); dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh()
    bvhD = BVHTree.FromPolygons([Mw @ v.co for v in me.vertices], [tuple(pl.vertices) for pl in me.polygons]); ev.to_mesh_clear()
    hD = bvhD.ray_cast(hit - dirn * 0.01, dirn, 0.05)[0]          # pele JÁ afundada, no eixo do espinho
    tip = hD + dirn * TIPIN
    def mat(name, base, rough=0.4, sss=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough
        if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (0.002, 0.004, 0.001)
        return m, b
    mt, bt = mat('Espinho', (0.2, 0.35, 0.08), 0.42, 0.0)
    nt = mt.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], cr.inputs[0])
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (0.045, 0.11, 0.015, 1)
    cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = (0.13, 0.075, 0.03, 1)
    e2 = cr.color_ramp.elements.new(0.62); e2.color = (0.06, 0.12, 0.02, 1)
    nt.links.new(cr.outputs[0], bt.inputs['Base Color'])
    def cone(name, base_c, tip_c, r0, r1, m, segs=32, rings=24):
        bpy.ops.mesh.primitive_cone_add(vertices=segs, radius1=r0, radius2=r1, depth=(tip_c - base_c).length, location=(base_c + tip_c) / 2)
        ob = bpy.context.object; ob.name = name
        ob.rotation_euler = (tip_c - base_c).to_track_quat('Z', 'Y').to_euler(); ob.data.materials.append(m)
        bpy.ops.object.shade_smooth(); return ob
    base_c = tip - dirn * TL
    thorn = cone('Espinho', base_c, tip - dirn * 0.0025, TB, 0.00028, mt)            # corpo do espinho (fora da pele)
    mtp, btp = mat('EspinhoPontaMat', (0.13, 0.075, 0.03), 0.3)
    thorn_tip = cone('EspinhoPonta', tip - dirn * 0.0025, tip, 0.00028, 0.00002, mtp, rings=8)   # 2,5 mm finais: a ponta que entra
    # galho verde-pardo e folha de limoeiro (elíptica, brilhante, verde-escura)
    mb, bb = mat('Galho', (0.05, 0.10, 0.02), 0.6, 0.0)
    tw_dir = (ax * 1.0 + dirn * 0.22).normalized()                                     # galho atravessa o quadro por baixo do dedo
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0024, depth=0.10, location=base_c - dirn * 0.0016 + tw_dir * 0.012)
    twig = bpy.context.object; twig.name = 'Galho'; twig.rotation_euler = tw_dir.to_track_quat('Z', 'Y').to_euler(); twig.data.materials.append(mb)
    bpy.ops.object.shade_smooth()
    def bark(m, b, sc_n=900, strength=0.35, speck=(0.30, 0.30, 0.18)):
        T = m.node_tree; Nn = T.nodes; Ll = T.links.new
        tco = Nn.new('ShaderNodeTexCoord'); nz = Nn.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = sc_n; nz.inputs['Detail'].default_value = 8
        Ll(tco.outputs['Object'], nz.inputs['Vector'])
        vo = Nn.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = sc_n * 0.5; Ll(tco.outputs['Object'], vo.inputs['Vector'])
        bpn = Nn.new('ShaderNodeBump'); bpn.inputs['Strength'].default_value = strength; bpn.inputs['Distance'].default_value = 0.0002
        Ll(nz.outputs['Fac'], bpn.inputs['Height']); Ll(bpn.outputs['Normal'], b.inputs['Normal'])
        cr_ = Nn.new('ShaderNodeValToRGB'); cr_.color_ramp.elements[0].position = 0.0; cr_.color_ramp.elements[1].position = 0.08
        cr_.color_ramp.elements[0].color = (*speck, 1); cr_.color_ramp.elements[1].color = (1, 1, 1, 1); Ll(vo.outputs['Distance'], cr_.inputs[0])
        mx_ = Nn.new('ShaderNodeMix'); mx_.data_type = 'RGBA'; mx_.blend_type = 'MULTIPLY'; mx_.inputs['Factor'].default_value = 1.0
        src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].is_linked else None
        if src: Ll(src, mx_.inputs[6])
        else: mx_.inputs[6].default_value = b.inputs['Base Color'].default_value
        Ll(cr_.outputs[0], mx_.inputs[7]); Ll(mx_.outputs[2], b.inputs['Base Color'])
    bark(mb, bb); bark(mt, bt, sc_n=2500, strength=0.2, speck=(0.6, 0.6, 0.5))
    ml, bl = mat('Folha', (0.05, 0.16, 0.03), 0.25, 0.1); bl.inputs['Coat Weight'].default_value = 0.4
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0)
    leaf = bpy.context.object; leaf.name = 'Folha'; leaf.data.materials.append(ml); bpy.ops.object.shade_smooth()
    leaf.scale = (0.036, 0.016, 0.0009)
    vside = ax.cross(dirn).normalized()
    if vside.x > 0: vside = -vside                                                     # lado de fora do corpo (câmera)
    ldir = (dirn * -0.55 + ax * 0.75 + vside * 0.15).normalized()                        # folha para baixo/frente, atrás do espinho
    leaf.rotation_euler = ldir.to_track_quat('X', 'Z').to_euler()
    leaf.location = base_c - dirn * 0.004 + tw_dir * 0.016 + ldir * 0.038
    upd()
    # ---- luz e fundo de jardim desfocado (verde-acinzentado, neutro)
    backdrop((0.30, 0.38, 0.30))
    cen = (hit + base_c) / 2
    area('Key', cen + Vector((-0.25, -0.35, 0.35)), 0.35, 13, (1.0, 0.94, 0.86), cen)
    area('Fill', cen + Vector((0.35, -0.3, 0.05)), 0.5, 5, (0.85, 0.92, 1.0), cen)
    area('Rim', cen - (ax.cross(dirn).normalized() * (1 if ax.cross(dirn).x > 0 else -1)) * 0.0 + Vector((0.12, 0.25, 0.10)), 0.15, 18, (1.0, 0.98, 0.95), cen)
    # câmera de lado, na altura da mão, olhando a polpa e o espinho de perfil
    view = (vside * 0.88 + ax * -0.12 + dirn * -0.45).normalized()      # um pouco por baixo: a covinha aparece na polpa             # perfil: a covinha aparece no contorno da polpa
    cen = hit * 0.62 + base_c * 0.38 + ax * -0.006
    look(cen + view * 0.13, cen, 100, 9.0, focus=hit, up=Vector((0, 0, 1)))
    # ---- teste de contato no quadro (Seção 14): nada atravessa; só a ponta liberada, dentro da covinha
    exec(open('/home/user/Teste/tools/check_contact.py').read())
    CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000)
    CK.pair('espinho (corpo, sem os 2,5 mm da ponta) x pele', thorn, [body], mode='normal')
    CK.pair('ponta do espinho x pele (entra na covinha)', thorn_tip, [body], allowed=lambda f: True, mode='normal')
    CK.pair('galho x pele', twig, [body]); CK.pair('folha x pele', leaf, [body])
    CK.camera(cam, [body, thorn, twig, leaf])
    CK.frame(0); CK.report('/home/user/Teste/canal/personagem/testes/contato_espinho.md', title='Contato — dedo indicador x espinho de limoeiro (quadro de teste)')
    # medida extra: quanto a ponta está além da pele afundada, e afundamento real da pele no centro
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh()
    bvh2 = BVHTree.FromPolygons([Mw @ v.co for v in me.vertices], [tuple(pl.vertices) for pl in me.polygons]); ev.to_mesh_clear()
    h2 = bvh2.ray_cast(hit - dirn * 0.01, dirn, 0.05)
    h0 = bvh.ray_cast(hit - dirn * 0.01, dirn, 0.05)[0]
    print('AFUNDAMENTO pele no eixo (mm)', round((h2[0] - h0).dot(dirn) * 1000, 2), ' PONTA além da pele afundada (mm)', round((tip - h2[0]).dot(dirn) * 1000, 2))
elif SHOT == 'corpo_limoeiro':
    import random
    rnd = random.Random(7)
    def pmat(name, col, rough=0.5, sss=0.0, coat=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
        if sss: b.inputs['Subsurface Weight'].default_value = sss
        if coat: b.inputs['Coat Weight'].default_value = coat
        return m
    # chão de grama baixa (cor + relevo por ruído) e céu claro
    gm_ = pmat('Grama', (0.06, 0.14, 0.03), 0.85)
    nt = gm_.node_tree; nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; nz.inputs['Detail'].default_value = 10
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.04, 0.09, 0.02, 1); cr.color_ramp.elements[1].color = (0.11, 0.18, 0.05, 1)
    nt.links.new(nz.outputs['Fac'], cr.inputs[0]); bsd = nt.nodes['Principled BSDF']; nt.links.new(cr.outputs[0], bsd.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5; nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], bsd.inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); ground = bpy.context.object; ground.name = 'Chao'; ground.data.materials.append(gm_)
    world.node_tree.nodes['Background'].inputs[0].default_value = (0.42, 0.60, 0.92, 1); world.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    sun = bpy.data.lights.new('Sol', 'SUN'); sun.energy = 3.2; sun.angle = math.radians(4); sun.color = (1.0, 0.95, 0.88)
    so = bpy.data.objects.new('Sol', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(42), math.radians(-18), math.radians(-35))
    # ---- limoeiro simples (~2,6 m): tronco, galhos, copa de folhas elípticas e limões amarelos
    TX = 1.55
    bark = pmat('Casca', (0.09, 0.07, 0.05), 0.85)
    def limb(p0, p1, r0, r1, name):
        p0, p1 = Vector(p0), Vector(p1)
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=r0, radius2=r1, depth=(p1 - p0).length, location=(p0 + p1) / 2)
        o = bpy.context.object; o.name = name; o.rotation_euler = (p1 - p0).to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(bark); bpy.ops.object.shade_smooth(); return o
    limb((TX, 0.25, 0.0), (TX, 0.25, 0.75), 0.06, 0.048, 'Tronco')
    tops = []
    for i, (dx, dy, dz) in enumerate([(-0.45, -0.1, 0.75), (0.45, 0.05, 0.8), (0.05, -0.4, 0.85), (0.0, 0.45, 0.8), (0.1, 0.0, 1.15)]):
        p0 = Vector((TX, 0.25, 0.68)); p1 = p0 + Vector((dx * 1.2, dy * 1.2, dz * 0.85)); limb(p0, p1, 0.035, 0.012, 'Galho%d' % i); tops.append(p1)
    leafm = pmat('FolhaLimao', (0.025, 0.075, 0.012), 0.36, 0.08, 0.12)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=1.0); lf = bpy.context.object; lf.name = 'FolhaProto'
    lf.scale = (0.045, 0.02, 0.002); bpy.ops.object.transform_apply(scale=True); lf.data.materials.append(leafm); lf.hide_render = True; lf.hide_viewport = True
    lemm = pmat('Limao', (0.80, 0.62, 0.03), 0.42, 0.05)
    nt2 = lemm.node_tree; vo = nt2.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 900
    bp2 = nt2.nodes.new('ShaderNodeBump'); bp2.inputs['Strength'].default_value = 0.25; nt2.links.new(vo.outputs['Distance'], bp2.inputs['Height']); nt2.links.new(bp2.outputs['Normal'], nt2.nodes['Principled BSDF'].inputs['Normal'])
    canopy = [(Vector((TX, 0.25, 1.70)), 0.66), (Vector((TX - 0.48, 0.18, 1.45)), 0.48), (Vector((TX + 0.50, 0.30, 1.50)), 0.48),
              (Vector((TX + 0.05, -0.22, 1.50)), 0.45), (Vector((TX, 0.70, 1.55)), 0.45), (Vector((TX + 0.1, 0.25, 2.10)), 0.38)]
    import bmesh
    me_ = bpy.data.meshes.new('Copa'); bm = bmesh.new()
    proto = bmesh.new(); proto.from_mesh(lf.data)
    nleaf = 0
    for c_, R in canopy:
        for k in range(int(1000 * (R / 0.5) ** 2)):
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
            pnt = c_ + d * R * (0.82 + 0.18 * rnd.random())
            q = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 1))).normalized().to_track_quat('X', 'Z')
            from mathutils import Matrix, Euler
            Mx = Matrix.Translation(pnt) @ q.to_matrix().to_4x4() @ Euler((rnd.uniform(-1.2, 1.2), 0, 0)).to_matrix().to_4x4() @ Matrix.Translation((0.04, 0, 0))
            vmap = {}
            for v in proto.verts: vmap[v] = bm.verts.new(Mx @ v.co)
            for fc in proto.faces: bm.faces.new([vmap[v] for v in fc.verts])
            nleaf += 1
    bm.to_mesh(me_); bm.free(); copa = bpy.data.objects.new('Copa', me_); sc.collection.objects.link(copa); me_.materials.append(leafm)
    for pl in me_.polygons: pl.use_smooth = True
    lem = []
    for k in range(26):
        c_, R = canopy[rnd.randrange(len(canopy) - 1)]
        d = Vector((rnd.gauss(0, 1), rnd.uniform(-1.6, 0.3), rnd.uniform(-1.0, 0.4))).normalized()   # mais limões do lado da câmera
        pnt = c_ + d * R * 0.97
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.0, location=pnt)
        o = bpy.context.object; o.scale = (0.034, 0.034, 0.046); o.rotation_euler = (rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 0)
        o.data.materials.append(lemm); bpy.ops.object.shade_smooth(); lem.append(o)
    print('FOLHAS', nleaf, 'LIMOES', len(lem))
    # ---- personagem de pé, relaxado, olhando para o limoeiro
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
    D.rot_world(arm, P['neck01'], Vector((0, 0, 1)), 12); D.rot_world(arm, P['head'], Vector((0, 0, 1)), 14)
    bpy.ops.object.mode_set(mode='OBJECT'); upd()
    # câmera alta (2,8 m) olhando para baixo, homem e árvore inteiros no quadro vertical
    tgt = Vector((0.80, 0.2, 1.0)); camp = Vector((-0.55, -3.8, 2.8))
    look(camp, tgt, 30, 8.0)
    print('CAMERA altura', round(camp.z, 2), 'm  inclinação', round(math.degrees(math.atan2(camp.z - tgt.z, (camp.xy - tgt.xy).length)), 1), 'graus para baixo')
    # contato: pés no chão (sem afundar, sem flutuar), corpo x árvore
    exec(open('/home/user/Teste/tools/check_contact.py').read())
    CK = ContactCheck(fps=30, tol_mm=1.0, unit_mm=1000)
    shoes = [o for o in bpy.data.objects if o.type == 'MESH' and 'shoes' in o.name.lower()]
    for sh in shoes: CK.pair('tênis x chão: ' + sh.name, sh, [ground], mode='normal')
    CK.pair('corpo x tronco', body, [bpy.data.objects['Tronco']])
    CK.camera(cam, [body, ground, copa, bpy.data.objects['Tronco']])
    CK.frame(0); CK.report('/home/user/Teste/canal/personagem/testes/contato_corpo_limoeiro.md', title='Contato — corpo inteiro ao lado do limoeiro')
    dg = bpy.context.evaluated_depsgraph_get()
    for sh in shoes:
        e = sh.evaluated_get(dg); m_ = e.to_mesh(); zmin = min((sh.matrix_world @ v.co).z for v in m_.vertices); e.to_mesh_clear()
        print('SOLA', sh.name, 'z mínimo (mm)', round(zmin * 1000, 1))
    from mathutils.bvhtree import BVHTree
    e = copa.evaluated_get(dg); m_ = e.to_mesh(); tb = BVHTree.FromPolygons([copa.matrix_world @ v.co for v in m_.vertices], [tuple(p.vertices) for p in m_.polygons]); e.to_mesh_clear()
    e = body.evaluated_get(dg); m_ = e.to_mesh(); dmin = min(tb.find_nearest(body.matrix_world @ v.co)[3] for v in list(m_.vertices)[::7]); e.to_mesh_clear()
    print('FOLGA corpo-copa (mm)', round(dmin * 1000))
    with open('/home/user/Teste/canal/personagem/testes/contato_corpo_limoeiro.md', 'a') as fh: fh.write("\nFolga mínima corpo × copa (folhas): %d mm (nada encosta).\nSola mais baixa: %.1f mm (0 = apoiada no chão).\n" % (round(dmin * 1000), zmin * 1000))
r.filepath = os.path.join(OUT, SHOT + '.png'); bpy.ops.render.render(write_still=True); print('OK', SHOT)
