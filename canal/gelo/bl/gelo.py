# Rio congelado entre margens com neve e pinheiros (entardecer) - vídeo "cair num rio congelado".
import bpy, bmesh, math, os
from mathutils import Vector
OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
COL = bpy.context.scene.collection
def mat(n): return bpy.data.materials.get(n) or bpy.data.materials.new(n)
def sel(obs):
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
def fin(ob, name, m, bevel=0.0, smooth=False):
    ob.name = name; ob.data.name = name; ob.data.materials.clear(); ob.data.materials.append(mat(m))
    if bevel:
        sel([ob]); md = ob.modifiers.new('bv', 'BEVEL'); md.width = bevel; md.segments = 2; md.limit_method = 'ANGLE'; bpy.ops.object.modifier_apply(modifier='bv')
    if smooth:
        sel([ob]); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    return ob
def box(name, m, c, s, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); ob = bpy.context.object; ob.scale = s
    bpy.ops.object.transform_apply(scale=True); return fin(ob, name, m, bevel)
def bxx(name, m, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, m, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), bevel)
def cyl(name, m, c, r, d, axis='Z', verts=24, r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=c)
    else: bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=d, location=c)
    ob = bpy.context.object
    if axis == 'Y': ob.rotation_euler = (math.pi / 2, 0, 0)
    if axis == 'X': ob.rotation_euler = (0, math.pi / 2, 0)
    bpy.ops.object.transform_apply(rotation=True); return fin(ob, name, m, 0, True)
def join(obs, name, m=None):
    sel(obs); bpy.ops.object.join(); ob = bpy.context.object; ob.name = name; ob.data.name = name
    if m: ob.data.materials.clear(); ob.data.materials.append(mat(m))
    ob.select_set(False); return ob
def cyluv(ob, rep_u=1.0, scale_v=1.0):
    me = ob.data; b = bmesh.new(); b.from_mesh(me); uv = b.loops.layers.uv.get('UVMap') or b.loops.layers.uv.new('UVMap')
    cx = sum((ob.matrix_world @ v.co).x for v in b.verts) / len(b.verts); cy = sum((ob.matrix_world @ v.co).y for v in b.verts) / len(b.verts)
    for f in b.faces:
        ang = []
        for l in f.loops:
            p = ob.matrix_world @ l.vert.co; ang.append(math.atan2(p.y - cy, p.x - cx))
        ref = ang[0]
        for l, a in zip(f.loops, ang):
            while a - ref > math.pi: a -= 2 * math.pi
            while a - ref < -math.pi: a += 2 * math.pi
            p = ob.matrix_world @ l.vert.co; l[uv].uv = (a / (2 * math.pi) * rep_u, p.z * scale_v)
    b.to_mesh(me); b.free(); ob['uvdone'] = 1
def worlduv(ob):
    me = ob.data; b = bmesh.new(); b.from_mesh(me); uv = b.loops.layers.uv.get('UVMap') or b.loops.layers.uv.new('UVMap')
    M = ob.matrix_world; R = M.to_3x3()
    for f in b.faces:
        n = R @ f.normal; ax = max(range(3), key=lambda i: abs(n[i])); sg = 1 if n[ax] > 0 else -1
        for l in f.loops:
            p = M @ l.vert.co
            if ax == 2: u, v = p.x, p.y * sg
            elif ax == 1: u, v = -p.x * sg, p.z
            else: u, v = p.y * sg, p.z
            l[uv].uv = (u, v)
    b.to_mesh(me); b.free()
def prof(name, m, pts, y0, y1):
    """extrusão de um perfil (x, z) entre y0 e y1"""
    me = bpy.data.meshes.new(name); b = bmesh.new()
    bot = [b.verts.new((x, y0, z)) for x, z in pts]; top = [b.verts.new((x, y1, z)) for x, z in pts]
    n = len(pts); b.faces.new(bot[::-1]); b.faces.new(top)
    for i in range(n): j = (i + 1) % n; b.faces.new((bot[i], bot[j], top[j], top[i]))
    b.normal_update(); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob); ob.data.materials.append(mat(m)); return ob
def bevel(ob, w, seg=3):
    sel([ob]); md = ob.modifiers.new('bv', 'BEVEL'); md.width = w; md.segments = seg; md.limit_method = 'ANGLE'; bpy.ops.object.modifier_apply(modifier='bv'); ob.select_set(False)
def cut(ob, cutter):
    sel([ob]); md = ob.modifiers.new('b', 'BOOLEAN'); md.object = cutter; md.solver = 'EXACT'; bpy.ops.object.modifier_apply(modifier='b'); ob.select_set(False)
