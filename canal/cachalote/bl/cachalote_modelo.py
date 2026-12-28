# Cachalote (Physeter macrocephalus) — modelo realista, procedural, para o Raio-X Curioso.
# Anatomia de um macho adulto de ~16 m (proporções de referência; fontes em historia.md):
#   - cabeça = ~1/3 do corpo, em forma de caixa: topo quase reto, frente rombuda e alta (órgão do espermacete),
#     a frente passa ~0,8 m da ponta da mandíbula; por baixo a cabeça sobe em rampa da boca até o focinho;
#   - respiradouro único em S, na frente e do lado ESQUERDO do topo da cabeça;
#   - mandíbula inferior estreita como uma vara, encaixada num sulco embaixo da cabeça, com 20–26 dentes
#     cônicos de cada lado; o maxilar de cima não tem dentes à mostra; lábios e boca por dentro claros;
#   - olho pequeno logo atrás do canto da boca; nadadeira peitoral pequena e arredondada atrás dele;
#   - corpo largo atrás da cabeça, corcova dorsal baixa a ~2/3 do comprimento e uma fileira de "nós"
#     (crenulações) até a cauda; pedúnculo da cauda achatado dos lados; caudal triangular larga com entalhe;
#   - pele cinza-escura amarronzada, enrugada como ameixa seca atrás da cabeça, cicatrizes claras de lula
#     (riscos e anéis de ventosa) na cabeça.
# Escala real: 1 unidade = 1 m. Eixo local: +x = para a frente (focinho), +y = lado esquerdo, +z = dorso.
# Uso:  exec(open(.../cachalote_modelo.py).read());  W = build_whale(matrix_world, jaw_deg)
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

SNOUT_X = 5.20        # frente da cabeça
HEAD_BACK = 0.0       # fim da cabeça (logo atrás do olho)
HINGE_X = 0.35        # dobradiça / canto da boca
JAW_TIP = 4.40        # ponta da mandíbula (a cabeça passa ~0,8 m dela)
TAIL_X = -10.80       # fim do pedúnculo (a caudal sai daqui)
_TEXDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '', 'tex')

def _sstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def _lerp(a, b, t): return a + (b - a) * t

def _spline(pts, x):
    """Catmull-Rom em pontos (x decrescente ou crescente)."""
    P = sorted(pts)
    if x <= P[0][0]: return P[0][1]
    if x >= P[-1][0]: return P[-1][1]
    for i in range(len(P) - 1):
        if P[i][0] <= x <= P[i + 1][0]: break
    p0 = P[max(0, i - 1)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(len(P) - 1, i + 2)]
    t = (x - p1[0]) / (p2[0] - p1[0])
    m1 = (p2[1] - p0[1]) / (p2[0] - p0[0]) * (p2[0] - p1[0]); m2 = (p3[1] - p1[1]) / (p3[0] - p1[0]) * (p2[0] - p1[0])
    t2, t3 = t * t, t * t * t
    return (2 * t3 - 3 * t2 + 1) * p1[1] + (t3 - 2 * t2 + t) * m1 + (-2 * t3 + 3 * t2) * p2[1] + (t3 - t2) * m2

#            x       topo   base   meia-larg.  quadratura
_PROF = [(5.20,  1.32, -0.95, 0.92, 4.4), (4.40,  1.46, -1.22, 1.02, 4.4), (3.00,  1.52, -1.42, 1.08, 4.0),
         (1.50,  1.50, -1.55, 1.12, 3.5), (0.30,  1.44, -1.62, 1.18, 3.0), (-1.00, 1.40, -1.74, 1.32, 2.5),
         (-2.50, 1.30, -1.72, 1.32, 2.3), (-4.00, 1.12, -1.52, 1.18, 2.2), (-5.50, 0.98, -1.20, 0.92, 2.2),
         (-7.00, 0.74, -0.80, 0.60, 2.2), (-8.50, 0.44, -0.44, 0.34, 2.3), (-9.80, 0.40, -0.32, 0.22, 2.4),
         (-10.80, 0.30, -0.22, 0.15, 2.4)]
def _prof(k, x): return _spline([(p[0], p[k]) for p in _PROF], x)
def _gauss(x, c, s): return math.exp(-((x - c) / s) ** 2)

