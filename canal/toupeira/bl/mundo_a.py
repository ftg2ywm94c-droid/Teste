# Mundo A — gramado de jardim com montinho de terra fresca e úmida (como a foto 1 do Bruno), manhã nublada suave,
# fundo de jardim desfocado (cerca viva, arbustos, flores). Unidade: metro. Executado depois de base.py.
RA = random.Random(7)
MOUND = Vector((0.0, 0.0, 0.0))
# ---------------------------------------------------------------- céu nublado (luz suave, sombras nunca pretas)
w = bpy.data.worlds.new('mundo'); sc.world = w; w.use_nodes = True; wn = w.node_tree; wn.nodes.clear()
wo = wn.nodes.new('ShaderNodeOutputWorld'); grad = wn.nodes.new('ShaderNodeTexGradient'); tcw = wn.nodes.new('ShaderNodeTexCoord')
sepw = wn.nodes.new('ShaderNodeSeparateXYZ'); wn.links.new(tcw.outputs['Generated'], sepw.inputs[0])
rw = wn.nodes.new('ShaderNodeValToRGB'); e = rw.color_ramp.elements
e[0].position = 0.45; e[0].color = (*L3((0.72, 0.74, 0.70)), 1); e[1].position = 0.75; e[1].color = (*L3((0.86, 0.89, 0.92)), 1)
wn.links.new(sepw.outputs[2], rw.inputs[0])
bgw = wn.nodes.new('ShaderNodeBackground'); bgw.inputs['Strength'].default_value = 1.1
wn.links.new(rw.outputs[0], bgw.inputs[0]); wn.links.new(bgw.outputs[0], wo.inputs[0]); WORLD_BG = bgw
SUN = light('SUN', 'sol_nublado', (-3.0, -4.0, 6.0), 1.6, 0, (1.0, 0.95, 0.88), (0, 0, 0)); SUN.data.angle = math.radians(18)   # sol atrás de nuvem: sombra macia

def plain(name, col, rough, coat=0.0, metal=0.0, nsc=40, nstr=0.25, ncol=None, sss=0.0):
    m, nt, out = node_mat(name)
    n1 = noise(nt, nsc, 8, 0.65)
    c = mixc(nt, math_(nt, 'MULTIPLY', n1.outputs['Fac'], nstr), col, ncol or tuple(x * 0.6 for x in col))
    b = P(nt, **{'Roughness': rough, 'Coat Weight': coat, 'Metallic': metal, 'Subsurface Weight': sss}); nt.links.new(c, b.inputs['Base Color'])
    bb = bump(nt, n1.outputs['Fac'], 0.3, 0.003); nt.links.new(bb.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0]); return m
def soil_mat(name, dark, light_, wet=0.0, scale=1.0):
    m, nt, out = node_mat(name)
    n1 = noise(nt, 18 * scale, 10, 0.7); n2 = noise(nt, 140 * scale, 6, 0.6); n3 = noise(nt, 900 * scale, 4, 0.6)
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 60 * scale; nt.links.new(texco(nt), vo.inputs['Vector'])
    col = ramp(nt, n1.outputs['Fac'], [(0.25, dark), (0.55, light_), (0.8, tuple(min(1, c * 1.12) for c in light_))])
    c2 = mixc(nt, math_(nt, 'MULTIPLY', vo.outputs['Distance'], 0.5), col.outputs['Color'], tuple(c * 0.7 for c in dark))
    c2 = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'GREATER_THAN', n3.outputs['Fac'], 0.66), 0.4), c2, tuple(min(1, c * 1.5) for c in light_))   # grãos
    b = P(nt, **{'Roughness': 0.9 - wet * 0.35}); nt.links.new(c2, b.inputs['Base Color'])
    bb = bump(nt, math_(nt, 'ADD', n2.outputs['Fac'], math_(nt, 'MULTIPLY', vo.outputs['Distance'], 0.6)), 0.8, 0.003)
    nt.links.new(bb.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0]); return m
