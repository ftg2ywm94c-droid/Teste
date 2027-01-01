# Cachalote — mundo G: garganta em corte (beats 3, 4 e 5; vídeo 4,30–25,60 s; fusões com a língua em 4,30–4,90 e com a câmara em 25,00–25,60).
# O personagem fixo desce de cabeça pelo tubo (40 cm). A parede cede pelo corpo em todo quadro (nada atravessa).
#   beat 3 (4,2–7,8): entra pela boca (a câmera abre do close para o corte lateral)
#   beat 4 (7,8–18,4): contorno translúcido estreito (garganta de outra baleia, só gráfico) na frente das mãos; some; o anel real abre; barra "40 cm"
#   beat 5 (18,4–25,2): ondas de contração empurram para baixo; a luz da boca some (cena mais escura)
import bpy, bmesh, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'anim_comum.py')).read())
_my = sys.argv[:]; sys.argv = ['b', '--', A_OUT, 'garganta', str(A_SPP), '0.6667']
_isrc = open(os.path.join(HERE, 'interior.py')).read()
exec(_isrc[:_isrc.index("if SHOT in ('garganta', 'escuro'):")])
sys.argv = _my
from mathutils.bvhtree import BVHTree

# ---------------- personagem: pose estreita, deitado ao longo do tubo, de cabeça para baixo (igual ao quadro de teste aprovado)
pose_estreita()
arm.matrix_world = Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(-90), 4, 'Y'); upd()
bvh0, V0 = corpo_bvh()
cy = sum(v.y for v in V0) / len(V0); cz = sum(v.z for v in V0) / len(V0)
XMIN = min(v.x for v in V0); XMAX = max(v.x for v in V0)
arm.location -= Vector((0, cy, cz)); upd()
TILT = Matrix.Rotation(math.radians(58), 4, 'Y'); AX = (TILT.to_3x3() @ Vector((1, 0, 0))).normalized()
ARM0 = TILT @ arm.matrix_world
POSE0 = snapshot_pose(arm)
R0 = 0.20
FACE_SUSTO = {'browInnerUp': 1.1, 'browOuterUpLeft': 0.7, 'browOuterUpRight': 0.7, 'eyeWideLeft': 0.9, 'eyeWideRight': 0.9, 'jawOpen': 0.25,
              'mouthStretchLeft': 0.3, 'mouthStretchRight': 0.3}
FACE_APERTO = {'browInnerUp': 0.6, 'browDownLeft': 0.4, 'browDownRight': 0.4, 'eyeSquintLeft': 0.6, 'eyeSquintRight': 0.6, 'jawOpen': 0.05,
               'mouthPressLeft': 0.5, 'mouthPressRight': 0.5}

# avanço ao longo do tubo (m): entra, para no gargalo (gráfico), passa pelo anel, e depois desce em 3 pulsos (um por onda)
ONDAS = [(18.70, 20.60), (20.50, 22.40), (22.30, 24.50), (24.40, 26.0)]
def avanco(t):
    s = pchip(t, [(4.30, -0.66), (5.28, -0.34), (7.80, -0.12), (12.83, 0.02), (15.15, 0.30), (18.40, 0.46)])
    if t > 18.40:
        s = 0.46 + 0.04 * pchip(t, [(18.40, 0.0), (19.0, 0.3), (25.6, 1.0)])
        for a, b in ONDAS: s += 0.34 * E('pico_suave', a + 0.15, b + 0.30, t) if t > a + 0.15 else 0.0
    return s
def follow(t):                                  # a câmera acompanha o personagem (avanço suavizado em 1,2 s: os pulsos viram um movimento contínuo)
    ks = [k / 12.0 for k in range(-12, 13)]; w = [math.cos(k * math.pi / 2) ** 2 for k in ks]
    return AX * (sum(wi * avanco(t + 0.6 * k) for wi, k in zip(w, ks)) / sum(w))

