# Bolha no pé - mundo do corte transversal (cenas 3 a 9), Blender 5.2, Cycles.
# Uma fatia fina da pele do calcanhar: meia + tênis em cima, camada córnea grossa, epiderme viva (células),
# derme com vasinhos, gordura. Plano do corte em y = 0 (câmera em -y olhando +y); profundidade = -z.
# Tudo é posicionado por quadro em Python (update(t)), sem keyframes; o render sai do mesmo processo.
# Run: blender -b -P corte_bolha.py -- <out_dir> <samples> <width> <frames: "a-b" | "a,b,c" | none> [step]
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "renders/corte"
SAMPLES = int(argv[1]) if len(argv) > 1 else 16
WIDTH = int(argv[2]) if len(argv) > 2 else 360
FRAMES = argv[3] if len(argv) > 3 else "none"
STEP = int(argv[4]) if len(argv) > 4 else 1
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, OUT)
FPS = 30
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; COL = sc.collection; sc.render.fps = FPS
R = random.Random(7)

# ================================================================ util
def L3(c): return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def sm(x):
    x = np.clip(x, 0.0, 1.0); return x * x * (3 - 2 * x)
def sm1(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def ramp_t(t, a, b): return sm1((t - a) / (b - a))

def node_mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")
def P(nt, **kw):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    for k, v in kw.items(): b.inputs[k].default_value = v
    return b
def rest(nt, scale=(1, 1, 1)):
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_type = "GEOMETRY"; a.attribute_name = "rest"
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale; nt.links.new(a.outputs["Vector"], mp.inputs["Vector"])
    return mp.outputs[0], a.outputs["Vector"]
def noise(nt, co, scale, detail=6, rough=0.6):
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
    nt.links.new(co, n.inputs["Vector"]); return n
def voro(nt, co, scale, feature="F1", rand=1.0):
    v = nt.nodes.new("ShaderNodeTexVoronoi"); v.feature = feature; v.inputs["Scale"].default_value = scale; v.inputs["Randomness"].default_value = rand
    nt.links.new(co, v.inputs["Vector"]); return v
def ramp(nt, inp, stops):
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    while len(e) > 1: e.remove(e[-1])
    e[0].position, e[0].color = stops[0][0], (*L3(stops[0][1]), 1)
    for p, c in stops[1:]: x = e.new(p); x.color = (*L3(c), 1)
    nt.links.new(inp, r.inputs[0]); return r.outputs["Color"]
def mixc(nt, fac, a, b, blend="MIX"):
    n = nt.nodes.new("ShaderNodeMixRGB"); n.blend_type = blend
    for i, x in ((0, fac), (1, a), (2, b)):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        elif isinstance(x, tuple): n.inputs[i].default_value = (*L3(x), 1)
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]
def math_(nt, op, a, b=None, c=None):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]
def value(nt, name, v=0.0):
    n = nt.nodes.new("ShaderNodeValue"); n.name = name; n.outputs[0].default_value = v; return n.outputs[0]
def bump(nt, h, strength, dist):
    b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = dist; nt.links.new(h, b.inputs["Height"]); return b.outputs["Normal"]
def sep(nt, v):
    s = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(v, s.inputs[0]); return s.outputs
def maprange(nt, v, a, b, c=0.0, d=1.0):
    m = nt.nodes.new("ShaderNodeMapRange"); m.inputs["From Min"].default_value = a; m.inputs["From Max"].default_value = b
    m.inputs["To Min"].default_value = c; m.inputs["To Max"].default_value = d; nt.links.new(v, m.inputs["Value"]); return m.outputs["Result"]
def finish(nt, out, b, col, h=None, hs=0.3, hd=0.004):
    nt.links.new(col, b.inputs["Base Color"])
    if h is not None: nt.links.new(bump(nt, h, hs, hd), b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs[0])

# ================================================================ geometria do bloco
XB, YB = 2.0, 0.42              # meia-largura, profundidade da fatia
Z_C = -0.16                     # fundo da camada córnea (grossa no calcanhar)
Z_S = -0.25                     # plano onde a pele se rasga (dentro da camada espinhosa)
Z_B = -0.38                     # junção epiderme/derme (média)
Z_D = -1.0                      # fundo da derme
Z_F = -2.6                      # fundo da gordura
W = 0.55                        # meia-largura da bolha
def zsurf(x): return 0.004 * np.sin(x * 31 + 1.3) * np.sin(x * 7.3) + 0.0015 * np.sin(x * 83)
def junc(x): return Z_B + 0.032 * np.sin(x * 2 * math.pi / 0.21 + 0.6) + 0.006 * np.sin(x * 47)
def dbot(x): return Z_D + 0.03 * np.sin(x * 5.1) + 0.012 * np.sin(x * 17 + 1)

def jag(xb, y):
    if abs(abs(xb) - XB) < 1e-6: return 0.0
    return 0.03 * math.sin(y * 23 + xb * 17) + 0.014 * math.sin(y * 61 + xb * 7 + 1.0) + 0.008 * math.sin(y * 131 + xb * 3)
