# Mundo C — mãozinha do embrião da toupeira dentro do líquido (cenas 5 e 6).
# Placa rosada translúcida (a mão ainda em forma de remo) com os raios de cartilagem branco-azulada dos dedos
# aparecendo um a um (os dedos de verdade se formam primeiro); depois, do punho, brota o ossinho âmbar (o futuro
# osso falciforme) e cresce para o lado do polegar — o tecido em volta estufa para dar lugar a ele.
# Mesma orientação da mão do mundo D: dedos para +X, palma para -Y (câmera), lado do polegar para -Z.
# Executado depois de base.py / mundo_a.py / toupeira.py. Unidade: metro. state_C(t) posa tudo no tempo t.
RC = random.Random(23)
CX = Vector((0.0, -50.0, 0.0))

# ---------------------------------------------------------------- materiais
def emb_skin_mat():
    m, nt, out = node_mat('pele_embriao')
    n1 = noise(nt, 700, 6, 0.6); n2 = noise(nt, 90, 4, 0.5)
    c = mixc(nt, math_(nt, 'MULTIPLY', n2.outputs['Fac'], 0.35), (0.97, 0.74, 0.70), (0.90, 0.60, 0.58))
    b = P(nt, **{'Roughness': 0.28, 'Subsurface Weight': 0.9, 'Subsurface Radius': (1.0, 0.55, 0.45), 'Subsurface Scale': 0.003,
                 'Coat Weight': 0.6, 'Coat Roughness': 0.12, 'Specular IOR Level': 0.45})
    nt.links.new(c, b.inputs['Base Color'])
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    nt.links.new(math_(nt, 'ADD', 0.16, math_(nt, 'MULTIPLY', math_(nt, 'POWER', lw.outputs['Facing'], 1.5), 0.62)), b.inputs['Alpha'])
    nt.links.new(math_(nt, 'MULTIPLY', lw.outputs['Facing'], 0.45), b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (*L3((1.0, 0.74, 0.70)), 1)
    bb = bump(nt, n1.outputs['Fac'], 0.15, 0.00008); nt.links.new(bb.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0])
emb_skin_mat()
def cart_mat():
    m, nt, out = node_mat('cartilagem')
    n1 = noise(nt, 1600, 6, 0.6)
    c = mixc(nt, math_(nt, 'MULTIPLY', n1.outputs['Fac'], 0.3), (0.74, 0.84, 0.97), (0.60, 0.72, 0.90))
    b = P(nt, **{'Roughness': 0.32, 'Subsurface Weight': 0.6, 'Subsurface Radius': (0.6, 0.8, 1.0), 'Subsurface Scale': 0.0008, 'Coat Weight': 0.35, 'Coat Roughness': 0.2})
    nt.links.new(c, b.inputs['Base Color']); nt.links.new(c, b.inputs['Emission Color'])
    nt.links.new(value(nt, 'glow', 0.04), b.inputs['Emission Strength'])
    bb = bump(nt, n1.outputs['Fac'], 0.2, 0.00003); nt.links.new(bb.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0])
