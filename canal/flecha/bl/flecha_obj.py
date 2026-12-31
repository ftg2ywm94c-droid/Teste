# Flecha — objetos reutilizáveis (escala real, 1 unidade = 1 m): flecha de caça, alvo de madeira com cavalete, campo de tiro.
# Texturas CC0 (fonte e licença em canal/flecha/licencas.md): Poly Haven (HDRI bloem_field_sunrise, fine_grained_wood,
# aerial_grass_rock) e ambientCG (Metal012). O resto é procedural, feito aqui.
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix

TEX = os.environ.get('FLECHA_TEX', '/tmp/claude-0/-home-user-Teste/75ff0b99-2c2f-5544-a27b-445f0a9300f0/scratchpad/flecha/tex')
LEN = 0.74          # flecha inteira (ponta da lâmina até o nock)
R_SHAFT = 0.0037    # haste de carbono 7,4 mm
BH_L = 0.034        # ponta de caça: comprimento das lâminas
BH_R = 0.0155       # raio de corte (3,1 cm de diâmetro)


def _img(path, non_color=False):
    im = bpy.data.images.load(path, check_existing=True)
    if non_color: im.colorspace_settings.name = 'Non-Color'
    return im


def _link(nt, a, b): nt.links.new(a, b)


def mat_carbono():
    m = bpy.data.materials.get('Carbono')
    if m: return m
    m = bpy.data.materials.new('Carbono'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (900, 900, 900)
    ch = N.new('ShaderNodeTexChecker'); ch.inputs['Color1'].default_value = (0.008, 0.008, 0.009, 1); ch.inputs['Color2'].default_value = (0.028, 0.028, 0.03, 1)
    _link(nt, tc.outputs['Object'], mp.inputs[0]); _link(nt, mp.outputs[0], ch.inputs[0]); _link(nt, ch.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.45; b.inputs['Coat Weight'].default_value = 0.35; b.inputs['Coat Roughness'].default_value = 0.15
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08; _link(nt, ch.outputs['Fac'], bp.inputs['Height']); _link(nt, bp.outputs[0], b.inputs['Normal'])
    return m


def mat_aco(name='Aco', rough=0.16, tint=(0.80, 0.80, 0.82)):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N['Principled BSDF']
    d = os.path.join(TEX, 'Metal012', 'Metal012_1K-JPG_')
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (14, 14, 14)
    _link(nt, tc.outputs['Object'], mp.inputs[0])
    tr = N.new('ShaderNodeTexImage'); tr.image = _img(d + 'Roughness.jpg', True); tr.projection = 'BOX'; _link(nt, mp.outputs[0], tr.inputs[0])
    tn = N.new('ShaderNodeTexImage'); tn.image = _img(d + 'NormalGL.jpg', True); tn.projection = 'BOX'; _link(nt, mp.outputs[0], tn.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough * 0.6; mr.inputs['To Max'].default_value = rough * 1.6
    _link(nt, tr.outputs['Color'], mr.inputs['Value']); _link(nt, mr.outputs['Result'], b.inputs['Roughness'])
    nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.35; _link(nt, tn.outputs['Color'], nm.inputs['Color']); _link(nt, nm.outputs[0], b.inputs['Normal'])
    b.inputs['Base Color'].default_value = (*tint, 1); b.inputs['Metallic'].default_value = 1.0
    b.inputs['Anisotropic'].default_value = 0.4
    return m


def mat_plastico(name, color, rough=0.35, sss=0.15):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (0.004, 0.003, 0.002)
    return m


def _obj(name, bm, mats, parent=None, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for mt in mats: me.materials.append(mt)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if parent: ob.parent = parent
    return ob


def _blade(L, R, r0, t=0.0011, inset=0.0022):
    """Uma lâmina: triângulo no plano XZ (X = eixo da flecha, ponta em x=0 apontando para +X? não: ponta em x=0, base em x=-L),
    gume da frente e gume de TRÁS afiados (bisel até espessura zero), miolo com espessura t."""
    bm = bmesh.new()
    P = [Vector((-0.04 * L, 0, 0.0018)), Vector((-0.86 * L, 0, R)), Vector((-L, 0, r0))]    # ponta, canto de trás, raiz de trás
    P = [P[0], P[1], P[2], Vector((-0.30 * L, 0, 0.0016))]                                       # raiz da frente (colada na ponta cônica)
    c = sum(P, Vector()) / 4
    Q = [p + (c - p).normalized() * inset for p in P]
    vo = [bm.verts.new(p) for p in P]
    vf = [bm.verts.new(q + Vector((0, t / 2, 0))) for q in Q]; vb = [bm.verts.new(q - Vector((0, t / 2, 0))) for q in Q]
    n = 4
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vo[i], vo[j], vf[j], vf[i])); bm.faces.new((vo[j], vo[i], vb[i], vb[j]))
    bm.faces.new(vf); bm.faces.new(list(reversed(vb)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def flecha(name='Flecha', vane_colors=((0.95, 0.35, 0.05), (0.95, 0.35, 0.05), (0.92, 0.92, 0.90))):
    """Origem na PONTA da lâmina, eixo +X para a frente (a flecha se estende para -X). Retorna o objeto raiz (vazio)."""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.05
    steel = mat_aco(); dark = mat_aco('AcoEscuro', 0.28, (0.35, 0.35, 0.37))
    # ponta cônica (trocater) + férula
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.0042, radius2=0.0, depth=0.016)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, 'Y'))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(-0.008, 0, 0))
    ob = _obj(name + '_ponta', bm, [steel], root)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.0040, radius2=0.0042, depth=BH_L + 0.010)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, 'Y'))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(-0.012 - (BH_L + 0.010) / 2, 0, 0))
    _obj(name + '_ferula', bm, [dark], root)
    for k in range(3):
        bm = _blade(BH_L, BH_R, 0.0042)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(120 * k), 3, 'X'))
        bmesh.ops.translate(bm, verts=bm.verts, vec=(-0.008, 0, 0))
        _obj(name + '_lamina%d' % k, bm, [steel], root, smooth=False)
    # haste de carbono
    x0 = -0.012 - BH_L - 0.010; Lh = LEN + x0
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=R_SHAFT, radius2=R_SHAFT, depth=Lh)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, 'Y'))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x0 - Lh / 2, 0, 0))
    _obj(name + '_haste', bm, [mat_carbono()], root)
    # nock
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=R_SHAFT * 1.05, radius2=R_SHAFT * 0.9, depth=0.016)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, 'Y'))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(-LEN - 0.006, 0, 0))
    _obj(name + '_nock', bm, [mat_plastico('Nock', (0.9, 0.85, 0.1), 0.3, 0.3)], root)
    # 3 penas (vanes) parabólicas, 5 cm, levemente em hélice
    for k in range(3):
        bm = bmesh.new(); xs = np.linspace(0, 1, 14); top = []; bot = []
        for u in xs:
            h = 0.0145 * math.sin(math.pi * min(1, u * 1.15) ** 0.8) * (1 - 0.15 * u)
            x = -LEN + 0.030 + u * 0.052
            bot.append(bm.verts.new((x, 0, R_SHAFT))); top.append(bm.verts.new((x, 0.0012 * u, R_SHAFT + max(h, 0.0004))))
        for i in range(len(xs) - 1): bm.faces.new((bot[i], bot[i + 1], top[i + 1], top[i]))
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.0004)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(120 * k + 90), 3, 'X'))
        _obj(name + '_pena%d' % k, bm, [mat_plastico('Pena%d' % k, vane_colors[k], 0.4, 0.35)], root)
    return root


