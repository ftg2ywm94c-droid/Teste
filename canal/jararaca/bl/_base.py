import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; COL = sc.collection
def L3(c): return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def matget(n): return bpy.data.materials.get(n) or bpy.data.materials.new(n)
def mesh_obj(name, V, F, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); me.update()
    if smooth: me.shade_smooth()
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob); me.materials.append(matget(m)); return ob
def node_mat(name):
    m = matget(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    return m, nt, nt.nodes.new('ShaderNodeOutputMaterial')
def P(nt, **kw):
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    for k, v in kw.items(): b.inputs[k].default_value = v
    return b
def texco(nt, kind='Object'): return nt.nodes.new('ShaderNodeTexCoord').outputs[kind]
def noise(nt, scale, detail=8, rough=0.6, coord=None):
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
    if coord is not None: nt.links.new(coord, n.inputs['Vector'])
    return n
def ramp(nt, inp, stops):
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) > 1: e.remove(e[-1])
    e[0].position, e[0].color = stops[0][0], (*L3(stops[0][1]), 1)
    for p, c in stops[1:]: x = e.new(p); x.color = (*L3(c), 1)
    nt.links.new(inp, r.inputs[0]); return r
def bump(nt, h, strength, dist, normal=None):
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist; nt.links.new(h, b.inputs['Height'])
    if normal is not None: nt.links.new(normal, b.inputs['Normal'])
    return b
def math_(nt, op, a, b=None, c=None):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]
def mixc(nt, fac, a, b, blend='MIX'):
    n = nt.nodes.new('ShaderNodeMixRGB'); n.blend_type = blend
    for i, x in ((0, fac), (1, a), (2, b)):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        elif isinstance(x, tuple): n.inputs[i].default_value = (*L3(x), 1)
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]
def dist_from(nt, center, scale=(1, 1, 1), name=None):
    sub = nt.nodes.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'
    if name: sub.name = name
    nt.links.new(texco(nt), sub.inputs[0]); sub.inputs[1].default_value = center
    mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY'; nt.links.new(sub.outputs[0], mul.inputs[0]); mul.inputs[1].default_value = scale
    ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(mul.outputs[0], ln.inputs[0]); return ln.outputs['Value']
def value(nt, name, v=0.0):
    n = nt.nodes.new('ShaderNodeValue'); n.name = name; n.outputs[0].default_value = v; return n.outputs[0]
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tex')
def boximg(nt, f, scale, non_color=False, blend=0.25):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEX, f), check_existing=True)
    if non_color: t.image.colorspace_settings.name = 'Non-Color'
    t.projection = 'BOX'; t.projection_blend = blend
    mp_ = nt.nodes.new('ShaderNodeMapping'); mp_.inputs['Scale'].default_value = (scale,) * 3; nt.links.new(texco(nt), mp_.inputs['Vector']); nt.links.new(mp_.outputs[0], t.inputs['Vector'])
    return t
def sstep(a, b, x):
    if b == a: return 1.0 if x >= b else 0.0
    u = min(1.0, max(0.0, (x - a) / (b - a))); return u * u * (3 - 2 * u)
def lerp(a, b, k): return a + (b - a) * k
R = random.Random(11)

m, nt, out = node_mat('skin'); co = texco(nt)
cv = noise(nt, 2.0, 4, 0.5, co); cv2 = noise(nt, 14.0, 5, 0.55, co)
base = mixc(nt, 0.25, (0.78, 0.56, 0.47), cv.outputs['Color'], 'MULTIPLY')
base = mixc(nt, 0.07, base, cv2.outputs['Color'], 'OVERLAY')
# digital: anéis distorcidos em volta do centro da polpa
mp = nt.nodes.new('ShaderNodeMapping'); mp.name = 'FPC'; mp.inputs['Location'].default_value = (1.05, 0.0, 0.62); mp.inputs['Scale'].default_value = (0.8, 1.15, 1.0); nt.links.new(co, mp.inputs['Vector'])
wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'RINGS'; wv.rings_direction = 'SPHERICAL'; wv.inputs['Scale'].default_value = 17.0; wv.inputs['Distortion'].default_value = 3.5
wv.inputs['Detail'].default_value = 4; wv.inputs['Detail Scale'].default_value = 2.5; nt.links.new(mp.outputs[0], wv.inputs['Vector'])
rid0 = ramp(nt, wv.outputs['Fac'], [(0.25, (0, 0, 0)), (0.6, (1, 1, 1))])
sepf = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sepf.inputs[0])
padm = nt.nodes.new('ShaderNodeMapRange'); padm.name = 'PADM'; padm.inputs['From Min'].default_value = -0.12; padm.inputs['From Max'].default_value = -0.4; nt.links.new(sepf.outputs['Z'], padm.inputs['Value'])
ridm = math_(nt, 'MULTIPLY', rid0.outputs['Color'], padm.outputs['Result'])
rid = rid0; rid.outputs[0].__class__

