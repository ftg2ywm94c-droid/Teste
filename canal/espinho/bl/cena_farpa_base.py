# Farpa no dedo: ponta do dedo realista (digital, poros, SSS, unha), farpa de pinho com fibra,
# bloco da pele em corte (camada córnea, epiderme, derme, gordura), células de defesa e bolsinha de pus.
# Unidade: centímetro. Mundo A (dedo) perto da origem; mundo B (corte) em BX.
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
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'farpa', 'tex')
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

# ================= MATERIAIS =================
# pele do dedo: tom quente, digital (cristas em espiral), poros nas cristas, SSS; vermelhidão em volta da entrada (RED)
ENTRY = Vector((-0.95, 0.0, -0.56))   # ponto de entrada da farpa na polpa do dedo (espaço do objeto do dedo)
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
# unha
m, nt, out = node_mat('nail'); co = texco(nt)
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sep.inputs[0])
nmr = nt.nodes.new('ShaderNodeMapRange'); nmr.inputs['From Min'].default_value = -1.75; nmr.inputs['From Max'].default_value = 0.0; nt.links.new(sep.outputs['X'], nmr.inputs['Value'])
lun = ramp(nt, nmr.outputs['Result'], [(0.0, (0.92, 0.8, 0.76)), (0.12, (0.9, 0.62, 0.56)), (0.84, (0.9, 0.64, 0.58)), (0.88, (0.97, 0.94, 0.9))])
wvn = nt.nodes.new('ShaderNodeTexWave'); wvn.bands_direction = 'X'; wvn.inputs['Scale'].default_value = 40; wvn.inputs['Distortion'].default_value = 3; nt.links.new(co, wvn.inputs['Vector'])
b = P(nt, **{'Roughness': 0.22, 'Coat Weight': 0.5, 'Coat Roughness': 0.08, 'Subsurface Weight': 0.4, 'Subsurface Radius': (1.0, 0.4, 0.3), 'Subsurface Scale': 0.05})
nt.links.new(lun.outputs['Color'], b.inputs['Base Color']); bp = bump(nt, wvn.outputs['Fac'], 0.05, 0.002); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
# madeira de pinho: veios ao longo de X (espaço do objeto), anéis de crescimento, poros, fibras
def wood(name, scale_len=1.0, base_dark=(0.62, 0.43, 0.24), base_light=(0.9, 0.74, 0.5)):
    m, nt, out = node_mat(name); co = texco(nt); bands = 9.0 if scale_len >= 1.0 else 1.6
    mpw = nt.nodes.new('ShaderNodeMapping'); mpw.inputs['Scale'].default_value = (0.08 * scale_len, 1.0, 1.0); nt.links.new(co, mpw.inputs['Vector'])
    nz = noise(nt, 3.0, 6, 0.6, mpw.outputs[0])
    vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'; vm.inputs[1].default_value = (0.0, 0.08, 0.08); nt.links.new(nz.outputs['Color'], vm.inputs[0]); nt.links.new(mpw.outputs[0], vm.inputs[2])
    wvw = nt.nodes.new('ShaderNodeTexWave'); wvw.wave_type = 'BANDS'; wvw.bands_direction = 'Y'; wvw.inputs['Scale'].default_value = bands; wvw.inputs['Distortion'].default_value = 4.0; wvw.inputs['Detail'].default_value = 4
    wvw.wave_profile = 'SAW'; nt.links.new(vm.outputs[0], wvw.inputs['Vector'])
    fib = noise(nt, 1.0, 10, 0.7); mpf = nt.nodes.new('ShaderNodeMapping'); mpf.inputs['Scale'].default_value = (6.0 * scale_len, 260.0, 260.0); nt.links.new(co, mpf.inputs['Vector']); nt.links.new(mpf.outputs[0], fib.inputs['Vector'])
    c1 = ramp(nt, wvw.outputs['Fac'], [(0.0, base_light), (0.75, base_light), (0.93, base_dark), (1.0, base_dark)])
    c2 = mixc(nt, 0.35, c1.outputs['Color'], fib.outputs['Color'], 'OVERLAY')
    c3 = mixc(nt, 0.15, c2, noise(nt, 40, 4, 0.5, co).outputs['Color'], 'MULTIPLY')
    rgw = nt.nodes.new('ShaderNodeMapRange'); rgw.inputs['To Min'].default_value = 0.45; rgw.inputs['To Max'].default_value = 0.7; nt.links.new(fib.outputs['Fac'], rgw.inputs['Value'])
    b = P(nt, **{'Subsurface Weight': 0.25, 'Subsurface Radius': (1.0, 0.6, 0.3), 'Subsurface Scale': 0.02, 'Specular IOR Level': 0.35, 'Coat Weight': 0.0})
    nt.links.new(c3, b.inputs['Base Color']); nt.links.new(rgw.outputs['Result'], b.inputs['Roughness'])
    hh = math_(nt, 'MULTIPLY_ADD', fib.outputs['Fac'], 1.0, wvw.outputs['Fac'])
    bp = bump(nt, hh, 0.4, 0.004); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0]); return m
