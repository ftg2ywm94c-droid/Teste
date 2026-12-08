# Cena do chiclete engolido no Blender/Cycles (1 unidade = 1 cm).
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; COL = sc.collection
random.seed(7)
def L3(c): return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def sstep(a, b, t): u = clamp((t - a) / (b - a)); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u
def hsh(n, s=0.0): return (math.sin(n * 12.9898 + s * 78.233) * 43758.5453) % 1.0
def vnoise(x, s=0.0):  # ruído 1D suave
    i = math.floor(x); f = x - i; u = f * f * (3 - 2 * f); return lerp(hsh(i, s), hsh(i + 1, s), u) * 2 - 1

# ================= materiais =================
def node_mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); return m, nt, out
def P(nt, **kw):
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    for k, v in kw.items(): b.inputs[k].default_value = v
    return b
def N(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k in n.inputs: n.inputs[k].default_value = v
        else: setattr(n, k, v)
    return n
def noise(nt, scale, detail=6, rough=0.6, vec=None):
    n = N(nt, 'ShaderNodeTexNoise', Scale=scale, Detail=detail, Roughness=rough)
    if vec is not None: nt.links.new(vec, n.inputs['Vector'])
    return n
def ramp(nt, inp, stops):
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) > 1: e.remove(e[-1])
    e[0].position, e[0].color = stops[0][0], (*L3(stops[0][1]), 1)
    for p, c in stops[1:]: x = e.new(p); x.color = (*L3(c), 1)
    nt.links.new(inp, r.inputs[0]); return r
def bump(nt, h, strength, dist, nrm=None):
    b = N(nt, 'ShaderNodeBump', Strength=strength, Distance=dist); nt.links.new(h, b.inputs['Height'])
    if nrm is not None: nt.links.new(nrm, b.inputs['Normal'])
    return b
def pos(nt): return nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
def math_(nt, op, a, b=None):
    m = N(nt, 'ShaderNodeMath', operation=op)
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]


# ================= valores globais animados =================
# Raio-X vertical: faixa centrada em z=XRC (meia-largura XRW, intensidade XRA). XALL=1 deixa o tronco todo em raio-X.
# HIDE=1 esconde o corpo (câmera dentro do corpo). ZMAXR: o raio-X nunca sobe acima do queixo.
G = {'XRC': -99.0, 'XRW': 4.0, 'XRA': 0.0, 'XALL': 0.0, 'HIDE': 0.0, 'GUMCOL': 0.0, 'ORG': 0.0, 'BFO': 1.0, 'STOA': 1.0, 'CUTA': 1.0}
GNODES = []
def gval(nt, key):
    v = nt.nodes.new('ShaderNodeValue'); v.name = 'G_' + key; v.outputs[0].default_value = G[key]; GNODES.append((v, key)); return v.outputs[0]
def set_g(**kw):
    G.update(kw)
    for v, k in GNODES: v.outputs[0].default_value = G[k]
ZCHIN = 157.5
def xr_mask(nt):
    sp = N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(pos(nt), sp.inputs[0])
    d = math_(nt, 'ABSOLUTE', math_(nt, 'SUBTRACT', sp.outputs['Z'], gval(nt, 'XRC')))
    mr = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); nt.links.new(d, mr.inputs['Value'])
    hw = gval(nt, 'XRW'); nt.links.new(hw, mr.inputs['From Max']); nt.links.new(math_(nt, 'MULTIPLY', hw, 0.85), mr.inputs['From Min'])
    mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
    k = math_(nt, 'MAXIMUM', math_(nt, 'MULTIPLY', mr.outputs['Result'], gval(nt, 'XRA')), gval(nt, 'XALL'))
    # o lado de dentro (costas vistas por dentro) fica no raio-X sempre que o raio-X estiver ligado, em qualquer altura
    kb = math_(nt, 'MAXIMUM', gval(nt, 'XRA'), gval(nt, 'XALL')); bf = nt.nodes.new('ShaderNodeNewGeometry').outputs['Backfacing']
    k = math_(nt, 'ADD', math_(nt, 'MULTIPLY', k, math_(nt, 'SUBTRACT', 1.0, bf)), math_(nt, 'MULTIPLY', kb, bf))
    ch = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); nt.links.new(sp.outputs['Z'], ch.inputs['Value'])
    ch.inputs['From Min'].default_value = ZCHIN - 0.6; ch.inputs['From Max'].default_value = ZCHIN + 0.6; ch.inputs['To Min'].default_value = 1.0; ch.inputs['To Max'].default_value = 0.0
    k = math_(nt, 'MULTIPLY', k, ch.outputs['Result'])
    # braços e mãos nunca entram no raio-X (a faixa da barriga não pode pintar o braço que passa na frente)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'noxr'
    return math_(nt, 'MULTIPLY', k, math_(nt, 'SUBTRACT', 1.0, at.outputs['Fac']))
