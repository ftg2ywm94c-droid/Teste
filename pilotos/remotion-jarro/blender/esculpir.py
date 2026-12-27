# Escultura do elenco de referência no Blender 5.2.6 LTS (piloto, caminho B liberado pelo Bruno em 26/12/2026).
# Só modelagem: gera public/modelos/<nome>.glb com cabeça esculpida, rosto em geometria (olhos, pálpebras, cílios,
# sobrancelhas, boca com dentes e língua) com shape keys por parâmetro do rig + 67 shape keys de preset
# (expressoes.json), cabelo em mechas, roupa com dobras, luvas com dedos (shape key punho), sapatos.
# Animação, câmera, expressão e render ficam no Remotion/Three.js.
# uso: blender -b --factory-startup --python blender/esculpir.py -- [nomes...]
# Coordenadas escritas no sistema do Three.js (x, y para cima, z para frente); convertidas para o Blender em mk().
import bpy, bmesh, json, math, sys, time
from math import sin, cos, pi, sqrt, atan2, exp
from pathlib import Path
from mathutils import Vector, Matrix, Quaternion

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'public' / 'modelos'
EXPR = json.load(open(ROOT / 'expressoes.json'))['expressoes']

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def mix(a, b, t): return a + (b - a) * t
def sstep(a, b, x):
    t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)
def rnd(s):
    x = sin(s * 127.1 + 311.7) * 43758.5453; return x - math.floor(x)

# ------------------------------------------------------------------------------------------------ cena / materiais
def limpar():
    bpy.ops.wm.read_factory_settings(use_empty=True)

