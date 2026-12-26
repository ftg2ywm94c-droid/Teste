# Mundo B — corte da terra embaixo do quintal: face vertical do solo (camadas, raízes, pedrinhas), túnel aberto ao meio,
# poço até o montinho, e o rato-toupeira-cego (Spalax): corpo cilíndrico, pelo curto e denso (pelo de verdade), cabeça em cunha,
# SEM olho visível (pele e pelo por cima), incisivos grandes para fora dos lábios, linha de cerdas claras na lateral da cabeça.
# Unidade: metro. Executado depois de base.py e mundo_a.py. Mundo B fica longe do quintal, em BX.
RB = random.Random(21)
BX = Vector((400.0, -400.0, 0.0))
TZ = -0.36; TR = 0.052; TY = 0.012; TH = math.sqrt(TR * TR - TY * TY)  # eixo do túnel um pouco atrás da face: abertura de meia-altura TH
                    # profundidade do eixo do túnel e raio
SX0, SX1, SY1, SZ0 = -0.75, 0.75, 0.6, -0.85
TUN_END = 0.70                             # o túnel termina numa parede de terra (frente de escavação)

# ---------------------------------------------------------------- materiais
def strata_mat():
    m, nt, out = node_mat('solo_corte')
    tc = texco(nt); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc, sep.inputs[0])
    wob = noise(nt, 3.0, 6, 0.6)
    zz = math_(nt, 'ADD', sep.outputs[2], math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', wob.outputs['Fac'], 0.5), 0.10))
    zr = math_(nt, 'MULTIPLY', zz, -1.0)
    col = ramp(nt, zr, [(0.0, (0.14, 0.10, 0.075)), (0.18, (0.18, 0.13, 0.095)), (0.30, (0.28, 0.20, 0.14)), (0.55, (0.31, 0.22, 0.15)), (0.68, (0.40, 0.32, 0.23)), (0.85, (0.47, 0.40, 0.30))])
    n1 = noise(nt, 25, 8, 0.7); n2 = noise(nt, 160, 10, 0.75); n3 = noise(nt, 600, 4, 0.6)
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 450; vo.inputs['Randomness'].default_value = 1.0; nt.links.new(tc, vo.inputs['Vector'])
    c = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', n1.outputs['Fac'], 0.5), 0.7), col.outputs['Color'], (0.62, 0.52, 0.40))
    c = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', n2.outputs['Fac'], 0.45), 0.8), c, (0.10, 0.07, 0.05))
    c = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'GREATER_THAN', n3.outputs['Fac'], 0.68), 0.35), c, (0.70, 0.62, 0.50))     # grãos claros
    b = P(nt, **{'Roughness': 0.95}); nt.links.new(c, b.inputs['Base Color'])
    h = math_(nt, 'ADD', math_(nt, 'MULTIPLY', n2.outputs['Fac'], 1.0), math_(nt, 'MULTIPLY', vo.outputs['Distance'], 0.5))
    bb = bump(nt, h, 0.8, 0.0015); nt.links.new(bb.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
strata_mat()
def tunnel_mat():
    m, nt, out = node_mat('tunel')
    n1 = noise(nt, 30, 8, 0.6); n2 = noise(nt, 160, 6, 0.6)
    col = ramp(nt, n1.outputs['Fac'], [(0.3, (0.24, 0.16, 0.11)), (0.7, (0.32, 0.22, 0.15))])
    b = P(nt, **{'Roughness': 0.8}); nt.links.new(col.outputs['Color'], b.inputs['Base Color'])
    bb = bump(nt, n2.outputs['Fac'], 0.4, 0.002); nt.links.new(bb.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
tunnel_mat()
plain('raiz', (0.58, 0.46, 0.32), 0.7, nsc=200, nstr=0.4)
plain('raiz_corte', (0.86, 0.80, 0.66), 0.8, nsc=300, nstr=0.2)
plain('pedrinha', (0.52, 0.47, 0.40), 0.7, nsc=80, nstr=0.6, ncol=(0.32, 0.29, 0.25))

def fur_mat():
    m, nt, out = node_mat('pelo_rato')
    hi = nt.nodes.new('ShaderNodeHairInfo')
    col = ramp(nt, hi.outputs['Intercept'], [(0.0, (0.15, 0.12, 0.10)), (0.55, (0.32, 0.27, 0.22)), (1.0, (0.50, 0.43, 0.35))])
    c = mixc(nt, math_(nt, 'MULTIPLY', hi.outputs['Random'], 0.35), col.outputs['Color'], (0.24, 0.19, 0.15))
    b = P(nt, **{'Roughness': 0.6, 'Specular IOR Level': 0.15})
    nt.links.new(c, b.inputs['Base Color']); nt.links.new(b.outputs[0], out.inputs[0])
fur_mat()
def bristle_mat():
    m, nt, out = node_mat('cerda')
    b = P(nt, **{'Base Color': (*L3((0.36, 0.33, 0.29)), 1), 'Roughness': 0.5, 'Specular IOR Level': 0.15})
    nt.links.new(b.outputs[0], out.inputs[0])
bristle_mat()
def skin_mat(name, col, sss=0.25):
    m, nt, out = node_mat(name)
    n1 = noise(nt, 900, 6, 0.6); n2 = noise(nt, 120, 6, 0.6)
    c = mixc(nt, math_(nt, 'MULTIPLY', n2.outputs['Fac'], 0.35), col, tuple(x * 0.7 for x in col))
    b = P(nt, **{'Roughness': 0.75, 'Subsurface Weight': sss, 'Subsurface Radius': (1.0, 0.4, 0.25), 'Subsurface Scale': 0.002, 'Specular IOR Level': 0.25})
    nt.links.new(c, b.inputs['Base Color'])
    bb = bump(nt, math_(nt, 'ADD', n1.outputs['Fac'], n2.outputs['Fac']), 0.4, 0.0004); nt.links.new(bb.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0])
skin_mat('pele_rato', (0.20, 0.15, 0.12), 0.15)            # pele sob o pelo (aparece pouco)
def shield_mat():
    m, nt, out = node_mat('focinho')
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1400; nt.links.new(texco(nt), vo.inputs['Vector'])
    n1 = noise(nt, 300, 6, 0.6); n2 = noise(nt, 2500, 4, 0.6)
    c = mixc(nt, math_(nt, 'MULTIPLY', n1.outputs['Fac'], 0.6), (0.48, 0.38, 0.34), (0.32, 0.24, 0.22))
    c = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'LESS_THAN', vo.outputs['Distance'], 0.12), 0.4), c, (0.30, 0.22, 0.20))   # sulcos do couro
    b = P(nt, **{'Roughness': 0.62, 'Subsurface Weight': 0.15, 'Subsurface Radius': (1, 0.4, 0.3), 'Subsurface Scale': 0.0008, 'Specular IOR Level': 0.35})
    nt.links.new(c, b.inputs['Base Color'])
    bb = bump(nt, math_(nt, 'ADD', math_(nt, 'MULTIPLY', vo.outputs['Distance'], 1.0), math_(nt, 'MULTIPLY', n2.outputs['Fac'], 0.5)), 0.6, 0.00012)
    nt.links.new(bb.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
shield_mat()
skin_mat('labio', (0.34, 0.29, 0.24), 0.1)
skin_mat('pata_rosa', (0.46, 0.35, 0.30), 0.3)             # patinha rosada, quase sem pelo                # lábio peludo (mesmo tom do pelo)
def enamel_mat():
    m, nt, out = node_mat('incisivo')
    tc = texco(nt); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc, sep.inputs[0])
    n1 = noise(nt, 400, 4, 0.5)
    c = mixc(nt, math_(nt, 'MULTIPLY', n1.outputs['Fac'], 0.35), (0.74, 0.47, 0.19), (0.58, 0.34, 0.12))   # esmalte laranja dos roedores
    b = P(nt, **{'Roughness': 0.22, 'Coat Weight': 0.3, 'Coat Roughness': 0.2, 'Subsurface Weight': 0.25, 'Subsurface Radius': (1, 0.8, 0.5), 'Subsurface Scale': 0.001})
    nt.links.new(c, b.inputs['Base Color']); nt.links.new(b.outputs[0], out.inputs[0])