wood('splinter', 1.0); wood('board', 0.12, (0.55, 0.36, 0.2), (0.88, 0.72, 0.5))
_bn = bpy.data.materials['board'].node_tree; _bb = [n for n in _bn.nodes if n.type == 'BSDF_PRINCIPLED'][0]
_wn = boximg(_bn, 'wood_n.webp', 0.12, True, 0.1); _wr = boximg(_bn, 'wood_r.webp', 0.12, True, 0.1)
_nm = _bn.nodes.new('ShaderNodeNormalMap'); _nm.inputs['Strength'].default_value = 0.8; _bn.links.new(_wn.outputs['Color'], _nm.inputs['Color'])
_old = _bb.inputs['Normal'].links[0].from_node; _bn.links.new(_nm.outputs['Normal'], _old.inputs['Normal'])
_bn.links.new(_wr.outputs['Color'], _bb.inputs['Roughness'])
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

# ================= MUNDO A: PONTA DO DEDO E TÁBUA =================
# eixo do dedo ao longo de +X, ponta em x = 0, polpa para -Z, unha para +Z
GLB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'abelha', 'assets', 'mao_s.glb')
_before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.abspath(GLB)); _new = [o for o in bpy.data.objects if o not in _before]
_rig = [o for o in _new if o.type == 'ARMATURE'][0]; FINGER = [o for o in _new if o.name == 'Human'][0]
_bn = _rig.data.bones; _RW = _rig.matrix_world.copy(); _MW = FINGER.matrix_world.copy(); _h02 = (_RW @ _bn['index_02_r'].head_local) * 100; _t03 = (_RW @ _bn['index_03_r'].tail_local) * 100
for o in _new:
    if o is not FINGER: bpy.data.objects.remove(o, do_unlink=True)
FINGER.modifiers.clear(); FINGER.parent = None
for c in FINGER.users_collection: c.objects.unlink(FINGER)
COL.objects.link(FINGER); FINGER.matrix_world = Matrix.Identity(4)
_keep = {g.index for g in FINGER.vertex_groups if g.name in ('index_01_r', 'index_02_r', 'index_03_r')}
bm = bmesh.new(); bm.from_mesh(FINGER.data); dl = bm.verts.layers.deform.active
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.verts.ensure_lookup_table()
_seen, _isl = set(), []
for v0 in bm.verts:
    if v0 in _seen: continue
    st, comp = [v0], []; _seen.add(v0)
    while st:
        x = st.pop(); comp.append(x)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in _seen: _seen.add(y); st.append(y)
    _isl.append(comp)
