import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix
OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
COL = sc.collection
def mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); return m
def link(ob): COL.objects.link(ob); return ob
def finish(ob, name, material, bevel=0.0, seg=2, smooth=True, ang=35):
    ob.name = name; ob.data.name = name
    ob.data.materials.clear(); ob.data.materials.append(mat(material))
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True)
    if bevel > 0:
        md = ob.modifiers.new('bv', 'BEVEL'); md.width = bevel; md.segments = seg; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(ang)
        bpy.ops.object.modifier_apply(modifier='bv')
    if smooth:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang))
    ob.select_set(False)
    return ob
def box(name, material, c, s, bevel=0.0, seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); ob = bpy.context.object; ob.scale = s
    bpy.ops.object.transform_apply(scale=True)
    return finish(ob, name, material, bevel, seg)
def cyl(name, material, c, r, d, axis='Y', bevel=0.0, verts=64, seg=2, r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=c)
    else: bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=d, location=c)
    ob = bpy.context.object
    if axis == 'Y': ob.rotation_euler = (math.pi / 2, 0, 0)
    if axis == 'X': ob.rotation_euler = (0, math.pi / 2, 0)
    bpy.ops.object.transform_apply(rotation=True)
    return finish(ob, name, material, bevel, seg)
def boolean(ob, cutter, op='DIFFERENCE'):
    md = ob.modifiers.new('b', 'BOOLEAN'); md.object = cutter; md.operation = op; md.solver = 'EXACT'
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='b')
    bpy.data.objects.remove(cutter, do_unlink=True)
def join(obs, name, material):
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join()
    ob = bpy.context.object; ob.name = name; ob.data.name = name
    ob.data.materials.clear(); ob.data.materials.append(mat(material)); ob.select_set(False); return ob


def boxuv(ob, region, cylfaces=None):
    """UV normalizado pela caixa do objeto; region(axis, sign, ob) -> (u0,v0,u1,v1)."""
    me = ob.data; b = bmesh.new(); b.from_mesh(me)
    uv = b.loops.layers.uv.get('UVMap') or b.loops.layers.uv.new('UVMap')
    W = [ob.matrix_world @ v.co for v in b.verts]
    mn = Vector([min(p[i] for p in W) for i in range(3)]); mx = Vector([max(p[i] for p in W) for i in range(3)])
    for f in b.faces:
        n = ob.matrix_world.to_3x3() @ f.normal; ax = max(range(3), key=lambda i: abs(n[i])); sg = 1 if n[ax] > 0 else -1
        r = region(ax, sg, ob)
        for l in f.loops:
            p = ob.matrix_world @ l.vert.co
            if ax == 2: a, c = (p.x - mn.x) / max(1e-6, mx.x - mn.x), (p.y - mn.y) / max(1e-6, mx.y - mn.y)
            elif ax == 1: a, c = (p.x - mn.x) / max(1e-6, mx.x - mn.x), (p.z - mn.z) / max(1e-6, mx.z - mn.z); a = a if sg < 0 else 1 - a
            else: a, c = (p.y - mn.y) / max(1e-6, mx.y - mn.y), (p.z - mn.z) / max(1e-6, mx.z - mn.z); a = a if sg > 0 else 1 - a
            l[uv].uv = (r[0] + (r[2] - r[0]) * a, r[1] + (r[3] - r[1]) * c)
    b.to_mesh(me); b.free(); ob['uvdone'] = 1; return ob
def cyluv(ob, axis, rep_u=1.0, scale_v=1.0):
    """UV cilíndrico: u = ângulo, v = posição no eixo (m * scale_v)."""
    me = ob.data; b = bmesh.new(); b.from_mesh(me)
    uv = b.loops.layers.uv.get('UVMap') or b.loops.layers.uv.new('UVMap')
    for f in b.faces:
        cu = [math.atan2(*( (lambda p: (p.z, p.x) if axis == 'Y' else (p.y, p.x))(ob.matrix_world @ l.vert.co))) for l in f.loops]
        ref = cu[0]
        for l, a in zip(f.loops, cu):
            p = ob.matrix_world @ l.vert.co
            while a - ref > math.pi: a -= 2 * math.pi
            while a - ref < -math.pi: a += 2 * math.pi
            l[uv].uv = (a / (2 * math.pi) * rep_u, (p.y if axis == 'Y' else p.z) * scale_v)
    b.to_mesh(me); b.free(); ob['uvdone'] = 1; return ob