enamel_mat()
plain('garra', (0.42, 0.36, 0.30), 0.35, coat=0.3, nsc=500, nstr=0.15)

# ---------------------------------------------------------------- bloco de solo em corte (face frontal em y = 0)
def bz(x, y):                              # superfície do terreno em cima do bloco
    return 0.01 * math.sin(x * 9 + y * 4) + 0.006 * math.sin(x * 23 - y * 17)
def front_hole(x, z):                      # o túnel cortado ao meio na face frontal
    return math.hypot(z - TZ, 0) < TR
nx, nz = 300, 170
V = []; F = []
xs = [SX0 + (SX1 - SX0) * i / nx for i in range(nx + 1)]; zs = [SZ0 + (0 - SZ0) * j / nz for j in range(nz + 1)]
from mathutils import noise as NZ
def face_y(x, z):                           # face levemente irregular (marcas de pá), nunca plana
    return 0.006 * NZ.noise(Vector((x * 9, z * 9, 0.5))) + 0.003 * NZ.noise(Vector((x * 40, z * 40, 2.0)))
for j, z in enumerate(zs):
    for i, x in enumerate(xs):
        zz = min(z, bz(x, 0)) if j == nz else z
        V.append(BX + Vector((x, face_y(x, zz), zz)))
for j in range(nz):
    for i in range(nx):
        a = j * (nx + 1) + i; F.append((a, a + 1, a + nx + 2, a + nx + 1))
FACE = mesh_obj('face_solo', V, F, 'solo_corte')
# túnel: meia-calha cortada na face (remove as faces do buraco e põe a calha)
bm = bmesh.new(); bm.from_mesh(FACE.data); bm.faces.ensure_lookup_table()
kill = [f for f in bm.faces if (f.calc_center_median() - BX).z > TZ - TR and (f.calc_center_median() - BX).z < TZ + TR and abs((f.calc_center_median() - BX).z - TZ) < TR * math.sqrt(max(0.0, 1 - 0)) and abs((f.calc_center_median() - BX).z - TZ) < TH * 0.995 and SX0 + 0.05 < (f.calc_center_median() - BX).x < TUN_END]
bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(FACE.data); bm.free()
# (TUN_END definido no topo)
nu, na = 260, 36
V = []; F = []
for i in range(nu + 1):
    x = SX0 + 0.05 + (TUN_END - SX0 - 0.05) * i / nu
    for k in range(na + 1):
        a0 = math.asin(TY / TR); a = -a0 + (math.pi + 2 * a0) * k / na    # de cima para baixo pelo lado de dentro, até a face (y = 0)
        rr = TR * (1 + 0.04 * NZ.noise(Vector((x * 30, a * 2, 0.0))) * max(0.0, math.cos(a))) if 0.05 < k / na < 0.95 else TR   # chão liso e batido, teto irregular
        yy = TY + rr * math.sin(a); zz = TZ + rr * math.cos(a)
        if k in (0, na): yy = face_y(x, zz) + 0.0005
        V.append(BX + Vector((x, yy, zz)))
for i in range(nu):
    for k in range(na):
        p = i * (na + 1) + k; F.append((p, p + na + 1, p + na + 2, p + 1))
TUNNEL = mesh_obj('tunel', V, F, 'tunel')
def normals_toward(ob, air):
    # normais apontando para o lado do ar (necessário para o teste de contato e para o sombreamento)
    me = ob.data
    for pg in me.polygons:
        c = ob.matrix_world @ pg.center
        if (air(c) - c).dot(ob.matrix_world.to_3x3() @ pg.normal) < 0: pg.flip()
    me.update()
normals_toward(TUNNEL, lambda c: Vector((c.x, BX.y + TY, BX.z + TZ)))
# frente de escavação (parede no fim do túnel) — meio disco
V = [BX + Vector((TUN_END, TY, TZ))]; F = []
for k in range(na + 1):
    a0 = math.asin(TY / TR); a = -a0 + (math.pi + 2 * a0) * k / na
    V.append(BX + Vector((TUN_END + 0.004 * NZ.noise(Vector((a * 3, 0, 0))), TY + TR * math.sin(a), TZ + TR * math.cos(a))))