_isl.sort(key=len); bmesh.ops.delete(bm, geom=[v for comp in _isl[:-1] for v in comp], context='VERTS')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if sum(w for gi, w in v[dl].items() if gi in _keep) < 0.5], context='VERTS')
bm.transform(_MW)
for v in bm.verts: v.co *= 100.0
_g2 = FINGER.vertex_groups['index_02_r'].index; _g3 = FINGER.vertex_groups['index_03_r'].index
_c2 = [v.co.copy() for v in bm.verts if v[dl].get(_g2, 0) > 0.5]; _c3 = [v.co.copy() for v in bm.verts if v[dl].get(_g3, 0) > 0.5]
_h02 = sum(_c2, Vector()) / len(_c2); _t03 = sum(_c3, Vector()) / len(_c3)
# alinha: dedo para +X, unha para +Z, ponta em x = 0
_nmi = {i for i, mm in enumerate(FINGER.data.materials) if 'fingernail' in mm.name}
_D = (_t03 - _h02).normalized()
_nv = [v.co.copy() for f in bm.faces if f.material_index in _nmi for v in f.verts]
_nc = sum(_nv, Vector()) / max(1, len(_nv)); _ax = _h02 + _D * (_nc - _h02).dot(_D); _N = (_nc - _ax); _N = (_N - _D * _N.dot(_D)).normalized()
_S = _N.cross(_D); _Rm = Matrix((_D, -_S, _N))     # linhas: novo X, Y, Z
_tipx = max((v.co - _h02).dot(_D) for v in bm.verts)
for v in bm.verts: q = _Rm @ (v.co - _h02); v.co = Vector((q.x - _tipx, q.y, q.z))
_nv2 = [v.co.copy() for f in bm.faces if f.material_index in _nmi for v in f.verts]; _ncn = sum(_nv2, Vector()) / len(_nv2)
_al = math.atan2(_ncn.y, _ncn.z); _ca, _sa = math.cos(_al), math.sin(_al)
for v in bm.verts: y, z = v.co.y, v.co.z; v.co.y = y * _ca - z * _sa; v.co.z = y * _sa + z * _ca
_yc = (max(v.co.y for v in bm.verts) + min(v.co.y for v in bm.verts)) / 2
for v in bm.verts: v.co.y -= _yc
bm.normal_update()
_nvs = {v for f in bm.faces if f.material_index in _nmi for v in f.verts}
for v in _nvs: v.co += v.normal * 0.035
bm.to_mesh(FINGER.data); bm.free()
for v in FINGER.data.vertex_groups if False else []: pass
FINGER.vertex_groups.clear()
_mats = FINGER.data.materials
for i, mm in enumerate(list(_mats)): _mats[i] = matget('nail') if (mm and 'fingernail' in mm.name) else matget('skin')
for poly in FINGER.data.polygons: poly.use_smooth = True
# subdivide de verdade (para a covinha e a digital terem malha) e acha a entrada por raio, de baixo para cima
sub = FINGER.modifiers.new('sub', 'SUBSURF'); sub.levels = 2
_dg = bpy.context.evaluated_depsgraph_get(); _me2 = bpy.data.meshes.new_from_object(FINGER.evaluated_get(_dg))
_old = FINGER.data; FINGER.modifiers.clear(); FINGER.data = _me2; bpy.data.meshes.remove(_old)
for poly in FINGER.data.polygons: poly.use_smooth = True
from mathutils.bvhtree import BVHTree
_bvh = BVHTree.FromPolygons([v.co.copy() for v in FINGER.data.vertices], [list(p.vertices) for p in FINGER.data.polygons])
_hit = _bvh.ray_cast(Vector((-0.95, 0.0, -5.0)), Vector((0, 0, 1)))
ENTRY = _hit[0].copy() if _hit[0] else Vector((-0.95, 0, -0.85))
_zs = [v.co.z for v in FINGER.data.vertices]
print('FINGER', len(FINGER.data.vertices), 'ENTRY', tuple(round(c, 3) for c in ENTRY), 'z', round(min(_zs), 2), round(max(_zs), 2))
_skn = bpy.data.materials['skin'].node_tree.nodes
_skn['FPC'].inputs['Location'].default_value = (-ENTRY.x + 0.1, 0.0, -ENTRY.z - 0.02); _skn['ENT'].inputs[1].default_value = tuple(ENTRY)
_skn['PADM'].inputs['From Min'].default_value = 0.15; _skn['PADM'].inputs['From Max'].default_value = ENTRY.z * 0.6
FINGER.modifiers.new('sub', 'SUBSURF').levels = 1
FINGER.shape_key_add(name='base'); skd = FINGER.shape_key_add(name='dimple')
for i, v in enumerate(FINGER.data.vertices):
    dd = (Vector(v.co) - ENTRY).length
    if dd < 0.4: skd.data[i].co = Vector(v.co) + Vector((0.0, 0.0, 0.06 * math.exp(-(dd / 0.13) ** 2)))
