# Toupeira-europeia (Talpa europaea) igual às fotos do Bruno — corpo cilíndrico de veludo cinza-escuro, focinho
# rosado pelado e comprido com bigodinhos, olho escondido no pelo, e as MÃOS: pás rosadas enormes viradas para fora,
# 5 dedos curtos com garras marfim compridas + o osso falciforme (falso polegar) ao lado do polegar.
# A mão tem ossos de verdade por dentro (marfim; o falciforme em âmbar — código visual) e a pele vira raio-X
# (parâmetro XR na node "xr" do material pele_mao: 0 = pele opaca, 1 = translúcida com contorno).
# Unidade: metro. Eixo do bicho: +X = focinho, +Z = dorso. Executado depois de base.py (helpers).
RT = random.Random(5)
from mathutils.bvhtree import BVHTree

# ---------------------------------------------------------------- materiais
def fur_mat():
    m, nt, out = node_mat('pelo_toupeira')
    hi = nt.nodes.new('ShaderNodeHairInfo')
    col = ramp(nt, hi.outputs['Intercept'], [(0.0, (0.08, 0.08, 0.09)), (0.6, (0.17, 0.17, 0.18)), (1.0, (0.30, 0.30, 0.31))])
    c = mixc(nt, math_(nt, 'MULTIPLY', hi.outputs['Random'], 0.35), col.outputs['Color'], (0.12, 0.11, 0.11))
    b = P(nt, **{'Roughness': 0.42, 'Specular IOR Level': 0.35, 'Coat Weight': 0.0})       # veludo: brilho prateado suave
    nt.links.new(c, b.inputs['Base Color']); nt.links.new(b.outputs[0], out.inputs[0])
fur_mat()
def skin_pink(name, col, sss=0.35, wrinkle=1.0, bumpd=0.00012):
    m, nt, out = node_mat(name)
    n1 = noise(nt, 2600, 6, 0.6); n2 = noise(nt, 300, 6, 0.6)
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 2600; vo.inputs['Randomness'].default_value = 1.0; nt.links.new(texco(nt), vo.inputs['Vector'])
    c = mixc(nt, math_(nt, 'MULTIPLY', n2.outputs['Fac'], 0.45), col, tuple(x * 0.80 for x in col))
    c = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'LESS_THAN', vo.outputs['Distance'], 0.035), 0.18 * wrinkle), c, tuple(x * 0.82 for x in col))   # sulcos da pele
    b = P(nt, **{'Roughness': 0.5, 'Subsurface Weight': sss, 'Subsurface Radius': (1.0, 0.35, 0.22), 'Subsurface Scale': 0.0012, 'Specular IOR Level': 0.4, 'Coat Weight': 0.15, 'Coat Roughness': 0.35})
    nt.links.new(c, b.inputs['Base Color'])
    h = math_(nt, 'ADD', math_(nt, 'MULTIPLY', math_(nt, 'MINIMUM', vo.outputs['Distance'], 0.08), 4.0 * wrinkle), math_(nt, 'MULTIPLY', n1.outputs['Fac'], 0.5))
    bb = bump(nt, h, 0.35, bumpd); nt.links.new(bb.outputs['Normal'], b.inputs['Normal'])
    return m, nt, out, b