def mat_alvo():
    m = bpy.data.materials.get('AlvoMadeira')
    if m: return m
    m = bpy.data.materials.new('AlvoMadeira'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); _link(nt, tc.outputs['Object'], sep.inputs[0])
    td = N.new('ShaderNodeTexImage'); td.image = _img(os.path.join(TEX, 'fine_grained_wood_diff.jpg')); td.projection = 'BOX'
    trr = N.new('ShaderNodeTexImage'); trr.image = _img(os.path.join(TEX, 'fine_grained_wood_rough.jpg'), True); trr.projection = 'BOX'
    tn = N.new('ShaderNodeTexImage'); tn.image = _img(os.path.join(TEX, 'fine_grained_wood_nor.jpg'), True); tn.projection = 'BOX'
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.2, 1.2, 1.2); _link(nt, tc.outputs['Object'], mp.inputs[0])
    for t in (td, trr, tn): _link(nt, mp.outputs[0], t.inputs[0])
    # anéis pintados (padrão de tiro com arco): raio no plano XZ do objeto
    vm = N.new('ShaderNodeVectorMath'); vm.operation = 'LENGTH'
    cxz = N.new('ShaderNodeCombineXYZ'); _link(nt, sep.outputs['X'], cxz.inputs['X']); _link(nt, sep.outputs['Z'], cxz.inputs['Y'])
    _link(nt, cxz.outputs[0], vm.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
    cols = [(0.0, (0.95, 0.78, 0.05)), (0.08, (0.80, 0.07, 0.05)), (0.16, (0.06, 0.32, 0.75)), (0.24, (0.03, 0.03, 0.035)), (0.32, (0.90, 0.89, 0.86)), (0.40, (0.55, 0.40, 0.25))]
    cr.elements[0].position, cr.elements[0].color = cols[0][0], (*cols[0][1], 1)
    cr.elements[1].position, cr.elements[1].color = cols[1][0], (*cols[1][1], 1)
    for p, c in cols[2:]:
        e = cr.elements.new(p); e.color = (*c, 1)
    _link(nt, vm.outputs['Value'], ramp.inputs[0])
    # tinta: mistura com a madeira (veio aparece um pouco por baixo), borda da tinta gasta por ruído
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; nz.inputs['Detail'].default_value = 8; _link(nt, tc.outputs['Object'], nz.inputs['Vector'])
    paint = N.new('ShaderNodeMapRange'); paint.inputs['From Min'].default_value = 0.39; paint.inputs['From Max'].default_value = 0.40
    paint.inputs['To Min'].default_value = 0.86; paint.inputs['To Max'].default_value = 0.0; _link(nt, vm.outputs['Value'], paint.inputs['Value'])
    fz = N.new('ShaderNodeMath'); fz.operation = 'MULTIPLY'; _link(nt, paint.outputs['Result'], fz.inputs[0])
    nzm = N.new('ShaderNodeMapRange'); nzm.inputs['From Min'].default_value = 0.35; nzm.inputs['From Max'].default_value = 0.55; _link(nt, nz.outputs['Fac'], nzm.inputs['Value'])
    _link(nt, nzm.outputs['Result'], fz.inputs[1])
    # só a face da frente (normal do objeto -Y) recebe tinta
    nrm = N.new('ShaderNodeSeparateXYZ'); _link(nt, tc.outputs['Normal'], nrm.inputs[0])
    fr = N.new('ShaderNodeMapRange'); fr.inputs['From Min'].default_value = -0.5; fr.inputs['From Max'].default_value = -0.9; _link(nt, nrm.outputs['Y'], fr.inputs['Value'])
    fz2 = N.new('ShaderNodeMath'); fz2.operation = 'MULTIPLY'; _link(nt, fz.outputs[0], fz2.inputs[0]); _link(nt, fr.outputs['Result'], fz2.inputs[1])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; _link(nt, fz2.outputs[0], mix.inputs['Factor'])
    _link(nt, td.outputs['Color'], mix.inputs['A']); _link(nt, ramp.outputs['Color'], mix.inputs['B']); _link(nt, mix.outputs['Result'], b.inputs['Base Color'])
    rm = N.new('ShaderNodeMix'); rm.data_type = 'FLOAT'; _link(nt, fz2.outputs[0], rm.inputs['Factor'])
    _link(nt, trr.outputs['Color'], rm.inputs['A']); rm.inputs['B'].default_value = 0.55; _link(nt, rm.outputs['Result'], b.inputs['Roughness'])
    # furos de flechas antigas: pontos escuros afundados (Voronoi)
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 9; vo.inputs['Randomness'].default_value = 1; _link(nt, tc.outputs['Object'], vo.inputs['Vector'])
    holes = N.new('ShaderNodeMapRange'); holes.inputs['From Min'].default_value = 0.018; holes.inputs['From Max'].default_value = 0.010; _link(nt, vo.outputs['Distance'], holes.inputs['Value'])
    hz = N.new('ShaderNodeMath'); hz.operation = 'MULTIPLY'; _link(nt, holes.outputs['Result'], hz.inputs[0]); _link(nt, fr.outputs['Result'], hz.inputs[1])
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; _link(nt, hz.outputs[0], dk.inputs['Factor']); _link(nt, mix.outputs['Result'], dk.inputs['A'])
    dk.inputs['B'].default_value = (0.05, 0.035, 0.02, 1); _link(nt, dk.outputs['Result'], b.inputs['Base Color'])
    nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.6; _link(nt, tn.outputs['Color'], nm.inputs['Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; bp.invert = True; _link(nt, hz.outputs[0], bp.inputs['Height']); _link(nt, nm.outputs[0], bp.inputs['Normal'])
    _link(nt, bp.outputs[0], b.inputs['Normal'])
    return m


def alvo(center=(0, 0, 1.42), radius=0.40, thick=0.08):
    """Alvo de madeira redondo, face da frente virada para -Y, num cavalete de 3 pés. Retorna (disco, cavalete)."""
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=radius, radius2=radius, depth=thick)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'X'))
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].normal.dot(e.link_faces[1].normal) < 0.5], offset=0.006, segments=3, affect='EDGES')
    disc = _obj('Alvo', bm, [mat_alvo()])
    disc.location = center
    wood = bpy.data.materials.get('Cavalete') or mat_plastico('Cavalete', (0.30, 0.20, 0.12), 0.7, 0.0)
    legs = []
    # cavalete: dois pés na frente (abertos), um atrás inclinado, apoiando o disco por trás
    for name, base, top in (('PeE', (-0.42, 0.10, 0.0), (-0.20, 0.06, center[2] + 0.30)), ('PeD', (0.42, 0.10, 0.0), (0.20, 0.06, center[2] + 0.30)),
                            ('PeT', (0.0, 0.85, 0.0), (0.0, 0.10, center[2] + 0.25))):
        a_, b_ = Vector(base) + Vector((center[0], center[1], 0)), Vector(top) + Vector((center[0], center[1], 0)); L_ = (b_ - a_).length
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(0.045, 0.03, L_), verts=bm.verts)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, L_ / 2))
        ob = _obj('Cavalete' + name, bm, [wood], smooth=False); ob.location = a_
        ob.rotation_euler = (b_ - a_).to_track_quat('Z', 'Y').to_euler(); legs.append(ob)
    return disc, legs