def _sec(x):
    top = _prof(1, x); bot = _prof(2, x); w = _prof(3, x); n = _prof(4, x)
    top += 0.20 * _gauss(x, -5.7, 0.55)                                           # corcova dorsal baixa
    for k, c in enumerate((-6.7, -7.25, -7.8, -8.35, -8.9, -9.45)):               # "nós" dorsais até a cauda
        top += (0.065 - 0.007 * k) * _gauss(x, c, 0.16)
    # pedúnculo achatado dos lados: estreita e fica mais alto que largo
    w *= 1 - 0.15 * _sstep(-7.5, -9.5, x)
    # frente rombuda: a seção encolhe por OFFSET (quinas arredondadas de raio R), não por escala → face da frente reta
    R = 0.42; u = _sstep(SNOUT_X - R, SNOUT_X, x)
    if u > 0:
        d = R * (1 - math.sqrt(max(0.0, 1 - u * u)))
        w -= d; top -= d; bot += d
    return w, (top - bot) / 2, (top + bot) / 2, n

def _loft(name, xs, sec, nseg=64, cap_front=True, cap_back=True):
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

# ---------------------------------------------------------------- materiais
def _img(N, fn, non_color=False):
    p = os.path.join(_TEXDIR, fn)
    if not os.path.exists(p): return None
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p, check_existing=True)
    if non_color: t.image.colorspace_settings.name = 'Non-Color'
    return t

