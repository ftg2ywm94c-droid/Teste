# Rua do centro com caixa eletrônico embutido na fachada (chuva e neon) - vídeo "roubar um caixa eletrônico".
# Coordenadas Blender (Z para cima). Fachada em y=1.5 (rua em y<-2.2), caixa centrado em x=0.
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
YF = 1.5   # fachada
bxx('road', 'asphalt', -40, 40, -16, -2.2, -0.2, 0.0)
bxx('side', 'pavers', -40, 40, -2.2, YF, -0.2, 0.12)
bxx('curb', 'curb', -40, 40, -2.32, -2.12, -0.2, 0.14, 0.012)
L = []
for x in range(-38, 39, 6): L.append(bxx('_l', 'x', x, x + 3, -9.15, -9.0, 0.0, 0.004))
for y in (-2.55, -15.6): L.append(bxx('_l', 'x', -40, 40, y - 0.06, y + 0.06, 0.0, 0.004))
join(L, 'lines', 'paintW')
G = [bxx('_g', 'x', gx - 0.3, gx + 0.3, -2.12, -1.72, 0.105, 0.125) for gx in (-7.0, 6.0)]
join(G, 'drains', 'grate')
# bueiro na sarjeta
G = [bxx('_g', 'x', gx - 0.45, gx + 0.45, -2.6, -2.36, -0.005, 0.006) for gx in (-11.5, 9.5)]
join(G, 'gutterGrate', 'grate')

# ======================= fachada do banco (tijolo) e o caixa =======================
F = []
F.append(bxx('_f', 'x', -16, -1.0, YF, YF + 0.45, 0.12, 9.0)); F.append(bxx('_f', 'x', 1.0, 16, YF, YF + 0.45, 0.12, 9.0))
F.append(bxx('_f', 'x', -1.0, 1.0, YF, YF + 0.45, 2.4, 9.0))
fac = join(F, 'facade', 'brick')
# vitrines/janelas do 1º andar e porta de aço da loja vizinha
W = []
for wx in (-7.5, -4.5, 4.5, 7.5, 11):
    for wz in (4.0, 6.7):
        cutbox(fac, wx - 0.7, wx + 0.7, YF - 0.1, YF + 0.2, wz - 0.75, wz + 0.75)
        W.append(bxx('_w', 'x', wx - 0.7, wx + 0.7, YF + 0.16, YF + 0.18, wz - 0.75, wz + 0.75))
join(W, 'winGlass', 'winLit')
S = []
for wx in (-7.5, -4.5, 4.5, 7.5, 11):
    for wz in (4.0, 6.7):
        S.append(bxx('_s', 'x', wx - 0.78, wx + 0.78, YF - 0.06, YF + 0.02, wz - 0.84, wz - 0.75))   # peitoril de pedra
join(S, 'sills', 'stone')
cutbox(fac, -8.2, -4.8, YF - 0.1, YF + 0.3, 0.12, 2.9)
bxx('shutter', 'shutter', -8.2, -4.8, YF + 0.12, YF + 0.16, 0.12, 2.9)
bxx('shutterBox', 'steelDark', -8.3, -4.7, YF - 0.05, YF + 0.12, 2.9, 3.15, 0.01)
# entrada do banco (vidro escuro, fechada)
cutbox(fac, 3.0, 5.8, YF - 0.1, YF + 0.3, 0.12, 2.9)
bxx('bankDoor', 'glassDark', 3.0, 5.8, YF + 0.15, YF + 0.17, 0.12, 2.9)
D = [bxx('_d', 'x', x - 0.04, x + 0.04, YF + 0.1, YF + 0.18, 0.12, 2.9) for x in (3.0, 4.4, 5.8)] + [bxx('_d', 'x', 3.0, 5.8, YF + 0.1, YF + 0.18, 2.82, 2.9)]
join(D, 'doorFrame', 'alu')
# rodapé de granito e cornija
pl_ = bxx('plinth', 'granite', -16, 16, YF - 0.03, YF + 0.02, 0.12, 0.6); cutbox(pl_, -0.52, 0.52, YF - 0.1, YF + 0.1, 0.22, 0.7)
bxx('cornice', 'stone', -16, 16, YF - 0.25, YF + 0.1, 8.6, 9.0, 0.02)
bxx('band', 'stone', -16, 16, YF - 0.08, YF + 0.02, 2.95, 3.15, 0.01)
for x in (-16.5, 16.5): bxx('pier%d' % (x > 0), 'stone', x - 0.5, x + 0.5, YF - 0.12, YF + 0.45, 0.12, 9.0, 0.01)
# trecho da parede em volta do caixa (some no raio-x)
wa = bxx('wallATM', 'brick', -1.0, 1.0, YF, YF + 0.45, 0.12, 2.4)
cutbox(wa, -0.44, 0.44, YF - 0.1, YF + 0.6, 0.3, 1.84)
bxx('trimATM', 'granite', -0.52, 0.52, YF - 0.04, YF + 0.01, 0.22, 0.3, 0.005)
T = [bxx('_t', 'x', -0.52, -0.44, YF - 0.04, YF + 0.01, 0.22, 1.92), bxx('_t', 'x', 0.44, 0.52, YF - 0.04, YF + 0.01, 0.22, 1.92), bxx('_t', 'x', -0.52, 0.52, YF - 0.04, YF + 0.01, 1.84, 1.92)]
join(T, 'trimFrame', 'granite')