def finish(nt, out, shader, xr=None):
    """xr=None: sem raio-X. 'skin': pele/roupa viram azul-escuro translúcido no raio-X e somem com HIDE."""
    s = shader
    if xr == 'skin':
        k = xr_mask(nt)
        # frente do corpo: vidro azulado (deixa ver os órgãos); lado de dentro das costas: fundo azul-marinho opaco
        em = N(nt, 'ShaderNodeEmission', Color=(*L3((0.2, 0.36, 0.62)), 1), Strength=1.0); tr = N(nt, 'ShaderNodeBsdfTransparent', Color=(*L3((0.9, 0.95, 1.0)), 1))
        gf = N(nt, 'ShaderNodeMixShader'); gf.inputs[0].default_value = 0.9; nt.links.new(em.outputs[0], gf.inputs[1]); nt.links.new(tr.outputs[0], gf.inputs[2])
        eb = N(nt, "ShaderNodeEmission", Color=(*L3((0.21, 0.35, 0.58)), 1), Strength=1.0)
        gm = nt.nodes.new('ShaderNodeNewGeometry'); g = N(nt, 'ShaderNodeMixShader'); nt.links.new(math_(nt, 'MULTIPLY', gm.outputs['Backfacing'], gval(nt, 'BFO')), g.inputs[0])
        nt.links.new(gf.outputs[0], g.inputs[1]); nt.links.new(eb.outputs[0], g.inputs[2])
        mx = N(nt, 'ShaderNodeMixShader'); nt.links.new(k, mx.inputs[0]); nt.links.new(s, mx.inputs[1]); nt.links.new(g.outputs[0], mx.inputs[2]); s = mx.outputs[0]
        tr2 = N(nt, 'ShaderNodeBsdfTransparent'); mx2 = N(nt, 'ShaderNodeMixShader'); nt.links.new(gval(nt, 'HIDE'), mx2.inputs[0])
        nt.links.new(s, mx2.inputs[1]); nt.links.new(tr2.outputs[0], mx2.inputs[2]); s = mx2.outputs[0]
    nt.links.new(s, out.inputs[0])