por = nt.nodes.new('ShaderNodeTexVoronoi'); por.inputs['Scale'].default_value = 26; por.inputs['Randomness'].default_value = 1.0; nt.links.new(co, por.inputs['Vector'])
pm = ramp(nt, por.outputs['Distance'], [(0.0, (0, 0, 0)), (0.12, (1, 1, 1))])
hgt = math_(nt, 'MULTIPLY_ADD', ridm, 0.8, math_(nt, 'MULTIPLY', pm.outputs['Color'], 0.35))
fine = noise(nt, 180, 6, 0.6, co)
h2 = math_(nt, 'MULTIPLY_ADD', fine.outputs['Fac'], 0.25); n_ = nt.links.new(hgt, h2.node.inputs[2])
col = mixc(nt, 0.3, base, (0.6, 0.34, 0.27), 'MIX'); col = mixc(nt, ridm, col, base)
red = value(nt, 'RED', 0.0); d = dist_from(nt, tuple(ENTRY), (1, 1, 1), 'ENT')
rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value = 0.05; rr.inputs['From Max'].default_value = 0.35; rr.inputs['To Min'].default_value = 1; rr.inputs['To Max'].default_value = 0; nt.links.new(d, rr.inputs['Value'])
rf = math_(nt, 'MULTIPLY', rr.outputs['Result'], red)
col = mixc(nt, rf, col, (0.78, 0.3, 0.26))
rg = nt.nodes.new('ShaderNodeMapRange'); rg.inputs['To Min'].default_value = 0.4; rg.inputs['To Max'].default_value = 0.46; nt.links.new(ridm, rg.inputs['Value'])
b = P(nt, **{'Subsurface Weight': 1.0, 'Subsurface Radius': (1.0, 0.32, 0.16), 'Subsurface Scale': 0.045, 'Specular IOR Level': 0.45, 'Coat Weight': 0.18, 'Coat Roughness': 0.38})
# pele real (foto) fora da polpa: cor sutil, sulcos em losango e poros do mapa normal
skc = boximg(nt, 'skin_c.webp', 3.6); skn = boximg(nt, 'skin_n.webp', 3.6, True); skr = boximg(nt, 'skin_r.webp', 3.6, True)
col = mixc(nt, 0.3, col, skc.outputs['Color'], 'OVERLAY')
zt = nt.nodes.new('ShaderNodeMapRange'); zt.inputs['From Min'].default_value = -0.6; zt.inputs['From Max'].default_value = 0.6; nt.links.new(sepf.outputs['Z'], zt.inputs['Value'])
col = mixc(nt, math_(nt, 'MULTIPLY', zt.outputs['Result'], 0.45), col, (0.8, 0.62, 0.5), 'MIX')
nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.35; nt.links.new(skn.outputs['Color'], nm.inputs['Color'])
inv = math_(nt, 'SUBTRACT', 1.0, ridm)
nmix = nt.nodes.new('ShaderNodeMix'); nmix.data_type = 'VECTOR'; nt.links.new(inv, nmix.inputs[0])
geo = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(geo.outputs['Normal'], nmix.inputs[4]); nt.links.new(nm.outputs['Normal'], nmix.inputs[5])
rgh = math_(nt, 'MULTIPLY_ADD', skr.outputs['Color'], 0.25, rg.outputs['Result'])
nt.links.new(col, b.inputs['Base Color']); nt.links.new(rgh, b.inputs['Roughness'])
bp = bump(nt, h2, 0.45, 0.003, nmix.outputs[1]); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
# tecidos do corte (coordenadas de objeto; z = profundidade, superfície em z=0)
def tissue(name, stops, z0, z1, fiber=False, cells=False, sss=0.5, sscale=0.01, redc=None):
    m, nt, out = node_mat(name); mz = nt.nodes.new('ShaderNodeMapping'); mz.name = 'MAPZ'; nt.links.new(texco(nt), mz.inputs['Vector']); co = mz.outputs[0]
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sep.inputs[0])
    n = noise(nt, 90, 8, 0.6, co); add = math_(nt, 'MULTIPLY_ADD', n.outputs['Fac'], 0.012, sep.outputs['Z'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = z1; mr.inputs['From Max'].default_value = z0; nt.links.new(add, mr.inputs['Value'])
    col = ramp(nt, mr.outputs['Result'], stops).outputs['Color']; h = n.outputs['Fac']
    if fiber:
        wvf = nt.nodes.new('ShaderNodeTexWave'); wvf.bands_direction = 'Z'; wvf.inputs['Scale'].default_value = 34; wvf.inputs['Distortion'].default_value = 11; wvf.inputs['Detail'].default_value = 6; wvf.inputs['Detail Scale'].default_value = 2
        mpp = nt.nodes.new('ShaderNodeMapping'); mpp.inputs['Scale'].default_value = (0.35, 1, 1); nt.links.new(co, mpp.inputs['Vector']); nt.links.new(mpp.outputs[0], wvf.inputs['Vector'])
        fr_ = ramp(nt, wvf.outputs['Fac'], [(0.0, (0.74, 0.62, 0.66)), (0.45, (1, 0.98, 0.98)), (1.0, (0.8, 0.7, 0.74))])
        col = mixc(nt, 0.6, col, fr_.outputs['Color'], 'MULTIPLY')
        vn_ = nt.nodes.new('ShaderNodeTexVoronoi'); vn_.inputs['Scale'].default_value = 140; nt.links.new(co, vn_.inputs['Vector'])
        nuc = ramp(nt, vn_.outputs['Distance'], [(0.0, (0.55, 0.32, 0.5)), (0.07, (1, 1, 1))]); col = mixc(nt, 0.7, col, nuc.outputs['Color'], 'MULTIPLY'); h = wvf.outputs['Fac']
    if cells:
        vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 260; nt.links.new(co, vo.inputs['Vector'])
        e = ramp(nt, vo.outputs['Distance'], [(0.0, (0.7, 0.52, 0.48)), (0.07, (1, 1, 1))]); col = mixc(nt, 0.55, col, e.outputs['Color'], 'MULTIPLY'); h = vo.outputs['Distance']
    if redc is not None:      # inflamação em volta da farpa (valor INF)
        inf = value(nt, 'INF', 0.0); dd = dist_from(nt, redc, (1.0, 1.0, 1.8))
        rm = nt.nodes.new('ShaderNodeMapRange'); rm.inputs['From Min'].default_value = 0.25; rm.inputs['From Max'].default_value = 0.75; rm.inputs['To Min'].default_value = 1; rm.inputs['To Max'].default_value = 0; nt.links.new(dd, rm.inputs['Value'])
        col = mixc(nt, math_(nt, 'MULTIPLY', rm.outputs['Result'], inf), col, (0.85, 0.3, 0.3), 'MULTIPLY')
    b = P(nt, **{'Roughness': 0.5, 'Specular IOR Level': 0.3, 'Subsurface Weight': sss, 'Subsurface Radius': (1.0, 0.4, 0.25), 'Subsurface Scale': sscale, 'Coat Weight': 0.12, 'Coat Roughness': 0.3})
    nt.links.new(col, b.inputs['Base Color'])
    bp = bump(nt, h, 0.3, 0.004); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0]); return m
