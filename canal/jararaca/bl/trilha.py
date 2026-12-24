# Jararaca, mundo de fora: trilha de mata (chão de folhas secas), a jararaca enrodilhada e a perna com tênis.
# Unidades em cm. Chão em z = 0. A cobra fica perto da origem; o pé pisa em +x.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
from mathutils import Vector
BX = Vector((0.0, 0.0, 0.0))
ENTRY = Vector((0.0, 0.0, -999.0))
exec(open(os.path.join(HERE, '_base.py')).read())
V = Vector
TEXD = os.path.join(os.path.dirname(HERE), 'tex')
def img(nt, f, non_color=False, coord=None, scale=1.0):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEXD, f), check_existing=True)
    if non_color: t.image.colorspace_settings.name = 'Non-Color'
    mp_ = nt.nodes.new('ShaderNodeMapping'); mp_.inputs['Scale'].default_value = (scale, scale, scale)
    nt.links.new(coord if coord is not None else texco(nt, 'UV'), mp_.inputs['Vector']); nt.links.new(mp_.outputs[0], t.inputs['Vector']); return t

# ================= CHÃO DE FOLHAS =================
m, nt, out = node_mat('ground'); co = texco(nt, 'Object')
mpg = nt.nodes.new('ShaderNodeMapping'); mpg.inputs['Scale'].default_value = (1 / 140.0,) * 3; nt.links.new(co, mpg.inputs['Vector'])
def gimg(f, nc=False):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEXD, f), check_existing=True)
    if nc: t.image.colorspace_settings.name = 'Non-Color'
    nt.links.new(mpg.outputs[0], t.inputs['Vector']); return t
gd = gimg('forest_leaves_02_diffuse_2k.jpg'); gn = gimg('forest_leaves_02_nor_gl_2k.jpg', True); gr = gimg('forest_leaves_02_rough_2k.jpg', True); gh = gimg('forest_leaves_02_disp_2k.jpg', True)
gcol = mixc(nt, 0.35, gd.outputs['Color'], (0.62, 0.42, 0.26), 'MULTIPLY')       # puxa o verde-musgo para folha seca
gcol = mixc(nt, 0.25, gcol, (0.55, 0.38, 0.22), 'HUE')
bg = P(nt, **{'Roughness': 0.85, 'Specular IOR Level': 0.3})
nt.links.new(gcol, bg.inputs['Base Color']); nt.links.new(gr.outputs['Color'], bg.inputs['Roughness'])
nmg = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(gn.outputs['Color'], nmg.inputs['Color'])
nt.links.new(bump(nt, gh.outputs['Color'], 0.4, 0.6, nmg.outputs['Normal']).outputs['Normal'], bg.inputs['Normal']); nt.links.new(bg.outputs[0], out.inputs[0])
GV = []; GF = []; NG = 120; SG = 420.0
for j in range(NG + 1):
    for i in range(NG + 1):
        x = -SG / 2 + SG * i / NG; y = -SG / 2 + SG * j / NG
        GV.append((x, y, 0.6 * math.sin(x * 0.05) * math.sin(y * 0.043) + 0.3 * math.sin(x * 0.13 + y * 0.09)))
for j in range(NG):
    for i in range(NG): a = j * (NG + 1) + i; GF.append((a, a + 1, a + NG + 2, a + NG + 1))
GROUND = mesh_obj('ground', GV, GF, 'ground')
def gz(x, y): return 0.6 * math.sin(x * 0.05) * math.sin(y * 0.043) + 0.3 * math.sin(x * 0.13 + y * 0.09)