def mat_skin(name, base=(0.78, 0.55, 0.43), xr='skin'):
    m, nt, out = node_mat(name); co = pos(nt)
    cv = noise(nt, 0.35, 4, 0.5, co); cv2 = noise(nt, 2.2, 5, 0.55, co)
    b0 = N(nt, 'ShaderNodeMixRGB', blend_type='MULTIPLY'); b0.inputs['Fac'].default_value = 0.12
    b0.inputs['Color1'].default_value = (*L3(base), 1); nt.links.new(cv.outputs['Color'], b0.inputs['Color2'])
    por = N(nt, 'ShaderNodeTexVoronoi', Scale=18.0, Randomness=1.0); nt.links.new(co, por.inputs['Vector'])
    pm = N(nt, 'ShaderNodeMapRange'); pm.inputs['From Max'].default_value = 0.12; nt.links.new(por.outputs['Distance'], pm.inputs['Value'])
    dark = N(nt, 'ShaderNodeMixRGB'); dark.inputs['Color1'].default_value = (*L3(tuple(c * 0.85 for c in base)), 1); nt.links.new(pm.outputs['Result'], dark.inputs['Fac']); nt.links.new(b0.outputs[0], dark.inputs['Color2'])
    tone = N(nt, 'ShaderNodeMixRGB', blend_type='OVERLAY'); tone.inputs['Fac'].default_value = 0.06; nt.links.new(dark.outputs[0], tone.inputs['Color1']); nt.links.new(cv2.outputs['Color'], tone.inputs['Color2'])
    fine = noise(nt, 45, 6, 0.6, co); mid = noise(nt, 8, 4, 0.55, co)
    h = math_(nt, 'MULTIPLY_ADD', mid.outputs['Fac'], 0.5); nt.links.new(fine.outputs['Fac'], h.node.inputs[2])
    h2 = math_(nt, 'MULTIPLY_ADD', pm.outputs['Result'], 0.4); nt.links.new(h, h2.node.inputs[2])
    bp = bump(nt, h2, 0.12, 0.01)
    rg = N(nt, 'ShaderNodeMapRange'); rg.inputs['To Min'].default_value = 0.42; rg.inputs['To Max'].default_value = 0.6; nt.links.new(mid.outputs['Fac'], rg.inputs['Value'])
    b = P(nt, **{'Subsurface Weight': 1.0, 'Subsurface Radius': (1.0, 0.35, 0.18), 'Subsurface Scale': 0.35, 'Specular IOR Level': 0.38})
    nt.links.new(tone.outputs[0], b.inputs['Base Color']); nt.links.new(rg.outputs['Result'], b.inputs['Roughness']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    finish(nt, out, b.outputs[0], xr); return m
def mat_cloth(name, col, xr='skin'):
    m, nt, out = node_mat(name); co = pos(nt)
    w = N(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='X', Scale=60.0, Distortion=0.0); nt.links.new(co, w.inputs['Vector'])
    w2 = N(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='Z', Scale=60.0, Distortion=0.0); nt.links.new(co, w2.inputs['Vector'])
    h = math_(nt, 'MULTIPLY', w.outputs['Fac'], w2.outputs['Fac']); n = noise(nt, 3, 4, 0.5, co)
    c = N(nt, 'ShaderNodeMixRGB', blend_type='MULTIPLY'); c.inputs['Fac'].default_value = 0.1; c.inputs['Color1'].default_value = (*L3(col), 1); nt.links.new(n.outputs['Color'], c.inputs['Color2'])
    b = P(nt, **{'Roughness': 0.85, 'Sheen Weight': 0.6, 'Sheen Roughness': 0.4})
    nt.links.new(c.outputs[0], b.inputs['Base Color']); nt.links.new(bump(nt, h, 0.15, 0.02).outputs['Normal'], b.inputs['Normal'])
    finish(nt, out, b.outputs[0], xr); return m
def mat_mucosa(name, stops, folds=0.0, villi=False, glow=0.0, alpha=1.0, sss=0.5, fade=None):
    """Parede do tubo digestivo: rosa úmido com dobras (pregas), vilosidades aveludadas e verniz molhado.
    glow: brilho próprio (para ler no raio-X); alpha<1: translúcido (deixa ver a bolinha por dentro no raio-X)."""
    m, nt, out = node_mat(name); co = pos(nt)
    n = noise(nt, 0.6, 6, 0.6, co); src = n.outputs['Fac']; hgt = math_(nt, 'MULTIPLY', src, 0.3)
    if folds > 0:   # pregas: dobras grossas e sinuosas
        warp = noise(nt, 0.25, 3, 0.5, co); mp = N(nt, 'ShaderNodeVectorMath', operation='ADD'); nt.links.new(co, mp.inputs[0]); nt.links.new(warp.outputs['Color'], mp.inputs[1])
        mp2 = N(nt, 'ShaderNodeVectorMath', operation='SCALE'); nt.links.new(mp.outputs[0], mp2.inputs[0]); mp2.inputs['Scale'].default_value = 1.0
        vo = N(nt, 'ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', Scale=folds); nt.links.new(mp2.outputs[0], vo.inputs['Vector'])
        e = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); e.inputs['From Max'].default_value = 0.12; e.inputs['To Min'].default_value = 1.0; e.inputs['To Max'].default_value = 0.0
        nt.links.new(vo.outputs['Distance'], e.inputs['Value'])
        hgt = math_(nt, 'ADD', hgt, e.outputs['Result']); src = math_(nt, 'ADD', math_(nt, 'MULTIPLY', src, 0.6), math_(nt, 'MULTIPLY', e.outputs['Result'], 0.4))
    if villi:       # vilosidades: textura aveludada fina
        vv = N(nt, 'ShaderNodeTexVoronoi', Scale=22.0, Randomness=1.0); nt.links.new(co, vv.inputs['Vector'])
        vm = N(nt, 'ShaderNodeMapRange'); vm.inputs['From Max'].default_value = 0.4; vm.inputs['To Min'].default_value = 1.0; vm.inputs['To Max'].default_value = 0.0; nt.links.new(vv.outputs['Distance'], vm.inputs['Value'])
        hgt = math_(nt, 'ADD', hgt, math_(nt, 'MULTIPLY', vm.outputs['Result'], 0.35)); src = math_(nt, 'ADD', math_(nt, 'MULTIPLY', src, 0.8), math_(nt, 'MULTIPLY', vm.outputs['Result'], 0.2))
    col = ramp(nt, src, stops)
    b = P(nt, **{'Roughness': 0.35, 'Subsurface Weight': sss, 'Subsurface Radius': (1.0, 0.35, 0.22), 'Subsurface Scale': 0.15, 'Coat Weight': 0.7, 'Coat Roughness': 0.06})
    nt.links.new(col.outputs['Color'], b.inputs['Base Color'])
    wet = noise(nt, 12, 4, 0.5, co); h2 = math_(nt, 'ADD', hgt, math_(nt, 'MULTIPLY', wet.outputs['Fac'], 0.15))
    bp = bump(nt, h2, 0.45, 0.25); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    s = b.outputs[0]
    if glow > 0:
        em = N(nt, 'ShaderNodeEmission', Strength=glow); nt.links.new(col.outputs['Color'], em.inputs['Color'])
        ad = N(nt, 'ShaderNodeAddShader'); nt.links.new(s, ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); s = ad.outputs[0]
    if alpha < 1:
        tr = N(nt, 'ShaderNodeBsdfTransparent'); mx = N(nt, 'ShaderNodeMixShader'); mx.inputs[0].default_value = 1 - alpha
        nt.links.new(s, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); s = mx.outputs[0]
    # os órgãos de raio-X só aparecem quando ORG=1 (fora do raio-X ficam escondidos dentro do corpo)
    if name.endswith('_xr'):
        tr = N(nt, 'ShaderNodeBsdfTransparent'); mx = N(nt, 'ShaderNodeMixShader'); nt.links.new(gval(nt, 'ORG'), mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(s, mx.inputs[2]); s = mx.outputs[0]
    if fade:        # aparece aos poucos com o valor global G[fade] (0 = invisível, 1 = inteiro)
        tr = N(nt, 'ShaderNodeBsdfTransparent'); mx = N(nt, 'ShaderNodeMixShader'); nt.links.new(gval(nt, fade), mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(s, mx.inputs[2]); s = mx.outputs[0]
    nt.links.new(s, out.inputs[0]); return m
def mat_gum(name):
    """Chiclete: rosa brilhante com marcas de dente; GUMCOL 0->1 desbota para rosa-acinzentado fosco."""
    m, nt, out = node_mat(name); co = N(nt, 'ShaderNodeTexCoord').outputs['Object']
    n = noise(nt, 3.0, 6, 0.6, co); fine = noise(nt, 14.0, 4, 0.5, co)
    c0 = ramp(nt, n.outputs['Fac'], [(0.35, (0.98, 0.22, 0.52)), (0.7, (1.0, 0.38, 0.64))])
    c1 = ramp(nt, n.outputs['Fac'], [(0.35, (0.56, 0.44, 0.47)), (0.7, (0.64, 0.52, 0.55))])
    mx = N(nt, 'ShaderNodeMixRGB'); nt.links.new(gval(nt, 'GUMCOL'), mx.inputs['Fac']); nt.links.new(c0.outputs['Color'], mx.inputs['Color1']); nt.links.new(c1.outputs['Color'], mx.inputs['Color2'])
    rough = N(nt, 'ShaderNodeMapRange'); nt.links.new(gval(nt, 'GUMCOL'), rough.inputs['Value']); rough.inputs['To Min'].default_value = 0.22; rough.inputs['To Max'].default_value = 0.62
    b = P(nt, **{'Subsurface Weight': 0.6, 'Subsurface Radius': (1.0, 0.45, 0.5), 'Subsurface Scale': 0.2, 'Coat Weight': 0.5, 'Coat Roughness': 0.15})
    nt.links.new(mx.outputs[0], b.inputs['Base Color']); nt.links.new(rough.outputs['Result'], b.inputs['Roughness'])
    h = math_(nt, 'ADD', n.outputs['Fac'], math_(nt, 'MULTIPLY', fine.outputs['Fac'], 0.3))
    nt.links.new(bump(nt, h, 0.5, 0.1).outputs['Normal'], b.inputs['Normal'])
    emk = N(nt, 'ShaderNodeMapRange'); nt.links.new(gval(nt, 'GUMCOL'), emk.inputs['Value']); emk.inputs['To Min'].default_value = 4.0; emk.inputs['To Max'].default_value = 0.05
    em = N(nt, 'ShaderNodeEmission'); nt.links.new(emk.outputs['Result'], em.inputs['Strength']); nt.links.new(mx.outputs[0], em.inputs['Color'])
    ad = N(nt, 'ShaderNodeAddShader'); nt.links.new(b.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs[0]); return m

def wrap_xr(m):
    """Material original (com textura): mantém o shader e acrescenta o raio-X / esconder."""
    nt = m.node_tree; out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    src = out.inputs[0].links[0].from_socket; nt.links.remove(out.inputs[0].links[0])
    if hasattr(m, 'blend_method'): m.blend_method = 'HASHED'
    finish(nt, out, src, 'skin')
M = {}
M['skin'] = mat_skin('skin'); M['lips'] = mat_skin('lips', (0.7, 0.4, 0.38)); M['skin_head'] = mat_skin('skin_head', xr=None)
M['shirt'] = mat_cloth('shirt', (0.2, 0.42, 0.62)); M['pants'] = mat_cloth('pants', (0.25, 0.25, 0.3), xr=None)
M['hair'] = mat_cloth('hair', (0.08, 0.06, 0.05), xr=None)
EOS = [(0.3, (0.78, 0.42, 0.42)), (0.75, (0.9, 0.58, 0.55))]
M['eso_xr'] = mat_mucosa('eso_xr', [(0.3, (0.9, 0.55, 0.42)), (0.75, (0.98, 0.7, 0.55))], glow=1.3, alpha=0.32)
M['sto_xr'] = mat_mucosa('sto_xr', EOS, folds=1.6, glow=2.0, alpha=0.55)
M['gut_xr'] = mat_mucosa('gut_xr', [(0.3, (0.85, 0.52, 0.5)), (0.75, (0.95, 0.68, 0.62))], glow=1.8, alpha=0.65)
M['gut_in'] = mat_mucosa('gut_in', [(0.25, (0.72, 0.3, 0.32)), (0.6, (0.9, 0.5, 0.48)), (0.9, (0.97, 0.7, 0.64))], villi=True, sss=0.6, fade='CUTA')
M['gut_out'] = mat_mucosa('gut_out', [(0.3, (0.86, 0.55, 0.52)), (0.8, (0.96, 0.74, 0.68))], sss=0.6, fade='CUTA')
M['gut_cut'] = mat_mucosa('gut_cut', [(0.2, (0.8, 0.38, 0.38)), (0.5, (0.95, 0.72, 0.62)), (0.8, (0.85, 0.45, 0.42))], sss=0.4, fade='CUTA')
M['back'] = mat_mucosa('back', [(0.3, (0.9, 0.66, 0.58)), (0.8, (0.98, 0.82, 0.72))], folds=0.15, sss=0.5, fade='HIDE')
M['gum'] = mat_gum('gum')

# ================= personagem (MPFB inteiro) =================
_before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, '..', '..', 'abelha', 'assets', 'mao_s.glb'))
_new = [o for o in bpy.data.objects if o not in _before]
RIG = [o for o in _new if o.type == 'ARMATURE'][0]; BODY = bpy.data.objects['Human']
for o in _new:
    if o.name.startswith('Icosphere') or 'shoes' in o.name: bpy.data.objects.remove(o, do_unlink=True)