def simple(name, col, rough, sss=0.0, sssr=(1, 0.4, 0.2), coat=0.3, scale=0.01, nscale=120):
    m, nt, out = node_mat(name)
    b = P(nt, **{'Base Color': (*L3(col), 1), 'Roughness': rough, 'Subsurface Weight': sss, 'Subsurface Radius': sssr, 'Subsurface Scale': scale, 'Coat Weight': coat, 'Coat Roughness': 0.1})
    bp = bump(nt, noise(nt, nscale, 6, 0.6, texco(nt)).outputs['Fac'], 0.2, 0.002); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0]); return m
# pus: amarelo-creme, cremoso, úmido, com volume (SSS) e superfície de células amontoadas
m, nt, out = node_mat('pus'); co = texco(nt)
vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 55; vo.feature = 'SMOOTH_F1'; nt.links.new(co, vo.inputs['Vector'])
nzp = noise(nt, 9, 6, 0.6, co)
cp = ramp(nt, nzp.outputs['Fac'], [(0.25, (0.86, 0.78, 0.42)), (0.5, (0.95, 0.88, 0.58)), (0.75, (0.99, 0.95, 0.76))])
gr_ = nt.nodes.new('ShaderNodeTexVoronoi'); gr_.inputs['Scale'].default_value = 160; nt.links.new(co, gr_.inputs['Vector'])
grc = ramp(nt, gr_.outputs['Distance'], [(0.0, (0.82, 0.74, 0.5)), (0.25, (1, 1, 1))])
cp = type('o', (), {'outputs': {'Color': mixc(nt, 0.35, cp.outputs['Color'], grc.outputs['Color'], 'MULTIPLY')}})()
b = P(nt, **{'Roughness': 0.18, 'Subsurface Weight': 0.9, 'Subsurface Radius': (1.0, 0.85, 0.5), 'Subsurface Scale': 0.05, 'Coat Weight': 0.7, 'Coat Roughness': 0.06, 'Specular IOR Level': 0.5})
nt.links.new(cp.outputs['Color'], b.inputs['Base Color'])
bp = bump(nt, math_(nt, 'MULTIPLY_ADD', gr_.outputs['Distance'], 0.4, vo.outputs['Distance']), 0.35, 0.01); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
# célula de defesa: branca translúcida, membrana com relevo
m, nt, out = node_mat('cell'); co = texco(nt)
b = P(nt, **{'Base Color': (*L3((0.95, 0.93, 0.92)), 1), 'Roughness': 0.42, 'Subsurface Weight': 0.5, 'Subsurface Radius': (0.95, 0.9, 1.0), 'Subsurface Scale': 0.006, 'Coat Weight': 0.15, 'Coat Roughness': 0.3, 'Transmission Weight': 0.3})
bp = bump(nt, noise(nt, 120, 4, 0.5, co).outputs['Fac'], 0.15, 0.002); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
simple('nucleus', (0.62, 0.42, 0.72), 0.35, 0.6, (0.8, 0.5, 1.0), 0.2, 0.01, 300)
simple('fatcell', (0.98, 0.84, 0.42), 0.15, 0.5, (1.0, 0.8, 0.35), 0.6, 0.006)
m, nt, out = node_mat('septa'); co = texco(nt)
vf = nt.nodes.new('ShaderNodeTexVoronoi'); vf.feature = 'DISTANCE_TO_EDGE'; vf.inputs['Scale'].default_value = 7; vf.inputs['Randomness'].default_value = 0.9; nt.links.new(co, vf.inputs['Vector'])
vf1 = nt.nodes.new('ShaderNodeTexVoronoi'); vf1.inputs['Scale'].default_value = 7; vf1.inputs['Randomness'].default_value = 0.9; nt.links.new(co, vf1.inputs['Vector'])
fc = ramp(nt, vf.outputs['Distance'], [(0.0, (0.82, 0.46, 0.42)), (0.035, (0.9, 0.62, 0.45)), (0.08, (0.98, 0.86, 0.5)), (0.5, (1.0, 0.92, 0.6))])
cvf = noise(nt, 6, 4, 0.5, co); fcc = mixc(nt, 0.12, fc.outputs['Color'], cvf.outputs['Color'], 'OVERLAY')
b = P(nt, **{'Roughness': 0.22, 'Subsurface Weight': 0.6, 'Subsurface Radius': (1.0, 0.8, 0.4), 'Subsurface Scale': 0.01, 'Coat Weight': 0.5, 'Coat Roughness': 0.12})
nt.links.new(fcc, b.inputs['Base Color'])
dome = ramp(nt, vf.outputs['Distance'], [(0.0, (0, 0, 0)), (0.3, (1, 1, 1))])
bp = bump(nt, dome.outputs['Color'], 0.5, 0.02); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
simple('vessel', (0.66, 0.08, 0.08), 0.25, 0.7, (1, 0.2, 0.15), 0.5)
simple('blood', (0.42, 0.02, 0.03), 0.15, 0.4, (1, 0.1, 0.1), 0.7)
simple('rbc', (0.7, 0.06, 0.06), 0.3, 0.6, (1, 0.2, 0.15), 0.4, 0.01, 200)