# ----- o caixa eletrônico -----
FY = YF - 0.06   # frente do painel
# painel superior (inox) com tela, teclado, leitor e boca de saída
fa = bxx('fascia', 'steel', -0.43, 0.43, FY, FY + 0.06, 0.96, 1.83)
cutbox(fa, -0.19, 0.19, FY - 0.1, FY + 0.1, 1.2, 1.48)          # janela da tela
cutbox(fa, -0.2, 0.18, FY - 0.1, FY + 0.03, 0.99, 1.01)          # boca de saída das notas
bxx('screen', 'screen', -0.19, 0.19, FY + 0.04, FY + 0.045, 1.2, 1.48)
bxx('bezel', 'blackPlastic', -0.23, 0.23, FY - 0.015, FY + 0.002, 1.16, 1.52, 0.006)
cutbox(bpy.data.objects['bezel'], -0.19, 0.19, FY - 0.1, FY + 0.1, 1.2, 1.48)
bxx('hood', 'steel', -0.36, 0.36, FY - 0.17, FY, 1.6, 1.63, 0.004)
for s in (-1, 1): prof('hoodSide%d' % (s > 0), 'steel', [(s * 0.36 - 0.006, 1.48), (s * 0.36 - 0.006, 1.63), (s * 0.36 + 0.006, 1.63), (s * 0.36 + 0.006, 1.48)], FY - 0.17, FY)
hs = [bpy.data.objects['hoodSide0'], bpy.data.objects['hoodSide1']]
for o in hs: o.rotation_euler = (0, 0, 0)
join(hs, 'hoodSides', 'steel')
# bancada inclinada do teclado
sh = bxx('shelf', 'steel', -0.33, 0.33, FY - 0.26, FY, 1.085, 1.11, 0.004)
for v in sh.data.vertices: v.co.z += (FY - v.co.y) * 0.19
K = []
for i in range(4):
    for j in range(3):
        kx = -0.08 + j * 0.05; ky = FY - 0.06 - i * 0.045; kz = 1.12 + (FY - ky) * 0.19 + 0.006
        K.append(bxx('_k', 'x', kx - 0.019, kx + 0.019, ky - 0.017, ky + 0.017, kz, kz + 0.01, 0.003))
    kx = 0.1; ky = FY - 0.06 - i * 0.045; kz = 1.12 + (FY - ky) * 0.19 + 0.006
    K.append(bxx('_k', 'x', kx - 0.03, kx + 0.03, ky - 0.017, ky + 0.017, kz, kz + 0.01, 0.003))
