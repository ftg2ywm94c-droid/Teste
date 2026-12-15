# Jararaca, mundo de dentro: bloco da perna em corte transversal (pele, gordura, fáscia, músculo) com vasinhos,
# as presas entrando de cima, a nuvem de veneno (âmbar) e os vasinhos que rompem.
# Unidades em cm. Plano do corte em y = 0 (câmera em -y olhando +y). Superfície da pele em z = 0; profundidade = -z.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
from mathutils import Vector
BX = Vector((0.0, 0.0, 0.0))
ENTRY = Vector((0.0, 0.0, 0.0))
exec(open(os.path.join(HERE, '_base.py')).read())
V = Vector
XB, YB = 4.0, 3.0
Z_EP, Z_DE, Z_FAT, Z_FAS, Z_MU = 0.05, 0.22, 0.75, 0.8, 4.2
VC = V((0.0, 0.0, -1.45))            # centro do veneno (no músculo)

def surf(x, y): return 0.006 * math.sin(x * 9 + 1.3 * math.sin(y * 4)) * math.sin(y * 7 + x * 2) + 0.004 * math.sin(x * 23 + y * 17)
def junc(x, y): return -(Z_EP + 0.012 * (0.5 + 0.5 * math.cos(x * 2 * math.pi / 0.09) * math.cos(y * 2 * math.pi / 0.09)) ** 1.5)
def fatb(x, y): return -(Z_FAT + 0.03 * math.sin(x * 2.3) + 0.015 * math.sin(x * 7 + 1))
ys = [0.0, 0.004, 0.012, 0.03, 0.07, 0.15, 0.3, 0.6, 1.2, 2.0, YB]
def grid_faces(ns, ny):
    F = []; off = ns * ny
    for j in range(ny - 1):
        for i in range(ns - 1):
            a = j * ns + i; F.append((a, a + 1, a + 1 + ns, a + ns)); F.append((off + a, off + a + ns, off + a + 1 + ns, off + a + 1))
    for i in range(ns - 1):
        F.append((off + i, off + i + 1, i + 1, i)); a = (ny - 1) * ns + i; F.append((a, a + 1, off + a + 1, off + a))
    for j in range(ny - 1):
        a = j * ns; F.append((a, a + ns, off + a + ns, off + a)); a = j * ns + ns - 1; F.append((off + a, off + a + ns, a + ns, a))
    return F
def slab(name, ftop, fbot, mat, ns=241):
    Vs = []
    for f in (ftop, fbot):
        for y in ys:
            for x in np.linspace(-XB, XB, ns): Vs.append((x, y, f(x, y)))
    return mesh_obj(name, Vs, grid_faces(ns, len(ys)), mat)

# ---------- materiais ----------
tissue('epid', [(0.0, (0.72, 0.48, 0.38)), (1.0, (0.9, 0.7, 0.56))], 0.0, -Z_EP - 0.02, cells=True, sss=0.3, sscale=0.006)
tissue('derm', [(0.0, (0.86, 0.52, 0.48)), (1.0, (0.94, 0.68, 0.6))], -Z_EP, -Z_DE, fiber=True, sss=0.45, sscale=0.01)
# gordura: lóbulos amarelos com septos (a 'septa' do _base, em escala de cm)
bpy.data.materials['septa'].node_tree.nodes['Voronoi Texture'].inputs['Scale'].default_value = 5.0 if 'Voronoi Texture' in bpy.data.materials['septa'].node_tree.nodes else 5.0
for n in bpy.data.materials['septa'].node_tree.nodes:
    if n.type == 'TEX_VORONOI': n.inputs['Scale'].default_value = 6.0