def sphere_cloud(name, pts, mat, seg=(12, 7), flat=(1, 0.95, 0.85), ymin=-0.006):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=1); SV = [v.co.copy() for v in bm.verts]; SF = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
    V = []; F = []
    for p, r in pts:
        o = len(V)
        for c in SV:
            q = p + Vector((c.x * r * flat[0], c.y * r * flat[1], c.z * r * flat[2]))
            if ymin is not None: q.y = max(q.y, BX.y + ymin)
            V.append(q)
        F += [[o + k for k in f] for f in SF]
    return mesh_obj(name, V, F, mat)
pts = []
pass  # gordura agora é textura de células empacotadas no próprio bloco
def tube(name, path, r, mat, n=14, ymin=-0.006):
    P_ = [Vector(p) for p in path]; V = []; F = []
    for i, p in enumerate(P_):
        t = (P_[min(i + 1, len(P_) - 1)] - P_[max(i - 1, 0)]).normalized(); up = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((0, 0, 1))
        a = t.cross(up).normalized(); b2 = a.cross(t).normalized(); rad = r[i] if isinstance(r, list) else r
        for k in range(n):
            th = 2 * math.pi * k / n; q = p + a * rad * math.cos(th) + b2 * rad * math.sin(th)
            if ymin is not None: q.y = max(q.y, BX.y + ymin)
            V.append(q)
    for i in range(len(P_) - 1):
        for k in range(n): a0 = i * n + k; a1 = i * n + (k + 1) % n; F.append((a0, a1, a1 + n, a0 + n))
    return mesh_obj(name, V, F, mat)
