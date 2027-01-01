# Cena do osso quebrado no Blender/Cycles (1 unidade = 1 cm).
# Mundo: braço direito (personagem MPFB) com gesso, deitado na mesa sobre o lado do dedinho, polegar para cima.
# Eixo do antebraço = +X (punho em x=0, cotovelo em x~27). Câmera em -Y olhando +Y. O corte é o plano y=0:
# a metade da frente (y<0) do gesso e da pele some numa janela em x, e aparecem as metades de trás (y>=0) das camadas internas.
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

# Valores globais animados (um nó Value por material, todos ajustados por set_g)
G = {'W0': 99.0, 'W1': 99.0,      # janela do corte em x (metade da frente some entre W0 e W1)
     'XRC': -99.0, 'XRW': 1.8, 'XRA': 0.0, 'XRCAST': 1.0}   # faixa de raio-X: centro, meia-largura, intensidade
GNODES = []
def gval(nt, key):
    v = nt.nodes.new('ShaderNodeValue'); v.name = 'G_' + key; v.outputs[0].default_value = G[key]; GNODES.append((v, key)); return v.outputs[0]
def set_g(**kw):
    G.update(kw)
    for v, k in GNODES: v.outputs[0].default_value = G[k]
def xr_mask(nt, grow=1.0):
    """1 dentro da faixa de raio-X (suave nas bordas), vezes a intensidade."""
    sp = N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(pos(nt), sp.inputs[0])
    d = math_(nt, 'ABSOLUTE', math_(nt, 'SUBTRACT', sp.outputs['X'], gval(nt, 'XRC')))
    mr = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); nt.links.new(d, mr.inputs['Value'])
    hw = math_(nt, 'MULTIPLY', gval(nt, 'XRW'), grow); nt.links.new(hw, mr.inputs['From Max']); edge = math_(nt, 'MULTIPLY', hw, 0.9); nt.links.new(edge, mr.inputs['From Min'])
    mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
    return math_(nt, 'MULTIPLY', mr.outputs['Result'], gval(nt, 'XRA'))
def cut_mask(nt):
    """1 onde a metade da frente foi cortada: y<0 e W0<x<W1."""
    sp = N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(pos(nt), sp.inputs[0])
    a = math_(nt, 'GREATER_THAN', sp.outputs['X'], gval(nt, 'W0')); b = math_(nt, 'LESS_THAN', sp.outputs['X'], gval(nt, 'W1'))
    c = math_(nt, 'LESS_THAN', sp.outputs['Y'], 0.02)
    return math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', a, b), c)
def finish(nt, out, shader, cut=False, xr=None):
    """Liga o shader na saída com o corte (transparente) e a faixa de raio-X.
    xr: None = sem raio-X; 'shell' = fica azul translúcido; 'hide' = some; 'bone' = brilha."""
    s = shader
    if xr is not None:
        k = xr_mask(nt, 1.0 if xr == 'shell' else 3.0)
        if xr in ('shell', 'film'): k = math_(nt, 'MULTIPLY', k, gval(nt, 'XRCAST'))
        if xr == 'skin':   # a mão (fora do gesso) nunca some
            spk = N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(pos(nt), spk.inputs[0]); k = math_(nt, 'MULTIPLY', k, math_(nt, 'GREATER_THAN', spk.outputs['X'], CX0 + 1.0))
        if xr == 'film':
            g = N(nt, 'ShaderNodeEmission', Color=(*L3((0.07, 0.15, 0.3)), 1), Strength=1.0)
        elif xr == 'shell':
            em = N(nt, 'ShaderNodeEmission', Color=(*L3((0.35, 0.6, 0.95)), 1), Strength=0.8); tr = N(nt, 'ShaderNodeBsdfTransparent')
            g = N(nt, 'ShaderNodeMixShader'); g.inputs[0].default_value = 0.85; nt.links.new(em.outputs[0], g.inputs[1]); nt.links.new(tr.outputs[0], g.inputs[2])
        elif xr == 'skin':   # braço sem gesso no raio-X: azul-escuro translúcido, ossos brilhando dentro
            em = N(nt, 'ShaderNodeEmission', Color=(*L3((0.07, 0.15, 0.32)), 1), Strength=1.2); tr = N(nt, 'ShaderNodeBsdfTransparent')
            g = N(nt, 'ShaderNodeMixShader'); g.inputs[0].default_value = 0.22; nt.links.new(em.outputs[0], g.inputs[1]); nt.links.new(tr.outputs[0], g.inputs[2])
        elif xr == 'hide':
            em = N(nt, 'ShaderNodeEmission', Color=(*L3((0.2, 0.38, 0.65)), 1), Strength=0.5); tr = N(nt, 'ShaderNodeBsdfTransparent')
            g = N(nt, 'ShaderNodeMixShader'); g.inputs[0].default_value = 0.96; nt.links.new(em.outputs[0], g.inputs[1]); nt.links.new(tr.outputs[0], g.inputs[2])
        else:
            g = N(nt, 'ShaderNodeEmission', Color=(*L3((0.88, 0.95, 1.0)), 1), Strength=7.0)
        mx = N(nt, 'ShaderNodeMixShader'); nt.links.new(k, mx.inputs[0]); nt.links.new(s, mx.inputs[1]); nt.links.new(g.outputs[0], mx.inputs[2]); s = mx.outputs[0]
    if cut:
        tr = N(nt, 'ShaderNodeBsdfTransparent'); mx = N(nt, 'ShaderNodeMixShader')
        nt.links.new(cut_mask(nt), mx.inputs[0]); nt.links.new(s, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); s = mx.outputs[0]
    nt.links.new(s, out.inputs[0])