for k in range(na): F.append((0, k + 1, k + 2))
DIGFACE = mesh_obj('frente_escavacao', V, F, 'tunel')
normals_toward(DIGFACE, lambda c: c - Vector((0.1, 0, 0)))
# laterais/topo do bloco (só para fechar quando a câmera sobe)
TOP = grid('topo_solo', SX0, SX1, 0.0, SY1, 150, 60, lambda x, y: bz(x, y), 'terra_seca'); TOP.location = BX
SIDE = box('fundo_solo', SX0, SX1, SY1 - 0.01, SY1, SZ0, 0.0, 'solo_corte'); SIDE.location = BX
# capim em cima do corte e montinho em cima do poço (x = 0.30)
BMX = 0.30
GRASS_B = hair_patch('capim_b', 0.0, 0.0, 0.72, 0.28, 2600, 0.15, 14, 'capim_seco', rr=0.0010, seed=17, avoid=(BMX, -0.30, MR * 0.9))
GRASS_B.location = BX + Vector((0, 0.30, 0)); GRASS_B.data.materials[0] = matget('terra_seca')
MB = grid('montinho_b', -0.34, 0.34, 0.0, 0.36, 90, 50, lambda x, y: max(0.0, mound_h(x, y) - 0.002), 'terra_fresca'); MB.location = BX + Vector((BMX, 0.0, 0.0))
# tampa do montinho no plano do corte (a terra solta do montinho aparece em seção)
xs_ = [-0.34 + 0.68 * i / 90 for i in range(91)]
V = [(x, 0.0, max(0.0, mound_h(x, 0.0) - 0.002)) for x in xs_] + [(x, 0.0, -0.004) for x in xs_]
F = [(i, i + 91, i + 92, i + 1) for i in range(90)]
MBC = mesh_obj('montinho_corte', V, F, 'terra_fresca'); MBC.location = BX + Vector((BMX, 0.0, 0.0))
# poço lateral do túnel até o montinho (meia-calha vertical aberta na face)
V = []; F = []
for i in range(41):
    z = TZ + TR * 0.6 + (0.0 - TZ - TR * 0.6) * i / 40; x0 = BMX - 0.05 * (i / 40)
    for k in range(25):
        a = math.pi * k / 24; V.append(BX + Vector((x0 + 0.032 * math.cos(a), 0.032 * math.sin(a) + 0.002, z)))
for i in range(40):
    for k in range(24):
        p = i * 25 + k; F.append((p, p + 1, p + 26, p + 25))
SHAFT = mesh_obj('poco', V, F, 'tunel')
bm = bmesh.new(); bm.from_mesh(FACE.data); bm.faces.ensure_lookup_table()
kill = []
for f in bm.faces:
    c = f.calc_center_median() - BX; zc = c.z
    if TZ + TR * 0.6 < zc < -0.002:
        u = (zc - (TZ + TR * 0.6)) / (0 - TZ - TR * 0.6); x0 = BMX - 0.05 * u
        if abs(c.x - x0) < 0.031: kill.append(f)
bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(FACE.data); bm.free()
# raízes: finas, penduradas no solo de cima; algumas cortadas rente à face (pontinhos claros)
def root(p, d, L, r, lvl):
    pts = [p]; q = p.copy()
    for k in range(10):
        d = (d + Vector((RB.uniform(-0.3, 0.3), RB.uniform(-0.05, 0.25), RB.uniform(-0.25, 0.05)))).normalized(); q = q + d * (L / 10); pts.append(q.copy())
    cu = bpy.data.curves.new('raiz', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 2; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for k, pp in enumerate(pts): sp.points[k].co = (*pp, 1); sp.points[k].radius = 1 - 0.7 * k / len(pts)
    ob = bpy.data.objects.new('raiz', cu); COL.objects.link(ob); cu.materials.append(matget('raiz'))
    if lvl < 2:
        for b in range(2): root(pts[RB.randint(3, 8)], (d + Vector((RB.uniform(-1, 1), 0.3, -0.3))).normalized(), L * 0.5, r * 0.55, lvl + 1)
for k in range(16):
    x = RB.uniform(SX0 + 0.05, SX1 - 0.05)
    if abs(x - BMX) < 0.08: continue
    root(BX + Vector((x, RB.uniform(0.004, 0.02), -0.005)), Vector((RB.uniform(-0.2, 0.2), 0.15, -1)).normalized(), RB.uniform(0.12, 0.30), RB.uniform(0.0015, 0.004), 0)
for k in range(45):                          # tocos de raiz cortados na face
    x = RB.uniform(SX0, SX1); z = RB.uniform(-0.32, -0.01)
    if abs(z - TZ) < TH + 0.01: continue
    bm = bmesh.new(); r = RB.uniform(0.0015, 0.004); bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r, radius2=r, depth=0.006)
    me = bpy.data.meshes.new('toco'); bm.to_mesh(me); bm.free(); me.materials.append(matget('raiz_corte'))
    o = bpy.data.objects.new('toco', me); COL.objects.link(o); o.location = BX + Vector((x, face_y(x, z) - 0.001, z)); o.rotation_euler = (math.pi / 2, 0, 0)
for k in range(160):                         # pedrinhas meio enterradas na face
    x = RB.uniform(SX0, SX1); z = RB.uniform(SZ0 + 0.02, -0.03)
    if abs(z - TZ) < TH + 0.012 and SX0 + 0.05 < x < TUN_END + 0.01: continue
    s = RB.uniform(0.002, 0.009) * (1.5 if z < -0.55 else 1.0)
    o = clod('pedrinha', BX + Vector((x, face_y(x, z) + s * 0.3, z)), s, 'pedrinha'); o.scale = (1, 0.8, 0.75)
# terra solta no chão do túnel atrás do rato (empurrada)
for k in range(60):
    x = RB.uniform(SX0 + 0.1, 0.1); a = RB.uniform(math.pi * 0.75, math.pi * 0.98)
    s = RB.uniform(0.003, 0.009); clod('migalha_t', BX + Vector((x, TY + TR * 0.95 * math.sin(a), TZ + TR * 0.95 * math.cos(a) + s * 0.4)), s, 'terra_fresca')