CELLS = []
def make_cell(name, r):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
    rs = random.Random(hash(name) % 1000)
    ph = [rs.uniform(0, 6.28) for _ in range(6)]; sq = Vector((rs.uniform(0.85, 1.2), rs.uniform(0.8, 1.0), rs.uniform(0.75, 1.1)))
    for v in bm.verts:
        u = v.co / r
        k = 1.0 + 0.12 * math.sin(u.x * 2.3 + ph[0]) * math.sin(u.z * 2.1 + ph[1]) + 0.07 * math.sin(u.y * 5 + u.x * 4 + ph[2]) + 0.04 * math.sin(u.z * 9 + ph[3]) * math.sin(u.x * 8 + ph[4])
        v.co = Vector((v.co.x * k * sq.x, v.co.y * k * sq.y, v.co.z * k * sq.z))
    V = [v.co.copy() for v in bm.verts]; F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
    ob = mesh_obj(name, V, F, 'cell'); ob.modifiers.new('sub', 'SUBSURF').levels = 1
    for j in range(3):                 # núcleo lobulado (3 lóbulos ligados)
        a = j * 2.1 + rs.random()
        n = bpy.data.objects.new(name + 'n%d' % j, None)
        nb = bmesh.new(); bmesh.ops.create_uvsphere(nb, u_segments=12, v_segments=8, radius=r * 0.3)
        c = Vector((math.cos(a) * r * 0.3, -r * 0.5, math.sin(a) * r * 0.3))
        Vn = [v.co + c for v in nb.verts]; Fn = [[v.index for v in f.verts] for f in nb.faces]; nb.free()
        no = mesh_obj(name + 'n%d' % j, Vn, Fn, 'nucleus'); no.parent = ob
    return ob
# pinça (cena 7): duas hastes de aço afinando até a ponta, unidas atrás; sem logo, sem texto
m, nt, out = node_mat('steel'); co = texco(nt)
bs = P(nt, **{'Base Color': (*L3((0.78, 0.78, 0.8)), 1), 'Metallic': 1.0, 'Roughness': 0.28, 'Anisotropic': 0.6})
nzs = noise(nt, 1.0, 6, 0.6); mps = nt.nodes.new('ShaderNodeMapping'); mps.inputs['Scale'].default_value = (2, 400, 400); nt.links.new(co, mps.inputs['Vector']); nt.links.new(mps.outputs[0], nzs.inputs['Vector'])
bps = bump(nt, nzs.outputs['Fac'], 0.08, 0.002); nt.links.new(bps.outputs['Normal'], bs.inputs['Normal']); nt.links.new(bs.outputs[0], out.inputs[0])
def tweezer_arm(name, side):
    V = []; F = []; n = 40
    for i in range(n + 1):
        u = i / n; x = -u * 8.5; w = 0.08 + 0.3 * min(1, u / 0.25); th = 0.06
        y = side * (0.03 + 0.55 * min(1, u / 0.55) ** 1.3 if u < 0.9 else side * 0.58)
        y = side * (0.03 + 0.6 * (u ** 1.4)) if u < 0.92 else side * (0.03 + 0.6 * 0.92 ** 1.4)
        for (dy, dz) in ((-w / 2 * 0.25, 0), (w / 2 * 0.25, 0), (w / 2 * 0.25, th), (-w / 2 * 0.25, th)):
            V.append((x, y + dy, dz + w * 0.0))
    for i in range(n):
        for k in range(4): a0 = i * 4 + k; a1 = i * 4 + (k + 1) % 4; F.append((a0, a1, a1 + 4, a0 + 4))
    F.append((0, 1, 2, 3)); F.append((n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4))
    return mesh_obj(name, V, F, 'steel', smooth=False)
