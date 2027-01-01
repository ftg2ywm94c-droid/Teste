# Cachalote — cena-teste da CÂMARA do estômago para a auditoria técnica do Bruno (27/12/2026).
# Corte da 1ª câmara (muscular, esmaga) + dobra + 2ª câmara com líquido digestivo. Liga/desliga cada item:
#   INST  instanciamento procedural (Geometry Nodes: bicos de lula no chão da 1ª câmara + bolhas no líquido)
#   PBR   textura PBR com mapas completos (cor, rugosidade, normal, altura, AO) — assados aqui do material procedural, 1024 px, sem emenda
#   REFL  reflexos planares (superfície plana do líquido como espelho úmido: rugosidade 0,02 + ressalto de brilho)
#   BLOOM bloom (compositor: Glare tipo Bloom nos realces acima do limiar)
#   VOL   luz volumétrica (névoa homogênea dentro do corte + spot entrando pelo corte = feixe)
#   CG    color grading (compositor: Lift/Gamma/Gain + curva RGB, por cima do AgX)
#   blender -b -P auditoria_camara.py -- <saida.png> <itens separados por vírgula ou ALL ou NONE> [spp] [res_scale]
import bpy, bmesh, sys, os, math, time
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; ITENS = argv[1].upper(); SPP = int(argv[2]) if len(argv) > 2 else 24; RS = float(argv[3]) if len(argv) > 3 else 0.375
ALLI = ['INST', 'PBR', 'REFL', 'BLOOM', 'VOL', 'CG']
ON = set(ALLI) if ITENS == 'ALL' else (set() if ITENS == 'NONE' else set(ITENS.split(',')))
if ITENS.startswith('ALL-'): ON = set(ALLI) - set(ITENS[4:].split(','))
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, 'tex'); os.makedirs(TEX, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; T0 = time.time()

def mat(name): m = bpy.data.materials.new(name); return m, m.node_tree, m.node_tree.nodes, m.node_tree.links.new
def bsdf(N): return N['Principled BSDF']

# ---------------------------------------------------------------- material procedural da mucosa (fonte dos mapas PBR)
# coordenadas num toro 4D (u,v -> cos/sin) => textura sem emenda ao repetir
def mucosa_proc(nt, N, L, uvsrc):
    sep = N.new('ShaderNodeSeparateXYZ'); L(uvsrc, sep.inputs[0])
    def trig(axis, fn):
        m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; m1.inputs[1].default_value = 2 * math.pi; L(sep.outputs[axis], m1.inputs[0])
        m2 = N.new('ShaderNodeMath'); m2.operation = fn; L(m1.outputs[0], m2.inputs[0]); return m2.outputs[0]
    cu, su, cv, sv = trig('X', 'COSINE'), trig('X', 'SINE'), trig('Y', 'COSINE'), trig('Y', 'SINE')
    cmb = N.new('ShaderNodeCombineXYZ'); L(cu, cmb.inputs[0]); L(su, cmb.inputs[1]); L(cv, cmb.inputs[2])
    # pregas (rugas) grandes: voronoi distância à borda, distorcida por ruído
    nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 1.4; nz.inputs['Detail'].default_value = 4; L(cmb.outputs[0], nz.inputs['Vector']); L(sv, nz.inputs['W'])
    mix = N.new('ShaderNodeVectorMath'); mix.operation = 'MULTIPLY_ADD'; L(nz.outputs['Color'], mix.inputs[0]); mix.inputs[1].default_value = (0.35, 0.35, 0.35); L(cmb.outputs[0], mix.inputs[2])
    vo = N.new('ShaderNodeTexVoronoi'); vo.voronoi_dimensions = '4D'; vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 2.2; L(mix.outputs[0], vo.inputs['Vector']); L(sv, vo.inputs['W'])
    pr = N.new('ShaderNodeMapRange'); pr.interpolation_type = 'SMOOTHSTEP'; pr.inputs['From Max'].default_value = 0.09; L(vo.outputs['Distance'], pr.inputs['Value'])
    # granulado fino da mucosa
    fn = N.new('ShaderNodeTexNoise'); fn.noise_dimensions = '4D'; fn.inputs['Scale'].default_value = 18; fn.inputs['Detail'].default_value = 6; L(cmb.outputs[0], fn.inputs['Vector']); L(sv, fn.inputs['W'])
    h = N.new('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; L(fn.outputs['Fac'], h.inputs[0]); h.inputs[1].default_value = 0.18; L(pr.outputs['Result'], h.inputs[2])
    hc = N.new('ShaderNodeMath'); hc.operation = 'MULTIPLY'; hc.use_clamp = True; hc.inputs[1].default_value = 0.85; L(h.outputs[0], hc.inputs[0])
    cr = N.new('ShaderNodeValToRGB'); L(hc.outputs[0], cr.inputs[0])
    cr.color_ramp.elements[0].color = (0.42, 0.16, 0.14, 1); cr.color_ramp.elements[1].color = (0.86, 0.70, 0.63, 1)
    e = cr.color_ramp.elements.new(0.5); e.color = (0.74, 0.52, 0.46, 1)
    rr = N.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.55; rr.inputs['To Max'].default_value = 0.22; L(hc.outputs[0], rr.inputs['Value'])   # sulco fosco, crista úmida
    ao = N.new('ShaderNodeMapRange'); ao.interpolation_type = 'SMOOTHSTEP'; ao.inputs['From Max'].default_value = 0.45; ao.inputs['To Min'].default_value = 0.35; L(hc.outputs[0], ao.inputs['Value'])
    return dict(height=hc.outputs[0], color=cr.outputs[0], rough=rr.outputs['Result'], ao=ao.outputs['Result'])

MAPS = {'cor': 'mucosa_cor.png', 'rug': 'mucosa_rugosidade.png', 'nor': 'mucosa_normal.png', 'alt': 'mucosa_altura.png', 'ao': 'mucosa_ao.png'}
def assar_mapas(res=1024):
    """assa os 5 mapas num plano UV 0..1 (uma vez; fica em bl/tex/)"""
    if all(os.path.exists(os.path.join(TEX, f)) for f in MAPS.values()): return 0.0
    t = time.time()
    bpy.ops.mesh.primitive_plane_add(size=2); pl = bpy.context.object
    m, nt, N, L = mat('assar'); pl.data.materials.append(m)
    uv = N.new('ShaderNodeTexCoord'); P = mucosa_proc(nt, N, L, uv.outputs['UV'])
    em = N.new('ShaderNodeEmission'); out = N['Material Output']; b = bsdf(N)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.device = 'CPU'
    for key, f in MAPS.items():
        img = bpy.data.images.new(key, res, res, float_buffer=(key in ('alt', 'nor'))); img.colorspace_settings.name = 'sRGB' if key == 'cor' else 'Non-Color'
        tn = N.new('ShaderNodeTexImage'); tn.image = img; N.active = tn
        if key == 'nor':
            bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = 0.02
            L(P['height'], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal']); L(b.outputs[0], out.inputs['Surface'])
            sc.cycles.bake_type = 'NORMAL'; sc.render.bake.normal_space = 'TANGENT'
            bpy.ops.object.bake(type='NORMAL')
        else:
            L({'cor': P['color'], 'rug': P['rough'], 'alt': P['height'], 'ao': P['ao']}[key], em.inputs['Color']); L(em.outputs[0], out.inputs['Surface'])
            bpy.ops.object.bake(type='EMIT')
        img.filepath_raw = os.path.join(TEX, f); img.file_format = 'PNG'
        if key in ('alt', 'nor'): img.use_half_precision = False
        img.save(); N.remove(tn)
    bpy.data.objects.remove(pl); return time.time() - t

T_BAKE = assar_mapas() if 'PBR' in ON else 0.0

# ---------------------------------------------------------------- materiais
def mat_mucosa():
    m, nt, N, L = mat('mucosa'); b = bsdf(N); b.inputs['Subsurface Weight'].default_value = 0.15; b.inputs['Subsurface Radius'].default_value = (0.06, 0.02, 0.01)
    b.inputs['Coat Weight'].default_value = 0.35; b.inputs['Coat Roughness'].default_value = 0.12
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.9, 0.9, 0.9); L(tc.outputs['Object'], mp.inputs['Vector'])
    if 'PBR' in ON:                                                      # PBR por imagem: 5 mapas, projeção em caixa
        def img(k, nc=True):
            n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.join(TEX, MAPS[k])); n.projection = 'BOX'; n.projection_blend = 0.3
            if nc: n.image.colorspace_settings.name = 'Non-Color'
            L(mp.outputs['Vector'], n.inputs['Vector']); return n
        c, r, nr, h, a = img('cor', False), img('rug'), img('nor'), img('alt'), img('ao')
        mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
        L(c.outputs['Color'], mul.inputs['A']); L(a.outputs['Color'], mul.inputs['B']); L(mul.outputs['Result'], b.inputs['Base Color'])
        L(r.outputs['Color'], b.inputs['Roughness'])
        nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 1.0; L(nr.outputs['Color'], nm.inputs['Color'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; bp.inputs['Distance'].default_value = 0.03; L(h.outputs['Color'], bp.inputs['Height']); L(nm.outputs['Normal'], bp.inputs['Normal'])
        L(bp.outputs['Normal'], b.inputs['Normal'])
    else:                                                                # sem PBR: cor e rugosidade lisas (o que se teria sem mapas)
        b.inputs['Base Color'].default_value = (0.74, 0.52, 0.46, 1); b.inputs['Roughness'].default_value = 0.38
    return m
def mat_musculo():
    m, nt, N, L = mat('musculo_corte'); b = bsdf(N); b.inputs['Subsurface Weight'].default_value = 0.2; b.inputs['Roughness'].default_value = 0.45
    tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'RINGS'; wv.inputs['Scale'].default_value = 9; wv.inputs['Distortion'].default_value = 3
    L(tc.outputs['Object'], wv.inputs['Vector']); cr = N.new('ShaderNodeValToRGB'); L(wv.outputs['Fac'], cr.inputs[0])
    cr.color_ramp.elements[0].color = (0.28, 0.04, 0.04, 1); cr.color_ramp.elements[1].color = (0.55, 0.12, 0.10, 1); L(cr.outputs[0], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.3; L(wv.outputs['Fac'], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    return m
def mat_serosa():
    m, nt, N, L = mat('serosa'); b = bsdf(N); b.inputs['Base Color'].default_value = (0.70, 0.45, 0.42, 1); b.inputs['Roughness'].default_value = 0.4; return m
def mat_liquido():
    m, nt, N, L = mat('liquido'); b = bsdf(N); b.inputs['Base Color'].default_value = (0.85, 0.80, 0.45, 1); b.inputs['Transmission Weight'].default_value = 0.92
    b.inputs['IOR'].default_value = 1.34
    if 'REFL' in ON: b.inputs['Roughness'].default_value = 0.02; b.inputs['Specular IOR Level'].default_value = 0.8   # espelho plano úmido
    else: b.inputs['Roughness'].default_value = 0.35; b.inputs['Specular IOR Level'].default_value = 0.5             # fosco: sem reflexo nítido
    vab = N.new('ShaderNodeVolumeAbsorption'); vab.inputs['Color'].default_value = (0.75, 0.65, 0.25, 1); vab.inputs['Density'].default_value = 0.8
    L(vab.outputs[0], N['Material Output'].inputs['Volume']); return m
def mat_bico():
    m, nt, N, L = mat('bico_lula'); b = bsdf(N); b.inputs['Base Color'].default_value = (0.10, 0.05, 0.025, 1); b.inputs['Roughness'].default_value = 0.22
    b.inputs['Coat Weight'].default_value = 0.6; return m
def mat_bolha():
    m, nt, N, L = mat('bolha'); b = bsdf(N); b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['IOR'].default_value = 1.0 / 1.34; b.inputs['Roughness'].default_value = 0.0; return m
M_MUC, M_MUS, M_SER, M_LIQ, M_BIC, M_BOL = mat_mucosa(), mat_musculo(), mat_serosa(), mat_liquido(), mat_bico(), mat_bolha()

# ---------------------------------------------------------------- geometria: duas câmaras em corte (metade de trás, plano de corte y=0)
PAREDE = 0.12
def camara(name, c, r):
    """parede da câmara: casca de fora (serosa, 0) + casca de dentro (mucosa, 1) ligadas pela face do corte (músculo, 2) no plano y=0"""
    bm = bmesh.new()
    def meia(rr, idx, inverte):
        g = bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=64, radius=1.0)
        vs = g['verts']
        for v in vs: v.co = Vector((v.co.x * rr[0], -v.co.z * rr[1], v.co.y * rr[2]))     # gira 90° em x: polos no eixo y
        fs = list({f for v in vs for f in v.link_faces})
        for f in fs: f.material_index = idx                                  # índice antes do corte (o corte mantém o índice)
        if inverte: bmesh.ops.reverse_faces(bm, faces=fs)
        bmesh.ops.bisect_plane(bm, geom=vs + list({e for v in vs for e in v.link_edges}) + fs, plane_co=(0, 0, 0), plane_no=(0, -1, 0), clear_outer=True)
    meia(r, 0, False); meia([x - PAREDE for x in r], 1, True)
    # face do corte: liga cada vértice da borda de fora ao da borda de dentro de mesmo ângulo (mesma topologia nas duas cascas)
    bv = [v for v in bm.verts if v.is_boundary]
    def ordena(vs): return sorted(vs, key=lambda v: math.atan2(v.co.z, v.co.x))
    fora = ordena([v for v in bv if any(f.material_index == 0 for f in v.link_faces)])
    dentro = ordena([v for v in bv if any(f.material_index == 1 for f in v.link_faces)])
    assert len(fora) == len(dentro), (len(fora), len(dentro))
    n = len(fora)
    for k in range(n):
        a, b, c_, d = fora[k], fora[(k + 1) % n], dentro[(k + 1) % n], dentro[k]
        f = bm.faces.new((a, b, c_, d)); f.material_index = 2
        if f.normal.y > 0: f.normal_flip()                                  # face do corte olha para a câmera (-y)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.location = c
    for mt in (M_SER, M_MUC, M_MUS): me.materials.append(mt)
    for p in me.polygons: p.use_smooth = p.material_index != 2
    return o
C1, R1 = Vector((0, 0, 0.62)), (1.0, 0.95, 0.86)
C2, R2 = Vector((0.30, 0, -1.20)), (0.82, 0.78, 0.62)
CAM1 = camara('camara_1', C1, R1); CAM2 = camara('camara_2', C2, R2)
# índices: original (dentro do offset -1 = parede cresce para dentro): original é a de fora (serosa=0), nova é a de dentro (mucosa=1), borda=músculo(2)
# dobra muscular entre as câmaras
bpy.ops.mesh.primitive_torus_add(major_radius=0.30, minor_radius=0.13, major_segments=48, minor_segments=24, location=(0.17, 0.10, -0.41))
DOBRA = bpy.context.object; DOBRA.name = 'dobra'; DOBRA.data.materials.append(M_MUC); DOBRA.scale = (1, 1.0, 1.25)
bm = bmesh.new(); bm.from_mesh(DOBRA.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -0.10 / 1.0, 0), plane_no=(0, -1, 0), clear_outer=True)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary]); bm.to_mesh(DOBRA.data); bm.free()
DOBRA.data.materials.append(M_MUS)
for p in DOBRA.data.polygons:
    p.use_smooth = True
    if abs(p.normal.y) > 0.95: p.material_index = 1; p.use_smooth = False
# líquido digestivo na 2ª câmara: elipsoide interno, cortado no plano y=0 e na superfície z=nível (topo PLANO = espelho)
NIVEL = C2.z - 0.12
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=64, radius=1.0)
for v in bm.verts: v.co = Vector((v.co.x * (R2[0] - PAREDE - 0.01), v.co.y * (R2[1] - PAREDE - 0.01), v.co.z * (R2[2] - PAREDE - 0.01))) + C2
g = bm.verts[:] + bm.edges[:] + bm.faces[:]
bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, NIVEL), plane_no=(0, 0, 1), clear_outer=True)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])          # topo plano (o espelho)
g = bm.verts[:] + bm.edges[:] + bm.faces[:]
bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0.004, 0), plane_no=(0, -1, 0), clear_outer=True)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])          # face do corte
me = bpy.data.meshes.new('liquido'); bm.to_mesh(me); bm.free(); LIQ = bpy.data.objects.new('liquido', me); sc.collection.objects.link(LIQ); me.materials.append(M_LIQ)
for p in me.polygons: p.use_smooth = abs(p.normal.z) < 0.98 and abs(p.normal.y) < 0.98