NAIL = None; FINGER_ROOT = FINGER
# farpa: lasca de pinho; eixo local +X da ponta (enterrada, x=0) até a ponta quebrada (x=L)
SL = 0.95
def splinter_mesh(name, L, wy=0.1, wz=0.055, nseg=60, sharp=True):
    V = []; F = []; ns = 10; rs = random.Random(5)
    prof = []
    for i in range(nseg + 1):
        u = i / nseg; x = u * L
        taper = min(1.0, (u / 0.28) ** 0.8) if sharp else 1.0       # ponta afiada na entrada
        jag = 1.0 + 0.06 * math.sin(u * 37) + 0.04 * math.sin(u * 71 + 1)
        prof.append((x, wy * taper * jag, wz * taper * (1.0 + 0.05 * math.sin(u * 23))))
    for x, a, bb in prof:
        for k in range(ns):
            th = 2 * math.pi * k / ns; c, s = math.cos(th), math.sin(th)
            e = 4.0; y = math.copysign(abs(c) ** (2 / e), c) * a; z = math.copysign(abs(s) ** (2 / e), s) * bb
            V.append((x, y, z))
    for i in range(nseg):
        for k in range(ns): a0 = i * ns + k; a1 = i * ns + (k + 1) % ns; F.append((a0, a1, a1 + ns, a0 + ns))
    c0 = len(V); V.append((-0.002, 0, 0))
    for k in range(ns): F.append(((k + 1) % ns, k, c0))
    c1 = len(V); V.append((L - 0.01, 0, 0))
    for k in range(ns): a0 = nseg * ns + k; F.append((a0, nseg * ns + (k + 1) % ns, c1))
    ob = mesh_obj(name, V, F, 'splinter')
    # fibras soltas na ponta quebrada
    for j in range(9):
        y0 = rs.uniform(-0.8, 0.8) * wy; z0 = rs.uniform(-0.8, 0.8) * wz; ln = rs.uniform(0.03, 0.11); r0 = rs.uniform(0.004, 0.009)
        pts = [Vector((L - 0.04 + ln * t, y0 + 0.012 * t * rs.uniform(-1, 1), z0 + 0.01 * t * t * rs.uniform(-1, 1))) for t in np.linspace(0, 1, 6)]
        fv = []; ff = []
        for i2, p in enumerate(pts):
            rr_ = r0 * (1 - 0.8 * i2 / 5)
            for k in range(6):
                th = 2 * math.pi * k / 6; fv.append(p + Vector((0, rr_ * math.cos(th), rr_ * math.sin(th))))
        for i2 in range(5):
            for k in range(6): a0 = i2 * 6 + k; a1 = i2 * 6 + (k + 1) % 6; ff.append((a0, a1, a1 + 6, a0 + 6))
        fo = mesh_obj(name + 'f%d' % j, fv, ff, 'splinter'); fo.parent = ob
    return ob
SPL = splinter_mesh('splinter', SL)
SPL.rotation_mode = 'QUATERNION'
# a broken tip that falls (scene 2) is the outer part; here only the main splinter is used in test frames
# tábua de pinho: bloco largo abaixo do dedo, com borda lascada
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
V = [Vector((v.co.x * 14, v.co.y * 9, v.co.z * 1.2 - 0.6)) for v in bm.verts]; F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
BOARD = mesh_obj('board', V, F, 'board', smooth=False)
BOARD.location = (-3.0, 1.5, min(v.co.z for v in FINGER.data.vertices) - 0.2)
bv = BOARD.modifiers.new('bev', 'BEVEL'); bv.width = 0.05; bv.segments = 3

# ================= MUNDO B: PELE EM CORTE =================
BX = Vector((300.0, 0.0, 0.0))
XB, YB = 1.4, 1.6
def zsurf(x, y): return 0.008 * (math.cos(2 * math.pi * (x + 0.18 * math.sin(y * 2.2) + 0.05 * y * y) / 0.085) - 0.6) + 0.003 * math.sin(x * 37 + y * 13)
Z_SC = 0.08; Z_EP = 0.17; Z_DE = 0.85; Z_FAT = 1.3          # camada córnea, epiderme viva, derme, gordura (profundidades)
def junc(x, y): return -(Z_EP + 0.025 * (0.5 + 0.5 * math.cos(x * 2 * math.pi / 0.07) * math.cos(y * 2 * math.pi / 0.07 + 0.4)) ** 1.5)
def dbot(x, y): return -(Z_DE + 0.02 * math.sin(x * 7) + 0.01 * math.sin(x * 19 + 1))
def solid(name, ftop, fbot, xs, ys, mat):
    V = []; F = []; nx, ny = len(xs), len(ys)
    for f in (ftop, fbot):
        for y in ys:
            for x in xs: V.append((BX.x + x, BX.y + y, BX.z + f(x, y)))
    off = nx * ny
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i; F.append((a, a + 1, a + 1 + nx, a + nx)); F.append((off + a, off + a + nx, off + a + 1 + nx, off + a + 1))
    for i in range(nx - 1):
        F.append((off + i, off + i + 1, i + 1, i)); a = (ny - 1) * nx + i; F.append((a, a + 1, off + a + 1, off + a))
    for j in range(ny - 1):
        a = j * nx; F.append((a, a + nx, off + a + nx, off + a)); a = j * nx + nx - 1; F.append((off + a, off + a + nx, a + nx, a))
    ob = mesh_obj(name, V, F, mat)
    me = ob.data; me.transform(Matrix.Translation(-BX)); ob.location = BX
    return ob