def mat_skin(name, cut=True, xr='hide'):
    m, nt, out = node_mat(name); co = pos(nt)
    cv = noise(nt, 0.35, 4, 0.5, co); cv2 = noise(nt, 2.2, 5, 0.55, co)
    base = N(nt, 'ShaderNodeMixRGB', blend_type='MULTIPLY'); base.inputs['Fac'].default_value = 0.15
    base.inputs['Color1'].default_value = (*L3((0.78, 0.55, 0.43)), 1); nt.links.new(cv.outputs['Color'], base.inputs['Color2'])
    por = N(nt, 'ShaderNodeTexVoronoi', Scale=14.0, Randomness=1.0); nt.links.new(co, por.inputs['Vector'])
    pm = N(nt, 'ShaderNodeMapRange'); pm.inputs['From Max'].default_value = 0.12; nt.links.new(por.outputs['Distance'], pm.inputs['Value'])
    dark = N(nt, 'ShaderNodeMixRGB'); dark.inputs['Color1'].default_value = (*L3((0.66, 0.43, 0.33)), 1); nt.links.new(pm.outputs['Result'], dark.inputs['Fac']); nt.links.new(base.outputs[0], dark.inputs['Color2'])
    tone = N(nt, 'ShaderNodeMixRGB', blend_type='OVERLAY'); tone.inputs['Fac'].default_value = 0.07; nt.links.new(dark.outputs[0], tone.inputs['Color1']); nt.links.new(cv2.outputs['Color'], tone.inputs['Color2'])
    fine = noise(nt, 35, 6, 0.6, co); mid = noise(nt, 7, 4, 0.55, co)
    h = math_(nt, 'MULTIPLY_ADD', mid.outputs['Fac'], 0.6); nt.links.new(fine.outputs['Fac'], h.node.inputs[2])
    h2 = math_(nt, 'MULTIPLY_ADD', pm.outputs['Result'], 0.5); nt.links.new(h, h2.node.inputs[2])
    bp = bump(nt, h2, 0.2, 0.01)
    rg = N(nt, 'ShaderNodeMapRange'); rg.inputs['To Min'].default_value = 0.4; rg.inputs['To Max'].default_value = 0.58; nt.links.new(mid.outputs['Fac'], rg.inputs['Value'])
    b = P(nt, **{'Subsurface Weight': 1.0, 'Subsurface Radius': (1.0, 0.35, 0.18), 'Subsurface Scale': 0.25, 'Specular IOR Level': 0.35})
    nt.links.new(tone.outputs[0], b.inputs['Base Color']); nt.links.new(rg.outputs['Result'], b.inputs['Roughness']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    finish(nt, out, b.outputs[0], cut, xr); return m
def mat_nail(name):
    m, nt, out = node_mat(name)
    b = P(nt, **{'Base Color': (*L3((0.86, 0.66, 0.6)), 1), 'Roughness': 0.25, 'Coat Weight': 0.4, 'Coat Roughness': 0.08,
                 'Subsurface Weight': 0.3, 'Subsurface Radius': (1.0, 0.35, 0.25), 'Subsurface Scale': 0.05})
    nt.links.new(b.outputs[0], out.inputs[0]); return m
def mat_cast(name, cap=False, cut=None, xr='shell'):
    """Gesso: branco-gelo fosco com trama de atadura (faixas em espiral) e relevo de gesso."""
    m, nt, out = node_mat(name); co = pos(nt)
    wv = N(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='X', Scale=0.9, Distortion=1.5, **{'Detail': 2.0}); nt.links.new(co, wv.inputs['Vector'])
    weave = N(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='Y', Scale=9.0, Distortion=0.4); nt.links.new(co, weave.inputs['Vector'])
    weave2 = N(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='Z', Scale=9.0, Distortion=0.4); nt.links.new(co, weave2.inputs['Vector'])
    nz = noise(nt, 3.0, 8, 0.65, co); fine = noise(nt, 25, 6, 0.6, co)
    h = math_(nt, 'ADD', math_(nt, 'MULTIPLY', wv.outputs['Fac'], 0.5), math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', weave.outputs['Fac'], weave2.outputs['Fac']), 0.6))
    h = math_(nt, 'ADD', h, math_(nt, 'MULTIPLY', nz.outputs['Fac'], 0.8)); h = math_(nt, 'ADD', h, math_(nt, 'MULTIPLY', fine.outputs['Fac'], 0.3))
    col = ramp(nt, nz.outputs['Fac'], [(0.3, (0.86, 0.86, 0.84) if cap else (0.93, 0.93, 0.91)), (0.7, (0.97, 0.97, 0.95))])
    b = P(nt, **{'Roughness': 0.85, 'Subsurface Weight': 0.25, 'Subsurface Radius': (1, 1, 1), 'Subsurface Scale': 0.15, 'Specular IOR Level': 0.3})
    nt.links.new(col.outputs['Color'], b.inputs['Base Color']); bp = bump(nt, h, 0.35 if not cap else 0.6, 0.03); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    finish(nt, out, b.outputs[0], cut=(not cap) if cut is None else cut, xr=xr); return m
def mat_tissue(name, stops, scale=6.0, fiber=False, lob=False, sss=0.6, rough=0.3, coat=0.5, xr='hide', cut=False, bstr=0.3):
    m, nt, out = node_mat(name); co = pos(nt)
    n = noise(nt, scale, 8, 0.6, co); src = n.outputs['Fac']; hgt = src
    if fiber:   # fascículos ao longo do braço (x) com perimísio claro entre eles
        mp = N(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.03, 1.0, 1.0); nt.links.new(co, mp.inputs['Vector'])
        f = noise(nt, 16.0, 5, 0.55, mp.outputs['Vector'])
        vo = N(nt, 'ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', Scale=3.0); mp2 = N(nt, 'ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (0.035, 1.0, 1.0)
        nt.links.new(co, mp2.inputs['Vector']); nt.links.new(mp2.outputs['Vector'], vo.inputs['Vector'])
        e = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); e.inputs['From Max'].default_value = 0.025; nt.links.new(vo.outputs['Distance'], e.inputs['Value'])
        src = math_(nt, 'MULTIPLY', math_(nt, 'ADD', math_(nt, 'MULTIPLY', f.outputs['Fac'], 0.75), math_(nt, 'MULTIPLY', n.outputs['Fac'], 0.25)), e.outputs['Result'])
        hgt = src
    if fiber:
        spz = N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(co, spz.inputs[0]); wn = noise(nt, 0.35, 2, 0.5, co)
        zz = math_(nt, 'ADD', spz.outputs['Z'], math_(nt, 'MULTIPLY', wn.outputs['Fac'], 1.6))
        fr = math_(nt, 'FRACT', math_(nt, 'DIVIDE', zz, 1.7)); dd = math_(nt, 'ABSOLUTE', math_(nt, 'SUBTRACT', fr, 0.5))
        fa = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); fa.inputs['From Min'].default_value = 0.44; fa.inputs['From Max'].default_value = 0.5
        fa.inputs['To Min'].default_value = 1.0; fa.inputs['To Max'].default_value = 0.0; nt.links.new(dd, fa.inputs['Value'])
        src = math_(nt, 'MULTIPLY', src, fa.outputs['Result']); hgt = src
    if lob:     # lóbulos de gordura com septos finos
        vo = N(nt, 'ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', Scale=16.0); nt.links.new(co, vo.inputs['Vector'])
        e = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); e.inputs['From Max'].default_value = 0.08; nt.links.new(vo.outputs['Distance'], e.inputs['Value'])
        src = math_(nt, 'MULTIPLY', math_(nt, 'ADD', math_(nt, 'MULTIPLY', n.outputs['Fac'], 0.4), 0.6), e.outputs['Result']); hgt = e.outputs['Result']
    col = ramp(nt, src, stops)
    b = P(nt, **{'Roughness': rough, 'Subsurface Weight': sss, 'Subsurface Radius': (1.0, 0.4, 0.25), 'Subsurface Scale': 0.08, 'Coat Weight': coat, 'Coat Roughness': 0.08})
    nt.links.new(col.outputs['Color'], b.inputs['Base Color'])
    wet = noise(nt, 30, 4, 0.5, co); h2 = math_(nt, 'ADD', hgt, math_(nt, 'MULTIPLY', wet.outputs['Fac'], 0.3))
    bp = bump(nt, h2, bstr, 0.02); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); nt.links.new(bp.outputs['Normal'], b.inputs['Coat Normal'])
    finish(nt, out, b.outputs[0], cut, xr); return m