join(K, 'keys', 'keys')
bxx('cardSlot', 'blackPlastic', 0.24, 0.36, FY - 0.035, FY, 1.3, 1.36, 0.004)
bxx('cardLed', 'ledG', 0.25, 0.35, FY - 0.036, FY - 0.03, 1.365, 1.372)
bxx('receipt', 'blackPlastic', 0.24, 0.36, FY - 0.02, FY, 1.05, 1.07, 0.003)
bxx('privacy', 'blackPlastic', -0.43, 0.43, FY - 0.01, FY, 1.78, 1.83)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.018, location=(0, FY - 0.005, 1.7)); fin(bpy.context.object, 'camDome', 'glassDark', 0, True)
bxx('fasciaLed', 'ledB', -0.4, 0.4, FY - 0.003, FY, 1.555, 1.565)
# painel inferior (sai no arrombamento)
fl = bxx('fasciaLow', 'steel', -0.43, 0.43, FY, FY + 0.04, 0.3, 0.955, 0.003)
bxx('fasciaLowLip', 'blackPlastic', -0.43, 0.43, FY - 0.006, FY, 0.93, 0.955)
# corpo do módulo dentro da parede
U = [bxx('_u', 'x', -0.42, -0.4, FY + 0.06, 2.45, 0.3, 1.84), bxx('_u', 'x', 0.4, 0.42, FY + 0.06, 2.45, 0.3, 1.84),
     bxx('_u', 'x', -0.42, 0.42, FY + 0.06, 2.45, 1.82, 1.84), bxx('_u', 'x', -0.42, 0.42, 2.43, 2.45, 0.3, 1.84)]
join(U, 'unit', 'steelDark')
# cofre: chapas grossas, porta com dobradiça em x=-0.38
SY0, SY1, SZ0, SZ1, T_ = FY + 0.08, 2.38, 0.31, 0.95, 0.03
SF = [bxx('_s', 'x', -0.39, 0.39, SY0, SY1, SZ0, SZ0 + T_), bxx('_s', 'x', -0.39, 0.39, SY0, SY1, SZ1 - T_, SZ1),
      bxx('_s', 'x', -0.39, -0.39 + T_, SY0, SY1, SZ0, SZ1), bxx('_s', 'x', 0.39 - T_, 0.39, SY0, SY1, SZ0, SZ1), bxx('_s', 'x', -0.39, 0.39, SY1 - T_, SY1, SZ0, SZ1)]
join(SF, 'safe', 'safePaint')
dr = bxx('safeDoor', 'safePaint', -0.39, 0.39, SY0 - 0.035, SY0, SZ0, SZ1, 0.004)
dh = [cyl('_h', 'x', (0.24, SY0 - 0.05, 0.66), 0.045, 0.03, 'Y', 32), cyl('_h', 'x', (0.24, SY0 - 0.07, 0.66), 0.012, 0.03, 'Y', 12),
      bxx('_h', 'x', 0.23, 0.25, SY0 - 0.095, SY0 - 0.08, 0.6, 0.72, 0.004)]
join(dh, 'safeDial', 'chrome')
for k in range(3):   # ferrolhos
    bxx('bolt%d' % k, 'chrome', 0.36, 0.44, SY0 - 0.025, SY0 - 0.005, 0.42 + k * 0.2, 0.46 + k * 0.2, 0.003)