FULL = lambda ax, sg, ob: (0, 0, 1, 1)

DZ = 1.35   # centro da porta (altura)
R = 1.26    # raio da porta
# ---------- salão ----------
box('floor', 'floor', (0, -5, -0.05), (10, 10, 0.1))
box('ceiling', 'ceiling', (0, -5, 3.65), (10, 10, 0.1))
box('wallL', 'plaster', (-5.05, -5, 1.8), (0.1, 10, 3.6)); box('wallR', 'plaster', (5.05, -5, 1.8), (0.1, 10, 3.6)); box('wallB', 'plaster', (0, -10.05, 1.8), (10.2, 0.1, 3.6))
for sx in (-1, 1):  # rodapé e sanca
    box('base%d' % sx, 'stoneDark', (sx * 4.98, -5, 0.08), (0.06, 10, 0.16), 0.01)
for x in (-1.6, 1.6):
    for y in (-2.0, -4.6, -7.2):
        box('lamp', 'lamp', (x, y, 3.595), (1.1, 0.5, 0.02), 0.005)
lamps = [o for o in COL.objects if o.name.startswith('lamp')]; join(lamps, 'lamps', 'lamp')
# lambri de madeira nas paredes laterais
for sx in (-1, 1):
    box('wains%d' % sx, 'wood', (sx * 4.985, -5, 0.6), (0.03, 9.98, 1.04), 0.004)
    box('rail%d' % sx, 'stoneDark', (sx * 4.975, -5, 1.13), (0.05, 10, 0.05), 0.01)
# colunas
cols = []
for x in (-3.6, 3.6):
    for y in (-2.6, -6.6):
        cols.append(cyl('c', 'marble', (x, y, 1.8), 0.32, 3.3, 'Z', 0.0, 48))
        cols.append(cyl('c', 'stoneDark', (x, y, 0.09), 0.42, 0.18, 'Z', 0.02, 48))
        cols.append(cyl('c', 'stoneDark', (x, y, 3.51), 0.42, 0.18, 'Z', 0.02, 48))
join(cols, 'columns', 'marble')
# ---------- parede do cofre (1 m de concreto) ----------
wall = box('vaultWall', 'concreteWall', (0, 0.45, 1.8), (10, 0.9, 3.6))
cut = cyl('cut', 'x', (0, 0.45, DZ), 1.33, 2.0, 'Y', 0, 96); boolean(wall, cut)
clad = box('cladding', 'steelPanel', (0, -0.03, 1.65), (5.2, 0.06, 3.3), 0.006)
cut = cyl('cut', 'x', (0, -0.03, DZ), 1.66, 1.0, 'Y', 0, 96); boolean(clad, cut)
# moldura (anel) da porta
fr = cyl('frame', 'steelDark', (0, 0.36, DZ), 1.66, 1.08, 'Y', 0, 128)
cut = cyl('cut', 'x', (0, 0.36, DZ), 1.29, 2.0, 'Y', 0, 128); boolean(fr, cut)
for o in (fr,): pass
bpy.context.view_layer.objects.active = fr; md = fr.modifiers.new('bv', 'BEVEL'); md.width = 0.025; md.segments = 3; md.limit_method = 'ANGLE'; bpy.ops.object.modifier_apply(modifier='bv')
# encaixes dos pinos na moldura (furos onde os pinos entram)
hc = []
for row, y in enumerate((0.02, 0.42)):
    for i in range(16):
        a = (i + 0.5 * row) / 16 * 2 * math.pi
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.066, depth=0.5, location=(math.cos(a) * 1.4, y, DZ + math.sin(a) * 1.4))
        o = bpy.context.object; o.rotation_euler = (0, -a + math.pi / 2, 0); bpy.ops.object.transform_apply(rotation=True); hc.append(o)
