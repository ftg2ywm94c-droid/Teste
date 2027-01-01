# Cachalote — quadros de teste do INTERIOR (beats 2–7), com o personagem fixo (MPFB 2, sem remodelar).
#   blender -b -P interior.py -- <saida_dir> <lingua|garganta|escuro|camara1|camara2> [spp] [res_scale]
# Corte anatômico: só a metade de trás das paredes existe (plano de corte y=0); a face do corte mostra as camadas
# (mucosa rosada / músculo vermelho com fibras em anel / gordura clara). A câmera fica do lado aberto, nunca dentro de geometria.
# As paredes CEDEM pelo corpo: cada vértice de dentro é empurrado até a última superfície do corpo na sua direção + folga
# (nada atravessa nada, a mucosa abraça o corpo).
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, 'tex')
_src = open(os.path.join(HERE, 'personagem_mar.py')).read()
exec(_src[:_src.index('# ---------------- pose:')])          # abre o personagem fixo, calção, pele molhada, rosto de susto (sem pose)
import doc_pose as D
SHOT = SHOT
def nrm(*v): return Vector(v).normalized()

# ---------------------------------------------------------------- materiais
def _img(N, fn, nc=True):
    n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.join(TEX, fn), check_existing=True)
    if nc: n.image.colorspace_settings.name = 'Non-Color'
    return n
