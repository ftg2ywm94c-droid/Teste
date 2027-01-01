# Jararaca, cena 5 (fim): macro dos dentes de baixo e da gengiva, sem rosto. No "gengiva" (19,59 s) um fio vermelho fino
# aparece na linha da gengiva e uma gota escorre devagar pela gengiva. Uso: blender -b -P gengiva.py -- f0 f1 passo
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
from mathutils import Vector
BX = Vector((0.0, 0.0, 0.0)); ENTRY = Vector((0.0, 0.0, -999.0))
exec(open(os.path.join(HERE, '_base.py')).read())
V = Vector; EXPO0 = 0.0
def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def ease_in(x): x = min(1.0, max(0.0, x)); return x ** 3
R = random.Random(3)
RA = 2.2                                           # arco dos dentes: centro em (0, RA)
def arc(phi, r=RA): return V((r * math.sin(phi), RA - r * math.cos(phi), 0))
TEETH = [(-0.66, 0.6, 1.0, True), (-0.39, 0.52, 0.86, False), (-0.13, 0.5, 0.88, False), (0.13, 0.5, 0.9, False), (0.39, 0.52, 0.84, False), (0.66, 0.6, 1.0, True)]
def zm(phi):                                       # linha da gengiva: desce no meio de cada dente, sobe nas papilas entre eles
    best = 9
    for p, w, h, c in TEETH: best = min(best, abs(phi - p))
    u = min(1.0, best / 0.13); return -0.06 + 0.3 * u ** 2.2

# ---------- materiais ----------
m, nt, out = node_mat('enamel'); co = texco(nt); sz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sz.inputs[0])
zr = nt.nodes.new('ShaderNodeMapRange'); zr.inputs['From Min'].default_value = 0.0; zr.inputs['From Max'].default_value = 1.0; nt.links.new(sz.outputs['Z'], zr.inputs['Value'])
col = ramp(nt, zr.outputs['Result'], [(0.0, (0.86, 0.78, 0.6)), (0.3, (0.93, 0.89, 0.8)), (0.75, (0.95, 0.93, 0.88)), (1.0, (0.82, 0.86, 0.9))]).outputs['Color']
col = mixc(nt, 0.08, col, noise(nt, 12, 5, 0.6, co).outputs['Color'], 'OVERLAY')
per = nt.nodes.new('ShaderNodeTexWave'); per.bands_direction = 'Z'; per.inputs['Scale'].default_value = 9; per.inputs['Distortion'].default_value = 2; nt.links.new(co, per.inputs['Vector'])
b = P(nt, **{'Roughness': 0.12, 'Subsurface Weight': 0.7, 'Subsurface Radius': (1, 0.9, 0.75), 'Subsurface Scale': 0.06, 'Coat Weight': 0.9, 'Coat Roughness': 0.04, 'Specular IOR Level': 0.6, 'Transmission Weight': 0.08})
nt.links.new(col, b.inputs['Base Color']); nt.links.new(bump(nt, math_(nt, 'MULTIPLY_ADD', per.outputs['Fac'], 0.3, noise(nt, 80, 5, 0.6, co).outputs['Fac']), 0.06, 0.003).outputs['Normal'], b.inputs['Normal'])
nt.links.new(b.outputs[0], out.inputs[0])
m, nt, out = node_mat('gum'); co = texco(nt); sz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sz.inputs[0])
st = nt.nodes.new('ShaderNodeTexVoronoi'); st.inputs['Scale'].default_value = 70; st.feature = 'SMOOTH_F1'; nt.links.new(co, st.inputs['Vector'])
zg = nt.nodes.new('ShaderNodeMapRange'); zg.inputs['From Min'].default_value = 0.1; zg.inputs['From Max'].default_value = -0.9; nt.links.new(sz.outputs['Z'], zg.inputs['Value'])
col = ramp(nt, zg.outputs['Result'], [(0.0, (0.9, 0.56, 0.54)), (0.55, (0.86, 0.48, 0.48)), (1.0, (0.78, 0.3, 0.34))]).outputs['Color']
col = mixc(nt, 0.25, col, ramp(nt, noise(nt, 5, 6, 0.6, co).outputs['Fac'], [(0.3, (0.85, 0.75, 0.78)), (0.7, (1, 1, 1))]).outputs['Color'], 'MULTIPLY')
cap = ramp(nt, noise(nt, 14, 8, 0.75, co).outputs['Fac'], [(0.5, (1, 1, 1)), (0.56, (0.78, 0.4, 0.44)), (0.6, (1, 1, 1))]).outputs['Color']
col = mixc(nt, math_(nt, 'MULTIPLY', zg.outputs['Result'], 0.6), col, cap, 'MULTIPLY')
b = P(nt, **{'Roughness': 0.2, 'Subsurface Weight': 0.8, 'Subsurface Radius': (1, 0.35, 0.3), 'Subsurface Scale': 0.08, 'Coat Weight': 0.5, 'Coat Roughness': 0.22, 'Specular IOR Level': 0.35})
nt.links.new(col, b.inputs['Base Color']); nt.links.new(bump(nt, math_(nt, 'MULTIPLY_ADD', noise(nt, 40, 5, 0.6, co).outputs['Fac'], 0.3, st.outputs['Distance']), 0.35, 0.006).outputs['Normal'], b.inputs['Normal'])
nt.links.new(b.outputs[0], out.inputs[0])
simple('blood', (0.5, 0.02, 0.03), 0.08, 0.5, (1, 0.1, 0.1), 0.9, 0.02)
simple('tongueb', (0.78, 0.42, 0.44), 0.35, 0.7, (1, 0.4, 0.4), 0.4, 0.05, 40)