B_ = [bpy.data.objects['bolt%d' % k] for k in range(3)]; join(B_, 'bolts', 'chrome')
hg = [cyl('_g', 'x', (-0.4, SY0 - 0.02, z), 0.012, 0.09, 'Z', 12) for z in (0.42, 0.84)]; join(hg, 'hinges', 'chrome')
# cassetes de dinheiro (3) + rejeito, cada um com notas e cartucho de tinta
for i in range(3):
    z0 = 0.355 + i * 0.165
    C = [bxx('_c', 'x', -0.33, 0.33, SY0 + 0.04, SY1 - 0.06, z0, z0 + 0.008), bxx('_c', 'x', -0.33, -0.322, SY0 + 0.04, SY1 - 0.06, z0, z0 + 0.13),
         bxx('_c', 'x', 0.322, 0.33, SY0 + 0.04, SY1 - 0.06, z0, z0 + 0.13), bxx('_c', 'x', -0.33, 0.33, SY0 + 0.04, SY0 + 0.05, z0, z0 + 0.13),
         bxx('_c', 'x', -0.33, 0.33, SY1 - 0.07, SY1 - 0.06, z0, z0 + 0.13), bxx('_c', 'x', -0.33, 0.33, SY0 + 0.04, SY1 - 0.06, z0 + 0.122, z0 + 0.13)]
    join(C, 'cas%d' % i, 'cassette')
    bxx('notes%d' % i, 'notesEdge', -0.078, 0.078, SY0 + 0.09, SY1 - 0.14, z0 + 0.012, z0 + 0.082, 0.001)
    bxx('pusher%d' % i, 'blackPlastic', -0.1, 0.1, SY1 - 0.14, SY1 - 0.12, z0 + 0.01, z0 + 0.11, 0.003)
    d = cyl('dye%d' % i, 'dyeCart', (0.2, SY0 + 0.25, z0 + 0.065), 0.022, 0.16, 'Y', 20)
    cyl('dyeCap%d' % i, 'chrome', (0.2, SY0 + 0.16, z0 + 0.065), 0.024, 0.02, 'Y', 20)
    bxx('handle%d' % i, 'blackPlastic', -0.06, 0.06, SY0 + 0.03, SY0 + 0.045, z0 + 0.09, z0 + 0.11, 0.003)
# sensores e alarme
bxx('sVib', 'sensorBox', -0.2, -0.12, SY1 - 0.2, SY1 - 0.14, SZ1 - 0.055, SZ1 - 0.03, 0.003)
cyl('sHeat', 'sensorWhite', (-0.36 + 0.01, SY0 + 0.4, 0.86), 0.02, 0.015, 'X', 20)
bxx('sDoor', 'sensorBox', 0.3, 0.36, SY0 + 0.005, SY0 + 0.03, 0.88, 0.92, 0.002)
bxx('alarm', 'sensorBox', 0.12, 0.34, 2.05, 2.3, 1.45, 1.6, 0.006)
cyl('antenna', 'blackPlastic', (0.3, 2.2, 1.7), 0.006, 0.22, 'Z', 8)
bxx('dispenser', 'steelDark', -0.32, 0.12, FY + 0.12, 2.1, 0.98, 1.2, 0.006)
bxx('pc', 'steelDark', -0.32, 0.05, 1.9, 2.35, 1.3, 1.7, 0.006)
# fios dos sensores ao alarme
def wire(name, pts, r=0.0035):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, q in enumerate(pts): sp.points[i].co = (*q, 1)
    ob = bpy.data.objects.new(name, cu); COL.objects.link(ob); cu.materials.append(mat('wire'))
    sel([ob]); bpy.ops.object.convert(target='MESH'); o = bpy.context.object; o.name = name; o['uvdone'] = 1; o.select_set(False); return o
wire('wireVib', [(-0.16, SY1 - 0.17, SZ1 - 0.03), (-0.16, SY1 - 0.17, SZ1 + 0.02), (0.2, 2.25, SZ1 + 0.02), (0.2, 2.25, 1.45)])
wire('wireHeat', [(-0.35, SY0 + 0.4, 0.86), (-0.35, SY0 + 0.4, SZ1 + 0.04), (0.22, 2.2, SZ1 + 0.04), (0.22, 2.2, 1.45)])
wire('wireDoor', [(0.33, SY0 + 0.03, 0.92), (0.33, SY0 + 0.1, SZ1 + 0.06), (0.25, 2.15, SZ1 + 0.06), (0.25, 2.15, 1.45)])

# ======================= postes, lixeira, balizadores, neon =======================
P = []
for lx in (-10.5, 10.5):
    P.append(cyl('_p', 'x', (lx, -1.85, 3.3), 0.075, 6.6, 'Z', 20)); P.append(cyl('_p', 'x', (lx, -1.85, 0.25), 0.12, 0.5, 'Z', 20))
    P.append(bxx('_p', 'x', lx - 0.04, lx + 0.04, -1.85, -0.75, 6.48, 6.56))
    P.append(bxx('_p', 'x', lx - 0.16, lx + 0.16, -1.1, -0.55, 6.42, 6.58, 0.02))