# folhas secas 3D por cima (dão volume e escondem a cobra)
m, nt, out = node_mat('leaf'); co = texco(nt, 'UV')
sepl = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sepl.inputs[0])
oi = nt.nodes.new('ShaderNodeObjectInfo')
lc = ramp(nt, oi.outputs['Random'], [(0.0, (0.36, 0.22, 0.12)), (0.25, (0.55, 0.4, 0.22)), (0.5, (0.68, 0.56, 0.36)), (0.7, (0.42, 0.3, 0.18)), (0.85, (0.5, 0.48, 0.3)), (1.0, (0.3, 0.24, 0.16))])
nzl = noise(nt, 14, 6, 0.65, co); lcol = mixc(nt, 0.35, lc.outputs['Color'], nzl.outputs['Color'], 'OVERLAY')
spt = nt.nodes.new('ShaderNodeTexVoronoi'); spt.inputs['Scale'].default_value = 7; nt.links.new(co, spt.inputs['Vector'])
lcol = mixc(nt, ramp(nt, spt.outputs['Distance'], [(0.0, (0.6, 0.6, 0.6)), (0.12, (0, 0, 0))]).outputs['Color'], lcol, (0.22, 0.15, 0.1))
lcol = mixc(nt, 0.3, lcol, (0.45, 0.42, 0.38), 'MIX')
vein = math_(nt, 'ABSOLUTE', math_(nt, 'SUBTRACT', sepl.outputs['Y'], 0.5))
vm = nt.nodes.new('ShaderNodeMapRange'); vm.inputs['From Min'].default_value = 0.0; vm.inputs['From Max'].default_value = 0.025; nt.links.new(vein, vm.inputs['Value'])
lv = nt.nodes.new('ShaderNodeTexWave'); lv.inputs['Scale'].default_value = 9; lv.inputs['Distortion'].default_value = 1.5; nt.links.new(co, lv.inputs['Vector'])
lcol = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1.0, vm.outputs['Result']), 0.25), lcol, (0.8, 0.64, 0.42))
ev = nt.nodes.new('ShaderNodeMapRange'); ev.inputs['From Min'].default_value = 0.3; ev.inputs['From Max'].default_value = 0.5; nt.links.new(math_(nt, 'ABSOLUTE', math_(nt, 'SUBTRACT', sepl.outputs['Y'], 0.5)), ev.inputs['Value'])
lcol = mixc(nt, math_(nt, 'MULTIPLY', ev.outputs['Result'], 0.6), lcol, (0.2, 0.13, 0.08))
sv2 = nt.nodes.new('ShaderNodeTexWave'); sv2.inputs['Scale'].default_value = 6; sv2.inputs['Distortion'].default_value = 0.6
mp2 = nt.nodes.new('ShaderNodeMapping'); mp2.inputs['Rotation'].default_value = (0, 0, 0.6); nt.links.new(co, mp2.inputs['Vector']); nt.links.new(mp2.outputs[0], sv2.inputs['Vector'])
lcol = mixc(nt, math_(nt, 'MULTIPLY', ramp(nt, sv2.outputs['Fac'], [(0.0, (1, 1, 1)), (0.08, (0, 0, 0))]).outputs['Color'], 0.25), lcol, (0.78, 0.66, 0.48))
hn = noise(nt, 5, 4, 0.6, co); hole = math_(nt, 'GREATER_THAN', math_(nt, 'ADD', hn.outputs['Fac'], math_(nt, 'MULTIPLY', ev.outputs['Result'], 0.18)), 0.74)
bl_ = P(nt, **{'Roughness': 0.75, 'Subsurface Weight': 0.0, 'Specular IOR Level': 0.3})
nt.links.new(lcol, bl_.inputs['Base Color'])
nt.links.new(bump(nt, math_(nt, 'MULTIPLY_ADD', lv.outputs['Fac'], 0.3, vm.outputs['Result']), 0.25, 0.05).outputs['Normal'], bl_.inputs['Normal'])
tl = nt.nodes.new('ShaderNodeBsdfTranslucent'); nt.links.new(lcol, tl.inputs['Color']); ml = nt.nodes.new('ShaderNodeMixShader'); ml.inputs[0].default_value = 0.12
nt.links.new(bl_.outputs[0], ml.inputs[1]); nt.links.new(tl.outputs[0], ml.inputs[2])
trh = nt.nodes.new('ShaderNodeBsdfTransparent'); mh = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(hole, mh.inputs[0])
nt.links.new(ml.outputs[0], mh.inputs[1]); nt.links.new(trh.outputs[0], mh.inputs[2]); nt.links.new(mh.outputs[0], out.inputs[0])
def leaf_mesh(name, L, W, curl, tipc):
    Vl = []; Fl = []; UV = []; nu, nv = 18, 8
    for i in range(nu + 1):
        u = i / nu; half = W * 0.5 * math.sin(math.pi * u ** 0.85) ** 0.9 * (1 - 0.15 * u)
        for k in range(nv + 1):
            v = -1 + 2 * k / nv; y = half * v
            z = curl * (v * v) * W * 0.3 + tipc * u * u * L * 0.15 + 0.12 * math.sin(u * 11 + v * 4) + 0.08 * math.sin(u * 23 - v * 7) + 0.1 * abs(v) * math.sin(u * 17)
            Vl.append((u * L - L * 0.5, y, z)); UV.append((u, 0.5 + 0.5 * v))
    for i in range(nu):
        for k in range(nv): a = i * (nv + 1) + k; Fl.append((a, a + nv + 1, a + nv + 2, a + 1))
    ob = mesh_obj(name, Vl, Fl, 'leaf'); uvl = ob.data.uv_layers.new()
    for f in ob.data.polygons:
        for li in f.loop_indices: uvl.data[li].uv = UV[ob.data.loops[li].vertex_index]
    pass
    return ob
LEAVES = [leaf_mesh('lf%d' % i, L, W, c, t) for i, (L, W, c, t) in enumerate(((7, 3.2, 0.6, 0.4), (9, 4.5, 1.0, -0.3), (5, 2.4, 0.3, 0.8), (8, 2.2, 1.4, 0.2), (6, 4.0, 0.8, -0.6)))]
# espalha cópias (mesma malha) pelo chão: densas perto da cena, ralas longe
rl_ = random.Random(3); LEAFOBJS = []
for k in range(9000):
    rad = 220 * rl_.random() ** 1.8; ang = rl_.uniform(0, 6.28); x = 20 + rad * math.cos(ang); y = 30 + rad * math.sin(ang) * 1.3
    if math.hypot(x, y) < 16.5 or (24 < x < 60 and -8 < y < 8): continue
    src = LEAVES[k % len(LEAVES)]; o = bpy.data.objects.new('lfc%d' % k, src.data); COL.objects.link(o)
    o.location = (x, y, gz(x, y) + 0.15 + 0.6 * rl_.random()); o.rotation_euler = (rl_.uniform(-0.25, 0.25), rl_.uniform(-0.25, 0.25), rl_.uniform(0, 6.28))
    sz = rl_.uniform(0.3, 0.62); o.scale = (sz, sz, sz); LEAFOBJS.append(o)
for o in LEAVES: o.hide_render = True; o.location = (0, 0, -50)
# galhinhos
m, nt, out = node_mat('twig'); bt = P(nt, **{'Base Color': (*L3((0.3, 0.22, 0.15)), 1), 'Roughness': 0.8}); nt.links.new(bump(nt, noise(nt, 3, 8, 0.7, texco(nt)).outputs['Fac'], 0.5, 0.1).outputs['Normal'], bt.inputs['Normal']); nt.links.new(bt.outputs[0], out.inputs[0])
rt = random.Random(4)
for i in range(40):
    x0, y0 = rt.uniform(-120, 160), rt.uniform(-60, 200); a = rt.uniform(0, 6.28); L = rt.uniform(10, 40)
    if abs(x0) < 30 and abs(y0) < 30: continue
    pts = [(x0 + math.cos(a) * L * u + 1.5 * math.sin(u * 7 + i), y0 + math.sin(a) * L * u, gz(x0, y0) + 0.5 + 0.3 * math.sin(u * 5)) for u in np.linspace(0, 1, 12)]
    tube('twig%d' % i, pts, rt.uniform(0.2, 0.5), 'twig', 8, ymin=None)

