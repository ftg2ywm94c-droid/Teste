# Mundo A — quintal de casa de pedra de vila do leste do Mediterrâneo (onde o Spalax vive), fim de tarde.
# Casa térrea de calcário em blocos, telhado plano com mureta, janela em arco, porta azul gasta, muro baixo de pedra,
# oliveira, canteiro de cebola, capim seco (pelo de verdade, partículas) e o montinho de terra fresca na origem.
# Unidade: metro. Executado depois de base.py.
RA = random.Random(7)
MOUND = Vector((0.0, 0.0, 0.0))

# ---------------------------------------------------------------- céu e sol
w = bpy.data.worlds.new('mundo'); sc.world = w; w.use_nodes = True; wn = w.node_tree; wn.nodes.clear()
wo = wn.nodes.new('ShaderNodeOutputWorld'); sky = wn.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'
for k, v in (('sun_elevation', math.radians(24)), ('sun_rotation', math.radians(205)), ('altitude', 200.0), ('air_density', 1.2), ('aerosol_density', 1.4), ('ozone_density', 1.0)):
    try: setattr(sky, k, v)
    except Exception as ex: print('sky', k, ex)
sky.sun_disc = False
bgw = wn.nodes.new('ShaderNodeBackground'); bgw.inputs['Strength'].default_value = 0.35
wn.links.new(sky.outputs[0], bgw.inputs[0]); wn.links.new(bgw.outputs[0], wo.inputs[0]); WORLD_BG = bgw
SUN = light('SUN', 'sol', (-9.0, -3.5, 5.0), 4.5, 0, (1.0, 0.86, 0.68), (0, 0, 0))
SUN.data.angle = math.radians(1.5)

# ---------------------------------------------------------------- materiais
def soil_mat(name, dark, light_, wet=0.0, scale=1.0):
    m, nt, out = node_mat(name)
    n1 = noise(nt, 18 * scale, 10, 0.7); n2 = noise(nt, 140 * scale, 6, 0.6)
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 60 * scale; nt.links.new(texco(nt), vo.inputs['Vector'])
    col = ramp(nt, n1.outputs['Fac'], [(0.25, dark), (0.55, light_), (0.8, tuple(min(1, c * 1.12) for c in light_))])
    c2 = mixc(nt, math_(nt, 'MULTIPLY', vo.outputs['Distance'], 0.5), col.outputs['Color'], tuple(c * 0.7 for c in dark))
    b = P(nt, **{'Roughness': 0.92 - wet * 0.3}); nt.links.new(c2, b.inputs['Base Color'])
    bb = bump(nt, math_(nt, 'ADD', n2.outputs['Fac'], math_(nt, 'MULTIPLY', vo.outputs['Distance'], 0.6)), 0.7, 0.004)
    nt.links.new(bb.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0]); return m
soil_mat('terra_seca', (0.50, 0.38, 0.25), (0.68, 0.55, 0.38))
soil_mat('terra_fresca', (0.30, 0.17, 0.11), (0.48, 0.28, 0.18), wet=0.4, scale=2.0)      # terra rossa recém-revirada
def hill_mat():
    m, nt, out = node_mat('colina')
    n1 = noise(nt, 0.05, 8, 0.6); n2 = noise(nt, 0.25, 4, 0.5)
    col = ramp(nt, n1.outputs['Fac'], [(0.35, (0.62, 0.50, 0.30)), (0.65, (0.74, 0.62, 0.40))])
    c = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'GREATER_THAN', n2.outputs['Fac'], 0.6), 0.5), col.outputs['Color'], (0.36, 0.38, 0.24))
    b = P(nt, **{'Roughness': 0.95}); nt.links.new(c, b.inputs['Base Color']); nt.links.new(b.outputs[0], out.inputs[0])
hill_mat()
soil_mat('terra_horta', (0.26, 0.17, 0.12), (0.40, 0.27, 0.19), wet=0.3)