# ---------------------------------------------------------------- o rato-toupeira (eixo +X = focinho), comprimento ~20 cm
ML = 0.20
def prof(u):
    u = min(1.0, max(0.0, u))
    # largura e altura (meio-eixos) ao longo do corpo; cabeça larga e achatada, sem pescoço marcado
    w = 0.034 * min(1.0, (u / 0.16)) ** 0.55
    h = 0.029 * min(1.0, (u / 0.16)) ** 0.55
    if u > 0.62:
        k = (u - 0.62) / 0.38
        w *= 1.0 - 0.08 * k - 0.55 * max(0.0, (k - 0.72) / 0.28) ** 1.6
        h *= 1.0 - 0.30 * k - 0.45 * max(0.0, (k - 0.72) / 0.28) ** 1.4
    return w, h
def mole_mesh(name):
    """Spalax: corpo cilíndrico sem pescoço, cabeça LARGA e achatada em pá (tão larga quanto o corpo),
    ponta cortada reta onde fica o escudo nasal; queixo recuado. Elipsoides fundidos por remesh + suavização."""
    def lp(a_, b_, t): return a_ + (b_ - a_) * min(1.0, max(0.0, t))
    E = []
    x = -0.084
    while x <= 0.078:
        u = (x + 0.084) / 0.162
        w = 0.031 + 0.003 * math.sin(math.pi * min(1, u / 0.66))           # mais gordo no meio
        h = 0.028 + 0.002 * math.sin(math.pi * min(1, u / 0.66))
        zc = 0.0; rx = 0.022
        if u > 0.64:                                                        # cabeça: continua larga, achata por cima
            k = (u - 0.64) / 0.36
            w = lp(w, 0.0250, k ** 2.2); h = lp(h, 0.0125, k ** 1.1); zc = -0.0080 * k ** 1.3; rx = lp(0.022, 0.009, k ** 1.5)
        if u < 0.08:                                                        # traseiro arredondado, sem cauda
            k = 1 - u / 0.08; w *= 1 - 0.25 * k ** 2; h *= 1 - 0.25 * k ** 2
        E.append(((x, 0, zc), (rx, w, h)))
        x += 0.005
    E += [((0.050, s_ * 0.016, -0.010), (0.024, 0.016, 0.014)) for s_ in (-1, 1)]     # bochechas (músculos da mordida)
    bm = bmesh.new()
    for c, r in E:
        g = bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1.0)
        for v in g['verts']: v.co = Vector((c[0] + v.co.x * r[0], c[1] + v.co.y * r[1], c[2] + v.co.z * r[2]))
    me = bpy.data.meshes.new(name + '_raw'); bm.to_mesh(me); bm.free()
    tmp = bpy.data.objects.new(name + '_raw', me); COL.objects.link(tmp)
    rm = tmp.modifiers.new('rm', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.0011; rm.adaptivity = 0.0
    sm = tmp.modifiers.new('sm', 'LAPLACIANSMOOTH'); sm.lambda_factor = 1.2; sm.iterations = 12; sm.use_volume_preserve = True
    sm2 = tmp.modifiers.new('sm2', 'SMOOTH'); sm2.factor = 0.8; sm2.iterations = 25
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg)); bpy.data.objects.remove(tmp); bpy.data.meshes.remove(me)
    # ponta reta: achata a frente da cabeça num plano levemente inclinado (onde assenta o escudo nasal)
    xf = max(v.co.x for v in me2.vertices) - 0.0035
    for v in me2.vertices:
        lim = xf - 0.10 * (v.co.z + 0.006)                                  # plano inclinado: topo um pouco mais à frente
        if v.co.x > lim: v.co.x = lim + (v.co.x - lim) * 0.25
    me2.name = name; me2.materials.clear(); me2.materials.append(matget('pele_rato')); me2.shade_smooth()
    xs_ = [v.co.x for v in me2.vertices]; ys_ = [v.co.y for v in me2.vertices]; zs_ = [v.co.z for v in me2.vertices]
    print('MOLE dims', round(max(xs_) - min(xs_), 4), round(max(ys_) - min(ys_), 4), round(max(zs_) - min(zs_), 4), 'verts', len(xs_))
    o = bpy.data.objects.new(name, me2); COL.objects.link(o); return o
MOLE = mole_mesh('rato')
bx_ = max(v.co.x for v in MOLE.data.vertices); ZMIN = min(v.co.z for v in MOLE.data.vertices); print('MOLE nose x', bx_, len(MOLE.data.vertices))
# medidas da frente da cabeça (para encaixar escudo e dentes)
fr = [v.co for v in MOLE.data.vertices if v.co.x > bx_ - 0.004]
NZ0 = min(c.z for c in fr); NZ1 = max(c.z for c in fr); NW = max(abs(c.y) for c in fr)
print('ZM/escudo depois', ) if False else None
print('FRENTE z', round(NZ0, 4), round(NZ1, 4), 'meia-largura', round(NW, 4))
# escudo nasal: placa córnea larga e achatada (a "pá" com que ele empurra a terra), com as narinas embaixo
from mathutils.bvhtree import BVHTree as _BVH
MTREE = _BVH.FromPolygons([v.co.copy() for v in MOLE.data.vertices], [tuple(pg.vertices) for pg in MOLE.data.polygons])
def skin_x(y, z):
    h = MTREE.ray_cast(Vector((0.3, y, z)), Vector((-1, 0, 0)))
    return (h[0].x, h[1]) if h[0] is not None else (None, None)
SH_HW = NW * 0.74; SH_HH = (NZ1 - NZ0) * 0.21; SH_ZC = NZ0 + (NZ1 - NZ0) * 0.60
def shield():
    # escudo nasal: almofada córnea larga, em forma de rim, colada na frente achatada (raycast na pele)
    nu, nv = 48, 16; V = []; F = []; t = 0.0009
    for j in range(nv + 1):
        for i in range(nu):
            a_ = 2 * math.pi * i / nu; rr = j / nv; ca, sa = math.cos(a_), math.sin(a_)
            y = math.copysign(abs(ca) ** 0.5, ca) * SH_HW * rr
            z = math.copysign(abs(sa) ** 0.7, sa) * SH_HH * rr + 0.0012 * (y / SH_HW) ** 2   # borda de cima levemente em rim
            x0, n0 = skin_x(y, SH_ZC + z)
            if x0 is None: x0 = bx_ - 0.004
            V.append((x0 + t * (1 - rr ** 4) ** 0.5 + 0.00005, y, SH_ZC + z))
    F = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]
    o = mesh_obj('focinho', V, F, 'focinho'); o.parent = MOLE
    for pg in o.data.polygons: pg.use_smooth = True
    return o, SH_ZC, SH_HH