# ---------------------------------------------------------------- INST: Geometry Nodes — bicos de lula no chão da 1ª câmara + bolhas no líquido
def bico_mesh():
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.04, radius2=0.004, depth=0.12)
    for v in bm.verts:                                                    # curva de bico (gancho): desloca em x conforme a altura
        t = (v.co.z + 0.06) / 0.12; v.co.x += 0.05 * t * t; v.co.y *= 0.75
    me = bpy.data.meshes.new('bico'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('bico', me); sc.collection.objects.link(o)
    me.materials.append(M_BIC); [setattr(p, 'use_smooth', True) for p in me.polygons]; o.hide_render = True; o.hide_viewport = True; return o
def bolha_mesh():
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0); me = bpy.data.meshes.new('bolha'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('bolha', me); sc.collection.objects.link(o); me.materials.append(M_BOL); [setattr(p, 'use_smooth', True) for p in me.polygons]
    o.hide_render = True; o.hide_viewport = True; return o
N_INST = {}
if 'INST' in ON:
    BICO, BOLHA = bico_mesh(), bolha_mesh()
    def fin(node, name): return [i for i in node.inputs if i.name == name and i.type == 'VALUE'][0]
    def fout(node): return [o for o in node.outputs if o.type == 'VALUE'][0]
    def gn_espalha(alvo, inst, densidade, esc, sel_z, semente, nome, volume=False):
        ng = bpy.data.node_groups.new(nome, 'GeometryNodeTree')
        ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
        N = ng.nodes; L = ng.links.new; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
        oi = N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = inst; oi.transform_space = 'ORIGINAL'
        if volume:                                                       # bolhas: pontos dentro do volume do líquido
            mv = N.new('GeometryNodeMeshToVolume'); L(gi.outputs[0], mv.inputs[0])
            dp = N.new('GeometryNodeDistributePointsInVolume'); dp.inputs['Density'].default_value = densidade; dp.inputs['Seed'].default_value = semente; L(mv.outputs[0], dp.inputs[0])
            pts = dp.outputs['Points']; rot = None
        else:                                                            # bicos: pontos no chão (normal para cima), virados pela normal + giro aleatório
            dp = N.new('GeometryNodeDistributePointsOnFaces'); dp.distribute_method = 'POISSON'; dp.inputs['Density Max'].default_value = densidade
            dp.inputs['Distance Min'].default_value = 0.07; dp.inputs['Seed'].default_value = semente; L(gi.outputs[0], dp.inputs['Mesh'])
            nrm = N.new('GeometryNodeInputNormal'); sepn = N.new('ShaderNodeSeparateXYZ'); L(nrm.outputs[0], sepn.inputs[0])
            cp = N.new('FunctionNodeCompare'); cp.data_type = 'FLOAT'; cp.operation = 'GREATER_THAN'; cp.inputs['B'].default_value = sel_z; L(sepn.outputs['Z'], cp.inputs['A'])
            L(cp.outputs['Result'], dp.inputs['Selection']); pts = dp.outputs['Points']
            al = N.new('FunctionNodeAlignRotationToVector'); al.axis = 'Z'; L(dp.outputs['Normal'], al.inputs['Vector'])
            rnd = N.new('FunctionNodeRandomValue'); rnd.data_type = 'FLOAT'; fin(rnd, 'Max').default_value = 2 * math.pi; rnd.inputs['Seed'].default_value = semente + 1
            ax = N.new('FunctionNodeRotateRotation'); ax.rotation_space = 'LOCAL'
            eu = N.new('FunctionNodeEulerToRotation'); ce = N.new('ShaderNodeCombineXYZ'); L(fout(rnd), ce.inputs['Z']); L(ce.outputs[0], eu.inputs[0])
            L(al.outputs[0], ax.inputs['Rotation']); L(eu.outputs[0], ax.inputs['Rotate By']); rot = ax.outputs[0]
        rs = N.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT'; fin(rs, 'Min').default_value = esc[0]; fin(rs, 'Max').default_value = esc[1]; rs.inputs['Seed'].default_value = semente + 2
        ip = N.new('GeometryNodeInstanceOnPoints'); L(pts, ip.inputs['Points']); L(oi.outputs['Geometry'], ip.inputs['Instance']); L(fout(rs), ip.inputs['Scale'])
        if rot is not None: L(rot, ip.inputs['Rotation'])
        jg = N.new('GeometryNodeJoinGeometry'); L(gi.outputs[0], jg.inputs[0]); L(ip.outputs[0], jg.inputs[0]); L(jg.outputs[0], go.inputs[0])
        mo = alvo.modifiers.new(nome, 'NODES'); mo.node_group = ng
        return ng
    # alvo dos bicos: superfície de DENTRO da 1ª câmara (elipsoide encolhido pela parede), metade de trás, normal virada para dentro
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=48, radius=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * (R1[0] - PAREDE), -v.co.z * (R1[1] - PAREDE), v.co.y * (R1[2] - PAREDE)))
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0.06, 0), plane_no=(0, -1, 0), clear_outer=True)
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('chao1'); bm.to_mesh(me); bm.free(); CHAO = bpy.data.objects.new('chao_bicos', me); sc.collection.objects.link(CHAO)
    CHAO.location = C1 + Vector((0, 0, 0.004)); CHAO.data.materials.append(M_MUC)
    CHAO.visible_camera = True
    gn_espalha(CHAO, BICO, 70.0, (1.1, 1.7), 0.55, 7, 'GN_bicos')
    # o chão-guia não aparece (só as instâncias): material transparente no guia
    mt, nt_, N_, L_ = mat('guia'); N_.remove(bsdf(N_)); tr = N_.new('ShaderNodeBsdfTransparent'); L_(tr.outputs[0], N_['Material Output'].inputs['Surface']); CHAO.data.materials[0] = mt
    gn_espalha(LIQ, BOLHA, 1600.0, (0.008, 0.026), 0, 11, 'GN_bolhas', volume=True)