_new = [o for o in bpy.data.objects if o.type in ('MESH', 'ARMATURE')]
for o in _new:
    for c in o.users_collection: c.objects.unlink(o)
    COL.objects.link(o)
bpy.ops.object.select_all(action='DESELECT')
for o in _new: o.select_set(True)
bpy.context.view_layer.objects.active = RIG
RIG.scale = (100, 100, 100); bpy.context.view_layer.update(); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
for o in _new:
    if o.type != 'MESH': continue
    for p in o.data.polygons: p.use_smooth = True
    for i, mm in enumerate(list(o.data.materials)):
        nm = mm.name if mm else ''
        if o is BODY:
            o.data.materials[i] = M['lips'] if 'lips' in nm else M['skin']
        elif 'casualsuit' in o.name: o.data.materials[i] = M['shirt']   # camiseta lisa (a textura original tem um logotipo)
        # cabelo, sobrancelhas e cílios ficam com o material original do MPFB (cartões com transparência)
        # olhos (high-poly) ficam com o material original do MPFB
for o in _new:
    if o.type == 'MESH' and o is not BODY and 'high-poly' not in o.name:
        s = o.modifiers.new('sub', 'SUBSURF'); s.levels = 0; s.render_levels = 1
_sb = BODY.modifiers.new('sub', 'SUBSURF'); _sb.levels = 0; _sb.render_levels = 1
for pb in RIG.pose.bones: pb.rotation_mode = 'QUATERNION'
# o corpo MPFB traz geometria auxiliar (cabelo, saia, cubinhos das juntas) em ilhas separadas: fica só a maior ilha
_bm = bmesh.new(); _bm.from_mesh(BODY.data)
bmesh.ops.remove_doubles(_bm, verts=_bm.verts, dist=1e-4); _bm.verts.ensure_lookup_table()
_seen, _isl = set(), []
for v0 in _bm.verts:
    if v0 in _seen: continue
    st, comp = [v0], []; _seen.add(v0)
    while st:
        x = st.pop(); comp.append(x)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in _seen: _seen.add(y); st.append(y)
    _isl.append(comp)