def slab(name, x0, x1, ftop, fbot, mat, dx=0.004, ys=(0.0, 0.07, 0.2, YB), mat_top=None, jagged=False):
    nx = max(3, int((x1 - x0) / dx) + 1); xs = np.linspace(x0, x1, nx); ny = len(ys)
    V = []
    for f in (ftop, fbot):
        zz = f(xs)
        for y in ys:
            if jagged:
                u = (xs - x0) / (x1 - x0); xw = xs + jag(x0, y) * (1 - u) + jag(x1, y) * u
            else: xw = xs
            for i in range(nx): V.append((xw[i], y, zz[i]))
    off = nx * ny; F = []; MI = []
    T = lambda j, i: j * nx + i; Bm = lambda j, i: off + j * nx + i
    for j in range(ny - 1):
        for i in range(nx - 1):
            F.append((T(j, i), T(j, i + 1), T(j + 1, i + 1), T(j + 1, i))); MI.append(1)
            F.append((Bm(j, i), Bm(j + 1, i), Bm(j + 1, i + 1), Bm(j, i + 1))); MI.append(0)
    for i in range(nx - 1):
        F.append((T(0, i + 1), T(0, i), Bm(0, i), Bm(0, i + 1))); MI.append(0)
        F.append((T(ny - 1, i), T(ny - 1, i + 1), Bm(ny - 1, i + 1), Bm(ny - 1, i))); MI.append(0)
    for j in range(ny - 1):
        F.append((T(j, 0), T(j + 1, 0), Bm(j + 1, 0), Bm(j, 0))); MI.append(0)
        F.append((T(j + 1, nx - 1), T(j, nx - 1), Bm(j, nx - 1), Bm(j + 1, nx - 1))); MI.append(0)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    me.materials.append(bpy.data.materials[mat]); me.materials.append(bpy.data.materials[mat_top or mat])
    me.polygons.foreach_set("material_index", MI)
    me.shade_smooth()
    at = me.attributes.new("rest", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", np.array(V, dtype=np.float32).ravel())
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob)
    REST[name] = np.array(V, dtype=np.float64)
    return ob
REST = {}

def tube_mesh(paths, radii, n=8, ymin=None):
    V = []; F = []
    for path, r in zip(paths, radii):
        Pp = [Vector(p) for p in path]; o = len(V)
        for i, p in enumerate(Pp):
            t = (Pp[min(i + 1, len(Pp) - 1)] - Pp[max(i - 1, 0)])
            t = t.normalized() if t.length > 1e-9 else Vector((0, 0, 1))
            up = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((0, 0, 1))
            a = t.cross(up).normalized(); b2 = a.cross(t).normalized(); rad = r[i] if isinstance(r, (list, tuple)) else r
            for k in range(n):
                th = 2 * math.pi * k / n; q = p + a * rad * math.cos(th) + b2 * rad * math.sin(th)
                if ymin is not None: q.y = max(q.y, ymin)
                V.append(tuple(q))
        for i in range(len(Pp) - 1):
            for k in range(n):
                a0 = o + i * n + k; a1 = o + i * n + (k + 1) % n; F.append((a0, a1, a1 + n, a0 + n))
        F.append(tuple(o + k for k in range(n))[::-1]); F.append(tuple(o + (len(Pp) - 1) * n + k for k in range(n)))
    return V, F