xs = list(np.linspace(-XB, XB, 561)); ys = [0.0, 0.003, 0.008, 0.02, 0.04, 0.08, 0.15, 0.3, 0.6, 1.0, YB]
SPC = (0.08, -0.21)        # centro da farpa enterrada (x, z) no corte
tissue('corneum', [(0.0, (0.86, 0.72, 0.58)), (1.0, (0.95, 0.86, 0.74))], 0.0, -Z_SC, sss=0.2, sscale=0.004)
tissue('epid', [(0.0, (0.72, 0.46, 0.36)), (0.6, (0.86, 0.62, 0.5)), (1.0, (0.9, 0.7, 0.56))], -Z_SC, -Z_EP - 0.05, cells=True, sss=0.3, sscale=0.006)
tissue('derm', [(0.0, (0.84, 0.48, 0.46)), (0.6, (0.9, 0.56, 0.52)), (1.0, (0.94, 0.66, 0.6))], -Z_EP, -Z_DE, fiber=True, sss=0.45, sscale=0.01, redc=(SPC[0], 0.0, SPC[1]))
# camada córnea em lamelas (cada lamela uma placa fina: as camadas que sobem e descamam na cena 6)
CORNEUM = solid('corneum', lambda x, y: zsurf(x, y), lambda x, y: -Z_SC + 0.3 * zsurf(x, y), xs, ys, 'corneum')
CORNEUM.data.materials.append(bpy.data.materials['skin'])
for f in CORNEUM.data.polygons:
    if f.normal.z > 0.5 and f.center.z > -0.02: f.material_index = 1
EPID = solid('epid', lambda x, y: -Z_SC + 0.3 * zsurf(x, y) - 0.0004, junc, xs, ys, 'epid')
DERM = solid('derm', lambda x, y: junc(x, y) - 0.0004, dbot, xs, ys, 'derm')
xs2 = list(np.linspace(-XB, XB, 281))
SEPTA = solid('septa', lambda x, y: dbot(x, y) - 0.0004, lambda x, y: -2.3, xs2, ys, 'septa')
# linhas das lamelas na camada córnea: tubos finos achatados no plano do corte
for k in range(1, 5):
    zz = -Z_SC * k / 5
    pts = [(BX.x + x, BX.y - 0.0004, BX.z + zz + 0.002 * math.sin(x * 50 + k)) for x in np.linspace(-XB, XB, 200)]
    V = []; F = []
    for i, p in enumerate(pts): V += [(p[0], p[1], p[2] + 0.0012), (p[0], p[1], p[2] - 0.0012)]
    for i in range(len(pts) - 1): F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    mesh_obj('lam%d' % k, V, F, 'epid')
# células de gordura empacotadas no plano do corte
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
# ductos de suor em espiral atravessando a epiderme (detalhe da ponta do dedo), saindo no topo das cristas
simple('duct', (0.95, 0.88, 0.78), 0.3, 0.5, (1, 0.8, 0.6), 0.3, 0.004)
for k, x0 in enumerate([-1.08, -0.72, -0.18, 0.36, 0.72, 1.08]):
    pts_ = [(BX.x + x0 + 0.012 * math.cos(u * 14), BX.y - 0.001, BX.z - 0.24 + u * 0.24 + 0.0) for u in np.linspace(0, 1, 60)]
    tube('duct%d' % k, pts_, 0.006, 'duct', 8, ymin=-0.004)
# vasos: plexo horizontal na derme + capilares nas papilas + um vaso maior perto da farpa (de onde saem as células)
tube('plexus', [(BX.x + x, BX.y + 0.012, BX.z - 0.74 + 0.01 * math.sin(x * 4)) for x in np.linspace(-XB, XB, 80)], 0.022, 'vessel', ymin=-0.008)
tube('plexusL', [(BX.x + x, BX.y + 0.012, BX.z - 0.74 + 0.01 * math.sin(x * 4)) for x in np.linspace(-XB, XB, 80)], 0.014, 'blood', ymin=-0.0085)
for i in range(-19, 20):
    x = i * 0.07
    pts_ = [(x - 0.008, 0.0, -0.17)] + [(x - 0.008 * math.cos(a), 0.0, -0.125 - 0.01 * (1 - math.sin(a))) for a in np.linspace(0, math.pi, 10)] + [(x + 0.008, 0.0, -0.17)]
    tube('cap%d' % (i + 19), [(BX.x + p[0], BX.y + 0.003, BX.z + p[2]) for p in pts_], 0.004, 'vessel', 8, ymin=None)