def limestone():
    m, nt, out = node_mat('calcario')
    br = nt.nodes.new('ShaderNodeTexBrick'); br.offset = 0.5; br.squash = 1.0
    br.inputs['Scale'].default_value = 1.0; br.inputs['Mortar Size'].default_value = 0.012; br.inputs['Mortar Smooth'].default_value = 0.4
    br.inputs['Brick Width'].default_value = 0.55; br.inputs['Row Height'].default_value = 0.28; br.inputs['Bias'].default_value = 0.0
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp_ = nt.nodes.new('ShaderNodeMapping'); nt.links.new(tc.outputs['Object'], mp_.inputs[0])
    # projeção: usa X+Y para correr ao longo das duas paredes, Z para fiadas
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(mp_.outputs[0], sep.inputs[0])
    comb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(math_(nt, 'ADD', sep.outputs[0], sep.outputs[1]), comb.inputs[0]); nt.links.new(sep.outputs[2], comb.inputs[1])
    nt.links.new(comb.outputs[0], br.inputs['Vector'])
    br.inputs['Color1'].default_value = (*L3((0.86, 0.80, 0.68)), 1); br.inputs['Color2'].default_value = (*L3((0.78, 0.71, 0.58)), 1)
    br.inputs['Mortar'].default_value = (*L3((0.70, 0.66, 0.58)), 1)
    n1 = noise(nt, 6, 10, 0.75); n2 = noise(nt, 70, 8, 0.7)
    c = mixc(nt, math_(nt, 'MULTIPLY', n1.outputs['Fac'], 0.35), br.outputs['Color'], (0.66, 0.58, 0.46), 'MULTIPLY')
    c = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', n2.outputs['Fac'], 0.5), 0.6), c, (0.95, 0.92, 0.84))
    # manchas de umidade escuras perto do chão
    zz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], zz.inputs[0])
    low = math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1.0, math_(nt, 'MINIMUM', 1.0, math_(nt, 'MULTIPLY', zz.outputs[2], 2.2))), 0.35)
    c = mixc(nt, math_(nt, 'MULTIPLY', low, n1.outputs['Fac']), c, (0.48, 0.42, 0.34))
    b = P(nt, **{'Roughness': 0.88}); nt.links.new(c, b.inputs['Base Color'])
    bb = bump(nt, math_(nt, 'ADD', math_(nt, 'MULTIPLY', br.outputs['Fac'], -1.0), math_(nt, 'MULTIPLY', n2.outputs['Fac'], 0.5)), 0.8, 0.012)
    nt.links.new(bb.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
limestone()
def plain(name, col, rough, coat=0.0, metal=0.0, nsc=40, nstr=0.25, ncol=None, sss=0.0):
    m, nt, out = node_mat(name)
    n1 = noise(nt, nsc, 8, 0.65)
    c = mixc(nt, math_(nt, 'MULTIPLY', n1.outputs['Fac'], nstr), col, ncol or tuple(x * 0.6 for x in col))
    b = P(nt, **{'Roughness': rough, 'Coat Weight': coat, 'Metallic': metal, 'Subsurface Weight': sss}); nt.links.new(c, b.inputs['Base Color'])
    bb = bump(nt, n1.outputs['Fac'], 0.3, 0.003); nt.links.new(bb.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0]); return m
def painted_wood(name, col):
    m, nt, out = node_mat(name)
    mp_ = nt.nodes.new('ShaderNodeMapping'); mp_.inputs['Scale'].default_value = (30, 30, 1.5); nt.links.new(texco(nt), mp_.inputs[0])
    gr = nt.nodes.new('ShaderNodeTexNoise'); gr.inputs['Scale'].default_value = 2; gr.inputs['Detail'].default_value = 12; nt.links.new(mp_.outputs[0], gr.inputs['Vector'])
    wear = noise(nt, 9, 10, 0.75)
    wm = math_(nt, 'GREATER_THAN', wear.outputs['Fac'], 0.63)                               # tinta descascada mostra madeira cinza
    c = mixc(nt, wm, col, (0.46, 0.40, 0.32))
    c = mixc(nt, math_(nt, 'MULTIPLY', gr.outputs['Fac'], 0.25), c, tuple(x * 0.7 for x in col))
    b = P(nt, **{'Roughness': 0.6}); nt.links.new(c, b.inputs['Base Color'])
    bb = bump(nt, math_(nt, 'ADD', gr.outputs['Fac'], math_(nt, 'MULTIPLY', wm, 0.4)), 0.4, 0.002); nt.links.new(bb.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0])
