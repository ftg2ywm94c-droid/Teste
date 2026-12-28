# Cachalote (Physeter macrocephalus) — modelo procedural para o Raio-X Curioso.
# Anatomia que precisa ler na tela (fontes em historia.md):
#   - cabeça enorme, quadrada e rombuda (~1/3 do corpo), pele cinza-escura enrugada, cicatrizes claras de lula na cabeça;
#   - mandíbula inferior ESTREITA e comprida, presa por baixo da cabeça, com dentes cônicos SÓ embaixo;
#   - o maxilar de cima não tem dentes à mostra: só os alvéolos onde os dentes de baixo encaixam;
#   - boca por dentro clara (branca-rosada); olho pequeno no canto da boca.
# Escala real: 1 unidade = 1 m. Eixo local: +x = para a frente (focinho), +z = topo da cabeça, -z = lado da mandíbula.
# Uso:  exec(open(.../cachalote_modelo.py).read());  W = build_whale(matrix_world, jaw_deg)
import bpy, bmesh, math
from mathutils import Vector, Matrix

HEAD_L = 5.2          # comprimento da cabeça (m)
HINGE_X = 0.35        # dobradiça da mandíbula
JAW_TIP = 4.55        # ponta da mandíbula (fica atrás do focinho rombudo)

def _sstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def _lerp(a, b, t): return a + (b - a) * t

def _sec_head(x):
    """meia-largura, meia-altura, centro z e expoente da seção do corpo em x (cabeça = caixa arredondada, corpo = elipse)."""
    if x >= 0:
        t = x / HEAD_L
        w = _lerp(1.20, 1.05, t); h = _lerp(1.55, 1.48, t); zc = _lerp(0.0, 0.10, t); n = 4.6
        r = _sstep(HEAD_L - 0.40, HEAD_L, x)                 # focinho quadrado: só arredonda as quinas no fim (rombudo)
        w *= 1 - 0.30 * r ** 3; h *= 1 - 0.18 * r ** 3; zc += 0.06 * r
    else:
        t = min(1.0, -x / 9.0)
        w = _lerp(1.20, 0.55, t ** 1.3); h = _lerp(1.55, 0.75, t ** 1.2); zc = _lerp(0.0, 0.35, t); n = _lerp(3.6, 2.3, min(1, -x / 2.5))
    return w, h, zc, n