VES = (0.98, -0.52)
tube('vbig', [(BX.x + VES[0] + 0.01 * i, BX.y - 0.05 + 0.05 * i, BX.z + VES[1]) for i in range(6)], 0.135, 'vessel', 32, ymin=-0.03)
tube('vbigL', [(BX.x + VES[0] + 0.01 * i, BX.y - 0.05 + 0.05 * i, BX.z + VES[1]) for i in range(6)], 0.115, 'blood', 32, ymin=-0.031)
rr2 = random.Random(8); rb = [(BX + Vector((VES[0] + rr2.uniform(-0.07, 0.07), rr2.uniform(0.0, 0.01), VES[1] + rr2.uniform(-0.07, 0.07))), 0.022) for _ in range(14)]
sphere_cloud('rbcs', rb, 'rbc', flat=(1, 0.5, 1), ymin=None).location = (0, -0.004, 0)
# farpa no corte: parte enterrada (SPL_B, ponta afiada embaixo) + pedaço de fora (SPL_OUT) que quebra e cai na cena 2
E_B = Vector((-0.45, 0.0, 0.0)); A_B = math.radians(22); D_B = Vector((math.cos(A_B), 0.0, -math.sin(A_B)))
LB = 0.8; LOUT = 0.18
SPL_B = splinter_mesh('splinterB', LB); SPL_B.rotation_mode = 'QUATERNION'
SPL_OUT = splinter_mesh('splinterOut', LOUT, sharp=False); SPL_OUT.rotation_mode = 'QUATERNION'
YSPL = -0.045
def place_spl_b(upper, d, scale=1.0):
    """upper: ponta quebrada (perto da superfície), d: direção para dentro (unitária, no plano xz)."""
    q = Vector((1, 0, 0)).rotation_difference(-d); SPL_B.rotation_quaternion = q; SPL_B.scale = (scale,) * 3
    SPL_B.location = BX + Vector((upper.x, YSPL, upper.z)) + d * (LB * scale)
SPC = (0.08, -0.21)
place_spl_b(E_B + D_B * 0.17, D_B)
# bolsinha de pus: elipsoide em volta da farpa, só a metade de trás + uma saliência na frente do corte; PUSS = escala
def pus_mesh():
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=1)
    rs = random.Random(4); V = []
    for v in bm.verts:
        c = v.co.copy(); n_ = 1.0 + 0.05 * math.sin(c.x * 9 + c.z * 5) + 0.04 * math.sin(c.z * 13 + 2)
        p = Vector((c.x * 0.62 * n_, c.y * 0.2, c.z * 0.2 * n_))
        if p.y < 0: p.y *= 0.3           # na frente do corte, só uma saliência baixa (a farpa aparece por cima)
        V.append(p)
    ANG_B = -A_B
    F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
    ob = mesh_obj('pus', V, F, 'pus'); ob.rotation_euler = (0, -ANG_B, 0); ob.location = BX + Vector((SPC[0], 0.0, SPC[1])); return ob
PUS = pus_mesh(); PUS.scale = (1, 1, 1)
# células de defesa: corpo + núcleo de vários lóbulos; um anel em volta da bolsa e uma fila saindo do vaso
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
for k in range(34):
    c = make_cell('cell%02d' % k, 0.05 * random.Random(k).uniform(0.75, 1.15)); CELLS.append(c)
def cell_ring(k, n, s=1.0, cen=None, ang=None):
    cen = cen if cen is not None else Vector((SPC[0], 0, SPC[1])); ang = ang if ang is not None else A_B
    rs = random.Random(k * 7 + 1); a = 2 * math.pi * (k + rs.uniform(-0.35, 0.35)) / n; lay = 1.0 + (0.16 if k % 3 == 0 else 0.0) + rs.uniform(-0.05, 0.05); ex, ez = 0.64 * s * lay, 0.22 * s * lay
    p = Vector((ex * math.cos(a), -0.01 * (k % 4), ez * math.sin(a))); p = Matrix.Rotation(ang, 3, 'Y') @ p
    return BX + Vector((cen.x, -0.02, cen.z)) + p