# ---------- dentes ----------
def tooth(name, phi, w, h, canine):
    c = arc(phi); tang = V((math.cos(phi), math.sin(phi), 0)); nrm = V((-math.sin(phi), math.cos(phi), 0))   # nrm aponta para dentro da boca
    Vt = []; Ft = []; NS, NA = 26, 28; zs = np.linspace(-0.5, h, NS)
    for z in zs:
        v = max(0.0, z / h)
        ww = w * 0.5 * (0.72 + 0.28 * v ** 0.6) * (1 - (0.55 * max(0, v - 0.8) / 0.2 if canine else 0))
        tt = 0.17 * (1 - 0.8 * v ** 1.3) + 0.025
        for k in range(NA):
            a = 2 * math.pi * k / NA; ca, sa = math.cos(a), math.sin(a)
            px = ww * math.copysign(abs(ca) ** (2 / 3.0), ca); py = tt * math.copysign(abs(sa) ** (2 / 3.0), sa)
            zz = z
            if canine: zz = z - 0.25 * abs(px / w) * max(0, v - 0.6)
            else: zz = z - 0.03 * (px / w) ** 2 * (v > 0.9)
            p = c + tang * px + nrm * (py + 0.06 * (1 - v)) + V((0, 0, zz)); Vt.append(p)
    for i in range(NS - 1):
        for k in range(NA): a = i * NA + k; b_ = i * NA + (k + 1) % NA; Ft.append((a, b_, b_ + NA, a + NA))
    top = len(Vt); cc = c + nrm * 0.06 + V((0, 0, h)); Vt.append(cc)
    for k in range(NA): Ft.append(((NS - 1) * NA + k, (NS - 1) * NA + (k + 1) % NA, top))
    o = mesh_obj(name, Vt, Ft, 'enamel'); o.modifiers.new('sub', 'SUBSURF').levels = 2; return o
for i, (p, w, h, c) in enumerate(TEETH): tooth('t%d' % i, p, w, h, c)

# ---------- gengiva: abraça o colo dos dentes e desce para a mucosa ----------
NP, NSg = 220, 40; Vg = []; Fg = []
phis = np.linspace(-0.95, 0.95, NP)
for phi in phis:
    for j in range(NSg):
        s = j / (NSg - 1)
        r = RA + 0.17 - 0.02 + 0.32 * s ** 0.6 - 0.12 * s ** 2           # sai do dente para fora (frente) e volta
        z = zm(phi) * (1 - s) - 2.6 * s ** 1.15
        q = arc(phi, r); Vg.append((q.x, q.y, z + 0.05 * (1 - s) * 0))
for i in range(NP - 1):
    for j in range(NSg - 1): a = i * NSg + j; Fg.append((a, a + 1, a + NSg + 1, a + NSg))
# por trás dos dentes (lingual), simples
for i_, phi in enumerate(phis):
    pass
GUM = mesh_obj('gum', Vg, Fg, 'gum'); GUM.modifiers.new('sub', 'SUBSURF').levels = 1
Vl = []; Fl = []
for phi in phis:
    for j in range(12):
        s = j / 11; q = arc(phi, RA - 0.12 - 0.5 * s); Vl.append((q.x, q.y, zm(phi) - 0.02 - 0.8 * s))
for i in range(NP - 1):
    for j in range(11): a = i * 12 + j; Fl.append((a, a + 12, a + 13, a + 1))