m_, nt_, out_, b_ = skin_pink('focinho_toupeira', (0.86, 0.56, 0.56), 0.4); nt_.links.new(b_.outputs[0], out_.inputs[0])
plain('narina_t', (0.30, 0.12, 0.13), 0.5)
# pele da mão com raio-X
def hand_skin_mat():
    m, nt, out, b = skin_pink('pele_mao', (0.93, 0.72, 0.68), 0.30, wrinkle=1.3, bumpd=0.00016)
    xr = value(nt, 'xr', 0.0)
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    # raio-X: centro transparente, contorno rosado (efeito de vidro fosco), sem ficar preto
    a_x = math_(nt, 'ADD', 0.10, math_(nt, 'MULTIPLY', math_(nt, 'POWER', lw.outputs['Facing'], 1.6), 0.75))
    alpha = math_(nt, 'ADD', math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1.0, xr), 1.0), math_(nt, 'MULTIPLY', xr, a_x))
    nt.links.new(alpha, b.inputs['Alpha'])
    e = math_(nt, 'MULTIPLY', xr, math_(nt, 'MULTIPLY', lw.outputs['Facing'], 0.6))                     # contorno levemente luminoso
    nt.links.new(e, b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (*L3((1.0, 0.72, 0.70)), 1)
    nt.links.new(b.outputs[0], out.inputs[0])
    m.surface_render_method = 'BLENDED' if hasattr(m, 'surface_render_method') else None
hand_skin_mat()
def bone_mat():
    m, nt, out = node_mat('osso_marfim')
    n1 = noise(nt, 1800, 8, 0.7); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 5000; nt.links.new(texco(nt), vo.inputs['Vector'])
    c = mixc(nt, math_(nt, 'MULTIPLY', n1.outputs['Fac'], 0.4), (0.93, 0.88, 0.76), (0.80, 0.72, 0.58))
    b = P(nt, **{'Roughness': 0.42, 'Subsurface Weight': 0.25, 'Subsurface Radius': (1, 0.8, 0.6), 'Subsurface Scale': 0.0005, 'Specular IOR Level': 0.45, 'Coat Weight': 0.2})
    nt.links.new(c, b.inputs['Base Color'])
    g = value(nt, 'glow', 0.0); nt.links.new(c, b.inputs['Emission Color']); nt.links.new(g, b.inputs['Emission Strength'])
    bb = bump(nt, math_(nt, 'ADD', math_(nt, 'MULTIPLY', vo.outputs['Distance'], 0.6), n1.outputs['Fac']), 0.35, 0.00005)   # porosidade
    nt.links.new(bb.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
bone_mat()
def amber_mat():
    m, nt, out = node_mat('osso_ambar')
    n1 = noise(nt, 1500, 8, 0.7)
    c = mixc(nt, math_(nt, 'MULTIPLY', n1.outputs['Fac'], 0.35), (1.00, 0.66, 0.18), (0.86, 0.46, 0.08))
    b = P(nt, **{'Roughness': 0.25, 'Transmission Weight': 0.35, 'Subsurface Weight': 0.5, 'Subsurface Radius': (1, 0.6, 0.2), 'Subsurface Scale': 0.0012, 'Coat Weight': 0.5, 'Coat Roughness': 0.15, 'IOR': 1.5})
    nt.links.new(c, b.inputs['Base Color'])
    g = value(nt, 'glow', 0.0); nt.links.new(c, b.inputs['Emission Color']); nt.links.new(g, b.inputs['Emission Strength'])
    bb = bump(nt, n1.outputs['Fac'], 0.25, 0.00004); nt.links.new(bb.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0])
amber_mat()
def claw_mat():
    m, nt, out = node_mat('garra_marfim')
    tc = texco(nt, 'UV')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc, sep.inputs[0])
    n1 = noise(nt, 900, 6, 0.6)
    # base mais rosada/opaca, ponta clara e translúcida (queratina), estrias longitudinais
    col = ramp(nt, sep.outputs[0], [(0.0, (0.84, 0.62, 0.56)), (0.30, (0.88, 0.78, 0.66)), (1.0, (0.95, 0.90, 0.80))])
    c = mixc(nt, math_(nt, 'MULTIPLY', n1.outputs['Fac'], 0.25), col.outputs['Color'], (0.78, 0.70, 0.58))
    b = P(nt, **{'Roughness': 0.28, 'Subsurface Weight': 0.45, 'Subsurface Radius': (1, 0.85, 0.65), 'Subsurface Scale': 0.0008, 'Coat Weight': 0.4, 'Coat Roughness': 0.2, 'Specular IOR Level': 0.5})
    nt.links.new(c, b.inputs['Base Color'])
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'; wv.inputs['Scale'].default_value = 12; wv.inputs['Distortion'].default_value = 2
    nt.links.new(tc, wv.inputs['Vector'])
    bb = bump(nt, math_(nt, 'ADD', math_(nt, 'MULTIPLY', wv.outputs['Fac'], 0.5), n1.outputs['Fac']), 0.25, 0.00004)
    nt.links.new(bb.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
claw_mat()
def whisker_mat():
    m, nt, out = node_mat('bigode_t'); b = P(nt, **{'Base Color': (*L3((0.80, 0.78, 0.74)), 1), 'Roughness': 0.35}); nt.links.new(b.outputs[0], out.inputs[0])
whisker_mat()
def fringe_mat():
    m, nt, out = node_mat('franja_mao'); b = P(nt, **{'Base Color': (*L3((0.86, 0.82, 0.76)), 1), 'Roughness': 0.4}); nt.links.new(b.outputs[0], out.inputs[0])
fringe_mat()

# ---------------------------------------------------------------- varredura: tubo ao longo de uma polilinha (osso, garra)
def sweep(name, pts, radii, up, mat, flat=1.0, nu=18, caps=True, uv=True):
    """pts: lista de Vector; radii: raio por ponto; up: vetor 'dorsal' (achatamento em up: flat<1).
    Pontas fechadas com polo (raio 0 no 1º/último ponto produz ponta)."""
    pts = [Vector(p) for p in pts]; n = len(pts); V = []; F = []; UV = []
    for i in range(n):
        t = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        u = (Vector(up) - t * Vector(up).dot(t)).normalized(); s = t.cross(u)
        for k in range(nu):
            a = 2 * math.pi * k / nu
            V.append(pts[i] + (s * math.cos(a) + u * math.sin(a) * flat) * radii[i])
    for i in range(n - 1):
        for k in range(nu):
            a, b = i * nu + k, i * nu + (k + 1) % nu
            F.append((a, b, b + nu, a + nu))
    if caps:
        V.append(pts[0] - (pts[1] - pts[0]).normalized() * radii[0] * 0.6); i0 = len(V) - 1
        V.append(pts[-1] + (pts[-1] - pts[-2]).normalized() * radii[-1] * 0.6); i1 = len(V) - 1
        for k in range(nu):
            F.append((i0, (k + 1) % nu, k)); F.append((i1, (n - 1) * nu + k, (n - 1) * nu + (k + 1) % nu))
    o = mesh_obj(name, V, F, mat)
    if uv:
        me = o.data; ul = me.uv_layers.new(name='UVMap')
        L = [0.0]
        for i in range(1, n): L.append(L[-1] + (pts[i] - pts[i - 1]).length)
        tot = max(L[-1], 1e-9)
        for poly in me.polygons:
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                if vi < n * nu: ul.data[li].uv = (L[vi // nu] / tot, (vi % nu) / nu)
                else: ul.data[li].uv = (0.0 if vi == n * nu else 1.0, 0.5)
    return o
def bone_seg(name, p0, p1, r, up, mat='osso_marfim', knob=1.35, waist=0.72, flat=0.8):
    """falange/metacarpo: cabeça e base mais largas (articulações), cintura no meio."""
    N = 14; P_ = []; R = []
    for i in range(N + 1):
        t = i / N; P_.append(Vector(p0).lerp(Vector(p1), t))
        e = min(t, 1 - t) / 0.5                                                  # 0 nas pontas, 1 no meio
        prof = waist + (knob - waist) * (1 - min(1.0, e * 2.2)) ** 2
        cap = math.sqrt(max(0.0, 1 - max(0.0, (abs(t - 0.5) - 0.44) / 0.06) ** 2))   # pontas arredondadas
        R.append(r * prof * max(0.18, cap))
    return sweep(name, P_, R, up, mat, flat=flat, nu=16)

# ---------------------------------------------------------------- MÃO (coordenadas locais: +Y dedos, -X lado do polegar, +Z dorso, -Z palma)
DIG = [  # (ângulo do raio em graus, comprimento metacarpo, falanges [prox, med, dist], raio)
    (-20, 0.0048, [0.0028, 0.0000, 0.0030], 0.00088),      # polegar (sem falange média) — dedos curtos e grossos
    (-8, 0.0058, [0.0029, 0.0021, 0.0031], 0.00090),
    (1, 0.0061, [0.0030, 0.0022, 0.0032], 0.00092),
    (10, 0.0057, [0.0028, 0.0020, 0.0031], 0.00088),
    (19, 0.0049, [0.0025, 0.0018, 0.0028], 0.00082),
]
BASE_X = [-0.0050, -0.0026, 0.0000, 0.0026, 0.0050]          # base dos metacarpos (punho largo)
CLAW_L = [0.0085, 0.0098, 0.0104, 0.0098, 0.0086]
def build_hand(name, mirror=1.0, curl=None, xr=0.0):
    """Monta a mão num Empty (origem no punho). curl: lista de 5 ângulos (graus) de flexão dos dedos (juntas).
    Devolve dict com objetos. mirror=-1 espelha (mão esquerda)."""
    curl = curl or [0, 0, 0, 0, 0]
    root = bpy.data.objects.new(name, None); COL.objects.link(root); root.empty_display_size = 0.01
    up = Vector((0, 0, 1)); parts = []; balls = []; claws = []; bones = []
    def M(v): return Vector((v[0] * mirror, v[1], v[2]))
    # punho: carpos (pedrinhas) + ponta do rádio/ulna
    carp = [(-0.0036, 0.0004), (-0.0013, 0.0006), (0.0010, 0.0006), (0.0033, 0.0004), (-0.0024, -0.0013), (0.0000, -0.0012), (0.0024, -0.0013), (-0.0011, -0.0030), (0.0012, -0.0030)]
    for k, (x, y) in enumerate(carp):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.00085)
        for v in bm.verts: v.co = Vector((v.co.x * 1.25, v.co.y * 0.95, v.co.z * 0.7)) * (0.85 + 0.25 * RT.random())   # carpos encaixados uns nos outros
        me = bpy.data.meshes.new(name + '_carpo'); bm.to_mesh(me); bm.free(); me.materials.append(matget('osso_marfim')); me.shade_smooth()
        o = bpy.data.objects.new(name + '_carpo%d' % k, me); COL.objects.link(o); o.parent = root; o.location = M((x, y, 0.0)); bones.append(o)
    for k, x in enumerate((-0.0026, 0.0026)):                                    # rádio e ulna (saem para dentro do braço)
        o = bone_seg(name + '_antebraco%d' % k, M((x, -0.0036, 0.0003)), M((x * 0.8, -0.0068, 0.0006)), 0.0011, up, knob=1.3, waist=0.85)   # só a ponta do rádio/ulna (o resto fica no pelo); o.parent = root; bones.append(o)
    balls.append(('ELLIPSOID', M((0.0, -0.0020, 0.0)), (0.0062, 0.0045, 0.0028), None))     # punho
    tips = []
    for d, (ang, lm, ph, r) in enumerate(DIG):
        a = math.radians(ang); dirv = Vector((math.sin(a), math.cos(a), 0.0))
        p = Vector((BASE_X[d], 0.0018, 0.0)); q = p + dirv * lm
        bones.append(bone_seg(name + '_metacarpo%d' % d, M(p), M(q), r, up))
        balls.append(('CAPSULE', M((p + q) / 2), (lm / 2, r * 2.15, r * 1.75), dirv))
        cur = q; cdir = dirv.copy(); flex = math.radians(curl[d])
        segs = [L for L in ph if L > 0]
        for j, L in enumerate(segs):
            # flexão: gira o segmento em torno do eixo lateral (dobra para a palma, -Z)
            ax = Vector((cdir.y, -cdir.x, 0.0)).normalized()
            cdir = (Matrix.Rotation(-flex, 3, ax) @ cdir).normalized()
            nxt = cur + cdir * L
            bones.append(bone_seg(name + '_falange%d_%d' % (d, j), M(cur + cdir * 0.0003), M(nxt), r * (0.92 - 0.08 * j), up, knob=1.3 if j < len(segs) - 1 else 1.15, waist=0.75))
            rr = r * (2.0 - 0.15 * j) if j < len(segs) - 1 else r * 1.75
            balls.append(('CAPSULE', M((cur + nxt) / 2), (L / 2 + 0.0002, rr, rr * 0.82), cdir.copy()))
            cur = nxt
        tips.append((cur.copy(), cdir.copy()))
        # garra: sai da ponta da última falange, curva para a palma, chata dos lados, ponta afiada
        CL = CLAW_L[d]; P_ = []; R = []
        base = cur - cdir * 0.0016; side = Vector((cdir.y, -cdir.x, 0.0)).normalized()
        for i in range(17):
            t = i / 16; bend = math.radians(28) * t ** 1.6
            dd = (Matrix.Rotation(-bend, 3, side) @ cdir).normalized()
            pt = base + cdir * (CL * t) * 0.92 + Vector((0, 0, -1)) * (CL * 0.22 * t ** 2.0)
            P_.append(M(pt)); R.append(r * 1.55 * (1 - t) ** 0.8 + 0.00004)
        cw = sweep(name + '_garra%d' % d, P_, R, Vector((0, 0, 1)), 'garra_marfim', flat=0.55, nu=14)   # garra larga e chata (pá)
        claws.append(cw)
    # osso falciforme (falso polegar): foice lisa, peça única, do punho até a borda da palma, colada ao polegar
    P_ = []; R = []
    for i in range(21):
        t = i / 20; a = math.radians(-12 - 40 * t)
        pt = Vector((-0.0068 - 0.0026 * math.sin(math.pi * t * 0.9), -0.0008 + 0.0118 * t, -0.0003))
        P_.append(M(pt)); R.append(0.00105 * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.6 * (1.15 - 0.45 * t) + 0.00010)
    falc = sweep(name + '_falciforme', P_, R, Vector((0, 0, 1)), 'osso_ambar', flat=0.55, nu=18)
    for i in range(0, 21, 4):
        balls.append(('BALL', P_[i] + Vector((0, 0, 0.0)), (0.0020 - 0.0006 * i / 20,) * 3, None))
    # palma larga (pá): elipsoide achatado cobrindo metacarpos e falciforme
    balls.append(('ELLIPSOID', M((-0.0006, 0.0068, -0.0001)), (0.0094, 0.0074, 0.0024), None))   # pá: cobre metacarpos e falanges de baixo
    for d in range(4):                                                                              # membrana entre os dedos (mão em pá)
        tp0, _ = tips[d]; tp1, _ = tips[d + 1]
        mid = (tp0 + tp1) / 2; base_ = Vector(((BASE_X[d] + BASE_X[d + 1]) / 2, 0.0018 + 0.0060, 0.0))
        c_ = base_.lerp(mid, 0.55); balls.append(('ELLIPSOID', M(c_), (0.0016, 0.0032, 0.0016), None))
    balls.append(('ELLIPSOID', M((-0.0056, 0.0050, -0.0002)), (0.0034, 0.0062, 0.0021), None))
    for o in bones + claws + [falc]:
        o.parent = root
    # ---- pele: metaball -> malha (fica opaca ou raio-X; carne e pele juntas)
    mb = bpy.data.metaballs.new(name + '_pele_mb'); mb.resolution = 0.028; mb.render_resolution = 0.028; mb.threshold = 0.6   # metaball tem resolução mínima 0,005: monta em escala x100
    mo = bpy.data.objects.new(name + '_pele_mb', mb); COL.objects.link(mo)
    for kind, c, s, dirv in balls:
        el = mb.elements.new(type=kind); el.co = Vector(c) * 100; el.stiffness = 2.0; s = tuple(x * 100 for x in s)
        if kind == 'BALL': el.radius = s[0] / 0.67
        else:
            el.radius = 1.0
            sx, sy, sz = s
            if kind == 'CAPSULE':
                el.radius = sy / 0.67; el.size_x = sx
                q = Vector((1, 0, 0)).rotation_difference(M(dirv)); el.rotation = q
                el.type = 'ELLIPSOID'; el.radius = 1.0; el.size_x = (sx + sy * 0.5) / 0.67; el.size_y = sy / 0.67; el.size_z = sz / 0.67
            else:
                el.size_x, el.size_y, el.size_z = sx / 0.67, sy / 0.67, sz / 0.67
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    sme = bpy.data.meshes.new_from_object(mo.evaluated_get(dg)); bpy.data.objects.remove(mo); bpy.data.metaballs.remove(mb)
    sme.transform(Matrix.Scale(0.01, 4)); sme.name = name + '_pele'; sme.materials.clear(); sme.materials.append(matget('pele_mao')); sme.shade_smooth()
    skin = bpy.data.objects.new(name + '_pele', sme); COL.objects.link(skin); skin.parent = root
    sm = skin.modifiers.new('suave', 'SMOOTH'); sm.factor = 0.6; sm.iterations = 4
    print('MAO', name, 'pele verts', len(sme.vertices), 'ossos', len(bones) + 1, 'garras', len(claws))
    return dict(root=root, skin=skin, bones=bones, falc=falc, claws=claws, tips=tips)

# ---------------------------------------------------------------- CORPO
def body_mesh(name):
    E = []; x = -0.072
    while x <= 0.068:
        u = (x + 0.072) / 0.140
        w = 0.024 + 0.006 * math.sin(math.pi * min(1, u / 0.75)) ** 1.2          # ombros fortes (músculos da braçada)
        h = 0.021 + 0.003 * math.sin(math.pi * min(1, u / 0.75))
        zc = 0.0; rx = 0.020
        if u > 0.62:                                                                 # cabeça: cone comprido até o focinho
            k = (u - 0.62) / 0.38
            w = lerp(w, 0.0046, k ** 0.95); h = lerp(h, 0.0042, k ** 0.9); zc = 0.004 * k; rx = lerp(0.02, 0.006, k)
        if u < 0.10:
            k = 1 - u / 0.10; w *= 1 - 0.3 * k ** 2; h *= 1 - 0.3 * k ** 2
        E.append(((x, 0, zc), (rx, w, h))); x += 0.004
    # focinho: tubo fino e comprido, levemente arrebitado na ponta
    for i in range(10):
        t = i / 9; E.append(((0.066 + 0.020 * t, 0, 0.0040 + 0.0012 * t), (0.004, 0.0038 - 0.0013 * t, 0.0034 - 0.0011 * t)))
    bm = bmesh.new()
    for c, r in E:
        g = bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=1.0)
        for v in g['verts']: v.co = Vector((c[0] + v.co.x * r[0], c[1] + v.co.y * r[1], c[2] + v.co.z * r[2]))
    me = bpy.data.meshes.new(name + '_raw'); bm.to_mesh(me); bm.free()
    tmp = bpy.data.objects.new(name + '_raw', me); COL.objects.link(tmp)
    rm = tmp.modifiers.new('rm', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.0008
    sm = tmp.modifiers.new('sm', 'LAPLACIANSMOOTH'); sm.lambda_factor = 1.0; sm.iterations = 10; sm.use_volume_preserve = True
    sm2 = tmp.modifiers.new('sm2', 'SMOOTH'); sm2.factor = 0.7; sm2.iterations = 15
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg)); bpy.data.objects.remove(tmp); bpy.data.meshes.remove(me)
    me2.name = name; me2.materials.clear(); me2.materials.append(matget('pelo_toupeira')); me2.materials.append(matget('focinho_toupeira'))
    for p in me2.polygons:
        p.material_index = 1 if p.center.x > 0.0785 else 0
    me2.shade_smooth()
    o = bpy.data.objects.new(name, me2); COL.objects.link(o); return o