join(P, 'poles', 'poleGrey')
LH = [bxx('_h', 'x', lx - 0.13, lx + 0.13, -1.06, -0.59, 6.405, 6.42) for lx in (-10.5, 10.5)]; join(LH, 'lampGlow', 'lampSt')
BO = [cyl('_b', 'x', (bx, -1.95, 0.55), 0.07, 0.9, 'Z', 20) for bx in (-3.2, -2.0, 2.0, 3.2)]; join(BO, 'bollards', 'steelDark')
BI = [cyl('_b', 'x', (-2.6, 1.1, 0.55), 0.24, 0.86, 'Z', 28), cyl('_b', 'x', (-2.6, 1.1, 0.99), 0.255, 0.04, 'Z', 28)]; join(BI, 'bin', 'binGreen')
# letreiros de neon (sem marca): faixa magenta "24H" estilizada e faixa azul
def neon(name, m, x0, x1, z, th=0.035):
    return bxx(name, m, x0, x1, YF - 0.06, YF - 0.06 + th, z - th / 2, z + th / 2, 0.012)
N1 = [neon('_n', 'x', -3.4, -1.8, 3.35), neon('_n', 'x', -3.4, -1.8, 3.05)]
for x in (-3.4, -1.8): N1.append(bxx('_n', 'x', x - 0.0175, x + 0.0175, YF - 0.06, YF - 0.025, 3.05, 3.35, 0.012))
join(N1, 'neonA', 'neonMag')
N2 = [neon('_n', 'x', 2.2, 3.6, 2.55), neon('_n', 'x', 2.2, 3.6, 2.7)]; join(N2, 'neonB', 'neonCyan')
bxx('neonBack', 'blackPlastic', -3.5, -1.7, YF - 0.025, YF, 2.98, 3.42, 0.01)
# placa luminosa "24 h" acima do caixa
bxx('atmSign', 'signLit', -0.45, 0.45, YF - 0.08, YF - 0.02, 2.0, 2.28, 0.01)
bxx('atmSignBox', 'steelDark', -0.47, 0.47, YF - 0.02, YF + 0.01, 1.98, 2.3, 0.006)

# ======================= prédios do outro lado =======================
BL = []; BW = []
for i in range(11):
    bx = -30 + i * 6; h = 9 + (i * 37 % 9)
    BL.append(bxx('_b', 'x', bx - 2.9, bx + 2.9, -26, -20, 0, h))
    for wz in range(2, int(h) - 1, 3):
        for wx in (-1.8, 0, 1.8):
            if (i * 7 + wz * 3 + int(wx * 10)) % 5 > 1: BW.append(bxx('_w', 'x', bx + wx - 0.5, bx + wx + 0.5, -20.03, -19.99, wz, wz + 1.3))
join(BL, 'bldgs', 'brickDark'); join(BW, 'bldgWin', 'winLit')
bxx('sideFar', 'pavers', -40, 40, -20, -16, -0.2, 0.12)

# ======================= viatura (sem marcas) =======================
car = bpy.data.objects.new('car', None); COL.objects.link(car)
LEN = [(-2.42, 0.34), (-2.47, 0.62), (-2.32, 0.84), (-1.25, 0.92), (1.3, 0.93), (2.3, 0.86), (2.44, 0.62), (2.38, 0.34)]
body = prof('carBody', 'carWhite', LEN, -0.89, 0.89)
for x0 in (-1.45, 1.42):
    c = cyl('_wa', 'x', (x0, 0, 0.34), 0.39, 2.2, 'Y', 40); cut(body, c); bpy.data.objects.remove(c)
bevel(body, 0.06, 3)
cab = prof('carGlass', 'carGlass', [(-1.22, 0.9), (-0.68, 1.36), (0.7, 1.39), (1.38, 0.92)], -0.74, 0.74); bevel(cab, 0.05, 3)
roof = prof('carRoof', 'carWhite', [(-0.62, 1.37), (-0.6, 1.405), (0.66, 1.42), (0.68, 1.385)], -0.68, 0.68); bevel(roof, 0.02, 2)
pil = [bxx('_pl', 'x', -0.2, -0.12, -0.745, 0.745, 0.92, 1.38)]; join(pil, 'carPillar', 'carBlack')
bxx('carSkirt', 'carBlack', -2.0, 2.0, -0.9, 0.9, 0.3, 0.42, 0.02)
for s in (-1, 1):
    bxx('carBumper%d' % (s > 0), 'carBlack', s * 2.42 - 0.06, s * 2.42 + 0.06, -0.86, 0.86, 0.32, 0.5, 0.03)
