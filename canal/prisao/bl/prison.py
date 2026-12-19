# Presídio de segurança máxima (estilo brutalista) - modelagem para o vídeo "fugir da prisão".
# Coordenadas Blender (Z para cima). Cela principal centrada em x=0, grades em y=0, pátio em y>3.95.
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

# ======================= BLOCO DE CELAS =======================
CX = [-7.5, -5.0, -2.5, 0.0, 2.5, 5.0, 7.5]
XB0, XB1 = -8.85, 8.85         # paredes laterais internas
YN, YS = 3.65, -6.25            # fundos das celas (norte = pátio, sul)
YC0, YC1 = -2.6, 0.0            # corredor
H = 2.8
bxx('slab', 'floor', XB0 - 0.3, XB1 + 0.3, YS - 0.3, YN + 0.3, -0.3, 0.0)
bxx('subgrade', 'gravel', XB0 - 0.3, XB1 + 0.3, YS - 0.3, YN + 0.3, -1.6, -1.25)
bxx('ceil', 'ceil', XB0, XB1, YS, YN, H, H + 0.3)
roof = [bxx('r0', 'conc', XB0 - 0.3, XB1 + 0.3, YS - 0.3, YN + 0.3, H + 0.3, H + 0.55)]
for y0, y1 in ((YN + 0.0, YN + 0.3), (YS - 0.3, YS)): roof.append(bxx('r', 'conc', XB0 - 0.3, XB1 + 0.3, y0, y1, H + 0.55, H + 1.0))
for x0, x1 in ((XB0 - 0.3, XB0), (XB1, XB1 + 0.3)): roof.append(bxx('r', 'conc', x0, x1, YS - 0.3, YN + 0.3, H + 0.55, H + 1.0))
join(roof, 'roof', 'conc')
W = []
# fundos das celas do norte (fachada) com janela-fenda; a da cela 0 fica separada para o raio-x
WINX, WINW, WZ0, WZ1 = 0.35, 0.14, 1.45, 2.45
for cx in CX:
    parts = [bxx('w', 'conc', cx - 1.25, cx + WINX - WINW / 2, YN, YN + 0.3, 0, H), bxx('w', 'conc', cx + WINX + WINW / 2, cx + 1.25, YN, YN + 0.3, 0, H),
             bxx('w', 'conc', cx + WINX - WINW / 2, cx + WINX + WINW / 2, YN, YN + 0.3, 0, WZ0), bxx('w', 'conc', cx + WINX - WINW / 2, cx + WINX + WINW / 2, YN, YN + 0.3, WZ1, H)]
    if cx == 0: join(parts, 'backWall0', 'conc')
    else: W += parts
    W.append(bxx('w', 'conc', cx - 1.25, cx + 1.25, YS - 0.3, YS, 0, H))
for i in range(len(CX) + 1):
    x = -8.75 + i * 2.5
    W.append(bxx('w', 'conc', x - 0.125, x + 0.125, YC1, YN, 0, H)); W.append(bxx('w', 'conc', x - 0.125, x + 0.125, YS, YC0, 0, H))
    W.append(bxx('w', 'conc', x - 0.125, x + 0.125, YC1 - 0.15, YC1 + 0.15, 0, H))
for cx in CX:
    W.append(bxx('w', 'conc', cx - 1.125, cx + 1.125, -0.15, 0.15, 2.4, H)); W.append(bxx('w', 'conc', cx - 1.125, cx + 1.125, YC0 - 0.15, YC0 + 0.15, 2.4, H))
# paredes das pontas do corredor com vão de porta
for xs in (XB0 - 0.3, XB1):
    W.append(bxx('w', 'conc', xs, xs + 0.3, YC0, YC0 + 0.7, 0, H)); W.append(bxx('w', 'conc', xs, xs + 0.3, YC1 - 0.7, YC1, 0, H)); W.append(bxx('w', 'conc', xs, xs + 0.3, YC0 + 0.7, YC1 - 0.7, 2.2, H))
    W.append(bxx('w', 'conc', xs, xs + 0.3, YC1, YN + 0.3, 0, H)); W.append(bxx('w', 'conc', xs, xs + 0.3, YS - 0.3, YC0, 0, H))