# cápsula fibrosa (cena 9): 3 anéis concêntricos no plano do corte, que se fecham varrendo o ângulo (CAPR)
m, nt, out = node_mat('capsule'); co = texco(nt); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sp.inputs[0])
wvc = nt.nodes.new('ShaderNodeTexWave'); wvc.wave_type = 'RINGS'; wvc.rings_direction = 'Y'; wvc.inputs['Scale'].default_value = 9; wvc.inputs['Distortion'].default_value = 6; wvc.inputs['Detail'].default_value = 5; nt.links.new(co, wvc.inputs['Vector'])
cc = ramp(nt, wvc.outputs['Fac'], [(0.0, (0.86, 0.78, 0.78)), (0.5, (0.97, 0.94, 0.92)), (1.0, (0.9, 0.82, 0.82))])
bc = P(nt, **{'Roughness': 0.3, 'Subsurface Weight': 0.6, 'Subsurface Radius': (1.0, 0.7, 0.6), 'Subsurface Scale': 0.01, 'Coat Weight': 0.6, 'Coat Roughness': 0.15, 'Sheen Weight': 0.4})
nt.links.new(cc.outputs['Color'], bc.inputs['Base Color']); bpc = bump(nt, wvc.outputs['Fac'], 0.4, 0.004); nt.links.new(bpc.outputs['Normal'], bc.inputs['Normal'])
at2 = math_(nt, 'ARCTAN2', sp.outputs['Z'], sp.outputs['X']); capr = value(nt, 'CAPR', 4.0)
msk = math_(nt, 'LESS_THAN', at2, capr); trc = nt.nodes.new('ShaderNodeBsdfTransparent'); mxc = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(msk, mxc.inputs[0]); nt.links.new(trc.outputs[0], mxc.inputs[1]); nt.links.new(bc.outputs[0], mxc.inputs[2]); nt.links.new(mxc.outputs[0], out.inputs[0])
DEEP = Vector((0.3, 0.0, -1.3)); A_DEEP = math.radians(8)
CAPS = []
for k, (ri, ro) in enumerate([((0.5, 0.1), (0.54, 0.135)), ((0.555, 0.14), (0.6, 0.18)), ((0.61, 0.185), (0.66, 0.225))]):
    V = []; F = []; n = 96
    for j, y in enumerate((-0.025 - 0.004 * k, 0.25)):
        for (ax, az) in (ri, ro):
            for i in range(n):
                a = 2 * math.pi * i / n; V.append((ax * math.cos(a), y, az * math.sin(a)))
    def idx(j, r, i): return j * 2 * n + r * n + i % n
    for i in range(n):
        F.append((idx(0, 0, i), idx(0, 1, i), idx(0, 1, i + 1), idx(0, 0, i + 1)))      # face no corte
        F.append((idx(0, 1, i), idx(1, 1, i), idx(1, 1, i + 1), idx(0, 1, i + 1)))      # parede de fora
        F.append((idx(0, 0, i + 1), idx(1, 0, i + 1), idx(1, 0, i), idx(0, 0, i)))      # parede de dentro
    ob = mesh_obj('caps%d' % k, V, F, 'capsule'); ob.location = BX + Vector((DEEP.x, 0, DEEP.z)); ob.rotation_euler = (0, A_DEEP, 0); CAPS.append(ob)
    nt.nodes['CAPR'].outputs[0].default_value = 4.0
# cada anel com o seu próprio material (para fechar um depois do outro)
for k, ob in enumerate(CAPS):
    mm = bpy.data.materials['capsule'].copy(); mm.name = 'capsule%d' % k; ob.data.materials[0] = mm
# escamas da camada córnea que se soltam na cena 6
FLAKES = []
for k in range(12):
    rs = random.Random(50 + k); V = []; F = []; n = 7; r = rs.uniform(0.035, 0.06)
    for i in range(n):
        a = 2 * math.pi * i / n; V.append((r * math.cos(a) * rs.uniform(0.8, 1.1), r * math.sin(a) * rs.uniform(0.8, 1.1), 0.0))
    V.append((0, 0, 0.004)); F = [(i, (i + 1) % n, n) for i in range(n)]
    ob = mesh_obj('flake%d' % k, V, F, 'corneum'); so = ob.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.006; FLAKES.append(ob); ob.hide_render = True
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
TWZ = bpy.data.objects.new('tweezers', None); COL.objects.link(TWZ)
for sd in (-1, 1):
    a_ = tweezer_arm('tw%d' % sd, sd); a_.parent = TWZ; a_.modifiers.new('bev', 'BEVEL').width = 0.015
TWZ.location = (-0.2, 1.4, BOARD.location.z + 0.0); TWZ.rotation_euler = (0, 0, math.radians(200))
# cápsula pequena dentro do dedo (cena 10, raio-X)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1)
V = [Vector((v.co.x * 0.34, v.co.y * 0.12, v.co.z * 0.12)) for v in bm.verts]; F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
MINICAP = mesh_obj('minicap', V, F, 'capsule'); MINICAP.location = ENTRY + Vector((-0.45, 0.0, 0.32)); MINICAP.rotation_euler = (0, math.radians(-10), 0); MINICAP.hide_render = True
MINISPL = splinter_mesh('minispl', 0.5, 0.05, 0.028); MINISPL.location = MINICAP.location + Vector((-0.25, 0, 0.04)); MINISPL.rotation_euler = (0, math.radians(-10), 0); MINISPL.hide_render = True
# raio-X da pele do dedo (XR): mistura com transparente
_sk = bpy.data.materials['skin'].node_tree; _so = _sk.nodes['Material Output']; _bsdf = _so.inputs['Surface'].links[0].from_node
_xr = _sk.nodes.new('ShaderNodeValue'); _xr.name = 'XR'; _xr.outputs[0].default_value = 0.0
_tr = _sk.nodes.new('ShaderNodeBsdfTransparent'); _mx = _sk.nodes.new('ShaderNodeMixShader'); _sk.links.new(_xr.outputs[0], _mx.inputs[0])
_sk.links.new(_bsdf.outputs[0], _mx.inputs[1]); _sk.links.new(_tr.outputs[0], _mx.inputs[2]); _sk.links.new(_mx.outputs[0], _so.inputs['Surface'])