def mat_bone(name, kind):
    """kind: 'cortex' (marfim denso, corte), 'marrow' (osso esponjoso com medula), 'surf' (superfície do osso, com periósteo)."""
    m, nt, out = node_mat(name); co = pos(nt)
    if kind == 'marrow':
        # trabéculas: rede marfim em volta de poros com medula amarelo-alaranjada e pontos vermelhos
        dn = noise(nt, 2.5, 3, 0.5, co); dva = N(nt, 'ShaderNodeVectorMath', operation='MULTIPLY_ADD'); dva.inputs[1].default_value = (0.35, 0.35, 0.35); nt.links.new(dn.outputs['Color'], dva.inputs[0]); nt.links.new(co, dva.inputs[2])
        vo = N(nt, 'ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', Scale=16.0, Randomness=1.0); nt.links.new(dva.outputs[0], vo.inputs['Vector'])
        tb = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); tb.inputs['From Max'].default_value = 0.16; nt.links.new(vo.outputs['Distance'], tb.inputs['Value'])
        n = noise(nt, 3.0, 6, 0.6, co); rd = noise(nt, 11.0, 3, 0.5, co)
        pv = N(nt, 'ShaderNodeTexVoronoi', Scale=16.0); nt.links.new(dva.outputs[0], pv.inputs['Vector'])
        pore = ramp(nt, math_(nt, 'ADD', math_(nt, 'MULTIPLY', pv.outputs['Distance'], 0.8), math_(nt, 'MULTIPLY', n.outputs['Fac'], 0.4)), [(0.2, (0.72, 0.3, 0.12)), (0.45, (0.88, 0.55, 0.22)), (0.75, (0.96, 0.78, 0.42))])
        redm = ramp(nt, rd.outputs['Fac'], [(0.6, (0, 0, 0)), (0.72, (1, 1, 1))])
        pr = N(nt, 'ShaderNodeMixRGB'); pr.inputs['Color2'].default_value = (*L3((0.62, 0.12, 0.08)), 1); nt.links.new(redm.outputs['Color'], pr.inputs['Fac']); nt.links.new(pore.outputs['Color'], pr.inputs['Color1'])
        col = N(nt, 'ShaderNodeMixRGB'); col.inputs['Color1'].default_value = (*L3((0.93, 0.88, 0.76)), 1); nt.links.new(tb.outputs['Result'], col.inputs['Fac']); nt.links.new(pr.outputs[0], col.inputs['Color2'])
        spx = N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(co, spx.inputs[0])
        sp_k = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); sp_k.inputs['From Min'].default_value = 7.0; sp_k.inputs['From Max'].default_value = 4.0
        nt.links.new(spx.outputs['X'], sp_k.inputs['Value'])                      # 1 perto do punho (esponjoso), 0 no meio
        mpv = N(nt, 'ShaderNodeMapping'); mpv.inputs['Scale'].default_value = (0.05, 1.0, 1.0); nt.links.new(co, mpv.inputs['Vector'])
        vs = N(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='Z', Scale=1.4, Distortion=5.0, **{'Detail': 3.0}); nt.links.new(mpv.outputs['Vector'], vs.inputs['Vector'])
        vline = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); vline.inputs['From Min'].default_value = 0.93; vline.inputs['From Max'].default_value = 0.99; nt.links.new(vs.outputs['Fac'], vline.inputs['Value'])
        yel = ramp(nt, n.outputs['Fac'], [(0.3, (0.9, 0.62, 0.22)), (0.7, (0.98, 0.78, 0.35))])
        yv = N(nt, 'ShaderNodeMixRGB'); yv.inputs['Color2'].default_value = (*L3((0.6, 0.08, 0.06)), 1); nt.links.new(vline.outputs['Result'], yv.inputs['Fac']); nt.links.new(yel.outputs['Color'], yv.inputs['Color1'])
        mix = N(nt, 'ShaderNodeMixRGB'); nt.links.new(sp_k.outputs['Result'], mix.inputs['Fac']); nt.links.new(yv.outputs[0], mix.inputs['Color1']); nt.links.new(col.outputs[0], mix.inputs['Color2'])
        colo = mix.outputs[0]; h = math_(nt, 'MULTIPLY', tb.outputs['Result'], sp_k.outputs['Result']); sss = 0.45; rough = 0.25; coat = 0.75; bs = 0.5
    else:
        n = noise(nt, 9.0 if kind == 'cortex' else 3.0, 8, 0.6, co); fine = noise(nt, 40, 4, 0.5, co)
        if kind == 'cortex':
            c = ramp(nt, n.outputs['Fac'], [(0.3, (0.9, 0.86, 0.74)), (0.7, (0.97, 0.94, 0.85))])
        else:   # superfície: periósteo levemente rosado e úmido
            c = ramp(nt, n.outputs['Fac'], [(0.3, (0.86, 0.74, 0.62)), (0.7, (0.94, 0.86, 0.74))])
        colo = c.outputs['Color']; h = math_(nt, 'ADD', n.outputs['Fac'], math_(nt, 'MULTIPLY', fine.outputs['Fac'], 0.4)); sss = 0.3; rough = 0.35; coat = 0.45; bs = 0.25
    b = P(nt, **{'Roughness': rough, 'Subsurface Weight': sss, 'Subsurface Radius': (1.0, 0.7, 0.4), 'Subsurface Scale': 0.05, 'Coat Weight': coat, 'Coat Roughness': 0.1})
    b.name = 'BONEB'; nt.links.new(colo, b.inputs['Base Color']); bp = bump(nt, h, bs, 0.015); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    finish(nt, out, b.outputs[0], False, 'bone'); return m