for o in bpy.context.selected_objects: o.select_set(False)
for o in hc: o.select_set(True)
bpy.context.view_layer.objects.active = hc[0]; bpy.ops.object.join(); boolean(fr, bpy.context.object)
# ---------- porta ----------
door = cyl('door', 'steelDoor', (0, 0.22, DZ), R, 0.8, 'Y', 0, 128)
bpy.context.view_layer.objects.active = door; md = door.modifiers.new('bv', 'BEVEL'); md.width = 0.03; md.segments = 3; md.limit_method = 'ANGLE'; bpy.ops.object.modifier_apply(modifier='bv')
ring = cyl('doorRing', 'steelBrushed', (0, -0.19, DZ), 1.05, 0.03, 'Y', 0, 128)
cut = cyl('cut', 'x', (0, -0.19, DZ), 0.98, 0.2, 'Y', 0, 128); boolean(ring, cut)
ring2 = cyl('doorRing2', 'steelBrushed', (0, -0.19, DZ), 0.5, 0.03, 'Y', 0, 96)
cut = cyl('cut', 'x', (0, -0.19, DZ), 0.45, 0.2, 'Y', 0, 96); boolean(ring2, cut)
# parafusos decorativos no anel
rv = []
for i in range(36):
    a = i / 36 * 2 * math.pi
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, location=(math.cos(a) * 1.15, -0.18, DZ + math.sin(a) * 1.15), segments=16, ring_count=8); rv.append(bpy.context.object)
join(rv, 'rivets', 'steelBrushed')
# dobradiça
hp = cyl('hingePin', 'steelDark', (1.72, -0.42, DZ), 0.13, 2.3, 'Z', 0.02, 48)
arms = [box('ha', 'steelDark', (1.45, -0.32, DZ + dz), (0.62, 0.22, 0.26), 0.03) for dz in (-0.75, 0.75)]
join(arms + [hp], 'hinge', 'steelDark')
# volante (3 raios)
wh = [cyl('w', 'chrome', (0, -0.3, DZ), 0.17, 0.2, 'Y', 0.02, 48)]
for i in range(3):
    a = i / 3 * 2 * math.pi + math.pi / 2
    d = Vector((math.cos(a), 0, math.sin(a)))
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.032, depth=0.6, location=(d.x * 0.32, -0.36, DZ + d.z * 0.32))
    sp = bpy.context.object; sp.rotation_euler = (0, -a + math.pi / 2, 0); wh.append(sp)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=(d.x * 0.64, -0.36, DZ + d.z * 0.64), segments=24, ring_count=12); wh.append(bpy.context.object)
wheel = join(wh, 'wheel', 'chrome')
# disco de combinação
DY = DZ + 0.66
dial = join([cyl('d', 'chrome', (0, -0.22, DY), 0.15, 0.06, 'Y', 0.01, 64), cyl('d2', 'steelDark', (0, -0.27, DY), 0.11, 0.06, 'Y', 0.008, 64)], 'dial', 'chrome')
dialRing = cyl('dialRing', 'dialFace', (0, -0.205, DY), 0.19, 0.012, 'Y', 0, 96); boxuv(dialRing, lambda ax, sg, ob: (0, 0, 1, 1) if ax == 1 else (0, 0, 0.004, 0.004))
cyluv(dial, 'Y', 1.0, 4.0)
# ---------- mecanismo interno (raio-x) ----------
# pinos de travamento: 2 fileiras x 16
pins = []
for row, y in enumerate((0.02, 0.42)):
    for i in range(16):
        a = (i + 0.5 * row) / 16 * 2 * math.pi
        c = Vector((math.cos(a) * 1.06, y, DZ + math.sin(a) * 1.06))
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.06, depth=0.42, location=c)
        p = bpy.context.object; p.rotation_euler = (0, -a + math.pi / 2, 0)
        bpy.ops.object.transform_apply(rotation=True)
        finish(p, 'pin_%d_%d' % (row, i), 'pin', 0.012, 2)
        pins.append(p)
# barras de acionamento (anel interno)
cyl('pinRing', 'steelDark', (0, 0.22, DZ), 0.86, 0.5, 'Y', 0.01, 96)
# caixa da fechadura, placa de vidro e travas extras
box('lockCase', 'lockBrass', (0, 0.3, DY), (0.34, 0.18, 0.26), 0.012)
box('glassPlate', 'glass', (0, 0.17, DY), (0.42, 0.012, 0.32), 0.002)
for sx in (-1, 1):
    cyl('reBolt%s' % ('L' if sx < 0 else 'R'), 'pin', (sx * 0.27, 0.3, DY), 0.035, 0.26, 'X', 0.006, 24)
    # mola
    bpy.ops.curve.primitive_bezier_circle_add(radius=0.03)
    cv = bpy.context.object; cv.data.bevel_depth = 0.004
    sp = cv.modifiers.new('s', 'SCREW')
    bpy.ops.object.convert(target='MESH'); bpy.data.objects.remove(cv, do_unlink=True) if False else None