simple('fascia', (0.93, 0.88, 0.84), 0.3, 0.6, (1, 0.9, 0.85), 0.5, 0.01, 60)
# músculo: feixes vermelhos ao longo de x, com perimísio claro; dissolve em volta do veneno (valor DIS)
m, nt, out = node_mat('muscle'); co = texco(nt)
mpm = nt.nodes.new('ShaderNodeMapping'); mpm.inputs['Scale'].default_value = (0.05, 1.0, 1.0); nt.links.new(co, mpm.inputs['Vector'])
vf = nt.nodes.new('ShaderNodeTexVoronoi'); vf.feature = 'DISTANCE_TO_EDGE'; vf.inputs['Scale'].default_value = 9.0; vf.inputs['Randomness'].default_value = 0.8; nt.links.new(mpm.outputs[0], vf.inputs['Vector'])
vfc = nt.nodes.new('ShaderNodeTexVoronoi'); vfc.inputs['Scale'].default_value = 9.0; vfc.inputs['Randomness'].default_value = 0.8; nt.links.new(mpm.outputs[0], vfc.inputs['Vector'])
mpf = nt.nodes.new('ShaderNodeMapping'); mpf.inputs['Scale'].default_value = (0.05, 1.0, 1.0); nt.links.new(co, mpf.inputs['Vector'])
fib = nt.nodes.new('ShaderNodeTexWave'); fib.bands_direction = 'Z'; fib.inputs['Scale'].default_value = 90; fib.inputs['Distortion'].default_value = 2.0; fib.inputs['Detail'].default_value = 3; nt.links.new(co, fib.inputs['Vector'])
mcol = ramp(nt, vfc.outputs['Color'], [(0.0, (0.4, 0.04, 0.06)), (0.35, (0.55, 0.08, 0.09)), (0.7, (0.64, 0.13, 0.12)), (1.0, (0.5, 0.06, 0.08))]).outputs['Color']
mcol = mixc(nt, 0.35, mcol, ramp(nt, fib.outputs['Fac'], [(0.0, (0.78, 0.74, 0.74)), (1.0, (1, 1, 1))]).outputs['Color'], 'MULTIPLY')
mcol = mixc(nt, 0.5, mcol, ramp(nt, noise(nt, 1.2, 4, 0.5, co).outputs['Fac'], [(0.3, (0.8, 0.78, 0.8)), (0.7, (1, 1, 1))]).outputs['Color'], 'MULTIPLY')
per = ramp(nt, vf.outputs['Distance'], [(0.0, (1, 1, 1)), (0.035, (0, 0, 0))]).outputs['Color']
mcol = mixc(nt, math_(nt, 'MULTIPLY', per, 0.3), mcol, (0.78, 0.52, 0.5))
DIS = value(nt, 'DIS', 0.0)
dd = dist_from(nt, tuple(VC), (1.0, 1.0, 1.3))
nzd = noise(nt, 2.5, 5, 0.6, co)
dmr = nt.nodes.new('ShaderNodeMapRange'); nt.links.new(math_(nt, 'MULTIPLY_ADD', nzd.outputs['Fac'], 0.5, dd), dmr.inputs['Value'])
dmr.inputs['From Min'].default_value = 0.55; dmr.inputs['To Min'].default_value = 1.0; dmr.inputs['To Max'].default_value = 0.0
nt.links.new(math_(nt, 'MULTIPLY_ADD', DIS, 1.5, 0.56), dmr.inputs['From Max'])
dsv = math_(nt, 'MULTIPLY', dmr.outputs['Result'], math_(nt, 'MINIMUM', math_(nt, 'MULTIPLY', DIS, 4.0), 1.0))
mush = ramp(nt, noise(nt, 3.5, 6, 0.6, co).outputs['Fac'], [(0.3, (0.16, 0.02, 0.04)), (0.48, (0.28, 0.04, 0.06)), (0.6, (0.42, 0.14, 0.08)), (0.72, (0.66, 0.44, 0.16))]).outputs['Color']
mcol = mixc(nt, dsv, mcol, mush)
bm_ = P(nt, **{'Roughness': 0.5, 'Subsurface Weight': 0.35, 'Subsurface Radius': (1.0, 0.25, 0.15), 'Subsurface Scale': 0.03, 'Coat Weight': 0.35, 'Coat Roughness': 0.12, 'Specular IOR Level': 0.4})
nt.links.new(mcol, bm_.inputs['Base Color'])
hm = math_(nt, 'MULTIPLY', math_(nt, 'ADD', math_(nt, 'MULTIPLY', per, -0.6), math_(nt, 'MULTIPLY', fib.outputs['Fac'], 0.25)), math_(nt, 'SUBTRACT', 1.0, dsv))
hm = math_(nt, 'ADD', hm, math_(nt, 'MULTIPLY', dsv, math_(nt, 'MULTIPLY', noise(nt, 9, 6, 0.7, co).outputs['Fac'], -1.2)))
nt.links.new(bump(nt, hm, 0.6, 0.03).outputs['Normal'], bm_.inputs['Normal']); nt.links.new(bm_.outputs[0], out.inputs[0])
# veneno: volume âmbar translúcido (código visual do canal)
m, nt, out = node_mat('venom'); vp = nt.nodes.new('ShaderNodeVolumePrincipled')
vp.inputs['Color'].default_value = (*L3((1.0, 0.68, 0.12)), 1); vp.inputs['Absorption Color'].default_value = (*L3((1.0, 0.6, 0.08)), 1); vp.inputs['Emission Color'].default_value = (*L3((1.0, 0.62, 0.1)), 1)
vden = noise(nt, 3.2, 8, 0.7, texco(nt)); dsp = dist_from(nt, (0, 0, 0), (1, 1, 1))
vm_ = nt.nodes.new('ShaderNodeMapRange'); vm_.inputs['From Min'].default_value = 0.45; vm_.inputs['From Max'].default_value = 1.0; vm_.inputs['To Min'].default_value = 1.0; vm_.inputs['To Max'].default_value = 0.0
nt.links.new(math_(nt, 'MULTIPLY_ADD', vden.outputs['Fac'], 0.8, dsp), vm_.inputs['Value'])
nt.links.new(math_(nt, 'MULTIPLY', vm_.outputs['Result'], 2.6), vp.inputs['Density']); nt.links.new(math_(nt, 'MULTIPLY', vm_.outputs['Result'], 0.25), vp.inputs['Emission Strength'])
nt.links.new(vp.outputs[0], out.inputs['Volume'])
# sangue vazando: volume vermelho
m, nt, out = node_mat('bleed'); vb = nt.nodes.new('ShaderNodeVolumePrincipled')
vb.inputs['Color'].default_value = (*L3((0.75, 0.06, 0.05)), 1); vb.inputs['Absorption Color'].default_value = (*L3((0.6, 0.05, 0.04)), 1)
bden = noise(nt, 3.0, 6, 0.6, texco(nt)); dsb = dist_from(nt, (0, 0, 0), (1, 1, 1))
bm2 = nt.nodes.new('ShaderNodeMapRange'); bm2.inputs['From Min'].default_value = 0.5; bm2.inputs['From Max'].default_value = 1.0; bm2.inputs['To Min'].default_value = 1.0; bm2.inputs['To Max'].default_value = 0.0
nt.links.new(math_(nt, 'MULTIPLY_ADD', bden.outputs['Fac'], 0.6, dsb), bm2.inputs['Value'])
nt.links.new(math_(nt, 'MULTIPLY', bm2.outputs['Result'], 14.0), vb.inputs['Density']); nt.links.new(vb.outputs[0], out.inputs['Volume'])
simple('fang', (0.95, 0.92, 0.84), 0.2, 0.4, (1, 0.95, 0.85), 0.8, 0.02)
simple('venomliq', (0.95, 0.68, 0.2), 0.05, 0.9, (1, 0.7, 0.2), 1.0, 0.05)