def campo(sun_strength=4.0, hdri_strength=1.0, rot_z=0.0, sun_elev=None):
    """Mundo: HDRI de campo ao nascer/pôr do sol (Poly Haven, CC0) + chão de grama. Retorna o sol (lâmpada) alinhado ao HDRI."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new('Campo'); sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes
    env = N.new('ShaderNodeTexEnvironment'); env.image = _img(os.path.join(TEX, 'bloem_field_sunrise_2k.hdr'))
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, rot_z)
    _link(nt, tc.outputs['Generated'], mp.inputs[0]); _link(nt, mp.outputs[0], env.inputs[0])
    _link(nt, env.outputs['Color'], N['Background'].inputs['Color']); N['Background'].inputs['Strength'].default_value = hdri_strength
    # direção do sol: pixel mais brilhante do HDRI
    im = env.image; W_, H_ = im.size; px = np.array(im.pixels[:], dtype=np.float32).reshape(H_, W_, 4)[..., :3].sum(-1)
    yy, xx = np.unravel_index(np.argmax(px), px.shape)
    u = (xx + 0.5) / W_; v = (yy + 0.5) / H_
    phi = (u - 0.5) * 2 * math.pi; theta = (v - 0.5) * math.pi            # equiretangular do Blender: u = atan2(y, -x)/2pi + 0.5
    d = Matrix.Rotation(rot_z, 3, 'Z') @ Vector((-math.cos(theta) * math.cos(phi), math.cos(theta) * math.sin(phi), math.sin(theta)))
    if sun_elev is not None:                     # sol do HDRI rente ao horizonte: a lâmpada sobe para a elevação pedida no mesmo azimute
        az = math.atan2(d.y, d.x); el = math.radians(sun_elev); d = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
    ld = bpy.data.lights.new('Sol', 'SUN'); ld.energy = sun_strength; ld.angle = math.radians(1.2); ld.color = (1.0, 0.80, 0.58)
    sun = bpy.data.objects.new('Sol', ld); sc.collection.objects.link(sun)
    sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    print('SOL elev %.1f° azimute %.1f°' % (math.degrees(math.asin(d.z)), math.degrees(math.atan2(d.y, d.x))))
    # chão de grama (textura Poly Haven), grande
    m = bpy.data.materials.new('Grama'); m.use_nodes = True; nt2 = m.node_tree; N2 = nt2.nodes; b = N2['Principled BSDF']
    tcg = N2.new('ShaderNodeTexCoord'); mpg = N2.new('ShaderNodeMapping'); mpg.inputs['Scale'].default_value = (0.25, 0.25, 0.25)
    _link(nt2, tcg.outputs['Object'], mpg.inputs[0])
    for key, sock, nc in (('diff', 'Base Color', False), ('rough', 'Roughness', True)):
        t = N2.new('ShaderNodeTexImage'); t.image = _img(os.path.join(TEX, 'aerial_grass_rock_%s.jpg' % key), nc); _link(nt2, mpg.outputs[0], t.inputs[0]); _link(nt2, t.outputs['Color'], b.inputs[sock])
    tn = N2.new('ShaderNodeTexImage'); tn.image = _img(os.path.join(TEX, 'aerial_grass_rock_nor.jpg'), True); _link(nt2, mpg.outputs[0], tn.inputs[0])
    nm = N2.new('ShaderNodeNormalMap'); _link(nt2, tn.outputs['Color'], nm.inputs['Color']); _link(nt2, nm.outputs[0], b.inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0)); g = bpy.context.object; g.name = 'Chao'; g.data.materials.append(m)
    return sun, d