def dark_skin():
    m, nt, out = node_mat('pele_sob_pelo'); b = P(nt, **{'Base Color': (*L3((0.10, 0.10, 0.11)), 1), 'Roughness': 0.8}); nt.links.new(b.outputs[0], out.inputs[0])
dark_skin()
MOLE = body_mesh('toupeira')
MOLE.data.materials[0] = matget('pele_sob_pelo')
NOSE_X = max(v.co.x for v in MOLE.data.vertices)
# narinas na ponta do focinho (viradas para a frente e um pouco para baixo)
for s in (-1, 1):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.0007)
    me = bpy.data.meshes.new('narina'); bm.to_mesh(me); bm.free(); me.materials.append(matget('narina_t')); me.shade_smooth()
    o = bpy.data.objects.new('narina', me); COL.objects.link(o); o.parent = MOLE
    o.location = (NOSE_X - 0.0006, s * 0.0011, 0.0050); o.scale = (0.5, 0.9, 1.3)
TREE = BVHTree.FromPolygons([v.co.copy() for v in MOLE.data.vertices], [tuple(p.vertices) for p in MOLE.data.polygons])
def fur_curves(name, n, length, r_root, seed=7):
    me = MOLE.data; me.calc_loop_triangles()
    V = np.array([v.co[:] for v in me.vertices]); Nv = np.array([v.normal[:] for v in me.vertices])
    T = np.array([t.vertices[:] for t in me.loop_triangles]); A = np.array([t.area for t in me.loop_triangles])
    rng = np.random.default_rng(seed); idx = rng.choice(len(T), size=n * 2, p=A / A.sum())
    u = rng.random(n * 2); v = rng.random(n * 2); m = u + v > 1; u[m] = 1 - u[m]; v[m] = 1 - v[m]; w = 1 - u - v
    P0 = V[T[idx, 0]] * w[:, None] + V[T[idx, 1]] * u[:, None] + V[T[idx, 2]] * v[:, None]
    N0 = Nv[T[idx, 0]] * w[:, None] + Nv[T[idx, 1]] * u[:, None] + Nv[T[idx, 2]] * v[:, None]; N0 /= np.linalg.norm(N0, axis=1)[:, None]
    keep = P0[:, 0] < 0.0782 + rng.normal(0, 0.0006, len(P0))                       # focinho pelado
    P0, N0 = P0[keep][:n], N0[keep][:n]; n = len(P0)
    back = np.array([-1.0, 0.0, 0.0]); t = back[None, :] - N0 * (N0 @ back)[:, None]
    tn = np.linalg.norm(t, axis=1); bad = tn < 0.2; t[bad] = np.cross(N0[bad], np.array([0, 1.0, 0])); t /= np.linalg.norm(t, axis=1)[:, None]
    jit = rng.normal(0, 0.35, size=(n, 3)); t = t + jit - N0 * ((t + jit) * N0).sum(1)[:, None]; t /= np.linalg.norm(t, axis=1)[:, None]
    dx = 0.0782 - P0[:, 0]
    L = length * (0.35 + 0.65 * np.clip(dx / 0.03, 0, 1)) * rng.uniform(0.8, 1.15, n)
    K = 5; pts = np.zeros((n, K, 3))
    for k in range(K):
        f = k / (K - 1); lift = 0.75 * (1 - f) + 0.25                                 # veludo: o pelo fica em pé e só deita na ponta
        pts[:, k, :] = P0 + (N0 * (lift * f) + t * f * 0.55) * L[:, None] + N0 * 0.0001
    cu = bpy.data.hair_curves.new(name); cu.add_curves([K] * n)
    cu.attributes['position'].data.foreach_set('vector', pts.reshape(-1).astype(np.float32))
    if 'radius' not in cu.attributes: cu.attributes.new('radius', 'FLOAT', 'POINT')
    cu.attributes['radius'].data.foreach_set('value', np.tile(np.linspace(r_root, r_root * 0.3, K), n).astype(np.float32))
    cu.materials.append(matget('pelo_toupeira'))
    ob = bpy.data.objects.new(name, cu); COL.objects.link(ob); ob.parent = MOLE; print('PELO', n); return ob