cart_mat()
def fluid_bg_mat():
    m, nt, out = node_mat('liquido_fundo')
    tc = texco(nt); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc, sep.inputs[0])
    n1 = noise(nt, 3.0, 4, 0.5)
    g = math_(nt, 'ADD', math_(nt, 'MULTIPLY', sep.outputs[2], 1.4), math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', n1.outputs['Fac'], 0.5), 0.5))
    col = ramp(nt, math_(nt, 'ADD', g, 0.5), [(0.0, (0.62, 0.36, 0.30)), (0.5, (0.82, 0.56, 0.46)), (1.0, (0.93, 0.74, 0.62))])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0; nt.links.new(col.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs[0])
fluid_bg_mat()
def particle_mat():
    m, nt, out = node_mat('particula')
    b = P(nt, **{'Base Color': (*L3((0.98, 0.88, 0.82)), 1), 'Roughness': 0.2, 'Alpha': 0.45, 'Emission Strength': 0.25, 'Transmission Weight': 0.4})
    b.inputs['Emission Color'].default_value = (*L3((1.0, 0.85, 0.78)), 1)
    nt.links.new(b.outputs[0], out.inputs[0])
particle_mat()

# ---------------------------------------------------------------- geometria (local: +X dedos, -Y palma/câmera, -Z polegar)
def LC(x, y, z): return CX + Vector((x, y, z))
# raios dos dedos: base (x, z), ângulo no plano XZ (graus, a partir de +X), comprimentos [metacarpo, falanges...]
RAYS = [(-0.0030, -0.0062, -30, [0.0040, 0.0026, 0.0024]),          # polegar (dedo de verdade, lado de baixo)
        (-0.0026, -0.0030, -13, [0.0050, 0.0028, 0.0021, 0.0022]),
        (-0.0024, 0.0002, 0, [0.0053, 0.0029, 0.0022, 0.0023]),
        (-0.0026, 0.0034, 13, [0.0050, 0.0027, 0.0020, 0.0021]),
        (-0.0030, 0.0064, 27, [0.0042, 0.0024, 0.0019, 0.0020])]
T_DIG = [15.00, 15.32, 15.62, 15.92, 16.22]          # cada raio começa a aparecer (narração: "os dedos de verdade se formam primeiro")
DIG_DUR = 0.95
def cyl_mesh(name, L, r, mat, knob=1.25):
    """bastão de cartilagem ao longo de +X local, base na origem (cresce com scale.x)."""
    N = 12; P_ = []; R = []
    for i in range(N + 1):
        t = i / N; P_.append(Vector((L * t, 0, 0)))
        e = min(t, 1 - t) / 0.5; prof = 0.82 + (knob - 0.82) * (1 - min(1.0, e * 2.4)) ** 2
        cap = math.sqrt(max(0.0, 1 - max(0.0, (abs(t - 0.5) - 0.43) / 0.07) ** 2)); R.append(r * prof * max(0.6, cap))
    o = sweep(name, P_, R, Vector((0, 0, 1)), mat, flat=0.85, nu=14, uv=False)
    return o
CART = []                                            # (objeto, t0, t1)
for d, (bx, bz, ang, segs) in enumerate(RAYS):
    a = math.radians(ang); dv = Vector((math.cos(a), 0, math.sin(a))); p = Vector((bx, 0.0, bz))
    t0 = T_DIG[d]; tot = sum(segs); acc = 0.0
    for j, L in enumerate(segs):
        o = cyl_mesh('cart_%d_%d' % (d, j), L + 0.0001, 0.00062 - 0.00005 * j, 'cartilagem')
        o.location = CX + p + dv * (acc - 0.00005); o.rotation_euler = Vector((1, 0, 0)).rotation_difference(dv).to_euler()
        ta = t0 + DIG_DUR * acc / tot; tb = t0 + DIG_DUR * (acc + L) / tot      # o raio cresce do punho para a ponta
        CART.append((o, ta, tb)); acc += L
CARP_C = []                                          # condensações do punho (aparecem antes dos dedos)
for k, (x, z) in enumerate([(-0.0062, -0.0050), (-0.0064, -0.0016), (-0.0064, 0.0018), (-0.0062, 0.0052), (-0.0088, -0.0032), (-0.0090, 0.0000), (-0.0088, 0.0032)]):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.00072)
    for v in bm.verts: v.co = Vector((v.co.x * 1.1, v.co.y * 0.75, v.co.z * 1.25))
    me = bpy.data.meshes.new('carpo_c'); bm.to_mesh(me); bm.free(); me.materials.append(matget('cartilagem')); me.shade_smooth()
    o = bpy.data.objects.new('carpo_c%d' % k, me); COL.objects.link(o); o.location = LC(x, 0.0, z); CARP_C.append((o, 14.85 + 0.05 * k, 15.35 + 0.05 * k))
# ossinho do punho que vira o falciforme: nasce num carpo do lado do polegar e cresce em foice para a borda da palma
FALC_PTS = []
for i in range(21):
    t = i / 20
    FALC_PTS.append(Vector((-0.0074 + 0.0118 * t, 0.0002, -0.0080 - 0.0038 * math.sin(math.pi * t * 0.85) - 0.0012 * t)))