# ---------------- objetos gráficos: contorno da outra baleia (anel translúcido) e barra "40 cm"
def mat_grafico(nome, cor=(1, 1, 1)):
    m = bpy.data.materials.new(nome); nt = m.node_tree; N = nt.nodes; Lk = nt.links.new; out = N['Material Output']
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*cor, 1); em.inputs['Strength'].default_value = 1.6
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); mx.name = 'alpha'; mx.inputs[0].default_value = 0.0
    Lk(tr.outputs[0], mx.inputs[1]); Lk(em.outputs[0], mx.inputs[2]); Lk(mx.outputs[0], out.inputs['Surface']); return m
M_CONT = mat_grafico('contorno_outra', (0.75, 0.90, 1.0)); M_BAR = mat_grafico('barra40')
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.009, major_segments=128, minor_segments=10); CONT = bpy.context.object; CONT.name = 'contorno_outra_baleia'
for v in CONT.data.vertices: v.co.x *= 0.40; v.co.y *= 0.09   # gargalo: 18 cm de largura (menos que os ombros), 80 cm ao longo do tubo
CONT.data.materials.append(M_CONT); CONT.visible_shadow = False
CONT_X = XMIN + 0.62                                                             # na altura dos ombros, na frente do corpo (lado da câmera), sem tocar
BAR = []
xs_ = XMIN - 0.10
bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=2 * R0, vertices=12); br = bpy.context.object; br.name = 'barra40'; BAR.append(br)
for zz in (-R0, R0):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=0.07, vertices=12); tk = bpy.context.object; tk['zz'] = zz; BAR.append(tk)
bpy.ops.object.text_add(); TX = bpy.context.object; TX.data.body = '40 cm'; TX.data.size = 0.075; TX.data.align_x = 'CENTER'; TX.data.extrude = 0.002; BAR.append(TX)
for o in BAR: o.data.materials.append(M_BAR); o.visible_shadow = False
def poe_graficos(t, s):
    Mx = Matrix.Translation(AX * s) @ TILT
    CONT.matrix_world = Mx @ Matrix.Translation((CONT_X, -0.34, 0)) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Scale(0.0, 4, (0, 0, 1)).inverted() if False else Mx @ Matrix.Translation((CONT_X, -0.34, 0)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    a_c = sstep(7.90, 8.60, t) * (1 - sstep(12.40, 13.10, t)); M_CONT.node_tree.nodes['alpha'].inputs[0].default_value = 0.85 * a_c
    CONT.hide_render = a_c <= 0.001
    br.matrix_world = Mx @ Matrix.Translation((xs_, -0.04, 0))
    for tk in BAR[1:3]: tk.matrix_world = Mx @ Matrix.Translation((xs_, -0.06, tk['zz'])) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    TX.matrix_world = Matrix.Translation(Mx @ Vector((xs_ + 0.02, -0.07, -(R0 + 0.20)))) @ Matrix.Rotation(math.radians(90), 4, 'X')
    a_b = sstep(13.30, 13.90, t) * (1 - sstep(17.90, 18.40, t)); M_BAR.node_tree.nodes['alpha'].inputs[0].default_value = a_b
    for o in BAR: o.hide_render = a_b <= 0.001

# ---------------- luzes (somem com a boca ao fundo no beat 5)
c0 = TILT @ Vector(((XMIN + XMAX) / 2, 0, 0))
L_KEY = luz('Key', 'AREA', c0 + Vector((-1.2, -3.4, 1.4)), c0, 110, (1.0, 0.92, 0.86), 2.0)
L_BOCA = luz('Boca', 'AREA', TILT @ Vector((XMIN - 1.6, -0.6, 0.5)), c0, 160, (1.0, 0.95, 0.88), 1.2)
L_FILL = luz('Fill', 'AREA', c0 + Vector((1.5, -3.0, -1.2)), c0, 60, (0.95, 0.80, 0.78), 2.5)
L_REC = luz('Recorte', 'AREA', TILT @ Vector(((XMIN + XMAX) / 2, 0.15, 0.9)), c0, 0, (0.75, 0.85, 1.0), 1.0)
upd(); LUZ0 = {o.name: o.matrix_world.copy() for o in (L_KEY, L_BOCA, L_FILL, L_REC)}
BG = world.node_tree.nodes['Background'].inputs[1]
def poe_luz(t, s):
    k = sstep(18.40, 24.49, t)                                               # 0 = boca clara, 1 = escuridão
    for o in (L_KEY, L_BOCA, L_FILL, L_REC): o.matrix_world = Matrix.Translation(AX * s) @ LUZ0[o.name]
    L_BOCA.matrix_world = Matrix.Translation(AX * (-0.9 * k)) @ L_BOCA.matrix_world       # a boca fica para trás
    L_KEY.data.energy = 110 * (1 - k) + 10 * k; L_BOCA.data.energy = 160 * (1 - k) + 30 * k
    L_FILL.data.energy = 60 * (1 - k) + 55 * k; L_FILL.data.color = (0.95 - 0.05 * k, 0.80 - 0.25 * k, 0.78 - 0.28 * k)
    L_REC.data.energy = 70 * k; BG.default_value = 1.6 * (1 - k) + 0.6 * k

# ---------------- movimento do corpo: braços balançam de leve (atraso), pernas batem fraco, a cabeça encolhe na onda
def pose_t(t):
    restore_pose(arm, POSE0); arm.matrix_world = Matrix.Translation(AX * avanco(t)) @ ARM0; upd()
    sw = math.sin(t * 2.1) * 3.0 + math.sin(t * 3.7 + 1.0) * 1.2                  # deriva lenta dos braços (graus)
    aperto = 0.0
    for a, b in ONDAS:
        if a <= t <= b + 0.6: aperto = max(aperto, math.sin(math.pi * min(1.0, (t - a) / (b + 0.6 - a))))
    for s_, sg in (('L', 1), ('R', -1)):
        D.rot_world(arm, P['upperarm01.' + s_], AX.cross(UP).normalized(), sw * sg * 0.6 - 4 * aperto)
        D.rot_world(arm, P['lowerleg01.' + s_], AX.cross(UP).normalized(), 4.0 * math.sin(t * 4.2 + (0 if s_ == 'L' else math.pi)) * (1 - 0.7 * aperto))
    D.rot_world(arm, P['head'], AX.cross(UP).normalized(), 3 * aperto)
    upd()
    f = {k: v * (1 - aperto) for k, v in FACE_SUSTO.items()}
    for k, v in FACE_APERTO.items(): f[k] = max(f.get(k, 0), v * aperto)
    set_faces([o for o in bpy.data.objects if o.type == 'MESH'], f)

# ---------------- parede: raio de repouso com o gargalo do anel (abre em 12,8–15,2) e as ondas de contração
def raio_t(t, s):
    xh = XMAX + s                                                            # pés (vão na frente, descendo)
    xf = XMIN + s                                                            # mãos (atrás)
    abre = E('freio', 12.83, 15.15, t) if t > 12.83 else 0.0
    def raio(x, th):
        r = R0 - 0.055 * (1 - abre) * math.exp(-((x - (xf + 0.58)) / 0.16) ** 2)          # anel nos ombros: aperta e abre
        for a, b in ONDAS:
            if a <= t <= b:
                u = (t - a) / (b - a); xw = (xf - 0.45) + u * ((xh + 0.45) - (xf - 0.45))
                r -= 0.10 * math.sin(math.pi * u) ** 0.5 * math.exp(-((x - xw) / 0.20) ** 2)
        return max(0.06, r)
    return raio
TUBO = [None]
def poe_tubo(t):
    s = avanco(t)
    if TUBO[0] is not None:
        me = TUBO[0].data; bpy.data.objects.remove(TUBO[0]); bpy.data.meshes.remove(me)
    bvh, V = corpo_bvh()
    T = tubo('garganta', TILT, XMIN - 1.6 + min(0.0, s), XMAX + 1.4 + max(0.0, s) + 0.6, raio_t(t, s), ESP_G, bvh, pts=V, dx=0.03)
    T.data.materials.append(M_PREG); T.data.materials.append(M_CORT); T.data.materials.append(M_GOR)
    TUBO[0] = T; poe_muco(t, s, T, bvh); return T, bvh, V
import random as _r
_rg = _r.Random(33)
BOLHAS = [(_rg.uniform(0, 1), _rg.uniform(0.35, math.pi - 0.35), _rg.uniform(0.008, 0.020), _rg.uniform(0.7, 1.3)) for _ in range(70)]
MUCO = [(_rg.uniform(0, 1), _rg.uniform(0.25, math.pi - 0.25), _rg.uniform(0.010, 0.020), _rg.uniform(0.6, 1.4)) for _ in range(60)]
M_BOLHA = mat_gota('bolha_muco', (0.95, 0.93, 0.92), 1.33, 0.02); M_MUCO = mat_gota('muco', (0.93, 0.88, 0.80), 1.36, 0.08)
def poe_muco(t, s, T, bvh):
    """beat 5: muco escorrendo na parede (preso nela) e bolhas pequenas subindo pelo vão — nada encosta no corpo."""
    from mathutils.bvhtree import BVHTree
    vis = sstep(18.0, 19.0, t)
    if vis <= 0.0:
        for n in ('bolhas', 'muco'):
            o = bpy.data.objects.get(n)
            if o: o.hide_render = True
        return
    me = T.data; M = T.matrix_world; bvt = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [p_.vertices[:] for p_ in me.polygons if p_.material_index == 0])
    x0 = XMIN + s - 0.35; x1 = XMAX + s + 0.35; L_ = x1 - x0; ib, im = [], []
    def raio_parede(x, th):
        o = TILT @ Vector((x, 0, 0)); d = (TILT.to_3x3() @ Vector((0, math.sin(th), math.cos(th)))).normalized(); p = o; last = None
        for _ in range(12):
            h = bvt.ray_cast(p, d, 1.0)
            if h[0] is None: break
            last = h; p = h[0] + d * 0.0005
        return last, d
    for k, (u, th, rb, v) in enumerate(BOLHAS[:int(len(BOLHAS) * vis)]):
        x = x0 + ((u - 0.05 * v * (t - 18.0) / L_ * 3.0) % 1.0) * L_          # sobem (para a boca, -x)
        h, d = raio_parede(x, th)
        if h is None: continue
        c = h[0] - d * (0.010 + rb)
        nb = bvh.find_nearest(c, 0.05)
        if nb[0] is not None and nb[3] < rb + 0.004: continue
        if bvt.find_nearest(c, 0.05)[3] < rb + 0.0015: continue
        ib.append((c, rb, None, None))
    for k, (u, th, rm, v) in enumerate(MUCO[:int(len(MUCO) * vis)]):
        x = x0 + ((u + 0.012 * v * (t - 18.0) / L_) % 1.0) * L_               # escorre devagar (para baixo, +x)
        h, d = raio_parede(x, th)
        if h is None: continue
        c = h[0] - d * rm * 0.35
        nb = bvh.find_nearest(c, 0.08)
        if nb[0] is not None and nb[3] < rm * 2.4 + 0.004: continue
        im.append((c, rm, Vector((0.7, 0.7, 2.4)), AX))
    if TT: print('MUCO', round(t, 2), len(ib), len(im))
    esferas('bolhas', ib, M_BOLHA, sub=2).hide_render = False; esferas('muco', im, M_MUCO, sub=2).hide_render = False