def _mat_pele():
    m = bpy.data.materials.get('cachalote_pele')
    if m: return m
    m = bpy.data.materials.new('cachalote_pele'); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sx.inputs['Vector'])
    # rugas finas (as grossas são geometria, no modificador): ondas distorcidas + poros
    wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 7.0
    wv.inputs['Distortion'].default_value = 14.0; wv.inputs['Detail'].default_value = 6; wv.inputs['Detail Scale'].default_value = 1.5
    L(tc.outputs['Object'], wv.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 90; nz.inputs['Detail'].default_value = 10; L(tc.outputs['Object'], nz.inputs['Vector'])
    rg = N.new('ShaderNodeMapRange'); rg.inputs['From Min'].default_value = 2.0; rg.inputs['From Max'].default_value = -1.0
    rg.inputs['To Min'].default_value = 0.45; L(sx.outputs['X'], rg.inputs['Value'])          # rugas mais fortes atrás da cabeça
    m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L(wv.outputs['Fac'], m1.inputs[0]); L(rg.outputs['Result'], m1.inputs[1])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L(nz.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.25; L(m1.outputs[0], ad.inputs[2])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; bp.inputs['Distance'].default_value = 0.008; L(ad.outputs[0], bp.inputs['Height'])
    # cicatrizes de lula na cabeça: grupos de riscos longos e paralelos (marcas de bico/garra, em várias direções) + anéis de ventosa
    def _riscos(rot_deg, esc, lim):
        mp_ = N.new('ShaderNodeMapping'); mp_.inputs['Rotation'].default_value = (math.radians(rot_deg * 0.4), math.radians(rot_deg * 0.7), math.radians(rot_deg))
        L(tc.outputs['Object'], mp_.inputs['Vector'])
        wv_ = N.new('ShaderNodeTexWave'); wv_.wave_type = 'BANDS'; wv_.wave_profile = 'SAW'; wv_.inputs['Scale'].default_value = esc
        wv_.inputs['Distortion'].default_value = 1.2; wv_.inputs['Detail'].default_value = 2; L(mp_.outputs['Vector'], wv_.inputs['Vector'])
        ln = N.new('ShaderNodeMapRange'); ln.inputs['From Min'].default_value = 0.955; ln.inputs['From Max'].default_value = 0.99; L(wv_.outputs['Fac'], ln.inputs['Value'])
        nm_ = N.new('ShaderNodeTexNoise'); nm_.inputs['Scale'].default_value = 1.1 + rot_deg % 7 * 0.2; nm_.inputs['Detail'].default_value = 3; L(mp_.outputs['Vector'], nm_.inputs['Vector'])
        mk = N.new('ShaderNodeMapRange'); mk.inputs['From Min'].default_value = lim; mk.inputs['From Max'].default_value = lim + 0.05; L(nm_.outputs['Fac'], mk.inputs['Value'])
        o_ = N.new('ShaderNodeMath'); o_.operation = 'MULTIPLY'; L(ln.outputs['Result'], o_.inputs[0]); L(mk.outputs['Result'], o_.inputs[1]); return o_
    ra, rb, rc = _riscos(25, 9.0, 0.60), _riscos(-50, 11.0, 0.62), _riscos(95, 8.0, 0.63)
    r_ab = N.new('ShaderNodeMath'); r_ab.operation = 'MAXIMUM'; L(ra.outputs[0], r_ab.inputs[0]); L(rb.outputs[0], r_ab.inputs[1])
    risc = N.new('ShaderNodeMath'); risc.operation = 'MAXIMUM'; L(r_ab.outputs[0], risc.inputs[0]); L(rc.outputs[0], risc.inputs[1])
    vr = N.new('ShaderNodeTexVoronoi'); vr.inputs['Scale'].default_value = 7.0; vr.inputs['Randomness'].default_value = 1.0; L(tc.outputs['Object'], vr.inputs['Vector'])
    an = N.new('ShaderNodeMath'); an.operation = 'SUBTRACT'; L(vr.outputs['Distance'], an.inputs[0]); an.inputs[1].default_value = 0.14
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L(an.outputs[0], ab.inputs[0])
    r2 = N.new('ShaderNodeMapRange'); r2.inputs['From Max'].default_value = 0.015; r2.inputs['To Min'].default_value = 1.0; r2.inputs['To Max'].default_value = 0.0; L(ab.outputs[0], r2.inputs['Value'])
    nr = N.new('ShaderNodeTexNoise'); nr.inputs['Scale'].default_value = 1.7; L(tc.outputs['Object'], nr.inputs['Vector'])
    rq = N.new('ShaderNodeMapRange'); rq.inputs['From Min'].default_value = 0.62; rq.inputs['From Max'].default_value = 0.68; L(nr.outputs['Fac'], rq.inputs['Value'])
    anel = N.new('ShaderNodeMath'); anel.operation = 'MULTIPLY'; L(r2.outputs['Result'], anel.inputs[0]); L(rq.outputs['Result'], anel.inputs[1])
    mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L(risc.outputs[0], mx.inputs[0]); L(anel.outputs[0], mx.inputs[1])
    hd = N.new('ShaderNodeMapRange'); hd.inputs['From Min'].default_value = 0.0; hd.inputs['From Max'].default_value = 2.0; L(sx.outputs['X'], hd.inputs['Value'])
    cic = N.new('ShaderNodeMath'); cic.operation = 'MULTIPLY'; L(mx.outputs[0], cic.inputs[0]); L(hd.outputs['Result'], cic.inputs[1])
    # cor: cinza-escuro amarronzado, com manchas largas mais claras; barriga um pouco mais clara
    nb = N.new('ShaderNodeTexNoise'); nb.inputs['Scale'].default_value = 1.2; nb.inputs['Detail'].default_value = 4; L(tc.outputs['Object'], nb.inputs['Vector'])
    base = N.new('ShaderNodeMix'); base.data_type = 'RGBA'; L(nb.outputs['Fac'], base.inputs[0])
    base.inputs[6].default_value = (0.040, 0.037, 0.036, 1); base.inputs[7].default_value = (0.095, 0.083, 0.074, 1)
    bz = N.new('ShaderNodeMapRange'); bz.inputs['From Min'].default_value = -0.9; bz.inputs['From Max'].default_value = -1.6; L(sx.outputs['Z'], bz.inputs['Value'])
    bel = N.new('ShaderNodeMix'); bel.data_type = 'RGBA'; L(bz.outputs['Result'], bel.inputs[0]); L(base.outputs[2], bel.inputs[6])
    bel.inputs[7].default_value = (0.13, 0.12, 0.115, 1)
    sc_ = N.new('ShaderNodeMix'); sc_.data_type = 'RGBA'; L(cic.outputs[0], sc_.inputs[0]); L(bel.outputs[2], sc_.inputs[6])
    sc_.inputs[7].default_value = (0.20, 0.19, 0.185, 1)
    L(sc_.outputs[2], b.inputs['Base Color']); L(bp.outputs['Normal'], b.inputs['Normal'])
    rr = N.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.38; rr.inputs['To Max'].default_value = 0.62; L(nz.outputs['Fac'], rr.inputs['Value'])
    L(rr.outputs['Result'], b.inputs['Roughness'])
    b.inputs['Coat Weight'].default_value = 0.45; b.inputs['Coat Roughness'].default_value = 0.10; b.inputs['Specular IOR Level'].default_value = 0.45
    return m

def _alveolos():
    out = []
    for k in range(24):
        x = HINGE_X + 0.55 + k * (JAW_TIP - HINGE_X - 0.75) / 23; t = (x - HINGE_X) / (JAW_TIP - HINGE_X)
        y = 0.5 * _lerp(0.22, 0.10, t ** 0.8); z = _prof(2, x) + 0.10 * _gauss(y, 0.0, 0.28)
        zc = (_prof(1, x) + _prof(2, x)) / 2
        for side in (-1, 1):
            out.append(((x - TAIL_X) / (SNOUT_X - TAIL_X), (math.atan2(z - zc, side * y) / (2 * math.pi)) % 1.0, _lerp(0.055, 0.04, t)))
    return out

def _mat_pele_tile():
    """Mesma pele do corpo (recorte do meio, sem cicatrizes) em projeção de caixa: mandíbula, nadadeiras, pálpebras."""
    m = bpy.data.materials.get('cachalote_pele_tile')
    if m: return m
    _mat_pele_uv()
    m = bpy.data.materials.new('cachalote_pele_tile'); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 2.2, 1 / 2.2, 1 / 2.2); L(tc.outputs['Object'], mp.inputs['Vector'])
    col = _img(N, 'cachalote_cor_tile.png'); alt = _img(N, 'cachalote_alt_tile.png', True); rug = _img(N, 'cachalote_rug_tile.png', True)
    for t in (col, alt, rug):
        t.projection = 'BOX'; t.projection_blend = 0.35; t.extension = 'MIRROR'; t.interpolation = 'Cubic'; L(mp.outputs['Vector'], t.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 140; nz.inputs['Detail'].default_value = 8; L(tc.outputs['Object'], nz.inputs['Vector'])
    h = N.new('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; L(nz.outputs['Fac'], h.inputs[0]); h.inputs[1].default_value = 0.06; L(alt.outputs['Color'], h.inputs[2])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.7; bp.inputs['Distance'].default_value = 0.010; L(h.outputs[0], bp.inputs['Height'])
    L(col.outputs['Color'], b.inputs['Base Color']); L(rug.outputs['Color'], b.inputs['Roughness']); L(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value = 0.5; b.inputs['Coat Roughness'].default_value = 0.08; b.inputs['Specular IOR Level'].default_value = 0.45
    L(bp.outputs['Normal'], b.inputs['Coat Normal'])
    return m

def _mat_pele_uv():
    """Pele do corpo pintada (cachalote_tex.py): cor, altura (bump) e rugosidade em UV; + poros procedurais."""
    m = bpy.data.materials.get('cachalote_pele_uv')
    if m: return m
    need = [os.path.join(_TEXDIR, 'cachalote_%s.png' % k) for k in ('cor', 'alt', 'rug', 'alv', 'cor_tile', 'alt_tile', 'rug_tile')]
    if not all(os.path.exists(f) for f in need):
        exec(open(os.path.join(os.path.dirname(_TEXDIR), 'cachalote_tex.py')).read(), globals())
        salva_blender(pinta_texturas(_TEXDIR, alveolos=_alveolos()), _TEXDIR)
    m = bpy.data.materials.new('cachalote_pele_uv'); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    col = _img(N, 'cachalote_cor.png'); alt = _img(N, 'cachalote_alt.png', True); rug = _img(N, 'cachalote_rug.png', True)
    for t in (col, alt, rug): t.interpolation = 'Cubic'; t.extension = 'EXTEND'; L(uv.outputs['UV'], t.inputs['Vector'])
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 140; nz.inputs['Detail'].default_value = 8; L(tc.outputs['Object'], nz.inputs['Vector'])
    h = N.new('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; L(nz.outputs['Fac'], h.inputs[0]); h.inputs[1].default_value = 0.06; L(alt.outputs['Color'], h.inputs[2])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.8; bp.inputs['Distance'].default_value = 0.012; L(h.outputs[0], bp.inputs['Height'])
    L(col.outputs['Color'], b.inputs['Base Color']); L(rug.outputs['Color'], b.inputs['Roughness']); L(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value = 0.5; b.inputs['Coat Roughness'].default_value = 0.08; b.inputs['Specular IOR Level'].default_value = 0.45
    L(bp.outputs['Normal'], b.inputs['Coat Normal'])
    return m

def _uv_corpo(ob):
    """UV cilíndrico do corpo: u = posição ao longo (rabo 0 → focinho 1), v = ângulo na seção (0,75 = barriga)."""
    me = ob.data; uvl = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        us, vs = [], []
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            zc = (_prof(1, min(max(co.x, TAIL_X), SNOUT_X)) + _prof(2, min(max(co.x, TAIL_X), SNOUT_X))) / 2
            us.append((co.x - TAIL_X) / (SNOUT_X - TAIL_X)); vs.append((math.atan2(co.z - zc, co.y) / (2 * math.pi)) % 1.0)
        if max(vs) - min(vs) > 0.5: vs = [v + 1.0 if v < 0.5 else v for v in vs]
        for li, uu, vv in zip(p.loop_indices, us, vs): uvl.data[li].uv = (min(max(uu, 0.0), 1.0), vv)

def _mat_mucosa(name, tint):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (5.0, 5.0, 5.0) if name == 'cachalote_gengiva' else (1.4, 1.4, 1.4); L(tc.outputs['Object'], mp.inputs['Vector'])
    col = _img(N, 'mucosa_cor.png'); nrm = _img(N, 'mucosa_normal.png', True); rgh = _img(N, 'mucosa_rugosidade.png', True)
    if col:
        for t in (col, nrm, rgh):
            if t: t.projection = 'BOX'; t.projection_blend = 0.3; L(mp.outputs['Vector'], t.inputs['Vector'])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
        L(col.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = tint; L(mx.outputs[2], b.inputs['Base Color'])
        if nrm: nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.6; L(nrm.outputs['Color'], nm.inputs['Color']); L(nm.outputs['Normal'], b.inputs['Normal'])
        if rgh: L(rgh.outputs['Color'], b.inputs['Roughness'])
    else:
        b.inputs['Base Color'].default_value = tint
    if name == 'cachalote_boca':
        av = _img(N, 'cachalote_alv.png', True)
        if av:
            uvn = N.new('ShaderNodeUVMap'); uvn.uv_map = 'UVMap'; L(uvn.outputs['UV'], av.inputs['Vector']); av.interpolation = 'Cubic'
            dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; L(av.outputs['Color'], dk.inputs[0])
            if b.inputs['Base Color'].links: L(b.inputs['Base Color'].links[0].from_socket, dk.inputs[6])
            else: dk.inputs[6].default_value = tint
            dk.inputs[7].default_value = (0.28, 0.16, 0.15, 1); L(dk.outputs[2], b.inputs['Base Color'])
            bpa = N.new('ShaderNodeBump'); bpa.invert = True; bpa.inputs['Strength'].default_value = 0.9; bpa.inputs['Distance'].default_value = 0.02; L(av.outputs['Color'], bpa.inputs['Height'])
            if b.inputs['Normal'].links: L(b.inputs['Normal'].links[0].from_socket, bpa.inputs['Normal'])
            L(bpa.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value = 0.5; b.inputs['Coat Roughness'].default_value = 0.08
    b.inputs['Subsurface Weight'].default_value = 0.2; b.inputs['Subsurface Radius'].default_value = (0.3, 0.12, 0.1)
    return m

def _mat(name, col, rough=0.4, coat=0.0, sss=0.0, sss_col=None):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = sss_col or (0.3, 0.1, 0.08)
    return m

def _dente_mesh(name, r1, ht, nseg=20):
    """Dente de cachalote por revolução: base larga, corpo bojudo, cone rombudo com ponta arredondada (gasta). Origem no centro."""
    prof = [(1.00, 0.0), (1.08, 0.18), (1.04, 0.38), (0.90, 0.58), (0.68, 0.76), (0.46, 0.88), (0.28, 0.955), (0.12, 0.99)]
    bm = bmesh.new(); rings = []
    for rr, zz in prof:
        rings.append([bm.verts.new((rr * r1 * math.cos(2 * math.pi * i / nseg), rr * r1 * math.sin(2 * math.pi * i / nseg), (zz - 0.5) * ht)) for i in range(nseg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(nseg): j = (i + 1) % nseg; bm.faces.new((a[i], a[j], b[j], b[i]))
    tip = bm.verts.new((0, 0, 0.5 * ht + 0.004))
    for i in range(nseg): bm.faces.new((rings[-1][i], rings[-1][(i + 1) % nseg], tip))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob

def _mat_dente(name, col):
    """Marfim: base mais escura/amarelada na gengiva, ponta gasta mais clara e lisa, estrias finas."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sx.inputs['Vector'])
    gr = N.new('ShaderNodeMix'); gr.data_type = 'RGBA'; L(sx.outputs['Z'], gr.inputs[0])
    gr.inputs[6].default_value = (col[0] * 0.75, col[1] * 0.68, col[2] * 0.55, 1); gr.inputs[7].default_value = (min(1, col[0] * 1.15), min(1, col[1] * 1.15), min(1, col[2] * 1.2), 1)
    wv = N.new('ShaderNodeTexWave'); wv.bands_direction = 'Z'; wv.inputs['Scale'].default_value = 18; wv.inputs['Distortion'].default_value = 3; L(tc.outputs['Generated'], wv.inputs['Vector'])
    st = N.new('ShaderNodeMix'); st.data_type = 'RGBA'; st.blend_type = 'MULTIPLY'; L(gr.outputs[2], st.inputs[6]); st.inputs[0].default_value = 0.12; L(wv.outputs['Color'], st.inputs[7])
    L(st.outputs[2], b.inputs['Base Color'])
    rg = N.new('ShaderNodeMapRange'); rg.inputs['To Min'].default_value = 0.45; rg.inputs['To Max'].default_value = 0.18; L(sx.outputs['Z'], rg.inputs['Value']); L(rg.outputs['Result'], b.inputs['Roughness'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15; L(wv.outputs['Fac'], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Subsurface Weight'].default_value = 0.15; b.inputs['Subsurface Radius'].default_value = (0.4, 0.35, 0.25); b.inputs['Coat Weight'].default_value = 0.4
    return m

def _flat(name, outline, thick, mat, parent):
    """Peça achatada (caudal, peitoral) a partir de um contorno no plano XY: espessura + subdivisão = bordas arredondadas."""
    bm = bmesh.new(); vs = [bm.verts.new((x, y, 0)) for x, y in outline]; bm.faces.new(vs)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    so = ob.modifiers.new('esp', 'SOLIDIFY'); so.thickness = thick; so.offset = 0.0
    sb = ob.modifiers.new('sub', 'SUBSURF'); sb.levels = sb.render_levels = 3
    ob.data.materials.append(mat); ob.parent = parent
    for p in me.polygons: p.use_smooth = True
    return ob

# ---------------------------------------------------------------- montagem
def build_whale(Mw=Matrix(), jaw_deg=30.0, name='cachalote'):
    """Cachalote completo. Mw: matriz do mundo. jaw_deg: abertura da mandíbula (0 = fechada no sulco).
    Retorna dict(root, corpo, mandibula, dentes, extras)."""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.matrix_world = Mw
    pele = _mat_pele()
    # ---- corpo + cabeça (um só loft, seções densas na cabeça)
    xs = []; x = TAIL_X
    while x < SNOUT_X - 1e-6:
        xs.append(x); x += 0.07 if x > SNOUT_X - 0.6 else (0.12 if x > -1.5 else 0.18)
    xs.append(SNOUT_X)
    body = _loft(name + '_corpo', xs, _sec); body.parent = root
    # a frente da cabeça projeta um pouco para a frente em cima (testa do espermacete) e recua embaixo
    for v in body.data.vertices:
        if v.co.x > 3.8:
            top = _prof(1, v.co.x); bot = _prof(2, v.co.x); zn = (v.co.z - (top + bot) / 2) / max(0.1, (top - bot) / 2)
            v.co.x += 0.16 * zn * _sstep(3.8, SNOUT_X, v.co.x)
    # sulco da mandíbula: faixa estreita embaixo da cabeça afunda um pouco (a mandíbula encaixa nele)
    for v in body.data.vertices:
        if HINGE_X - 0.3 < v.co.x < JAW_TIP + 0.25 and v.co.z < _prof(2, v.co.x) + 0.25:
            v.co.z += 0.10 * _gauss(v.co.y, 0.0, 0.28) * _sstep(HINGE_X - 0.3, HINGE_X + 0.4, v.co.x) * (1 - _sstep(JAW_TIP, JAW_TIP + 0.25, v.co.x))
    body.data.update(); _uv_corpo(body)
    # rugas grossas de verdade (geometria) atrás da cabeça: textura de ondas num Displace, peso pela posição
    vg = body.vertex_groups.new(name='rugas')
    for v in body.data.vertices: vg.add([v.index], (1.0 - 0.7 * _sstep(-8.5, -10.5, v.co.x)) * (0.0 if (HINGE_X - 0.2 < v.co.x < JAW_TIP + 0.2 and abs(v.co.y) < 0.45 and v.co.z < _prof(2, v.co.x) + 0.3) else 1.0), 'REPLACE')   # céu da boca liso   # o peso fino já está na pintura
    sb = body.modifiers.new('sub', 'SUBSURF'); sb.levels = 1; sb.render_levels = 2
    pele_uv = _mat_pele_uv()                                      # pintura das rugas/cicatrizes (gera tex/ na 1ª vez)
    tx = bpy.data.textures.new(name + '_rugas', 'IMAGE'); tx.image = bpy.data.images.load(os.path.join(_TEXDIR, 'cachalote_alt.png'), check_existing=True)
    tx.image.colorspace_settings.name = 'Non-Color'; tx.extension = 'EXTEND'
    sb.render_levels = 3                                          # malha densa o bastante para as rugas pintadas virarem relevo de verdade
    dp = body.modifiers.new('rugas', 'DISPLACE'); dp.texture = tx; dp.texture_coords = 'UV'; dp.uv_layer = 'UVMap'; dp.strength = 0.045; dp.mid_level = 0.6; dp.vertex_group = 'rugas'
    body.data.materials.append(pele_uv)
    boca = _mat_mucosa('cachalote_boca', (0.92, 0.84, 0.80, 1)); body.data.materials.append(boca)   # boca por dentro: clara
    for p in body.data.polygons:                          # céu da boca: só a faixa do sulco, entre a dobradiça e a ponta
        c = p.center
        if HINGE_X - 0.1 < c.x < JAW_TIP + 0.05 and abs(c.y) < 0.34 and c.z < _prof(2, c.x) + 0.2: p.material_index = 1
    # ---- mandíbula: vara estreita em V, seções que afinam até a ponta arredondada
    def sec_jaw(x):
        t = (x - HINGE_X) / (JAW_TIP - HINGE_X); w = _lerp(0.22, 0.10, t ** 0.8); h = _lerp(0.19, 0.10, t)
        u = _sstep(JAW_TIP - 0.22, JAW_TIP, x); d = 0.10 * (1 - math.sqrt(max(0.0, 1 - u * u)))
        return w - d, h - d, 0.0, 2.3
    jx = [HINGE_X + (JAW_TIP - HINGE_X) * i / 60 for i in range(61)]
    jaw = _loft(name + '_mandibula', [x - HINGE_X for x in jx], lambda x: sec_jaw(x + HINGE_X)); jaw.parent = root
    sj = jaw.modifiers.new('sub', 'SUBSURF'); sj.levels = 1; sj.render_levels = 2
    labio = _mat_mucosa('cachalote_gengiva', (0.80, 0.70, 0.66, 1))                # gengiva clara rosada e úmida (cachalote tem a boca branca)
    pt = _mat_pele_tile(); jaw.data.materials.append(pt); jaw.data.materials.append(labio)
    for p in jaw.data.polygons:
        _hh = sec_jaw(p.center.x + HINGE_X)[1]
        if p.center.z > 0.80 * _hh: p.material_index = 1
    # ---- dentes: só embaixo, 24 de cada lado, cônicos, rombudos, curvados para trás
    dentes_m = [_mat_dente('cachalote_dente_%d' % i, c) for i, c in enumerate(((0.74, 0.65, 0.47, 1), (0.68, 0.58, 0.40, 1), (0.80, 0.72, 0.55, 1)))]   # marfim amarelado, 3 tons
    teeth = []; gengivas = []
    for side in (-1, 1):
        for k in range(24):
            x = HINGE_X + 0.55 + k * (JAW_TIP - HINGE_X - 0.75) / 23; t = (x - HINGE_X) / (JAW_TIP - HINGE_X)
            hw, hh = sec_jaw(x)[:2]; ht = _lerp(0.16, 0.08, t) * (0.85 + 0.3 * ((k * 37 + (side > 0) * 11) % 7) / 7)
            r1 = _lerp(0.052, 0.036, t); th = _dente_mesh('%s_dente_%s%02d' % (name, 'E' if side < 0 else 'D', k), r1, ht)
            bd = th.modifiers.new('curva', 'SIMPLE_DEFORM'); bd.deform_method = 'BEND'; bd.deform_axis = 'Y'; bd.angle = math.radians(-22)   # curvado para trás
            sbt = th.modifiers.new('sub', 'SUBSURF'); sbt.levels = sbt.render_levels = 2
            th.data.materials.append(dentes_m[(k * 7 + (side > 0) * 3) % 3])
            for p in th.data.polygons: p.use_smooth = True
            th.parent = jaw; th.matrix_parent_inverse = Matrix()
            th.location = (x - HINGE_X, side * hw * 0.50, hh * 0.78 + ht * 0.42)
            th.rotation_euler = (side * math.radians(-6), math.radians(-16), 0)
            teeth.append(th)
            bpy.ops.mesh.primitive_torus_add(major_radius=r1 * 1.0, minor_radius=0.011, major_segments=20, minor_segments=8); cg = bpy.context.object
            cg.name = th.name.replace('dente', 'gengiva'); cg.data.materials.append(labio); cg.parent = jaw; cg.matrix_parent_inverse = Matrix()
            cg.location = (x - HINGE_X, side * hw * 0.50, hh * 0.80); cg.rotation_euler = th.rotation_euler; cg.scale = (1.0, 1.0, 0.45)
            for p in cg.data.polygons: p.use_smooth = True
            gengivas.append(cg)
    # mandíbula fechada = encostada no sulco (segue a rampa de baixo da cabeça); jaw_deg abre a partir daí
    z_h = _prof(2, HINGE_X) + 0.10 - sec_jaw(HINGE_X)[1] - 0.015; z_t = _prof(2, JAW_TIP) + 0.10 - sec_jaw(JAW_TIP)[1] - 0.015   # topo da mandíbula 1,5 cm abaixo do sulco
    rest = math.degrees(math.atan2(z_t - z_h, JAW_TIP - HINGE_X))
    jaw.location = (HINGE_X, 0.0, z_h); jaw.rotation_euler = (0, math.radians(-rest + jaw_deg), 0)
    extras = []
    # ---- olho: pequeno, logo atrás do canto da boca, meio afundado numa pálpebra
    olho = _mat('cachalote_olho', (0.015, 0.014, 0.016, 1), 0.06, 1.0)
    for side in (-1, 1):
        w, h, zc, n = _sec(0.05); ez = _prof(2, 0.05) + 0.55
        ey = side * (w * (1 - abs((ez - zc) / h) ** n) ** (1 / n) - 0.035)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.065, segments=24, ring_count=12); e = bpy.context.object; e.name = '%s_olho_%d' % (name, side)
        e.data.materials.append(olho); e.parent = root; e.location = (0.05, ey, ez); e.scale = (1.3, 0.8, 0.8); extras.append(e)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.085, minor_radius=0.03, major_segments=24, minor_segments=8); pl = bpy.context.object
        pl.name = '%s_palpebra_%d' % (name, side); pl.data.materials.append(_mat_pele_tile()); pl.parent = root
        pl.location = (0.05, ey + side * 0.005, ez); pl.rotation_euler = (math.radians(90), 0, 0); pl.scale = (1.3, 0.8, 0.8); extras.append(pl)
    # ---- respiradouro em S, na frente e à ESQUERDA do topo da cabeça
    cv = bpy.data.curves.new(name + '_resp', 'CURVE'); cv.dimensions = '3D'; cv.bevel_depth = 0.035; cv.bevel_resolution = 3
    sp = cv.splines.new('BEZIER'); sp.bezier_points.add(2)
    zt = _prof(1, 4.75) - 0.42 * (1 - math.sqrt(max(0, 1 - _sstep(SNOUT_X - 0.42, SNOUT_X, 4.75) ** 2))) - 0.025
    for bp_, (px, py) in zip(sp.bezier_points, ((4.55, 0.42), (4.72, 0.50), (4.88, 0.44))):
        bp_.co = (px, py, zt); bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
    rs = bpy.data.objects.new(name + '_respiradouro', cv); bpy.context.scene.collection.objects.link(rs); rs.parent = root
    rs.data.materials.append(_mat('cachalote_resp', (0.01, 0.01, 0.012, 1), 0.3, 0.6)); extras.append(rs)
    # ---- nadadeiras peitorais: pequenas, arredondadas, atrás do olho, para trás e para baixo
    for side in (-1, 1):
        ol = [(0.0, 0.0), (-0.30, 0.36), (-0.90, 0.50), (-1.55, 0.38), (-1.85, 0.12), (-1.60, -0.14), (-0.85, -0.22), (-0.18, -0.16)]
        fp = _flat('%s_peitoral_%d' % (name, side), ol, 0.10, _mat_pele_tile(), root)
        w, h, zc, n = _sec(-0.45); fz = _prof(2, -0.45) + 0.45
        fp.location = (-0.35, side * (w - 0.06), fz); fp.rotation_euler = (side * math.radians(-32), math.radians(-10), side * math.radians(30)); extras.append(fp)
    # ---- caudal: larga e triangular, bordas varridas, entalhe no meio
    span = 2.25
    ol = [(0.0, 0.0), (-0.55, 0.45), (-1.25, 1.35), (-1.75, span), (-1.95, span - 0.10), (-1.80, 1.55), (-1.55, 0.70), (-1.62, 0.12), (-1.48, 0.0)]
    ol = ol + [(x, -y) for x, y in reversed(ol[1:-1])]
    fl = _flat(name + '_caudal', ol, 0.14, _mat_pele_tile(), root); fl.location = (TAIL_X + 0.30, 0.0, 0.04); extras.append(fl)
    return dict(root=root, corpo=body, mandibula=jaw, dentes=teeth, extras=extras + gengivas)