def mat_clot(name):
    m, nt, out = node_mat(name); co = pos(nt)
    n = noise(nt, 5.0, 8, 0.65, co); n2 = noise(nt, 18, 4, 0.5, co)
    col = ramp(nt, n.outputs['Fac'], [(0.3, (0.36, 0.02, 0.03)), (0.55, (0.5, 0.04, 0.05)), (0.78, (0.62, 0.09, 0.08))])
    b = P(nt, **{'Roughness': 0.12, 'Subsurface Weight': 0.08, 'Subsurface Radius': (1.0, 0.15, 0.1), 'Subsurface Scale': 0.12, 'Coat Weight': 0.8, 'Coat Roughness': 0.05,
                 'Emission Color': (*L3((0.9, 0.15, 0.1)), 1), 'Emission Strength': 0.0})
    b.name = 'CLOTB'; nt.links.new(col.outputs['Color'], b.inputs['Base Color'])
    bp = bump(nt, math_(nt, 'ADD', n.outputs['Fac'], math_(nt, 'MULTIPLY', n2.outputs['Fac'], 0.5)), 0.4, 0.03); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    finish(nt, out, b.outputs[0], False, 'hide'); return m

M = {}
CX0 = -4.5
M['skin'] = mat_skin('skin', xr='skin'); M['nail'] = mat_nail('nail')
M['cast'] = mat_cast('cast'); M['castcap'] = mat_cast('castcap', cap=True); M['castcapf'] = mat_cast('castcapf', cap=True, cut=True)
M['pad'] = mat_tissue('pad', [(0.3, (0.82, 0.8, 0.76)), (0.7, (0.92, 0.9, 0.86))], 14, sss=0.2, rough=0.9, coat=0.0)
M['castb'] = mat_cast('castb', cut=False, xr='film'); M['castcapb'] = mat_cast('castcapb', cap=True, xr='film')
M['padb'] = mat_tissue('padb', [(0.3, (0.82, 0.8, 0.76)), (0.7, (0.92, 0.9, 0.86))], 14, sss=0.2, rough=0.9, coat=0.0, xr='film')
M['padf'] = mat_tissue('padf', [(0.3, (0.82, 0.8, 0.76)), (0.7, (0.92, 0.9, 0.86))], 14, sss=0.2, rough=0.9, coat=0.0, xr='shell', cut=True)
M['dermis'] = mat_tissue('dermis', [(0.3, (0.88, 0.62, 0.58)), (0.7, (0.95, 0.76, 0.7))], 10, sss=0.7)
M['fat'] = mat_tissue('fat', [(0.0, (0.86, 0.62, 0.36)), (0.15, (0.97, 0.8, 0.36)), (0.7, (1.0, 0.88, 0.48))], 4, lob=True, sss=0.7, rough=0.2, coat=0.7, bstr=0.5)
M['muscle'] = mat_tissue('muscle', [(0.0, (0.86, 0.66, 0.6)), (0.12, (0.55, 0.1, 0.1)), (0.45, (0.66, 0.15, 0.14)), (0.85, (0.78, 0.26, 0.22))], 5, fiber=True, sss=0.6, rough=0.2, coat=0.8, bstr=0.45)
M['cortex'] = mat_bone('cortex', 'cortex'); M['marrow'] = mat_bone('marrow', 'marrow'); M['bonesurf'] = mat_bone('bonesurf', 'surf')
M['clot'] = mat_clot('clot')
M['chip'] = mat_tissue('chip', [(0.3, (0.88, 0.82, 0.7)), (0.7, (0.95, 0.91, 0.82))], 30, sss=0.3, rough=0.35, coat=0.4)

# ================= braço do personagem (MPFB) =================
_before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, '..', '..', 'abelha', 'assets', 'mao_s.glb'))
_new = [o for o in bpy.data.objects if o not in _before]
RIG = [o for o in _new if o.type == 'ARMATURE'][0]; ARM = [o for o in _new if o.name == 'Human'][0]
for o in _new:
    if o not in (RIG, ARM): bpy.data.objects.remove(o, do_unlink=True)
_keep = {g.index for g in ARM.vertex_groups if g.name.endswith('_r') and any(k in g.name for k in ('upperarm', 'lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky'))}
bm = bmesh.new(); bm.from_mesh(ARM.data); dl = bm.verts.layers.deform.active
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.verts.ensure_lookup_table()
_seen, _isl = set(), []
for v0 in bm.verts:
    if v0 in _seen: continue
    st, comp = [v0], []; _seen.add(v0)
    while st:
        x = st.pop(); comp.append(x)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in _seen: _seen.add(y); st.append(y)
    _isl.append(comp)