painted_wood('porta_azul', (0.18, 0.40, 0.58)); painted_wood('janela_azul', (0.18, 0.40, 0.58))
plain('vidro_escuro', (0.05, 0.07, 0.08), 0.05, coat=1.0, nstr=0.05)
plain('cortina', (0.85, 0.80, 0.70), 0.9, sss=0.3)
plain('pedra_muro', (0.70, 0.64, 0.54), 0.9, nsc=25, nstr=0.5)
plain('vaso_barro', (0.62, 0.33, 0.20), 0.8, nsc=30, nstr=0.3)
plain('gerânio_folha', (0.18, 0.34, 0.12), 0.6, sss=0.2)
plain('gerânio_flor', (0.85, 0.12, 0.18), 0.5, sss=0.3)

def bark():
    m, nt, out = node_mat('casca_oliveira')
    mp_ = nt.nodes.new('ShaderNodeMapping'); mp_.inputs['Scale'].default_value = (6, 6, 1.2); nt.links.new(texco(nt), mp_.inputs[0])
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 5; nt.links.new(mp_.outputs[0], vo.inputs['Vector'])
    n1 = noise(nt, 12, 10, 0.7)
    col = ramp(nt, n1.outputs['Fac'], [(0.3, (0.26, 0.23, 0.20)), (0.7, (0.42, 0.39, 0.34))])
    c = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'LESS_THAN', vo.outputs['Distance'], 0.04), 0.7), col.outputs['Color'], (0.14, 0.12, 0.10))
    b = P(nt, **{'Roughness': 0.9}); nt.links.new(c, b.inputs['Base Color'])
    bb = bump(nt, math_(nt, 'ADD', vo.outputs['Distance'], math_(nt, 'MULTIPLY', n1.outputs['Fac'], 0.3)), 1.0, 0.02); nt.links.new(bb.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0])
