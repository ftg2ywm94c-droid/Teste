# Materiais ricos do corpo por dentro (Raio-X Curioso) — pele em camadas, gordura em lóbulos, fáscia, músculo em fascículos,
# osso com periósteo, túnel esmagado e tecido estirado. Pedido do Bruno (02/01/2027): "caprichar nas texturas de dentro do corpo".
# Coordenadas: objeto na origem (coordenada de objeto = mundo, em metros). Profundidade = +X (pele em x = 0); fibras do músculo ao
# longo de Z (o eixo da coxa). As cores de cada camada são as mesmas do vídeo inteiro (Seção 5: cor própria e constante).
import bpy

def _new(name):
    m = bpy.data.materials.get(name)
    if m: return m, False
    m = bpy.data.materials.new(name); m.use_nodes = True; return m, True

class _G:
    def __init__(s, m):
        s.nt = m.node_tree; s.N = s.nt.nodes; s.b = s.N['Principled BSDF']
        s.tc = s.N.new('ShaderNodeTexCoord'); s.obj = s.tc.outputs['Object']
        s.sep = s.n('ShaderNodeSeparateXYZ'); s.l(s.obj, s.sep.inputs[0])
    def n(s, t): return s.N.new(t)
    def l(s, a, b): s.nt.links.new(a, b)
    def mapping(s, scale, vec=None):
        mp = s.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = scale; s.l(vec or s.obj, mp.inputs[0]); return mp.outputs[0]
    def noise(s, scale, detail=6, rough=0.55, vec=None, distort=0.0):
        z = s.n('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = scale; z.inputs['Detail'].default_value = detail
        z.inputs['Roughness'].default_value = rough; z.inputs['Distortion'].default_value = distort; s.l(vec or s.obj, z.inputs['Vector']); return z
    def voro(s, scale, feature='F1', vec=None, rand=1.0):
        v = s.n('ShaderNodeTexVoronoi'); v.feature = feature; v.inputs['Scale'].default_value = scale; v.inputs['Randomness'].default_value = rand
        s.l(vec or s.obj, v.inputs['Vector']); return v
    def wave(s, scale, direction='X', distort=2.0, vec=None, kind='BANDS', detail=3):
        w = s.n('ShaderNodeTexWave'); w.wave_type = kind
        if kind == 'BANDS': w.bands_direction = direction
        else: w.rings_direction = direction
        w.inputs['Scale'].default_value = scale; w.inputs['Distortion'].default_value = distort; w.inputs['Detail'].default_value = detail
        s.l(vec or s.obj, w.inputs['Vector']); return w
    def ramp(s, fac, stops):
        r = s.n('ShaderNodeValToRGB'); E = r.color_ramp.elements
        while len(E) < len(stops): E.new(0.5)
        for e, (p, c) in zip(E, stops): e.position = p; e.color = (*c, 1) if len(c) == 3 else c
        s.l(fac, r.inputs[0]); return r.outputs[0]
    def rng(s, val, a, b, c=0.0, d=1.0, interp='SMOOTHSTEP'):
        m = s.n('ShaderNodeMapRange'); m.interpolation_type = interp
        m.inputs['From Min'].default_value = a; m.inputs['From Max'].default_value = b; m.inputs['To Min'].default_value = c; m.inputs['To Max'].default_value = d
        s.l(val, m.inputs['Value']); return m.outputs['Result']
    def math(s, op, a, b=None, clamp=False):
        m = s.n('ShaderNodeMath'); m.operation = op; m.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[i].default_value = v
            else: s.l(v, m.inputs[i])
        return m.outputs[0]
    def mix(s, fac, a, b, blend='MIX'):
        m = s.n('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = blend
        if isinstance(fac, (int, float)): m.inputs[0].default_value = fac
        else: s.l(fac, m.inputs[0])
        for i, v in ((6, a), (7, b)):
            if isinstance(v, tuple): m.inputs[i].default_value = (*v, 1)
            else: s.l(v, m.inputs[i])
        return m.outputs[2]
    def bump(s, h, strength, dist, normal=None):
        bp = s.n('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = dist
        s.l(h, bp.inputs['Height'])
        if normal is not None: s.l(normal, bp.inputs['Normal'])
        return bp.outputs[0]
    def base(s, col, rough, sss, radius, sc=0.004, coat=0.0, coat_r=0.22, spec=0.28):
        b = s.b; s.l(col, b.inputs['Base Color'])
        if isinstance(rough, (int, float)): b.inputs['Roughness'].default_value = rough
        else: s.l(rough, b.inputs['Roughness'])
        b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = radius
        b.inputs['Subsurface Scale'].default_value = sc; b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = coat_r; b.inputs['Specular IOR Level'].default_value = spec


def epiderme():
    m, new = _new('EpidermeR')
    if not new: return m
    g = _G(m); x = g.sep.outputs['X']
    # em profundidade: camada córnea clara e seca no topo → camada viva rosada → camada basal com melanina (linha morena)
    u = g.math('DIVIDE', x, 0.0016)
    d = g.noise(5200, 4, vec=g.mapping((1, 1, 0.25)))            # escamas da córnea alongadas ao longo da superfície
    col = g.ramp(u, [(0.00, (0.86, 0.72, 0.60)), (0.16, (0.80, 0.62, 0.52)), (0.60, (0.82, 0.56, 0.48)), (0.86, (0.62, 0.36, 0.26)), (1.0, (0.50, 0.28, 0.20))])
    col = g.mix(g.rng(d.outputs['Fac'], 0.35, 0.75, 0.0, 0.12), col, (0.95, 0.88, 0.80))
    g.base(col, g.rng(u, 0.0, 0.2, 0.62, 0.42), 0.45, (0.004, 0.0016, 0.0010), coat=0.08)
    g.l(g.bump(d.outputs['Fac'], 0.35, 0.00012), g.b.inputs['Normal']); return m


def derme():
    m, new = _new('DermeR')
    if not new: return m
    g = _G(m); x = g.sep.outputs['X']
    u = g.rng(x, 0.0016, 0.0045)
    # derme papilar (frouxa, mais rosada, em cima) → reticular (feixes grossos de colágeno entrelaçados, mais clara)
    c1 = g.wave(1500, 'Z', 6.0, vec=g.mapping((1, 1, 0.35)), detail=6)
    c2 = g.wave(1100, 'Y', 5.0, vec=g.mapping((0.5, 1, 1)), detail=6)
    fib = g.math('MAXIMUM', c1.outputs['Fac'], c2.outputs['Fac'])
    col = g.mix(u, (0.76, 0.34, 0.34), (0.84, 0.52, 0.48))
    col = g.mix(g.rng(fib, 0.4, 0.95, 0.0, 0.35), col, (0.90, 0.70, 0.64))
    # capilares finos: arestas de Voronoi esticadas, vermelhas, mais densas na derme papilar
    cap = g.voro(420, 'DISTANCE_TO_EDGE', vec=g.mapping((1, 1, 0.5)))
    capm = g.math('MULTIPLY', g.rng(cap.outputs['Distance'], 0.0, 0.025, 1.0, 0.0), g.rng(u, 0.0, 0.8, 0.9, 0.25))
    col = g.mix(capm, col, (0.62, 0.06, 0.07))
    g.base(col, 0.5, 0.6, (0.004, 0.0013, 0.0009), coat=0.1)
    g.l(g.bump(fib, 0.45, 0.00018), g.b.inputs['Normal']); return m


def gordura():
    m, new = _new('GorduraR')
    if not new: return m
    g = _G(m)
    wob = g.noise(300, 3, distort=0.6)                              # distorce o desenho dos lóbulos (nada de favo geométrico)
    vw = g.n('ShaderNodeMix'); vw.data_type = 'VECTOR'; vw.inputs[0].default_value = 0.0006
    g.l(g.obj, vw.inputs[4]); g.l(wob.outputs['Color'], vw.inputs[5])
    vec = vw.outputs[1]
    lob = g.voro(420, 'F1', vec=vec)                                # lóbulos de 2–4 mm, cada um com tom próprio
    sep = g.voro(420, 'DISTANCE_TO_EDGE', vec=vec)                  # septos fibrosos entre os lóbulos
    cel = g.voro(5200, 'DISTANCE_TO_EDGE', vec=vec)                 # adipócitos (células de ~0,1 mm) dentro do lóbulo
    tone = g.ramp(lob.outputs['Color'], [(0.0, (0.80, 0.52, 0.10)), (0.5, (0.86, 0.60, 0.14)), (1.0, (0.74, 0.46, 0.08))])
    tone = g.mix(g.rng(cel.outputs['Distance'], 0.0, 0.06, 0.25, 0.0), tone, (0.95, 0.80, 0.42))   # parede de cada célula, mais clara
    septo = g.rng(sep.outputs['Distance'], 0.0, 0.035, 1.0, 0.0)
    col = g.mix(septo, tone, (0.80, 0.58, 0.50))                    # septo branco-rosado
    vaso = g.math('MULTIPLY', g.rng(sep.outputs['Distance'], 0.0, 0.010, 1.0, 0.0), g.rng(g.noise(160, 2).outputs['Fac'], 0.52, 0.62))
    col = g.mix(vaso, col, (0.60, 0.07, 0.07))                      # vasinhos correndo dentro dos septos
    g.base(col, g.rng(septo, 0.0, 1.0, 0.22, 0.45), 0.6, (0.008, 0.005, 0.0018), sc=0.005, coat=0.22, coat_r=0.18)
    h = g.math('ADD', g.math('MULTIPLY', sep.outputs['Distance'], 1.0), g.math('MULTIPLY', cel.outputs['Distance'], 0.08))
    g.l(g.bump(h, 0.55, 0.0006), g.b.inputs['Normal']); return m


def musculo(x0=0.0200):
    m, new = _new('MusculoR')
    if not new: return m
    g = _G(m); x = g.sep.outputs['X']
    vf = g.mapping((1, 1, 0.05))                                    # fascículos longos ao longo de Z (o eixo do membro)
    fas = g.voro(300, 'F1', vec=vf); per = g.voro(300, 'DISTANCE_TO_EDGE', vec=vf)
    fib = g.wave(700, 'X', 4.0, vec=g.mapping((1, 1, 0.15)), detail=6)          # fibras paralelas (faixas finas)
    est = g.wave(9000, 'Z', 0.6, detail=1)                                          # estrias transversais finas
    tone = g.ramp(fas.outputs['Color'], [(0.0, (0.30, 0.024, 0.026)), (0.5, (0.36, 0.032, 0.032)), (1.0, (0.42, 0.045, 0.042))])
    tone = g.mix(g.rng(fib.outputs['Fac'], 0.35, 1.0, 0.0, 0.45), tone, (0.18, 0.010, 0.013))    # vão escuro entre fibras
    tone = g.mix(g.rng(fib.outputs['Fac'], 0.0, 0.25, 0.25, 0.0), tone, (0.55, 0.09, 0.08))     # fibra iluminada (brilho úmido)
    tone = g.mix(g.rng(est.outputs['Fac'], 0.6, 1.0, 0.0, 0.08), tone, (0.70, 0.18, 0.16))
    peri = g.rng(per.outputs['Distance'], 0.0, 0.008, 0.30, 0.0)
    col = g.mix(peri, tone, (0.62, 0.30, 0.28))                     # perimísio fino e claro entre os fascículos
    fa = g.rng(x, x0, x0 + 0.0009, 1.0, 0.0)                        # fáscia branco-perolada no topo do músculo
    col = g.mix(fa, col, (0.82, 0.74, 0.70))
    g.base(col, g.rng(fa, 0.0, 1.0, 0.38, 0.25), 0.3, (0.005, 0.0009, 0.0006), coat=0.25, coat_r=0.2)
    g.l(g.bump(fib.outputs['Fac'], 0.35, 0.0002), g.b.inputs['Normal']); return m


def osso(x0=0.0800):
    m, new = _new('OssoR')
    if not new: return m
    g = _G(m); x = g.sep.outputs['X']
    lam = g.wave(2200, 'X', 1.5, detail=3)                          # lamelas do osso cortical em camadas
    pit = g.voro(1800, 'F1')                                        # canais de Havers (pontinhos)
    col = g.mix(g.rng(lam.outputs['Fac'], 0.3, 1.0, 0.0, 0.25), (0.90, 0.84, 0.70), (0.97, 0.93, 0.84))
    col = g.mix(g.rng(pit.outputs['Distance'], 0.0, 0.09, 0.8, 0.0), col, (0.62, 0.48, 0.36))
    col = g.mix(g.rng(x, x0, x0 + 0.0006, 1.0, 0.0), col, (0.86, 0.52, 0.48))     # periósteo rosado no topo do osso
    g.base(col, 0.5, 0.2, (0.003, 0.002, 0.0015), coat=0.1)
    g.l(g.bump(pit.outputs['Distance'], 0.5, 0.0003), g.b.inputs['Normal']); return m


def tunel():
    """Parede do túnel: músculo esmagado, coágulo escuro e brilhante, fiapos de fibrina (cor fixa do túnel no vídeo inteiro)."""
    m, new = _new('TunelR')
    if not new: return m
    g = _G(m)
    rag = g.noise(1400, 8, 0.7, distort=1.2)
    clot = g.noise(500, 4, 0.6)
    fibr = g.wave(2600, 'Y', 8.0, detail=6)
    col = g.ramp(rag.outputs['Fac'], [(0.0, (0.10, 0.006, 0.008)), (0.45, (0.24, 0.018, 0.018)), (0.75, (0.42, 0.04, 0.035)), (1.0, (0.55, 0.09, 0.07))])
    cm = g.rng(clot.outputs['Fac'], 0.50, 0.62)
    col = g.mix(cm, col, (0.08, 0.004, 0.006))                       # coágulo quase preto-vinho (nunca preto puro)
    col = g.mix(g.rng(fibr.outputs['Fac'], 0.82, 1.0, 0.0, 0.5), col, (0.78, 0.55, 0.45))   # fibrina amarelada
    g.base(col, g.rng(cm, 0.0, 1.0, 0.35, 0.15), 0.25, (0.003, 0.0006, 0.0004), coat=0.3, coat_r=0.1)
    g.l(g.bump(rag.outputs['Fac'], 0.9, 0.0008), g.b.inputs['Normal']); return m


def estirado():
    """Tecido em volta da cavidade temporária: fibras do músculo esticadas e mais rosadas, com pontos de sangramento e manchas roxas."""
    m, new = _new('EstiradoR')
    if not new: return m
    g = _G(m)
    vf = g.mapping((1, 1, 0.03))
    fas = g.voro(420, 'F1', vec=vf); per = g.voro(420, 'DISTANCE_TO_EDGE', vec=vf)
    pt = g.voro(900, 'F1'); hz = g.noise(260, 3)
    col = g.ramp(fas.outputs['Color'], [(0.0, (0.46, 0.07, 0.07)), (1.0, (0.62, 0.16, 0.15))])
    col = g.mix(g.rng(per.outputs['Distance'], 0.0, 0.015, 0.35, 0.0), col, (0.66, 0.28, 0.26))
    col = g.mix(g.rng(pt.outputs['Distance'], 0.0, 0.08, 0.9, 0.0), col, (0.22, 0.015, 0.02))     # petéquias
    col = g.mix(g.rng(hz.outputs['Fac'], 0.55, 0.70, 0.0, 0.40), col, (0.24, 0.04, 0.09))        # hematoma roxo em manchas
    g.base(col, 0.3, 0.4, (0.004, 0.001, 0.0008), coat=0.3, coat_r=0.12)
    g.l(g.bump(per.outputs['Distance'], 0.3, 0.0003), g.b.inputs['Normal']); return m


def materiais(lay=None):
    x0 = {n: a for n, a, b in lay} if lay else {'Musculo': 0.0200, 'Osso': 0.0800}
    return dict(Epiderme=epiderme(), Derme=derme(), Gordura=gordura(), Musculo=musculo(x0['Musculo']), Osso=osso(x0['Osso']))


def parede(name, c, coat=0.15):
    """Parede de vaso: translúcida, úmida, com vasinhos da própria parede (vasa vasorum) bem sutis."""
    m, new = _new(name)
    if not new: return m
    g = _G(m); nz = g.noise(1800, 4); vv = g.voro(700, 'DISTANCE_TO_EDGE', vec=g.mapping((1, 1, 0.3)))
    col = g.mix(g.rng(nz.outputs['Fac'], 0.3, 0.7, 0.0, 0.18), c, tuple(min(1.0, k * 1.25 + 0.05) for k in c))
    col = g.mix(g.rng(vv.outputs['Distance'], 0.0, 0.02, 0.5, 0.0), col, (0.45, 0.03, 0.04))
    g.base(col, 0.32, 0.75, (0.003, 0.0009, 0.0007), sc=0.003, coat=coat * 2.5, coat_r=0.12, spec=0.35)
    g.l(g.bump(nz.outputs['Fac'], 0.25, 0.0002), g.b.inputs['Normal']); return m


def sangue(name, c):
    """Sangue dentro do vaso: vermelho vivo e úmido (arterial) ou vinho (venoso), com brilho molhado."""
    m, new = _new(name)
    if not new: return m
    g = _G(m); nz = g.noise(900, 3)
    col = g.mix(g.rng(nz.outputs['Fac'], 0.35, 0.7, 0.0, 0.25), c, tuple(min(1.0, k * 1.5) for k in c))
    g.base(col, 0.14, 0.35, (0.002, 0.0004, 0.0003), sc=0.003, coat=0.35, coat_r=0.08)
    return m


def nervo():
    """Nervo: branco-amarelado com fascículos em feixes ao longo do comprimento (cor fixa dos nervos)."""
    m, new = _new('NervoR')
    if not new: return m
    g = _G(m)
    fs = g.voro(2400, 'DISTANCE_TO_EDGE', vec=g.mapping((1, 1, 0.05)))
    bd = g.wave(5000, 'Z', 1.0, detail=2)
    col = g.mix(g.rng(fs.outputs['Distance'], 0.0, 0.05, 0.6, 0.0), (0.93, 0.82, 0.52), (0.78, 0.62, 0.36))
    col = g.mix(g.rng(bd.outputs['Fac'], 0.7, 1.0, 0.0, 0.15), col, (1.0, 0.95, 0.80))    # bandas de Fontana (ondinhas claras)
    g.base(col, 0.35, 0.5, (0.004, 0.003, 0.0015), coat=0.35, coat_r=0.15)
    g.l(g.bump(fs.outputs['Distance'], 0.4, 0.0002), g.b.inputs['Normal']); return m