_isl.sort(key=len)
bmesh.ops.delete(bm, geom=[v for comp in _isl[:-1] for v in comp], context='VERTS')
bad = [v for v in bm.verts if sum(w for gi, w in v[dl].items() if gi in _keep) < 0.5]
bmesh.ops.delete(bm, geom=bad, context='VERTS'); bm.to_mesh(ARM.data); bm.free()
for o in (RIG, ARM):
    for c in o.users_collection: c.objects.unlink(o)
    COL.objects.link(o)
bpy.ops.object.select_all(action='DESELECT'); RIG.select_set(True); ARM.select_set(True); bpy.context.view_layer.objects.active = RIG
RIG.scale = (100, 100, 100); bpy.context.view_layer.update(); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
_mats = ARM.data.materials
for i, mm in enumerate(list(_mats)): _mats[i] = M['nail'] if (mm and 'nail' in mm.name) else M['skin']
for p in ARM.data.polygons: p.use_smooth = True
_nm = {i for i, mm in enumerate(ARM.data.materials) if mm.name == 'nail'}
bm = bmesh.new(); bm.from_mesh(ARM.data); bm.normal_update()
for v in {v for f in bm.faces if f.material_index in _nm for v in f.verts}: v.co += v.normal * 0.04
bm.to_mesh(ARM.data); bm.free()
_sub = ARM.modifiers.new('sub', 'SUBSURF'); _sub.levels = 1; _sub.render_levels = 2
# moldura do braço: punho na origem, cotovelo em +X, polegar para +Z
_b = RIG.data.bones
_E, _W, _T = _b['lowerarm_r'].head_local.copy(), _b['hand_r'].head_local.copy(), _b['thumb_01_r'].head_local.copy()
_X = (_E - _W).normalized(); _Z = (_T - _W); _Z = (_Z - _X * _Z.dot(_X)).normalized(); _Y = _Z.cross(_X)
ROLL = float(os.environ.get('ROLL', '0'))            # ajuste fino do giro do braço em volta do eixo (rad)
_R = Matrix((_X, _Y, _Z))                             # linhas = novos eixos -> leva coordenadas do rig para a moldura do braço
ARMFRAME = (Matrix.Rotation(ROLL, 4, 'X') @ _R.to_4x4() @ Matrix.Translation(-_W))
RIG.matrix_world = ARMFRAME
FOREARM_L = (_E - _W).length
for pb in RIG.pose.bones: pb.rotation_mode = 'QUATERNION'
CURL_AX = os.environ.get('CURLAX', 'X')
def curl(name, a):
    pb = RIG.pose.bones.get(name)
    if pb: pb.rotation_quaternion = Quaternion(Vector({'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}[CURL_AX]), a)
def hand_relax(k=1.0, spread=0.0, ks=None):
    for i, f in enumerate(('index', 'middle', 'ring', 'pinky')):
        e = 1.0 + 0.18 * i; kk = ks[i] if ks else k
        for j, a in ((1, 0.35), (2, 0.55), (3, 0.35)): curl('%s_0%d_r' % (f, j), kk * a * e)
    kt = ks[4] if ks else k
    for j, a in ((1, 0.0), (2, 0.15), (3, 0.2)): curl('thumb_0%d_r' % j, kt * a)
REST = float(os.environ.get('RELAX', '1.0')); hand_relax(REST)
bpy.context.view_layer.update()
def arm_verts():
    ev = ARM.evaluated_get(bpy.context.evaluated_depsgraph_get()); em = ev.to_mesh(); MW = ARM.matrix_world.copy()
    V = [MW @ v.co for v in em.vertices]; ev.to_mesh_clear(); return V
print('FOREARM_L', round(FOREARM_L, 2))

# ================= perfil do antebraço (para o gesso e as camadas internas) =================
NA = 48                                           # setores em volta do eixo
XS = [x * 0.5 for x in range(-12, 50)]            # estações em x (cm)
_V = arm_verts()
_ig = {ARM.vertex_groups[n].index for n in ARM.vertex_groups.keys() if 'thumb' in n or any(k in n for k in ('index_0', 'middle_0', 'ring_0', 'pinky_0'))}
_fing = set()
for v in ARM.data.vertices:
    if sum(g.weight for g in v.groups if g.group in _ig) > 0.3: _fing.add(v.index)
CEN = {}; RAD = {}
for x in XS:
    pts = [v for i, v in enumerate(_V) if abs(v.x - x) < 0.6 and i not in _fing]
    if len(pts) < 6: continue
    cy = sum(p.y for p in pts) / len(pts); cz = (max(p.z for p in pts) + min(p.z for p in pts)) / 2
    CEN[x] = (cy, cz); r = [0.0] * NA
    for p in pts:
        a = math.atan2(p.y - cy, p.z - cz) % (2 * math.pi); k = int(a / (2 * math.pi) * NA) % NA
        r[k] = max(r[k], math.hypot(p.y - cy, p.z - cz))
    for k in range(NA):                               # setores vazios: vizinhos
        if r[k] == 0: r[k] = max(r[(k - 1) % NA], r[(k + 1) % NA])
    RAD[x] = r
XS = sorted(RAD)
def _smooth(d, it, ax):
    for _ in range(it):
        nd = {}
        for x in XS:
            if ax == 'a': nd[x] = [(d[x][k - 1] + 2 * d[x][k] + d[x][(k + 1) % NA]) / 4 for k in range(NA)]
            else:
                i = XS.index(x); a, b = XS[max(0, i - 1)], XS[min(len(XS) - 1, i + 1)]; nd[x] = [(d[a][k] + 2 * d[x][k] + d[b][k]) / 4 for k in range(NA)]
        d = nd
    return d
RAD = _smooth(_smooth(RAD, 3, 'a'), 3, 'x')
for _ in range(3):
    nc = {}
    for i, x in enumerate(XS):
        a, b = XS[max(0, i - 1)], XS[min(len(XS) - 1, i + 1)]; nc[x] = ((CEN[a][0] + 2 * CEN[x][0] + CEN[b][0]) / 4, (CEN[a][1] + 2 * CEN[x][1] + CEN[b][1]) / 4)
    CEN = nc
def prof(x, phi):
    """Centro (cy, cz) e raio da pele na estação x e ângulo phi (phi=0 em +Z, phi=pi/2 em +Y)."""
    x = clamp(x, XS[0], XS[-1]); i = max(0, min(len(XS) - 2, int((x - XS[0]) / 0.5))); x0, x1 = XS[i], XS[i + 1]; u = (x - x0) / (x1 - x0)
    a = (phi % (2 * math.pi)) / (2 * math.pi) * NA - 0.5; k = math.floor(a); f = a - k
    def rr(xx): return lerp(RAD[xx][k % NA], RAD[xx][(k + 1) % NA], f)
    cy = lerp(CEN[x0][0], CEN[x1][0], u); cz = lerp(CEN[x0][1], CEN[x1][1], u)
    return cy, cz, lerp(rr(x0), rr(x1), u)
print('PROFILE', XS[0], XS[-1], [round(prof(x, 0)[2], 2) for x in (0, 3, 8, 15, 22)], [round(prof(x, math.pi / 2)[2], 2) for x in (0, 3, 8, 15, 22)])

# ================= construtor de camadas em meia-seção =================
def tube(name, x0f, x1f, nx, rfun, mat_out, mat_cap=None, rin=None, mat_in=None, half=True, capy=0.0, endcaps=True, na=36, center=None, bulge=0.0, rows=6, xz=None):
    """Superfície em volta do eixo x. x0f/x1f(phi) = extremos; rfun(x, phi) = raio externo; rin = raio interno (tubo) ou None (sólido).
    half=True: só y>=0 (phi de 0 a pi) com a face do corte em y=capy. center(x) -> (cy, cz)."""
    bm = bmesh.new(); ph = [math.pi * j / na for j in range(na + 1)] if half else [2 * math.pi * j / na for j in range(na)]
    if center is None: center = lambda x: prof(x, 0)[:2]
    def P_(x, phi, r):
        cy, cz = center(x); y = cy + r * math.sin(phi); z = cz + r * math.cos(phi)
        if half and abs(math.sin(phi)) < 1e-6: y = capy
        return Vector((x, y, z))
    rings_o, rings_i = [], []
    for i in range(nx + 1):
        u = i / nx; ro, ri = [], []
        for phi in ph:
            x = lerp(x0f(phi), x1f(phi), u)
            for R_, lst in ((rfun, ro), (rin, ri)):
                if R_ is None: continue
                xx = x
                if xz:   # extremos dependem da altura z (linha de fratura irregular também no plano do corte)
                    z = P_(x, phi, R_(x, phi)).z; xx = lerp(xz[0](z), xz[1](z), u)
                lst.append(bm.verts.new(P_(xx, phi, R_(xx, phi))))
        rings_o.append(ro); rings_i.append(ri)
    nphi = len(ph); faces = []
    def quad(a, b, c, d, mi):
        f = bm.faces.new((a, b, c, d)); f.material_index = mi; f.smooth = True; return f
    rng = range(nphi - 1) if half else range(nphi)
    for i in range(nx):
        for j in rng:
            j2 = (j + 1) % nphi
            quad(rings_o[i][j], rings_o[i + 1][j], rings_o[i + 1][j2], rings_o[i][j2], 0)
            if rin: quad(rings_i[i][j2], rings_i[i + 1][j2], rings_i[i + 1][j], rings_i[i][j], 2)
    if half:   # face do corte (y = capy), em grade, com o tecido estufando um pouco para fora do corte
        pairs = [(0, True), (nphi - 1, True)] if rin else [(None, False)]
        for j0, banded in pairs:
            strips = []
            for i in range(nx + 1):
                if banded: A, Bv = rings_i[i][j0], rings_o[i][j0]
                else: A, Bv = rings_o[i][0], rings_o[i][nphi - 1]
                fx = min(1.0, i / 3.0, (nx - i) / 3.0) if nx >= 6 else 0.0
                row = [A]
                for k in range(1, rows):
                    v = k / rows; p = A.co.lerp(Bv.co, v); p = p.copy(); p.y -= bulge * math.sin(math.pi * v) * fx
                    if xz: p.x = lerp(xz[0](p.z), xz[1](p.z), i / nx)
                    row.append(bm.verts.new(p))
                row.append(Bv); strips.append(row)
            for i in range(nx):
                for k in range(rows):
                    f = bm.faces.new((strips[i][k], strips[i + 1][k], strips[i + 1][k + 1], strips[i][k + 1])); f.material_index = 1; f.smooth = True
    if endcaps:
        for i, rev in ((0, False), (nx, True)):
            if rin:
                for j in rng:
                    j2 = (j + 1) % nphi; vs = [rings_o[i][j], rings_o[i][j2], rings_i[i][j2], rings_i[i][j]]
                    f = bm.faces.new(vs[::-1] if not rev else vs); f.material_index = 1; f.smooth = False
            else:
                vs = rings_o[i] if half else rings_o[i]
                try:
                    f = bm.faces.new(vs if rev else vs[::-1]); f.material_index = 1; f.smooth = False
                except ValueError: pass
    bm.normal_update(); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob)
    me.materials.append(mat_out); me.materials.append(mat_cap or mat_out); me.materials.append(mat_in or mat_out)
    bmesh_fix_normals(ob); return ob
def bmesh_fix_normals(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()

# ================= gesso =================
CX0, CX1 = -4.5, 19.0          # gesso: da palma até abaixo do cotovelo
CT = 0.55                      # espessura do gesso (cm)
def r_skin(x, phi): return prof(x, phi)[2]
def _taper(x):                 # bordas do gesso arredondadas (o gesso afina nas pontas)
    return sstep(CX0 - 0.1, CX0 + 0.9, x) * (1 - sstep(CX1 - 0.9, CX1 + 0.1, x))
def r_cast_o(x, phi): return r_skin(x, phi) + 0.25 + CT * (0.35 + 0.65 * _taper(x)) + 0.06 * vnoise(x * 1.7 + phi * 3, 3)
def r_cast_i(x, phi): return r_skin(x, phi) + 0.25
c0 = lambda phi: CX0; c1 = lambda phi: CX1
CAST_B = tube('cast_back', c0, c1, 140, r_cast_o, M['castb'], M['castcapb'], rin=r_cast_i, mat_in=M['padb'], half=True, na=40)
# metade da frente (some na janela do corte): phi de pi a 2pi
def _front(name):
    bm = bmesh.new(); na = 40; nx = 140; ph = [math.pi + math.pi * j / na for j in range(na + 1)]; ro = []; ri = []
    for i in range(nx + 1):
        x = lerp(CX0, CX1, i / nx); cy, cz = prof(x, 0)[:2]
        ro.append([bm.verts.new((x, min(-0.0, cy + r_cast_o(x, p) * math.sin(p)) if abs(math.sin(p)) > 1e-6 else 0.0, cz + r_cast_o(x, p) * math.cos(p))) for p in ph])
        ri.append([bm.verts.new((x, min(-0.0, cy + r_cast_i(x, p) * math.sin(p)) if abs(math.sin(p)) > 1e-6 else 0.0, cz + r_cast_i(x, p) * math.cos(p))) for p in ph])
    for i in range(nx):
        for j in range(na):
            f = bm.faces.new((ro[i][j], ro[i + 1][j], ro[i + 1][j + 1], ro[i][j + 1])); f.smooth = True
            f = bm.faces.new((ri[i][j + 1], ri[i + 1][j + 1], ri[i + 1][j], ri[i][j])); f.smooth = True; f.material_index = 1
    for i in (0, nx):
        for j in range(na):
            f = bm.faces.new((ro[i][j], ro[i][j + 1], ri[i][j + 1], ri[i][j])); f.material_index = 2
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob); me.materials.append(M['cast']); me.materials.append(M['padf']); me.materials.append(M['castcapf']); return ob
CAST_F = _front('cast_front')
# a ponta do gesso na palma: o polegar sai por um furo -> a malha da pele por dentro do gesso fica escondida

# ================= camadas internas (só y>=0, com a face do corte) =================
IX0, IX1 = -1.0, 17.0           # trecho do antebraço com camadas internas
i0 = lambda phi: IX0; i1 = lambda phi: IX1
def r_derm(x, phi): return r_skin(x, phi) - 0.3 - 0.06 * vnoise(x * 2.1 + phi * 4, 11)
def r_fat(x, phi): return r_skin(x, phi) - 0.85 - 0.28 * vnoise(x * 0.9 + phi * 2.5, 12) - 0.12 * vnoise(x * 3.3 + phi * 7, 13)
TISS = []
TISS.append(tube('pad', i0, i1, 60, lambda x, p: r_skin(x, p) + 0.25, M['pad'], M['pad'], rin=r_skin, half=True, capy=-0.004))
TISS.append(tube('skinL', i0, i1, 60, r_skin, M['dermis'], M['dermis'], rin=r_derm, half=True, capy=-0.008, bulge=0.02, rows=2))
TISS.append(tube('fat', i0, i1, 90, r_derm, M['fat'], M['fat'], rin=r_fat, half=True, capy=-0.012, bulge=0.07, rows=4))
TISS.append(tube('muscle', i0, i1, 120, r_fat, M['muscle'], M['muscle'], half=True, capy=-0.016, bulge=0.12, rows=16))
# ossos: rádio em cima (lado do polegar), ulna embaixo; o rádio alarga perto do punho
def c_rad(x):
    cy, cz, _ = prof(x, 0); top = prof(x, 0)[2]; bot = prof(x, math.pi)[2]
    return cy + 0.15, cz + lerp(top * 0.42, top * 0.3, sstep(0, 12, x))
def c_uln(x):
    cy, cz, _ = prof(x, 0); bot = prof(x, math.pi)[2]
    return cy + 0.1, cz - lerp(bot * 0.45, bot * 0.32, sstep(0, 12, x))
def r_rad(x): return lerp(1.25, 0.62, sstep(-0.5, 6.0, x)) + 0.12 * sstep(12, 18, x)
def r_uln(x): return lerp(0.55, 0.85, sstep(2, 17, x))
CT_B = 0.28                       # espessura da cortical
XF, GAP = 2.6, 0.42               # fratura do rádio (x) e o vão
def jag(phi, s): return 0.22 * vnoise(phi * 3.2, s) + 0.1 * vnoise(phi * 9, s + 5)
def jz(z): return 0.24 * vnoise(z * 2.6, 1) + 0.1 * vnoise(z * 8.0, 6)    # linha da fratura em função da altura
SHIFT = (0.0, -0.22)              # a ponta de cima desalinhada de leve
def c_rad_p(x):  # pedaço do lado do cotovelo, deslocado
    cy, cz = c_rad(x); k = sstep(XF + 3, XF, x) * 0 + 1.0
    return cy + SHIFT[0], cz + SHIFT[1]
BONES = {}
def bone_piece(nm, x0f, x1f, center, rf, capy, nx=40, xz=None):
    o1 = tube(nm + '_cort', x0f, x1f, nx, lambda x, p: rf(x), M['bonesurf'], M['cortex'], rin=lambda x, p: rf(x) - CT_B, mat_in=M['marrow'], half=True, capy=capy, center=center, endcaps=False, xz=xz, rows=2)
    o2 = tube(nm + '_med', x0f, x1f, nx, lambda x, p: rf(x) - CT_B + 0.01, M['marrow'], M['marrow'], half=True, capy=capy - 0.002, center=center, endcaps=True, xz=xz, rows=10)
    BONES[nm] = (o1, o2); return o1, o2
bone_piece('rad_d', lambda p: -0.8, lambda p: XF - GAP / 2, c_rad, r_rad, -0.16, xz=(lambda z: -0.8, lambda z: XF - GAP / 2 + jz(z)))
bone_piece('rad_p', lambda p: XF + GAP / 2, lambda p: IX1 + 0.5, c_rad_p, r_rad, -0.16, nx=60, xz=(lambda z: XF + GAP / 2 + jz(z + SHIFT[1]) + 0.05, lambda z: IX1 + 0.5))
bone_piece('uln', lambda p: -0.5, lambda p: IX1 + 0.5, c_uln, r_uln, -0.16, nx=60)
# lascas soltas no vão
CHIPS = []
for k in range(4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0); ch = bpy.context.object; ch.name = 'chip%d' % k
    for v in ch.data.vertices: v.co *= 1 + 0.6 * (hsh(v.index, k) - 0.5)
    s = 0.06 + 0.04 * hsh(k, 2); ch.scale = (s * 1.3, s * 0.7, s)
    cy, cz = c_rad(XF); ang = 0.8 + k * 1.3
    ch.location = (XF + 0.25 * (hsh(k, 3) - 0.5), -0.27, cz + (r_rad(XF) - 0.1) * math.cos(ang) * 0.9)
    ch.rotation_euler = (hsh(k, 5) * 3, hsh(k, 6) * 3, hsh(k, 7) * 3); ch.data.materials.append(M['chip'])
    CHIPS.append(ch)

# ================= mesa, fundo e luz =================
_zmin = min(v.z for v in _V)
TABLE_Z = min(_zmin, min(prof(x, math.pi)[1] - r_cast_o(x, math.pi) for x in XS if CX0 <= x <= CX1)) - 0.02
bpy.ops.mesh.primitive_plane_add(size=400, location=(10, 60, TABLE_Z)); TBL = bpy.context.object; TBL.name = 'table'
m, nt, out = node_mat('wood'); co = pos(nt)
mp = N(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.05, 1.0, 1.0); nt.links.new(co, mp.inputs['Vector'])
wn = noise(nt, 0.6, 3, 0.5, mp.outputs['Vector']); wva = N(nt, 'ShaderNodeVectorMath', operation='ADD'); nt.links.new(mp.outputs['Vector'], wva.inputs[0]); nt.links.new(wn.outputs['Color'], wva.inputs[1])
wv = N(nt, 'ShaderNodeTexWave', wave_type='RINGS', Scale=0.18, Distortion=9.0, **{'Detail': 6.0}); nt.links.new(wva.outputs[0], wv.inputs['Vector'])
gr = noise(nt, 2.0, 6, 0.6, mp.outputs['Vector'])
col = ramp(nt, math_(nt, 'ADD', math_(nt, 'MULTIPLY', wv.outputs['Fac'], 0.6), math_(nt, 'MULTIPLY', gr.outputs['Fac'], 0.4)), [(0.2, (0.72, 0.56, 0.4)), (0.6, (0.83, 0.68, 0.52)), (0.9, (0.88, 0.76, 0.6))])
b = P(nt, **{'Roughness': 0.42, 'Coat Weight': 0.25, 'Coat Roughness': 0.2}); nt.links.new(col.outputs['Color'], b.inputs['Base Color'])
bp = bump(nt, wv.outputs['Fac'], 0.05, 0.01); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0]); TBL.data.materials.append(m)
# parede clara ao fundo, bem desfocada
bpy.ops.mesh.primitive_plane_add(size=600, location=(10, 140, 40), rotation=(math.pi / 2, 0, 0)); WALL = bpy.context.object; WALL.name = 'wall'
m, nt, out = node_mat('wallm'); co = pos(nt); n = noise(nt, 0.02, 3, 0.5, co)
col = ramp(nt, n.outputs['Fac'], [(0.3, (0.84, 0.88, 0.86)), (0.7, (0.93, 0.92, 0.88))])
b = P(nt, **{'Roughness': 0.9}); nt.links.new(col.outputs['Color'], b.inputs['Base Color']); nt.links.new(b.outputs[0], out.inputs[0]); WALL.data.materials.append(m)
# plantas/objetos desfocados ao fundo para dar bokeh e profundidade
for k in range(9):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=14 + 10 * hsh(k, 1), location=(-110 + 34 * k + 8 * hsh(k, 2), 210 + 30 * hsh(k, 3), TABLE_Z + 10 + 45 * hsh(k, 4))); bpy.ops.object.shade_smooth()
    o = bpy.context.object; o.name = 'bg%d' % k
    m, nt, out = node_mat('bg%d' % k); c = [(0.45, 0.62, 0.42), (0.95, 0.85, 0.65), (0.75, 0.82, 0.88)][k % 3]
    b = P(nt, **{'Base Color': (*L3(tuple(0.55 * x + 0.4 for x in c)), 1), 'Roughness': 0.8}); nt.links.new(b.outputs[0], out.inputs[0]); o.data.materials.append(m)
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; bgn = W.node_tree.nodes['Background']
bgn.inputs['Color'].default_value = (*L3((0.86, 0.9, 0.95)), 1); bgn.inputs['Strength'].default_value = 0.55
def area(name, loc, target, size, energy, col):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = L3(col)
    o = bpy.data.objects.new(name, l); COL.objects.link(o); o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return o