door = bxx('carDoor', 'carBlack', -0.95, 0.15, 0.888, 0.902, 0.42, 0.9, 0.01)    # porta do motorista (lado +y = esquerdo do carro)
bxx('carDoorR', 'carBlack', -0.95, 0.15, -0.902, -0.888, 0.42, 0.9, 0.01)
bxx('carDoorRR', 'carBlack', 0.17, 1.1, -0.902, -0.888, 0.42, 0.9, 0.01); bxx('carDoorRL', 'carBlack', 0.17, 1.1, 0.888, 0.902, 0.42, 0.9, 0.01)
for s in (-1, 1):
    bxx('carHead%d' % (s > 0), 'headLamp', -2.47, -2.43, s * 0.62 - 0.17, s * 0.62 + 0.17, 0.66, 0.74, 0.01)
    bxx('carTail%d' % (s > 0), 'tailLamp', 2.43, 2.46, s * 0.66 - 0.15, s * 0.66 + 0.15, 0.68, 0.76, 0.01)
bxx('carGrille', 'blackPlastic', -2.48, -2.44, -0.4, 0.4, 0.45, 0.62, 0.01)
bxx('barBase', 'blackPlastic', -0.25, 0.25, -0.62, 0.62, 1.42, 1.46, 0.01)
bxx('barR', 'barRed', -0.2, 0.2, 0.02, 0.6, 1.46, 1.54, 0.02); bxx('barB', 'barBlue', -0.2, 0.2, -0.6, -0.02, 1.46, 1.54, 0.02)
for k, (wx, wy) in enumerate([(-1.45, 0.78), (1.42, 0.78), (-1.45, -0.78), (1.42, -0.78)]):
    t = cyl('wheel%d' % k, 'tire', (wx, wy, 0.34), 0.33, 0.24, 'Y', 40); bevel(t, 0.05, 3)
    rim = cyl('rim%d' % k, 'rim', (wx, wy + (0.1 if wy > 0 else -0.1), 0.34), 0.2, 0.06, 'Y', 24)
    rim.parent = t; rim.matrix_parent_inverse = t.matrix_world.inverted()
    t.location = (0, 0, 0); 
# coloca origem das rodas no centro e a porta na dobradiça
for k, (wx, wy) in enumerate([(-1.45, 0.78), (1.42, 0.78), (-1.45, -0.78), (1.42, -0.78)]):
    t = bpy.data.objects['wheel%d' % k]; sel([t]); bpy.context.scene.cursor.location = (wx, wy, 0.34); bpy.ops.object.origin_set(type='ORIGIN_CURSOR'); t.select_set(False)
sel([door]); bpy.context.scene.cursor.location = (-0.95, 0.9, 0.6); bpy.ops.object.origin_set(type='ORIGIN_CURSOR'); door.select_set(False)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and (o.name.startswith(('car', 'bar', 'wheel'))) and o.parent is None: o.parent = car
for o in list(bpy.data.objects):
    if o.name.startswith('rim'): pass
car.location = (0, 0, 0)

# ======================= UV em metros + salvar =======================
for ob in list(bpy.data.objects):
    if ob.type == 'MESH' and not ob.get('uvdone'): worlduv(ob)
for ob in bpy.data.objects:
    if ob.type == 'MESH' and ob.name.startswith(('carBody', 'carGlass', 'carRoof', 'wheel', 'dye', 'camDome')):
        sel([ob]); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); ob.select_set(False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'atm.blend'))
with open(os.path.join(OUT, 'objects.txt'), 'w') as f:
    for ob in bpy.data.objects:
        if ob.type == 'MESH': f.write('%s %d %s\n' % (ob.name, len(ob.data.vertices), [m.name for m in ob.data.materials]))
print('SAVED')