ESP_G = 1.55                                                                   # tecido em volta do esôfago: preenche o quadro (sem fundo liso)
def mat_corte_g(name, raio_in):
    """Corte anatômico do pescoço da baleia, em metros a partir da mucosa: mucosa → submucosa → músculo do esôfago (fibras em anel)
    → fáscia → massa muscular do pescoço (feixes com fáscia branca entre eles, fibras ao longo do eixo) → gordura (blubber) em lóbulos."""
    m = bpy.data.materials.new(name); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sx.inputs['Vector'])
    def op(o, a, b_=None, v=None):
        n = N.new('ShaderNodeMath'); n.operation = o
        (L(a, n.inputs[0]) if not isinstance(a, float) else n.inputs[0].__setattr__('default_value', a))
        if b_ is not None: (L(b_, n.inputs[1]) if not isinstance(b_, float) else n.inputs[1].__setattr__('default_value', b_))
        return n.outputs[0]
    rr = op('SQRT', op('ADD', op('MULTIPLY', sx.outputs['Y'], sx.outputs['Y']), op('MULTIPLY', sx.outputs['Z'], sx.outputs['Z'])))
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; nz.inputs['Detail'].default_value = 5; L(tc.outputs['Object'], nz.inputs['Vector'])
    d = op('MULTIPLY_ADD', nz.outputs['Fac'], 0.035, op('SUBTRACT', rr, raio_in))         # distância à mucosa, com borda irregular
    t = op('DIVIDE', d, ESP_G)
    cr = N.new('ShaderNodeValToRGB'); L(t, cr.inputs[0])
    rampa(cr, [(0.000, (0.72, 0.34, 0.31, 1)), (0.010, (0.62, 0.22, 0.20, 1)),       # mucosa
               (0.014, (0.78, 0.58, 0.50, 1)), (0.020, (0.74, 0.52, 0.45, 1)),       # submucosa clara
               (0.026, (0.40, 0.06, 0.045, 1)), (0.100, (0.46, 0.08, 0.06, 1)),      # músculo do esôfago
               (0.110, (0.80, 0.70, 0.62, 1)), (0.122, (0.78, 0.66, 0.58, 1)),       # fáscia
               (0.132, (0.30, 0.040, 0.032, 1)), (0.80, (0.24, 0.030, 0.026, 1)),    # músculo do pescoço (vermelho escuro de carne)
               (0.86, (0.70, 0.60, 0.44, 1)), (1.0, (0.66, 0.56, 0.40, 1))])         # blubber
    # feixes musculares: voronoi alongado ao longo do eixo (x), fáscia branca nas bordas
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.9, 3.2, 3.2); L(tc.outputs['Object'], mp.inputs['Vector'])
    wn = N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 1.6; wn.inputs['Detail'].default_value = 6; wn.inputs['Roughness'].default_value = 0.6; L(mp.outputs[0], wn.inputs['Vector'])
    wv = N.new('ShaderNodeMix'); wv.data_type = 'VECTOR'; wv.inputs[0].default_value = 0.55; L(mp.outputs[0], wv.inputs[4]); L(wn.outputs['Color'], wv.inputs[5])   # feixes irregulares (voronoi distorcido)
    vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 1.7; vo.inputs['Randomness'].default_value = 1.0; L(wv.outputs[1], vo.inputs['Vector'])
    vn = N.new('ShaderNodeTexNoise'); vn.inputs['Scale'].default_value = 7; vn.inputs['Detail'].default_value = 3; L(tc.outputs['Object'], vn.inputs['Vector'])
    ewid = op('MULTIPLY', vn.outputs['Fac'], 0.030)                                         # fáscia com largura variável, some em trechos
    ed = N.new('ShaderNodeMapRange'); L(ewid, ed.inputs['From Min']); ed.inputs['From Max'].default_value = 0.0; L(vo.outputs['Distance'], ed.inputs['Value'])
    nm = N.new('ShaderNodeMapRange'); nm.inputs['From Min'].default_value = 0.13; nm.inputs['From Max'].default_value = 0.16; L(t, nm.inputs['Value'])
    nm2 = N.new('ShaderNodeMapRange'); nm2.inputs['From Min'].default_value = 0.82; nm2.inputs['From Max'].default_value = 0.78; L(t, nm2.inputs['Value'])
    neck = op('MULTIPLY', nm.outputs['Result'], nm2.outputs['Result'])
    fas = op('MULTIPLY', ed.outputs['Result'], neck)
    # fibras finas ao longo do eixo (músculo do pescoço) e em anel (esôfago)
    mf = N.new('ShaderNodeMapping'); mf.inputs['Scale'].default_value = (3.0, 70.0, 70.0); L(tc.outputs['Object'], mf.inputs['Vector'])
    fn = N.new('ShaderNodeTexNoise'); fn.inputs['Scale'].default_value = 1.0; fn.inputs['Detail'].default_value = 3; L(mf.outputs[0], fn.inputs['Vector'])
    fr_ = op('SINE', op('MULTIPLY', rr, 220.0)); em = N.new('ShaderNodeMapRange'); em.inputs['From Min'].default_value = 0.026; em.inputs['From Max'].default_value = 0.03; L(t, em.inputs['Value'])
    em2 = N.new('ShaderNodeMapRange'); em2.inputs['From Min'].default_value = 0.10; em2.inputs['From Max'].default_value = 0.095; L(t, em2.inputs['Value'])
    ring = op('MULTIPLY', op('MAXIMUM', fr_, 0.0), op('MULTIPLY', em.outputs['Result'], em2.outputs['Result']))
    fib = op('ADD', op('MULTIPLY', op('SUBTRACT', fn.outputs['Fac'], 0.5), op('MULTIPLY', neck, 0.9)), op('MULTIPLY', ring, -0.35))
    br = op('ADD', fib, 1.0)
    c1 = N.new('ShaderNodeMix'); c1.data_type = 'RGBA'; c1.blend_type = 'MULTIPLY'; c1.inputs[0].default_value = 1.0; L(cr.outputs['Color'], c1.inputs[6])
    cb = N.new('ShaderNodeCombineColor'); L(br, cb.inputs[0]); L(br, cb.inputs[1]); L(br, cb.inputs[2]); L(cb.outputs[0], c1.inputs[7])
    # lóbulos do blubber
    vb = N.new('ShaderNodeTexVoronoi'); vb.feature = 'DISTANCE_TO_EDGE'; vb.inputs['Scale'].default_value = 14; L(tc.outputs['Object'], vb.inputs['Vector'])
    eb = N.new('ShaderNodeMapRange'); eb.inputs['From Min'].default_value = 0.05; eb.inputs['From Max'].default_value = 0.0; L(vb.outputs['Distance'], eb.inputs['Value'])
    bm_ = N.new('ShaderNodeMapRange'); bm_.inputs['From Min'].default_value = 0.84; bm_.inputs['From Max'].default_value = 0.88; L(t, bm_.inputs['Value'])
    lob = op('MULTIPLY', eb.outputs['Result'], bm_.outputs['Result'])
    c2 = N.new('ShaderNodeMix'); c2.data_type = 'RGBA'; L(op('MULTIPLY', fas, 0.55), c2.inputs[0]); L(c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (0.72, 0.52, 0.48, 1)
    c3 = N.new('ShaderNodeMix'); c3.data_type = 'RGBA'; L(op('MULTIPLY', lob, 0.6), c3.inputs[0]); L(c2.outputs[2], c3.inputs[6]); c3.inputs[7].default_value = (0.92, 0.86, 0.74, 1)
    L(c3.outputs[2], b.inputs['Base Color'])
    h = op('ADD', op('MULTIPLY', fas, -0.6), op('ADD', op('MULTIPLY', fib, 0.4), op('MULTIPLY', lob, -0.3)))
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.004; L(h, bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.48; b.inputs['Coat Weight'].default_value = 0.18; b.inputs['Coat Roughness'].default_value = 0.30
    b.inputs['Specular IOR Level'].default_value = 0.35
    b.inputs['Subsurface Weight'].default_value = 0.25; b.inputs['Subsurface Radius'].default_value = (0.06, 0.015, 0.01); b.inputs['Subsurface Scale'].default_value = 0.4
    return m
M_PREG = mat_pregas(); M_CORT = mat_corte_g('corte_garganta', R0)

def state(t):
    s = avanco(t); pose_t(t); poe_graficos(t, s); poe_luz(t, s); return poe_tubo(t)

# ---------------- câmera numérica (chega nas palavras; o personagem anda junto: follow)
H0 = 3.7
def base_fr(): return fr(c0 + Vector((0.0, 0.0, 0.0)), Vector((0, -1, 0)), H0 * 1.0, 30)
FB = base_fr()
HD = TILT @ Vector((XMIN + 0.35, 0, 0))                                      # mãos e cabeça (entram primeiro na tela)
G_MOVES = [
    Move(4.30, 5.28, 'pico', 'pull-out de revelação (da entrada para o corte lateral)', 'engolir', to=FB),
    Move(4.65, 8.30, 'freio', 'deriva subindo', 'nada', scale=1.06, lift=+0.12),
    Move(7.20, 12.83, 'pico_suave', 'push-in nos ombros presos no contorno estreito', 'ombros', scale=1.37, truck=-0.30, lift=+0.18),
    Move(11.63, 15.15, 'pico', 'pull-out de revelação: o anel abre e a barra aparece', 'centímetros', scale=0.72, truck=+0.20, lift=-0.10),
    Move(14.00, 18.20, 'pico_suave', 'deriva descendo', 'passar', scale=1.06, lift=-0.15),
    Move(16.95, 22.00, 'pico_suave', 'push-in acompanhando as ondas', 'baixo', scale=1.22, truck=-0.16),
    Move(21.00, 24.49, 'freio', 'aproxima no rosto quando escurece', 'escuridão', scale=1.18, lift=+0.10),
    Move(23.70, 25.60, 'pico_suave', 'deriva final (fusão para a câmara)', '(fusão)', scale=1.08, truck=+0.12, lift=-0.06),
]
CAM_G = Rig(*_closer(fr(HD, Vector((0.2, -1, 0.1)), H0, 30), 1.45), G_MOVES)
def poe_cam(t):
    L_, T_, N_ = CAM_G.at(t); f_ = follow(t); cam.location = L_ + f_; cam.rotation_euler = ((T_ + f_) - (L_ + f_)).to_track_quat('-Z', 'Y').to_euler()
    cam_d.lens = N_; cam_d.dof.use_dof = False
    if TT: print('CAMDBG', round(t, 2), tuple(round(x, 2) for x in cam.location), 'dist', round(((T_ + f_) - (L_ + f_)).length, 2), 'lens', round(N_, 1), 'c0', tuple(round(x, 2) for x in c0), 'body', tuple(round(x, 2) for x in (arm.matrix_world @ P['spine03'].head)))

if CAMTEST:
    camtest_md('G', [('G (garganta)', 4.30, 25.60, CAM_G)], follow=follow); raise SystemExit

render_setup(sc); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
sc.cycles.max_bounces = 8; sc.cycles.transmission_bounces = 8
exec(open(os.path.join(ROOT, 'tools', 'check_corpo.py')).read()); exec(open(os.path.join(ROOT, 'tools', 'check_contact.py')).read())
LOG = []; CKALL = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000)
for f in lista_quadros():
    t = f / FPS
    out = os.path.join(A_OUT, 'f_%04d.png' % f)
    if not CHECK and not TT and os.path.exists(out): continue
    T, bvh, V = state(t); poe_cam(t)
    if CHECK:
        if (f - A_F0) % CHECK_STEP: continue
        RC = corpo_check(arm, [body, cal], tol_mm=0.3); lc, okc = corpo_relatorio(RC, 'G %.2f s' % t); LOG.append('%.2f s: autocolisão %s' % (t, 'ok' if okc else 'FALHA ' + ' | '.join(lc)))
        CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000); CK.pair('corpo x parede', body, [T], mode='ray'); [CK.pair('corpo x ' + n_, body, [bpy.data.objects[n_]], mode='ray') for n_ in ('bolhas', 'muco') if bpy.data.objects.get(n_) and not bpy.data.objects[n_].hide_render and len(bpy.data.objects[n_].data.vertices)]; CK.pair('calcao x parede', cal, [T], mode='ray')
        if not CONT.hide_render: CK.pair('contorno x corpo', CONT, [body], mode='normal')
        CK.camera(cam, [body, cal, T]); CK.frame(f)
        LOG.append('%.2f s: contato %s' % (t, 'ok' if not CK.fails else '; '.join('%s %s' % (x[2], x[3]) for x in CK.fails)))
        print(LOG[-2]); print(LOG[-1]); continue
    if os.environ.get('DBGG'): exec(open(os.environ['DBGG']).read())
    sc.render.filepath = out if not TT else os.path.join(A_OUT, 'tt_%05.2f.png' % t); bpy.ops.render.render(write_still=True)
if CHECK:
    open(os.path.join(A_OUT, 'check_G_%d_%d.md' % (A_F0, A_F1)), 'w').write('# Checagem — garganta\n\n' + '\n'.join('- ' + x for x in LOG) + '\n')