KEY = area('key', (-40, -40, 60), (6, 0, 0), 60, 2.6e5, (1.0, 0.93, 0.82))       # janela quente pela esquerda
RIM = area('rim', (30, 60, 30), (6, 0, 0), 30, 9e4, (0.8, 0.88, 1.0))             # contorno frio por trás
FILL = area('fill', (20, -70, 10), (6, 0, 0), 80, 7e4, (0.95, 0.95, 1.0))         # preenchimento suave da frente
CUTL = area('cutl', (0, -12, 10), (4, 0, 0), 10, 0.0, (1.0, 0.96, 0.9))           # luz própria do corte
# ================= câmera =================
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(CAM); sc.camera = CAM
CAM.data.lens = 50; CAM.data.sensor_width = 36; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 2.8; CAM.data.clip_start = 0.5; CAM.data.clip_end = 2000
def cam_set(loc, tgt, lens=None, fstop=None):
    CAM.location = loc; d = Vector(tgt) - Vector(loc); CAM.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    CAM.data.dof.focus_distance = d.length
    if lens: CAM.data.lens = lens
    if fstop: CAM.data.dof.aperture_fstop = fstop
# ================= render =================
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SPP', 16)); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 16
sc.cycles.seed = 0
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
res = os.environ.get('RES', '360x640').split('x'); sc.render.resolution_x, sc.render.resolution_y = int(res[0]), int(res[1]); sc.render.resolution_percentage = 100
sc.render.fps = 30
print('CENA OK', 'table', round(TABLE_Z, 2))