_isl.sort(key=len); print('ILHAS', [len(c) for c in _isl[-4:]], len(_isl))
bmesh.ops.delete(_bm, geom=[v for c in _isl[:-1] for v in c], context='VERTS'); _bm.to_mesh(BODY.data); _bm.free(); BODY.data.update()

# ---- rosto: mandíbula (mastigar), garganta (engolir), sobrancelhas (susto) como shape keys feitas no próprio rosto ----
_bs = BODY.data.shape_keys.key_blocks
_ref = [v.co.copy() for v in _bs['Basis'].data]
_mix = BODY.shape_key_add(name='_mix', from_mix=True); _MIX = [v.co.copy() for v in _mix.data]; BODY.shape_key_remove(_mix)
def _sk(name, fn):
    k = BODY.shape_key_add(name=name, from_mix=False); k.value = 0.0
    for i, d in enumerate(k.data):
        dv = fn(_MIX[i])
        if dv is not None: d.co = _ref[i] + dv
    return k
HINGE = Vector((0.0, -4.0, 163.2))
def _jaw(p):
    if p.z > 161.9 or p.z < 150.5 or p.y > -3.5 or abs(p.x) > 8.0: return None
    wz = 0.45 * sstep(161.7, 161.3, p.z) + 0.55 * sstep(160.6, 159.6, p.z)   # lábio de baixo anda metade, o queixo anda inteiro
    w = wz * sstep(-3.5, -7.5, p.y) * sstep(8.0, 5.5, abs(p.x)) * sstep(150.5, 153.5, p.z)
    if w <= 0: return None
    R = Matrix.Rotation(0.09 * w, 3, 'X')               # 0,12 rad = mandíbula aberta (o valor da key escala)
    return (R @ (p - HINGE) + HINGE) - p
def _grind(p):                                            # mastigar de lado
    if p.z > 161.9 or p.z < 150.5 or p.y > -3.5 or abs(p.x) > 8.0: return None
    wz = 0.45 * sstep(161.7, 161.3, p.z) + 0.55 * sstep(160.6, 159.6, p.z)
    w = wz * sstep(-3.5, -7.5, p.y) * sstep(8.0, 5.5, abs(p.x)) * sstep(150.5, 153.5, p.z)
    return Vector((0.3 * w, 0, 0))
def _throat(p):                                           # pomo de adão sobe ao engolir
    d2 = (p.x / 2.2) ** 2 + ((p.z - 151.0) / 2.6) ** 2
    if p.y > -5.0 or d2 > 4: return None
    return Vector((0, -0.15, 1.1)) * math.exp(-d2)
def _brow(p):                                             # testa e sobrancelhas sobem (olhos arregalados)
    d2 = ((p.z - 169.0) / 2.5) ** 2 + (p.x / 6.5) ** 2
    if p.y > -9.0 or d2 > 5: return None
    return Vector((0, 0, 0.5)) * math.exp(-d2)
SK_JAW = _sk('jaw', _jaw); SK_GRIND = _sk('grind', _grind); SK_THROAT = _sk('throat', _throat); SK_BROW = _sk('brow', _brow)
BROWS = [o for o in bpy.data.objects if 'eyebrow' in o.name]
bpy.context.view_layer.update()

# ================= tubo genérico (órgãos) =================
def frames(path):
    """Moldura ao longo do caminho: T tangente, F 'frente' (para -Y, onde está a câmera), B = T x F."""
    out = []
    for i in range(len(path)):
        a = path[max(0, i - 1)]; b = path[min(len(path) - 1, i + 1)]; T = (b - a).normalized()
        F = Vector((0, -1, 0)); F = (F - T * F.dot(T))
        if F.length < 1e-4: F = Vector((0, 0, 1)) - T * T.z
        F.normalize(); out.append((T, F, T.cross(F)))
    return out