mesh_obj('gumL', Vl, Fl, 'gum')
TONG = bmesh.new(); bmesh.ops.create_uvsphere(TONG, u_segments=32, v_segments=16, radius=1.0)
Vtg = [v.co.copy() for v in TONG.verts]; Ftg = [[v.index for v in f.verts] for f in TONG.faces]; TONG.free()
tg = mesh_obj('tongue', Vtg, Ftg, 'tongueb'); tg.scale = (2.8, 1.8, 0.9); tg.location = (0, RA + 1.0, 0.05)

# ---------- sangue na linha da gengiva ----------
BLD = []
for k, (p, w, h, c) in enumerate(TEETH[1:5]):
    phs = np.linspace(p - 0.12, p + 0.12, 26)
    pts = [arc(ph, RA + 0.175) + V((0, 0, zm(ph) + 0.005)) for ph in phs]
    o = tube('bl%d' % k, pts, [0.03 * math.sin(math.pi * u) ** 0.5 + 0.004 for u in np.linspace(0, 1, 26)], 'blood', 10, ymin=None)
    BLD.append(o)
bmd = bmesh.new(); bmesh.ops.create_uvsphere(bmd, u_segments=20, v_segments=12, radius=0.085)
DROPG = mesh_obj('dropg', [v.co.copy() for v in bmd.verts], [[v.index for v in f.verts] for f in bmd.faces], 'blood'); bmd.free()
def gum_pt(phi, s):
    r = RA + 0.15 + 0.32 * s ** 0.6 - 0.12 * s ** 2; return arc(phi, r) + V((0, 0, zm(phi) * (1 - s) - 2.6 * s ** 1.15))

# ---------- luz e câmera ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (*L3((0.82, 0.52, 0.52)), 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
def light(kind, name, loc, energy, size, color, target):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size
    ob = bpy.data.objects.new(name, ld); COL.objects.link(ob); ob.location = loc
    ob.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return ob
light('AREA', 'key', (1.5, -6, 5), 1100, 4, (1.0, 0.96, 0.9), (0, 0, 0))
light('AREA', 'fill', (-4, -5, -1), 500, 5, (0.9, 0.94, 1.0), (0, 0, -0.3))
light('AREA', 'rim', (0, 4, 3), 600, 3, (1.0, 0.92, 0.88), (0, 0, 0.3))
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(CAM); sc.camera = CAM
CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 24; CAM.data.clip_start = 0.01; CAM.data.clip_end = 200; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 4.0
def look(pos, tgt, lens):
    CAM.location = pos; d = V(tgt) - V(pos); CAM.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens; CAM.data.dof.focus_distance = d.length
LBL = []
def state(t):
    u = ease((t - 17.55) / 3.0)
    pos = V((0.9, -7.5, 1.6)).lerp(V((0.35, -5.2, 0.7)), u); tgt = V((0.05, 0.1, -0.05)).lerp(V((-0.1, 0.1, 0.0)), u); lens = 50 + 10 * u
    o = ease((t - 20.55) / 0.35)                                     # zoom-out rápido no "Em horas"
    pos = pos.lerp(V((0.3, -16, 2.5)), o); lens = lens - 20 * o
    look(pos, tgt, lens)
    for k, ob in enumerate(BLD):                                     # o fio de sangue aparece, papila por papila, até o "gengiva"
        g = ease((t - (18.9 + 0.22 * k)) / 0.5); ob.scale = (1, 1, 1); ob.hide_render = g <= 0.01
        ob.data.vertices.foreach_get
        sc_ = max(0.02, g); c = sum((v.co for v in ob.data.vertices), V()) / len(ob.data.vertices)
        ob.matrix_world = __import__('mathutils').Matrix.Translation(c) @ __import__('mathutils').Matrix.Diagonal((sc_, sc_, sc_, 1)) @ __import__('mathutils').Matrix.Translation(-c)
    # uma gota escorre devagar pela gengiva (líquido viscoso: arranca devagar, acelera um pouco, freia)
    d = ease((t - 19.6) / 1.2); s = 0.02 + 0.35 * d * d
    DROPG.hide_render = t < 19.3; gp = gum_pt(0.13 + 0.12, s); sz_ = min(1.0, max(0.01, (t - 19.3) / 0.5))
    DROPG.location = gp + V((0, -0.035, 0)); DROPG.scale = (sz_, sz_ * 0.6, sz_ * (1 + 0.5 * d))
exec(open(os.path.join(HERE, '_render.py')).read())
print('GENGIVA OK')