T_FALC0, T_FALC1 = 18.30, 20.60                      # "Só depois um ossinho do punho cresce" — chega no "cresce" (20,07) com ~85%
def falc_grow(t):
    return bezier('pico_suave', (t - T_FALC0) / (T_FALC1 - T_FALC0))
FALC_C = [None]
def build_falc_c(g):
    if FALC_C[0] is not None:
        me = FALC_C[0].data; bpy.data.objects.remove(FALC_C[0]); bpy.data.meshes.remove(me); FALC_C[0] = None
    if g <= 0.01: return
    n = max(3, int(round(2 + 18 * g))); P_ = []; R = []
    tot = 0.0
    for i in range(20): tot += (FALC_PTS[i + 1] - FALC_PTS[i]).length
    want = tot * g; acc = 0.0; P_.append(FALC_PTS[0].copy())
    for i in range(20):
        seg = (FALC_PTS[i + 1] - FALC_PTS[i]).length
        if acc + seg >= want: P_.append(FALC_PTS[i].lerp(FALC_PTS[i + 1], (want - acc) / seg)); break
        P_.append(FALC_PTS[i + 1].copy()); acc += seg
    m_ = len(P_)
    for i in range(m_):
        u = i / max(1, m_ - 1)
        R.append((0.00078 * math.sin(math.pi * (0.08 + 0.84 * u)) ** 0.5 * (1.1 - 0.35 * u * g) + 0.00008) * (0.55 + 0.45 * g))
    o = sweep('falc_embriao', [CX + p for p in P_], R, Vector((0, 1, 0)), 'osso_ambar', flat=0.75, nu=16, uv=False)
    FALC_C[0] = o
    return o
# placa (pele do embrião): metaball -> malha, remontada no quadro (estufa onde o ossinho cresce)
EMB = [None]
def build_plate(t):
    if EMB[0] is not None:
        me = EMB[0].data; bpy.data.objects.remove(EMB[0]); bpy.data.meshes.remove(me); EMB[0] = None
    mb = bpy.data.metaballs.new('emb_mb'); mb.resolution = 0.030; mb.render_resolution = 0.030; mb.threshold = 0.6
    mo = bpy.data.objects.new('emb_mb', mb); COL.objects.link(mo)
    def add(kind, c, s, rot=None):
        el = mb.elements.new(type=kind); el.co = Vector(c) * 100; el.stiffness = 2.0; el.radius = 1.0
        if kind == 'BALL': el.radius = s[0] * 100 / 0.67
        else: el.size_x, el.size_y, el.size_z = (x * 100 / 0.67 for x in s)
        if rot is not None: el.rotation = rot
    add('ELLIPSOID', (-0.0215, 0, 0), (0.0150, 0.0034, 0.0052))                 # antebraço (sai do quadro à esquerda)
    add('ELLIPSOID', (-0.0072, 0, 0.0), (0.0052, 0.0028, 0.0094))               # punho
    add('ELLIPSOID', (0.0030, 0, 0.0001), (0.0102, 0.0019, 0.0124))             # remo da mão
    for d, (bx, bz, ang, segs) in enumerate(RAYS):                              # o tecido acompanha o raio que se forma
        g = sstep(T_DIG[d], T_DIG[d] + DIG_DUR, t); a = math.radians(ang); dv = Vector((math.cos(a), 0, math.sin(a)))
        L = sum(segs); c = Vector((bx, 0, bz)) + dv * (L * 0.62)
        add('ELLIPSOID', c, (L * 0.42, 0.0012 + 0.0004 * g, 0.0013 + 0.0003 * g), Vector((1, 0, 0)).rotation_difference(dv))
    g = falc_grow(t)
    if g > 0.01:                                                                # recheio entre o remo e o ossinho (sem furo no tecido fino)
        add('ELLIPSOID', (-0.0012, 0, -0.0085), (0.0062 * (0.5 + 0.5 * g), 0.0016, 0.0036))
    if g > 0.01:                                                                # o tecido estufa ao longo do ossinho que cresce
        k = max(1, int(round(20 * g)))
        for s0 in range(0, k, 2):                                               # gomos ao longo da curva do ossinho (segue a foice)
            pa, pb = FALC_PTS[s0], FALC_PTS[min(k, s0 + 2)]; dv = (pb - pa).normalized()
            add('ELLIPSOID', (pa + pb) / 2, ((pb - pa).length / 2 + 0.0011, 0.0016, 0.0018), Vector((1, 0, 0)).rotation_difference(dv))
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mo.evaluated_get(dg)); bpy.data.objects.remove(mo); bpy.data.metaballs.remove(mb)
    me.transform(Matrix.Scale(0.01, 4)); me.name = 'placa_embriao'; me.materials.clear(); me.materials.append(matget('pele_embriao')); me.shade_smooth()
    o = bpy.data.objects.new('placa_embriao', me); COL.objects.link(o); o.location = CX
    sm = o.modifiers.new('suave', 'SMOOTH'); sm.factor = 0.6; sm.iterations = 3
    EMB[0] = o; return o