# ---------- camadas ----------
EPI = slab('epid', lambda x, y: surf(x, y), junc, 'epid')
EPI.data.materials.append(bpy.data.materials['skin'])
for f in EPI.data.polygons:
    if f.normal.z > 0.5 and f.center.z > -0.02: f.material_index = 1
DER = slab('derm', lambda x, y: junc(x, y) - 0.0005, lambda x, y: -Z_DE, 'derm')
FAT = slab('fat', lambda x, y: -Z_DE - 0.0005, fatb, 'septa', 161)
FAS = slab('fascia', lambda x, y: fatb(x, y) - 0.0005, lambda x, y: fatb(x, y) - (Z_FAS - Z_FAT), 'fascia', 161)
MUS = slab('muscle', lambda x, y: fatb(x, y) - (Z_FAS - Z_FAT) - 0.0005, lambda x, y: -Z_MU, 'muscle', 161)

# ---------- vasinhos no plano do corte (tubos ao longo de x, meio enterrados) ----------
VESSELS = []
for k, (z0, x0, x1, r) in enumerate(((-0.55, -XB, XB, 0.05), (-1.05, -XB, XB, 0.065), (-1.75, -XB, XB, 0.08), (-2.5, -XB, XB, 0.07), (-0.95, -XB, XB, 0.04))):
    pts = [(x, 0.01, z0 + 0.08 * math.sin(x * 1.3 + k) + 0.04 * math.sin(x * 3.1 + 2 * k)) for x in np.linspace(x0, x1, 120)]
    VESSELS.append(tube('ves%d' % k, pts, r, 'vessel', 14, ymin=-0.02))