walls = join(W, 'walls', 'conc')
# aletas verticais da fachada (lado do pátio)
F = [bxx('f', 'conc', x - 0.12, x + 0.12, YN + 0.3, YN + 0.62, 0, H + 1.0) for x in [-8.75 + i * 2.5 for i in range(8)]]
F.append(bxx('f', 'conc', XB0 - 0.3, XB1 + 0.3, YN + 0.3, YN + 0.5, H + 0.3, H + 0.6))
join(F, 'fins', 'conc')
# vidro das janelas e grades externas da janela
G = []
for cx in CX: G.append(bxx('g', 'glass', cx + WINX - WINW / 2, cx + WINX + WINW / 2, YN + 0.12, YN + 0.14, WZ0, WZ1))
join(G, 'winGlass', 'glass')
# rodapé pintado (faixa) e faixa amarela/preta do piso diante das grades
bxx('stripe', 'hazard', XB0, XB1, YC1 - 0.42, YC1 - 0.17, 0.0, 0.002)
bxx('stripe2', 'hazard', XB0, XB1, YC0 + 0.17, YC0 + 0.42, 0.0, 0.002)

# --- grades ---
BARS, FL, LOCKS = [], [], []
for row, (yb, sgn) in enumerate(((0.0, 1), (YC0, -1))):
    for cx in CX:
        main = row == 0 and cx == 0
        tubes = []
        for i in range(17):
            x = cx - 1.0 + i * 0.125
            t = cyl('t', 'barPaint', (x, yb, 1.2), 0.019, 2.4, verts=16); tubes.append(t)
            if main:
                p = cyl('pin_%d' % i, 'pin', (x, yb, 1.2), 0.0095, 2.34, verts=12); cyluv(p, 1.0, 4.0)
        fl = [bxx('h', 'barPaint', cx - 1.125, cx + 1.125, yb - 0.04, yb + 0.04, z - 0.007, z + 0.007) for z in (0.12, 1.16, 2.33)]
        if main: join(tubes, 'bars0', 'barPaint'); join(fl, 'flats0', 'barPaint')
        else: BARS += tubes; FL += fl
        LOCKS.append(bxx('l', 'steelDark', cx + 0.66, cx + 0.94, yb - sgn * 0.12, yb - sgn * 0.04, 0.95, 1.3, 0.008))
        LOCKS.append(bxx('l', 'steelDark', cx - 0.32, cx + 0.12, yb - sgn * 0.07, yb - sgn * 0.03, 0.95, 1.1, 0.004))
join(BARS + FL, 'bars', 'barPaint'); join(LOCKS, 'locks', 'steelDark')
# --- mobília (todas as celas) ---
BED, MAT, TOI, DESK, LAMP, GLOW = [], [], [], [], [], []
for row, (y0, y1) in enumerate(((0.0, YN), (YS, YC0))):
    for cx in CX:
        yb = y1 - 1.1 if row == 0 else y0 + 1.1
        BED.append(bxx('b', 'steel', cx - 1.125, cx - 0.37, yb - 1.0, yb + 1.0, 0.4, 0.45, 0.004))
        for yy in (yb - 0.95, yb + 0.95): BED.append(bxx('b', 'steel', cx - 1.1, cx - 0.4, yy - 0.025, yy + 0.025, 0.0, 0.4, 0.003))
        MAT.append(bxx('m', 'mattress', cx - 1.1, cx - 0.4, yb - 0.97, yb + 0.97, 0.45, 0.58, 0.035))
        ty = y1 - 0.3 if row == 0 else y0 + 0.3
        TOI.append(bxx('t', 'steel', cx + 0.6, cx + 1.1, ty - 0.28, ty + 0.28, 0.0, 0.9, 0.03))
        DESK.append(bxx('d', 'steel', cx + 0.7, cx + 1.125, (y0 + y1) / 2 - 0.35, (y0 + y1) / 2 + 0.35, 0.74, 0.78, 0.004))
        DESK.append(cyl('s', 'steel', (cx + 0.55, (y0 + y1) / 2, 0.24), 0.15, 0.48, verts=20))
        cyy = (y0 + y1) / 2
        LAMP.append(bxx('lp', 'steelDark', cx - 0.2, cx + 0.2, cyy - 0.2, cyy + 0.2, H - 0.07, H, 0.006))
        GLOW.append(bxx('lg', 'lampCell', cx - 0.16, cx + 0.16, cyy - 0.16, cyy + 0.16, H - 0.075, H - 0.07))
