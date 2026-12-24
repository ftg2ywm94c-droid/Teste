# Base compartilhada (materiais, raio-X, tubo) — copiada do chiclete. 1 unidade = 1 cm.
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
G = {'XRC': -99.0, 'XRW': 4.0, 'XRA': 0.0, 'XALL': 0.0, 'HIDE': 0.0, 'ORG': 0.0, 'BFO': 1.0, 'ZCH': 157.5, 'CUTA': 1.0,
     'SXC': 0.0, 'SXW': 0.0, 'SXA': 0.0, 'SXALL': 0.0, 'VF1': 0.0, 'VF2': 0.0, 'HA': 0.0, 'LA': 0.0}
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
    nt.links.new(math_(nt, 'SUBTRACT', gval(nt, 'ZCH'), 0.6), ch.inputs['From Min']); nt.links.new(math_(nt, 'ADD', gval(nt, 'ZCH'), 0.6), ch.inputs['From Max']); ch.inputs['To Min'].default_value = 1.0; ch.inputs['To Max'].default_value = 0.0
    return math_(nt, 'MULTIPLY', k, ch.outputs['Result'])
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