soil_mat('terra_gramado', (0.20, 0.15, 0.10), (0.30, 0.23, 0.15))
soil_mat('terra_fresca', (0.17, 0.11, 0.075), (0.33, 0.22, 0.15), wet=0.45, scale=2.2)      # terra marrom-escura úmida (foto 1)
def grass_mat():
    m, nt, out = node_mat('grama')
    hi = nt.nodes.new('ShaderNodeHairInfo')
    col = ramp(nt, hi.outputs['Intercept'], [(0.0, (0.10, 0.20, 0.06)), (0.4, (0.24, 0.42, 0.12)), (1.0, (0.42, 0.58, 0.22))])
    c = mixc(nt, math_(nt, 'MULTIPLY', hi.outputs['Random'], 0.4), col.outputs['Color'], (0.30, 0.40, 0.14))
    b = P(nt, **{'Roughness': 0.5, 'Sheen Weight': 0.3}); nt.links.new(c, b.inputs['Base Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); nt.links.new(c, tr.inputs['Color'])
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.3; nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
grass_mat()
def leaf_mat(name, top, under):
    m, nt, out = node_mat(name)
    gi = nt.nodes.new('ShaderNodeNewGeometry'); oi = nt.nodes.new('ShaderNodeObjectInfo')
    c = mixc(nt, gi.outputs['Backfacing'], top, under)
    c = mixc(nt, math_(nt, 'MULTIPLY', oi.outputs['Random'], 0.35), c, tuple(x * 0.7 for x in top))
    b = P(nt, **{'Roughness': 0.5, 'Sheen Weight': 0.3}); nt.links.new(c, b.inputs['Base Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); nt.links.new(c, tr.inputs['Color'])
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.2; nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
leaf_mat('folha_cerca', (0.14, 0.26, 0.08), (0.30, 0.40, 0.18))
leaf_mat('folha_clara', (0.30, 0.44, 0.16), (0.42, 0.52, 0.24))
plain('flor_branca', (0.92, 0.90, 0.86), 0.5, sss=0.3)
plain('flor_rosa', (0.88, 0.50, 0.62), 0.5, sss=0.3)

def grid(name, x0, x1, y0, y1, nx, ny, f, mat):
    V = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 0) for j in range(ny + 1) for i in range(nx + 1)]
    V = [(x, y, f(x, y)) for x, y, _ in V]
    F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    return mesh_obj(name, V, F, mat)
def ground_h(x, y): return 0.006 * math.sin(x * 3.1 + 0.3) * math.cos(y * 2.3) + 0.003 * math.sin(x * 9.3 + y * 7.1)
GROUND = grid('chao', -12, 12, -6, 30, 240, 280, ground_h, 'terra_gramado')
# montinho: 12 cm de altura, raio 26 cm, torrões úmidos
MH = 0.12; MR = 0.26
from mathutils import noise as _nz
def mound_h(x, y):
    dx, dy = x - MOUND.x, y - MOUND.y; r = math.hypot(dx, dy); a = math.atan2(dy, dx)
    rr = MR * (1 + 0.12 * math.sin(3 * a + 0.5) + 0.07 * math.sin(7 * a + 1.3))
    u = max(0.0, 1 - (r / rr) ** 2)
    lump = 0.010 * _nz.noise(Vector((x * 30, y * 30, 0.3))) + 0.005 * _nz.noise(Vector((x * 90, y * 90, 1.7)))
    return MH * (u ** 0.8) + (lump * u ** 0.5 if u > 0 else 0)
MOUNDO = grid('montinho', -0.36, 0.36, -0.36, 0.36, 200, 200, lambda x, y: max(mound_h(x, y) - 0.003, ground_h(x, y) - 0.004), 'terra_fresca')
def clod(name, loc, r, mat='terra_fresca'):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
    for v in bm.verts:
        v.co = v.co * (0.75 + 0.5 * _nz.noise(v.co * (6 / r) + Vector((RA.random() * 9, 0, 0))) * 0.5 + 0.25 * RA.random()); v.co.z *= 0.7
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(matget(mat)); me.shade_smooth()
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob); ob.location = loc; ob.rotation_euler = (RA.random() * 6, RA.random() * 6, RA.random() * 6); return ob
CLODS = []
for k in range(1400):
    a = RA.uniform(0, 6.283); r = MR * 1.15 * math.sqrt(RA.random()); x, y = MOUND.x + r * math.cos(a), MOUND.y + r * math.sin(a)
    s_ = RA.uniform(0.0015, 0.0055) * (1.8 if RA.random() < 0.10 else 1.0)          # terra esfarelada: torrõezinhos
    CLODS.append(clod('torrao%03d' % k, (x, y, max(mound_h(x, y) - 0.003, ground_h(x, y) - 0.004) + s_ * 0.15), s_))   # assentado na malha do montinho (que fica 3 mm abaixo de mound_h)
def hair_patch(name, cx, cy, sx, sy, count, length, nchild, mat, rr=0.0010, avoid=None, seed=1):
    o = grid(name, cx - sx, cx + sx, cy - sy, cy + sy, max(2, int(sx * 8)), max(2, int(sy * 8)), lambda x, y: ground_h(x, y) - 0.002, 'terra_gramado')
    o.data.materials.append(matget(mat))
    if avoid:
        vg = o.vertex_groups.new(name='dens')
        for v in o.data.vertices:
            p = o.matrix_world @ v.co; d = math.hypot(p.x - avoid[0], p.y - avoid[1])
            vg.add([v.index], sstep(avoid[2], avoid[2] + 0.12, d), 'REPLACE')
    o.modifiers.new('grama', 'PARTICLE_SYSTEM'); ps = o.particle_systems[0]; st = ps.settings
    st.type = 'HAIR'; st.count = count; st.hair_length = length; st.use_advanced_hair = True; st.material_slot = mat; ps.seed = seed
    st.child_type = 'INTERPOLATED'; st.child_percent = nchild; st.rendered_child_count = nchild; st.child_length = 1.0; st.child_length_threshold = 0.4
    st.roughness_1 = 0.02 * length / 0.2; st.roughness_1_size = 0.3; st.roughness_endpoint = 0.3 * length; st.roughness_2 = 0.03 * length / 0.2; st.child_radius = 0.04
    st.normal_factor = length * 0.25; st.factor_random = 0.1 * length; st.use_rotations = True; st.phase_factor_random = 2.0
    st.root_radius = rr * 100; st.tip_radius = 0.05; st.radius_scale = 0.01; st.render_step = 4; st.display_step = 3
    if avoid: ps.vertex_group_density = 'dens'
    try: st.clump_factor = 0.25; st.clump_shape = 0.4
    except Exception: pass
    return o
GRASS_NEAR = hair_patch('grama_perto', 0.0, 0.0, 1.4, 1.4, 16000, 0.06, 14, 'grama', rr=0.0009, avoid=(MOUND.x, MOUND.y, MR * 1.1), seed=3)
GRASS_FAR = hair_patch('grama_longe', 0.0, 8.0, 10.0, 6.8, 120000, 0.07, 10, 'grama', rr=0.0012, seed=9)
# fundo: cerca viva e arbustos (só desfocado)
def bush(name, c, r, mat, n=350, leaf=0.05):
    bm = bmesh.new()
    for k in range(n):
        d = Vector((RA.gauss(0, 1), RA.gauss(0, 1), RA.gauss(0, 1))).normalized() * r * (0.6 + 0.4 * RA.random() ** 0.3)
        p = Vector(c) + Vector((d.x, d.y * 0.7, abs(d.z) * 1.1))
        g = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=leaf * (0.6 + 0.6 * RA.random()))
        for v in g['verts']: v.co = p + Vector((v.co.x, v.co.y, v.co.z * 0.35))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(matget(mat))
    o = bpy.data.objects.new(name, me); COL.objects.link(o); return o
BUSHES = []
for i in range(9):
    BUSHES.append(bush('cerca%d' % i, (-6 + i * 1.6 + RA.uniform(-0.3, 0.3), 7.5 + RA.uniform(-0.4, 0.4), 0.0), 1.0, 'folha_cerca', 500, 0.10))
for i in range(5):
    BUSHES.append(bush('arbusto%d' % i, (-2.5 + i * 1.3, 4.5 + RA.uniform(-0.5, 0.5), 0.0), 0.45, 'folha_clara', 300, 0.06))
for i in range(60):
    b = bpy.data.meshes.new('flor'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.025); bm.to_mesh(b); bm.free()
    b.materials.append(matget('flor_branca' if i % 3 else 'flor_rosa'))
    o = bpy.data.objects.new('flor%d' % i, b); COL.objects.link(o); o.location = (-3 + RA.random() * 6, 4.2 + RA.random() * 1.0, 0.25 + RA.random() * 0.4)
print('MUNDO A OK')