NOSE, NZC, NHH = shield()
plain('narina', (0.16, 0.09, 0.08), 0.6)
for s in (-1, 1):                                                             # narinas: fendas na borda de baixo do escudo
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.0010)
    me = bpy.data.meshes.new('narina'); bm.to_mesh(me); bm.free(); me.materials.append(matget('narina'))
    o = bpy.data.objects.new('narina', me); COL.objects.link(o); o.parent = MOLE
    zn = NZC - NHH * 0.55; o.location = (skin_x(s * SH_HW * 0.22, zn)[0] + 0.0011, s * SH_HW * 0.22, zn); o.scale = (0.35, 1.5, 0.30); o.rotation_euler = (-s * math.radians(18), 0, 0)
# incisivos: ENORMES, laranja na frente, saindo da boca por fora dos lábios (o lábio fecha atrás deles)
def incisor(name, base, dirz, length, w, d, bend=0.75):
    nu, na = 32, 16; V = []; F = []
    for i in range(nu + 1):
        u = i / nu; ang = u * bend
        cx = base[0] + length * math.sin(ang) / bend * 0.9
        cz = base[2] + dirz * length * (1 - math.cos(ang)) / bend * 0.9
        ww = w * (1 - 0.05 * u); dd = d * (1 - 0.15 * u) * (1 - 0.85 * max(0.0, (u - 0.80) / 0.20) ** 1.2)     # ponta em bisel (cinzel)
        tx, tz = math.cos(ang), dirz * math.sin(ang); nxp, nzp = -tz, tx
        for k in range(na):
            t = 2 * math.pi * k / na; ct, st_ = math.cos(t), math.sin(t)
            ey = math.copysign(abs(ct) ** 0.3, ct) * ww / 2; en = math.copysign(abs(st_) ** 0.3, st_) * dd / 2
            V.append((cx + nxp * en, base[1] + ey, cz + nzp * en))
    for i in range(nu):
        for k in range(na):
            a_ = i * na + k; b_ = i * na + (k + 1) % na; F.append((a_, b_, b_ + na, a_ + na))
    F.append(tuple(range(nu * na, nu * na + na)))
    o = mesh_obj(name, V, F, 'incisivo'); o.parent = MOLE
    for pg in o.data.polygons: pg.use_smooth = True
    return o
ZM = NZC - NHH - 0.0020                                                       # altura da boca, logo abaixo do escudo
print('BOCA ZM', round(ZM,4), 'escudo zc', round(NZC,4), 'hh', round(NHH,4), 'pele x', skin_x(0.0019, ZM - 0.004))
for s_ in (-1, 1):
    incisor('incisivo_sup', (skin_x(s_ * 0.0018, ZM)[0] - 0.003, s_ * 0.0018, ZM + 0.001), -1, 0.0120, 0.0031, 0.0024, 1.10)
    zch = NZ0 + 0.0009; xb = skin_x(s_ * 0.0022, ZM)[0] - 0.0030; print('INC INF', round(xb,4), round(zch,4), 'chin', round(NZ0,4)); incisor('incisivo_inf', (xb, s_ * 0.0016, zch), 1, 0.0130, 0.0027, 0.0022, 0.40)
# patinhas curtas com garras (aparecem embaixo)
for (px, s) in ((0.040, -1), (0.040, 1), (-0.055, -1), (-0.055, 1)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.0042)
    for v in bm.verts: v.co = Vector((v.co.x * 1.25, v.co.y * 0.75, v.co.z * 0.45))
    me = bpy.data.meshes.new('pata'); bm.to_mesh(me); bm.free(); me.materials.append(matget('pata_rosa')); me.shade_smooth()
    zb_ = min([v.co.z for v in MOLE.data.vertices if abs(v.co.x - px) < 0.006 and abs(v.co.y - s * 0.010) < 0.006] or [ZMIN])
    o = bpy.data.objects.new('pata', me); COL.objects.link(o); o.parent = MOLE; o.location = (px, s * 0.010, zb_ + 0.0015)
    for c in range(5):
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.0007, radius2=0.0001, depth=0.0045)
        me = bpy.data.meshes.new('garra'); bm.to_mesh(me); bm.free(); me.materials.append(matget('garra'))
        g = bpy.data.objects.new('garra', me); COL.objects.link(g); g.parent = MOLE; g.location = (px + 0.0062, s * 0.010 + (c - 2) * 0.0015, zb_ + 0.0010); g.rotation_euler = (0, math.radians(100), 0)
# pelo: denso e curto, deitado para trás; nada de olho (a pele e o pelo cobrem tudo)
MOLE.data.materials.append(matget('pelo_rato')); MOLE.data.materials.append(matget('cerda'))
vg_f = MOLE.vertex_groups.new(name='pelo'); vg_c = MOLE.vertex_groups.new(name='cerdas'); vg_l = MOLE.vertex_groups.new(name='comp')
for v in MOLE.data.vertices:
    x = v.co.x; u = (x + ML / 2) / ML
    dx = bx_ - v.co.x
    vg_f.add([v.index], 1.0 if dx > 0.006 else max(0.0, (dx - 0.0015) / 0.0045), 'REPLACE')
    vg_l.add([v.index], 0.55 + 0.45 * min(1.0, max(0.0, (dx - 0.006) / 0.05)), 'REPLACE')
    # linha de cerdas: do focinho até a lateral da cabeça, na altura da "bochecha"
    w, h = prof(u); side = abs(v.co.y) / max(w, 1e-4); zr = v.co.z / max(h, 1e-4)
    on = 1.0 if (0.84 < u < 0.96 and side > 0.9 and -0.05 < zr < 0.22) else 0.0
    vg_c.add([v.index], on, 'REPLACE')