def mat_mucosa(name='mucosa_int', tint=(0.95, 0.70, 0.68, 1), esc=1.1, umida=0.06):
    m = bpy.data.materials.new(name); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (esc, esc, esc); L(tc.outputs['Object'], mp.inputs['Vector'])
    c, r, nr, h = _img(N, 'mucosa_cor.png', False), _img(N, 'mucosa_rugosidade.png'), _img(N, 'mucosa_normal.png'), _img(N, 'mucosa_altura.png')
    for t in (c, r, nr, h): t.projection = 'BOX'; t.projection_blend = 0.3; L(mp.outputs['Vector'], t.inputs['Vector'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0; L(c.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = tint
    L(mx.outputs[2], b.inputs['Base Color']); L(r.outputs['Color'], b.inputs['Roughness'])
    nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.45; L(nr.outputs['Color'], nm.inputs['Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5; bp.inputs['Distance'].default_value = 0.02; L(h.outputs['Color'], bp.inputs['Height']); L(nm.outputs['Normal'], bp.inputs['Normal'])
    L(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Subsurface Weight'].default_value = 0.25; b.inputs['Subsurface Radius'].default_value = (0.06, 0.02, 0.012); b.inputs['Subsurface Scale'].default_value = 0.5
    b.inputs['Coat Weight'].default_value = 0.6; b.inputs['Coat Roughness'].default_value = umida; L(bp.outputs['Normal'], b.inputs['Coat Normal'])
    return m
def rampa(cr, pontos):
    E = cr.color_ramp.elements
    while len(E) > 1: E.remove(E[-1])
    E[0].position = pontos[0][0]; E[0].color = pontos[0][1]
    for pos, col in pontos[1:]: e = E.new(pos); e.color = col
def mat_corte(name, raio_in, esp):
    """Face do corte: camadas por distância ao eixo (objeto): mucosa → músculo com fibras em anel → gordura clara (blubber)."""
    m = bpy.data.materials.new(name); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sx.inputs['Vector'])
    y2 = N.new('ShaderNodeMath'); y2.operation = 'MULTIPLY'; L(sx.outputs['Y'], y2.inputs[0]); L(sx.outputs['Y'], y2.inputs[1])
    z2 = N.new('ShaderNodeMath'); z2.operation = 'MULTIPLY'; L(sx.outputs['Z'], z2.inputs[0]); L(sx.outputs['Z'], z2.inputs[1])
    s2 = N.new('ShaderNodeMath'); s2.operation = 'ADD'; L(y2.outputs[0], s2.inputs[0]); L(z2.outputs[0], s2.inputs[1])
    rr = N.new('ShaderNodeMath'); rr.operation = 'SQRT'; L(s2.outputs[0], rr.inputs[0])
    t = N.new('ShaderNodeMapRange'); t.inputs['From Min'].default_value = raio_in; t.inputs['From Max'].default_value = raio_in + esp; L(rr.outputs[0], t.inputs['Value'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 14; nz.inputs['Detail'].default_value = 4; L(tc.outputs['Object'], nz.inputs['Vector'])
    tw = N.new('ShaderNodeMath'); tw.operation = 'MULTIPLY_ADD'; L(nz.outputs['Fac'], tw.inputs[0]); tw.inputs[1].default_value = 0.06; L(t.outputs['Result'], tw.inputs[2])
    cr = N.new('ShaderNodeValToRGB'); L(tw.outputs[0], cr.inputs[0])
    rampa(cr, [(0.0, (0.70, 0.32, 0.30, 1)), (0.05, (0.60, 0.20, 0.18, 1)),          # mucosa
               (0.08, (0.25, 0.025, 0.02, 1)), (0.40, (0.36, 0.05, 0.035, 1)),         # músculo vermelho
               (0.45, (0.62, 0.52, 0.38, 1)), (1.0, (0.55, 0.46, 0.33, 1))])           # gordura (blubber)           # gordura (blubber)
    # fibras em anel no músculo (linhas finas concêntricas)
    fb = N.new('ShaderNodeMath'); fb.operation = 'MULTIPLY'; L(rr.outputs[0], fb.inputs[0]); fb.inputs[1].default_value = 180.0
    fs = N.new('ShaderNodeMath'); fs.operation = 'SINE'; L(fb.outputs[0], fs.inputs[0])
    msk = N.new('ShaderNodeMapRange'); msk.inputs['From Min'].default_value = 0.08; msk.inputs['From Max'].default_value = 0.12; L(tw.outputs[0], msk.inputs['Value'])
    msk2 = N.new('ShaderNodeMapRange'); msk2.inputs['From Min'].default_value = 0.42; msk2.inputs['From Max'].default_value = 0.38; L(tw.outputs[0], msk2.inputs['Value'])
    mk = N.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; L(msk.outputs['Result'], mk.inputs[0]); L(msk2.outputs['Result'], mk.inputs[1])
    fk = N.new('ShaderNodeMath'); fk.operation = 'MULTIPLY'; L(fs.outputs[0], fk.inputs[0]); L(mk.outputs[0], fk.inputs[1])
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; L(cr.outputs['Color'], dk.inputs[6]); dk.inputs[7].default_value = (0.85, 0.80, 0.80, 1)
    fpos = N.new('ShaderNodeMath'); fpos.operation = 'MAXIMUM'; L(fk.outputs[0], fpos.inputs[0]); fpos.inputs[1].default_value = 0.0
    L(fpos.outputs[0], dk.inputs[0]); L(dk.outputs[2], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; L(fk.outputs[0], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.35; b.inputs['Coat Weight'].default_value = 0.5; b.inputs['Coat Roughness'].default_value = 0.08
    b.inputs['Subsurface Weight'].default_value = 0.2; b.inputs['Subsurface Radius'].default_value = (0.05, 0.015, 0.01); b.inputs['Subsurface Scale'].default_value = 0.5
    return m
def mat_pregas(name='mucosa_garganta'):
    m = bpy.data.materials.new(name); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sx.inputs['Vector'])
    at = N.new('ShaderNodeMath'); at.operation = 'ARCTAN2'; L(sx.outputs['Y'], at.inputs[0]); L(sx.outputs['Z'], at.inputs[1])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 3; L(tc.outputs['Object'], nz.inputs['Vector'])
    k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; L(at.outputs[0], k.inputs[0]); k.inputs[1].default_value = 9.0; L(nz.outputs['Fac'], k.inputs[2])
    k2 = N.new('ShaderNodeMath'); k2.operation = 'MULTIPLY_ADD'; L(nz.outputs['Fac'], k2.inputs[0]); k2.inputs[1].default_value = 9.0; L(k.outputs[0], k2.inputs[2])
    sn = N.new('ShaderNodeMath'); sn.operation = 'SINE'; L(k2.outputs[0], sn.inputs[0])
    pw = N.new('ShaderNodeMath'); pw.operation = 'MULTIPLY_ADD'; L(sn.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = 0.5; pw.inputs[2].default_value = 0.5
    fn = N.new('ShaderNodeTexNoise'); fn.inputs['Scale'].default_value = 60; fn.inputs['Detail'].default_value = 8; L(tc.outputs['Object'], fn.inputs['Vector'])
    h = N.new('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; L(fn.outputs['Fac'], h.inputs[0]); h.inputs[1].default_value = 0.25; L(pw.outputs[0], h.inputs[2])
    cr = N.new('ShaderNodeValToRGB'); L(pw.outputs[0], cr.inputs[0])
    rampa(cr, [(0.0, (0.40, 0.09, 0.08, 1)), (0.6, (0.58, 0.20, 0.18, 1)), (1.0, (0.70, 0.32, 0.29, 1))])
    L(cr.outputs['Color'], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.8; bp.inputs['Distance'].default_value = 0.03; L(h.outputs[0], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.30; b.inputs['Coat Weight'].default_value = 0.8; b.inputs['Coat Roughness'].default_value = 0.04; L(bp.outputs['Normal'], b.inputs['Coat Normal'])
    b.inputs['Subsurface Weight'].default_value = 0.3; b.inputs['Subsurface Radius'].default_value = (0.06, 0.02, 0.012); b.inputs['Subsurface Scale'].default_value = 0.5
    return m
def mat_rugas_estomago(name='mucosa_estomago'):
    """Rugas gástricas: dobras grossas e sinuosas (ruído distorcido em faixas), revestimento claro e resistente, úmido."""
    m = bpy.data.materials.new(name); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'; wv.inputs['Scale'].default_value = 3.2
    wv.inputs['Distortion'].default_value = 9.0; wv.inputs['Detail'].default_value = 3; wv.inputs['Detail Scale'].default_value = 1.2; L(tc.outputs['Object'], wv.inputs['Vector'])
    fn = N.new('ShaderNodeTexNoise'); fn.inputs['Scale'].default_value = 45; fn.inputs['Detail'].default_value = 8; L(tc.outputs['Object'], fn.inputs['Vector'])
    h = N.new('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; L(fn.outputs['Fac'], h.inputs[0]); h.inputs[1].default_value = 0.2; L(wv.outputs['Fac'], h.inputs[2])
    cr = N.new('ShaderNodeValToRGB'); L(wv.outputs['Fac'], cr.inputs[0])
    rampa(cr, [(0.0, (0.45, 0.16, 0.14, 1)), (0.5, (0.66, 0.36, 0.32, 1)), (1.0, (0.78, 0.55, 0.48, 1))])
    L(cr.outputs['Color'], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.9; bp.inputs['Distance'].default_value = 0.04; L(h.outputs[0], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.35; b.inputs['Coat Weight'].default_value = 0.7; b.inputs['Coat Roughness'].default_value = 0.05; L(bp.outputs['Normal'], b.inputs['Coat Normal'])
    b.inputs['Subsurface Weight'].default_value = 0.25; b.inputs['Subsurface Radius'].default_value = (0.06, 0.02, 0.012); b.inputs['Subsurface Scale'].default_value = 0.5
    return m
def mat_lingua():
    """Dorso da língua: papilas finas (voronoi), sulco do meio, rosa úmido com filme de saliva."""
    m = bpy.data.materials.new('lingua'); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 260; L(tc.outputs['Object'], vo.inputs['Vector'])
    pp = N.new('ShaderNodeMapRange'); pp.inputs['From Min'].default_value = 0.0; pp.inputs['From Max'].default_value = 0.55; pp.inputs['To Min'].default_value = 1.0; pp.inputs['To Max'].default_value = 0.0; L(vo.outputs['Distance'], pp.inputs['Value'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6; nz.inputs['Detail'].default_value = 4; L(tc.outputs['Object'], nz.inputs['Vector'])
    h = N.new('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; L(nz.outputs['Fac'], h.inputs[0]); h.inputs[1].default_value = 0.8; L(pp.outputs['Result'], h.inputs[2])
    cr = N.new('ShaderNodeValToRGB'); L(nz.outputs['Fac'], cr.inputs[0])
    rampa(cr, [(0.3, (0.48, 0.12, 0.13, 1)), (0.7, (0.66, 0.24, 0.25, 1))])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L(pp.outputs['Result'], mx.inputs[0]); L(cr.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (0.78, 0.42, 0.42, 1)
    L(mx.outputs[2], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.003; L(h.outputs[0], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.5; b.inputs['Coat Weight'].default_value = 0.55; b.inputs['Coat Roughness'].default_value = 0.08
    b.inputs['Subsurface Weight'].default_value = 0.35; b.inputs['Subsurface Radius'].default_value = (0.05, 0.015, 0.01); b.inputs['Subsurface Scale'].default_value = 0.4
    return m
def mat_gordura():
    m = bpy.data.materials.new('gordura_fora'); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.55, 0.46, 0.33, 1)
    b.inputs['Roughness'].default_value = 0.4; b.inputs['Subsurface Weight'].default_value = 0.3; b.inputs['Subsurface Scale'].default_value = 0.3; return m

# ---------------------------------------------------------------- corpo do personagem (malha avaliada) em coordenadas do mundo
def upd(): bpy.context.view_layer.update()
def corpo_bvh():
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in (body, cal):
        e = o.evaluated_get(dg); m = e.to_mesh(); V = [o.matrix_world @ v.co for v in m.vertices]; F = [p.vertices[:] for p in m.polygons]; e.to_mesh_clear(); out.append((V, F))
    V = out[0][0] + out[1][0]; F = out[0][1] + [tuple(i + len(out[0][0]) for i in f) for f in out[1][1]]
    return BVHTree.FromPolygons(V, F), V

# ---------------------------------------------------------------- tubo (garganta) em corte, cedendo pelo corpo
def tubo(name, M, x0, x1, raio_fn, esp, bvh, folga=0.010, nseg=96, dx=0.025, pts=None):
    """Tubo ao longo do x local (matriz M = mundo), metade de trás (y>=0). raio_fn(x, theta) = raio de repouso da mucosa.
    Cada vértice de dentro cede até a ÚLTIMA superfície do corpo no raio a partir do eixo + folga."""
    Mi = M.inverted(); bm = bmesh.new(); xs = []; x = x0
    while x <= x1 + 1e-6: xs.append(x); x += dx
    ths = [math.pi * i / nseg for i in range(nseg + 1)]                       # 0..pi: metade de trás (y = sin >= 0)
    rin, rout = [], []
    for x in xs:
        ri, ro = [], []
        for th in ths:
            d = Vector((0, math.sin(th), math.cos(th))); r0 = raio_fn(x, th)
            o = M @ Vector((x, 0, 0)); dw = (M.to_3x3() @ d).normalized(); far = 0.0; p = o
            for _ in range(8):                                               # última superfície do corpo nessa direção
                hit = bvh.ray_cast(p, dw, 1.5)
                if hit[0] is None: break
                far = (hit[0] - o).length; p = hit[0] + dw * 0.0015
            r = max(r0, far + folga) if far > 0 else r0
            ri.append(r); ro.append(r + esp)
        rin.append(ri); rout.append(ro)
    # suaviza o empurrão ao longo do tubo (a mucosa não tem degrau)
    if pts is not None:                                                      # + cada vértice do corpo atrás do corte empurra a célula dele (exato, sem depender de raio)
        for pw in pts:
            pl = Mi @ pw; th = math.atan2(pl.y, pl.z)
            if pl.y < -0.03: continue
            th = min(max(th, 0.0), math.pi); i = int(round((pl.x - x0) / dx)); j = int(round(th / (math.pi / nseg)))
            if 0 <= i < len(xs): rin[i][j] = max(rin[i][j], math.hypot(pl.y, pl.z) + folga)
    nI, nJ = len(xs), len(ths)                                               # dilata o empurrão (±3 fatias, ±3 ângulos): ponta de dedo entre amostras não fura
    rin0 = [[max(rin[ii][jj] for ii in range(max(0, i - 3), min(nI, i + 4)) for jj in range(max(0, j - 3), min(nJ, j + 4))) for j in range(nJ)] for i in range(nI)]
    rin = [row[:] for row in rin0]
    for _ in range(4):
        rin = [[max(rin0[i][j], (rin[max(i - 1, 0)][j] + 2 * rin[i][j] + rin[min(i + 1, len(xs) - 1)][j]) / 4) for j in range(len(ths))] for i in range(len(xs))]   # nunca menor que o empurrão medido
        rin = [[max(rin0[i][j], (rin[i][max(j - 1, 0)] + 2 * rin[i][j] + rin[i][min(j + 1, len(ths) - 1)]) / 4) for j in range(len(ths))] for i in range(len(xs))]
    rout = [[rin[i][j] + esp for j in range(len(ths))] for i in range(len(xs))]
    def ring(rr, x): return [bm.verts.new((x, r * math.sin(th), r * math.cos(th))) for r, th in zip(rr, ths)]
    VI = [ring(rin[i], x) for i, x in enumerate(xs)]; VO = [ring(rout[i], x) for i, x in enumerate(xs)]
    for i in range(len(xs) - 1):
        for j in range(len(ths) - 1):
            f = bm.faces.new((VI[i][j], VI[i + 1][j], VI[i + 1][j + 1], VI[i][j + 1])); f.material_index = 0; f.smooth = True     # mucosa (normal para dentro)
            f = bm.faces.new((VO[i][j], VO[i][j + 1], VO[i + 1][j + 1], VO[i + 1][j])); f.material_index = 2; f.smooth = True     # gordura de fora
        for j in (0, len(ths) - 1):                                          # faces do corte (plano y=0, os dois lados)
            f = bm.faces.new((VI[i][j], VO[i][j], VO[i + 1][j], VI[i + 1][j])); f.material_index = 1; f.normal_update()
            if f.normal.y > 0: f.normal_flip()
    for i in (0, len(xs) - 1):                                               # pontas do tubo: corte também
        for j in range(len(ths) - 1):
            f = bm.faces.new((VI[i][j], VI[i][j + 1], VO[i][j + 1], VO[i][j])); f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index != 1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.matrix_world = M
    return ob

# ---------------------------------------------------------------- pose de dentro: braços para cima (corpo estreito, como mergulho), pernas juntas
def pose_estreita():
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
    for s, sg in (('L', 1), ('R', -1)):
        D.aim(arm, P['upperarm01.' + s], nrm(0.20 * sg, 0.10, 0.975)); D.aim(arm, P['upperarm02.' + s], nrm(0.20 * sg, 0.10, 0.975))
        D.aim(arm, P['lowerarm01.' + s], nrm(0.04 * sg, 0.10, 0.995)); D.aim(arm, P['lowerarm02.' + s], nrm(0.04 * sg, 0.10, 0.995))
        D.aim(arm, P['upperleg01.' + s], nrm(0.02 * sg, 0.02, -1)); D.aim(arm, P['upperleg02.' + s], nrm(0.02 * sg, 0.02, -1))
        D.aim(arm, P['lowerleg01.' + s], nrm(0.0, -0.04, -1))
    D.rot_world(arm, P['head'], Vector((1, 0, 0)), 12)                   # queixo para dentro, entre os braços
    upd(); bpy.ops.object.mode_set(mode='OBJECT')

def pose_dobrada():
    """1ª câmara: de lado, joelhos dobrados, braços recolhidos na frente do peito (sem tocar o tronco)."""
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
    for s, sg in (('L', 1), ('R', -1)):
        D.aim(arm, P['upperarm01.' + s], nrm(0.45 * sg, -0.62, -0.64)); D.aim(arm, P['upperarm02.' + s], nrm(0.45 * sg, -0.62, -0.64))
        D.aim(arm, P['lowerarm01.' + s], nrm(-0.25 * sg, -0.85, 0.46)); D.aim(arm, P['lowerarm02.' + s], nrm(-0.25 * sg, -0.85, 0.46))
        D.aim(arm, P['upperleg01.' + s], nrm(0.10 * sg, -0.80, -0.59)); D.aim(arm, P['upperleg02.' + s], nrm(0.10 * sg, -0.80, -0.59))
        D.aim(arm, P['lowerleg01.' + s], nrm(0.04 * sg, 0.45, -0.89))
    D.rot_world(arm, P['spine02'], Vector((1, 0, 0)), 14); D.rot_world(arm, P['neck01'], Vector((1, 0, 0)), 14)
    upd(); bpy.ops.object.mode_set(mode='OBJECT')

# ---------------------------------------------------------------- luz e mundo
world = bpy.data.worlds.new('W'); sc.world = world; world.node_tree.nodes['Background'].inputs[0].default_value = (0.16, 0.06, 0.055, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 1.6
def luz(name, kind, loc, tgt, energy, color, size=1.0):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    if kind == 'AREA': l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam; cam_d.clip_start = 0.01
cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 24
def look(loc, tgt, lens, fstop=None, focus=None):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = lens
    if fstop: cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = fstop; cam_d.dof.focus_distance = (Vector(focus or tgt) - Vector(loc)).length
OBS = []                                                                 # geometria de cena para os checks
ROT = None
M_MUC = mat_mucosa(); M_GOR = mat_gordura(); M_RUG = mat_rugas_estomago()

if SHOT in ('garganta', 'escuro'):
    pose_estreita()
    # corpo deitado ao longo do tubo, cabeça para a frente/baixo (desce de cabeça), tubo inclinado 28° para baixo
    arm.matrix_world = Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(-90), 4, 'Y'); upd()   # de perfil, barriga para baixo
    bvh0, V0 = corpo_bvh()
    cy = sum(v.y for v in V0) / len(V0); cz = sum(v.z for v in V0) / len(V0)
    xmin = min(v.x for v in V0); xmax = max(v.x for v in V0)
    arm.location -= Vector((0, cy, cz)); upd()
    TILT = Matrix.Rotation(math.radians(58), 4, 'Y')                      # x local aponta para baixo-frente
    arm.matrix_world = TILT @ arm.matrix_world; upd()
    bvh, V = corpo_bvh()
    R0 = 0.20                                                            # garganta: 40 cm de diâmetro
    onda_x = xmax - 0.25 if SHOT == 'escuro' else 99                     # onda de contração atrás dos pés (empurra para baixo)
    def raio(x, th):
        r = R0
        pass
        if SHOT == 'escuro': r -= 0.08 * math.exp(-((x - (xmax + 0.35)) / 0.22) ** 2)                    # anel apertado logo acima dos pés
        return r
    T = tubo('garganta', TILT, xmin - 0.9, xmax + 0.9, raio, 0.55, bvh, pts=V)
    T.data.materials.append(mat_pregas()); T.data.materials.append(mat_corte('corte_garganta', R0, 0.55)); T.data.materials.append(M_GOR)
    OBS = [T]
    if os.environ.get('DBGI'): exec(open(os.environ['DBGI']).read())
    c = TILT @ Vector(((xmin + xmax) / 2, 0, 0))
    if SHOT == 'garganta':
        # barra de escala "40 cm" (rótulo 1 de 2), fora do corpo, ao lado do anel na altura dos ombros
        xs_ = xmin - 0.30; pa = TILT @ Vector((xs_, -0.02, -R0)); pb = TILT @ Vector((xs_, -0.02, R0))
        bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=2 * R0, vertices=12); br = bpy.context.object; br.name = 'barra40'
        br.location = (pa + pb) / 2 + TILT.to_3x3() @ Vector((0, -0.02, 0)); br.rotation_euler = TILT.to_euler()
        mb_ = bpy.data.materials.new('barra'); bb_ = mb_.node_tree.nodes['Principled BSDF']; bb_.inputs['Base Color'].default_value = (1, 1, 1, 1)
        bb_.inputs['Emission Color'].default_value = (1, 1, 1, 1); bb_.inputs['Emission Strength'].default_value = 1.5; br.data.materials.append(mb_)
        for zz in (-R0, R0):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=0.07, vertices=12); tk = bpy.context.object; tk.data.materials.append(mb_)
            tk.location = TILT @ Vector((xs_, -0.04, zz)); tk.rotation_euler = (TILT @ Matrix.Rotation(math.radians(90), 4, 'Y')).to_euler()
        bpy.ops.object.text_add(); tx = bpy.context.object; tx.data.body = '40 cm'; tx.data.size = 0.075; tx.data.align_x = 'CENTER'; tx.data.extrude = 0.002
        tx.data.materials.append(mb_); tx.location = TILT @ Vector((xs_ - 0.10, -0.05, 0)); tx.rotation_euler = (math.radians(90), math.radians(90) - math.radians(28) * 0 , 0)
        tx.rotation_euler = (math.radians(90), 0, math.radians(0)); tx.rotation_euler.rotate(Matrix.Rotation(math.radians(-90 + 58), 3, 'Y').to_euler())
        luz('Key', 'AREA', c + Vector((-1.2, -3.4, 1.4)), c, 110, (1.0, 0.92, 0.86), 2.0)
        luz('Boca', 'AREA', TILT @ Vector((xmin - 1.6, -0.6, 0.5)), c, 160, (1.0, 0.95, 0.88), 1.2)          # luz que vem da boca, atrás
        luz('Fill', 'AREA', c + Vector((1.5, -3.0, -1.2)), c, 60, (0.95, 0.80, 0.78), 2.5)
        if os.environ.get('PERTO'):
            hd = arm.matrix_world @ P['head'].head; look(hd + Vector((0.25, -1.9, 0.10)), hd + Vector((0.12, 0.05, 0.05)), 32)
        else: look(c + Vector((0.0, -4.6, 0.0)), c + Vector((0.0, 0.05, 0.0)), 30)
    else:
        # beat 5 (mais escura): luz da boca some ao fundo, recorte frio fraco no contorno, preenchimento quente baixo — corpo legível a 50%
        luz('Recorte', 'AREA', TILT @ Vector(((xmin + xmax) / 2, 0.15, 0.9)), c, 70, (0.75, 0.85, 1.0), 1.0)
        luz('Boca', 'AREA', TILT @ Vector((xmin - 1.6, -0.5, 0.3)), c, 40, (1.0, 0.9, 0.8), 0.8)
        luz('Fill', 'AREA', c + Vector((0.6, -2.8, 0.2)), c, 90, (0.9, 0.55, 0.50), 3.0)
        world.node_tree.nodes['Background'].inputs[1].default_value = 0.9
        look(c + Vector((0.35, -3.2, 0.0)), c + Vector((0.25, 0.05, 0.0)), 32)

elif SHOT in ('camara1', 'camara2'):
    pose_dobrada()
    if SHOT == 'camara2':                                               # olhos fechados (apagou), rosto relaxado
        for ob in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys]:
            for kb in ob.data.shape_keys.key_blocks:
                if kb.name.startswith('!ex-'): kb.value = {'eyeBlinkLeft': 1.0, 'eyeBlinkRight': 1.0, 'jawOpen': 0.08}.get(kb.name[4:], 0.0)
    arm.matrix_world = Matrix.Rotation(math.radians(55), 4, 'Y') @ Matrix.Rotation(math.radians(90), 4, 'Z'); upd()   # encolhido, de perfil para a câmera, inclinado
    bvh0, V0 = corpo_bvh()
    mn = Vector((min(v.x for v in V0), min(v.y for v in V0), min(v.z for v in V0))); mx = Vector((max(v.x for v in V0), max(v.y for v in V0), max(v.z for v in V0)))
    ctr = (mn + mx) / 2; arm.location -= ctr; upd(); bvh, V = corpo_bvh()
    half = (mx - mn) / 2
    # 1ª câmara: bolsa muscular elipsoidal em volta do corpo (contraída: encosta e cede), metade de trás; chão com bicos de lula
    R1 = Vector((half.x + 0.05, max(half.y + 0.05, 0.40), half.z + 0.05))   # contraída: encosta e cede pelo corpo
    def camara(name, C, R, esp, bvh_, cede=True, pts=None):
        bm = bmesh.new(); nu, nv = 96, 64; rings_i, rings_o = [], []
        DN = [[None] * (nu + 1) for _ in range(nv + 1)]; RR = [[0.0] * (nu + 1) for _ in range(nv + 1)]
        for i in range(nv + 1):
            ph = math.pi * i / nv
            for j in range(nu + 1):
                th = math.pi * j / nu                                       # metade de trás: y >= 0
                d = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)))
                base = Vector((d.x * R.x, d.y * R.y, d.z * R.z)); r0 = base.length; dn = base.normalized(); far = 0.0
                if cede and bvh_:
                    p = C
                    for _ in range(8):
                        hit = bvh_.ray_cast(p, dn, 3.0)
                        if hit[0] is None: break
                        far = (hit[0] - C).length; p = hit[0] + dn * 0.0015
                DN[i][j] = dn; RR[i][j] = max(r0, far + 0.030) if far > 0 else r0
        if pts is not None:                                                 # cada vértice do corpo empurra a célula da sua direção (exato)
            for pw in pts:
                dd = pw - C; u = Vector((dd.x / R.x, dd.y / R.y, dd.z / R.z))
                if u.length < 1e-6: continue
                u.normalize(); i = int(round(math.acos(max(-1, min(1, u.z))) / (math.pi / nv))); th = math.atan2(max(u.y, 0.0), u.x)
                j = int(round(min(max(th, 0), math.pi) / (math.pi / nu)))
                RR[i][j] = max(RR[i][j], dd.dot(DN[i][j]) + 0.030)
            R0_ = [row[:] for row in RR]
            RR = [[max(R0_[ii][jj] for ii in range(max(0, i - 2), min(nv + 1, i + 3)) for jj in range(max(0, j - 2), min(nu + 1, j + 3))) for j in range(nu + 1)] for i in range(nv + 1)]
            for _ in range(3):
                RR = [[max(R0_[i][j], (RR[max(i - 1, 0)][j] + RR[min(i + 1, nv)][j] + RR[i][max(j - 1, 0)] + RR[i][min(j + 1, nu)] + 4 * RR[i][j]) / 8) for j in range(nu + 1)] for i in range(nv + 1)]
        for i in range(nv + 1):
            ri, ro = [], []
            for j in range(nu + 1):
                ri.append(bm.verts.new(C + DN[i][j] * RR[i][j])); ro.append(bm.verts.new(C + DN[i][j] * (RR[i][j] + esp)))
            rings_i.append(ri); rings_o.append(ro)
        for i in range(nv):
            for j in range(nu):
                f = bm.faces.new((rings_i[i][j], rings_i[i][j + 1], rings_i[i + 1][j + 1], rings_i[i + 1][j])); f.material_index = 0; f.smooth = True
                f = bm.faces.new((rings_o[i][j], rings_o[i + 1][j], rings_o[i + 1][j + 1], rings_o[i][j + 1])); f.material_index = 2; f.smooth = True
            for j in (0, nu):
                f = bm.faces.new((rings_i[i][j], rings_o[i][j], rings_o[i + 1][j], rings_i[i + 1][j])); f.material_index = 1
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index != 1])
        for f in bm.faces:
            f.normal_update()
            if f.material_index == 1 and f.normal.y > 0: f.normal_flip()
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
        rmax = max(R); o.data.materials.append(M_RUG); o.data.materials.append(mat_corte('corte_' + name, 0.0, 1.0)); o.data.materials.append(M_GOR)
        # camadas do corte: aqui a distância é ao centro da câmara — material próprio por esfera
        o.data.materials[1] = mat_corte_esfera('corte_' + name, C, R, esp)
        return o
    def mat_corte_esfera(name, C, R, esp):
        m = bpy.data.materials.new(name); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
        # espessura relativa ~ (comprimento normalizado - 1): perto de 0 = mucosa, perto de esp/R = gordura
        tc = N.new('ShaderNodeTexCoord'); vm = N.new('ShaderNodeVectorMath'); vm.operation = 'SUBTRACT'; L(tc.outputs['Object'], vm.inputs[0]); vm.inputs[1].default_value = C
        vd = N.new('ShaderNodeVectorMath'); vd.operation = 'DIVIDE'; L(vm.outputs[0], vd.inputs[0]); vd.inputs[1].default_value = R
        ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L(vd.outputs[0], ln.inputs[0])
        t = N.new('ShaderNodeMapRange'); t.inputs['From Min'].default_value = 1.0; t.inputs['From Max'].default_value = 1.0 + esp / min(R); L(ln.outputs['Value'], t.inputs['Value'])
        cr = N.new('ShaderNodeValToRGB'); L(t.outputs['Result'], cr.inputs[0])
        rampa(cr, [(0.0, (0.80, 0.42, 0.40, 1)), (0.10, (0.42, 0.06, 0.05, 1)), (0.85, (0.55, 0.10, 0.08, 1)), (1.0, (0.70, 0.45, 0.42, 1))])
        wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'RINGS'; wv.inputs['Scale'].default_value = 30; wv.inputs['Distortion'].default_value = 2; L(vm.outputs[0], wv.inputs['Vector'])
        mxx = N.new('ShaderNodeMix'); mxx.data_type = 'RGBA'; mxx.blend_type = 'MULTIPLY'; mxx.inputs[0].default_value = 0.25; L(cr.outputs['Color'], mxx.inputs[6]); L(wv.outputs['Color'], mxx.inputs[7])
        L(mxx.outputs[2], b.inputs['Base Color'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.2; L(wv.outputs['Fac'], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
        b.inputs['Roughness'].default_value = 0.35; b.inputs['Coat Weight'].default_value = 0.5; b.inputs['Coat Roughness'].default_value = 0.08
        return m
    C1 = Vector((0, 0, 0))
    CAM1 = camara('camara_1', C1, R1, 0.16, bvh, pts=V)
    OBS = [CAM1]
    # bicos de lula (quitina marrom-escura, ganchos curvos) presos nas rugas do fundo, longe do corpo
    mbk = bpy.data.materials.new('bico'); bb = mbk.node_tree.nodes['Principled BSDF']
    bb.inputs['Base Color'].default_value = (0.035, 0.020, 0.012, 1); bb.inputs['Roughness'].default_value = 0.22; bb.inputs['Coat Weight'].default_value = 0.6
    bb.inputs['Subsurface Weight'].default_value = 0.15; bb.inputs['Subsurface Radius'].default_value = (0.3, 0.12, 0.05); bb.inputs['Subsurface Scale'].default_value = 0.01
    def bico(nm, loc, nrm_, rot, esc):
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.035, radius2=0.0, depth=0.09); o = bpy.context.object; o.name = nm
        o.data.materials.append(mbk); [setattr(pl, 'use_smooth', True) for pl in o.data.polygons]
        sd = o.modifiers.new('s', 'SUBSURF'); sd.levels = sd.render_levels = 2
        bd = o.modifiers.new('b', 'SIMPLE_DEFORM'); bd.deform_method = 'BEND'; bd.angle = math.radians(150); bd.deform_axis = 'Y'
        o.scale = (esc * 0.55, esc, esc * 1.3); q = Vector((0, 0, 1)).rotation_difference(nrm_)
        o.rotation_euler = (q.to_matrix() @ Matrix.Rotation(rot, 3, 'Z')).to_euler(); o.location = loc + nrm_ * 0.035 * esc
        return o
    import random; rnd = random.Random(5); dg_ = bpy.context.evaluated_depsgraph_get(); em = CAM1.evaluated_get(dg_).to_mesh()
    cand = [(CAM1.matrix_world @ p.center, p.normal.copy()) for p in em.polygons if p.material_index == 0 and p.center.y > 0.12 and p.center.z < -0.05]
    CAM1.evaluated_get(dg_).to_mesh_clear(); bicos = []
    for k in range(400):
        if len(bicos) >= 6 or not cand: break
        pc, nn = rnd.choice(cand)
        if any((pc - b.location).length < 0.25 for b in bicos): continue
        if bvh.find_nearest(pc, 0.22)[0] is not None: continue              # longe do corpo (sem tocar)
        bicos.append(bico('bico%d' % k, pc, (-nn).normalized() if nn.dot(C1 - pc) < 0 else nn.normalized(), rnd.uniform(0, 6.28), rnd.uniform(1.7, 2.3)))
    OBS += bicos
    if SHOT == 'camara2':
        # 2ª câmara ao lado/abaixo, com o líquido digestivo (não encosta no personagem); dobra muscular entre as duas
        R2 = Vector((0.80, 0.70, 0.55)); C2 = Vector((R1.x * 0.35, 0, -(R1.z + 0.16 + R2.z + 0.14 + 0.12)))
        CAM2 = camara('camara_2', C2, R2, 0.14, None, cede=False)
        zd = (C1.z - R1.z - 0.16 + C2.z + R2.z + 0.14) / 2                          # passagem entre as câmaras (dobra muscular), metade de trás
        bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=0.40, vertices=48, location=(C2.x * 0.6, 0.18, zd)); DOB = bpy.context.object; DOB.name = 'dobra'
        DOB.data.materials.append(M_RUG)   # passagem muscular entre as câmaras, mesma mucosa
        for p in DOB.data.polygons: p.use_smooth = True
        NIV = C2.z - 0.05
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=64, radius=1.0)
        for v in bm.verts: v.co = Vector((v.co.x * (R2.x - 0.01), v.co.y * (R2.y - 0.01), v.co.z * (R2.z - 0.01))) + C2
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]; bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, NIV), plane_no=(0, 0, 1), clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]; bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0.004, 0), plane_no=(0, -1, 0), clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
        me = bpy.data.meshes.new('liquido'); bm.to_mesh(me); bm.free(); LIQ = bpy.data.objects.new('liquido', me); sc.collection.objects.link(LIQ)
        ml = bpy.data.materials.new('liquido'); bl = ml.node_tree.nodes['Principled BSDF']; bl.inputs['Base Color'].default_value = (0.85, 0.78, 0.42, 1)
        bl.inputs['Transmission Weight'].default_value = 1.0; bl.inputs['Roughness'].default_value = 0.03; bl.inputs['IOR'].default_value = 1.34
        nzl = ml.node_tree.nodes.new('ShaderNodeTexNoise'); nzl.inputs['Scale'].default_value = 9; bpl = ml.node_tree.nodes.new('ShaderNodeBump'); bpl.inputs['Strength'].default_value = 0.15
        ml.node_tree.links.new(nzl.outputs['Fac'], bpl.inputs['Height']); ml.node_tree.links.new(bpl.outputs['Normal'], bl.inputs['Normal'])
        va_ = ml.node_tree.nodes.new('ShaderNodeVolumeAbsorption'); va_.inputs['Color'].default_value = (0.85, 0.78, 0.40, 1); va_.inputs['Density'].default_value = 0.8
        ml.node_tree.links.new(va_.outputs[0], ml.node_tree.nodes['Material Output'].inputs['Volume']); LIQ.data.materials.append(ml)
        OBS += [CAM2, DOB, LIQ]
        cc = (C1 + C2) / 2
        luz('Key', 'AREA', cc + Vector((-1.2, -4.0, 2.2)), cc, 700, (1.0, 0.92, 0.86), 3.0)
        luz('Fill', 'AREA', cc + Vector((2.5, -3.0, -1.0)), cc, 260, (0.95, 0.82, 0.80), 3.0)
        luz('Dentro', 'POINT', C1 + Vector((0.0, 0.30, R1.z * 0.6)), C1, 25, (1.0, 0.85, 0.75))
        look(cc + Vector((0.0, -6.2, 0.3)), cc + Vector((0.0, 0.2, 0.0)), 30)
    else:
        luz('Key', 'AREA', Vector((-1.0, -3.2, 1.8)), C1, 520, (1.0, 0.92, 0.86), 2.5)
        luz('Fill', 'AREA', Vector((2.0, -2.6, -0.8)), C1, 200, (0.95, 0.82, 0.80), 2.5)
        luz('Dentro', 'POINT', C1 + Vector((0.0, 0.35, R1.z * 0.6)), C1, 20, (1.0, 0.85, 0.75))
        look(Vector((0.1, -4.3, 0.2)), C1 + Vector((0, 0.1, 0)), 30)

elif SHOT == 'lingua':
    exec(_src[_src.index('# ---------------- pose:'):_src.index('# ---------------- mar:')])     # mesma pose do mar (palmas para baixo)
    upd()
    wr = arm.matrix_world @ P['wrist.R'].head; f3 = arm.matrix_world @ P['finger3-3.R'].tail; hp = (wr + f3) / 2
    bvh, V = corpo_bvh(); CHB = arm.matrix_world @ P['spine03'].head
    # língua: superfície larga e úmida sob a mão; cede pela mão (cada vértice desce até ficar 6 mm abaixo da pele na vertical)
    hz = bvh.ray_cast(hp + Vector((0, 0, -0.005)), Vector((0, 0, -1)), 0.3); hz = hz[0].z if hz[0] is not None else hp.z - 0.02
    z0 = hz + 0.022                                                       # a palma afunda ~2 cm no dorso da língua (a língua cede em volta)
    bm = bmesh.new(); n = 200; S_ = 1.3
    dirb = Vector((hp.x - CHB.x, hp.y - CHB.y, 0)).normalized(); cx_, cy_ = hp.x + dirb.x * 0.18, hp.y + dirb.y * 0.18   # centro empurrado para longe do tronco
    vs = [[bm.verts.new((cx_ + (i / n - 0.5) * S_, cy_ + (j / n - 0.5) * S_, 0)) for j in range(n + 1)] for i in range(n + 1)]
    for row in vs:
        for v in row:
            dx_, dy_ = v.co.x - hp.x, v.co.y - hp.y
            ex, ey = abs(v.co.x - cx_) / (S_ / 2), abs(v.co.y - cy_) / (S_ / 2); bord = max(0.0, max(ex, ey) - 0.72) / 0.28
            z = z0 - 0.04 * (dy_ / 0.6) ** 2 + 0.012 * math.sin(dx_ * 9.1) * math.cos(dy_ * 7.3) - 0.22 * bord ** 2     # dorso abaulado, bordas caem (volume)
            top = bvh.ray_cast(Vector((v.co.x, v.co.y, z + 2.0)), Vector((0, 0, -1)), 2.5)
            # se a mão/braço estiver nessa vertical abaixo do topo da língua: a língua desce até 6 mm abaixo do ponto mais baixo da pele
            if top[0] is not None:
                p = top[0]; low = p.z
                for _ in range(30):
                    h2 = bvh.ray_cast(p + Vector((0, 0, -0.0015)), Vector((0, 0, -1)), 2.5)
                    if h2[0] is None: break
                    low = h2[0].z; p = h2[0]
                fundo = low < z0 - 0.08                                       # corpo que desce além da mão (tronco, pernas): fora da língua
                if low < z + 0.016 and not fundo: z = min(z, low - 0.020)
            else: fundo = False
            v.co.z = z
            # corpo DENTRO da espessura da língua (tronco/braço por baixo): essa parte da língua fica de fora (fora do quadro)
            hb = bvh.ray_cast(Vector((v.co.x, v.co.y, z + 0.004)), Vector((0, 0, -1)), 0.26)
            v.tag = hb[0] is not None or fundo
    Z0 = [[vs[i][j].co.z for j in range(n + 1)] for i in range(n + 1)]       # erosão: a borda da cova acompanha o lado da mão (sem lateral entrando)
    for i in range(n + 1):
        for j in range(n + 1):
            vs[i][j].co.z = min(Z0[ii][jj] for ii in range(max(0, i - 3), min(n + 1, i + 4)) for jj in range(max(0, j - 3), min(n + 1, j + 4)))
    for _ in range(2):
        Z1 = [[vs[i][j].co.z for j in range(n + 1)] for i in range(n + 1)]
        for i in range(1, n):
            for j in range(1, n):
                vs[i][j].co.z = min(Z1[i][j], (Z1[i-1][j] + Z1[i+1][j] + Z1[i][j-1] + Z1[i][j+1]) / 4 + 0.0)
    ruim = set()
    for i in range(n + 1):
        for j in range(n + 1):
            if vs[i][j].tag:
                for di in range(-3, 4):
                    for dj in range(-3, 4): ruim.add((i + di, j + dj))
    for i in range(n):
        for j in range(n):
            if any(q in ruim for q in ((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1))): continue
            f = bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1])); f.smooth = True
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); me = bpy.data.meshes.new('lingua'); bm.to_mesh(me); bm.free(); LG = bpy.data.objects.new('lingua', me); sc.collection.objects.link(LG)
    sm = LG.modifiers.new('esp', 'SOLIDIFY'); sm.thickness = 0.18; sm.offset = -1
    LG.data.materials.append(mat_lingua())
    OBS = [LG]
    if os.environ.get('DBG3'): exec(open(os.environ['DBG3']).read()); raise SystemExit
    luz('Key', 'AREA', hp + Vector((-0.6, -1.2, 1.4)), hp, 160, (1.0, 0.94, 0.88), 1.2)
    luz('Fill', 'AREA', hp + Vector((0.9, -0.6, 0.5)), hp, 50, (0.9, 0.85, 1.0), 1.0)
    luz('Rim', 'AREA', hp + Vector((0.3, 1.2, 0.6)), hp, 90, (1.0, 0.85, 0.8), 1.0)
    look(hp + Vector((-0.12, -0.70, 0.22)), hp + Vector((0.02, 0.10, -0.04)), 50, 11.0, hp)

r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 10; sc.cycles.transmission_bounces = 10
r.resolution_x, r.resolution_y = int(1080 * RS), int(1920 * RS); r.resolution_percentage = 100; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 4))
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'

# ---------------------------------------------------------------- conferência: corpo inteiro + corpo × paredes + câmera fora
exec(open('/home/user/Teste/tools/check_corpo.py').read())
RC = corpo_check(arm, [body, cal], tol_mm=0.3); LC, OKC = corpo_relatorio(RC, 'cachalote %s' % SHOT)
exec(open('/home/user/Teste/tools/check_contact.py').read())
CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000)
mobs = [o for o in OBS if o.type == 'MESH']
CK.pair('corpo x paredes', body, mobs, mode='ray'); CK.pair('calcao x paredes', cal, mobs, mode='ray'); CK.camera(cam, [body] + mobs); CK.frame(1)
# folga mínima corpo ↔ paredes (encosta sem atravessar)
dg = bpy.context.evaluated_depsgraph_get(); bvhc, Vc = corpo_bvh(); fmin = 1e9
for o in mobs:
    e = o.evaluated_get(dg); m = e.to_mesh(); bw = BVHTree.FromPolygons([o.matrix_world @ v.co for v in m.vertices], [p.vertices[:] for p in m.polygons]); e.to_mesh_clear()
    for v in Vc[::4]:
        r_ = bw.find_nearest(v, 1.0)
        if r_[0] is not None: fmin = min(fmin, r_[3])
CK.report(os.path.join(OUT, 'contato_%s.md' % SHOT), title='Contato — cachalote %s' % SHOT)
with open(os.path.join(OUT, 'contato_%s.md' % SHOT), 'a') as fh:
    fh.write('\n' + '\n'.join(LC) + '\n- Folga mínima corpo ↔ paredes: %.0f mm (encosta sem atravessar)\n' % (fmin * 1000))
print('FOLGA %.1f mm' % (fmin * 1000)); print('\n'.join(LC))
r.filepath = os.path.join(OUT, 'int_%s.png' % SHOT); bpy.ops.render.render(write_still=True); print('OK')