# líquido: fundo esférico luminoso (nunca preto) + partículas lentas
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=0.6)
me = bpy.data.meshes.new('fundo_liquido'); bm.to_mesh(me); bm.free(); me.materials.append(matget('liquido_fundo'))
BACK_C = bpy.data.objects.new('fundo_liquido', me); COL.objects.link(BACK_C); BACK_C.location = CX
PARTS = []
pm = bpy.data.meshes.new('particula'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0); bm.to_mesh(pm); bm.free(); pm.materials.append(matget('particula')); pm.shade_smooth()
while len(PARTS) < 170:
    p = Vector((RC.uniform(-0.045, 0.045), RC.uniform(-0.07, 0.04), RC.uniform(-0.05, 0.05)))
    if abs(p.y) < 0.008 and abs(p.x) < 0.035 and abs(p.z) < 0.022: continue      # longe da mãozinha
    o = bpy.data.objects.new('particula%d' % len(PARTS), pm); COL.objects.link(o); r = RC.uniform(0.00018, 0.0007); o.scale = (r, r, r)
    PARTS.append((o, p, r, RC.uniform(0, 6.28), RC.uniform(0, 6.28), RC.uniform(0.15, 0.35)))
# luz: chave suave da esquerda-alto, contorno quente por trás (luz atravessa a placa), preenchimento frio
c0 = LC(0.0, 0.0, 0.0)
LIGHTS_C = [light('AREA', 'c_key', tuple(c0 + Vector((-0.16, -0.10, 0.14))), 4.0, 0.15, (1.0, 0.96, 0.92), tuple(c0)),
            light('AREA', 'c_fill', tuple(c0 + Vector((0.12, -0.18, -0.08))), 1.6, 0.25, (0.90, 0.94, 1.0), tuple(c0)),
            light('AREA', 'c_rim', tuple(c0 + Vector((0.03, 0.12, 0.05))), 2.5, 0.10, (1.0, 0.86, 0.78), tuple(c0))]
def state_C(t):
    for o, ta, tb in CART:
        g = bezier('freio', (t - ta) / max(0.05, tb - ta))
        o.hide_render = g <= 0.005; o.scale = (max(0.02, g), 0.35 + 0.65 * min(1.0, g * 2.5), 0.35 + 0.65 * min(1.0, g * 2.5))
    for o, ta, tb in CARP_C:
        g = bezier('freio', (t - ta) / (tb - ta)); o.hide_render = g <= 0.005; s_ = max(0.02, g); o.scale = (s_, s_, s_)
    build_falc_c(falc_grow(t)); build_plate(t)
    for o, p0, r, ph1, ph2, sp in PARTS:                                         # deriva lenta (sem velocidade constante: soma de senos)
        o.location = CX + p0 + Vector((0.0025 * math.sin(sp * t + ph1), 0.0020 * math.sin(0.7 * sp * t + ph2), 0.0018 * math.sin(0.9 * sp * t + ph1 + ph2) + 0.0010 * math.sin(0.23 * t + ph2)))
print('MUNDO C OK')