def fur_sys(name, count, length, nchild, mat, vg, rr, rough=0.0, tangent=0.9, seed=1, clump=0.15):
    MOLE.modifiers.new(name, 'PARTICLE_SYSTEM'); ps = MOLE.particle_systems[-1]; st = ps.settings; st.name = name
    st.type = 'HAIR'; st.count = count; st.hair_length = length; st.use_advanced_hair = True; st.material_slot = mat; ps.seed = seed
    st.normal_factor = length * 0.25 * 0.35; st.tangent_factor = 0.0; st.object_align_factor = (-length * 0.25 * 0.94, 0.0, 0.0)   # pelo deitado para trás, rumo à cauda
    st.factor_random = length * 0.25 * 0.08
    st.child_type = 'INTERPOLATED'; st.child_percent = nchild; st.rendered_child_count = nchild; st.child_radius = 0.004
    st.roughness_1 = rough; st.roughness_1_size = 0.002; st.roughness_endpoint = rough * 0.5
    st.root_radius = rr * 100; st.tip_radius = 0.1; st.radius_scale = 0.01; st.render_step = 4; st.display_step = 2
    try: st.clump_factor = clump; st.clump_shape = 0.3
    except Exception: pass
    ps.vertex_group_density = vg
    if 'comp' in MOLE.vertex_groups: ps.vertex_group_length = 'comp'
    return ps
def fur_curves(name, n, length, r_root):
    """Pelo como curvas de verdade: raízes espalhadas por área na pele, cada fio penteado PARA TRÁS ao longo da superfície
    (componente -X projetada no plano tangente), nunca entrando na pele. Comprimento menor perto do focinho."""
    me = MOLE.data; me.calc_loop_triangles()
    tris = me.loop_triangles; V = np.array([v.co[:] for v in me.vertices]); Nv = np.array([v.normal[:] for v in me.vertices])
    T = np.array([t.vertices[:] for t in tris]); A = np.array([t.area for t in tris])
    rng = np.random.default_rng(7)
    idx = rng.choice(len(T), size=n * 2, p=A / A.sum())
    u = rng.random(n * 2); v = rng.random(n * 2); m = u + v > 1; u[m] = 1 - u[m]; v[m] = 1 - v[m]; w = 1 - u - v
    P0 = V[T[idx, 0]] * w[:, None] + V[T[idx, 1]] * u[:, None] + V[T[idx, 2]] * v[:, None]
    N0 = Nv[T[idx, 0]] * w[:, None] + Nv[T[idx, 1]] * u[:, None] + Nv[T[idx, 2]] * v[:, None]; N0 /= np.linalg.norm(N0, axis=1)[:, None]
    dx = bx_ - P0[:, 0]
    ey = P0[:, 1] / (SH_HW * 0.97); ez = (P0[:, 2] - SH_ZC) / (SH_HH * 0.95)
    inpad = (dx < 0.006) & (ey ** 2 + ez ** 2 < 1.0)
    keep = ~inpad                                                                      # sem pelo só no escudo nasal
    if WIN is not None:                                                                # janela do corte: sem pelo (com borda de fios cortados)
        dw = np.linalg.norm(P0 - np.array(WIN[0])[None, :], axis=1); keep &= dw > WIN[1] * 1.04
        rel = P0 - np.array(WIN[0])[None, :]                                           # fios à frente da janela deitam por cima dela: tirar
        ahead = (rel[:, 0] > 0) & (rel[:, 0] < 0.0045) & (np.hypot(rel[:, 1], rel[:, 2]) < WIN[1] * 1.15)
        keep &= ~ahead
    P0, N0, dx = P0[keep][:n], N0[keep][:n], dx[keep][:n]; n = len(P0)
    back = np.array([-1.0, 0.0, 0.0]); t = back[None, :] - N0 * (N0 @ back)[:, None]
    tn = np.linalg.norm(t, axis=1); bad = tn < 0.2
    t[bad] = np.cross(N0[bad], np.array([0, 1.0, 0])); t /= np.linalg.norm(t, axis=1)[:, None]
    jit = rng.normal(0, 0.18, size=(n, 3)); t = t + jit - N0 * ((t + jit) * N0).sum(1)[:, None]; t /= np.linalg.norm(t, axis=1)[:, None]
    L = length * (0.45 + 0.55 * np.clip((dx - 0.003) / 0.04, 0, 1)) * rng.uniform(0.75, 1.15, n)
    K = 5; pts = np.zeros((n, K, 3))
    for k in range(K):
        f = k / (K - 1); lift = 0.42 * (1 - f) + 0.12                                   # sai da pele inclinado e deita
        pts[:, k, :] = P0 + (N0 * (lift * f) + t * f) * L[:, None] + N0 * 0.00015
    cu = bpy.data.hair_curves.new(name); cu.add_curves([K] * n)
    cu.attributes['position'].data.foreach_set('vector', pts.reshape(-1).astype(np.float32))
    rad = np.tile(np.linspace(r_root, r_root * 0.25, K), n).astype(np.float32)
    if 'radius' not in cu.attributes: cu.attributes.new('radius', 'FLOAT', 'POINT')
    cu.attributes['radius'].data.foreach_set('value', rad)
    cu.materials.append(matget('pelo_rato'))
    ob = bpy.data.objects.new(name, cu); COL.objects.link(ob); ob.parent = MOLE
    print('PELO curvas', n); return ob