join(BED, 'beds', 'steel'); join(MAT, 'mattress', 'mattress'); join(TOI + DESK, 'fixtures', 'steel'); join(LAMP, 'cellLamps', 'steelDark'); join(GLOW, 'cellGlow', 'lampCell')
bxx('blanket', 'blanket', -1.08, -0.42, 2.25, 3.0, 0.58, 0.64, 0.02)
bxx('pillow', 'blanket', -1.0, -0.5, 3.1, 3.45, 0.58, 0.68, 0.04)
cyl('bowl', 'steelDark', (0.85, 3.3, 0.91), 0.16, 0.02, verts=28)
# --- laje: armadura e sensor de vibração (só a cela principal) ---
RB = []
for z in (-0.06, -0.24):
    y = 0.08
    while y < YN - 0.05: RB.append(cyl('rb', 'rebar', (0, y, z), 0.008, 2.3, 'X', 8)); y += 0.15
    x = -1.1
    while x < 1.12: RB.append(cyl('rb', 'rebar', (x, YN / 2, z + 0.016), 0.008, YN - 0.1, 'Y', 8)); x += 0.15
join(RB, 'rebar', 'rebar')
bxx('vibSensor', 'sensor', 0.25, 0.45, 1.2, 1.36, -0.39, -0.3, 0.006)
cyl('sensorCable', 'cable', (0.35, 2.5, -0.33), 0.012, 2.3, 'Y', 10)
# --- corredor: luminárias, portas de aço nas pontas ---
CL, CG = [], []
for cx in CX:
    CL.append(bxx('c', 'steelDark', cx - 0.65, cx + 0.65, -1.38, -1.22, H - 0.06, H, 0.004)); CG.append(bxx('c', 'lampCorr', cx - 0.62, cx + 0.62, -1.36, -1.24, H - 0.065, H - 0.06))
join(CL, 'corrLamps', 'steelDark'); join(CG, 'corrGlow', 'lampCorr')
for nm, xs in (('doorW', XB0 - 0.15), ('doorE', XB1 + 0.15)):
    d = [bxx('d', 'steelDoor', xs - 0.05, xs + 0.05, YC0 + 0.72, YC1 - 0.72, 0.02, 2.18, 0.01), bxx('d', 'steelDark', xs - 0.08, xs + 0.08, YC0 + 1.12, YC1 - 1.12, 1.5, 1.8, 0.005)]
    join(d, nm, None)

# ======================= PÁTIO =======================
YY0, YW0, YW1, YF = YN + 0.3, 24.0, 24.5, 32.0
bxx('yard', 'yard', -45, 45, YY0, YW0, -0.2, 0.0)
bxx('wall', 'conc', -45, 45, YW0, YW1, 0, 6.5)
cap = cyl('wallCap', 'concSmooth', (0, (YW0 + YW1) / 2, 6.5), 0.42, 90, 'X', 48)
P = [bxx('p', 'conc', x - 0.35, x + 0.35, YW0 - 0.3, YW0, 0, 6.2) for x in range(-42, 43, 6)]
for xs in (-45, 44.5): P.append(bxx('p', 'conc', xs, xs + 0.5, YY0, YW0, 0, 6.5))
join(P, 'pilasters', 'conc')
# prédios vizinhos ao bloco
NB = [bxx('n', 'conc', -45, XB0 - 0.3, YS - 6, YY0, 0, 6.0), bxx('n', 'conc', XB1 + 0.3, 45, YS - 6, YY0, 0, 6.0)]
join(NB, 'bldgs', 'conc')
NW = []
for x in [v * 2.5 + 1.25 for v in range(-18, 18)]:
    if abs(x) < 9.4: continue
    for z in (1.5, 4.2): NW.append(bxx('nw', 'steelDark', x - 0.08, x + 0.08, YY0 - 0.02, YY0 + 0.01, z, z + 1.0))