def cutbox(ob, x0, x1, y0, y1, z0, z1):
    c = bxx('_cut', 'x', x0, x1, y0, y1, z0, z1); cut(ob, c); bpy.data.objects.remove(c)
def parent(ch, p):
    for o in ch: o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted()

# ======================= rua =======================
import random; random.seed(11)
# ======================= gelo com buraco + placas que quebram =======================
# rio ao longo de x; margens a partir de |y| = 7.6; o buraco fica em (0, 0)
HR = 1.25
hole = []
for i in range(20):
    a = i / 20 * 2 * math.pi; r = HR * (1 + 0.08 * math.sin(3 * a + 0.7) + 0.05 * math.sin(5 * a + 2.1))
    hole.append((r * math.cos(a) * 1.15, r * math.sin(a)))
def slab(name, m, poly, z0=-0.09, z1=0.0):
    me = bpy.data.meshes.new(name); b = bmesh.new()
    bot = [b.verts.new((x, y, z0)) for x, y in poly]; top = [b.verts.new((x, y, z1)) for x, y in poly]
    n = len(poly); b.faces.new(bot[::-1]); b.faces.new(top)
    for i in range(n): j = (i + 1) % n; b.faces.new((bot[i], bot[j], top[j], top[i]))
    b.normal_update(); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob); ob.data.materials.append(mat(m)); return ob
bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=40, size=1, location=(0, 0, 0)); ice = bpy.context.object
ice.scale = (90, 15.6, 1); bpy.ops.object.transform_apply(scale=True); fin(ice, 'ice', 'ice')
sel([ice]); md = ice.modifiers.new('s', 'SOLIDIFY'); md.thickness = 0.09; md.offset = -1; bpy.ops.object.modifier_apply(modifier='s'); ice.select_set(False)
hc = slab('_hole', 'x', hole, -1, 1); cut(ice, hc); bpy.data.objects.remove(hc)
# Voronoi das placas dentro do buraco (polígono convexo -> células convexas)
def clip(poly, px, py, nx, ny):   # mantém (p - P)·n <= 0
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        da = (a[0] - px) * nx + (a[1] - py) * ny; db = (b[0] - px) * nx + (b[1] - py) * ny
        if da <= 0: out.append(a)
        if (da < 0) != (db < 0) and da != db:
            k = da / (da - db); out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
    return out
seeds = [(0.05, -0.05)] + [(r * math.cos(a) * 1.1, r * math.sin(a)) for r, n0 in ((0.62, 6), (1.05, 9)) for a in [i / n0 * 2 * math.pi + random.uniform(-0.2, 0.2) + r for i in range(n0)]]
shards = []
for i, (sx, sy) in enumerate(seeds):
    cell = list(hole)
    for j, (tx, ty) in enumerate(seeds):
        if i == j: continue
        mx, my = (sx + tx) / 2, (sy + ty) / 2; cell = clip(cell, mx, my, tx - sx, ty - sy)
        if len(cell) < 3: break
    if len(cell) < 3: continue
    cx = sum(p[0] for p in cell) / len(cell); cy = sum(p[1] for p in cell) / len(cell)
    sh = 0.985   # fresta entre as placas
    cell = [(cx + (x - cx) * sh, cy + (y - cy) * sh) for x, y in cell]
    o = slab('sh%d' % len(shards), 'ice', cell); bevel(o, 0.006, 2)
    sel([o]); bpy.context.scene.cursor.location = (cx, cy, -0.045); bpy.ops.object.origin_set(type='ORIGIN_CURSOR'); o.select_set(False)
    shards.append(o)
print('SHARDS', len(shards))
bxx('bed', 'bed', -45, 45, -9, 9, -3.2, -3.0)
# ======================= margens com neve =======================
def bankz(y): return max(-0.25, min(2.6, (abs(y) - 7.6) * 0.55))
for sg, nm in ((-1, 'bankS'), (1, 'bankN')):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=180, y_subdivisions=70, size=1, location=(0, sg * 21, 0)); b = bpy.context.object
    b.scale = (110, 28, 1); bpy.ops.object.transform_apply(scale=True)
    for v in b.data.vertices:
        y = sg * 21 + v.co.y; x = v.co.x; d = abs(y) - 7.6
        v.co.z = bankz(y) + (0.18 * math.sin(x * 0.45 + y * 0.3) + 0.1 * math.sin(x * 1.3 - y * 0.7) if d > 0.4 else 0) * min(1, max(0, d - 0.4))
    v0 = [v for v in b.data.vertices]
    fin(b, nm, 'snow', 0, True)
    tx = bpy.data.textures.new('cl' + nm, 'CLOUDS'); tx.noise_scale = 1.6
    sel([b]); dm = b.modifiers.new('d', 'DISPLACE'); dm.texture = tx; dm.strength = 0.22; dm.mid_level = 0.5; bpy.ops.object.modifier_apply(modifier='d'); b.select_set(False)