def _loft(name, xs, sec, nseg=56, cap_front=True, cap_back=True):
    bm = bmesh.new(); rings = []
    for x in xs:
        w, h, zc, n = sec(x); ring = []
        for i in range(nseg):
            a = 2 * math.pi * i / nseg; c, s = math.cos(a), math.sin(a)
            y = w * math.copysign(abs(c) ** (2 / n), c); z = h * math.copysign(abs(s) ** (2 / n), s) + zc
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(nseg):
            j = (i + 1) % nseg; bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    for ring, rev in ((rings[0], True), (rings[-1], False)):
        if (rev and not cap_back) or (not rev and not cap_front): continue
        c = bm.verts.new(sum((v.co for v in ring), Vector()) / len(ring))
        for i in range(nseg):
            j = (i + 1) % nseg; bm.faces.new((ring[j], ring[i], c) if not rev else (ring[i], ring[j], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    return ob

def _mat_pele():
    m = bpy.data.materials.get('cachalote_pele')
    if m: return m
    m = bpy.data.materials.new('cachalote_pele'); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L(tc.outputs['Object'], mp.inputs['Vector'])
    # rugas: faixas onduladas ao longo do corpo (mais fortes atrás da cabeça) + poros
    wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 2.2
    wv.inputs['Distortion'].default_value = 9.0; wv.inputs['Detail'].default_value = 4; L(mp.outputs['Vector'], wv.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 40; nz.inputs['Detail'].default_value = 8; L(mp.outputs['Vector'], nz.inputs['Vector'])
    sx = N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sx.inputs['Vector'])
    rg = N.new('ShaderNodeMapRange'); rg.inputs['From Min'].default_value = 3.5; rg.inputs['From Max'].default_value = -1.5; L(sx.outputs['X'], rg.inputs['Value'])
    m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L(wv.outputs['Fac'], m1.inputs[0]); L(rg.outputs['Result'], m1.inputs[1])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L(nz.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.35; L(m1.outputs[0], ad.inputs[2])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.55; bp.inputs['Distance'].default_value = 0.02; L(ad.outputs[0], bp.inputs['Height'])
    # cor: cinza-escuro amarronzado, manchas e cicatrizes claras (ventosas e bicos de lula) na cabeça
    vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 1.6; L(mp.outputs['Vector'], vo.inputs['Vector'])
    sc_ = N.new('ShaderNodeMapRange'); sc_.inputs['From Min'].default_value = 0.0; sc_.inputs['From Max'].default_value = 0.008
    sc_.inputs['To Min'].default_value = 1.0; sc_.inputs['To Max'].default_value = 0.0; L(vo.outputs['Distance'], sc_.inputs['Value'])
    hd = N.new('ShaderNodeMapRange'); hd.inputs['From Min'].default_value = 0.5; hd.inputs['From Max'].default_value = 2.0; L(sx.outputs['X'], hd.inputs['Value'])
    nk = N.new('ShaderNodeTexNoise'); nk.inputs['Scale'].default_value = 2.5; L(mp.outputs['Vector'], nk.inputs['Vector'])
    kq = N.new('ShaderNodeMapRange'); kq.inputs['From Min'].default_value = 0.55; kq.inputs['From Max'].default_value = 0.65; L(nk.outputs['Fac'], kq.inputs['Value'])
    m0 = N.new('ShaderNodeMath'); m0.operation = 'MULTIPLY'; L(sc_.outputs['Result'], m0.inputs[0]); L(kq.outputs['Result'], m0.inputs[1])
    ms = N.new('ShaderNodeMath'); ms.operation = 'MULTIPLY'; L(m0.outputs[0], ms.inputs[0]); L(hd.outputs['Result'], ms.inputs[1])
    nb = N.new('ShaderNodeTexNoise'); nb.inputs['Scale'].default_value = 3; L(mp.outputs['Vector'], nb.inputs['Vector'])
    # (ShaderNodeMix tem soquetes repetidos com o mesmo nome: cor = entradas 6/7 e saída 2)
    base = N.new('ShaderNodeMix'); base.data_type = 'RGBA'; L(nb.outputs['Fac'], base.inputs[0])
    base.inputs[6].default_value = (0.045, 0.043, 0.045, 1); base.inputs[7].default_value = (0.10, 0.09, 0.085, 1)
    cic = N.new('ShaderNodeMix'); cic.data_type = 'RGBA'; L(ms.outputs[0], cic.inputs[0]); L(base.outputs[2], cic.inputs[6])
    cic.inputs[7].default_value = (0.36, 0.36, 0.36, 1)
    L(cic.outputs[2], b.inputs['Base Color']); L(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.55; b.inputs['Coat Weight'].default_value = 0.35; b.inputs['Coat Roughness'].default_value = 0.12
    b.inputs['Specular IOR Level'].default_value = 0.5
    return m

def _mat(name, col, rough=0.4, coat=0.0, sss=0.0, sss_col=None):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = sss_col or (0.3, 0.1, 0.08)
    return m

def build_whale(Mw=Matrix(), jaw_deg=30.0, name='cachalote'):
    """Monta cabeça+corpo, mandíbula com dentes, boca clara e olho. Mw: matriz do mundo do cachalote. Retorna dict de objetos."""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.matrix_world = Mw
    xs = [-9.0 + 0.25 * i for i in range(int((HEAD_L + 9.0) / 0.25) + 1)]
    if xs[-1] < HEAD_L: xs.append(HEAD_L)
    body = _loft(name + '_corpo', xs, _sec_head); body.parent = root
    sb = body.modifiers.new('sub', 'SUBSURF'); sb.levels = sb.render_levels = 1
    pele = _mat_pele(); body.data.materials.append(pele)
    boca = _mat('cachalote_boca', (0.46, 0.36, 0.35, 1), 0.40, 0.5, 0.25)            # boca por dentro: branca-rosada, úmida
    body.data.materials.append(boca)
    # o céu da boca (faixa estreita embaixo da cabeça, onde a mandíbula encaixa) usa o material claro
    for p in body.data.polygons:
        c = p.center
        if c.z < -1.25 and abs(c.y) < 0.42 and HINGE_X - 0.2 < c.x < JAW_TIP + 0.1: p.material_index = 1
    # alvéolos no céu da boca (onde os dentes de baixo encaixam): instâncias de discos escuros
    # mandíbula: barra estreita e comprida, presa na dobradiça; seção que afina para a frente
    def sec_jaw(x):
        t = (x - HINGE_X) / (JAW_TIP - HINGE_X)
        return _lerp(0.24, 0.13, t), _lerp(0.30, 0.15, t), 0.0, 2.6
    jx = [HINGE_X + (JAW_TIP - HINGE_X) * i / 40 for i in range(41)]
    jaw = _loft(name + '_mandibula', [x - HINGE_X for x in jx], lambda x: sec_jaw(x + HINGE_X)); jaw.parent = root
    sj = jaw.modifiers.new('sub', 'SUBSURF'); sj.levels = sj.render_levels = 1
    jaw.data.materials.append(pele); jaw.data.materials.append(_mat('cachalote_labio', (0.72, 0.68, 0.64, 1), 0.35, 0.4))
    for p in jaw.data.polygons:
        _hh = sec_jaw(p.center.x + HINGE_X)[1]
        if p.center.z > 0.72 * _hh: p.material_index = 1                                # só a borda de cima clara (gengiva/lábio); lados cinza
    # dentes: cones curvos para trás, dos dois lados do topo da mandíbula (só embaixo — o maxilar não tem dentes)
    dente = _mat('cachalote_dente', (0.86, 0.80, 0.68, 1), 0.28, 0.3, 0.15, (0.4, 0.35, 0.25))
    teeth = []
    for side in (-1, 1):
        for k in range(22):
            x = HINGE_X + 0.75 + k * (JAW_TIP - HINGE_X - 0.95) / 21; t = (x - HINGE_X) / (JAW_TIP - HINGE_X)
            hw, hh = sec_jaw(x)[:2]; ht = _lerp(0.17, 0.10, t) * (0.9 + 0.2 * ((k * 37) % 7) / 7)
            bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=_lerp(0.055, 0.040, t), radius2=0.014, depth=ht)
            th = bpy.context.object; th.name = '%s_dente_%s%02d' % (name, 'E' if side < 0 else 'D', k)
            th.data.materials.append(dente)
            for p in th.data.polygons: p.use_smooth = True
            th.parent = jaw
            th.matrix_parent_inverse = Matrix()
            th.location = (x - HINGE_X, side * hw * 0.55, hh * 0.80 + ht * 0.45)
            th.rotation_euler = (side * math.radians(-8), math.radians(-14), 0)
            teeth.append(th)
    jaw.location = (HINGE_X, 0.0, -1.42)                  # embaixo da cabeça, na linha da boca
    jaw.rotation_euler = (0, math.radians(jaw_deg), 0)    # positivo = abre (a ponta desce)
    # olho pequeno no canto da boca
    for side in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(0, 0, 0)); e = bpy.context.object; e.name = '%s_olho_%d' % (name, side)
        e.data.materials.append(_mat('cachalote_olho', (0.02, 0.02, 0.025, 1), 0.08, 1.0))
        e.parent = root; w, h, zc, n = _sec_head(0.95); e.location = (0.95, side * (w * 0.985 + 0.015), -0.95)
    return dict(root=root, corpo=body, mandibula=jaw, dentes=teeth)