def spline(pts, n):
    """Catmull-Rom pelos pontos de controle, n amostras uniformes (aprox.) em comprimento."""
    P_ = [Vector(p) for p in pts]; P_ = [P_[0] * 2 - P_[1]] + P_ + [P_[-1] * 2 - P_[-2]]; raw = []
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
        for k in range(20):
            u = k / 20; raw.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    raw.append(P_[-2]); L = [0.0]
    for i in range(1, len(raw)): L.append(L[-1] + (raw[i] - raw[i - 1]).length)
    out = []; j = 0
    for k in range(n):
        s = L[-1] * k / (n - 1)
        while j < len(L) - 2 and L[j + 1] < s: j += 1
        u = (s - L[j]) / max(1e-9, L[j + 1] - L[j]); out.append(raw[j].lerp(raw[j + 1], u))
    return out, L[-1]
class Tube:
    """Tubo ao longo de um caminho. half=True: só a metade de trás (corte para a câmera), com parede grossa e face de corte.
    rfun(s, phi) -> raio externo (s em cm ao longo do caminho)."""
    def __init__(self, name, path, length, rfun, na, mats, half=False, wall=0.0, ridge=0.0, s_off=0.0):
        self.ridge = ridge; self.s_off = s_off; self.path, self.len, self.rfun, self.na, self.half, self.wall = path, length, rfun, na, half, wall
        self.fr = frames(path); self.n = len(path)
        V, F, MI = self.build(); me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', [True] * len(F))
        self.ob = bpy.data.objects.new(name, me); COL.objects.link(self.ob)
    def phis(self):
        if self.half: return [math.pi / 2 + math.pi * k / (self.na - 1) for k in range(self.na)]
        return [2 * math.pi * k / self.na for k in range(self.na)]
    def verts(self):
        V = []; ph = self.phis()
        for i, p in enumerate(self.path):
            T, Fv, Bv = self.fr[i]; s = self.len * i / (self.n - 1) + self.s_off
            for f in ph:
                r = self.rfun(s, f); d = Fv * math.cos(f) + Bv * math.sin(f); V.append(p + d * r)
            if self.half:
                for f in ph:
                    rg = self.ridge * max(0.0, math.sin(s * 5.2 + 0.6 * math.sin(f * 2.0))) ** 3     # pregas circulares por dentro
                    r = self.rfun(s, f) - self.wall - rg; d = Fv * math.cos(f) + Bv * math.sin(f); V.append(p + d * r)
        return V
    def build(self):
        V = self.verts(); F = []; MI = []; na = self.na; ring = na * (2 if self.half else 1)
        for i in range(self.n - 1):
            a0, a1 = i * ring, (i + 1) * ring
            if self.half:
                for k in range(na - 1):
                    F.append((a0 + k, a1 + k, a1 + k + 1, a0 + k + 1)); MI.append(1)                       # lado de fora
                    F.append((a0 + na + k, a0 + na + k + 1, a1 + na + k + 1, a1 + na + k)); MI.append(0)   # lado de dentro
                for k in (0, na - 1):                                                                       # faces de corte
                    F.append((a0 + k, a0 + na + k, a1 + na + k, a1 + k) if k == 0 else (a0 + k, a1 + k, a1 + na + k, a0 + na + k)); MI.append(2)
            else:
                for k in range(na):
                    k2 = (k + 1) % na; F.append((a0 + k, a1 + k, a1 + k2, a0 + k2)); MI.append(0)
        return V, F, MI
    def update(self):
        V = self.verts(); flat = [c for v in V for c in v]; self.ob.data.vertices.foreach_set('co', flat); self.ob.data.update()

# ================= órgãos =================
# Esôfago: atrás da boca, desce pelo pescoço e peito até a entrada do estômago (lado esquerdo do personagem = +X).
ESO_PTS = [(0, -9.0, 158.5), (0, -6.0, 155.0), (0, -4.2, 148.0), (0.3, -3.0, 138.0), (1.2, -3.0, 129.0), (2.6, -3.6, 124.0)]
ESO_PATH, ESO_LEN = spline(ESO_PTS, 90)
ESO = Tube('eso', ESO_PATH, ESO_LEN, lambda s, f: 0.95, 24, [M['eso_xr']])
# Estômago em J
STO_PTS = [(2.6, -3.6, 124.0), (6.5, -4.5, 124.5), (10.0, -5.5, 120.0), (10.0, -7.0, 113.5), (6.5, -8.0, 108.8), (0.5, -8.0, 108.0), (-3.5, -7.0, 110.5)]
STO_PATH, STO_LEN = spline(STO_PTS, 80)
def r_sto(s, f):
    u = s / STO_LEN; return 1.1 + 4.6 * sstep(0.0, 0.22, u) * (1 - 0.35 * sstep(0.5, 0.85, u)) - 2.4 * sstep(0.8, 1.0, u)