def mesh_obj(name, V, F, mat, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    if smooth: me.shade_smooth()
    me.materials.append(bpy.data.materials[mat]); ob = bpy.data.objects.new(name, me); COL.objects.link(ob); return ob

# ================================================================ materiais (cores fixas do storyboard)
# camada córnea: amarelo-pálido translúcido, lamelas horizontais; pele por fora (topo) morena; DRY/CRACK para a cena 9
m, nt, out = node_mat("corneum"); co, rv = rest(nt, (1, 1, 1)); X = sep(nt, rv)
wv = nt.nodes.new("ShaderNodeTexWave"); wv.bands_direction = "Z"; wv.inputs["Scale"].default_value = 9; wv.inputs["Distortion"].default_value = 6
wv.inputs["Detail"].default_value = 4; mpw = nt.nodes.new("ShaderNodeMapping"); mpw.inputs["Scale"].default_value = (0.25, 1, 6.0); nt.links.new(co, mpw.inputs["Vector"]); nt.links.new(mpw.outputs[0], wv.inputs["Vector"])
col = ramp(nt, wv.outputs["Fac"], [(0.0, (0.86, 0.74, 0.46)), (0.5, (0.96, 0.89, 0.66)), (1.0, (0.9, 0.8, 0.54))])
nz = noise(nt, co, 40, 6, 0.6); col = mixc(nt, 0.15, col, nz.outputs["Color"], "OVERLAY")
dry = value(nt, "DRY"); crack = value(nt, "CRACK")
ax = math_(nt, "ABSOLUTE", X[0]); msk = maprange(nt, ax, 0.66, 0.56)                 # só o teto da bolha seca
dm = math_(nt, "MULTIPLY", dry, msk)
col = mixc(nt, dm, col, (0.95, 0.93, 0.84))
vc = voro(nt, co, 7.5, "DISTANCE_TO_EDGE", 0.9)
cr = maprange(nt, vc.outputs["Distance"], 0.0, 0.018, 1.0, 0.0); crm = math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", cr, crack), msk)
col = mixc(nt, crm, col, (0.5, 0.42, 0.3))
b = P(nt, **{"Roughness": 0.42, "Subsurface Weight": 0.55, "Subsurface Radius": (1.0, 0.85, 0.5), "Subsurface Scale": 0.03, "Coat Weight": 0.15, "Coat Roughness": 0.3, "Specular IOR Level": 0.35})
rgh = math_(nt, "MULTIPLY_ADD", dm, 0.35, 0.42); nt.links.new(rgh, b.inputs["Roughness"])
sss = math_(nt, "MULTIPLY_ADD", dm, -0.45, 0.55); nt.links.new(sss, b.inputs["Subsurface Weight"])
finish(nt, out, b, col, math_(nt, "MULTIPLY_ADD", crm, -0.6, wv.outputs["Fac"]), 0.25, 0.004)
# pele por fora (topo do bloco): morena, calcanhar avermelhado
m, nt, out = node_mat("skin_top"); co, rv = rest(nt)
vp = voro(nt, co, 90); pm = ramp(nt, vp.outputs["Distance"], [(0.0, (0.55, 0.4, 0.32)), (0.1, (1, 1, 1))])
col = mixc(nt, 0.6, (0.74, 0.5, 0.4), pm, "MULTIPLY")
dry2 = value(nt, "DRY"); X2 = sep(nt, rv); msk2 = maprange(nt, math_(nt, "ABSOLUTE", X2[0]), 0.66, 0.56)
col = mixc(nt, math_(nt, "MULTIPLY", dry2, msk2), col, (0.93, 0.9, 0.8))
b = P(nt, **{"Roughness": 0.45, "Subsurface Weight": 0.6, "Subsurface Radius": (1.0, 0.4, 0.25), "Subsurface Scale": 0.02, "Coat Weight": 0.1})
finish(nt, out, b, col, vp.outputs["Distance"], 0.2, 0.003)
# células vivas (epiderme): rosado-claro, células visíveis com núcleo
def cells_mat(name, base, edge, nuc, sx=1.0, sz=1.0, scale=26, basal=False, extra=None):
    m, nt, out = node_mat(name); co, rv = rest(nt, (sx, 1, sz))
    v = voro(nt, co, scale, "DISTANCE_TO_EDGE", 0.85); v1 = voro(nt, co, scale, "F1", 0.85)
    e = ramp(nt, v.outputs["Distance"], [(0.0, edge), (0.06, base), (1.0, base)])
    n = ramp(nt, v1.outputs["Distance"], [(0.0, nuc), (0.2, nuc), (0.27, (1, 1, 1)), (1.0, (1, 1, 1))])
    col = mixc(nt, 1.0, e, n, "MULTIPLY")
    cv = noise(nt, co, 6, 4, 0.5); col = mixc(nt, 0.12, col, cv.outputs["Color"], "OVERLAY")
    if extra: col = extra(nt, col, rv)
    b = P(nt, **{"Roughness": 0.36, "Subsurface Weight": 0.5, "Subsurface Radius": (1.0, 0.55, 0.5), "Subsurface Scale": 0.02, "Coat Weight": 0.25, "Coat Roughness": 0.22})
    h = math_(nt, "MULTIPLY_ADD", v.outputs["Distance"], 1.0, math_(nt, "MULTIPLY", v1.outputs["Distance"], -0.4))
    finish(nt, out, b, col, h, 0.35, 0.006); return m
cells_mat("cells_up", (0.95, 0.7, 0.7), (0.74, 0.44, 0.48), (0.6, 0.38, 0.62), 0.85, 1.25, 30)
def basal_band(nt, col, rv):         # camada basal (mais escura, colunar) perto da junção
    Z = sep(nt, rv)[2]; k = maprange(nt, Z, Z_B + 0.07, Z_B + 0.02)
    return mixc(nt, math_(nt, "MULTIPLY", k, 0.35), col, (0.82, 0.56, 0.6), "MULTIPLY")
cells_mat("cells_lo", (0.94, 0.68, 0.69), (0.72, 0.42, 0.46), (0.58, 0.36, 0.6), 0.9, 1.2, 30, extra=basal_band)
# pele nova: rosa-vivo
cells_mat("nova", (1.0, 0.58, 0.66), (0.86, 0.38, 0.48), (0.78, 0.4, 0.66), 1.0, 1.3, 34)
# derme: rosa mais forte, fibras
m, nt, out = node_mat("derm"); co, rv = rest(nt)
wvf = nt.nodes.new("ShaderNodeTexWave"); wvf.bands_direction = "Z"; wvf.inputs["Scale"].default_value = 26; wvf.inputs["Distortion"].default_value = 12; wvf.inputs["Detail"].default_value = 6
mpp = nt.nodes.new("ShaderNodeMapping"); mpp.inputs["Scale"].default_value = (0.4, 1, 1); nt.links.new(co, mpp.inputs["Vector"]); nt.links.new(mpp.outputs[0], wvf.inputs["Vector"])
col = ramp(nt, wvf.outputs["Fac"], [(0.0, (0.8, 0.42, 0.45)), (0.45, (0.93, 0.6, 0.61)), (1.0, (0.83, 0.47, 0.5))])
vn = voro(nt, co, 60); nuc = ramp(nt, vn.outputs["Distance"], [(0.0, (0.6, 0.38, 0.56)), (0.06, (1, 1, 1))]); col = mixc(nt, 0.8, col, nuc, "MULTIPLY")
b = P(nt, **{"Roughness": 0.45, "Subsurface Weight": 0.45, "Subsurface Radius": (1.0, 0.4, 0.3), "Subsurface Scale": 0.03, "Coat Weight": 0.12, "Coat Roughness": 0.3})
finish(nt, out, b, col, wvf.outputs["Fac"], 0.3, 0.005)
# gordura: lóbulos amarelos com septos rosados
m, nt, out = node_mat("fat"); co, rv = rest(nt)
vf = voro(nt, co, 5.5, "DISTANCE_TO_EDGE", 0.9)
col = ramp(nt, vf.outputs["Distance"], [(0.0, (0.84, 0.52, 0.48)), (0.035, (0.92, 0.7, 0.5)), (0.08, (0.98, 0.88, 0.56)), (0.5, (1.0, 0.93, 0.64))])
b = P(nt, **{"Roughness": 0.25, "Subsurface Weight": 0.6, "Subsurface Radius": (1.0, 0.8, 0.4), "Subsurface Scale": 0.03, "Coat Weight": 0.45, "Coat Roughness": 0.12})
finish(nt, out, b, col, ramp(nt, vf.outputs["Distance"], [(0.0, (0, 0, 0)), (0.3, (1, 1, 1))]), 0.5, 0.02)
def simple(name, col, rough, sss=0.0, sssr=(1, 0.4, 0.2), coat=0.3, scale=0.01, nscale=120, emit=None):
    m, nt, out = node_mat(name)
    b = P(nt, **{"Base Color": (*L3(col), 1), "Roughness": rough, "Subsurface Weight": sss, "Subsurface Radius": sssr, "Subsurface Scale": scale, "Coat Weight": coat, "Coat Roughness": 0.1})
    if emit: b.inputs["Emission Color"].default_value = (*L3(emit[0]), 1); b.inputs["Emission Strength"].default_value = emit[1]
    co = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    nt.links.new(bump(nt, noise(nt, co, nscale, 6, 0.6).outputs["Fac"], 0.2, 0.002), b.inputs["Normal"]); nt.links.new(b.outputs[0], out.inputs[0]); return m
simple("vessel", (0.72, 0.1, 0.1), 0.25, 0.7, (1, 0.2, 0.15), 0.5, 0.01)
simple("link", (0.95, 0.6, 0.66), 0.3, 0.5, (1, 0.6, 0.6), 0.4, 0.004, 300)
simple("cellnew", (1.0, 0.55, 0.64), 0.3, 0.6, (1, 0.5, 0.55), 0.45, 0.01, 200)
# líquido da bolha: amarelo-claro transparente
m, nt, out = node_mat("fluid")
b = P(nt, **{"Base Color": (*L3((1.0, 0.94, 0.62)), 1), "Roughness": 0.04, "Transmission Weight": 0.82, "IOR": 1.34, "Specular IOR Level": 0.7,
            "Subsurface Weight": 0.18, "Subsurface Radius": (1.0, 0.95, 0.6), "Subsurface Scale": 0.05,
            "Emission Color": (*L3((1.0, 0.92, 0.55)), 1), "Emission Strength": 0.55})
vol = nt.nodes.new("ShaderNodeVolumeScatter"); vol.inputs["Color"].default_value = (*L3((1.0, 0.93, 0.6)), 1); vol.inputs["Density"].default_value = 0.6
nt.links.new(b.outputs[0], out.inputs["Surface"]); nt.links.new(vol.outputs[0], out.inputs["Volume"])
# meia (algodão branco, malha) e tênis (forro branco)
def fabric(name, col, sc_):
    m, nt, out = node_mat(name); co, rv = rest(nt, (sc_, sc_ * 2, sc_ * 3))
    w = nt.nodes.new("ShaderNodeTexWave"); w.bands_direction = "X"; w.inputs["Scale"].default_value = 40; w.inputs["Distortion"].default_value = 2; nt.links.new(co, w.inputs["Vector"])
    nz = noise(nt, co, 60, 8, 0.7)
    c = mixc(nt, 0.25, col, ramp(nt, w.outputs["Fac"], [(0.0, (0.82, 0.82, 0.82)), (0.5, (1, 1, 1))]), "MULTIPLY")
    c = mixc(nt, 0.1, c, nz.outputs["Color"], "OVERLAY")
    b = P(nt, **{"Roughness": 0.85, "Sheen Weight": 0.6, "Sheen Roughness": 0.4, "Subsurface Weight": 0.2, "Subsurface Radius": (1, 1, 1), "Subsurface Scale": 0.01})
    finish(nt, out, b, c, math_(nt, "ADD", w.outputs["Fac"], nz.outputs["Fac"]), 0.4, 0.006)
fabric("sock", (0.93, 0.92, 0.9), 1.0)
fabric("shoe", (0.97, 0.97, 0.96), 0.6)

# ================================================================ objetos
ROOF_SEGS = [(-XB, -0.6), (-0.6, -0.36), (-0.36, -0.13), (-0.13, 0.11), (0.11, 0.35), (0.35, 0.6), (0.6, XB)]
ROOF = []                   # [(segmento, obj córnea, obj células)]
for k, (a, b_) in enumerate(ROOF_SEGS):
    YS = tuple(np.linspace(0.0, YB, 16))
    c = slab("roofC%d" % k, a, b_, lambda x: zsurf(x), lambda x: Z_C + 0.3 * zsurf(x), "corneum", mat_top="skin_top", ys=YS, jagged=True)
    u = slab("roofU%d" % k, a, b_, lambda x: Z_C + 0.3 * zsurf(x) - 0.0004, lambda x: np.full_like(x, Z_S), "cells_up", ys=YS, jagged=True)
    ROOF.append(((a, b_), c, u))
ROOF_WHOLE = (slab("roofCw", -XB, XB, lambda x: zsurf(x), lambda x: Z_C + 0.3 * zsurf(x), "corneum", mat_top="skin_top"),
              slab("roofUw", -XB, XB, lambda x: Z_C + 0.3 * zsurf(x) - 0.0004, lambda x: np.full_like(x, Z_S), "cells_up"))
T_SPLIT = 29.95                               # até a pele rachar, o teto é uma peça só (sem emendas visíveis)
FLOOR = slab("floor", -XB, XB, lambda x: np.full_like(x, Z_S - 0.0003), junc, "cells_lo")
DERM = slab("derm", -XB, XB, lambda x: junc(x) - 0.0004, dbot, "derm", dx=0.006)
FAT = slab("fat", -XB, XB, lambda x: dbot(x) - 0.0004, lambda x: np.full_like(x, Z_F), "fat", dx=0.01)
NT0 = 0.06
def plat(x): return 1.0 - sm((np.abs(x) - (W - 0.12)) / 0.16)
NOVA = slab("nova", -0.72, 0.72, lambda x: Z_S + NT0 * plat(x), lambda x: np.full_like(x, Z_S - 0.002), "nova", dx=0.003)
SOCK = slab("sock", -XB - 0.3, XB + 0.3, lambda x: np.full_like(x, 0.055), lambda x: np.full_like(x, 0.0065), "sock", dx=0.006, ys=(-0.004, 0.07, 0.2, YB + 0.004))
SHOE = slab("shoe", -XB - 0.3, XB + 0.3, lambda x: np.full_like(x, 0.22), lambda x: np.full_like(x, 0.0555), "shoe", dx=0.006, ys=(-0.004, 0.07, 0.2, YB + 0.004))

# vasinhos: alças capilares nas papilas + plexo horizontal (cortados no plano: meio-tubo saltado da face)
paths = []; radii = []
xs_pap = [x for x in np.arange(-1.9, 1.95, 0.21) + (0.21 / 4 - 0.6 * 0.21 / (2 * math.pi))]
CAP_TIPS = []
for x in xs_pap:
    top = float(junc(np.array([x]))[0]) - 0.035; deep = -0.66
    pth = []
    for i in range(14):
        s = i / 13; pth.append((x - 0.022 * math.cos(s * math.pi / 2) ** 0.5 if False else x - 0.02, 0.0, deep + (top - deep) * math.sin(s * math.pi / 2)))
    pth2 = [(x - 0.02 + 0.04 * (0.5 - 0.5 * math.cos(math.pi * s)), 0.0, top + 0.016 * math.sin(math.pi * s)) for s in np.linspace(0, 1, 9)[1:-1]]
    pth3 = [(x + 0.02, 0.0, deep + (top - deep) * math.sin((1 - i / 13) * math.pi / 2)) for i in range(14)]
    ph_ = R.uniform(0, 6.3); amp = R.uniform(0.002, 0.0045)
    pp = [(q[0] + amp * math.sin(q[2] * 17 + ph_) + 0.0015 * math.sin(q[2] * 41 + ph_ * 2), q[1], q[2]) for q in pth + pth2 + pth3]
    paths.append(pp); radii.append(R.uniform(0.0095, 0.0125)); CAP_TIPS.append((x, top + 0.016))
paths.append([(x, 0.0, -0.67 + 0.01 * math.sin(x * 9)) for x in np.linspace(-XB, XB, 120)]); radii.append(0.02)
paths.append([(x, 0.0, -0.84 + 0.012 * math.sin(x * 6 + 1)) for x in np.linspace(-XB, XB, 120)]); radii.append(0.028)
V, F = tube_mesh(paths, radii, 10, ymin=-0.007)
VESSELS = mesh_obj("vessels", V, F, "vessel")

# ligações entre células (desmossomos) que atravessam o plano do rasgo
LINKS = mesh_obj("links", [], [], "link")
LX = np.array(sorted([x + R.uniform(-0.008, 0.008) for x in np.linspace(-0.5, 0.5, 34)]))
LTS = 9.0 + 3.9 * (np.abs(LX) / 0.5) ** 0.85 + np.array([R.uniform(-0.25, 0.25) for _ in LX])   # o centro solta primeiro
LY = np.array([R.choice([-0.003, -0.003, 0.08, 0.16]) for _ in LX])

# gotas de líquido saindo dos vasinhos (e voltando na cena 8)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=9, radius=1.0); SV = [tuple(v.co) for v in bm.verts]; SF = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
DROPS = []
caps_under = [c for c in CAP_TIPS if abs(c[0]) < 0.5]
for i in range(44):
    cx, cz = R.choice(caps_under); t0 = 13.95 + R.uniform(0, 2.6); up = True
    DROPS.append(dict(x0=cx, z0=cz, t0=t0, dur=R.uniform(0.8, 1.1), dx=R.uniform(-0.05, 0.05), r=R.uniform(0.009, 0.014), up=True))
for i in range(26):
    cx, cz = R.choice(caps_under); t0 = 26.8 + R.uniform(0, 2.0)
    DROPS.append(dict(x0=cx, z0=cz, t0=t0, dur=R.uniform(0.8, 1.1), dx=R.uniform(-0.05, 0.05), r=R.uniform(0.008, 0.012), up=False))
for i, d in enumerate(DROPS):
    o = mesh_obj("drop%d" % i, SV, SF, "fluid"); d["ob"] = o; o.scale = (d["r"],) * 3

# líquido que enche o vão (malha refeita por quadro, topologia fixa)
NFX = 160; FYS = (0.0006, YB - 0.0006)
def fluid_topo():
    V = [(0, 0, 0)] * (NFX * 4); F = []
    T = lambda j, i: j * NFX + i; Bm = lambda j, i: 2 * NFX + j * NFX + i
    for i in range(NFX - 1):
        F += [(T(0, i), T(0, i + 1), T(1, i + 1), T(1, i)), (Bm(0, i), Bm(1, i), Bm(1, i + 1), Bm(0, i + 1)),
              (T(0, i + 1), T(0, i), Bm(0, i), Bm(0, i + 1)), (T(1, i), T(1, i + 1), Bm(1, i + 1), Bm(1, i))]
    F += [(T(0, 0), T(1, 0), Bm(1, 0), Bm(0, 0)), (T(1, NFX - 1), T(0, NFX - 1), Bm(0, NFX - 1), Bm(1, NFX - 1))]
    return V, F
V, F = fluid_topo(); FLUID = mesh_obj("fluid", V, F, "fluid")

# células novas se dividindo (metaballs: a divisão "estrangula" naturalmente)
mb = bpy.data.metaballs.new("divide"); mb.resolution = 0.008; mb.render_resolution = 0.004; mb.threshold = 0.6
MBO = bpy.data.objects.new("divide", mb); COL.objects.link(MBO); mb.materials.append(bpy.data.materials["cellnew"])
DIV = []
for i, x in enumerate(np.linspace(-0.42, 0.42, 11)):
    x = float(x) + R.uniform(-0.02, 0.02); td = 22.1 + R.uniform(0, 3.6) if i % 2 == 0 else 22.6 + R.uniform(0, 3.2)
    ang = R.uniform(-0.5, 0.5)
    e1 = mb.elements.new(); e2 = mb.elements.new(); e1.radius = e2.radius = 0.034; e1.stiffness = e2.stiffness = 2.0
    DIV.append(dict(x=x, td=td, ang=ang, e=(e1, e2)))

# ================================================================ luz, mundo, câmera
wd = bpy.data.worlds.new("W"); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"]
bg.inputs[0].default_value = (*L3((0.93, 0.84, 0.82)), 1); bg.inputs[1].default_value = 0.75
def area(name, loc, tgt, size, energy, col):
    ld = bpy.data.lights.new(name, "AREA"); ld.size = size; ld.energy = energy; ld.color = col
    o = bpy.data.objects.new(name, ld); COL.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
KEY = area("key", (-2.6, -4.2, 2.6), (0, 0, -0.4), 4.0, 1350, L3((1.0, 0.96, 0.9)))
FILL = area("fill", (2.8, -3.6, -0.6), (0, 0, -0.4), 5.0, 520, L3((0.86, 0.9, 1.0)))
RIM = area("rim", (0.4, 3.0, 2.4), (0, 0, 0), 3.0, 1100, L3((1.0, 0.95, 0.9)))
INSIDE = area("inside", (0.0, -2.0, -0.2), (0, 0, -0.2), 1.6, 120, L3((1.0, 0.92, 0.85)))   # luz própria no corte
KEY_E, FILL_E = KEY.data.energy, FILL.data.energy
cd = bpy.data.cameras.new("Cam"); cd.lens = 40; cd.clip_start = 0.01; cd.dof.use_dof = True; cd.dof.aperture_fstop = 5.6
CAM = bpy.data.objects.new("Cam", cd); COL.objects.link(CAM); sc.camera = CAM

# câmera: chaves (t, x, z, distância) ligadas por Catmull-Rom (sem trechos lineares, sem paradas secas)
CK = [(6.43, 0.0, 0.04, 1.35), (7.5, 0.0, -0.42, 2.75), (8.3, 0.0, -0.36, 2.5), (9.8, 0.02, -0.24, 1.3), (12.0, -0.02, -0.23, 1.18),
      (13.81, 0.0, -0.2, 1.4), (15.6, 0.0, -0.14, 2.0), (17.67, 0.0, -0.1, 2.35), (19.6, 0.0, -0.06, 2.95), (21.85, 0.0, -0.08, 2.85),
      (23.2, -0.14, -0.21, 1.45), (25.6, 0.14, -0.2, 1.4), (26.57, 0.1, -0.18, 1.55), (28.2, 0.0, -0.1, 2.0), (29.43, 0.0, -0.05, 2.3),
      (31.0, 0.0, -0.2, 2.75), (32.8, 0.0, -0.1, 3.9)]
def catmull(t):
    ks = CK
    if t <= ks[0][0]: return np.array(ks[0][1:])
    if t >= ks[-1][0]: return np.array(ks[-1][1:])
    i = max(j for j in range(len(ks) - 1) if ks[j][0] <= t)
    p0 = np.array(ks[max(i - 1, 0)][1:]); p1 = np.array(ks[i][1:]); p2 = np.array(ks[i + 1][1:]); p3 = np.array(ks[min(i + 2, len(ks) - 1)][1:])
    t0 = ks[max(i - 1, 0)][0]; t1 = ks[i][0]; t2 = ks[i + 1][0]; t3 = ks[min(i + 2, len(ks) - 1)][0]
    u = (t - t1) / (t2 - t1)
    m1 = (p2 - p0) / max(t2 - t0, 1e-6) * (t2 - t1); m2 = (p3 - p1) / max(t3 - t1, 1e-6) * (t2 - t1)
    h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
    return h00 * p1 + h10 * m1 + h01 * p2 + h11 * m2

# ================================================================ o processo no tempo
TSTEP = 1.57                                  # um passo do mesmo pé na caminhada (medido no mocap)
def amp_shear(t):
    return (0.018 * ramp_t(t, 6.4, 7.6) + 0.04 * ramp_t(t, 8.1, 8.9) - 0.035 * ramp_t(t, 13.6, 14.6) + 0.02 * ramp_t(t, 17.4, 18.2)
            - 0.02 * ramp_t(t, 21.6, 22.6) - 0.0 * t)
def shear_t(t):                               # o teto segue a meia com atraso (atrito)
    return amp_shear(t) * math.sin(2 * math.pi * (t - 0.07) / TSTEP)
def shoe_dx(t): return 1.7 * amp_shear(t) * math.sin(2 * math.pi * t / TSTEP) + 0.0 * t
def shoe_up(t): return 0.42 * ramp_t(t, 29.5, 30.4)          # o pé levanta: o tênis sai de cima (cena 9)
def G_t(t):                                   # altura do vão no centro
    return 0.034 * ramp_t(t, 9.0, 13.4) + 0.27 * ramp_t(t, 14.0, 17.4) - 0.304 * ramp_t(t, 26.7, 29.2)
def Weff(t): return 0.16 + (W - 0.16) * ramp_t(t, 9.0, 13.2)
def press(t):                                 # cena 6: o tênis esfrega e o teto afunda um pouco e volta
    k = ramp_t(t, 17.6, 18.3) * (1 - ramp_t(t, 21.4, 22.0))
    return 1.0 - 0.1 * k * max(0.0, math.sin(2 * math.pi * (t - 0.1) / TSTEP)) ** 2, 0.05 * k * math.sin(2 * math.pi * t / TSTEP)
def N_t(t): return NT0 * ramp_t(t, 22.0, 26.0)
def fill_t(t): return ramp_t(t, 13.9, 15.0)
def DRY_t(t): return ramp_t(t, 29.4, 30.2)
def CRACK_t(t): return ramp_t(t, 29.9, 30.5)
FLAKE_T = {1: 30.75, 2: 30.45, 3: 30.3, 4: 30.55, 5: 30.9}     # cada lasca solta num instante
GRAV = 4.2                                     # unidades/s² (o quadro tem ~2,5 unidades de altura)

def taper(x): return 1.0 - sm((np.abs(x) - 0.6) / 0.7)
def bfun(x, w): return np.where(np.abs(x) < w, np.clip(1 - (x / w) ** 2, 0, 1) ** 1.5, 0.0)
def lift(x, t):
    pr, xc = press(t); return G_t(t) * pr * bfun(x - xc, Weff(t)) + N_t(t) * plat(x)
def drymask(X): return 1.0 - sm((np.abs(X) - 0.56) / 0.1)
def roof_xz(X, Z, t):
    th = 1.0 - 0.68 * DRY_t(t) * drymask(X)                     # a pele velha seca e afina
    return X + shear_t(t) * taper(X), Z_S + (Z - Z_S) * th + lift(X, t)

def set_verts(ob, V):
    ob.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); ob.data.update()