for o in [o for o in COL.objects if o.type == 'MESH' and o.name.startswith('BezierCircle')]: bpy.data.objects.remove(o, do_unlink=True)
# fechadura com relógio: caixa com 3 relógios
box('timeLock', 'steelBrushed', (0, 0.3, DZ - 0.62), (0.62, 0.16, 0.22), 0.012)
for i, x in enumerate((-0.19, 0, 0.19)):
    boxuv(cyl('clock%d' % i, 'clockFace', (x, 0.215, DZ - 0.62), 0.075, 0.012, 'Y', 0, 48), lambda ax, sg, ob: (0, 0, 1, 1) if ax == 1 else (0, 0, 0.004, 0.004))
# ---------- teclado na parede ----------
box('keypad', 'steelDark', (1.98, -0.085, 1.35), (0.2, 0.05, 0.3), 0.01)
boxuv(box('keypadScreen', 'screen', (1.98, -0.111, 1.43), (0.15, 0.004, 0.06), 0), FULL)
keys = []
for r in range(4):
    for c in range(3):
        k = box('k', 'key', (1.93 + c * 0.05, -0.115, 1.36 - r * 0.045), (0.036, 0.012, 0.034), 0.004)
        keys.append(boxuv(k, (lambda c, r: lambda ax, sg, ob: (c / 3, 1 - (r + 1) / 4, (c + 1) / 3, 1 - r / 4) if (ax == 1 and sg < 0) else (c / 3 + 0.01, 1 - (r + 1) / 4 + 0.01, c / 3 + 0.03, 1 - (r + 1) / 4 + 0.03))(c, r)))
join(keys, 'keys', 'key')
# ---------- malha de aço dentro da parede (seção esquerda) ----------
reb = []
for i in range(9):
    x = -3.35 + i * 0.16
    for y in (0.2, 0.7):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.011, depth=2.4, location=(x, y, 1.35)); reb.append(bpy.context.object)
for j in range(15):
    z = 0.25 + j * 0.16
    for y in (0.2, 0.7):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.011, depth=1.4, location=(-2.7, y, z)); o = bpy.context.object; o.rotation_euler = (0, math.pi / 2, 0); reb.append(o)