STO = Tube('sto', STO_PATH, STO_LEN, r_sto, 36, [M['sto_xr']])
# Intestino delgado: serpentina na barriga
GUT_PTS = [(-3.5, -7.0, 110.5), (-6.0, -7.5, 106.5), (-11.0, -8.5, 103.0)]
_rows = [101.0, 97.0, 93.0, 89.0, 85.5]
for j, z in enumerate(_rows):
    xs = (-11.0, 11.0) if j % 2 == 0 else (11.0, -11.0)
    GUT_PTS += [(xs[0] * 0.6 + xs[1] * 0.4, -9.0 + 0.8 * math.sin(j * 1.7), z + 0.6), (xs[1] * 0.6 + xs[0] * 0.4, -9.5 + 0.8 * math.cos(j * 1.3), z - 0.4), (xs[1], -8.5, z - 1.6)]
GUT_PATH, GUT_LEN = spline(GUT_PTS, 1300)
GUT_R = 1.35
# o trecho da viagem (cena 7) é um tubo em corte com parede grossa; o resto são tubos inteiros
GS0, GS1 = 36.0, 80.0                                       # trecho em corte (cm ao longo do intestino)
def _sub(a, b):
    n = len(GUT_PATH); i0 = int(a / GUT_LEN * (n - 1)); i1 = int(b / GUT_LEN * (n - 1)); return GUT_PATH[i0:i1 + 1], GUT_LEN * (i1 - i0) / (n - 1), i0
_pa, _la, _ = _sub(0, GS0); _pb, _lb, _ = _sub(GS1, GUT_LEN); GCUT_PATH, GCUT_LEN, GCUT_I0 = _sub(GS0, GS1)
GUT_A = Tube('gut_a', _pa, _la, lambda s, f: GUT_R, 20, [M['gut_xr']])
GUT_B = Tube('gut_b', _pb, _lb, lambda s, f: GUT_R, 20, [M['gut_xr']])
GUTS = [GUT_A, GUT_B]
PERI = {'ball': -99.0, 'waves': []}                         # peristaltismo: posição da bolinha e centros das ondas (cm no trecho)
def r_gcut(s, f):
    r = GUT_R + 0.05 * math.sin(s * 2.4 + f * 3) * 0.3
    r += 0.18 * math.exp(-((s - PERI['ball']) / 1.1) ** 2)                 # a parede estica em volta da bolinha
    for c, a in PERI["waves"]: r -= 0.4 * a * math.exp(-((s - c) / 0.9) ** 2)   # anel de contração
    return r
GCUT = Tube('gut_cut', GCUT_PATH, GCUT_LEN, r_gcut, 40, [M['gut_in'], M['gut_out'], M['gut_cut']], half=True, wall=0.32, ridge=0.12)
GCUT_FULL = Tube('gut_cutfull', GCUT_PATH, GCUT_LEN, lambda s, f: GUT_R, 20, [M['gut_xr']])   # mesmo trecho inteiro (vistas de raio-X)
def gut_at(s):
    """posição e moldura no trecho em corte, s em cm desde GS0."""
    n = len(GCUT_PATH); x = max(0.0, min(n - 1.001, s / GCUT_LEN * (n - 1))); i = int(x); u = x - i
    p = GCUT_PATH[i].lerp(GCUT_PATH[i + 1], u); T, Fv, Bv = GCUT.fr[i]; return p, T, Fv, Bv
print('ESO', round(ESO_LEN, 1), 'STO', round(STO_LEN, 1), 'GUT', round(GUT_LEN, 1))

# ================= chiclete =================
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.85); GUM = bpy.context.object; GUM.name = 'gum'
bpy.ops.object.shade_smooth()
_bmg = bmesh.new(); _bmg.from_mesh(GUM.data)
for v in _bmg.verts:   # bolinha mastigada: irregular, com marcas de dente
    n = v.co.normalized(); d = 0.12 * vnoise(n.x * 3 + n.y * 5, 2) + 0.08 * vnoise(n.z * 6 + n.x * 2, 4)
    for tc in ((0.0, 0.0, 1.0), (0.3, -0.4, 0.85), (-0.35, 0.3, 0.88)):   # marcas de dente
        dd = (n - Vector(tc)).length; d -= 0.1 * math.exp(-(dd / 0.16) ** 2)
    v.co = n * (0.85 + d) * Vector((1.12, 0.95, 0.9))
_bmg.to_mesh(GUM.data); _bmg.free(); GUM.data.materials.append(M['gum'])