def flake_tf(k, t):
    tr = FLAKE_T[k]; dt = max(0.0, t - tr)
    a, b_ = ROOF_SEGS[k]; pc = Vector(((a + b_) / 2, 0.0, Z_C / 2))
    ang = -0.5 * sm1(dt / 0.7) - 0.9 * dt * (1 if k % 2 else 0.8)            # tomba para a câmera e gira
    roll = 0.35 * (1 if k % 2 else -1) * sm1(dt / 0.8)
    off = Vector((0.04 * (k - 3) * dt, -0.55 * sm1(dt / 0.5) - 0.25 * dt, 0.05 * sm1(dt / 0.25) - 0.5 * GRAV * max(0.0, dt - 0.18) ** 2))
    return Matrix.Translation(pc + off) @ Matrix.Rotation(ang, 4, "X") @ Matrix.Rotation(roll, 4, "Y") @ Matrix.Translation(-pc)

def update(t):
    # teto (córnea + células de cima): desliza e estufa; lascas soltam na cena 9
    for k, ((a, b_), c, u) in enumerate(ROOF):
        tt = min(t, FLAKE_T[k] - 1e-4) if k in FLAKE_T else t
        for o in (c, u):
            Rv = REST[o.name]; Xn, Zn = roof_xz(Rv[:, 0], Rv[:, 2], tt)
            if k in FLAKE_T and t > FLAKE_T[k]:                    # a lasca enrola a partir de uma ponta (curvatura cresce com easing)
                kap = 7.0 * sm1((t - FLAKE_T[k]) / 0.75)
                if kap > 1e-3:
                    a, b_ = ROOF_SEGS[k]; sg = 1.0 if k % 2 else -1.0; xh = a if k % 2 else b_
                    zb = Z_S + float(lift(np.array([(a + b_) / 2]), tt)[0]) - 0.002
                    s_ = np.abs(Xn - xh); h = Zn - zb; rho = 1.0 / kap; phi = s_ * kap; rr = rho - h
                    Xn = xh + sg * rr * np.sin(phi); Zn = zb + rho - rr * np.cos(phi)
            set_verts(o, np.stack([Xn, Rv[:, 1], Zn], 1))
            o.matrix_world = flake_tf(k, t) if (k in FLAKE_T and t >= FLAKE_T[k]) else Matrix.Identity(4)
            o.hide_render = k in FLAKE_T and t > FLAKE_T[k] + 2.0
    for o in ROOF_WHOLE:
        o.hide_render = t >= T_SPLIT
        if t < T_SPLIT:
            Rv = REST[o.name]; Xn, Zn = roof_xz(Rv[:, 0], Rv[:, 2], t); set_verts(o, np.stack([Xn, Rv[:, 1], Zn], 1))
    for (_, c, u) in ROOF:
        if t < T_SPLIT: c.hide_render = u.hide_render = True
    for mn in ("corneum", "skin_top"):
        nt = bpy.data.materials[mn].node_tree
        for n in nt.nodes:
            if n.name == "DRY": n.outputs[0].default_value = DRY_t(t)
            if n.name == "CRACK": n.outputs[0].default_value = CRACK_t(t)
    # pele nova (cresce no fundo)
    Rv = REST["nova"]; nf = N_t(t) / NT0
    set_verts(NOVA, np.stack([Rv[:, 0], Rv[:, 1], Z_S + (Rv[:, 2] - Z_S) * max(nf, 0.0)], 1)); NOVA.hide_render = nf < 0.03
    # meia e tênis por cima (dobram sobre a bolha)
    sx = shoe_dx(t); su = shoe_up(t)
    for o in (SOCK, SHOE):
        Rv = REST[o.name]; Xw = Rv[:, 0] + sx
        Xr = np.linspace(-XB, XB, 900); Xrw = Xr + shear_t(t) * taper(Xr); Zr = lift(Xr, t)   # o tênis segue o relevo, não o afinamento
        lz = np.interp(Xw, Xrw, Zr - 0.0)
        set_verts(o, np.stack([Xw, Rv[:, 1], Rv[:, 2] + lz + su], 1))
    # líquido no vão
    G = G_t(t); fl = fill_t(t)
    if G * fl > 0.002 and t > 13.9:
        FLUID.hide_render = False
        Xr = np.linspace(-0.75, 0.75, 1200); Xrw, Zb = roof_xz(Xr, np.full_like(Xr, Z_S), t)
        xs = np.linspace(-0.7, 0.7, NFX); top = np.interp(xs, Xrw, Zb) - 0.0015
        bot = Z_S + N_t(t) * plat(xs) + 0.0012; top = bot + np.maximum(top - bot, 0.0) * fl
        V = np.zeros((NFX * 4, 3))
        for j, y in enumerate(FYS):
            V[j * NFX:(j + 1) * NFX] = np.stack([xs, np.full(NFX, y), top], 1)
            V[2 * NFX + j * NFX: 2 * NFX + (j + 1) * NFX] = np.stack([xs, np.full(NFX, y), bot], 1)
        set_verts(FLUID, V)
    else:
        FLUID.hide_render = True
    # ligações: esticam com o teto e soltam uma a uma (recuo com balanço amortecido)
    V = []; Fc = []
    Xa = LX; Xrw, Zr = roof_xz(Xa, np.full_like(Xa, Z_S), t)
    for i in range(len(LX)):
        if t < 8.6 or t > 14.6: break
        pf = Vector((LX[i], LY[i], Z_S)); pr = Vector((Xrw[i], LY[i], Zr[i]))
        if (pr - pf).length < 0.006 and t < LTS[i]: continue
        if t < LTS[i]:
            segs = [[pf, pf.lerp(pr, 0.5), pr]]; rads = [0.0052]
        else:
            dt = t - LTS[i]; fr = 0.32 + 0.18 * math.exp(-dt / 0.14) * math.cos(dt * 38)
            d = (pr - pf); L = max(d.length, 0.02); dn = d.normalized() if d.length > 1e-6 else Vector((0, 0, 1))
            sw = Vector((0.006 * math.sin(dt * 31) * math.exp(-dt / 0.2), 0, 0))
            segs = [[pf, pf + dn * L * fr * 0.5 + sw, pf + dn * L * fr + sw], [pr, pr - dn * L * fr * 0.5 - sw, pr - dn * L * fr - sw]]
            rads = [0.0052, 0.0052]
            shrink = 1.0 - 0.6 * ramp_t(t, LTS[i] + 0.4, LTS[i] + 1.2)
            rads = [r * shrink for r in rads]
        for s, r in zip(segs, rads):
            Vt, Ft = tube_mesh([[tuple(p) for p in s]], [r], 6)
            o = len(V); V += Vt; Fc += [tuple(o + q for q in f) for f in Ft]
    me = LINKS.data; me.clear_geometry()
    if V: me.from_pydata(V, [], Fc); me.shade_smooth()
    me.update()
    # gotas: sobem dos vasinhos até o vão (cena 5) e voltam (cena 8)
    for d in DROPS:
        u = (t - d["t0"]) / d["dur"]; o = d["ob"]
        if u < 0 or u > 1: o.hide_render = True; continue
        o.hide_render = False; e = sm1(u)
        zt = Z_S + N_t(t) * float(plat(np.array([d["x0"]]))[0]) + 0.02
        if d["up"]: z = d["z0"] + (zt - d["z0"]) * e; x = d["x0"] + d["dx"] * e; s = min(1.0, u / 0.15) * (1 - sm1((u - 0.8) / 0.2))
        else: z = zt + (d["z0"] - zt) * e; x = d["x0"] + d["dx"] * (1 - e); s = min(1.0, u / 0.2) * (1 - sm1((u - 0.85) / 0.15))
        o.location = (x, -0.006, z); o.scale = (d["r"] * s, d["r"] * s, d["r"] * s * 1.25)
    # divisão celular
    MBO.hide_render = not (21.9 < t < 29.6)
    for dv in DIV:
        u = (t - dv["td"]) / 0.9; e = sm1(u); gap = 0.034 * e
        zc = Z_S + N_t(t) * float(plat(np.array([dv["x"]]))[0]) + 0.005
        g = min(1.0, max(0.0, (t - 21.9) / 0.6))
        ca, sa = math.cos(dv["ang"]), math.sin(dv["ang"])
        for s_, el in zip((-1, 1), dv["e"]):
            el.co = (dv["x"] + s_ * gap * ca, -0.004, zc + s_ * gap * sa); el.radius = 0.034 * g * (1.0 - 0.18 * e)
    # luz: dia -> noite -> dia (o "um dia" da cena 7), sem escurecer de verdade
    ph = ramp_t(t, 22.3, 24.0) - ramp_t(t, 24.6, 26.3)
    KEY.data.color = tuple(np.array(L3((1.0, 0.96, 0.9))) * (1 - ph) + np.array(L3((0.62, 0.72, 1.0))) * ph)
    KEY.data.energy = KEY_E * (1 - 0.35 * ph); FILL.data.energy = FILL_E * (1 + 0.25 * ph)
    bg.inputs[0].default_value = (*(np.array(L3((0.93, 0.84, 0.82))) * (1 - ph) + np.array(L3((0.6, 0.66, 0.86))) * ph), 1)
    # câmera
    x, z, dist = catmull(t)
    loc = Vector((x, -dist, z + 0.12 * dist)); tgt = Vector((x + 0.35 * shear_t(t - 0.12), 0.0, z))
    CAM.location = loc; CAM.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    cd.dof.focus_distance = (tgt - loc).length; cd.dof.aperture_fstop = 4.0 + 1.2 * dist

# ================================================================ render
r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8; sc.cycles.transmission_bounces = 8; sc.cycles.volume_bounces = 1
r.resolution_x = WIDTH; r.resolution_y = int(WIDTH * 16 / 9) // 2 * 2; r.resolution_percentage = 100
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
r.image_settings.file_format = "JPEG"; r.image_settings.quality = 94
try: sc.cycles.device = "CPU"
except Exception: pass
update(10.0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "renders", "corte_bolha.blend"))
if FRAMES != "none":
    os.makedirs(OUT, exist_ok=True)
    if "-" in FRAMES:
        a, b_ = [int(v) for v in FRAMES.split("-")]; fl_ = list(range(a, b_ + 1, STEP))
    else: fl_ = [int(v) for v in FRAMES.split(",")]
    for f in fl_:
        p = os.path.join(OUT, "c_%04d.jpg" % f)
        if os.path.exists(p) and "-" in FRAMES: continue
        update((f - 1) / FPS); sc.frame_set(f); r.filepath = p; bpy.ops.render.render(write_still=True); print("RENDERED", f, flush=True)