# plantas e galhos reais (Poly Haven, CC0)
def gltf(name):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(TEXD, name, name + '_1k.gltf'))
    obs = [o for o in bpy.data.objects if o not in before]; root = bpy.data.objects.new(name + '_root', None); COL.objects.link(root)
    for o in obs:
        if o.parent is None: o.parent = root
    return root, obs
def place(name, loc, rotz, sc_):
    r, obs = gltf(name); r.location = loc; r.rotation_euler = (0, 0, rotz); r.scale = (sc_,) * 3; return r
for k, (x, y, rz, s_) in enumerate(((-70, 110, 0.3, 75), (40, 140, 1.7, 85), (120, 100, 2.6, 80), (-20, 170, 4.0, 95), (95, 190, 0.9, 100), (-110, 60, 5.1, 70))):
    place('fern_02', (x, y, gz(x, y)), rz, s_)
for k, (x, y, rz, s_) in enumerate(((-45, 60, 0.4, 70), (95, 45, 2.2, 60), (15, 110, 3.3, 80))):
    place('dry_branches_medium_01', (x, y, gz(x, y)), rz, s_)
# ================= JARARACA =================
# escamas: Voronoi alongado no espaço (s = cm ao longo do corpo, a = ângulo em volta); manchas em "V" invertido nos flancos
m, nt, out = node_mat('snake')
au = nt.nodes.new('ShaderNodeAttribute'); au.attribute_type = 'GEOMETRY'; au.attribute_name = 'sa'      # (s, a, 0)
sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(au.outputs['Vector'], sp.inputs[0])
s_ = sp.outputs['X']; a_ = sp.outputs['Y']                     # a em [-1, 1]: 0 = dorso, ±1 = ventre
sc_v = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(math_(nt, 'MULTIPLY', s_, 1.0), sc_v.inputs[0]); nt.links.new(math_(nt, 'MULTIPLY', a_, 7.5), sc_v.inputs[1])
vs = nt.nodes.new('ShaderNodeTexVoronoi'); vs.feature = 'DISTANCE_TO_EDGE'; vs.inputs['Scale'].default_value = 1.9; vs.inputs['Randomness'].default_value = 0.35
nt.links.new(sc_v.outputs[0], vs.inputs['Vector'])
vs2 = nt.nodes.new('ShaderNodeTexVoronoi'); vs2.inputs['Scale'].default_value = 1.9; vs2.inputs['Randomness'].default_value = 0.35; nt.links.new(sc_v.outputs[0], vs2.inputs['Vector'])
edge = ramp(nt, vs.outputs['Distance'], [(0.0, (0, 0, 0)), (0.05, (1, 1, 1))]).outputs['Color']
# manchas: trapézios escuros nos flancos, período 6 cm, alternando
aa = math_(nt, 'ABSOLUTE', a_)
ph = math_(nt, 'FRACT', math_(nt, 'MULTIPLY_ADD', s_, 1 / 6.2, math_(nt, 'MULTIPLY', math_(nt, 'SIGN', a_), 0.18)))
tri = math_(nt, 'SUBTRACT', math_(nt, 'ABSOLUTE', math_(nt, 'SUBTRACT', ph, 0.5)), math_(nt, 'MULTIPLY_ADD', aa, 0.3, 0.02))
nzs = noise(nt, 0.6, 4, 0.5, au.outputs['Vector'])
blot = nt.nodes.new('ShaderNodeMapRange'); blot.inputs['From Min'].default_value = 0.06; blot.inputs['From Max'].default_value = -0.02; nt.links.new(math_(nt, 'MULTIPLY_ADD', nzs.outputs['Fac'], 0.12, tri), blot.inputs['Value'])
side = nt.nodes.new('ShaderNodeMapRange'); side.inputs['From Min'].default_value = 0.06; side.inputs['From Max'].default_value = 0.16; nt.links.new(aa, side.inputs['Value'])
belly = nt.nodes.new('ShaderNodeMapRange'); belly.inputs['From Min'].default_value = 0.72; belly.inputs['From Max'].default_value = 0.86; nt.links.new(aa, belly.inputs['Value'])
mark = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', blot.outputs['Result'], side.outputs['Result']), math_(nt, 'SUBTRACT', 1.0, belly.outputs['Result']))
cvar = ramp(nt, vs2.outputs['Color'], [(0.0, (0.42, 0.37, 0.28)), (0.5, (0.52, 0.46, 0.34)), (1.0, (0.47, 0.42, 0.32))]).outputs['Color']
base = mixc(nt, 0.5, cvar, noise(nt, 0.35, 3, 0.5, au.outputs['Vector']).outputs['Color'], 'OVERLAY')
col = mixc(nt, mark, base, (0.17, 0.12, 0.08))
rim_ = nt.nodes.new('ShaderNodeMapRange'); rim_.inputs['From Min'].default_value = 0.0; rim_.inputs['From Max'].default_value = 0.025; nt.links.new(math_(nt, 'ABSOLUTE', tri), rim_.inputs['Value'])
col = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1.0, rim_.outputs['Result']), side.outputs['Result']), 0.45), col, (0.72, 0.64, 0.5))   # borda clara das manchas
col = mixc(nt, belly.outputs['Result'], col, (0.78, 0.72, 0.55))
ast = nt.nodes.new('ShaderNodeAttribute'); ast.attribute_type = 'GEOMETRY'; ast.attribute_name = 'stripe'
alp = nt.nodes.new('ShaderNodeAttribute'); alp.attribute_type = 'GEOMETRY'; alp.attribute_name = 'liplt'
col = mixc(nt, math_(nt, 'MULTIPLY', alp.outputs['Fac'], 0.7), col, (0.8, 0.74, 0.58))
col = mixc(nt, math_(nt, 'MULTIPLY', ast.outputs['Fac'], 0.85), col, (0.13, 0.09, 0.06))
col = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1.0, edge), 0.22), col, (0.2, 0.15, 0.1))   # junta entre escamas
ksv = nt.nodes.new('ShaderNodeTexVoronoi'); ksv.inputs['Scale'].default_value = 1.9; ksv.inputs['Randomness'].default_value = 0.35; ksv.feature = 'F1'; nt.links.new(sc_v.outputs[0], ksv.inputs['Vector'])
dome = ramp(nt, ksv.outputs['Distance'], [(0.0, (1, 1, 1)), (0.5, (0, 0, 0))]).outputs['Color']
keel = nt.nodes.new('ShaderNodeMapRange'); keel.inputs['From Min'].default_value = 0.0; keel.inputs['From Max'].default_value = 0.08
sepp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(ksv.outputs['Position'], sepp.inputs[0])
dy = math_(nt, 'ABSOLUTE', math_(nt, 'SUBTRACT', sc_v.outputs[0] if False else math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', a_, 7.5), 1.9), sepp.outputs['Y']))
nt.links.new(dy, keel.inputs['Value'])
hgt = math_(nt, 'MULTIPLY_ADD', math_(nt, 'SUBTRACT', 1.0, keel.outputs['Result']), math_(nt, 'MULTIPLY', 0.35, math_(nt, 'SUBTRACT', 1.0, belly.outputs['Result'])), math_(nt, 'MULTIPLY', edge, dome))
bs = P(nt, **{'Roughness': 0.55, 'Specular IOR Level': 0.35, 'Coat Weight': 0.08, 'Coat Roughness': 0.35, 'Subsurface Weight': 0.08, 'Subsurface Radius': (1, 0.6, 0.4), 'Subsurface Scale': 0.2})
nt.links.new(col, bs.inputs['Base Color'])
nt.links.new(ramp(nt, vs2.outputs['Distance'], [(0.0, (0.5, 0.5, 0.5)), (1.0, (0.68, 0.68, 0.68))]).outputs['Color'], bs.inputs['Roughness'])
nt.links.new(bump(nt, hgt, 0.45, 0.2).outputs['Normal'], bs.inputs['Normal']); nt.links.new(bs.outputs[0], out.inputs[0])
# olho: íris âmbar, pupila vertical, córnea brilhante
m, nt, out = node_mat('eye'); co = texco(nt, 'Object'); sepe = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sepe.inputs[0])
pup = math_(nt, 'ADD', math_(nt, 'MULTIPLY', math_(nt, 'ABSOLUTE', sepe.outputs['Y']), 4.5), math_(nt, 'MULTIPLY', math_(nt, 'ABSOLUTE', sepe.outputs['Z']), 0.9))
pm_ = nt.nodes.new('ShaderNodeMapRange'); pm_.inputs['From Min'].default_value = 0.22; pm_.inputs['From Max'].default_value = 0.3; nt.links.new(pup, pm_.inputs['Value'])
ir = mixc(nt, 0.4, (0.72, 0.5, 0.18), noise(nt, 30, 6, 0.6, co).outputs['Color'], 'OVERLAY')
ir = mixc(nt, pm_.outputs['Result'], (0.02, 0.015, 0.01), ir)
be = P(nt, **{'Roughness': 0.3, 'Coat Weight': 1.0, 'Coat Roughness': 0.02, 'Specular IOR Level': 0.8}); nt.links.new(ir, be.inputs['Base Color']); nt.links.new(be.outputs[0], out.inputs[0])
simple('mouth', (0.86, 0.55, 0.55), 0.25, 0.6, (1, 0.4, 0.4), 0.6, 0.02)
simple('fang', (0.95, 0.92, 0.84), 0.2, 0.4, (1, 0.95, 0.85), 0.8, 0.02)
simple('tongue', (0.08, 0.06, 0.07), 0.3, 0.1, (1, 0.4, 0.4), 0.6)

# corpo: centerline -> tubo com seção levemente achatada, atributo 'sa'
def body_radius(s, Ltot):
    u = s / Ltot
    if u < 0.04: return 0.95 + 0.25 * (u / 0.04)          # pescoço logo atrás da cabeça
    if u > 0.8: return max(0.15, 1.9 * (1 - (u - 0.8) / 0.2) ** 1.4)
    return 1.2 + 0.7 * math.sin(math.pi * min(1, (u - 0.04) / 0.7)) ** 0.7
NA = 28
def body_geo(path):
    Ls = [0.0]
    for p0, p1 in zip(path, path[1:]): Ls.append(Ls[-1] + (p1 - p0).length)
    Lt = Ls[-1]; Vb = []; Fb = []; SA = []; prev = None
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        up = V((0, 0, 1)); nrm = (up - t * up.dot(t)).normalized(); bn = t.cross(nrm)
        r = body_radius(Ls[i], Lt)
        for k in range(NA):
            a = -1 + 2 * k / NA; th = a * math.pi
            y = math.sin(th); z = math.cos(th)
            zz = z if z > -0.2 else -0.2 + (z + 0.2) * 0.35       # ventre achatado
            Vb.append(p + bn * (y * r * 1.08) + nrm * (zz * r * 0.92)); SA.append((Ls[i], a, 0.0))
    n = len(path)
    for i in range(n - 1):
        for k in range(NA): a0 = i * NA + k; a1 = i * NA + (k + 1) % NA; Fb.append((a0, a1, a1 + NA, a0 + NA))
    return Vb, Fb, SA, Lt
BODY = mesh_obj('body', [(0, 0, 0)], [], 'snake')
def set_body(path):
    Vb, Fb, SA, Lt = body_geo(path); me = bpy.data.meshes.new('bodym'); me.from_pydata([tuple(v) for v in Vb], [], Fb); me.shade_smooth()
    at = me.attributes.new('sa', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', [c for v in SA for c in v])
    me.materials.append(bpy.data.materials['snake']); old = BODY.data; BODY.data = me; bpy.data.meshes.remove(old)
    BODY.modifiers.clear(); BODY.modifiers.new('sub', 'SUBSURF').levels = 1
    return Lt

# cabeça de víbora (lança): topo chato, bochechas largas atrás, focinho estreito, crista sobre o olho; mandíbula separada
def hw_(x):   # meia-largura; x de -3.4 (nuca) a 0 (ponta do focinho)
    u = (x + 3.4) / 3.4
    w = 0.75 + 0.55 * sstep(0.0, 0.18, u) - 0.62 * sstep(0.3, 1.0, u) ** 1.2
    return max(0.12, w * (1 - 0.6 * sstep(0.9, 1.0, u)))
def hh_(x):   # altura do topo
    u = (x + 3.4) / 3.4
    return 0.78 + 0.18 * sstep(0.0, 0.25, u) - 0.5 * sstep(0.45, 1.0, u) ** 1.4
EYEX, EYEZ = -1.72, 0.62
def ring_up(x, n=40):
    w = hw_(x); h = hh_(x); pts = []
    brow = 0.09 * math.exp(-((x - EYEX) / 0.45) ** 2)
    for k in range(n + 1):
        a = math.pi * k / n                        # 0 = lado direito no lábio, pi/2 = topo, pi = lado esquerdo
        c, s_ = math.cos(a), math.sin(a)
        y = w * math.copysign(abs(c) ** 0.45, c) * (1 + 0.06 * s_)
        z = h * abs(s_) ** 0.35 + brow * abs(c) ** 0.5 * s_ ** 2
        pts.append((y, z))
    return pts
def head_parts():
    Vu = []; Fu = []; nx = 46; n = 40; HX = []
    for i in range(nx + 1):
        x = -3.4 + 3.4 * (i / nx) ** 0.9
        for (y, z) in ring_up(x, n): Vu.append((x, y, z)); HX.append(x)
    for i in range(nx):
        for k in range(n): a = i * (n + 1) + k; Fu.append((a, a + 1, a + n + 2, a + n + 1))
    nTop = len(Fu); o = len(Vu)
    for i in range(nx + 1):                        # palato (fundo da maxila)
        x = -3.4 + 3.4 * (i / nx) ** 0.9; w = hw_(x)
        for k in range(n + 1):
            y = w * (1 - 2 * k / n); Vu.append((x, y, 0.02 * (1 - (y / max(w, 1e-3)) ** 2))); HX.append(x)
    for i in range(nx):
        for k in range(n): a = o + i * (n + 1) + k; Fu.append((a + n + 1, a + n + 2, a + 1, a))
    UP = mesh_obj('headU', Vu, Fu, 'snake')
    SA = []; ST = []; LP = []
    for (x, y, z) in Vu:
        SA.append((x * 1.35 + 8.0, y * 1.35 / 7.5 + 0.02 * z, 0))
        d = abs((z - EYEZ) - (x - EYEX) * 0.32)                      # faixa escura atrás do olho, descendo para o canto da boca
        ST.append(math.exp(-(d / 0.13) ** 2) * sstep(EYEX + 0.1, EYEX - 0.3, x) * (abs(y) > 0.55 * hw_(x)))
        LP.append(1.0 if (z < 0.22 and abs(y) > 0.4 * hw_(x)) else 0.0)
    for nm, data, kind in (('sa', SA, 'FLOAT_VECTOR'), ('stripe', ST, 'FLOAT'), ('liplt', LP, 'FLOAT')):
        at = UP.data.attributes.new(nm, kind, 'POINT')
        if kind == 'FLOAT': at.data.foreach_set('value', data)
        else: at.data.foreach_set('vector', [c for v in data for c in v])
    UP.data.materials.append(bpy.data.materials['mouth'])
    for f in UP.data.polygons:
        if f.index >= nTop: f.material_index = 1
    # mandíbula: placa fina e larga, revestida de rosa por dentro
    Vl = []; Fl = []; SAl = []
    for i in range(nx + 1):
        x = -3.25 + 3.1 * i / nx; w = hw_(x) * 0.88; th = 0.42 - 0.22 * (i / nx)
        for k in range(n + 1):
            a = math.pi * k / n; c, s_ = math.cos(a), math.sin(a)
            Vl.append((x, w * math.copysign(abs(c) ** 0.5, c), -th * abs(s_) ** 0.6)); SAl.append((x * 2.2 + 8.0, 0.95, 0))
    for i in range(nx):
        for k in range(n): a = i * (n + 1) + k; Fl.append((a + n + 1, a + n + 2, a + 1, a))
    nB = len(Fl); o = len(Vl)
    for i in range(nx + 1):
        x = -3.25 + 3.1 * i / nx; w = hw_(x) * 0.88
        for k in range(n + 1): Vl.append((x, w * (1 - 2 * k / n), -0.01)); SAl.append((0, 0.95, 0))
    for i in range(nx):
        for k in range(n): a = o + i * (n + 1) + k; Fl.append((a, a + 1, a + n + 2, a + n + 1))
    LO = mesh_obj('jaw', Vl, Fl, 'snake'); at = LO.data.attributes.new('sa', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', [c for v in SAl for c in v])
    LO.data.materials.append(bpy.data.materials['mouth'])
    for f in LO.data.polygons:
        if f.index >= nB: f.material_index = 1
    return UP, LO
HEAD = bpy.data.objects.new('head', None); COL.objects.link(HEAD)
HU, HL = head_parts(); HU.parent = HEAD
JAW = bpy.data.objects.new('jawpivot', None); COL.objects.link(JAW); JAW.parent = HEAD; JAW.location = (-3.2, 0, 0.0); HL.parent = JAW; HL.location = (3.2, 0, 0.0)
for o in (HU, HL): o.modifiers.new('sub', 'SUBSURF').levels = 1
EYES = []
for sd in (-1, 1):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=0.3)
    Ve = [v.co.copy() for v in bm.verts]; Fe = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
    e = mesh_obj('eye%d' % sd, Ve, Fe, 'eye'); e.parent = HEAD; e.location = (EYEX, sd * (hw_(EYEX) - 0.16), EYEZ); e.rotation_euler = (0, 0, sd * 1.4); e.scale = (0.85, 0.85, 0.85); EYES.append(e)
# presas: dobradas para trás com a boca fechada; giram para frente quando a boca abre
FANGP = bpy.data.objects.new('fangpivot', None); COL.objects.link(FANGP); FANGP.parent = HEAD; FANGP.location = (-0.75, 0, 0.05)
FANGS = []
for sd in (-1, 1):
    pts = [(-0.28 * u * u, 0, -0.85 * math.sin(u * 1.35) / math.sin(1.35)) for u in np.linspace(0, 1, 18)]
    f = tube('fang%d' % sd, [(p[0], p[1], p[2]) for p in pts], [0.075 * (1 - u) ** 0.9 + 0.006 for u in np.linspace(0, 1, 18)], 'fang', 10, ymin=None)
    f.parent = FANGP; f.location = (0, sd * 0.3, 0); FANGS.append(f)
TONGUE = bpy.data.objects.new('tongue', None); COL.objects.link(TONGUE); TONGUE.parent = HEAD; TONGUE.location = (-0.3, 0, 0.0)
for sd in (-1, 1):
    pts = [(u * 2.6, sd * 0.25 * max(0, u - 0.7) / 0.3, 0.05 * math.sin(u * 6)) for u in np.linspace(0, 1, 14)]
    tube('tg%d' % sd, pts, [0.07 * (1 - 0.8 * u) for u in np.linspace(0, 1, 14)], 'tongue', 6, ymin=None).parent = TONGUE

# ================= PERNA E TÊNIS =================
def rbase(z):
    pts = [(-2, 3.4), (3, 3.3), (8, 3.6), (14, 4.4), (22, 5.4), (28, 5.6), (34, 5.2), (40, 4.8), (45, 4.9), (50, 5.6), (56, 6.6), (64, 7.4)]
    for (z0, r0), (z1, r1) in zip(pts, pts[1:]):
        if z <= z1: u = (z - z0) / (z1 - z0); u = u * u * (3 - 2 * u); return r0 + (r1 - r0) * u
    return pts[-1][1]
def leg_radius(th, z):
    r = rbase(z); calf = 0.26 * math.exp(-((z - 28) / 8.0) ** 2)
    back = max(0.0, -math.cos(th)); front = max(0.0, math.cos(th))           # frente da canela em +x
    mall = 0.1 * math.exp(-((z - 1.5) / 1.6) ** 2) * math.sin(th) ** 8        # maléolos (tornozelo) dos lados
    ach = -0.12 * math.exp(-((z - 3) / 3) ** 2) * back ** 6                    # tendão de Aquiles
    return r * (1 + calf * back ** 1.5 + mall + ach - 0.06 * front ** 4) * (1 + 0.04 * math.cos(2 * th))
ZA = 11.0                                       # altura do tornozelo sobre o chão (topo do tênis ~ ZA - 1)
NTL, NZL = 160, 150
ZL = np.linspace(-4, 64, NZL); THL = np.linspace(0, 2 * math.pi, NTL, endpoint=False)
LV = []
for z in ZL:
    for th in THL:
        r = leg_radius(th, z); LV.append((r * math.cos(th), r * math.sin(th), z))
LF = []
for j in range(NZL - 1):
    for i in range(NTL): a = j * NTL + i; b = j * NTL + (i + 1) % NTL; LF.append((a, b, b + NTL, a + NTL))
legm = bpy.data.materials['skin'].copy(); legm.name = 'legskin'; ntl = legm.node_tree
ntl.nodes['PADM'].inputs['From Min'].default_value = 900.0; ntl.nodes['PADM'].inputs['From Max'].default_value = 901.0
for n in ntl.nodes:
    if n.type == 'MAPPING' and tuple(n.inputs['Scale'].default_value) == (3.6, 3.6, 3.6): n.inputs['Scale'].default_value = (9.0, 9.0, 9.0)
bsl = [n for n in ntl.nodes if n.type == 'BSDF_PRINCIPLED'][0]; bsl.inputs['Subsurface Scale'].default_value = 0.25
lk = bsl.inputs['Base Color'].links[0]; srcl = lk.from_socket; ntl.links.remove(lk)
c0 = mixc(ntl, 0.35, srcl, (0.78, 0.5, 0.36), 'MULTIPLY')
# picada (2 furinhos) e mancha/inchaço: atributo 'bru' (0..1) e valor BRUISE
ab = ntl.nodes.new('ShaderNodeAttribute'); ab.attribute_type = 'GEOMETRY'; ab.attribute_name = 'bru'
BRU = value(ntl, 'BRUISE', 0.0)
bnz = noise(ntl, 0.35, 5, 0.6, texco(ntl, 'Object'))
bm_ = math_(ntl, 'MULTIPLY', math_(ntl, 'MULTIPLY', ab.outputs['Fac'], BRU), math_(ntl, 'MULTIPLY_ADD', bnz.outputs['Fac'], 0.8, 0.6))
bcol = ramp(ntl, bm_, [(0.0, (1, 1, 1)), (0.25, (0.9, 0.66, 0.7)), (0.6, (0.66, 0.4, 0.52)), (1.0, (0.42, 0.2, 0.34))]).outputs['Color']
c0 = mixc(ntl, math_(ntl, 'MINIMUM', math_(ntl, 'MULTIPLY', bm_, 3.0), 1.0), c0, bcol, 'MULTIPLY')
ap = ntl.nodes.new('ShaderNodeAttribute'); ap.attribute_type = 'GEOMETRY'; ap.attribute_name = 'hole'
c0 = mixc(ntl, ap.outputs['Fac'], c0, (0.28, 0.02, 0.03))
ntl.links.new(c0, bsl.inputs['Base Color'])
LEG = mesh_obj('leg', LV, LF, legm.name)
for a in ('bru', 'hole'): LEG.data.attributes.new(a, 'FLOAT', 'POINT')
LEGBASE = np.array(LV)
# pelos
m, nt2, out = node_mat('hair'); hb = nt2.nodes.new('ShaderNodeBsdfHairPrincipled'); hb.parametrization = 'MELANIN'
hb.inputs['Melanin'].default_value = 0.62; hb.inputs['Melanin Redness'].default_value = 0.4; hb.inputs['Roughness'].default_value = 0.35; nt2.links.new(hb.outputs[0], out.inputs[0])
LEG.data.materials.append(bpy.data.materials['hair'])
vg = LEG.vertex_groups.new(name='dens')
for k, (x, y, z) in enumerate(LV):
    if 8 < z < 58: vg.add([k], min(1.0, (z - 8) / 4), 'REPLACE')
LEG.modifiers.new('hair', 'PARTICLE_SYSTEM'); ps = LEG.particle_systems[0]; pst = ps.settings
pst.type = 'HAIR'; pst.count = 14000; pst.hair_length = 0.7; pst.use_advanced_hair = True; pst.normal_factor = 0.25; pst.object_align_factor = (0.0, 0.0, -0.85)
pst.factor_random = 0.35; pst.material = 2; pst.root_radius = 1.0; pst.tip_radius = 0.1; pst.radius_scale = 0.0028; pst.hair_step = 5
pst.child_type = 'INTERPOLATED'; pst.rendered_child_count = 4; pst.child_length = 0.8; pst.roughness_1 = 0.08; ps.vertex_group_density = 'dens'; ps.seed = 5; pst.use_hair_bspline = True
# meia curta branca
m, nt3, out = node_mat('sock'); wv3 = nt3.nodes.new('ShaderNodeTexWave'); wv3.inputs['Scale'].default_value = 40; wv3.bands_direction = 'Z'; nt3.links.new(texco(nt3), wv3.inputs['Vector'])
b3 = P(nt3, **{'Base Color': (*L3((0.88, 0.88, 0.86)), 1), 'Roughness': 0.95, 'Sheen Weight': 0.4}); nt3.links.new(bump(nt3, wv3.outputs['Fac'], 0.3, 0.05).outputs['Normal'], b3.inputs['Normal']); nt3.links.new(b3.outputs[0], out.inputs[0])
SV_ = []; SF_ = []
zsk = np.linspace(-4, 2.2, 10)
for z in zsk:
    for th in THL[::2]:
        r = leg_radius(th, z) + 0.18 + 0.08 * math.sin(th * 9); SV_.append((r * math.cos(th), r * math.sin(th), z))
n2 = len(THL[::2])
for j in range(len(zsk) - 1):
    for i in range(n2): a = j * n2 + i; b = j * n2 + (i + 1) % n2; SF_.append((a, b, b + n2, a + n2))
SOCK = mesh_obj('sock', SV_, SF_, 'sock'); SOCK.parent = LEG
# tênis: cabedal de malha cinza-claro, sola branca; sem logo
m, nt4, out = node_mat('upper'); co4 = texco(nt4)
hx = nt4.nodes.new('ShaderNodeTexVoronoi'); hx.inputs['Scale'].default_value = 11; hx.feature = 'DISTANCE_TO_EDGE'; nt4.links.new(co4, hx.inputs['Vector'])
knit = ramp(nt4, hx.outputs['Distance'], [(0.0, (0.7, 0.7, 0.72)), (0.15, (0.88, 0.88, 0.88))]).outputs['Color']
b4 = P(nt4, **{'Roughness': 0.8, 'Sheen Weight': 0.3})
sz4 = nt4.nodes.new('ShaderNodeSeparateXYZ'); nt4.links.new(co4, sz4.inputs[0])
band = nt4.nodes.new('ShaderNodeMapRange'); band.inputs['From Min'].default_value = 4.2; band.inputs['From Max'].default_value = 4.0; nt4.links.new(sz4.outputs['Z'], band.inputs['Value'])
knit = mixc(nt4, band.outputs['Result'], knit, (0.32, 0.33, 0.36))
toe = nt4.nodes.new('ShaderNodeMapRange'); toe.inputs['From Min'].default_value = 15.5; toe.inputs['From Max'].default_value = 16.0; nt4.links.new(sz4.outputs['X'], toe.inputs['Value'])
knit = mixc(nt4, math_(nt4, 'MULTIPLY', toe.outputs['Result'], 0.7), knit, (0.32, 0.33, 0.36))
nt4.links.new(knit, b4.inputs['Base Color'])
nt4.links.new(bump(nt4, hx.outputs['Distance'], 0.4, 0.08).outputs['Normal'], b4.inputs['Normal']); nt4.links.new(b4.outputs[0], out.inputs[0])
simple('sole', (0.92, 0.91, 0.88), 0.55, 0.0, (1, 1, 1), 0.1, 0.01, 6)
def shoe_mesh():
    # x: -5 (calcanhar) .. 21 (bico); seção superelíptica; topo baixa do colarinho ao bico
    def W(x): u = (x + 5) / 26; return 4.0 + 0.6 * math.sin(math.pi * min(1, u / 0.8)) - 1.6 * max(0, u - 0.75) ** 1.5 * 4
    def H(x): u = (x + 5) / 26; return 10.0 - 4.5 * sstep(0.18, 0.55, u) - 1.8 * sstep(0.7, 1.0, u)
    Vs = []; Fs = []; nx = 48; na = 36
    for i in range(nx + 1):
        x = -5 + 26 * i / nx; w = max(0.5, W(x)); h = H(x)
        end = math.sin(math.pi * i / nx) ** 0.25
        for k in range(na):
            th = 2 * math.pi * k / na; c = math.cos(th); s = math.sin(th)
            y = w * end * math.copysign(abs(c) ** 0.6, c); z = 2.2 + (h - 2.2) * (0.5 + 0.5 * math.copysign(abs(s) ** 0.6, s)) * (0.4 + 0.6 * end)
            Vs.append((x, y, z))
    for i in range(nx):
        for k in range(na): a = i * na + k; b = i * na + (k + 1) % na; Fs.append((a, b, b + na, a + na))
    U_ = mesh_obj('upper', Vs, Fs, 'upper'); U_.modifiers.new('sub', 'SUBSURF').levels = 1
    Vo = []; Fo = []
    for i in range(nx + 1):
        x = -5.4 + 26.8 * i / nx; w = max(0.6, W(x) + 0.45); end = math.sin(math.pi * i / nx) ** 0.3
        for k in range(na):
            th = 2 * math.pi * k / na; c = math.cos(th); s = math.sin(th)
            Vo.append((x, w * end * math.copysign(abs(c) ** 0.4, c), 1.25 + 1.25 * math.copysign(abs(s) ** 0.3, s) + 0.6 * max(0, (x - 15) / 6) ** 2 * (s > 0)))
    for i in range(nx):
        for k in range(na): a = i * na + k; b = i * na + (k + 1) % na; Fo.append((a, b, b + na, a + na))
    S_ = mesh_obj('sole', Vo, Fo, 'sole'); S_.modifiers.new('sub', 'SUBSURF').levels = 1
    # cadarço branco cruzando o peito do pé e lingueta
    for k in range(5):
        x = 3.5 + 2.2 * k; h = 10.0 - 4.5 * sstep(0.18, 0.55, (x + 5) / 26) + 0.25
        tube('lace%d' % k, [(x - 0.5, -2.0, h - 0.5), (x, -1.0, h), (x + 0.4, 1.0, h), (x + 0.9, 2.0, h - 0.5)], 0.18, 'sole', 8, ymin=None).parent = U_
    return U_, S_
SHOE = bpy.data.objects.new('shoe', None); COL.objects.link(SHOE)
SU, SS = shoe_mesh(); SU.parent = SHOE; SS.parent = SHOE
ANK = bpy.data.objects.new('ankle', None); COL.objects.link(ANK); ANK.parent = SHOE; ANK.location = (0.5, 0, ZA)
LEG.parent = ANK; LEG.location = (0, 0, 0)

# ================= LUZ: MATA, SOL FILTRADO PELA COPA =================
wo = bpy.data.worlds.new('w'); sc.world = wo; wo.use_nodes = True; wn = wo.node_tree; wn.nodes.clear()
wout = wn.nodes.new('ShaderNodeOutputWorld'); bgn = wn.nodes.new('ShaderNodeBackground'); env = wn.nodes.new('ShaderNodeTexEnvironment')
env.image = bpy.data.images.load(os.path.join(TEXD, 'rainforest_trail_2k.hdr')); mpw = wn.nodes.new('ShaderNodeMapping'); mpw.name = 'WROT'
wn.links.new(wn.nodes.new('ShaderNodeTexCoord').outputs['Generated'], mpw.inputs['Vector']); wn.links.new(mpw.outputs[0], env.inputs['Vector'])
wn.links.new(env.outputs['Color'], bgn.inputs['Color']); bgn.inputs['Strength'].default_value = 1.3; wn.links.new(bgn.outputs[0], wout.inputs[0]); WORLD_BG = bgn
def light(kind, name, loc, energy, size, color, target):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size
    ob = bpy.data.objects.new(name, ld); COL.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return ob
SUN = light('SUN', 'sun', (80, -60, 120), 4.5, 0, (1.0, 0.86, 0.66), (0, 0, 0)); SUN.data.angle = math.radians(1.5)
# copa: plano com buracos (sombras manchadas de folhas)
m, nt5, out = node_mat('canopy'); n5 = noise(nt5, 0.035, 6, 0.65, texco(nt5, 'Object'))
cm_ = nt5.nodes.new('ShaderNodeMapRange'); cm_.inputs['From Min'].default_value = 0.47; cm_.inputs['From Max'].default_value = 0.53; nt5.links.new(n5.outputs['Fac'], cm_.inputs['Value'])
tr5 = nt5.nodes.new('ShaderNodeBsdfTransparent'); df5 = nt5.nodes.new('ShaderNodeBsdfDiffuse'); df5.inputs['Color'].default_value = (*L3((0.15, 0.25, 0.1)), 1)
mx5 = nt5.nodes.new('ShaderNodeMixShader'); nt5.links.new(cm_.outputs['Result'], mx5.inputs[0]); nt5.links.new(df5.outputs[0], mx5.inputs[1]); nt5.links.new(tr5.outputs[0], mx5.inputs[2])
nt5.links.new(mx5.outputs[0], out.inputs[0])
CAN = mesh_obj('canopy', [(-600, -600, 260), (600, -600, 260), (600, 600, 260), (-600, 600, 260)], [(0, 1, 2, 3)], 'canopy', smooth=False)
CAN.visible_camera = False; CAN.visible_glossy = False
FILL = light('AREA', 'fill', (-80, -120, 60), 90000, 120, (0.85, 0.95, 1.0), (10, 0, 5))
RIM = light('AREA', 'rim', (-40, 120, 40), 60000, 60, (1.0, 0.9, 0.75), (10, 0, 5))
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(CAM); sc.camera = CAM
CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 24; CAM.data.clip_start = 0.1; CAM.data.clip_end = 5000; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 4.0
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SPP', 16)); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 12
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.55
RES = os.environ.get('RES', '540x960').split('x'); sc.render.resolution_x, sc.render.resolution_y = int(RES[0]), int(RES[1]); sc.render.resolution_percentage = 100
sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 4))
exec(open(os.path.join(HERE, 'realismo.py')).read())
print('TRILHA OK')