MATS = {}
def mat(nome, cor, rough=0.55, metal=0.0, spec=0.5, sheen=0.0, coat=0.0):
    k = (nome, cor)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    c = cor.lstrip('#'); rgb = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in rgb]
    b.inputs['Base Color'].default_value = (*lin, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if coat: b.inputs['Coat Weight'].default_value = coat
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    MATS[k] = m
    return m

def bl(p): return (p[0], -p[2], p[1])          # Three (x,y,z) -> Blender (x,-z,y)

def mk(nome, verts, faces, material, parent=None, smooth=True):
    me = bpy.data.meshes.new(nome)
    me.from_pydata([bl(v) for v in verts], [], faces)
    me.validate()
    me.update()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    me.materials.append(material)
    if parent: ob.parent = parent
    return ob

def vazio(nome, parent=None, pos=(0, 0, 0)):
    ob = bpy.data.objects.new(nome, None)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = bl(pos)
    if parent: ob.parent = parent
    return ob

def grade(fn, nu, nv, fecha_u=False, tampa=False):
    """malha de grade (u em [0,1) ou [0,1], v em [0,1]); fn(u, v) -> (x, y, z)"""
    V, F = [], []
    cu = nu if fecha_u else nu + 1
    for j in range(nv + 1):
        for i in range(cu):
            V.append(fn(i / nu, j / nv))
    for j in range(nv):
        for i in range(nu):
            a = j * cu + i; b = j * cu + (i + 1) % cu if fecha_u else a + 1
            F.append((a, b, b + cu, a + cu))
    return V, F

def ellipsoid(c, r, nu=48, nv=32, rot=None, fn=None):
    def f(u, v):
        th, ph = v * pi, u * 2 * pi
        p = Vector((sin(th) * sin(ph) * r[0], cos(th) * r[1], sin(th) * cos(ph) * r[2]))
        if fn: p = fn(p, u, v)
        if rot: p = rot @ p
        return tuple(Vector(c) + p)
    V, F = grade(f, nu, nv, fecha_u=True)
    return V, F

def tubo(pts, raio, ring=12, achata=1.0, up=None, tampa=True):
    """tubo por pontos (Three coords); raio(t) -> r; achata = espessura/largura; up(i) -> vetor normal preferido"""
    P = [Vector(p) for p in pts]; L = len(P); V, F = [], []
    for i, p in enumerate(P):
        t = i / (L - 1)
        T = (P[min(L - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        n = up(i, p) if up else Vector((0, 0, 1))
        B = T.cross(n)
        if B.length < 1e-6: B = T.orthogonal()
        B.normalize(); N = B.cross(T).normalized()
        r = raio(t)
        for k in range(ring):
            a = k / ring * 2 * pi
            V.append(tuple(p + B * cos(a) * r + N * sin(a) * r * achata))
    for i in range(L - 1):
        for k in range(ring):
            a = i * ring + k; b = i * ring + (k + 1) % ring
            F.append((a, b, b + ring, a + ring))
    if tampa:
        for i, flip in ((0, True), (L - 1, False)):
            c = sum((Vector(V[i * ring + k]) for k in range(ring)), Vector()) / ring
            ci = len(V); V.append(tuple(c))
            for k in range(ring):
                a = i * ring + k; b = i * ring + (k + 1) % ring
                F.append((ci, a, b) if flip else (ci, b, a))
    return V, F

def lathe(perfil, seg=64, disp=None):
    """perfil [(r, y)...] de baixo para cima; disp(ph, y, r) -> dr"""
    V, F = [], []
    n = len(perfil)
    for j, (r, y) in enumerate(perfil):
        for i in range(seg):
            ph = i / seg * 2 * pi
            rr = r + (disp(ph, y, r) if disp and r > 1e-3 else 0)
            V.append((sin(ph) * rr, y, cos(ph) * rr))
    for j in range(n - 1):
        for i in range(seg):
            a = j * seg + i; b = j * seg + (i + 1) % seg
            F.append((a, a + seg, b + seg, b))
    return V, F

def resample(perfil, n=40):
    """reamostra um perfil (r,y) por Catmull-Rom para a superfície sair macia"""
    P = [Vector((r, y)) for r, y in perfil]; out = []
    for k in range(n + 1):
        s = k / n * (len(P) - 1); i = min(int(s), len(P) - 2); t = s - i
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        q = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
        out.append((max(q.x, 0.0), q.y))
    return out

def add_keys(ob, basis_fn, keys):
    """basis_fn: lista de vértices (Three) do basis; keys: {nome: lista de vértices}"""
    ob.shape_key_add(name='Basis', from_mix=False)
    for nome, verts in keys.items():
        k = ob.shape_key_add(name=nome, from_mix=False)
        for i, v in enumerate(verts): k.data[i].co = bl(v)

# ------------------------------------------------------------------------------------------------ cabeça e rosto
# unidades do rosto (as mesmas do shader do piloto): cabeça RX x RY x RZ; a largura 1,1 da folha já vem embutida
RX, RY, RZ = 0.638, 0.6, 0.52
def kq(y): return 1 + 0.06 * max(0, -y / RY) - 0.02 * max(0, y / RY)
def zf(x, y, off=0.0):
    k = kq(y); a = 1 - (x / (RX * k)) ** 2 - (y / RY) ** 2
    return RZ * k * sqrt(max(a, 0.0)) + off
HEAD_BVH = [None]
def zr(x, y, off=0.0):
    """superfície REAL da cabeça esculpida (raio na malha), para peças coladas no rosto perto do nariz/bochecha"""
    if HEAD_BVH[0] is None: return zf(x, y, off)
    hit = HEAD_BVH[0].ray_cast(Vector((x, y, 2.0)), Vector((0, 0, -1)))
    return (hit[0].z if hit[0] is not None else zf(x, y)) + off
def nrm_face(x, y):
    e = 1e-3
    p = Vector((x, y, zf(x, y)))
    dx = Vector((x + e, y, zf(x + e, y))) - p; dy = Vector((x, y + e, zf(x, y + e))) - p
    return dx.cross(dy).normalized()

EC = (0.19, -0.075)                         # centro dos olhos (±x, y)
ERX, ERY = 0.095, 0.112                     # semi-eixos do olho
def cabeca(nome, pele, parent):
    # esfera deformada: queixo largo, bochechas cheias, nariz, arco da sobrancelha e órbitas levemente fundas
    def f(p, u, v):
        x, y, z = p
        k = kq(y); x *= k; z *= k
        if z > 0:
            g = lambda cx, cy, s: exp(-((x - cx) ** 2 + (y - cy) ** 2) / (s * s))
            dz = 0.035 * (g(0.24, -0.22, 0.13) + g(-0.24, -0.22, 0.13))          # bochechas
            dz += 0.05 * g(0, -0.17, 0.05)                                      # nariz
            dz += 0.012 * (g(0.19, 0.075, 0.08) + g(-0.19, 0.075, 0.08))         # arco da sobrancelha
            dz -= 0.014 * (g(EC[0], EC[1], 0.085) + g(-EC[0], EC[1], 0.085))     # órbitas
            z += dz * sstep(0.0, 0.25, z)
        return Vector((x, y, z))
    V, F = ellipsoid((0, 0, 0), (RX, RY, RZ), 160, 120, fn=f)
    ob = mk(nome, V, F, mat('pele', pele, 0.5), parent)
    # relevo de expressão (shape keys da cabeça): bochecha sobe, testa franze (raiva), testa sobe (surpresa)
    def rel(kind):
        out = []
        for (x, y, z) in V:
            g = lambda cx, cy, s: exp(-((x - cx) ** 2 + (y - cy) ** 2) / (s * s))
            d = Vector((0, 0, 0))
            if z > 0.1:
                if kind == 'bochecha':
                    w = g(0.22, -0.2, 0.11) + g(-0.22, -0.2, 0.11)
                    d = Vector((0, 0.035, 0.03)) * w
                elif kind == 'franze':
                    # músculos da testa contraídos: dois montes acima das sobrancelhas internas, sulcos verticais
                    # entre eles e rugas horizontais na ponte do nariz (célula raiva da folha)
                    w = g(0.085, 0.07, 0.07) + g(-0.085, 0.07, 0.07)
                    d = Vector((-0.018 * (1 if x > 0 else -1), -0.012, 0.034)) * w
                    sulco = exp(-((abs(x) - 0.028) ** 2) / 0.00009) * exp(-((y - 0.06) ** 2) / 0.004)
                    ponte = exp(-(x * x) / 0.0025) * exp(-((y + 0.035) ** 2) / 0.0012) * (0.5 + 0.5 * cos((y + 0.035) * 140))
                    d -= Vector((0, 0, 0.016 * sulco + 0.008 * ponte))
                elif kind == 'testa':
                    # testa sobe com 3 rugas horizontais (surpresa, medo)
                    t = g(0, 0.2, 0.2)
                    rug = max(0.0, cos((y - 0.2) * 70)) ** 3 * exp(-(x * x) / 0.05) * sstep(0.1, 0.16, y) * (1 - sstep(0.32, 0.38, y))
                    d = Vector((0, 0.014, -0.004)) * t - Vector((0, 0, 0.007 * rug))
            out.append(tuple(Vector((x, y, z)) + d))
        return out
    add_keys(ob, None, {'rel_bochecha': rel('bochecha'), 'rel_franze': rel('franze'), 'rel_testa': rel('testa')})
    from mathutils.bvhtree import BVHTree
    HEAD_BVH[0] = BVHTree.FromPolygons([Vector(v) for v in V], F)
    return ob

# ---- parâmetros do rosto -> forma (mesmas fórmulas do shader do piloto, agora em geometria)
def lid_alpha(o):                       # ângulo da borda da pálpebra de cima (0 = topo, 180 = embaixo)
    return 18 + 160 * clamp((0.8 - o) / 0.75) ** 1.4

def olho_pt(s, a_lat, a_pol, esc=1.0, out=0.0, zesc=None):
    """ponto na casca do olho do lado s: a_pol 0 = topo, 180 = base; a_lat ângulo em volta (-90..90 de frente)"""
    th = math.radians(a_pol)
    cx = s * EC[0]; cy = EC[1]
    x = cx + sin(th) * sin(math.radians(a_lat)) * ERX * esc
    y = cy + cos(th) * ERY * esc
    zc = zf(cx, cy) - 0.035
    z = zc + sin(th) * cos(math.radians(a_lat)) * 0.068 * (zesc or esc) + out
    return (x, y, z)

def palpebra(s, alpha_fn, pele, parent, nome, inf=False):
    """pálpebra como casca sobre o olho: v vai do topo (0°) até a borda alpha; shape keys mudam alpha"""
    nu, nv = 28, 10
    def build(alpha, tilt=0.0, arco=0.0):
        V, F = [], []
        for j in range(nv + 1):
            for i in range(nu + 1):
                lat = -95 + 190 * i / nu
                lx = (i / nu) * 2 - 1
                a_edge = alpha + tilt * lx * s + arco * (1 - lx * lx)
                a = (a_edge * j / nv) if not inf else (180 - (180 - a_edge) * j / nv)
                V.append(olho_pt(s, lat, a, 1.075, 0.004, 1.42))
        for j in range(nv):
            for i in range(nu):
                a = j * (nu + 1) + i
                F.append((a, a + 1, a + nu + 2, a + nu + 1) if not inf else (a, a + nu + 1, a + nu + 2, a + 1))
        return V, F
    return build

def cilios(s, alpha, tilt=0.0, arco=0.0, inf=False):
    pts = []
    for i in range(25):
        lx = i / 24 * 2 - 1; lat = -92 + 184 * i / 24
        a = alpha + tilt * lx * s + arco * (1 - lx * lx)
        pts.append(olho_pt(s, lat, a, 1.09, 0.006, 1.46))
    # cílio curto no canto externo
    return pts

def sobr_pts(s, alt, ang, arch=0.0):
    hl = 0.115 - 0.018 * max(alt, 0)
    by = EC[1] + 0.175 + 0.058 * alt
    ta = math.tan(math.radians(ang)) * hl
    P0 = Vector((s * (EC[0] - hl), by + ta)); P2 = Vector((s * (EC[0] + hl), by - ta))
    ar = max(0.0, 0.024 + 0.026 * max(alt, 0) - 0.024 * sstep(0, 18, -ang)) + arch
    P1 = (P0 + P2) * 0.5 + Vector((0, 2 * ar))
    pts = []
    for k in range(17):
        t = k / 16
        q = (1 - t) ** 2 * P0 + 2 * (1 - t) * t * P1 + t * t * P2
        pts.append((q.x, q.y, zf(q.x, q.y, 0.012)))
    return pts

SOBR_ESP = [1.0]
def sobr_mesh(s, alt, ang, arch=0.0):
    pts = sobr_pts(s, alt, ang, arch)
    # afunilada: grossa no meio/dentro, fina na ponta de fora (s: dentro = perto do nariz)
    def r(t):
        tm = t if s > 0 else 1 - t      # tm 0 = lado de dentro
        return (0.016 + 0.014 * sin(pi * min(1, tm * 1.1 + 0.05)) ** 0.6 * (1 - 0.5 * tm)) * SOBR_ESP[0]
    up = lambda i, p: nrm_face(p[0], p[1])
    return tubo(pts, r, 10, 0.45, up)

MOUTH_Y = -0.325
def boca_forma(op, wid, cv, asym=0.0, wav=0.0, nu=40):
    """contorno superior/inferior da boca em função dos parâmetros (fórmula do shader)"""
    hw = (0.05 + 0.135 * wid) * 1.22
    oness = 1 - sstep(0.32, 0.5, wid)
    rect = sstep(0.55, 0.8, wid) * sstep(0.3, 0.7, op) * (1 - sstep(0.15, 0.55, cv))
    pw = mix(2.0, 5.0, rect)
    H = 0.30 * op
    tops, bots = [], []
    for i in range(nu + 1):
        xx = i / nu * 2 - 1
        yc = cv * 0.055 * (xx * xx - 1) + asym * (0.055 * sstep(-0.2, 1.0, xx) - 0.012) + wav * 0.013 * sin(xx * 9.42) * (1 - xx * xx)
        prof = max(0.0, 1 - abs(xx) ** pw) ** (1 / pw)
        top = yc + H * (0.06 + 0.5 * oness + 0.32 * rect - 0.06 * max(cv, 0)) * prof + 0.0045 * (0.5 + 0.5 * prof)
        bot = yc - H * prof - 0.0045 * (0.5 + 0.5 * prof)
        tops.append((xx * hw, MOUTH_Y + top)); bots.append((xx * hw, MOUTH_Y + bot))
    return tops, bots

def boca_meshes(op, wid, cv, asym=0.0, wav=0.0):
    """interior (vermelho escuro), dentes de cima, língua e lábios (anel), como grades sobre o rosto"""
    tops, bots = boca_forma(op, wid, cv, asym, wav)
    nu = len(tops) - 1; nv = 6
    def patch(fa, fb, off):
        V, F = [], []
        for j in range(nv + 1):
            t = j / nv
            for i in range(nu + 1):
                x = mix(fa[i][0], fb[i][0], t); y = mix(fa[i][1], fb[i][1], t)
                V.append((x, y, zr(x, y, off)))
        for j in range(nv):
            for i in range(nu):
                a = j * (nu + 1) + i
                F.append((a, a + 1, a + nu + 2, a + nu + 1))
        return V, F
    H = [t[1] - b[1] for t, b in zip(tops, bots)]
    inner = patch(bots, tops, 0.006)
    th = 0.17 * clamp((op - 0.25) / 0.2) * sstep(0.4, 0.7, wid)
    tt = [(t[0] * 0.9, t[1] - h * 0.04) for t, h in zip(tops, H)]
    teeth = patch([(t[0], t[1] - h * th) for t, h in zip(tt, H)], tt, 0.009)
    tg = 0.3 * clamp((op - 0.12) / 0.3)
    bb = [(b[0] * 0.62, b[1] + h * 0.05) for b, h in zip(bots, H)]
    tongue = patch(bb, [(b[0], b[1] + h * tg * (1 - 0.5 * (b[0] / max(abs(bb[0][0]), 1e-4)) ** 2)) for b, h in zip(bb, H)], 0.0075)
    # lábio: anel fino em volta (um tom mais quente), dá o relevo da boca fechada
    lip_o = [(x * 1.03 + (0.005 if x > 0 else -0.005), y + 0.0075) for x, y in tops]
    lip_b = [(x * 1.03 + (0.005 if x > 0 else -0.005), y - 0.0075) for x, y in bots]
    lipT = patch(tops, lip_o, 0.005); lipB = patch(lip_b, bots, 0.005)
    return inner, teeth, tongue, lipT, lipB

# --- shape keys por parâmetro: cada chave = forma no extremo do parâmetro (o resto no neutro)
NEU = dict(o=0.62, alt=0.0, ang=0.0, op=0.04, wid=0.5, cv=0.12, asym=0.0, wav=0.0)
PARAM_KEYS = {
    'olho_fecha':   dict(o=0.02),
    'olho_raiva':   dict(o=0.32, ang=-22),        # pálpebra inclinada (combina com sobr_raiva)
    'olho_feliz':   dict(o=0.04, cv=1.0),         # olho fechado em arco para cima (gargalhada)
    'sobr_sobe':    dict(alt=1.0),
    'sobr_desce':   dict(alt=-1.0),
    'sobr_raiva':   dict(ang=-22),
    'sobr_triste':  dict(ang=20),
    'boca_abre':    dict(op=1.0),
    'boca_larga':   dict(wid=1.0),
    'boca_estreita': dict(wid=0.0),
    'boca_sorri':   dict(cv=1.0),
    'boca_triste':  dict(cv=-1.0),
    'boca_assim':   dict(asym=1.0),
    'boca_ondula':  dict(wav=1.0),
}

def preset_params(nome):
    e = EXPR[nome]; L = e.get('leitura', 1.0)
    o = e['olho_abertura']; o = 0.5 + (o - 0.5) * L
    return dict(o=o, alt=e['sobrancelha_altura'] * L, ang=e['sobrancelha_angulo'] * L, op=e['boca_abertura'] * (L if L > 1 else 1),
                wid=e['boca_largura'], cv=e['boca_curva'] * L, asym=e.get('boca_assimetria', 0), wav=e.get('boca_ondulada', 0),
                basym=e.get('sobrancelha_assimetria', 0))

def preset_weights(pp, s=1):
    """pesos das chaves de parâmetro para um preset (mesma lógica usada em tempo real no Three.js: rigToKeys)"""
    o, alt, ang, op, wid, cv = pp['o'], pp['alt'], pp['ang'], pp['op'], pp['wid'], pp['cv']
    alt = alt + pp.get('basym', 0) * 0.45 * s; ang = ang - pp.get('basym', 0) * 6 * s
    cover = clamp((0.8 - o) / 0.75) ** 1.4
    happy = clamp((cv - 0.4) / 0.6) * clamp((0.2 - o) / 0.1)
    angry = clamp(-ang / 22)
    w = {
        'olho_fecha': cover * (1 - happy) * (1 - 0.6 * angry),
        'olho_raiva': clamp((-ang - 8) / 14) * clamp((0.6 - o) / 0.3) * (1 - happy),
        'olho_feliz': happy,
        'sobr_sobe': clamp(alt), 'sobr_desce': clamp(-alt),
        'sobr_raiva': clamp(-ang / 22), 'sobr_triste': clamp(ang / 20),
        'boca_abre': clamp((op - 0.04) / 0.96),
        'boca_larga': clamp((wid - 0.5) / 0.5), 'boca_estreita': clamp((0.5 - wid) / 0.5),
        'boca_sorri': clamp((cv - 0.12) / 0.88), 'boca_triste': clamp((0.12 - cv) / 1.12),
        'boca_assim': clamp(pp['asym']), 'boca_ondula': clamp(pp['wav']),
    }
    return w

def forma(par, s=1):
    """devolve todas as geometrias do rosto para um conjunto de parâmetros"""
    p = dict(NEU); p.update(par)
    alpha = lid_alpha(p['o'])
    tilt = -0.9 * p['ang'] * clamp((0.6 - p['o']) / 0.3) if p['ang'] < 0 else 0.6 * p['ang'] * clamp((0.6 - p['o']) / 0.3)
    happy = clamp((p['cv'] - 0.4) / 0.6) * clamp((0.2 - p['o']) / 0.1)
    arco_sup = -30 * happy
    alpha_inf = mix(176, 100, happy)
    alpha = mix(alpha, 182, happy)
    return dict(happy=happy, alpha=alpha, tilt=tilt, arco=arco_sup, alpha_inf=alpha_inf, arco_inf=-30 * happy,
                sob=(p['alt'], p['ang']), boca=(p['op'], p['wid'], p['cv'], p['asym'], p['wav']))

def rosto(nome, ficha, head):
    pele = ficha['pele']
    pl = mat('pele', pele, 0.5)
    olhoB = mat('esclera', '#fbf8f3', 0.18, coat=0.6)
    irisM = mat('iris', ficha.get('iris', '#4a2a14'), 0.25, coat=0.8)
    pupM = mat('pupila', '#120c0a', 0.2, coat=0.8)
    brilho = mat('brilho', '#ffffff', 0.1)
    cil = mat('cilio', '#1a120e', 0.35)
    sobM = mat('sobrancelha', ficha['sobrancelha'], 0.5, sheen=0.3)
    bocaM = mat('boca_interior', '#4a1416', 0.6)
    dentM = mat('dentes', '#ffffff', 0.2, coat=0.5)
    lingM = mat('lingua', '#e0707c', 0.45)
    labM = mat('labio', ficha.get('labio', '#7a3a30'), 0.45)
    objs = []
    for s, lado in ((-1, 'D'), (1, 'E')):
        cx, cy = s * EC[0], EC[1]
        g = vazio('olho_' + lado, head, (cx, cy, zf(cx, cy) - 0.035))
        V, F = ellipsoid((0, 0, 0), (ERX, ERY, 0.068), 32, 24)
        mk('esclera_' + lado, V, F, olhoB, g)
        # íris/pupila/brilho em grupo próprio (o olhar move este grupo no Three.js)
        gi = vazio('iris_' + lado, g, (0, 0, 0))
        V, F = ellipsoid((0, -0.004, 0.058), (0.072, 0.082, 0.016), 28, 16)
        mk('irisM_' + lado, V, F, irisM, gi)
        V, F = ellipsoid((0, -0.004, 0.071), (0.036, 0.042, 0.008), 20, 12)
        mk('pupila_' + lado, V, F, pupM, gi)
        V, F = ellipsoid((0.026, 0.03, 0.078), (0.019, 0.021, 0.006), 12, 8)
        mk('brilho1_' + lado, V, F, brilho, gi)
        V, F = ellipsoid((-0.022, -0.03, 0.077), (0.009, 0.01, 0.004), 10, 6)
        mk('brilho2_' + lado, V, F, brilho, gi)
    # pálpebras, cílios, sobrancelhas e boca com shape keys (parâmetro + preset)
    def gerar(par):
        fm = forma(par)
        out = {}
        ba = par.get('basym', 0.0)
        for s, lado in ((-1, 'D'), (1, 'E')):
            # assimetria por lado: a sobrancelha que sobe abre mais aquele olho (deboche, desprezo, pensando)
            ps = dict(par); ps['alt'] = par.get('alt', 0.0) + ba * 0.45 * s; ps['ang'] = par.get('ang', 0.0) - ba * 6 * s
            ps['o'] = par.get('o', NEU['o']) + ba * 0.06 * s
            fm = forma(ps)
            hp = fm['happy']
            out['palpS_' + lado] = palpebra(s, None, pele, head, '')(fm['alpha'], fm['tilt'], fm['arco'])
            out['palpI_' + lado] = palpebra(s, None, pele, head, '', inf=True)(fm['alpha_inf'], 0, fm['arco_inf'])
            # cílio: segue a borda da pálpebra de cima; no olho feliz vira o arco ∩ da pálpebra de baixo
            cs_a = cilios(s, fm['alpha'], fm['tilt'], fm['arco']); cs_b = cilios(s, fm['alpha_inf'] - 4, 0, fm['arco_inf'])
            cs = [tuple(mix(a_, b_, hp) for a_, b_ in zip(pa, pb)) for pa, pb in zip(cs_a, cs_b)]
            out['cilio_' + lado] = tubo(cs, lambda t: (0.011 + 0.004 * hp) * (0.55 + 0.45 * sin(pi * t)) + 0.005 * t * (1 if s > 0 else 0) + 0.005 * (1 - t) * (1 if s < 0 else 0), 8, 0.6,
                                        lambda i, p: Vector((0, 1, 0.3)).normalized())
            out['sobr_' + lado] = sobr_mesh(s, *fm['sob'])
        fm = forma(par)
        inner, teeth, tongue, lipT, lipB = boca_meshes(*fm['boca'])
        out['boca'] = inner; out['dentes'] = teeth; out['lingua'] = tongue; out['labioS'] = lipT; out['labioI'] = lipB
        return out
    base = gerar({})
    keysets = {k: {} for k in base}
    for kn, par in PARAM_KEYS.items():
        g = gerar(par)
        for k in base: keysets[k][kn] = g[k][0]
    for pn in EXPR:
        pp = preset_params(pn)
        g = gerar(dict(o=pp['o'], alt=pp['alt'], ang=pp['ang'], op=pp['op'], wid=pp['wid'], cv=pp['cv'], asym=pp['asym'], wav=pp['wav'], basym=pp['basym']))
        for k in base: keysets[k]['expr_' + pn] = g[k][0]
    mats = {'palpS': pl, 'palpI': pl, 'cilio': cil, 'sobr': sobM, 'boca': bocaM, 'dentes': dentM, 'lingua': lingM, 'labioS': labM, 'labioI': labM}
    for k, (V, F) in base.items():
        ob = mk(k, V, F, mats[k.split('_')[0]], head)
        add_keys(ob, None, keysets[k])
        objs.append(ob)
    return objs

# ------------------------------------------------------------------------------------------------ cabelo em mechas
def dirv(th, ph): return Vector((sin(th) * sin(ph), cos(th), sin(th) * cos(ph)))
def on_head(d, lift): return Vector((d.x * RX * kq(d.y * RY), d.y * RY, d.z * RZ * kq(d.y * RY))) * (1 + lift)
def slerp(a, b, t):
    c = clamp(a.dot(b), -1, 1); w = math.acos(c)
    if w < 1e-4: return a.copy()
    return (a * sin((1 - t) * w) + b * sin(t * w)) / sin(w)

def mecha_pts(m):
    A, B = dirv(*m['a']), dirv(*m['b']); pts = []
    N = 18
    for i in range(N + 1):
        t = i / N
        d = slerp(A, B, t)
        if m.get('curva'):
            side = A.cross(B).normalized(); d = (d + side * m['curva'] * sin(pi * t)).normalized()
        lift = m.get('base', 0.025) + m.get('vol', 0.08) * sin(pi * min(1, t * 1.15)) ** 0.8 + m.get('ponta', 0) * t * t
        pts.append(on_head(d, lift))
    if m.get('queda'):
        last = pts[-1].copy(); out = Vector((last.x, 0, last.z)).normalized()
        for i in range(1, 15):
            t = i / 14
            pts.append(last + Vector((0, -m['queda'] * t, 0)) + out * (0.06 * sin(t * pi) + m.get('onda', 0) * sin(t * 9 + m.get('fase', 0))))
    return pts

def mechas_mesh(lista):
    V, F = [], []
    for m in lista:
        pts = mecha_pts(m)
        w0, h0 = m.get('w', 0.08), m.get('h', 0.035)
        def up(i, p):
            n = Vector((p.x / RX, p.y / RY, p.z / RZ)).normalized()
            return Vector((p.x, 0, p.z)).normalized() if p.y < -0.2 * RY else n
        def r(t): return w0 * ((1 - t) ** 0.55 * 0.9 + 0.1) * min(1, 0.6 + t * 4)
        v, f = tubo([tuple(p) for p in pts], r, 10, h0 / w0, up)
        o = len(V); V += v; F += [tuple(x + o for x in q) for q in f]
    return V, F

def risca_lateral(ph0=-0.55, n=20, frente=0.98, nuca=2.25, vol=0.07, w=0.15, h=0.05, franja=0.25, seed=1, lado=1.62):
    L = []; s = -1 if ph0 < 0 else 1
    for i in range(n):
        u = i / (n - 1); j = rnd(seed + i)
        th0 = mix(frente - 0.1, -0.7, u)
        a = [max(0.05, th0), ph0] if th0 >= 0 else [max(0.05, -th0), ph0 + pi]
        thE = mix(frente + 0.08, nuca, u * u); phE = -s * mix(0.3 + franja, 2.5, u) + (j - 0.5) * 0.15
        L.append(dict(a=a, b=[thE, phE], w=w * (0.85 + 0.3 * j), h=h, vol=vol * (1.15 - 0.45 * u), curva=0.04 * (j - 0.5), base=0.03))
        if u > 0.06:
            L.append(dict(a=a, b=[mix(lado, nuca, u), s * mix(1.3, 2.75, u) + (j - 0.5) * 0.12], w=w * 0.85, h=h, vol=vol * 0.55))
    for i in range(10):
        j = rnd(seed * 3 + i); ph = pi + (i - 4.5) * 0.3
        L.append(dict(a=[0.5, ph], b=[nuca + 0.05, ph + (j - 0.5) * 0.2], w=w, h=h, vol=vol * 0.45))
    return L

def topete(n=14, vol=0.22, w=0.15, h=0.055, seed=2):
    L = []
    for i in range(n):
        u = i / (n - 1); j = rnd(seed + i); ph = mix(-1.25, 1.25, u)
        L.append(dict(a=[0.98 + 0.1 * abs(ph), ph * 0.8], b=[mix(2.0, 2.2, j), pi - ph * 0.7], w=w, h=h, vol=vol * (1 - 0.5 * abs(ph) / 1.25), base=0.03))
    for s in (-1, 1):
        for i in range(6):
            L.append(dict(a=[0.95 + i * 0.12, s * 1.15], b=[1.55 + i * 0.12, s * (1.8 + i * 0.2)], w=w * 0.9, h=h, vol=0.04, base=0.025))
    L.append(dict(a=[0.55, 0.35], b=[1.2, -0.2], w=w * 0.75, h=h, vol=0.16, curva=0.08))
    return L

def baguncado(n=38, vol=0.12, w=0.085, h=0.04, seed=5):
    L = []
    for i in range(n):
        j, k = rnd(seed + i), rnd(seed * 7 + i)
        th = mix(0.1, 1.25, sqrt(j)); ph = k * 2 * pi
        front = cos(ph) > 0.3
        L.append(dict(a=[th, ph], b=[min(1.02 if front else 1.95, th + 0.45 + 0.2 * rnd(i + 9)), ph + (rnd(i + 3) - 0.5) * 0.9], w=w, h=h, vol=vol, ponta=0.1 * rnd(i + 21)))
    L += risca_lateral(ph0=0.5, n=10, vol=0.08, w=w, h=h, seed=seed + 40)
    return L

def longo(ph0=0.45, n=22, queda=1.15, onda=0.035, w=0.17, h=0.055, seed=7):
    L = risca_lateral(ph0=ph0, n=16, vol=0.11, w=w, h=h, frente=1.05, nuca=1.9, franja=0.35, seed=seed)
    for i in range(n):
        u = i / (n - 1); j = rnd(seed + i); ph = mix(-2.95, 2.95, u)
        if abs(ph) < 0.95: continue
        L.append(dict(a=[0.35, ph0 + (0.3 if ph > 0 else -0.3)], b=[1.95, ph], w=w, h=h, vol=0.1, queda=queda * (0.85 + 0.3 * j), onda=onda, fase=j * 6))
    return L

def coque(n=26, w=0.08, h=0.035):
    L = []
    for i in range(n):
        u = i / (n - 1); ph = mix(-2.7, 2.7, u)
        L.append(dict(a=[mix(1.15, 1.95, abs(ph) / 2.7), ph], b=[0.45, pi], w=w, h=h, vol=0.07))
    return L

def cabelo(ficha, head):
    c = ficha['cabelo']
    estilo = c['estilo']; cor = c['cor']
    m = mat('cabelo', cor, 0.34, coat=0.25)
    base = mat('cabelo_base', '#%02x%02x%02x' % tuple(int(int(cor[i:i + 2], 16) * 0.7) for i in (1, 3, 5)), 0.45)
    # casca de base (cobre o couro, um tom mais escura)
    def f(p, u, v):
        d = p.normalized() if p.length > 0 else p
        th = math.acos(clamp(d.y, -1, 1)); ph = atan2(d.x, d.z)
        lim = c.get('linha', lambda ph: 1.0)(ph)
        t = sstep(lim + 0.05, lim - 0.05, th)
        q = on_head(d, 0.035 * t - 0.03 * (1 - t))
        return q
    V, F = ellipsoid((0, 0, 0), (1, 1, 1), 96, 64, fn=f)
    mk('cabelo_base', V, F, base, head)
    lista = {'risca': risca_lateral, 'topete': topete, 'baguncado': baguncado, 'longo': longo, 'coque': coque}[estilo](**c.get('args', {}))
    V, F = mechas_mesh(lista)
    mk('cabelo', V, F, m, head)
    if estilo == 'coque':
        cq = []
        for i in range(10):
            a = i / 10 * 2 * pi
            cq.append(dict(a=[0.35, a], b=[0.36, a + 2.4], w=0.07, h=0.05, vol=0.0, base=0.0))
        g = vazio('coque', head, (0, 0.62, -0.22))
        V, F = ellipsoid((0, 0, 0), (0.2, 0.17, 0.19), 40, 24, fn=lambda p, u, v: p * (1 + 0.06 * sin(u * 2 * pi * 7 + v * 9)))
        mk('coque_m', V, F, m, g)

# ------------------------------------------------------------------------------------------------ mãos, sapatos
def luva(nome, cor, parent, polegar=True):
    """luva de desenho animado: palma + 4 dedos gordinhos + polegar; eixo +y = sentido do antebraço, palma para +z.
    shape key 'punho' fecha os dedos."""
    m = mat('luva', cor, 0.28, coat=0.5)
    def build(f):
        V, F = ellipsoid((0, 0.05, 0), (0.07, 0.075, 0.04), 24, 16)
        for i, x in enumerate((-0.042, -0.014, 0.014, 0.042)):
            L = 0.075 - 0.012 * abs(i - 1.5)
            pts = []
            for k in range(8):
                t = k / 7; a = f * 1.9 * t
                pts.append((x, 0.11 + L * (sin(a) / max(a, 1e-3) if a > 1e-3 else 1) * t * 1.0 - 0.0, 0.005 + (L * (1 - cos(a)) / max(f * 1.9, 1e-3)) * (t if f > 0 else 0)))
            # curvatura do dedo: arco que fecha para +z (palma)
            pts = []
            for k in range(8):
                t = k / 7; ang = f * 2.2 * t
                y = 0.1 + sum(L / 7 * cos(f * 2.2 * (q / 7)) for q in range(k)); z = 0.003 + sum(L / 7 * sin(f * 2.2 * (q / 7)) for q in range(k))
                pts.append((x, y, z))
            v, ff = tubo(pts, lambda t: 0.016 * (1 - 0.1 * t) * (1 if t < 0.92 else 0.7), 10)
            o = len(V); V += v; F += [tuple(a + o for a in q) for q in ff]
        if polegar:
            pts = [(0.06, 0.04, 0.01), (0.085, 0.07, 0.03 + 0.03 * f), (0.08 - 0.03 * f, 0.1, 0.045 + 0.02 * f)]
            v, ff = tubo(pts, lambda t: 0.019 * (1 - 0.15 * t), 10)
            o = len(V); V += v; F += [tuple(a + o for a in q) for q in ff]
        return V, F
    V, F = build(0.0)
    ob = mk(nome, V, F, m, parent)
    add_keys(ob, None, {'punho': build(1.0)[0]})
    return ob

def sapato(nome, cor, parent, tam=(0.12, 0.08, 0.17)):
    m = mat('sapato', cor, 0.25, coat=0.6)
    V, F = ellipsoid((0, tam[1], 0.04), tam, 32, 20, fn=lambda p, u, v: Vector((p.x, max(p.y, -tam[1] * 0.75), p.z)))
    return mk(nome, V, F, m, parent)

# ------------------------------------------------------------------------------------------------ fichas (roupa)
def feijao_rafael(root):
    pano = mat('feijao', '#f4efe7', 0.6, sheen=0.4)
    perfil = resample([(0.0, -0.1), (0.22, -0.085), (0.36, 0.0), (0.43, 0.17), (0.445, 0.33), (0.415, 0.55), (0.345, 0.75), (0.22, 0.9), (0.0, 0.97)], 48)
    # vincos leves de tecido + costura lateral afundada
    def disp(ph, y, r):
        seam = -0.01 * exp(-((abs(sin(ph)) - 1) ** 2) / 0.0006)
        wr = 0.004 * sin(ph * 9 + y * 6) * sstep(0.0, 0.2, y) * (1 - sstep(0.6, 0.9, y))
        bel = 0.006 * sin(ph * 5 + 1.3) * exp(-((y - 0.05) ** 2) / 0.01)
        return seam + wr + bel
    V, F = lathe(perfil, 96, disp)
    mk('tronco', V, F, pano, root)
    # costura (pesponto) em relevo
    pm = mat('costura', '#ddd3c4', 0.6)
    for s in (-1, 1):
        pts = [(s * 0.43, 0.13, 0.0), (s * 0.447, 0.33, 0.0), (s * 0.418, 0.55, 0.0), (s * 0.35, 0.74, 0.0), (s * 0.24, 0.88, 0.0)]
        V, F = tubo(pts, lambda t: 0.006, 8)
        mk('costura_' + ('D' if s < 0 else 'E'), V, F, pm, root)
    # gravata-borboleta vermelha com nó de centro dourado (pedido do Bruno)
    vm = mat('laco', '#c8161e', 0.35, coat=0.3)
    for s in (-1, 1):
        V, F = ellipsoid((s * 0.075, 0.8, 0.31), (0.075, 0.05, 0.035), 24, 14,
                         fn=lambda p, u, v, s=s: Vector((p.x, p.y * (0.55 + 0.45 * clamp(abs(p.x) / 0.075 + (0.3 if p.x * s > 0 else 0))), p.z)))
        mk('laco_' + ('D' if s < 0 else 'E'), V, F, vm, root)
    V, F = ellipsoid((0, 0.8, 0.335), (0.028, 0.032, 0.022), 16, 10)
    mk('laco_no', V, F, mat('ouro', '#d4a33a', 0.3, metal=0.6), root)

# ---- peças de roupa (locais ao quadril, y = 0 no quadril; unidades do kit, escaladas por k no Three.js)
from mathutils import noise as _noise
def r_perfil(perfil, y):
    if y <= perfil[1][1]: return perfil[1][0] + 0.12 * (perfil[1][1] - y)      # abaixo do tronco: cai reto, abrindo um pouco
    for i in range(1, len(perfil)):
        if y <= perfil[i][1]:
            (r0, y0), (r1, y1) = perfil[i - 1], perfil[i]
            return r0 + (r1 - r0) * (y - y0) / max(y1 - y0, 1e-6)
    return perfil[-1][0]

def dobras(n=7, amp=0.012, y_ini=None, y_fim=None, micro=0.004, barra=0.0, seed=0.0):
    """caimento: vincos verticais (n por volta) que crescem para baixo + micro-rugas de tecido + onda na barra"""
    def d(ph, y, r):
        t = 1.0 if y_ini is None else sstep(y_ini, y_fim, y)
        v = amp * t * (sin(ph * n + 1.7 * sin(ph * 3 + y * 4) + seed) * 0.8 + 0.2 * sin(ph * n * 2.3 + y * 9))
        v += micro * _noise.noise(Vector((sin(ph) * 3, y * 7, cos(ph) * 3 + seed)))
        return v
    return d

def roupa_tronco(root, nome, cor, perfil, disp=None, rough=0.75, sheen=0.5):
    V, F = lathe(resample(perfil, 44), 96, disp or dobras())
    return mk(nome, V, F, mat(nome, cor, rough, sheen=sheen), root)

def peca_tubo(root, nome, cor, pts, r, achata=1.0, rough=0.6, metal=0.0, ring=12, matnome=None):
    V, F = tubo(pts, (r if callable(r) else (lambda t: r)), ring, achata)
    return mk(nome, V, F, mat(matnome or nome, cor, rough, metal=metal), root)

def placa(root, nome, cor, perfil, ang0, ang1, y0, y1, off=0.012, esp=0.012, larg=None, rough=0.7, disp=None, sheen=0.4):
    """painel que veste o tronco (frente de camisa, avental, lapela): ângulos em rad (0 = frente);
    larg(y) -> fator de largura (para lapela em V); disp(u, y) -> afastamento extra"""
    nu, nv = 24, 24; V, F = [], []
    for side in (0, 1):
        for j in range(nv + 1):
            y = mix(y0, y1, j / nv); lf = larg(y) if larg else 1.0
            for i in range(nu + 1):
                u = i / nu; ph = mix(ang0, ang1, u)
                c = (ang0 + ang1) / 2; ph = c + (ph - c) * lf
                r = r_perfil(perfil, y) + off + (esp if side else 0) + (disp(u, y) if disp else 0)
                V.append((sin(ph) * r, y, cos(ph) * r))
    o = (nu + 1) * (nv + 1)
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            F.append((a, a + nu + 1, a + nu + 2, a + 1)); F.append((o + a, o + a + 1, o + a + nu + 2, o + a + nu + 1))
    for j in range(nv):                                     # bordas
        for i in (0, nu):
            a = j * (nu + 1) + i; b = a + nu + 1
            F.append((a, b, o + b, o + a))
    for i in range(nu):
        for j in (0, nv):
            a = j * (nu + 1) + i
            F.append((a, a + 1, o + a + 1, o + a))
    return mk(nome, V, F, mat(nome, cor, rough, sheen=sheen), root)

def saia(root, nome, cor, y_top, comp, r_top, abre, n=9, amp=0.05, rough=0.75):
    perfil = [(r_top, y_top), (r_top * 1.02, y_top - 0.06), (mix(r_top, abre, 0.55), y_top - comp * 0.5), (abre, y_top - comp), (abre * 0.97, y_top - comp - 0.02), (0.0, y_top - comp - 0.02)]
    perfil = list(reversed(perfil))
    V, F = lathe(resample(perfil, 30), 128, dobras(n, amp, y_ini=y_top - 0.05, y_fim=y_top - comp, micro=0.005))
    # inverte para o perfil de cima para baixo
    return mk(nome, V, F, mat(nome, cor, rough, sheen=0.5), root)

# ---- extras de cabeça (unidades do rosto)
def bigode(head, cor):
    m = mat('bigode', cor, 0.6, sheen=0.4)
    for s in (-1, 1):
        for k in range(5):
            y0 = -0.205 + 0.008 * k; x0 = s * 0.02
            pts = [(x0, y0, zf(x0, y0, 0.02)), (s * 0.08, y0 - 0.005 + 0.01 * k / 4, zf(s * 0.08, y0, 0.03)), (s * 0.15, y0 - 0.03, zf(s * 0.15, y0 - 0.03, 0.02)), (s * 0.19, y0 - 0.07, zf(s * 0.19, y0 - 0.07, 0.008))]
            V, F = tubo(pts, lambda t: 0.032 * (1 - t) ** 0.7 + 0.006, 10, 0.75, lambda i, p: nrm_face(p[0], p[1]))
            mk('bigode_%d_%d' % (s, k), V, F, m, head)

def oculos(head, cor):
    m = mat('oculos', cor, 0.3, metal=0.4)
    for s in (-1, 1):
        cx, cy = s * EC[0], EC[1]; z = zf(cx, cy) + 0.05
        pts = [(cx + cos(a) * 0.12, cy + sin(a) * 0.125, z - 0.015 * (cos(a) * s) ** 2) for a in [i / 40 * 2 * pi for i in range(41)]]
        V, F = tubo(pts, lambda t: 0.011, 8, 1.0, tampa=False)
        mk('aro_' + str(s), V, F, m, head)
        pts = [(s * 0.31, cy + 0.03, z - 0.03), (s * 0.55, cy + 0.04, zf(0.55, 0.0) - 0.05), (s * 0.6, cy, -0.15)]
        V, F = tubo(pts, lambda t: 0.009, 8)
        mk('haste_' + str(s), V, F, m, head)
    pts = [(-0.07, EC[1] + 0.02, zf(0.07, EC[1]) + 0.05), (0, EC[1] + 0.04, zf(0, EC[1]) + 0.045), (0.07, EC[1] + 0.02, zf(0.07, EC[1]) + 0.05)]
    V, F = tubo(pts, lambda t: 0.01, 8)
    mk('ponte', V, F, m, head)

def bone(head, cor):
    m = mat('bone', cor, 0.6, sheen=0.3)
    V, F = ellipsoid((0, 0.06, -0.01), (RX * 1.07, RY * 0.98, RZ * 1.1), 64, 40, fn=lambda p, u, v: Vector((p.x, max(p.y, 0.05 * RY) + 0.0, p.z)))
    mk('bone_copa', V, F, m, head)
    # aba curva para a frente
    nu, nv = 32, 8; V, F = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            a = mix(-1.0, 1.0, i / nu); r = mix(RZ * 1.05, RZ * 1.05 + 0.32, j / nv) * (1 - 0.25 * (a ** 2) * (j / nv))
            V.append((sin(a) * r * 1.15, 0.1 - 0.06 * (j / nv) ** 2 - 0.03 * a * a * j / nv, cos(a) * r))
    for j in range(nv):
        for i in range(nu):
            q = j * (nu + 1) + i; F.append((q, q + 1, q + nu + 2, q + nu + 1))
    ob = mk('bone_aba', V, F, m, head)
    sol = ob.modifiers.new('esp', 'SOLIDIFY'); sol.thickness = 0.025
    V, F = ellipsoid((0, RY * 1.02, 0), (0.04, 0.025, 0.04), 12, 8); mk('bone_botao', V, F, m, head)

def quepe(head, cor, aba, emblema):
    m = mat('quepe', cor, 0.55, sheen=0.3)
    V, F = lathe(resample([(0.0, 0.18), (RX * 0.98, 0.2), (RX * 1.12, 0.42), (RX * 1.15, 0.6), (RX * 1.05, 0.68), (0.0, 0.7)], 24), 64)
    ob = mk('quepe', V, F, m, head); ob.rotation_euler = (0.12, 0, 0)
    V, F = lathe(resample([(RX * 0.97, 0.16), (RX * 1.01, 0.26), (RX * 0.99, 0.27)], 8), 64); mk('quepe_faixa', V, F, mat('quepe_faixa', aba, 0.4), head)
    nu, nv = 32, 6; V, F = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            a = mix(-1.0, 1.0, i / nu); r = mix(RZ * 1.0, RZ * 1.0 + 0.26, j / nv) * (1 - 0.3 * a * a * j / nv)
            V.append((sin(a) * r * 1.2, 0.17 - 0.07 * (j / nv) ** 1.5, cos(a) * r))
    for j in range(nv):
        for i in range(nu):
            q = j * (nu + 1) + i; F.append((q, q + 1, q + nu + 2, q + nu + 1))
    ob = mk('quepe_aba', V, F, mat('quepe_aba', aba, 0.2, coat=0.6), head)
    sol = ob.modifiers.new('esp', 'SOLIDIFY'); sol.thickness = 0.02
    V, F = ellipsoid((0, 0.45, RZ * 1.12 + 0.03), (0.075, 0.06, 0.02), 16, 10, fn=lambda p, u, v: p * (1 + 0.15 * sin(u * 2 * pi * 5)))
    mk('quepe_emblema', V, F, mat('ouro', emblema, 0.3, metal=0.7), head)

# ---- troncos de cada personagem
def tronco_rival(root):
    mag = '#9c1c5a'
    perfil = [(0.0, -0.3), (0.35, -0.28), (0.345, -0.1), (0.32, 0.1), (0.33, 0.4), (0.315, 0.62), (0.27, 0.78), (0.16, 0.86), (0.0, 0.9)]
    roupa_tronco(root, 'tunica', mag, perfil, dobras(8, 0.016, micro=0.005))
    # transpasse da túnica (borda sobreposta em relevo) da gola ao quadril
    pts = [(-0.17, 0.83, 0.2), (-0.06, 0.62, 0.33), (0.1, 0.36, 0.35), (0.2, 0.1, 0.33), (0.25, -0.26, 0.3)]
    peca_tubo(root, 'transpasse', '#87164c', pts, 0.026, 0.45)
    # faixa dourada larga na diagonal (ombro direito -> quadril esquerdo)
    pts = [(-0.27, 0.8, 0.0), (-0.24, 0.74, 0.22), (-0.06, 0.52, 0.355), (0.14, 0.26, 0.355), (0.3, 0.06, 0.2), (0.33, 0.02, 0.0)]
    peca_tubo(root, 'faixa', '#c99430', pts, lambda t: 0.06, 0.28, 0.35, 0.5)
    # cinto, nó e pontas
    ring = [(sin(a) * 0.345, 0.02 + 0.01 * sin(a * 3), cos(a) * 0.345) for a in [i / 48 * 2 * pi for i in range(49)]]
    peca_tubo(root, 'cinto', '#c99430', ring, 0.045, 0.45, 0.35, 0.5, matnome='faixa')
    V, F = ellipsoid((0.17, 0.02, 0.33), (0.07, 0.06, 0.05), 20, 12, fn=lambda p, u, v: p * (1 + 0.1 * sin(u * 2 * pi * 4)))
    mk('no', V, F, mat('faixa', '#c99430', 0.35, metal=0.5), root)
    for dx, L in ((0.0, 0.32), (0.06, 0.26)):
        pts = [(0.18 + dx, 0.0, 0.35), (0.2 + dx * 1.3, -0.12, 0.37), (0.19 + dx * 1.5, -L, 0.36)]
        peca_tubo(root, 'ponta%d' % int(dx * 100), '#c99430', pts, lambda t: 0.04 * (1 - 0.3 * t), 0.3, 0.35, 0.5, matnome='faixa')

def tronco_prefeito(root):
    terno = '#262832'
    perfil = [(0.0, -0.18), (0.34, -0.16), (0.36, 0.05), (0.37, 0.4), (0.35, 0.62), (0.3, 0.78), (0.17, 0.87), (0.0, 0.9)]
    roupa_tronco(root, 'paleto', terno, perfil, dobras(6, 0.01, micro=0.003), 0.65)
    placa(root, 'camisa', '#f4f1ec', perfil, -0.32, 0.32, 0.5, 0.86, 0.004, 0.006, larg=lambda y: sstep(0.45, 0.86, y) * 0.9 + 0.1)
    peca_tubo(root, 'gravata', '#b81c24', [(0, 0.82, 0.29), (0, 0.7, 0.35), (0, 0.5, 0.375), (0, 0.42, 0.38)], lambda t: 0.032 + 0.018 * t, 0.35, 0.45)
    V, F = ellipsoid((0, 0.815, 0.3), (0.035, 0.03, 0.025), 12, 8); mk('no_gravata', V, F, mat('gravata', '#b81c24', 0.45), root)
    for s in (-1, 1):   # lapelas
        placa(root, 'lapela_%d' % s, '#1d1f28', perfil, s * 0.05, s * 0.5, 0.42, 0.84, 0.018, 0.012, larg=lambda y: 0.3 + 0.7 * sstep(0.42, 0.75, y))
    for y in (0.3, 0.16):
        V, F = ellipsoid((0.06, y, 0.38), (0.022, 0.022, 0.01), 12, 8); mk('botao_%d' % int(y * 100), V, F, mat('botao', '#111216', 0.3), root)
    V, F = ellipsoid((-0.2, 0.62, 0.315), (0.06, 0.012, 0.03), 12, 6); mk('lenco', V, F, mat('camisa', '#f4f1ec', 0.7), root)

def tronco_bruno(root):
    mol = '#5c6d86'
    perfil = [(0.0, -0.14), (0.35, -0.12), (0.38, 0.08), (0.385, 0.4), (0.36, 0.62), (0.3, 0.78), (0.18, 0.86), (0.0, 0.9)]
    roupa_tronco(root, 'moletom', mol, perfil, dobras(9, 0.014, micro=0.006), 0.85, 0.6)
    ring = [(sin(a) * 0.36, -0.1, cos(a) * 0.36) for a in [i / 48 * 2 * pi for i in range(49)]]
    peca_tubo(root, 'barra', '#53627a', ring, 0.035, 0.7, 0.85)
    placa(root, 'bolso', '#55657e', perfil, -0.75, 0.75, -0.02, 0.24, 0.012, 0.012, larg=lambda y: 1.0 - 0.25 * sstep(0.0, 0.24, y))
    # capuz caído atrás do pescoço
    pts = [(sin(a) * 0.26, 0.86 + 0.04 * cos(a), cos(a) * 0.24 - 0.04) for a in [mix(1.3, 2 * pi - 1.3, i / 30) for i in range(31)]]
    peca_tubo(root, 'capuz', mol, pts, lambda t: 0.085, 0.8, 0.85)
    for s in (-1, 1):
        peca_tubo(root, 'cordao_%d' % s, '#ece8e2', [(s * 0.06, 0.84, 0.27), (s * 0.065, 0.7, 0.33), (s * 0.07, 0.58, 0.345)], 0.012)
        V, F = ellipsoid((s * 0.07, 0.57, 0.345), (0.016, 0.022, 0.016), 10, 8); mk('ponteira_%d' % s, V, F, mat('cordao_%d' % s, '#ece8e2', 0.6), root)

def tronco_dono(root):
    perfil = [(0.0, -0.12), (0.32, -0.1), (0.35, 0.1), (0.36, 0.4), (0.34, 0.62), (0.29, 0.78), (0.17, 0.86), (0.0, 0.9)]
    roupa_tronco(root, 'camisa', '#f1ece3', perfil, dobras(8, 0.012, micro=0.005), 0.8)
    for s in (-1, 1):   # gola
        placa(root, 'gola_%d' % s, '#f6f2ea', perfil, s * 0.04, s * 0.42, 0.78, 0.9, 0.01, 0.012, larg=lambda y: 0.5 + 0.5 * sstep(0.78, 0.9, y))
    # avental de couro com bolso, costuras e alças
    av = lambda u, y: 0.004 * sin(u * 18 + y * 3)
    placa(root, 'avental', '#6e4526', perfil, -1.0, 1.0, -0.62, 0.62, 0.02, 0.016, larg=lambda y: 1.0 if y < 0.32 else mix(1.0, 0.55, sstep(0.32, 0.62, y)), rough=0.45, disp=av, sheen=0.1)
    placa(root, 'bolso_avental', '#62391f', perfil, -0.45, 0.45, 0.02, 0.22, 0.04, 0.012, rough=0.45)
    for s in (-1, 1):
        peca_tubo(root, 'alca_%d' % s, '#5c351c', [(s * 0.12, 0.6, 0.36), (s * 0.15, 0.8, 0.24), (s * 0.13, 0.9, 0.0)], lambda t: 0.024, 0.4, 0.45)
    # pano branco dobrado pendurado na cintura (lado esquerdo)
    pts = [(0.34, 0.02, 0.12), (0.4, -0.1, 0.16), (0.39, -0.32, 0.14)]
    peca_tubo(root, 'pano', '#f6f4ef', pts, lambda t: 0.07, 0.4, 0.85, ring=16)

def tronco_hospede(root):
    roxo = '#6b2f8f'
    perfil = [(0.0, -0.02), (0.25, 0.0), (0.26, 0.2), (0.285, 0.45), (0.285, 0.62), (0.25, 0.76), (0.14, 0.84), (0.0, 0.88)]
    roupa_tronco(root, 'vestido', roxo, perfil, dobras(6, 0.008, micro=0.003), 0.55, 0.7)
    saia(root, 'saia', roxo, 0.12, 0.48, 0.26, 0.5, 10, 0.055, 0.55)
    # alças finas
    for s in (-1, 1): peca_tubo(root, 'alca_%d' % s, roxo, [(s * 0.15, 0.62, 0.24), (s * 0.17, 0.8, 0.12), (s * 0.15, 0.86, 0.0)], 0.018, matnome='vestido')

def tronco_hospede2(root):
    perfil = [(0.0, -0.1), (0.31, -0.08), (0.34, 0.1), (0.35, 0.4), (0.33, 0.62), (0.28, 0.78), (0.16, 0.86), (0.0, 0.9)]
    roupa_tronco(root, 'blusa', '#efe4cf', perfil, dobras(6, 0.006, micro=0.003), 0.8)
    for s in (-1, 1):   # casaquinho aberto (duas frentes) + costas
        placa(root, 'casaco_%d' % s, '#c99aa0', perfil, s * 0.22, s * 3.14, -0.12, 0.86, 0.016, 0.02, rough=0.85, disp=lambda u, y: 0.006 * sin(u * 30 + y * 5))
    saia(root, 'saia', '#2f8a7e', -0.02, 0.62, 0.33, 0.44, 9, 0.04, 0.8)
    for y in (0.6, 0.45, 0.3):
        V, F = ellipsoid((0.0, y, 0.355), (0.012, 0.012, 0.008), 10, 6); mk('botao_%d' % int(y * 100), V, F, mat('botao', '#d8c9a8', 0.4), root)

def tronco_motorista(root):
    azul = '#1f2a4a'
    perfil = [(0.0, -0.16), (0.34, -0.14), (0.36, 0.06), (0.37, 0.4), (0.35, 0.62), (0.3, 0.78), (0.17, 0.87), (0.0, 0.9)]
    roupa_tronco(root, 'farda', azul, perfil, dobras(7, 0.011, micro=0.004), 0.6)
    placa(root, 'camisa', '#e9eef5', perfil, -0.22, 0.22, 0.62, 0.86, 0.004, 0.006, larg=lambda y: sstep(0.58, 0.86, y) * 0.9 + 0.1)
    peca_tubo(root, 'gravata', '#141a30', [(0, 0.83, 0.29), (0, 0.72, 0.35), (0, 0.6, 0.37)], lambda t: 0.026 + 0.012 * t, 0.35, 0.45)
    ring = [(sin(a) * 0.372, 0.02, cos(a) * 0.372) for a in [i / 48 * 2 * pi for i in range(49)]]
    peca_tubo(root, 'cinto', '#121318', ring, 0.04, 0.35, 0.35)
    V, F = ellipsoid((0, 0.02, 0.4), (0.05, 0.035, 0.015), 12, 8); mk('fivela', V, F, mat('ouro', '#d8a838', 0.3, metal=0.7), root)
    for y in (0.5, 0.36, 0.2):
        V, F = ellipsoid((0.06, y, 0.375), (0.02, 0.02, 0.01), 12, 8); mk('botao_%d' % int(y * 100), V, F, mat('ouro', '#d8a838', 0.3, metal=0.7), root)
    for s in (-1, 1):
        placa(root, 'bolso_%d' % s, '#1a2340', perfil, s * 0.25, s * 0.75, 0.5, 0.62, 0.012, 0.01)
        peca_tubo(root, 'dragona_%d' % s, '#d8a838', [(s * 0.2, 0.86, 0.0), (s * 0.3, 0.8, 0.0)], 0.02, 0.6, 0.35, 0.6)

FICHAS = {
    'Rival': dict(pele='#f7e4d2', sobrancelha='#16111a', cabelo=dict(estilo='topete', cor='#1b1720', linha=lambda ph: 1.0 + 0.55 * (1 - cos(ph)) * 0.5),
                  luva='#191216', sapato='#15111a', tronco=tronco_rival),
    'Prefeito': dict(pele='#f7e4d2', sobrancelha='#8a8684', sobr_esp=1.5, cabelo=dict(estilo='risca', cor='#9e9a96', args=dict(ph0=0.7, franja=0.6, vol=0.09, frente=0.85), linha=lambda ph: 0.9 + 0.75 * (1 - cos(ph)) * 0.5),
                     luva='#191216', sapato='#120e12', tronco=tronco_prefeito, extras=lambda h: bigode(h, '#7a7471')),
    'Bruno': dict(pele='#f7e4d2', sobrancelha='#1a1418', cabelo=dict(estilo='risca', cor='#1e181c', args=dict(ph0=-0.4, vol=0.03, w=0.12, frente=1.15), linha=lambda ph: 1.2 + 0.4 * (1 - cos(ph)) * 0.5),
                  luva='#191216', sapato='#f2f0ec', tronco=tronco_bruno, extras=lambda h: bone(h, '#1c1a1e')),
    'Dono': dict(pele='#f7e4d2', sobrancelha='#4a2a18', cabelo=dict(estilo='baguncado', cor='#6a3c22', linha=lambda ph: 1.0 + 0.6 * (1 - cos(ph)) * 0.5),
                 luva='#191216', sapato='#2a1c16', tronco=tronco_dono),
    'Hospede': dict(pele='#f8e6d6', sobrancelha='#2a1612', labio='#d9707a', cilios_longos=True, cabelo=dict(estilo='longo', cor='#2e1c14', linha=lambda ph: 0.95 + 0.7 * (1 - cos(ph)) * 0.5),
                    luva='#f3dccb', sapato='#141016', tronco=tronco_hospede),
    'Hospede2': dict(pele='#f6e2d0', sobrancelha='#8c8686', cabelo=dict(estilo='coque', cor='#b0aca8', linha=lambda ph: 1.05 + 0.6 * (1 - cos(ph)) * 0.5),
                     luva='#191216', sapato='#161214', tronco=tronco_hospede2, extras=lambda h: oculos(h, '#5a4232')),
    'Motorista': dict(pele='#f7e4d2', sobrancelha='#3a2016', cabelo=dict(estilo='risca', cor='#4a2a18', args=dict(ph0=-0.5, vol=0.04, frente=1.1), linha=lambda ph: 1.15 + 0.45 * (1 - cos(ph)) * 0.5),
                      luva='#191216', sapato='#100c10', tronco=tronco_motorista, extras=lambda h: quepe(h, '#1f2a4a', '#10141f', '#d8a838')),
    'Rafael': dict(pele='#f8efe6', sobrancelha='#4a2a18', cabelo=dict(estilo='risca', cor='#6a3c22', args=dict(ph0=-0.78, franja=0.3, vol=0.115, frente=1.06),
                   linha=lambda ph: 1.0 + 0.6 * (1 - cos(ph)) * 0.5),
                   luva='#191216', sapato='#191216', tronco=feijao_rafael),
}

# ------------------------------------------------------------------------------------------------ cachorro caramelo
def pelo(amp=0.018, freq=9.0, seed=0.0):
    """deslocamento de pelúcia: tufos (ruído) + mechinhas apontando para baixo"""
    def f(p, u, v):
        d = p.normalized() if p.length > 1e-6 else p
        nn = _noise.noise(d * freq + Vector((seed, seed * 2, 0)))
        tuf = max(0.0, _noise.noise(d * freq * 2.2 + Vector((7, seed, 3))))
        return p + d * (amp * (0.6 * nn + 0.9 * tuf)) + Vector((0, -amp * 0.4 * tuf, 0))
    return f

def tufos(parent, nome, m, centro, raios, n, comp=0.06, larg=0.022, seed=1, filtro=None):
    V, F = [], []
    for i in range(n):
        th = math.acos(1 - 2 * rnd(seed + i)); ph = rnd(seed * 3 + i) * 2 * pi
        d = Vector((sin(th) * sin(ph), cos(th), sin(th) * cos(ph)))
        if filtro and not filtro(d): continue
        base = Vector(centro) + Vector((d.x * raios[0], d.y * raios[1], d.z * raios[2])) * 0.97
        tip = base + (d * 0.7 + Vector((0, -0.5, 0))).normalized() * comp * (0.7 + 0.6 * rnd(i + 5))
        mid = (base + tip) / 2 + d * comp * 0.15
        v, f = tubo([tuple(base), tuple(mid), tuple(tip)], lambda t: larg * (1 - t) ** 0.8 + 0.002, 7)
        o = len(V); V += v; F += [tuple(x + o for x in q) for q in f]
    if V: mk(nome, V, F, m, parent)

def cachorro():
    t0 = time.time()
    limpar(); MATS.clear()
    C, CL, ESC = '#c47a2c', '#f2dbb4', '#a8601f'
    pc = mat('pelo', C, 0.75, sheen=1.0)
    pcl = mat('pelo_claro', CL, 0.8, sheen=1.0)
    pes = mat('pelo_escuro', ESC, 0.75, sheen=1.0)
    root = vazio('Cachorro')
    corpo = vazio('corpo', root)
    # tronco sentado (pera inclinada para trás) com pelúcia
    rot = Matrix.Rotation(-0.3, 3, 'X')
    V, F = ellipsoid((0, 0.43, -0.1), (0.29, 0.4, 0.33), 64, 48, rot=Matrix(((1, 0, 0), (0, 1, 0), (0, 0, 1))),
                     fn=lambda p, u, v: pelo(0.02, 8)(Matrix.Rotation(0.3, 3, 'X') @ Vector((p.x * (1 + 0.25 * max(0, -p.y / 0.4)), p.y, p.z)), u, v))
    mk('tronco', V, F, pc, corpo)
    # peito claro (mancha branca em V) e coxas
    V, F = ellipsoid((0, 0.52, 0.13), (0.17, 0.27, 0.12), 40, 32, fn=lambda p, u, v: pelo(0.016, 10, 3)(p, u, v))
    mk('peito', V, F, pcl, corpo)
    tufos(corpo, 'peito_tufos', pcl, (0, 0.6, 0.15), (0.15, 0.22, 0.1), 40, 0.07, 0.024, 11, lambda d: d.z > 0.3)
    for s, lado in ((-1, 'D'), (1, 'E')):
        V, F = ellipsoid((s * 0.2, 0.2, -0.12), (0.15, 0.2, 0.27), 40, 28, fn=pelo(0.018, 9, s))
        mk('coxa_' + lado, V, F, pc, corpo)
        V, F = ellipsoid((s * 0.21, 0.045, 0.12), (0.09, 0.05, 0.13), 24, 16)
        mk('pata_tras_' + lado, V, F, pcl, corpo)
        # pata dianteira reta com pelúcia + pé claro com dedinhos
        pts = [(s * 0.115, 0.52, 0.1), (s * 0.12, 0.3, 0.15), (s * 0.115, 0.08, 0.18)]
        V, F = tubo(pts, lambda t: 0.065 - 0.012 * t, 16)
        mk('perna_' + lado, V, F, pc, corpo)
        V, F = ellipsoid((s * 0.115, 0.045, 0.21), (0.08, 0.05, 0.1), 24, 16, fn=lambda p, u, v: p + Vector((0, 0, 0.012 * max(0, sin(u * 2 * pi * 4)) * max(0, p.z / 0.1))))
        mk('pe_' + lado, V, F, pcl, corpo)
    # rabo peludo levantado (pivô na base)
    rabo = vazio('rabo', root, (0, 0.14, -0.42))
    pts = [(0, 0, 0), (0.02, 0.06, -0.12), (0.06, 0.2, -0.2), (0.1, 0.34, -0.18), (0.12, 0.42, -0.1)]
    V, F = tubo(pts, lambda t: 0.07 * (1 - 0.5 * t) + 0.02, 16)
    mk('rabo_m', V, F, pc, rabo)
    tufos(rabo, 'rabo_tufos', pc, (0.06, 0.22, -0.18), (0.08, 0.16, 0.08), 30, 0.07, 0.025, 21)
    # cabeça (pivô no pescoço)
    cab = vazio('cabeca', root, (0, 0.8, 0.06))
    V, F = ellipsoid((0, 0.1, 0), (0.27, 0.25, 0.25), 64, 48, fn=pelo(0.016, 9, 5))
    mk('cranio', V, F, pc, cab)
    for s in (-1, 1):   # bochechas fofas
        V, F = ellipsoid((s * 0.15, 0.0, 0.1), (0.12, 0.1, 0.11), 32, 24, fn=pelo(0.014, 11, 7 + s))
        mk('bochecha_%d' % s, V, F, pc, cab)
    tufos(cab, 'topo_tufos', pc, (0, 0.13, 0), (0.25, 0.24, 0.24), 50, 0.05, 0.02, 31, lambda d: d.y > 0.55 or abs(d.x) > 0.8)
    # focinho claro + nariz preto lustroso
    V, F = ellipsoid((0, -0.01, 0.2), (0.14, 0.095, 0.13), 40, 28, fn=pelo(0.008, 12, 9))
    mk('focinho', V, F, pcl, cab)
    V, F = ellipsoid((0, 0.05, 0.325), (0.055, 0.04, 0.035), 24, 16, fn=lambda p, u, v: Vector((p.x * (1 - 0.3 * max(0, -p.y) / 0.04), p.y, p.z)))
    mk('nariz', V, F, mat('nariz', '#1a1214', 0.15, coat=0.9), cab)
    # mancha clara na testa (listra) entre os olhos
    V, F = ellipsoid((0, 0.14, 0.2), (0.045, 0.1, 0.05), 20, 16)
    mk('listra', V, F, pcl, cab)
    # boca: interior escuro, mandíbula com língua para fora
    V, F = ellipsoid((0, -0.06, 0.22), (0.085, 0.04, 0.07), 24, 16)
    mk('boca_dentro', V, F, mat('boca_dentro', '#4a1418', 0.6), cab)
    mand = vazio('mandibula', cab, (0, -0.05, 0.12))
    V, F = ellipsoid((0, -0.03, 0.09), (0.1, 0.045, 0.1), 32, 20, fn=pelo(0.006, 12, 13))
    mk('queixo', V, F, pcl, mand)
    pts = [(0, -0.02, 0.06), (0, -0.01, 0.15), (0, -0.05, 0.2), (0, -0.11, 0.22)]
    V, F = tubo(pts, lambda t: 0.05 * (1 - 0.25 * t), 14, 0.35, lambda i, p: Vector((0, 1, 0.2)))
    mk('lingua', V, F, mat('lingua', '#e86f80', 0.35, coat=0.4), mand)
    # olhos grandes e brilhantes
    for s, lado in ((-1, 'D'), (1, 'E')):
        g = vazio('olho_' + lado, cab, (s * 0.1, 0.13, 0.2))
        V, F = ellipsoid((0, 0, 0), (0.06, 0.068, 0.04), 24, 16)
        mk('esclera_' + lado, V, F, mat('esclera', '#fbf7f0', 0.2, coat=0.6), g)
        gi = vazio('iris_' + lado, g, (0, 0, 0))
        V, F = ellipsoid((0, 0, 0.03), (0.05, 0.056, 0.014), 24, 14); mk('irisM_' + lado, V, F, mat('iris', '#4a2a12', 0.2, coat=0.9), gi)
        V, F = ellipsoid((0, 0, 0.04), (0.026, 0.03, 0.008), 16, 10); mk('pupila_' + lado, V, F, mat('pupila', '#0e0a08', 0.2, coat=0.9), gi)
        V, F = ellipsoid((0.016, 0.02, 0.048), (0.013, 0.014, 0.005), 10, 8); mk('brilho1_' + lado, V, F, mat('brilho', '#ffffff', 0.1), gi)
        V, F = ellipsoid((-0.014, -0.018, 0.047), (0.006, 0.006, 0.003), 8, 6); mk('brilho2_' + lado, V, F, mat('brilho', '#ffffff', 0.1), gi)
        pts = [(s * 0.06, 0.205, 0.19), (s * 0.1, 0.22, 0.2), (s * 0.14, 0.205, 0.18)]
        V, F = tubo(pts, lambda t: 0.014, 8); mk('sobr_' + lado, V, F, pes, cab)
        # orelha comprida caída (pivô no topo lateral da cabeça)
        o = vazio('orelha_' + lado, cab, (s * 0.2, 0.25, -0.02))
        pts = [(0, 0, 0), (s * 0.08, -0.03, 0.02), (s * 0.12, -0.14, 0.03), (s * 0.12, -0.27, 0.02), (s * 0.1, -0.33, 0.0)]
        V, F = tubo(pts, lambda t: 0.085 * sin(pi * min(1, 0.25 + t * 0.85)) + 0.02, 18, 0.35, lambda i, p: Vector((s, 0.0, 0.2)).normalized())
        V = [tuple(Vector(v) + Vector(v).normalized() * 0.006 * _noise.noise(Vector(v) * 25)) for v in V]
        mk('orelha_m_' + lado, V, F, pes, o)
    OUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(OUT / 'cachorro.glb'), export_format='GLB', export_yup=True, export_apply=True, export_materials='EXPORT')
    dt = time.time() - t0
    print(f'[esculpir] Cachorro: {dt:.1f} s')
    return dt

# ------------------------------------------------------------------------------------------------ montar e exportar
def montar(nome):
    t0 = time.time()
    limpar()
    f = FICHAS[nome]
    SOBR_ESP[0] = f.get('sobr_esp', 1.0)
    MATS.clear()
    root = vazio(nome)
    head = vazio('cabeca', root)
    cabeca('pele_cabeca', f['pele'], head)
    rosto(nome, f, head)
    cabelo(f, head)
    if f.get('extras'): f['extras'](head)
    hips = vazio('quadril', root)
    f['tronco'](hips)
    luva('mao_D', f['luva'], root)
    luva('mao_E', f['luva'], root)
    sapato('sapato_D', f['sapato'], root)
    sapato('sapato_E', f['sapato'], root)
    OUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(OUT / (nome.lower() + '.glb')), export_format='GLB', export_yup=True,
                              export_morph=True, export_morph_normal=True, export_apply=True, export_materials='EXPORT')
    dt = time.time() - t0
    print(f'[esculpir] {nome}: {dt:.1f} s')
    return dt

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(FICHAS) + ['Cachorro']
    log = {}
    for n in args: log[n] = cachorro() if n == 'Cachorro' else montar(n)
    (ROOT / 'out').mkdir(exist_ok=True)
    with open(ROOT / 'out' / 'tempo-escultura.json', 'a') as fp: fp.write(json.dumps(log) + '\n')