join(NW, 'bldgWins', 'steelDark')
# faixas e grelhas no pátio, bancos
L = [bxx('ln', 'paintY', -30, 30, 21.6, 21.72, 0, 0.003), bxx('ln', 'paintY', -30, 30, 8.0, 8.12, 0, 0.003)]
for x in range(-30, 31, 10): L.append(bxx('ln', 'paintY', x - 0.06, x + 0.06, 8.0, 21.7, 0, 0.003))
join(L, 'lines', 'paintY')
DR = [bxx('dr', 'grate', x - 0.3, x + 0.3, 15.7, 16.0, 0, 0.004) for x in (-12, -4, 4, 12)]
join(DR, 'drains', 'grate')
BN = []
for x in (-14, 14):
    BN += [bxx('bn', 'concSmooth', x - 1.2, x + 1.2, 12.0, 12.45, 0.38, 0.46, 0.01), bxx('bn', 'concSmooth', x - 1.0, x - 0.8, 12.05, 12.4, 0, 0.38), bxx('bn', 'concSmooth', x + 0.8, x + 1.0, 12.05, 12.4, 0, 0.38)]
join(BN, 'benches', 'concSmooth')
# postes de luz do pátio
PL, PH = [], []
for x in range(-36, 37, 12):
    PL.append(cyl('pl', 'galv', (x, 22.6, 4.5), 0.09, 9.0, verts=16, r2=0.06)); PL.append(bxx('pa', 'galv', x - 0.05, x + 0.05, 21.4, 22.6, 8.85, 8.95))
    PL.append(bxx('ph', 'steelDark', x - 0.22, x + 0.22, 21.1, 21.7, 8.8, 8.98, 0.01)); PH.append(bxx('pg', 'lampYard', x - 0.18, x + 0.18, 21.15, 21.65, 8.79, 8.8))
join(PL, 'poles', None); join(PH, 'poleGlow', 'lampYard')
# torres de vigia (sobre o muro)
for k, tx in enumerate((-16.0, 18.0)):
    T = [bxx('t', 'conc', tx - 1.1, tx + 1.1, 23.15, 25.35, 0, 9.0), bxx('t', 'conc', tx - 1.9, tx + 1.9, 22.35, 26.15, 9.0, 9.35, 0.01),
         bxx('t', 'conc', tx - 2.1, tx + 2.1, 22.15, 26.35, 11.6, 11.9, 0.01)]
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)): T.append(bxx('t', 'conc', tx + sx * 1.75 - 0.15, tx + sx * 1.75 + 0.15, 24.25 + sy * 1.75 - 0.15, 24.25 + sy * 1.75 + 0.15, 9.35, 11.6))
    T.append(bxx('t', 'conc', tx - 1.9, tx + 1.9, 22.35, 26.15, 9.35, 10.1))
    join(T, 'tower_%d' % k, 'conc')
    TG = [bxx('g', 'glass', tx - 1.6, tx + 1.6, 22.4, 22.45, 10.1, 11.6), bxx('g', 'glass', tx - 1.6, tx + 1.6, 26.05, 26.1, 10.1, 11.6),
          bxx('g', 'glass', tx - 1.85, tx - 1.8, 22.6, 25.9, 10.1, 11.6), bxx('g', 'glass', tx + 1.8, tx + 1.85, 22.6, 25.9, 10.1, 11.6)]
    join(TG, 'towerGlass_%d' % k, 'glass')
    bxx('towerIn_%d' % k, 'towerIn', tx - 1.7, tx + 1.7, 22.5, 26.0, 9.36, 11.55)