WIN = None
if os.environ.get('CUT', '0') == '1':
    # ---- corte por dentro: janela na lateral da cabeça (lado da câmera), pele e pelo abertos em seção, olho minúsculo enterrado
    from mathutils.bvhtree import BVHTree
    tr_ = BVHTree.FromPolygons([v.co.copy() for v in MOLE.data.vertices], [tuple(p.vertices) for p in MOLE.data.polygons])
    hit = tr_.ray_cast(Vector((0.066, -0.2, -0.003)), Vector((0, 1, 0)))
    WP, WN = hit[0], hit[1].normalized(); WR = 0.0042
    WIN = (tuple(WP), WR); WD = 0.0030                                # profundidade da janela
    def tissue_mat():
        m, nt, out = node_mat('tecido')
        sub = nt.nodes.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; nt.links.new(texco(nt), sub.inputs[0]); sub.inputs[1].default_value = WP
        dt = nt.nodes.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; nt.links.new(sub.outputs[0], dt.inputs[0]); dt.inputs[1].default_value = -WN
        dn = math_(nt, 'MULTIPLY', dt.outputs['Value'], 1000.0 / 3.0)               # 0 na pele, 1 no fundo da janela
        rim = ramp(nt, dn, [(0.0, (0.24, 0.19, 0.16)), (0.07, (0.24, 0.19, 0.16)), (0.09, (0.74, 0.48, 0.43)), (0.24, (0.78, 0.52, 0.46)), (0.27, (0.92, 0.84, 0.64)), (0.52, (0.90, 0.80, 0.60)), (0.56, (0.50, 0.12, 0.10)), (1.0, (0.46, 0.10, 0.09))])
        # fundo: músculo com fibras + glândula clara (lóbulos) em volta do olho
        tc_ = texco(nt); mpf = nt.nodes.new('ShaderNodeMapping'); mpf.inputs['Scale'].default_value = (1, 1, 1); nt.links.new(tc_, mpf.inputs[0])
        wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 900; wv.inputs['Distortion'].default_value = 3; wv.inputs['Detail'].default_value = 4; nt.links.new(mpf.outputs[0], wv.inputs['Vector'])
        musc = mixc(nt, math_(nt, 'MULTIPLY', wv.outputs['Fac'], 0.45), (0.52, 0.11, 0.09), (0.30, 0.05, 0.05))
        sub2 = nt.nodes.new('ShaderNodeVectorMath'); sub2.operation = 'SUBTRACT'; nt.links.new(texco(nt), sub2.inputs[0]); sub2.inputs[1].default_value = WP - WN * WD
        ln2 = nt.nodes.new('ShaderNodeVectorMath'); ln2.operation = 'LENGTH'; nt.links.new(sub2.outputs[0], ln2.inputs[0])
        vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 5000; nt.links.new(texco(nt), vo.inputs['Vector'])
        gland = mixc(nt, math_(nt, 'MULTIPLY', vo.outputs['Distance'], 1.2), (0.92, 0.80, 0.58), (0.70, 0.52, 0.34))
        gk = math_(nt, 'SUBTRACT', 1.0, math_(nt, 'MINIMUM', 1.0, math_(nt, 'MAXIMUM', 0.0, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', ln2.outputs['Value'], 0.0011), 2500.0))))
        flo = mixc(nt, gk, musc, gland)
        isfloor = math_(nt, 'MINIMUM', 1.0, math_(nt, 'MAXIMUM', 0.0, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', dn, 0.6), 6.0)))
        c = mixc(nt, isfloor, rim.outputs['Color'], flo)
        b = P(nt, **{'Roughness': 0.55, 'Subsurface Weight': 0.15, 'Subsurface Radius': (1, 0.3, 0.2), 'Subsurface Scale': 0.0004, 'Specular IOR Level': 0.25})
        nt.links.new(c, b.inputs['Base Color'])
        bb = bump(nt, math_(nt, 'ADD', math_(nt, 'MULTIPLY', wv.outputs['Fac'], 0.6), math_(nt, 'MULTIPLY', vo.outputs['Distance'], gk)), 0.5, 0.00006)
        nt.links.new(bb.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
    tissue_mat()
    MOLE.data.materials.append(matget('tecido'))
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=1.0, radius2=1.0, depth=2.0)
    cm = bpy.data.meshes.new('janela'); bm.to_mesh(cm); bm.free(); cm.materials.append(matget('tecido'))
    CUTTER = bpy.data.objects.new('janela', cm); COL.objects.link(CUTTER); CUTTER.parent = MOLE
    CUTTER.location = WP; CUTTER.rotation_mode = 'QUATERNION'; CUTTER.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(WN)
    CUTTER.scale = (WR, WR, WD)
    bvc = CUTTER.modifiers.new('bv', 'BEVEL'); bvc.width = 0.25; bvc.segments = 6; bvc.limit_method = 'ANGLE'
    bo = MOLE.modifiers.new('janela', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = CUTTER; bo.solver = 'EXACT'
    CUTTER.hide_render = True; CUTTER.hide_viewport = True
    # olho: globo de ~0,7 mm cortado ao meio no fundo da janela (esclera clara, RETINA rosa-magenta, vítreo, cristalino)
    def eye_mats():
        m, nt, out = node_mat('esclera'); b = P(nt, **{'Base Color': (*L3((0.86, 0.82, 0.78)), 1), 'Roughness': 0.3, 'Subsurface Weight': 0.3, 'Subsurface Scale': 0.0002, 'Coat Weight': 0.5}); nt.links.new(b.outputs[0], out.inputs[0])
        m, nt, out = node_mat('olho_corte')
        r = dist_from(nt, (0, 0, 0), (1 / 0.00035,) * 3)
        col = ramp(nt, r, [(0.0, (0.95, 0.90, 0.78)), (0.22, (0.95, 0.90, 0.78)), (0.24, (0.20, 0.22, 0.26)), (0.52, (0.20, 0.22, 0.26)), (0.56, (0.86, 0.12, 0.50)), (0.86, (0.86, 0.12, 0.50)), (0.89, (0.86, 0.82, 0.78))])
        b = P(nt, **{'Roughness': 0.25, 'Coat Weight': 0.6, 'Emission Strength': 0.0})
        nt.links.new(col.outputs['Color'], b.inputs['Base Color'])
        ret = math_(nt, 'MULTIPLY', math_(nt, 'GREATER_THAN', r, 0.55), math_(nt, 'LESS_THAN', r, 0.87))
        nt.links.new(col.outputs['Color'], b.inputs['Emission Color']); nt.links.new(math_(nt, 'MULTIPLY', ret, float(os.environ.get('RETGLOW', 0.4))), b.inputs['Emission Strength'])
        nt.links.new(b.outputs[0], out.inputs[0])
    eye_mats()
    ER = 0.00035
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=24, radius=ER)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_outer=True)
    edges = [e for e in bm.edges if e.is_boundary]; f = bmesh.ops.contextual_create(bm, geom=edges)['faces']
    em = bpy.data.meshes.new('olho'); em.materials.append(matget('esclera')); em.materials.append(matget('olho_corte'))
    for fc in f: fc.material_index = 1
    bm.to_mesh(em); bm.free(); em.shade_smooth()
    EYE = bpy.data.objects.new('olho', em); COL.objects.link(EYE); EYE.parent = MOLE
    floor = WP - WN * WD
    EYE.location = floor + WN * (ER * 0.15); EYE.rotation_mode = 'QUATERNION'; EYE.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(WN)
    # nervo óptico fininho saindo do fundo do olho para dentro (vai sumindo)
    plain('nervo', (0.92, 0.90, 0.84), 0.4, sss=0.3)
    cu = bpy.data.curves.new('nervo_optico', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.00006; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(3)
    p0 = EYE.location - WN * ER * 0.8
    for k, pp in enumerate((p0, p0 - WN * 0.0006 + Vector((-0.0008, 0, 0)), p0 - WN * 0.0012 + Vector((-0.002, 0, 0.0004)), p0 - WN * 0.0016 + Vector((-0.004, 0, 0.0008)))):
        sp.points[k].co = (*pp, 1); sp.points[k].radius = 1.0 - 0.25 * k
    NERVE = bpy.data.objects.new('nervo_optico', cu); COL.objects.link(NERVE); NERVE.parent = MOLE; cu.materials.append(matget('nervo'))
    print('CORTE janela', tuple(round(c, 4) for c in WP), 'normal', tuple(round(c, 3) for c in WN))
FUR = fur_curves('pelo_curvas', int(os.environ.get('FURN', 260000)), 0.0036, 0.00006)
def bristle_line():
    # linha de cerdas claras e duras do escudo nasal até a lateral da cabeça (marca registrada do Spalax)
    m, nt, out = node_mat('cerda_clara'); b = P(nt, **{'Base Color': (*L3((0.62, 0.56, 0.47)), 1), 'Roughness': 0.5, 'Specular IOR Level': 0.12}); nt.links.new(b.outputs[0], out.inputs[0])
    from mathutils.bvhtree import BVHTree
    tr_ = BVHTree.FromPolygons([v.co.copy() for v in MOLE.data.vertices], [tuple(pg.vertices) for pg in MOLE.data.polygons])
    rng = np.random.default_rng(7); pts = []; rad = []; nstr = 0
    for side in (-1, 1):
        for i in range(260):
            t = rng.random(); x = bx_ - 0.005 - t * 0.030; z = NZC + 0.0005 + t * 0.005 + rng.normal(0, 0.0006)
            hit = tr_.ray_cast(Vector((x, side * 0.2, z)), Vector((0, -side, 0)))
            if hit[0] is None: continue
            p0 = hit[0]; n = hit[1].normalized()
            if WIN is not None and (p0 - Vector(WIN[0])).length < WIN[1] * 3.2: continue     # no corte, cerdas não cruzam a janela
            L = (0.006 + 0.005 * (1 - t)) * (0.6 + 0.4 * rng.random())
            d = (Vector((-1.0, side * (0.5 + 0.5 * rng.random()), 0.35 * rng.normal())) ).normalized()
            for k in range(5):
                f = k / 4
                q = p0 + n * (0.0003 + 0.0012 * f) + d * L * f + Vector((0, 0, -0.0006 * f * f))
                pts.append(tuple(q)); rad.append(0.000022 * (1 - 0.7 * f))
            nstr += 1
    hc = bpy.data.hair_curves.new('cerdas'); hc.add_curves([5] * nstr)
    hc.attributes['position'].data.foreach_set('vector', np.array(pts, dtype=np.float32).ravel())
    if 'radius' not in hc.attributes: hc.attributes.new('radius', 'FLOAT', 'POINT')
    hc.attributes['radius'].data.foreach_set('value', np.array(rad, dtype=np.float32))
    hc.materials.append(matget('cerda_clara'))
    o = bpy.data.objects.new('cerdas', hc); COL.objects.link(o); o.parent = MOLE
    print('CERDAS', nstr)
    return o
BRISTLES = bristle_line()
# cerdas tiradas (pareciam pente branco): fur_sys('cerdas', 140, 0.008, 3, 'cerda', 'cerdas', 0.00005, rough=0.0003, tangent=1.6, seed=5, clump=0.0)
# posição no túnel: barriga no chão do túnel, focinho encostado na frente de escavação
MOLE.location = BX + Vector((TUN_END - ML / 2 - 0.055, TY, TZ - TR - ZMIN + 0.0008))   # barriga apoiada no chão do túnel
MOLE.rotation_euler = (0, math.radians(-2), 0)

def floor_pen(ob):
    # quanto o objeto entra no chão do túnel (cilindro de raio TR; o chão é liso, sem ruído)
    bpy.context.view_layer.update(); mw = ob.matrix_world; worst = -1.0
    for v in ob.data.vertices:
        w = mw @ v.co; r = math.hypot(w.y - (BX.y + TY), w.z - (BX.z + TZ)); worst = max(worst, r - TR)
    return worst
def rest_on_floor(ob, clear=0.0002):
    for _ in range(4):                                   # o chão é curvo: repetir até assentar
        d = floor_pen(ob) + clear
        if abs(d) < 0.00002: break
        if ob.parent: ob.location += ob.parent.matrix_world.to_3x3().inverted() @ Vector((0, 0, d))
        else: ob.location.z += d
rest_on_floor(MOLE, 0.0002)
for o in MOLE.children:
    if o.type == 'MESH' and o.name.startswith('pata'):
        o.location.z -= 0.002                            # desce a pata e encosta de volta no chão (0,2 mm de folga)
        rest_on_floor(o, 0.0002)
print('ASSENTADO rato %.2f mm' % (floor_pen(MOLE) * 1000), ' '.join('%s %.2f' % (o.name, floor_pen(o) * 1000) for o in MOLE.children if o.type == 'MESH' and o.name.startswith('pata')))

# ---------------------------------------------------------------- luz própria do corte (quente na frente, contorno atrás, preenchimento frio)
BKEY = light('AREA', 'b_key', tuple(BX + Vector((0.2, -0.9, 0.25))), 55, 0.6, (1.0, 0.96, 0.92), tuple(BX + Vector((0.45, 0, TZ))))
BFILL = light('AREA', 'b_fill', tuple(BX + Vector((-0.6, -0.8, -0.2))), 30, 0.8, (0.85, 0.9, 1.0), tuple(BX + Vector((0.4, 0, TZ))))
BRIM = light('AREA', 'b_rim', tuple(BX + Vector((0.75, -0.25, TZ + 0.12))), 6, 0.15, (1.0, 0.95, 0.88), tuple(BX + Vector((0.5, 0.02, TZ))))
print('MUNDO B OK')