# ================= quarto =================
TABLE_Z = 0.0
bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 120, 120), rotation=(math.pi / 2, 0, 0)); WALL = bpy.context.object; WALL.name = 'wall'
m, nt, out = node_mat('wall'); co = pos(nt); n = noise(nt, 0.05, 4, 0.5, co)
col = ramp(nt, n.outputs['Fac'], [(0.3, (0.82, 0.8, 0.76)), (0.7, (0.88, 0.86, 0.82))])
b = P(nt, Roughness=0.9); nt.links.new(col.outputs['Color'], b.inputs['Base Color']); nt.links.new(b.outputs[0], out.inputs[0]); WALL.data.materials.append(m)
# calendário de parede (sem números legíveis): base + folhas que viram para cima
CAL_C = Vector((32.0, 118.0, 165.0)); CAL_W, CAL_H = 34.0, 44.0
def _box(name, size, loc, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = size
    bpy.context.view_layer.update(); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(mat); return o
def mat_paper(name, red=False):
    m, nt, out = node_mat(name); tc = N(nt, 'ShaderNodeTexCoord').outputs['Generated']; sp = N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc, sp.inputs[0])
    top = math_(nt, 'GREATER_THAN', sp.outputs['Z'], 0.8)   # faixa do mês no alto
    gx = math_(nt, 'LESS_THAN', math_(nt, 'FRACT', math_(nt, 'MULTIPLY', sp.outputs['X'], 7.0)), 0.06)
    gz = math_(nt, 'LESS_THAN', math_(nt, 'FRACT', math_(nt, 'MULTIPLY', sp.outputs['Z'], 7.0)), 0.06)
    grid = math_(nt, 'MULTIPLY', math_(nt, 'MAXIMUM', gx, gz), math_(nt, 'LESS_THAN', sp.outputs['Z'], 0.8))
    c = N(nt, 'ShaderNodeMixRGB'); c.inputs['Color1'].default_value = (*L3((0.96, 0.95, 0.92)), 1); c.inputs['Color2'].default_value = (*L3((0.85, 0.3, 0.28) if red else (0.3, 0.45, 0.65)), 1)
    nt.links.new(top, c.inputs['Fac'])
    c2 = N(nt, 'ShaderNodeMixRGB'); nt.links.new(grid, c2.inputs['Fac']); nt.links.new(c.outputs[0], c2.inputs['Color1']); c2.inputs['Color2'].default_value = (*L3((0.7, 0.72, 0.75)), 1)
    b = P(nt, Roughness=0.7); nt.links.new(c2.outputs[0], b.inputs['Base Color']); nt.links.new(b.outputs[0], out.inputs[0]); return m
CAL_BACK = _box('cal_back', (CAL_W + 2, 0.4, CAL_H + 2), CAL_C + Vector((0, 0.6, 0)), mat_paper('calb'))
CAL_PAGES = []
for k in range(14):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.name = 'page%d' % k
    for v in o.data.vertices: v.co = Vector((v.co.x * CAL_W, 0, (v.co.y - 0.5) * CAL_H))   # pivô na borda de cima
    o.location = CAL_C + Vector((0, -0.02 * k, CAL_H / 2)); o.data.materials.append(mat_paper('cal%d' % k, red=(k % 3 == 0)))
    CAL_PAGES.append(o)
for k in range(8):   # objetos desfocados ao fundo (bokeh)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=10 + 8 * hsh(k, 1), location=(-120 + 34 * k, 112, 90 + 70 * hsh(k, 4))); bpy.ops.object.shade_smooth()
    o = bpy.context.object; m, nt, out = node_mat('bg%d' % k); c = [(0.55, 0.68, 0.52), (0.95, 0.86, 0.7), (0.78, 0.84, 0.9)][k % 3]
    b = P(nt, **{'Base Color': (*L3(tuple(0.5 * x + 0.42 for x in c)), 1), 'Roughness': 0.8}); nt.links.new(b.outputs[0], out.inputs[0]); o.data.materials.append(m)
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; bgn = W.node_tree.nodes['Background']
bgn.inputs['Color'].default_value = (*L3((0.86, 0.9, 0.95)), 1); bgn.inputs['Strength'].default_value = 0.5

# ================= interior: parede de trás da barriga (peritônio) para o fundo nunca ficar escuro =================
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, -1.0, 95), rotation=(math.pi / 2, 0, 0)); BACKW = bpy.context.object; BACKW.name = 'backwall'
BACKW.data.materials.append(M['back']); BACKW.hide_render = True

# ================= luzes =================
def area(name, loc, target, size, energy, col):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = L3(col)
    o = bpy.data.objects.new(name, l); COL.objects.link(o); o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return o
def aim(o, loc, target): o.location = loc; d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
KEY = area('key', (-90, -110, 210), (0, 0, 150), 90, 6.0e5, (1.0, 0.93, 0.82))     # janela quente pela esquerda (lado de quem vê)
RIM = area('rim', (60, 90, 200), (0, 0, 150), 50, 2.5e5, (0.8, 0.88, 1.0))          # contorno frio por trás
FILL = area('fill', (60, -140, 150), (0, 0, 145), 120, 1.6e5, (0.95, 0.95, 1.0))    # preenchimento suave da frente
INL = area('inl', (0, -20, 100), (0, -8, 95), 20, 0.0, (1.0, 0.92, 0.85))           # luz própria do interior
INL2 = area('inl2', (-15, -14, 108), (0, -8, 95), 12, 0.0, (1.0, 0.85, 0.8))

# ================= câmera =================
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(CAM); sc.camera = CAM
CAM.data.lens = 50; CAM.data.sensor_width = 36; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 2.8; CAM.data.clip_start = 0.1; CAM.data.clip_end = 3000
def cam_set(loc, tgt, lens=None, fstop=None, focus=None):
    CAM.location = loc; d = Vector(tgt) - Vector(loc); CAM.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    CAM.data.dof.focus_distance = focus or d.length
    if lens: CAM.data.lens = lens
    if fstop: CAM.data.dof.aperture_fstop = fstop

# ================= render =================
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SPP', 16)); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 24
sc.cycles.seed = 0
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
res = os.environ.get('RES', '360x640').split('x'); sc.render.resolution_x, sc.render.resolution_y = int(res[0]), int(res[1]); sc.render.resolution_percentage = 100
sc.render.fps = 30
exec(open(os.path.join(HERE, 'cena2.py')).read())
print('CENA OK')