# ---------------------------------------------------------------- luz, névoa (VOL), câmera
world = bpy.data.worlds.new('W'); sc.world = world; wn = world.node_tree.nodes; wn['Background'].inputs[0].default_value = (0.20, 0.13, 0.12, 1); wn['Background'].inputs[1].default_value = 0.6
def luz(name, kind, loc, tgt, energy, color, size=1.0, spot=None):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    if kind == 'AREA': l.size = size
    if kind == 'SPOT': l.spot_size = math.radians(spot); l.spot_blend = 0.35; l.shadow_soft_size = 0.05
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
luz('Key', 'AREA', (-2.0, -4.5, 3.2), (0.8, 0.3, -0.2), 600, (1.0, 0.93, 0.86), 2.5)
luz('Fill', 'AREA', (4.5, -3.5, 0.5), (1.2, 0.2, -0.3), 300, (0.86, 0.90, 1.0), 3.0)
luz('Dentro', 'POINT', (0.1, 0.45, 0.80), (0, 0, 0), 18, (1.0, 0.85, 0.75))
luz('Feixe', 'SPOT', (-1.9, -2.2, 3.6), (0.35, 0.55, 0.15), 4200, (1.0, 0.90, 0.75), spot=13)   # entra pelo corte e cruza a 1ª câmara
if 'VOL' in ON:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.2, 0.62, -0.3)); VB = bpy.context.object; VB.name = 'nevoa'; VB.scale = (2.6, 1.2, 3.8)
    m, nt, N, L = mat('nevoa'); N.remove(bsdf(N)); pv = N.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value = 0.35
    pv.inputs['Anisotropy'].default_value = 0.55; pv.inputs['Color'].default_value = (1.0, 0.92, 0.85, 1); L(pv.outputs[0], N['Material Output'].inputs['Volume']); VB.data.materials.append(m)
    VB.visible_shadow = False
cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 24; cam_d.lens = 27
loc, tgt = Vector((0.15, -4.5, 0.95)), Vector((0.15, 0.3, -0.28))
if os.environ.get('CAMREFL'):                                          # prova do reflexo: câmera rasante sobre o líquido, pelo corte aberto
    loc, tgt = Vector((0.30, -1.7, -1.22)), Vector((0.30, 0.45, -1.36)); cam_d.lens = 30
cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()

# ---------------------------------------------------------------- render + compositor (BLOOM, CG)
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8; sc.cycles.glossy_bounces = 4 if 'REFL' in ON else 2; sc.cycles.transmission_bounces = 8; sc.cycles.volume_bounces = 0
sc.cycles.volume_step_rate = 4.0; sc.cycles.volume_max_steps = 256
r.resolution_x, r.resolution_y = int(1080 * RS), int(1920 * RS); r.resolution_percentage = 100; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 4))
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 0.0
if 'BLOOM' in ON or 'CG' in ON:
    ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    N = ng.nodes; L = ng.links.new; rl = N.new('CompositorNodeRLayers'); go = N.new('NodeGroupOutput'); cur = rl.outputs['Image']
    if 'BLOOM' in ON:
        gl = N.new('CompositorNodeGlare'); gl.inputs['Type'].default_value = 'Bloom'; gl.inputs['Quality'].default_value = 'Medium'
        gl.inputs['Threshold'].default_value = 2.0; gl.inputs['Smoothness'].default_value = 0.2; gl.inputs['Strength'].default_value = 0.18; gl.inputs['Size'].default_value = 0.5
        L(cur, gl.inputs['Image']); cur = gl.outputs['Image']
    if 'CG' in ON:
        cb = N.new('CompositorNodeColorBalance'); cb.inputs['Type'].default_value = 'Lift/Gamma/Gain'
        col = [i for i in cb.inputs if i.type == 'RGBA']                 # Lift, Gamma, Gain (cores)
        nm = {}
        for i in cb.inputs:
            if i.type == 'RGBA' and i.name not in nm: nm[i.name] = i
        nm['Lift'].default_value = (1.00, 0.985, 1.02, 1); nm['Gamma'].default_value = (1.02, 1.0, 0.97, 1); nm['Gain'].default_value = (1.05, 1.0, 0.95, 1)
        L(cur, cb.inputs['Image']); cur = cb.outputs['Image']
        cv = N.new('CompositorNodeCurveRGB'); c = cv.mapping.curves[3]; c.points[0].location = (0, 0.02); c.points[1].location = (1, 1)
        c.points.new(0.25, 0.22); c.points.new(0.75, 0.79); cv.mapping.update(); L(cur, cv.inputs['Image']); cur = cv.outputs['Image']
    L(cur, go.inputs[0])
if os.environ.get("DBG"): exec(open(os.environ["DBG"]).read()); sys.exit(0)
if os.environ.get("BBOX"):
    dg = bpy.context.evaluated_depsgraph_get()
    for o in sc.objects:
        if o.type == "MESH":
            e = o.evaluated_get(dg); bb = [e.matrix_world @ Vector(c) for c in e.bound_box]
            print("BB", o.name, [round(min(v[i] for v in bb), 2) for i in range(3)], [round(max(v[i] for v in bb), 2) for i in range(3)])
    sys.exit(0)
r.filepath = OUT; T1 = time.time(); bpy.ops.render.render(write_still=True); T2 = time.time()
print('TEMPO itens=%s render=%.1fs montagem=%.1fs assar=%.1fs res=%dx%d spp=%d' % (','.join(sorted(ON)) or 'NONE', T2 - T1, T1 - T0, T_BAKE, r.resolution_x, r.resolution_y, SPP))