rb = join(reb, 'rebar', 'rebar')
# sensor sísmico (lado de dentro) + conduíte até o teto
boxuv(box('seismic', 'sensor', (-2.62, 0.96, 1.3), (0.14, 0.07, 0.14), 0.01), lambda ax, sg, ob: (0, 0, 1, 1) if (ax == 1 and sg > 0) else (0.02, 0.02, 0.06, 0.06))
box('seismicLed', 'led', (-2.62, 0.925, 1.34), (0.02, 0.006, 0.02), 0)
cond = cyl('conduit', 'steelBrushed', (-2.62, 0.97, 2.35), 0.016, 1.95, 'Z', 0, 16)
# ---------- canhão de névoa no teto ----------
boxuv(box('fogBox', 'fogBox', (1.1, -2.3, 3.42), (0.46, 0.34, 0.3), 0.02), lambda ax, sg, ob: (0, 0, 1, 0.5) if ax == 1 else ((0, 0.5, 1, 1) if ax == 0 else (0.02, 0.52, 0.1, 0.6)))
cyl('fogNozzle', 'steelDark', (1.1, -2.52, 3.36), 0.07, 0.18, 'Y', 0.01, 32)
# câmera de segurança
box('camBody', 'camWhite', (-3.9, -0.5, 3.3), (0.12, 0.28, 0.12), 0.02)
cyl('camLens', 'camLens', (-3.9, -0.65, 3.3), 0.035, 0.03, 'Y', 0.004, 24)
box('camMount', 'camWhite', (-3.9, -0.4, 3.5), (0.04, 0.04, 0.2), 0.01)
# ---------- interior do cofre ----------
box('vFloor', 'floorVault', (0, 3.6, -0.03), (5.4, 5.4, 0.06))
box('vCeil', 'ceiling', (0, 3.6, 3.15), (5.4, 5.4, 0.1))
box('vBack', 'steelPanel', (0, 6.35, 1.6), (5.4, 0.1, 3.2))
box('vLamp', 'lamp', (0, 3.6, 3.095), (0.5, 3.6, 0.02), 0)
for sx in (-1, 1):
    side = box('vSide%s' % sx, 'steelPanel', (sx * 2.75, 3.6, 1.6), (0.1, 5.4, 3.2))
    bx = []; kn = []
    for i in range(9):
        for j in range(10):
            y = 1.25 + i * 0.52; z = 0.35 + j * 0.27
            ii = i if sx < 0 else 8 - i
            b_ = box('b', 'depositBox', (sx * 2.68, y, z), (0.04, 0.5, 0.25), 0.008)
            bx.append(boxuv(b_, (lambda ii, j: lambda ax, sg, ob: (ii / 9, j / 10, (ii + 1) / 9, (j + 1) / 10) if ax == 0 else (ii / 9 + 0.002, j / 10 + 0.002, ii / 9 + 0.006, j / 10 + 0.006))(ii, j)))
            for dy in (0.15, 0.19):
                bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.011 if dy == 0.15 else 0.008, depth=0.014, location=(sx * 2.655, y - sx * dy, z - 0.01)); kk = bpy.context.object; kk.rotation_euler = (0, math.pi / 2, 0); kn.append(kk)
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.006, depth=0.2, location=(sx * 2.657, y + sx * 0.235, z)); hh = bpy.context.object; kn.append(hh)
    join(bx, 'boxes%s' % ('L' if sx < 0 else 'R'), 'depositBox'); join(kn, 'knobs%s' % ('L' if sx < 0 else 'R'), 'brassKnob')
# mesa com dinheiro
tb = [box('t', 'steelBrushed', (0, 3.9, 0.86), (1.6, 0.8, 0.05), 0.01)]
for x in (-0.75, 0.75):
    for y in (3.55, 4.25): tb.append(box('t', 'steelBrushed', (x, y, 0.42), (0.05, 0.05, 0.84), 0.005))
join(tb, 'table', 'steelBrushed')
def cashreg(ax, sg, ob):
    if ax == 2: return (0, 0, 0.5, 1)
    if ax == 0: return (0.5, 0.5, 1, 1)
    return (0.5, 0, 1, 0.5)
def cashbrick(c):
    return boxuv(box('m', 'cash', c, (0.156, 0.132, 0.055), 0.003), cashreg)
cash = []
import random; random.seed(4)
for i in range(6):
    for j in range(3):
        h = random.randint(2, 5)
        for k in range(h):
            cash.append(cashbrick((-0.6 + i * 0.24, 3.65 + j * 0.24, 0.89 + 0.055 * k + 0.0275)))
shelf = []
for lvl in range(4):
    shelf.append(box('s', 'steelBrushed', (0, 6.05, 0.4 + lvl * 0.6), (3.6, 0.45, 0.03), 0.005))
    for i in range(14):
        h = random.randint(1, 4)
        for k in range(h):
            cash.append(cashbrick((-1.6 + i * 0.245, 6.05, 0.4 + lvl * 0.6 + 0.015 + 0.055 * k + 0.0275)))
join(shelf, 'shelves', 'steelBrushed')
cs = join(cash, 'cash', 'cash')
# ---------- furadeira e mochila ----------
# furadeira de impacto (frente para -Y, empunhadura para baixo)
parts = []
mot = cyl('d', 'drillBody', (0, 0.02, 0.0), 0.048, 0.2, 'Y', 0.012, 48); parts.append(mot)
for k in range(10):  # aletas de ventilação
    a = k / 10 * 2 * math.pi
    sl = box('v', 'x', (math.cos(a) * 0.048, 0.08, math.sin(a) * 0.048), (0.012, 0.05, 0.012)); sl.rotation_euler = (0, -a, 0); bpy.ops.object.transform_apply(rotation=True)
    boolean(mot, sl)