bark()
def leaf_mat(name, top, under):
    m, nt, out = node_mat(name)
    gi = nt.nodes.new('ShaderNodeNewGeometry'); oi = nt.nodes.new('ShaderNodeObjectInfo')
    c = mixc(nt, gi.outputs['Backfacing'], top, under)
    c = mixc(nt, math_(nt, 'MULTIPLY', oi.outputs['Random'], 0.35), c, (0.42, 0.44, 0.30))
    b = P(nt, **{'Roughness': 0.5, 'Subsurface Weight': 0.0, 'Sheen Weight': 0.4, 'Sheen Tint': (*L3((0.85, 0.88, 0.80)), 1)})
    nt.links.new(c, b.inputs['Base Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); nt.links.new(c, tr.inputs['Color'])
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.18; nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
leaf_mat('folha_oliveira', (0.24, 0.31, 0.18), (0.62, 0.66, 0.56))        # verde-acinzentado em cima, prateado embaixo
leaf_mat('folha_cebola', (0.25, 0.42, 0.16), (0.32, 0.48, 0.20))

def grass_mat():
    m, nt, out = node_mat('capim_seco')
    hi = nt.nodes.new('ShaderNodeHairInfo')
    col = ramp(nt, hi.outputs['Intercept'], [(0.0, (0.30, 0.25, 0.14)), (0.35, (0.55, 0.45, 0.25)), (0.85, (0.70, 0.58, 0.36)), (1.0, (0.64, 0.54, 0.34))])
    c = mixc(nt, math_(nt, 'MULTIPLY', hi.outputs['Random'], 0.45), col.outputs['Color'], (0.55, 0.50, 0.30))
    c = mixc(nt, math_(nt, 'GREATER_THAN', hi.outputs['Random'], 0.93), c, (0.38, 0.40, 0.22))         # alguns fios ainda verde-oliva
    b = P(nt, **{'Roughness': 0.55, 'Sheen Weight': 0.3}); nt.links.new(c, b.inputs['Base Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); nt.links.new(c, tr.inputs['Color'])
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.25; nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
grass_mat()

# ---------------------------------------------------------------- chão (leve ondulação) — o montinho sai dele
def ground_h(x, y):
    h = 0.04 * math.sin(x * 0.7 + 0.3) * math.cos(y * 0.5) + 0.015 * math.sin(x * 2.3 + y * 1.7)
    r = math.hypot(x - MOUND.x, y - MOUND.y)
    return h - h * sstep(1.2, 0.0, r)                       # chão plano em volta do montinho (o montinho tem a sua forma)
def grid(name, x0, x1, y0, y1, nx, ny, f, mat):
    V = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 0) for j in range(ny + 1) for i in range(nx + 1)]
    V = [(x, y, f(x, y)) for x, y, _ in V]
    F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    return mesh_obj(name, V, F, mat)
GROUND = grid('chao', -60, 60, -40, 90, 240, 260, ground_h, 'terra_seca')
# colinas secas ao longe, com manchas de arbusto escuro (só fundo, desfocado)
def hill_h(x, y):
    d = y - 30
    return 0 if d < 0 else min(1.0, d / 120) ** 1.5 * (7 + 3 * math.sin(x * 0.03 + 1) + 1.5 * math.sin(x * 0.09))
HILLS = grid('colinas', -160, 160, 28, 200, 160, 90, hill_h, 'colina')

# montinho: perfil arredondado 18 cm, borda irregular, crista de terra solta
MH = 0.18; MR = 0.30
def mound_h(x, y, t=1.0):
    dx, dy = x - MOUND.x, y - MOUND.y; r = math.hypot(dx, dy); a = math.atan2(dy, dx)
    rr = MR * (1 + 0.12 * math.sin(3 * a + 0.5) + 0.07 * math.sin(7 * a + 1.3))
    u = max(0.0, 1 - (r / rr) ** 2)
    from mathutils import noise as _nz
    lump = 0.018 * _nz.noise(Vector((x * 18, y * 18, 0.3))) + 0.008 * _nz.noise(Vector((x * 55, y * 55, 1.7)))
    return (MH * t) * (u ** 0.85) + (lump * u if u > 0 else 0)
MOUNDO = grid('montinho', -0.42, 0.42, -0.42, 0.42, 110, 110, lambda x, y: mound_h(x, y) - 0.004, 'terra_fresca')
# torrões soltos em volta
def clod(name, loc, r, mat='terra_fresca'):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
    for v in bm.verts:
        n = v.co.normalized(); v.co = v.co * (0.75 + 0.5 * RA.random()); v.co.z *= 0.7
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(matget(mat)); me.shade_smooth()
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob); ob.location = loc; ob.rotation_euler = (RA.random() * 6, RA.random() * 6, RA.random() * 6); return ob
CLODS = []
for k in range(70):
    a = RA.uniform(0, 6.283); r = RA.uniform(0.18, 0.48); x, y = MOUND.x + r * math.cos(a), MOUND.y + r * math.sin(a)
    s = RA.uniform(0.006, 0.022); CLODS.append(clod('torrao%02d' % k, (x, y, max(mound_h(x, y), ground_h(x, y)) + s * 0.4), s))

for k in range(260):
    a = RA.uniform(0, 6.283); r = MR * math.sqrt(RA.random()) * 0.95; x, y = MOUND.x + r * math.cos(a), MOUND.y + r * math.sin(a)
    s_ = RA.uniform(0.004, 0.014); CLODS.append(clod('migalha%03d' % k, (x, y, mound_h(x, y) + s_ * 0.25), s_))
# ---------------------------------------------------------------- capim seco (pelo de verdade) — denso perto do montinho
def hair_patch(name, cx, cy, sx, sy, count, length, nchild, mat, rr=0.0012, avoid=None, seed=1, feather=False):
    o = grid(name, cx - sx, cx + sx, cy - sy, cy + sy, max(2, int(sx * 6)), max(2, int(sy * 6)), lambda x, y: ground_h(x, y) - 0.005, 'terra_seca')
    o.data.materials.append(matget(mat))
    if avoid:
        vg = o.vertex_groups.new(name='dens')
        for v in o.data.vertices:
            p = o.matrix_world @ v.co; d = math.hypot(p.x - avoid[0], p.y - avoid[1])
            edge = min(p.x - (cx - sx), (cx + sx) - p.x, p.y - (cy - sy), (cy + sy) - p.y)
            fade = sstep(0.0, 0.7, edge) if feather else 1.0
            vg.add([v.index], sstep(avoid[2], avoid[2] + 0.25, d) * fade, 'REPLACE')
    md = o.modifiers.new('capim', 'PARTICLE_SYSTEM'); ps = o.particle_systems[0]; st = ps.settings
    st.type = 'HAIR'; st.count = count; st.hair_length = length; st.use_advanced_hair = True
    st.material_slot = mat; ps.seed = seed
    st.child_type = 'INTERPOLATED'; st.child_percent = nchild; st.rendered_child_count = nchild; st.child_length = 1.0; st.child_length_threshold = 0.4
    st.kink = 'NO'; st.roughness_1 = 0.02 * length / 0.2; st.roughness_1_size = 0.3; st.roughness_endpoint = 0.35 * length; st.roughness_2 = 0.03 * length / 0.2; st.roughness_2_size = 0.5; st.child_radius = 0.05;
    st.length_random = 0.6 if hasattr(st, 'length_random') else 0
    st.normal_factor = length * 0.25; st.tangent_factor = 0.0; st.factor_random = 0.08 * length
    st.brownian_factor = 0.0; st.use_rotations = True; st.phase_factor_random = 2.0
    st.root_radius = rr * 100; st.tip_radius = 0.05; st.child_length_threshold = 0.3; st.radius_scale = 0.01
    st.display_step = 3; st.render_step = 4
    if avoid: ps.vertex_group_density = 'dens'
    try: st.clump_factor = 0.3; st.clump_shape = 0.4
    except Exception: pass
    return o
GRASS_NEAR = hair_patch('capim_perto', 0.0, 0.0, 1.6, 1.6, 9000, 0.15, 12, 'capim_seco', rr=0.0011, avoid=(MOUND.x, MOUND.y, MR * 0.95), seed=3, feather=True)
GRASS_FAR = hair_patch('capim_longe', 0.0, 22.0, 18.0, 12.5, 90000, 0.22, 8, 'capim_seco', rr=0.0014, seed=9)
GRASS_L = hair_patch('capim_esq', -9.5, 2.0, 6.0, 7.0, 30000, 0.2, 8, 'capim_seco', rr=0.0014, seed=11)
GRASS_MID = hair_patch('capim_meio', 0.3, 2.5, 4.5, 7.0, 60000, 0.16, 12, 'capim_seco', rr=0.0010, avoid=(MOUND.x, MOUND.y, MR * 0.95), seed=5)

# ---------------------------------------------------------------- casa de pedra
HX, HY = -1.5, 9.5          # canto frontal-esquerdo; a fachada olha para -Y
HW, HD, HH = 7.0, 5.5, 3.1
def box(name, x0, x1, y0, y1, z0, z1, mat):
    V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = mesh_obj(name, V, F, mat, smooth=False); return o
def bevel(o, w=0.02, seg=2):
    m = o.modifiers.new('bv', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'
def cut(o, cutter):
    m = o.modifiers.new('cut_' + cutter.name, 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = cutter; m.solver = 'EXACT'; hideo(cutter)
HOUSE = box('casa', HX, HX + HW, HY, HY + HD, -0.1, HH, 'calcario')
ROOF = box('laje', HX - 0.12, HX + HW + 0.12, HY - 0.12, HY + HD + 0.12, HH, HH + 0.18, 'calcario')
PARA = []
for (x0, x1, y0, y1) in ((HX - 0.12, HX + HW + 0.12, HY - 0.12, HY + 0.08), (HX - 0.12, HX - 0.12 + 0.2, HY + 0.09, HY + HD + 0.12), (HX + HW - 0.08, HX + HW + 0.12, HY + 0.09, HY + HD + 0.12)):
    PARA.append(box('mureta', x0, x1, y0, y1, HH + 0.18, HH + 0.62, 'calcario'))
for o in [ROOF] + PARA: bevel(o, 0.02)
# porta (com moldura em arco abatido) e janelas em arco
def arch_cutter(name, cx, w, z0, h, depth_y0, depth_y1):
    # retângulo + meia-elipse no alto, extrudado em Y
    pts = [(cx - w / 2, z0), (cx + w / 2, z0), (cx + w / 2, z0 + h - w / 2)]
    for k in range(1, 16):
        a = math.pi * k / 16; pts.append((cx + w / 2 * math.cos(a), z0 + h - w / 2 + w / 2 * math.sin(a)))
    pts.append((cx - w / 2, z0 + h - w / 2))
    n = len(pts); V = [(x, depth_y0, z) for x, z in pts] + [(x, depth_y1, z) for x, z in pts]
    F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = mesh_obj(name, V, F, 'calcario', smooth=False)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
DOOR_X = HX + 2.2; WIN_X = [HX + 4.6, HX + 6.1]
cut(HOUSE, arch_cutter('cut_porta', DOOR_X, 1.05, -0.05, 2.25, HY - 0.3, HY + 0.25))
for k, wx in enumerate(WIN_X): cut(HOUSE, arch_cutter('cut_jan%d' % k, wx, 0.85, 1.0, 1.35, HY - 0.3, HY + 0.25))
# folha da porta (recuada 20 cm), tábuas verticais
DOOR = arch_cutter('porta', DOOR_X, 1.03, -0.05, 2.23, HY + 0.18, HY + 0.24); DOOR.data.materials[0] = matget('porta_azul')
for k in range(5):
    x = DOOR_X - 0.5 + 0.2 * (k + 0.5); g = box('fresta%d' % k, x - 0.004, x + 0.004, HY + 0.175, HY + 0.18, 0.0, 2.0, 'vidro_escuro')
knob = bpy.data.meshes.new('macaneta'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.03); bm.to_mesh(knob); bm.free()
kn = bpy.data.objects.new('macaneta', knob); COL.objects.link(kn); kn.location = (DOOR_X + 0.38, HY + 0.15, 1.05); knob.materials.append(plain('ferro', (0.15, 0.13, 0.12), 0.5, metal=0.8))
# janelas: vidro escuro com cortina clara recuada + venezianas azuis abertas
for k, wx in enumerate(WIN_X):
    gl = arch_cutter('vidro%d' % k, wx, 0.84, 1.0, 1.34, HY + 0.22, HY + 0.23); gl.data.materials[0] = matget('vidro_escuro')
    ct = arch_cutter('cortina%d' % k, wx, 0.84, 1.0, 1.34, HY + 0.32, HY + 0.33); ct.data.materials[0] = matget('cortina')
    fr = box('peitoril%d' % k, wx - 0.52, wx + 0.52, HY - 0.10, HY + 0.22, 0.92, 1.0, 'calcario'); bevel(fr, 0.01)
    for sgn in (-1, 1):
        sh = box('veneziana%d%d' % (k, sgn), wx + sgn * 0.43 + (0 if sgn > 0 else -0.42), wx + sgn * 0.43 + (0.42 if sgn > 0 else 0), HY - 0.05, HY - 0.02, 1.0, 2.15, 'janela_azul')
        for s in range(14):
            z = 1.05 + s * 0.077; box('ripa', sh.bound_box[0][0] + sh.location.x + 0.02, sh.bound_box[6][0] + sh.location.x - 0.02, HY - 0.06, HY - 0.05, z, z + 0.012, 'vidro_escuro')
# degrau, vasos de barro com gerânio
STEP = box('degrau', DOOR_X - 0.75, DOOR_X + 0.75, HY - 0.45, HY + 0.02, -0.1, 0.16, 'calcario'); bevel(STEP, 0.015)
def pot(name, x, y, r, h):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r * 0.7, radius2=r, depth=h)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(matget('vaso_barro')); me.shade_smooth()
    o = bpy.data.objects.new(name, me); COL.objects.link(o); o.location = (x, y, h / 2 - 0.02)
    for k in range(40):
        a = RA.uniform(0, 6.28); rr = RA.uniform(0, r * 0.9)
        f = clod('ger_f', (x + rr * math.cos(a), y + rr * math.sin(a), h + RA.uniform(0.02, 0.2)), RA.uniform(0.03, 0.05), 'gerânio_folha'); f.scale = (1, 1, 0.35)
    for k in range(9):
        a = RA.uniform(0, 6.28); rr = RA.uniform(0, r * 0.8)
        clod('ger_flor', (x + rr * math.cos(a), y + rr * math.sin(a), h + RA.uniform(0.18, 0.3)), RA.uniform(0.025, 0.035), 'gerânio_flor')
    return o
pot('vaso1', DOOR_X - 0.95, HY - 0.35, 0.22, 0.42); pot('vaso2', DOOR_X + 0.95, HY - 0.3, 0.18, 0.34)

# ---------------------------------------------------------------- muro baixo de pedra seca (fundo/esquerda do quintal)
def stone_wall(name, p0, p1, h=0.75, th=0.45):
    p0, p1 = Vector((*p0, 0)), Vector((*p1, 0)); L = (p1 - p0).length; d = (p1 - p0).normalized(); nrm = Vector((-d.y, d.x, 0))
    z = 0.0; row = 0; objs = []
    while z < h:
        s = 0.0; rh = RA.uniform(0.16, 0.24)
        while s < L:
            sw = RA.uniform(0.25, 0.5); c = p0 + d * (s + sw / 2) + nrm * RA.uniform(-0.02, 0.02)
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
            for v in bm.verts: v.co = Vector((v.co.x * sw * RA.uniform(0.85, 1.0), v.co.y * th * RA.uniform(0.85, 1.0), v.co.z * rh * RA.uniform(0.85, 1.0)))
            me = bpy.data.meshes.new('pedra'); bm.to_mesh(me); bm.free(); me.materials.append(matget('pedra_muro'))
            o = bpy.data.objects.new('pedra', me); COL.objects.link(o); o.location = (c.x, c.y, z + rh / 2 + ground_h(c.x, c.y))
            o.rotation_euler = (RA.uniform(-0.05, 0.05), RA.uniform(-0.05, 0.05), math.atan2(d.y, d.x) + RA.uniform(-0.06, 0.06))
            b = o.modifiers.new('bv', 'BEVEL'); b.width = 0.03; b.segments = 3
            ds = o.modifiers.new('ds', 'DISPLACE'); tx = bpy.data.textures.get('pedra_tx') or bpy.data.textures.new('pedra_tx', 'CLOUDS'); tx.noise_scale = 0.08; ds.texture = tx; ds.strength = 0.02
            ss = o.modifiers.new('sub', 'SUBSURF'); ss.levels = 1; ss.render_levels = 2
            o.modifiers.move(2, 1)
            objs.append(o); s += sw + 0.015
        z += rh + 0.01; row += 1
    return objs
WALL = stone_wall('muro', (-3.2, 8.8), (-3.2, -4.0)) + stone_wall('muro2', (HX + HW + 0.4, 9.2), (HX + HW + 0.4, 4.0))

# ---------------------------------------------------------------- oliveira (tronco retorcido + copa de folhas instanciadas)
def olive(name, base, height=4.0, seed=2):
    R2 = random.Random(seed); base = Vector(base)
    cu = bpy.data.curves.new(name + '_tronco', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.0; cu.bevel_resolution = 4; cu.resolution_u = 8
    tips = []
    def branch(p, d, L, r, lvl):
        sp = cu.splines.new('BEZIER'); n = 5; sp.bezier_points.add(n - 1)
        q = p.copy()
        for k in range(n):
            bp = sp.bezier_points[k]; bp.co = q; bp.handle_left_type = bp.handle_right_type = 'AUTO'; bp.radius = r * (1 - 0.6 * k / (n - 1))
            d = (d + Vector((R2.uniform(-0.35, 0.35), R2.uniform(-0.35, 0.35), R2.uniform(-0.05, 0.25)))).normalized()
            q = q + d * (L / (n - 1))
        end = q - d * (L / (n - 1))
        if lvl < 3:
            for b in range(2 if lvl else 3):
                nd = (d + Vector((R2.uniform(-0.9, 0.9), R2.uniform(-0.9, 0.9), R2.uniform(0.1, 0.7)))).normalized()
                branch(end, nd, L * 0.62, r * 0.42, lvl + 1)
        else: tips.append(end)
    branch(base + Vector((0, 0, -0.1)), Vector((0.15, 0.1, 1)).normalized(), height * 0.42, 0.22, 0)
    ob = bpy.data.objects.new(name + '_tronco', cu); COL.objects.link(ob); cu.materials.append(matget('casca_oliveira'))
    # copa: emissor invisível (blobs em volta das pontas) + folhas instanciadas
    bm = bmesh.new()
    for t in tips:
        g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=R2.uniform(0.45, 0.75))
        for v in g['verts']: v.co = v.co * Vector((1, 1, 0.7)) + t + Vector((0, 0, 0.1))
    me = bpy.data.meshes.new(name + '_copa'); bm.to_mesh(me); bm.free()
    em = bpy.data.objects.new(name + '_copa', me); COL.objects.link(em)
    lm = bpy.data.meshes.new('folha'); L_, W_ = 0.07, 0.012
    V = [(0, 0, 0)] + [(L_ * k / 6, W_ * math.sin(math.pi * k / 6) * s, 0.002 * math.sin(math.pi * k / 6)) for s in (1, -1) for k in range(1, 6)] + [(L_, 0, 0)]
    F = [(0, 1, 6), (0, 6 + 5, 1)][:0]
    F = []
    up = [0] + list(range(1, 6)) + [11]; dn = [0] + list(range(6, 11)) + [11]
    for k in range(6): F.append((up[k], up[k + 1], dn[k + 1], dn[k]) if k not in (0, 5) else ((up[k], up[k + 1], dn[k + 1]) if k == 0 else (up[k], up[k + 1], dn[k])))
    lm.from_pydata(V, [], F); lm.materials.append(matget('folha_oliveira')); lm.shade_smooth()
    leaf = bpy.data.objects.new('folha_oliveira', lm); COL.objects.link(leaf); leaf.location = (0, -300, -300)
    em.modifiers.new('folhas', 'PARTICLE_SYSTEM'); ps = em.particle_systems[0]; st = ps.settings
    st.type = 'HAIR'; st.count = 26000; st.hair_length = 1.0; st.use_advanced_hair = True; st.render_type = 'OBJECT'; st.instance_object = leaf
    st.particle_size = 1.0; st.size_random = 0.4; st.use_rotations = True; st.rotation_mode = 'NOR'; st.rotation_factor_random = 0.6; st.phase_factor_random = 2.0
    st.emit_from = 'VOLUME'; st.distribution = 'RAND'; ps.seed = seed
    em.show_instancer_for_render = False
    return ob, em
OLIVE = olive('oliveira', (2.05, 3.3, 0.0), 3.8)

def cypress(x, y, h):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=h * 0.11, radius2=0.05, depth=h)
    for v in bm.verts:
        u = (v.co.z + h / 2) / h; rr = min(1.0, u * 6) ** 0.5 * (1 - u) ** 0.6
        k_ = 0.15 + 1.4 * rr; v.co.x *= k_; v.co.y *= k_
    me = bpy.data.meshes.new('cipreste'); bm.to_mesh(me); bm.free(); me.materials.append(matget('cipreste_m')); me.shade_smooth()
    o = bpy.data.objects.new('cipreste', me); COL.objects.link(o); o.location = (x, y, h / 2)
    ds = o.modifiers.new('ds', 'DISPLACE'); tx = bpy.data.textures.get('cip_tx') or bpy.data.textures.new('cip_tx', 'CLOUDS'); tx.noise_scale = 0.25; ds.texture = tx; ds.strength = 0.35
    sb = o.modifiers.new('sb', 'SUBSURF'); sb.levels = 1; sb.render_levels = 2; o.modifiers.move(1, 0)
plain('cipreste_m', (0.10, 0.17, 0.08), 0.8, nsc=8, nstr=0.5)
for k, (x, y, h) in enumerate(((-4.6, 17, 7.5), (-2.8, 19, 9), (7.8, 16, 8), (9.6, 18.5, 6.5), (12.5, 24, 7), (-9, 23, 8))): cypress(x, y, h)
olive('oliveira2', (-6.5, 15.5, 0), 4.5, seed=5); olive('oliveira3', (6.2, 21, 0), 4.0, seed=8); olive('oliveira4', (0.5, 26, 0), 4.2, seed=13)
# ---------------------------------------------------------------- canteiro de cebolas (horta) entre a casa e o montinho
BED = box('canteiro', -2.6, -0.6, 2.4, 4.0, -0.05, 0.05, 'terra_horta'); bevel(BED, 0.04, 3)
def onion(x, y):
    bulb = clod('cebola', (x, y, 0.06), 0.028, 'vaso_barro'); bulb.scale = (1, 1, 0.8)
    m = matget('folha_cebola')
    for k in range(5):
        a = RA.uniform(0, 6.28); tilt = RA.uniform(0.05, 0.35); L = RA.uniform(0.25, 0.42)
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=8, radius1=0.006, radius2=0.0012, depth=L)
        for v in bm.verts:
            u = (v.co.z + L / 2) / L; v.co.x += 0.06 * u * u      # leve curva para fora
        me = bpy.data.meshes.new('cebola_folha'); bm.to_mesh(me); bm.free(); me.materials.append(m); me.shade_smooth()
        o = bpy.data.objects.new('cebola_folha', me); COL.objects.link(o)
        o.location = (x, y, 0.07 + L / 2 * math.cos(tilt)); o.rotation_euler = (0, tilt, a)
for i in range(7):
    for j in range(3):
        onion(-2.4 + 0.3 * i + RA.uniform(-0.03, 0.03), 2.65 + 0.5 * j + RA.uniform(-0.03, 0.03))

# ---------------------------------------------------------------- luz de preenchimento suave (sombras nunca pretas)
FILL_A = light('AREA', 'fill_a', (6, -10, 5), 2500, 10, (0.80, 0.86, 1.0), (0, 3, 0.5))
print('MUNDO A OK')