FUR = fur_curves('pelo', int(os.environ.get('FURN', 320000)), 0.0055, 0.00005)
def whiskers():
    pts = []; rad = []; ns = 0; rng = random.Random(3)
    for s in (-1, 1):
        for i in range(26):
            x = NOSE_X - 0.003 - rng.random() * 0.010; z = 0.0035 + rng.uniform(-0.0015, 0.0018)
            hit = TREE.ray_cast(Vector((x, s * 0.05, z)), Vector((0, -s, 0)))
            if hit[0] is None: continue
            p0 = hit[0]; L = rng.uniform(0.004, 0.010); d = Vector((0.35 + rng.random() * 0.5, s * (0.6 + rng.random() * 0.4), rng.uniform(-0.45, 0.2))).normalized()
            for k in range(6):
                f = k / 5; pts.append(tuple(p0 + d * L * f + Vector((0, 0, -0.0012 * f * f)))); rad.append(0.000016 * (1 - 0.8 * f))
            ns += 1
    hc = bpy.data.hair_curves.new('bigodes'); hc.add_curves([6] * ns)
    hc.attributes['position'].data.foreach_set('vector', np.array(pts, dtype=np.float32).ravel())
    if 'radius' not in hc.attributes: hc.attributes.new('radius', 'FLOAT', 'POINT')
    hc.attributes['radius'].data.foreach_set('value', np.array(rad, dtype=np.float32)); hc.materials.append(matget('bigode_t'))
    o = bpy.data.objects.new('bigodes', hc); COL.objects.link(o); o.parent = MOLE; return o