for k in range(14):                       # capilares finos subindo na derme
    x = -3.6 + k * 0.55
    pts = [(x + 0.03 * math.sin(u * 7), 0.004, -0.5 + 0.38 * u) for u in np.linspace(0, 1, 20)]
    tube('cap%d' % k, pts, 0.012, 'vessel', 8, ymin=None)
BURSTS = [V((-0.5, 0.0, -1.05 + 0.08 * math.sin(-0.5 * 1.3 + 1) + 0.04 * math.sin(-0.5 * 3.1 + 2))), V((0.45, 0.0, -1.75 + 0.08 * math.sin(0.45 * 1.3 + 2) + 0.04 * math.sin(0.45 * 3.1 + 4))), V((-0.1, 0.0, -0.95 + 0.08 * math.sin(-0.1 * 1.3 + 4) + 0.04 * math.sin(-0.1 * 3.1 + 8)))]
def _ico(name, mat, r=1.0, sub=3):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    Vv = [v.co.copy() for v in bm.verts]; Ff = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); return mesh_obj(name, Vv, Ff, mat)
BLEEDS = []
for k, p in enumerate(BURSTS):
    o = _ico('bleed%d' % k, 'bleed', 1.0, 2); o.location = p + V((0, -0.02, 0)); o.scale = (0.001,) * 3; BLEEDS.append(o)
CLOUD = _ico('venomcloud', 'venom', 1.0, 3); CLOUD.location = VC; CLOUD.scale = (0.001,) * 3
# hemácias soltas (aparecem quando o vaso rompe)
RBCS = []
for k in range(36):
    o = _ico('rbc%d' % k, 'rbc', 0.035, 2); o.scale = (1, 0.45, 1); o.hide_render = True; RBCS.append(o)

# ---------- presas (vindas de cima, da cabeça fora de foco) ----------
FANGS = []
for sd in (-1, 1):
    pts = [(-0.35 * u * u, 0, -1.6 * math.sin(u * 1.35) / math.sin(1.35)) for u in np.linspace(0, 1, 24)]
    f = tube('fangc%d' % sd, pts, [0.11 * (1 - u) ** 0.9 + 0.008 for u in np.linspace(0, 1, 24)], 'fang', 12, ymin=None)
    FANGS.append(f)
DROP = _ico('vdrop', 'venomliq', 0.06, 3); DROP.hide_render = True

# ---------- luz e câmera ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; wn = w.node_tree; bgn = wn.nodes['Background']
tcw = wn.nodes.new('ShaderNodeTexCoord'); sepw = wn.nodes.new('ShaderNodeSeparateXYZ'); wn.links.new(tcw.outputs['Generated'], sepw.inputs[0])
grw = wn.nodes.new('ShaderNodeValToRGB'); wn.links.new(sepw.outputs['Z'], grw.inputs[0])
ge = grw.color_ramp.elements; ge[0].position = 0.4; ge[0].color = (*L3((0.99, 0.93, 0.86)), 1); ge[1].position = 0.75; ge[1].color = (*L3((0.9, 0.95, 1.0)), 1)
wn.links.new(grw.outputs['Color'], bgn.inputs['Color']); bgn.inputs['Strength'].default_value = 1.0
def light(kind, name, loc, energy, size, color, target):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size
    ob = bpy.data.objects.new(name, ld); COL.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return ob
KEY = light('AREA', 'key', (-5, -7, 6), 5000, 6, (1.0, 0.93, 0.85), (0, 0, -1.2))
FIL = light('AREA', 'fill', (6, -9, -3), 2600, 8, (0.92, 0.95, 1.0), (0, 0, -1.5))
RIM = light('AREA', 'rim', (1, 5, 5), 3000, 5, (1.0, 0.95, 0.9), (0, 0, -0.5))
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(CAM); sc.camera = CAM
CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 24; CAM.data.clip_start = 0.01; CAM.data.clip_end = 500; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 5.6
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SPP', 16)); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 12; sc.cycles.volume_bounces = 1
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
RES = os.environ.get('RES', '540x960').split('x'); sc.render.resolution_x, sc.render.resolution_y = int(RES[0]), int(RES[1]); sc.render.resolution_percentage = 100
sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 4))
exec(open(os.path.join(HERE, 'realismo.py')).read())
print('CORTE OK')