# ================= LUZ, MUNDO, CÂMERA =================
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; wn = w.node_tree; bgn = wn.nodes['Background']
tcw = wn.nodes.new('ShaderNodeTexCoord'); sepw = wn.nodes.new('ShaderNodeSeparateXYZ'); wn.links.new(tcw.outputs['Generated'], sepw.inputs[0])
grw = wn.nodes.new('ShaderNodeValToRGB'); wn.links.new(sepw.outputs['Z'], grw.inputs[0])
ge = grw.color_ramp.elements; ge[0].position = 0.4; ge[0].color = (*L3((0.62, 0.6, 0.55)), 1); ge[1].position = 0.7; ge[1].color = (*L3((0.8, 0.84, 0.9)), 1)
et = wn.nodes.new('ShaderNodeTexEnvironment'); et.image = bpy.data.images.load(os.path.join(TEX, 'garden_env.png'))
mpw = wn.nodes.new('ShaderNodeMapping'); mpw.inputs['Rotation'].default_value = (0, 0, 1.2); wn.links.new(tcw.outputs['Generated'], mpw.inputs['Vector']); wn.links.new(mpw.outputs[0], et.inputs['Vector'])
lpw = wn.nodes.new('ShaderNodeLightPath'); mxw = wn.nodes.new('ShaderNodeMixRGB'); wn.links.new(lpw.outputs['Is Camera Ray'], mxw.inputs['Fac'])
wn.links.new(grw.outputs['Color'], mxw.inputs['Color1']); wn.links.new(et.outputs['Color'], mxw.inputs['Color2'])
wn.links.new(mxw.outputs[0], bgn.inputs['Color']); bgn.inputs['Strength'].default_value = 1.0; WORLD_BG = bgn
def light(kind, name, loc, energy, size, color, target):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size
    ob = bpy.data.objects.new(name, ld); COL.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return ob
# mundo A: janela quente à esquerda, contorno frio por trás, preenchimento suave
KEY = light('SUN', 'key', (-5, -2.5, 9), 4.5, 0, (1.0, 0.9, 0.78), (-1, 0, -0.3)); KEY.data.angle = math.radians(2.5)
RIM = light('AREA', 'rim', (-2, 7, 3), 900, 3, (0.85, 0.92, 1.0), (-1, 0, -0.4))
FILL = light('AREA', 'fill', (4, -8, -1), 300, 6, (0.95, 0.96, 1.0), (-1, 0, -0.4))
FRONT = light('AREA', 'front', (0.5, -6, -0.7), 350, 4, (1.0, 0.97, 0.93), (-0.9, 0, -0.5))
BOUNCE = light('AREA', 'bounce', (-0.8, -1.5, -0.88), 120, 2.5, (1.0, 0.9, 0.78), (-0.9, 0, -0.4))
# mundo B: luz própria dentro do corte
BKEY = light('AREA', 'bkey', tuple(BX + Vector((-2.5, -3, 3.0))), 900, 2, (1.0, 0.93, 0.84), tuple(BX + Vector((0, 0, -0.4))))
BFILL = light('AREA', 'bfill', tuple(BX + Vector((2.0, -4, -1.5))), 450, 3, (0.92, 0.95, 1.0), tuple(BX + Vector((0, 0, -0.4))))
BRIM = light('AREA', 'brim', tuple(BX + Vector((0.5, 1.5, 2.0))), 300, 2, (1.0, 0.95, 0.9), tuple(BX + Vector((0, 0, -0.3))))
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(CAM); sc.camera = CAM
CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 24; CAM.data.clip_start = 0.01; CAM.data.clip_end = 300; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 4.0
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SPP', 16)); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 12
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
RES = os.environ.get('RES', '540x960').split('x'); sc.render.resolution_x, sc.render.resolution_y = int(RES[0]), int(RES[1]); sc.render.resolution_percentage = 100
sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 4))
print('CENA OK', len(pts), 'gordura')