WHISK = whiskers()

# mãos: saem dos ombros, viradas para fora (palma para fora/trás), dedos para a frente
HANDS = {}
_S = Matrix(((1, 0, 0), (0, -1, 0), (0, 0, 1))); _D = Matrix(((-1, 0, 0), (0, 1, 0), (0, 0, 1)))
fwd = Vector((0.55, -0.60, 0.22)).normalized(); palm_out = Vector((0.55, -1.0, 0.10)).normalized()   # dedos para a frente e para cima, palma virada para fora (como na foto)
zl = -palm_out; zl = (zl - fwd * zl.dot(fwd)).normalized(); xl = fwd.cross(zl)
R_R = Matrix((xl, fwd, zl)).transposed()
for side, sgn in (('R', -1.0), ('L', 1.0)):
    h = build_hand('mao_' + side)
    r = h['root']; r.parent = MOLE
    r.location = (0.042, sgn * 0.024, -0.007)          # punho e antebraço escondidos no pelo
    if side == 'R': r.rotation_euler = R_R.to_euler(); r.scale = (1.45, 1.45, 1.45)
    else: r.rotation_euler = (_S @ R_R @ _D).to_euler(); r.scale = (-1.45, 1.45, 1.45)   # espelho (Cycles acerta as normais)
    HANDS[side] = h
def set_xr(v):
    nd = matget('pele_mao').node_tree.nodes.get('xr')
    if nd: nd.outputs[0].default_value = v
def set_glow(bone=0.0, amber=0.0):
    for mn, v in (('osso_marfim', bone), ('osso_ambar', amber)):
        nd = matget(mn).node_tree.nodes.get('glow')
        if nd: nd.outputs[0].default_value = v
print('TOUPEIRA OK nariz x', round(NOSE_X, 4))