# zona de cascalho e sensores de micro-ondas
bxx('gravel', 'gravel', -45, 45, YW1, YF, -0.05, 0.02)
for k, x in enumerate((-45.0, -15.0, 15.0, 45.0)):
    M = [cyl('mp', 'galv', (x, 28.2, 0.55), 0.06, 1.1, verts=16), bxx('mb', 'galv', x - 0.25, x + 0.25, 28.0, 28.4, 0, 0.06)]
    join(M, 'mwPole_%d' % k, 'galv')
    bxx('mwHead_%d' % k, 'sensorWhite', x - 0.17, x + 0.17, 28.08, 28.32, 1.0, 1.42, 0.03)
# cerca com sensores
FP = []
for x in range(-45, 46, 3):
    FP.append(cyl('fp', 'galv', (x, YF, 2.3), 0.05, 4.6, verts=14))
    FP.append(bxx('fa', 'galv', x - 0.03, x + 0.03, YF - 0.45, YF + 0.03, 4.55, 4.6))
FP.append(cyl('fr', 'galv', (0, YF, 4.5), 0.03, 90, 'X', 10)); FP.append(cyl('fr', 'galv', (0, YF, 0.08), 0.03, 90, 'X', 10))
join(FP, 'fencePosts', 'galv')
bxx('fenceMesh', 'chain', -45, 45, YF + 0.04, YF + 0.045, 0.06, 4.5)
CB = [cyl('cb', 'cable', (0, YF - 0.03, z), 0.009, 90, 'X', 8) for z in (1.2, 2.4, 3.6)]
join(CB, 'fenceCable', 'cable')
SB = [bxx('sb', 'sensor', x - 0.07, x + 0.07, YF - 0.1, YF - 0.05, 1.12, 1.32, 0.004) for x in range(-45, 46, 3)]
join(SB, 'fenceBoxes', 'sensor')
# concertina em cima da cerca
pts = []; n = 3600
for i in range(n):
    a = i * 0.5; xx = -45 + 90 * i / n; pts.append((xx, YF - 0.2 + 0.36 * math.cos(a), 4.95 + 0.36 * math.sin(a)))
cu = bpy.data.curves.new('razor', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.006; cu.bevel_resolution = 1
sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
for i, q in enumerate(pts): sp.points[i].co = (*q, 1)
ro = bpy.data.objects.new('razor', cu); COL.objects.link(ro); cu.materials.append(mat('galv'))
sel([ro]); bpy.ops.object.convert(target='MESH'); ro = bpy.context.object; ro.name = 'razor'
# campo, árvores
bxx('field', 'field', -80, 80, YF, 110, -0.1, 0.0)
bxx('fieldN', 'field', -80, 80, YS - 40, YS - 6, -0.1, 0.0)
tx_ = bpy.data.textures.new('tn', 'CLOUDS'); tx_.noise_scale = 0.6
TR = []
for i in range(80):
    hx = -78 + i * 2.0 + (i * 37 % 7) * 0.4; hy = 52 + (i * 13 % 11) * 1.5; rr = 1.7 + (i * 7 % 5) * 0.45
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rr, location=(hx, hy, rr * 1.15)); t = bpy.context.object; t.scale = (1, 1, 1.35 + (i % 3) * 0.2)
    d = t.modifiers.new('d', 'DISPLACE'); d.texture = tx_; d.strength = rr * 0.5; d.texture_coords = 'GLOBAL'
    sel([t]); bpy.ops.object.modifier_apply(modifier='d'); bpy.ops.object.transform_apply(scale=True); TR.append(t)
join(TR, 'trees', 'tree')

# ======================= UV em metros + salvar =======================
for ob in list(bpy.data.objects):
    if ob.type == 'MESH' and not ob.get('uvdone'): worlduv(ob)
for ob in bpy.data.objects:
    if ob.type == 'MESH' and ob.name in ('trees', 'mattress', 'blanket', 'pillow', 'rebar'):
        sel([ob]); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(60)); ob.select_set(False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'prison.blend'))
with open(os.path.join(OUT, 'objects.txt'), 'w') as f:
    for ob in bpy.data.objects:
        if ob.type == 'MESH': f.write('%s %d %s\n' % (ob.name, len(ob.data.vertices), [m.name for m in ob.data.materials]))
print('SAVED')