gb = cyl('d', 'drillGrip', (0, -0.1, 0.0), 0.04, 0.06, 'Y', 0.008, 40, 2, 0.034); parts.append(gb)
ch = cyl('d', 'steelDark', (0, -0.155, 0.0), 0.026, 0.05, 'Y', 0.004, 32); parts.append(ch)
for k in range(12):
    a = k / 12 * 2 * math.pi
    parts.append(box('r', 'steelDark', (math.cos(a) * 0.026, -0.155, math.sin(a) * 0.026), (0.006, 0.044, 0.006)))
gr = box('d', 'drillGrip', (0, 0.07, -0.12), (0.045, 0.06, 0.16), 0.018); gr.rotation_euler = (-0.18, 0, 0); bpy.ops.object.transform_apply(rotation=True); parts.append(gr)
parts.append(box('d', 'drillBody', (0, 0.06, -0.035), (0.055, 0.1, 0.04), 0.015))
tr = box('d', 'drillGrip', (0, 0.025, -0.07), (0.016, 0.022, 0.04), 0.006); parts.append(tr)
bat = box('d', 'drillBat', (0, 0.08, -0.225), (0.08, 0.13, 0.065), 0.012); parts.append(bat)
parts.append(box('d', 'led', (0, 0.0, -0.035), (0.012, 0.004, 0.004), 0))
sh = cyl('d', 'drillGrip', (0, -0.11, -0.09), 0.016, 0.16, 'Z', 0.006, 20); parts.append(sh)
parts.append(cyl('d', 'drillGrip', (0, -0.11, -0.02), 0.05, 0.025, 'Y', 0.006, 32))
for o in bpy.context.selected_objects: o.select_set(False)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = mot; bpy.ops.object.join(); drill = bpy.context.object; drill.name = 'drill'; drill.data.name = 'drill'
for p_, m_ in ((drill, None),): pass
bit = cyl('drillBit', 'bit', (0, -0.48, 0.0), 0.008, 0.6, 'Y', 0, 16); cyluv(bit, 'Y', 1.0, 1 / 0.05)
# bolsa de lona
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.17, depth=0.62, location=(0, 0, 0)); bag = bpy.context.object; bag.rotation_euler = (0, math.pi / 2, 0)
bpy.ops.object.transform_apply(rotation=True); bag.scale = (1, 1.0, 0.92); bpy.ops.object.transform_apply(scale=True); finish(bag, 'bag', 'bag', 0.07, 5)
bp = [bag]
for sx in (-0.12, 0.12):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.012, location=(sx, 0, 0.17)); t_ = bpy.context.object; t_.rotation_euler = (0, 0, math.pi / 2); t_.scale = (1, 1, 1.4); bpy.ops.object.transform_apply(rotation=True, scale=True)
    finish(t_, 'h', 'strap', 0, 2); bp.append(t_)
    bp.append(box('s', 'strap', (sx, 0, 0.0), (0.05, 0.352, 0.31), 0.02))
z_ = box('z', 'zipper', (0, -0.035, 0.155), (0.58, 0.02, 0.025), 0.005); bp.append(z_)
for o in bp[1:]: pass
bagj = bp[0]
for o in bpy.context.selected_objects: o.select_set(False)
for o in bp: o.select_set(True)
bpy.context.view_layer.objects.active = bagj; bpy.ops.object.join(); bagj = bpy.context.object; bagj.name = 'bag'; bagj.data.name = 'bag'
for o in [o for o in COL.objects if o.type != 'MESH']: bpy.data.objects.remove(o, do_unlink=True)
# ---------- UV0 (projeção por eixo, em metros) e UV1 (para AO) ----------
for ob in [o for o in COL.objects if o.type == 'MESH' and not o.get('uvdone')]:
    me = ob.data; b = bmesh.new(); b.from_mesh(me)
    uv = b.loops.layers.uv.new('UVMap') if not b.loops.layers.uv else b.loops.layers.uv[0]
    for f in b.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            p = ob.matrix_world @ l.vert.co
            l[uv].uv = (p.x, p.y) if ax == 2 else ((p.x, p.z) if ax == 1 else (p.y, p.z))
    b.to_mesh(me); b.free()
open(os.path.join(OUT, 'objects.txt'), 'w').write('\n'.join(sorted(o.name for o in COL.objects)))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'vault.blend'))
print('SAVED', len(COL.objects))