# ======================= pinheiros (agulhas com neve em vertex color) =======================
def pine(x, y, z, h, parts):
    t = cyl('_tr', 'bark', (x, y, z + h * 0.25), 0.07 * h / 6 + 0.05, h * 0.5, verts=10, r2=0.03); parts[1].append(t)
    tiers = random.randint(9, 12)
    for k in range(tiers):
        r = (1.0 - k / tiers * 0.92) * h * 0.21 * random.uniform(0.85, 1.1); zz = z + h * (0.1 + k / tiers * 0.86)
        bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=r, radius2=0.0, depth=h * 0.2, location=(x, y, zz + h * 0.06)); o = bpy.context.object
        ph = random.uniform(0, 6)
        for v in o.data.vertices:
            if v.co.z < 0:
                an = math.atan2(v.co.y, v.co.x); j = 0.5 + 0.5 * math.sin(an * 13 + ph) * random.uniform(0.5, 1)
                v.co.x *= 0.7 + 0.4 * j; v.co.y *= 0.7 + 0.4 * j; v.co.z -= 0.3 * r * j
        o.rotation_euler = (random.uniform(-0.03, 0.03), random.uniform(-0.03, 0.03), random.uniform(0, 6)); parts[0].append(o)
P0, P1 = [], []
for i in range(85):
    x = random.uniform(-48, 48); sg = random.choice((-1, 1)); y = sg * random.uniform(9.2, 34)
    if sg < 0 and abs(x) < 9 and y > -16: continue   # campo da câmera
    h = random.uniform(7, 15) if abs(y) > 13 else random.uniform(4, 9)
    pine(x, y, bankz(y) - 0.15, h, (P0, P1))
needles = join(P0, 'pines', 'pine'); trunks = join(P1, 'trunks', 'bark')
me = needles.data; ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
for poly in me.polygons:
    n = poly.normal; s = 1.0 if n.z > 0.55 + 0.15 * random.random() else 0.0
    for li in poly.loop_indices: ca.data[li].color = (s, random.random(), 0, 1)
sel([needles]); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50)); needles.select_set(False)
# pedras e capim seco saindo da neve na beira do rio
R = []
for i in range(40):
    sg = random.choice((-1, 1)); y = sg * random.uniform(7.5, 9.5); x = random.uniform(-30, 30)
    if sg < 0 and abs(x) < 4: continue
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=random.uniform(0.15, 0.5), location=(x, y, bankz(y) - 0.05)); o = bpy.context.object
    o.scale = (1, random.uniform(0.6, 1), random.uniform(0.4, 0.7))
    for v in o.data.vertices: v.co *= random.uniform(0.85, 1.1)
    bpy.ops.object.transform_apply(scale=True); R.append(o)
join(R, 'rocks', 'rock')
G = []
for i in range(260):
    sg = random.choice((-1, 1)); y = sg * random.uniform(7.3, 10.5); x = random.uniform(-40, 40)
    if sg < 0 and abs(x) < 3: continue
    for k in range(random.randint(3, 7)):
        h = random.uniform(0.25, 0.7)
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.006, radius2=0.0, depth=h, location=(x + random.uniform(-0.12, 0.12), y + random.uniform(-0.12, 0.12), bankz(y) + h / 2 - 0.05))
        o = bpy.context.object; o.rotation_euler = (random.uniform(-0.4, 0.4), random.uniform(-0.4, 0.4), 0); G.append(o)
join(G, 'reeds', 'reed')
# tronco caído na margem perto do buraco
cyl('log', 'bark', (-3.5, -8.4, bankz(-8.4) + 0.12), 0.18, 4.5, 'X', 16)
bpy.data.objects['log'].rotation_euler = (0, 0, 0.35)
# ======================= UV em metros + salvar =======================
for ob in list(bpy.data.objects):
    if ob.type == 'MESH' and not ob.get('uvdone'): worlduv(ob)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'gelo.blend'))
with open(os.path.join(OUT, 'objects.txt'), 'w') as f:
    for ob in bpy.data.objects:
        if ob.type == 'MESH': f.write('%s %d %s\n' % (ob.name, len(ob.data.vertices), [m.name for m in ob.data.materials]))
print('SAVED')
