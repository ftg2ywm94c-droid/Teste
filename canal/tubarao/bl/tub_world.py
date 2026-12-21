# Tubarão — mundo único (exterior debaixo d'água + corte da perna), Blender 5.2.6 LTS, Cycles. 1 unidade = 1 cm.
# Coordenadas do tubarão: focinho em x=0 olhando -x, dorso +z. A perna atravessa a boca ao longo de y.
# O corte é uma superfície que acompanha a fileira de dentes da frente (x = x_row(y) - FACE_OFF): fica entre a câmera e os dentes,
# com fendas que se abrem exatamente onde cada dente passa (o tecido é empurrado para os lados, nada atravessa).
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import importlib, tub_shark as T; importlib.reload(T)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; COL = sc.collection
YB = 1.0
exec(open(os.path.join(HERE, "_lib_corte.py")).read())
RNG = np.random.RandomState(7)

def mk(name, V, F, mats, merge=0.0, smooth=True, coll=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update()
    if merge > 0:
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=merge); bm.to_mesh(me); bm.free()
    if smooth: me.shade_smooth()
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(bpy.data.materials[m])
    ob = bpy.data.objects.new(name, me); (coll or COL).objects.link(ob); return ob
def set_attr(ob, name, vals, kind="FLOAT"):
    me = ob.data
    if name in me.attributes: me.attributes.remove(me.attributes[name])
    a = me.attributes.new(name, kind, "POINT")
    a.data.foreach_set("value" if kind == "FLOAT" else "vector", np.asarray(vals, np.float32).ravel())
def empty(name, parent=None):
    e = bpy.data.objects.new(name, None); COL.objects.link(e)
    if parent: e.parent = parent
    return e

FACE_OFF = 0.38
Y_CL = 8.0
FP = dict(au=T.X_AP, bu=0.0, al=T.X_AP + 0.8, bl=0.0, z0=-14.0, z1=-12.0)   # planos do corte (ajustados na pose da mordida)
def x_rowc(y): return T.x_row(np.minimum(np.abs(y), Y_CL)) - T.X_AP
def x_face(y, z=None):
    """Superfície do corte: segue a face de fora dos dentes de cima (metade de cima) e dos de baixo (metade de baixo)."""
    if z is None: z = FP["z1"] + 2
    w = np.clip((z - FP["z0"]) / (FP["z1"] - FP["z0"]), 0, 1); w = w * w * (3 - 2 * w)
    xu = FP["au"] + FP["bu"] * z; xl = FP["al"] + FP["bl"] * z
    return x_rowc(y) + w * xu + (1 - w) * xl

# ================================================================ materiais
def attr(nt, name):
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = name; return a
def geo(nt): return nt.nodes.new("ShaderNodeNewGeometry")
CUTCOL = (0.74, 0.46, 0.44)   # tecido cortado (por trás das cascas, quando a câmera vê o lado de dentro)
def cutsh(nt, out, b, bf, col=None, strength=0.25):
    """Lado de dentro de uma casca cortada: tecido plano com luz própria (lê como 'tampa' do corte, nunca preto)."""
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*L3(col or CUTCOL), 1); em.inputs[1].default_value = strength
    df = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = (*L3(col or CUTCOL), 1)
    ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(df.outputs[0], ad.inputs[1])
    mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(bf, mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(ad.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])

def mat_shark():
    m, nt, out = node_mat("shark_skin"); co, rv = rest(nt)
    cs = attr(nt, "cs").outputs["Fac"]                 # 0 dorso escuro, 1 ventre branco
    n1 = noise(nt, co, 0.045, 5, 0.6)
    edge = maprange(nt, math_(nt, "ADD", cs, math_(nt, "MULTIPLY", math_(nt, "SUBTRACT", n1.outputs["Fac"], 0.5), 0.55)), 0.42, 0.58)
    dark = ramp(nt, noise(nt, co, 0.6, 6, 0.55).outputs["Fac"], [(0.0, (0.25, 0.28, 0.31)), (0.5, (0.33, 0.37, 0.41)), (1.0, (0.40, 0.44, 0.48))])
    light = ramp(nt, noise(nt, co, 0.5, 6, 0.62).outputs["Fac"], [(0.0, (0.66, 0.67, 0.67)), (0.45, (0.80, 0.80, 0.78)), (1.0, (0.90, 0.90, 0.88))])
    col = mixc(nt, edge, dark, light)
    # ampolas de Lorenzini (poros escuros no focinho) e cicatrizes claras finas
    sx = sep(nt, rv)
    snout = maprange(nt, sx[0], 34, 14, 0, 1)
    vp = voro(nt, co, 2.4, "F1", 1.0)
    pores = math_(nt, "MULTIPLY", maprange(nt, vp.outputs["Distance"], 0.10, 0.05, 0, 1), snout)
    col = mixc(nt, math_(nt, "MULTIPLY", pores, 0.85), col, (0.05, 0.05, 0.06))
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 0.09; wv.inputs["Distortion"].default_value = 9; wv.inputs["Detail"].default_value = 3
    nt.links.new(co, wv.inputs["Vector"])
    scar = math_(nt, "MULTIPLY", maprange(nt, wv.outputs["Fac"], 0.993, 1.0, 0, 1), math_(nt, "SUBTRACT", 1.0, cs))
    col = mixc(nt, math_(nt, "MULTIPLY", scar, 0.0), col, (0.62, 0.62, 0.6))
    gill = attr(nt, "gill").outputs["Fac"]
    col = mixc(nt, math_(nt, "MINIMUM", gill, 1.0), col, (0.06, 0.06, 0.07))
    # dentículos: bump muito fino + rugosidade variável
    dv = voro(nt, co, 9.0, "DISTANCE_TO_EDGE", 0.8)
    h = math_(nt, "ADD", maprange(nt, dv.outputs["Distance"], 0.0, 0.12, 0, 1), math_(nt, "MULTIPLY", gill, -2.0))
    b = P(nt, **{"Roughness": 0.42, "Specular IOR Level": 0.55, "Coat Weight": 0.25, "Coat Roughness": 0.3, "Sheen Weight": 0.15})
    rr = maprange(nt, noise(nt, co, 0.3, 3, 0.5).outputs["Fac"], 0.3, 0.7, 0.34, 0.5); nt.links.new(rr, b.inputs["Roughness"])
    # lado de dentro (casca cortada) = tecido
    bf = geo(nt).outputs["Backfacing"]
    finish(nt, out, b, col, h, 0.12, 0.02)
    cutsh(nt, out, b, bf)
def mat_mouth():
    m, nt, out = node_mat("mouth"); co, rv = rest(nt)
    n = noise(nt, co, 1.2, 6, 0.6)
    col = ramp(nt, n.outputs["Fac"], [(0.0, (0.55, 0.22, 0.24)), (0.5, (0.72, 0.36, 0.37)), (1.0, (0.80, 0.48, 0.47))])
    b = P(nt, **{"Roughness": 0.22, "Subsurface Weight": 0.5, "Subsurface Radius": (1.0, 0.35, 0.25), "Subsurface Scale": 0.25, "Coat Weight": 0.7, "Coat Roughness": 0.08})
    finish(nt, out, b, col, noise(nt, co, 6, 4, 0.6).outputs["Fac"], 0.15, 0.05)
def mat_gum():
    m, nt, out = node_mat("gum"); co, rv = rest(nt)
    n = noise(nt, co, 2.2, 6, 0.6)
    col = ramp(nt, n.outputs["Fac"], [(0.0, (0.70, 0.36, 0.38)), (1.0, (0.86, 0.52, 0.52))])
    b = P(nt, **{"Roughness": 0.2, "Subsurface Weight": 0.6, "Subsurface Radius": (1.0, 0.4, 0.3), "Subsurface Scale": 0.2, "Coat Weight": 0.8, "Coat Roughness": 0.06})
    finish(nt, out, b, col, noise(nt, co, 8, 4, 0.6).outputs["Fac"], 0.1, 0.03)
    # modo "raio-X" (cena 8): mistura com vidro rosado controlada pelo valor gum_glass
    gv = value(nt, "gum_glass", 0.0)
    gl = nt.nodes.new("ShaderNodeBsdfPrincipled"); gl.inputs["Base Color"].default_value = (*L3((0.95, 0.72, 0.72)), 1)
    gl.inputs["Transmission Weight"].default_value = 1.0; gl.inputs["Roughness"].default_value = 0.12; gl.inputs["IOR"].default_value = 1.33
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (*L3((1.0, 0.8, 0.8)), 1)
    mx0 = nt.nodes.new("ShaderNodeMixShader"); mx0.inputs[0].default_value = 0.55; nt.links.new(gl.outputs[0], mx0.inputs[1]); nt.links.new(tr.outputs[0], mx0.inputs[2])
    mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(gv, mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(mx0.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
def mat_tooth():
    m, nt, out = node_mat("tooth"); co, rv = rest(nt)
    v = sep(nt, attr(nt, "uv2").outputs["Vector"])
    col = ramp(nt, v[1], [(0.0, (0.74, 0.66, 0.52)), (0.07, (0.90, 0.86, 0.76)), (0.6, (0.95, 0.93, 0.87)), (1.0, (0.97, 0.96, 0.92))])
    n = noise(nt, co, 9, 5, 0.6)
    col = mixc(nt, 0.10, col, n.outputs["Color"], "OVERLAY")
    edge = maprange(nt, v[0], 0.78, 1.0, 0, 1)
    col = mixc(nt, math_(nt, "MULTIPLY", edge, 0.55), col, (0.72, 0.76, 0.78))
    b = P(nt, **{"Roughness": 0.18, "Subsurface Weight": 0.3, "Subsurface Radius": (1.0, 0.9, 0.75), "Subsurface Scale": 0.18,
                 "Coat Weight": 0.75, "Coat Roughness": 0.06, "Transmission Weight": 0.08, "Specular IOR Level": 0.6})
    # estrias finas do esmalte
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"; wv.inputs["Scale"].default_value = 18; wv.inputs["Distortion"].default_value = 2
    nt.links.new(co, wv.inputs["Vector"])
    finish(nt, out, b, col, n.outputs["Fac"], 0.14, 0.012)
def mat_eye():
    m, nt, out = node_mat("eye")
    g = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    s = sep(nt, g)
    f = maprange(nt, s[1], -0.25, 0.25, 0, 1)                    # +y local = frente (córnea preta), -y = parte de trás branca
    col = mixc(nt, f, (0.80, 0.80, 0.78), (0.015, 0.015, 0.018))
    b = P(nt, **{"Roughness": 0.05, "Coat Weight": 1.0, "Coat Roughness": 0.02, "Specular IOR Level": 0.8})
    finish(nt, out, b, col, None)

def mat_leg_skin():
    m, nt, out = node_mat("leg_skin"); co, rv = rest(nt)
    vp = voro(nt, co, 22.0); pm = ramp(nt, vp.outputs["Distance"], [(0.0, (0.70, 0.52, 0.44)), (0.06, (1, 1, 1))])
    vc = voro(nt, co, 9.0, "DISTANCE_TO_EDGE", 1.0); crs = ramp(nt, vc.outputs["Distance"], [(0.0, (0.975, 0.95, 0.93)), (0.014, (1, 1, 1))])
    tone = ramp(nt, noise(nt, co, 0.35, 5, 0.55).outputs["Fac"], [(0.0, (0.62, 0.46, 0.40)), (0.45, (0.72, 0.56, 0.49)), (0.7, (0.76, 0.55, 0.50)), (1.0, (0.78, 0.63, 0.55))])
    col = mixc(nt, 1.0, mixc(nt, 0.55, tone, pm, "MULTIPLY"), crs, "MULTIPLY")
    wound = attr(nt, "wound").outputs["Fac"]
    col = mixc(nt, math_(nt, "MINIMUM", wound, 1.0), col, (0.55, 0.05, 0.05))
    b = P(nt, **{"Roughness": 0.55, "Subsurface Weight": 0.7, "Subsurface Radius": (1.0, 0.42, 0.25), "Subsurface Scale": 0.25, "Coat Weight": 0.06, "Coat Roughness": 0.4, "Sheen Weight": 0.2})
    bf = geo(nt).outputs["Backfacing"]
    rr = mixc(nt, wound, (0.55, 0.55, 0.55), (0.15, 0.15, 0.15)); nt.links.new(rr, b.inputs["Roughness"])
    finish(nt, out, b, col, math_(nt, "ADD", vp.outputs["Distance"], math_(nt, "MULTIPLY", vc.outputs["Distance"], 0.8)), 0.12, 0.006)
    cutsh(nt, out, b, bf, (0.55, 0.08, 0.08), 0.35)

def mat_face():
    """Face do corte: camadas por profundidade (atributos dt = distância do topo, db = distância do fundo, em cm)."""
    m, nt, out = node_mat("leg_face"); co, rv = rest(nt)
    dt = attr(nt, "dt").outputs["Fac"]; db = attr(nt, "db").outputs["Fac"]; wnd = attr(nt, "wound").outputs["Fac"]
    def band(v, a, b, soft=0.015):
        return math_(nt, "MULTIPLY", maprange(nt, v, a - soft, a + soft), maprange(nt, v, b + soft, b - soft))
    # tecidos (cores fixas do storyboard)
    nfat = voro(nt, co, 3.4, "DISTANCE_TO_EDGE", 0.9)
    fat = ramp(nt, nfat.outputs["Distance"], [(0.0, (0.86, 0.68, 0.30)), (0.05, (0.97, 0.86, 0.45)), (1.0, (0.99, 0.90, 0.52))])
    wvm = nt.nodes.new("ShaderNodeTexWave"); wvm.bands_direction = "Y"; wvm.inputs["Scale"].default_value = 0.9; wvm.inputs["Distortion"].default_value = 4; wvm.inputs["Detail"].default_value = 8
    mpm = nt.nodes.new("ShaderNodeMapping"); mpm.inputs["Scale"].default_value = (1, 0.08, 6.0); nt.links.new(co, mpm.inputs["Vector"]); nt.links.new(mpm.outputs[0], wvm.inputs["Vector"])
    muscle = ramp(nt, wvm.outputs["Fac"], [(0.0, (0.55, 0.08, 0.09)), (0.5, (0.74, 0.17, 0.16)), (1.0, (0.62, 0.11, 0.11))])
    fas = math_(nt, "ADD", band(db, 1.30, 1.36), band(dt, 3.0, 3.07))
    nbone = noise(nt, co, 7, 6, 0.65); vbone = voro(nt, co, 9, "F1", 1.0)
    cort = ramp(nt, nbone.outputs["Fac"], [(0.0, (0.88, 0.84, 0.72)), (1.0, (0.96, 0.93, 0.84))])
    cort = mixc(nt, maprange(nt, vbone.outputs["Distance"], 0.08, 0.02, 0, 0.45), cort, (0.72, 0.62, 0.48))
    vsp = voro(nt, co, 6.0, "DISTANCE_TO_EDGE", 1.0)
    marrow = ramp(nt, vsp.outputs["Distance"], [(0.0, (0.86, 0.80, 0.68)), (0.06, (0.78, 0.58, 0.48)), (1.0, (0.72, 0.50, 0.42))])
    derm = (0.88, 0.56, 0.52); epi = (0.76, 0.52, 0.42)
    lumen = (0.86, 0.03, 0.03); wall = (0.94, 0.70, 0.64); nerve = (0.96, 0.84, 0.42); vein = (0.36, 0.10, 0.20)
    col = muscle
    col = mixc(nt, math_(nt, "MULTIPLY", fas, 0.8), col, (0.86, 0.80, 0.76))
    # baixo (panturrilha)
    col = mixc(nt, band(db, 0.22, 1.30), col, fat)
    col = mixc(nt, band(db, 0.05, 0.22), col, derm)
    col = mixc(nt, band(db, -0.5, 0.05), col, epi)
    col = mixc(nt, band(db, 2.92, 3.52), col, wall)
    col = mixc(nt, band(db, 3.00, 3.44), col, lumen)
    col = mixc(nt, band(db, 3.55, 3.68), col, nerve)
    col = mixc(nt, band(db, 3.72, 4.10), col, vein)
    # cima (canela): pele fina, gordura, tíbia (cortical + medula)
    col = mixc(nt, band(dt, 0.60, 2.95), col, cort)
    col = mixc(nt, band(dt, 1.08, 2.50, 0.05), col, marrow)
    col = mixc(nt, band(dt, 0.22, 0.60), col, fat)
    col = mixc(nt, band(dt, 0.05, 0.22), col, derm)
    col = mixc(nt, band(dt, -0.5, 0.05), col, epi)
    # sangue na ferida
    col = mixc(nt, math_(nt, "MINIMUM", wnd, 1.0), col, (0.52, 0.0, 0.01))
    b = P(nt, **{"Roughness": 0.3, "Subsurface Weight": 0.35, "Subsurface Radius": (1.0, 0.4, 0.3), "Subsurface Scale": 0.08, "Coat Weight": 0.12, "Coat Roughness": 0.3})
    rr = maprange(nt, wnd, 0, 1, 0.32, 0.2); nt.links.new(rr, b.inputs["Roughness"])
    hgt = math_(nt, "ADD", math_(nt, "MULTIPLY", wvm.outputs["Fac"], 0.4), math_(nt, "MULTIPLY", nfat.outputs["Distance"], 2.0))
    finish(nt, out, b, col, hgt, 0.18, 0.02)

for f in (mat_shark, mat_mouth, mat_gum, mat_tooth, mat_eye, mat_leg_skin, mat_face): f()
simple("hair", (0.18, 0.12, 0.08), 0.4, 0.0, coat=0.0)

# ================================================================ tubarão
SH = empty("SHARK")                       # transformação global do tubarão (nado, recuo)
HEAD = empty("HEAD", SH)                  # tranco/balanço da cabeça
UJ = empty("UJ", HEAD)                    # maxila (protrusão)
LJ = empty("LJ", HEAD)                    # mandíbula (abre no pivô)
HINGE = Vector((T.X_S1, 0.0, float(T.z_mouth(T.X_S1))))

def cs_loft(V):
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    zc = T.ZC(x); ht = np.maximum(T.HT(x), 1e-3); hb = np.maximum(T.HB(x), 1e-3)
    r = (z - zc) / np.where(z > zc, ht, hb)
    wav = 0.12 * np.sin(x * 0.11 + 1.0) + 0.06 * np.sin(x * 0.37)
    return np.clip(0.5 - (r - (-0.05 + wav)) * 4.0, 0, 1)
V0, F0, PAL, XS, NC, NA = T.upper_loft()
def lap_smooth(V, F, w, it=8, fac=0.5):
    """Suaviza a casca (tira a quina de sombreado no 'equador' da seção) sem mexer na boca/brânquias (peso w=0)."""
    n = len(V); I = []; J = []
    for f in F:
        k = len(f)
        for a in range(k): I.append(f[a]); J.append(f[(a + 1) % k]); I.append(f[(a + 1) % k]); J.append(f[a])
    I = np.array(I); J = np.array(J); deg = np.bincount(I, minlength=n).astype(float)
    V = V.copy()
    for _ in range(it):
        S = np.zeros_like(V)
        for c in range(3): S[:, c] = np.bincount(I, weights=V[J, c], minlength=n)
        avg = S / np.maximum(deg, 1)[:, None]
        V += (fac * w)[:, None] * (avg - V)
    return V
def smooth_w(V, pal):
    x, z = V[:, 0], V[:, 2]
    zm = T.z_mouth(np.clip(x, 0, T.X_S1))
    near = np.clip((np.abs(z - zm) - 1.2) / 2.0, 0, 1)
    mouthzone = np.where(x < T.X_S1 + 14, near, 1.0)
    w = mouthzone * (1 - np.clip(pal, 0, 1))
    w *= np.where((x > 68) & (x < 116), 0.0, 1.0)            # brânquias
    w *= np.where(x < 1.0, 0.0, 1.0)
    return w
def weld(ob, Vorig, vals):
    """Funde vértices repetidos (pontas degeneradas do loft -> quina de sombreado) e devolve posições + valores transferidos."""
    from mathutils import kdtree
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5); bm.to_mesh(ob.data); bm.free(); ob.data.update()
    V = np.array([v.co[:] for v in ob.data.vertices])
    kd = kdtree.KDTree(len(Vorig))
    for i, v in enumerate(Vorig): kd.insert(v, i)
    kd.balance(); idx = np.array([kd.find(v)[1] for v in V])
    F = [tuple(p.vertices) for p in ob.data.polygons]
    return V, F, [a[idx] for a in vals]
V0 = T.sculpt_upper(V0)
upper = mk("shark_upper", V0, F0, ["shark_skin", "mouth"], coll=None); upper.parent = HEAD
upper.data.polygons.foreach_set("material_index", np.array([1 if PAL[list(f)].mean() > 0.5 else 0 for f in F0], np.int32))
V0, F0, (PAL,) = weld(upper, V0, [PAL])
V0 = lap_smooth(V0, F0, smooth_w(V0, PAL), it=4)
upper.data.vertices.foreach_set("co", V0.astype(np.float32).ravel()); upper.data.update()
UP_REST = V0.copy()
set_attr(upper, "rest", V0, "FLOAT_VECTOR"); set_attr(upper, "cs", cs_loft(V0))
# fendas: atributo para escurecer
def gill_w(V):
    x, y, z = V[:, 0], V[:, 1], V[:, 2]; g = np.zeros(len(V))
    for i, gx in enumerate(T.GILL_X):
        zc = T.ZC(gx); hh = (0.55 + 0.06 * i) * T.HT(gx); zr = z - zc; xl = gx + 0.12 * zr
        inside = (zr > -0.62 * T.HB(gx)) & (zr < hh * 0.62)
        g = np.maximum(g, np.exp(-((x - xl) / 0.3) ** 2) * inside * (np.abs(y) > 0.5 * T.W(gx)))
    return g
set_attr(upper, "gill", gill_w(V0))
VJ, FJ, AJ = T.lower_jaw()
FJ = [f[::-1] for f in FJ]
jaw = mk("shark_jaw", VJ, FJ, ["shark_skin", "mouth"]); jaw.parent = LJ
jaw.data.polygons.foreach_set("material_index", np.array([1 if AJ[list(f)].mean() > 0.5 else 0 for f in FJ], np.int32))
VJ, FJ, (AJ,) = weld(jaw, VJ, [np.asarray(AJ, float)])
VJ = lap_smooth(VJ, FJ, smooth_w(VJ, AJ), it=4)
jaw.data.vertices.foreach_set("co", VJ.astype(np.float32).ravel()); jaw.data.update()
set_attr(jaw, "rest", VJ, "FLOAT_VECTOR"); set_attr(jaw, "cs", np.clip((VJ[:, 2] - (T.z_mouth(np.minimum(VJ[:, 0], T.X_S1)) - 2.0)) * -0.6 + 0.5, 0, 1) * 0 + 1.0)
set_attr(jaw, "gill", np.zeros(len(VJ)))
FINOBS = []
for fk in T.FINS:
    Vf, Ff = T.make_fin(fk); ob = mk("fin_" + fk, Vf, Ff, ["shark_skin"]); ob.parent = SH
    set_attr(ob, "rest", Vf, "FLOAT_VECTOR")
    if fk.startswith("pec"):
        csf = np.zeros(len(Vf)); csf[1::2] = 1.0      # de cima escuro, de baixo branco
        # ponta escura embaixo
        tipd = np.linalg.norm(Vf - Vf[0], axis=1); csf[1::2] *= np.clip((70 - tipd[1::2]) / 15, 0, 1)
    else:
        csf = np.zeros(len(Vf))
    set_attr(ob, "cs", csf); set_attr(ob, "gill", np.zeros(len(Vf)))
    FINOBS.append((ob, Vf.copy()))
EYES = []
for sd in (1, -1):
    me = bpy.data.meshes.new("eye"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.55); bm.to_mesh(me); bm.free(); me.shade_smooth()
    me.materials.append(bpy.data.materials["eye"]); e = bpy.data.objects.new("eye", me); COL.objects.link(e); e.parent = HEAD
    p = T.eye_pos(sd) - Vector((0, sd * 0.85, 0))
    # +y local do olho aponta para fora
    e.matrix_basis = Matrix.Translation(p) @ (Matrix.Rotation(math.pi, 4, "Z") if sd < 0 else Matrix())
    EYES.append((e, p, sd))

# ---- dentes e gengivas
TEETH = []   # dicts
def build_row(lower):
    pts = T.row_points(14, inset=0.75 if lower else 0.0, lower=lower)
    for (p, t, n, size, k, side) in pts:
        Hc = (3.75 if not lower else 3.35) * size; Wb = (1.6 if not lower else 0.98) * size; Th = 0.62 * size
        hero = abs(p.y) < 8.5
        Vt, Ft, UV = T.tooth_mesh(Hc, Wb, Th, lower=lower, seed=k * 2 + (side > 0) + (100 if lower else 0),
                                  nv=230 if hero else 70, nu=12 if hero else 6, serr=True)
        xe = min(max(p.x, T.X_AP + 0.01), T.X_S1)
        if lower:
            z0 = float(T.z_mouth(xe)) + 0.2 - 0.25
        else:
            z0 = float(T.z_mouth(xe)) + 0.55
        zax = Vector((0, 0, 1)) if lower else Vector((0, 0, -1))
        # leve inclinação para dentro (os dentes de cima apontam um pouco para trás/dentro)
        zax = (zax - n * (0.12 if not lower else 0.2)).normalized()
        xax = t.normalized(); yax = zax.cross(xax).normalized()
        if yax.dot(n) < 0: yax = -yax; xax = -xax
        M = Matrix((xax, yax, zax)).transposed().to_4x4(); M.translation = Vector((p.x, p.y, z0))
        ob = mk(f"tooth_{'L' if lower else 'U'}{k}{'r' if side < 0 else 'l'}", Vt, Ft, ["tooth"], merge=2e-4)
        set_attr(ob, "rest", np.array([v.co[:] for v in ob.data.vertices]), "FLOAT_VECTOR")
        uv2 = np.zeros((len(ob.data.vertices), 3)); cz = np.array([v.co[:] for v in ob.data.vertices]); uv2[:, 1] = cz[:, 2] / Hc
        vv = np.clip(cz[:, 2] / Hc, 0, 1); hwv = np.maximum(Wb * (1 - vv) ** (1.25 if lower else 0.93), 1e-3); uv2[:, 0] = np.clip(np.abs(cz[:, 0]) / hwv, 0, 1)
        set_attr(ob, "uv2", uv2, "FLOAT_VECTOR")
        ob.parent = LJ if lower else UJ; ob.matrix_basis = M
        TEETH.append(dict(ob=ob, lower=lower, k=k, side=side, Hc=Hc, Wb=Wb, Th=Th, M0=M.copy(), y=p.y, x=p.x, hero=hero, n=n.copy(), t=t.copy(), reserve=False))
        # dente de reserva (fileira de trás, deitado para dentro, coberto pela gengiva)
        Vr, Fr, _ = T.tooth_mesh(Hc * 0.93, Wb * 0.93, Th * 0.93, lower=lower, seed=k * 3 + 50 + (side > 0), nv=90 if hero else 40, nu=6 if hero else 4, serr=True)
        obr = mk(ob.name + "_res", Vr, Fr, ["tooth"], merge=2e-4)
        set_attr(obr, "rest", np.array([v.co[:] for v in obr.data.vertices]), "FLOAT_VECTOR")
        uv2 = np.zeros((len(obr.data.vertices), 3)); uv2[:, 1] = np.array([v.co.z for v in obr.data.vertices]) / (Hc * 0.93); set_attr(obr, "uv2", uv2, "FLOAT_VECTOR")
        obr.parent = ob.parent
        TEETH.append(dict(ob=obr, lower=lower, k=k, side=side, Hc=Hc * 0.93, Wb=Wb * 0.93, Th=Th * 0.93, M0=M.copy(), y=p.y, x=p.x, hero=hero, n=n.copy(), t=t.copy(), reserve=True))
build_row(False); build_row(True)

def reserve_matrix(td, up=0.0):
    """Dente de reserva: deitado para dentro (gira em torno da tangente), abaixo da gengiva; up=1 o coloca no lugar do da frente."""
    M0 = td["M0"]; ax = M0.col[0].to_3d().normalized(); base = M0.translation.copy()
    inward = -td["n"]; zdir = M0.col[2].to_3d().normalized()
    ang = (1 - up) * math.radians(78)
    # gira o dente em torno do eixo tangente, puxando a ponta para dentro da boca
    sgn = 1.0
    R = Matrix.Rotation(sgn * ang, 4, ax)
    test = (R.to_3x3() @ zdir)
    if test.dot(inward) < 0: R = Matrix.Rotation(-ang, 4, ax)
    off = inward * (1 - up) * 1.25 - zdir * (1 - up) * 0.55
    M = Matrix.Translation(base + off) @ R @ Matrix.Translation(-base) @ M0
    return M
for td in TEETH:
    if td["reserve"]: td["ob"].matrix_basis = reserve_matrix(td, 0.0)

def gum_strip(lower):
    rows = [td for td in TEETH if td["lower"] == lower and not td["reserve"]]
    rows = sorted(rows, key=lambda d: d["y"])
    P_ = []
    for td in rows:
        M = td["M0"]; base = M.translation.copy(); zdir = M.col[2].to_3d().normalized()
        P_.append((base - zdir * 0.62 - td["n"] * 0.42, td["n"], zdir))
    # ring cross-section (achatado e largo para dentro, cobrindo a fileira de reserva)
    V = []; F = []; nseg = 18
    ys = np.array([p[0].y for p in P_])
    yy = np.linspace(ys.min() - 0.6, ys.max() + 0.6, 260)
    for i, y in enumerate(yy):
        j = np.clip(np.searchsorted(ys, y), 1, len(ys) - 1); a = (y - ys[j - 1]) / (ys[j] - ys[j - 1]); a = min(max(a, 0), 1)
        c = P_[j - 1][0].lerp(P_[j][0], a); n = P_[j - 1][1].lerp(P_[j][1], a).normalized(); zd = P_[j - 1][2].lerp(P_[j][2], a).normalized()
        for k in range(nseg):
            th = 2 * math.pi * k / nseg
            # largura para dentro (−n) maior que para fora
            rn = 1.25 if math.cos(th) > 0 else 1.9
            rz = 1.0 if math.sin(th) > 0 else 1.3
            q = c + n * rn * math.cos(th) + zd * rz * math.sin(th)
            V.append(tuple(q))
    for i in range(len(yy) - 1):
        for k in range(nseg):
            a0 = i * nseg + k; a1 = i * nseg + (k + 1) % nseg; F.append((a0, a1, a1 + nseg, a0 + nseg))
    F.append(tuple(range(nseg))[::-1]); o = (len(yy) - 1) * nseg; F.append(tuple(o + k for k in range(nseg)))
    ob = mk("gum_" + ("L" if lower else "U"), V, F, ["gum"]); ob.parent = LJ if lower else UJ
    set_attr(ob, "rest", np.array(V), "FLOAT_VECTOR"); return ob
GUM_U = gum_strip(False); GUM_L = gum_strip(True)

# ---- corte do tubarão na cena do corte (Geometry Nodes: apaga o que fica na frente da superfície do corte)
def cut_modifier(ob):
    ng = bpy.data.node_groups.get("cutfront")
    if ng is None:
        ng = bpy.data.node_groups.new("cutfront", "GeometryNodeTree")
        ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        N = ng.nodes; Lk = ng.links
        gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
        pos = N.new("GeometryNodeInputPosition")
        # posição no espaço do tubarão: o objeto pode estar aninhado -> usamos Object Info do SHARK com espaço relativo
        oi = N.new("GeometryNodeObjectInfo"); oi.transform_space = "RELATIVE"; oi.inputs["Object"].default_value = SH
        sp = N.new("ShaderNodeSeparateXYZ")
        # posição do vértice no mundo -> espaço do tubarão
        sw = N.new("GeometryNodeSelfObject")
        oi2 = N.new("GeometryNodeObjectInfo"); oi2.transform_space = "ORIGINAL"; Lk.new(sw.outputs[0], oi2.inputs["Object"])
        tw = N.new("FunctionNodeTransformPoint"); Lk.new(pos.outputs[0], tw.inputs["Vector"]); Lk.new(oi2.outputs["Transform"], tw.inputs["Transform"])
        inv = N.new("FunctionNodeInvertMatrix"); oi3 = N.new("GeometryNodeObjectInfo"); oi3.transform_space = "ORIGINAL"; oi3.inputs["Object"].default_value = SH
        Lk.new(oi3.outputs["Transform"], inv.inputs[0])
        ts = N.new("FunctionNodeTransformPoint"); Lk.new(tw.outputs[0], ts.inputs["Vector"]); Lk.new(inv.outputs[0], ts.inputs["Transform"])
        Lk.new(ts.outputs[0], sp.inputs[0])
        ay0 = N.new("ShaderNodeMath"); ay0.operation = "ABSOLUTE"; Lk.new(sp.outputs[1], ay0.inputs[0])
        ay = N.new("ShaderNodeMath"); ay.operation = "MINIMUM"; Lk.new(ay0.outputs[0], ay.inputs[0]); ay.inputs[1].default_value = Y_CL
        dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; Lk.new(ay.outputs[0], dv.inputs[0]); dv.inputs[1].default_value = T.Y_C
        pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; Lk.new(dv.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = T.P_U
        ma = N.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; Lk.new(pw.outputs[0], ma.inputs[0]); ma.inputs[1].default_value = T.D_U; ma.inputs[2].default_value = T.X_AP - FACE_OFF - 0.15
        lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; Lk.new(sp.outputs[0], lt.inputs[0]); Lk.new(ma.outputs[0], lt.inputs[1])
        onv = N.new("ShaderNodeValue"); onv.name = "onval"; onv.outputs[0].default_value = 0.0
        an = N.new("ShaderNodeMath"); an.operation = "MULTIPLY"; Lk.new(lt.outputs[0], an.inputs[0]); Lk.new(onv.outputs[0], an.inputs[1])
        dl = N.new("GeometryNodeDeleteGeometry"); dl.domain = "POINT"
        Lk.new(gi.outputs["Geometry"], dl.inputs["Geometry"]); Lk.new(an.outputs[0], dl.inputs["Selection"])
        Lk.new(dl.outputs[0], go.inputs[0])
    md = ob.modifiers.new("cut", "NODES"); md.node_group = ng
    return md
CUTMODS = []
for ob in [upper, jaw] + [o for o, _ in FINOBS]:
    CUTMODS.append(cut_modifier(ob))
def set_cut(on):
    bpy.data.node_groups["cutfront"].nodes["onval"].outputs[0].default_value = 1.0 if on else 0.0
    for md in CUTMODS: md.node_group = md.node_group
    for td in TEETH:
        pass

# ================================================================ perna (casca em duas metades + face do corte)
LEG_XC = T.X_AP + 0.05          # eixo da perna (x) logo na frente/na linha dos dentes
R_TOP, R_BOT, R_SIDE = 3.7, 4.5, 5.1
LEG_ZC = 0.0                    # definido depois pela pose da mordida
def leg_scale(y): return 1.0 + 0.004 * y - 0.00016 * y * y      # tornozelo (-y) mais fino, joelho (+y) mais grosso
def leg_pt(y, th, zc):
    """th: 0 = topo (+z), pi/2 = -x (frente, lado da câmera), pi = fundo."""
    s = leg_scale(y); c, sn = math.cos(th), math.sin(th)
    rz = R_TOP if c > 0 else R_BOT
    # superellipse suave (canela mais reta em cima)
    e = 2.25
    xx = -R_SIDE * s * np.sign(sn) * abs(sn) ** (2 / e)
    zz = rz * s * np.sign(c) * abs(c) ** (2 / e)
    return LEG_XC + xx, zc + zz
def th_seam(y, top=True, zc=None):
    """ângulo onde a casca cruza a superfície do corte (bisseção): topo em [-pi/2, pi/2], fundo em [pi/2, 3pi/2]."""
    zc = LEG_ZC if zc is None else zc
    lo, hi = (-1.2, 1.2) if top else (math.pi - 1.2, math.pi + 1.2)
    def f(th):
        xx, zz = leg_pt(y, th, zc); return xx - x_face(y, zz)
    # no topo, th>0 vai para -x (frente); x - xf diminui com th
    flo, fhi = f(lo), f(hi)
    for _ in range(50):
        m = 0.5 * (lo + hi); fm = f(m)
        if (fm > 0) == (flo > 0): lo, flo = m, fm
        else: hi, fhi = m, fm
    return 0.5 * (lo + hi)
LEG_Y = np.concatenate([np.linspace(-34, -16, 37)[:-1], np.linspace(-16, 16, 641), np.linspace(16, 34, 37)[1:]])
NTH = 150
def leg_half(front, zc):
    V = []
    for y in LEG_Y:
        a0 = th_seam(y, True, zc); a1 = th_seam(y, False, zc)
        if front: ths = np.linspace(a0, a1, NTH)                     # passa pelo lado -x (câmera)
        else: ths = np.linspace(a1, a0 + 2 * math.pi, NTH)          # passa pelo lado +x (dentro da boca)
        for th in ths:
            xx, zz = leg_pt(y, th, zc); V.append((xx, y, zz))
    V = np.array(V); F = []
    for i in range(len(LEG_Y) - 1):
        for j in range(NTH - 1):
            a = i * NTH + j; F.append((a, a + 1, a + 1 + NTH, a + NTH))
    if not front: F = [f[::-1] for f in F]
    else: F = [f[::-1] for f in F]
    return V, F

LEG = {}
def add_leg_hair(ob, n):
    """Pelos finos e curtos da canela (deitados na pele, direção variada)."""
    ob.data.materials.append(bpy.data.materials["hair"])
    md = ob.modifiers.new("hair", "PARTICLE_SYSTEM"); ps = md.particle_system.settings
    ps.type = "HAIR"; ps.count = n; ps.hair_length = 0.019; ps.use_advanced_hair = True
    k = 0.075; ps.normal_factor = 0.25 * k; ps.tangent_factor = 0.9 * k; ps.tangent_phase = 0.3; ps.factor_random = 0.45 * k
    ps.material_slot = "hair"; ps.root_radius = 0.009; ps.tip_radius = 0.002; ps.radius_scale = 1.0
    ps.render_type = "PATH"; ps.display_step = 3; ps.render_step = 3
    md.particle_system.seed = len(ob.name)
def build_leg(zc):
    global LEG_ZC
    LEG_ZC = zc
    for nm, fr in (("leg_front", True), ("leg_back", False)):
        V, F = leg_half(fr, zc)
        ob = mk(nm, V, F, ["leg_skin"]); set_attr(ob, "rest", V, "FLOAT_VECTOR"); set_attr(ob, "wound", np.zeros(len(V)))
        LEG[nm] = (ob, V.copy())
        add_leg_hair(ob, 22000 if fr else 6000)
    # normais: conferimos que apontam para fora
    # face do corte: tiras verticais separadas nas posições dos dentes da frente (fendas pré-cortadas)
    build_face(zc)
    # tampas nas pontas (fora do quadro)
FACE_TEETH = []
def build_face(zc):
    seams = sorted(set([round(td["y"], 4) for td in TEETH if not td["reserve"] and abs(td["y"]) < 7.2]))
    FACE_TEETH[:] = seams
    ylo, yhi = float(LEG_Y[0]) + 0.01, float(LEG_Y[-1]) - 0.01
    cuts = [ylo] + [s for s in seams] + [yhi]
    V = []; F = []; DT = []; DB = []; SIDE = []; SEAM = []
    NZ = 230
    for ci in range(len(cuts) - 1):
        a, b = cuts[ci], cuts[ci + 1]
        ny = max(4, int((b - a) / 0.05) + 1)
        ys = np.linspace(a, b, ny)
        o = len(V)
        for y in ys:
            zt = leg_pt(y, th_seam(y, True, zc), zc)[1]; zb = leg_pt(y, th_seam(y, False, zc), zc)[1]
            tt = np.linspace(0, 1, NZ)
            # mais resolução perto da pele (em cima e em baixo)
            tt = 0.5 - 0.5 * np.cos(np.pi * tt) * 0.35 - (tt - 0.5) * 0.65 * 0 + (tt - 0.5) * 0.65
            tt = np.clip(tt, 0, 1)
            for t in tt:
                z = zb + (zt - zb) * t
                V.append((float(x_face(y, z)), y, z)); DT.append(zt - z); DB.append(z - zb)
                SIDE.append(0.5 * (a + b))
        for i in range(ny - 1):
            for j in range(NZ - 1):
                p = o + i * NZ + j; F.append((p, p + NZ, p + NZ + 1, p + 1))
    V = np.array(V)
    ob = mk("leg_face", V, F, ["leg_face"], smooth=False)
    set_attr(ob, "rest", V, "FLOAT_VECTOR"); set_attr(ob, "dt", DT); set_attr(ob, "db", DB); set_attr(ob, "wound", np.zeros(len(V)))
    LEG["leg_face"] = (ob, V.copy(), np.array(DT), np.array(DB), np.array(SIDE))

# ================================================================ água, luz, câmera
wd = bpy.data.worlds.new("W"); sc.world = wd; wd.use_nodes = True; wn = wd.node_tree.nodes; wl = wd.node_tree.links
bg = wn["Background"]
gco = wn.new("ShaderNodeTexCoord"); sp_ = wn.new("ShaderNodeSeparateXYZ"); wl.new(gco.outputs["Generated"], sp_.inputs[0])
wr = wn.new("ShaderNodeValToRGB"); e_ = wr.color_ramp.elements
e_[0].position = 0.25; e_[0].color = (*L3((0.06, 0.24, 0.30)), 1); e_[1].position = 0.78; e_[1].color = (*L3((0.62, 0.86, 0.90)), 1)
x_ = e_.new(0.55); x_.color = (*L3((0.18, 0.50, 0.58)), 1)
wl.new(sp_.outputs[2], wr.inputs[0])
# Generated no mundo = direção normalizada (0..1). z alto = superfície clara
wl.new(wr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.6
# volume da água (homogêneo, barato): névoa azul-esverdeada e profundidade
bpy.ops.mesh.primitive_cube_add(size=1); WATER = bpy.context.object; WATER.name = "water"; WATER.scale = (2600, 2600, 2600)
mw, ntw, outw = node_mat("water")
pv = ntw.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (*L3((0.55, 0.85, 0.88)), 1)
pv.inputs["Density"].default_value = 0.0035; pv.inputs["Absorption Color"].default_value = (*L3((0.70, 0.92, 0.95)), 1); pv.inputs["Anisotropy"].default_value = 0.6
ntw.links.new(pv.outputs[0], outw.inputs["Volume"]); WATER.data.materials.append(mw)
WATER.visible_shadow = True

def light(kind, name, loc, tgt, energy, col, size=1.0):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = L3(col)
    if kind == "AREA": ld.size = size
    if kind == "SUN": ld.angle = math.radians(size)
    o = bpy.data.objects.new(name, ld); COL.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
SUN = light("SUN", "sun", (0, -30, 300), (20, 0, 0), 4.2, (1.0, 0.97, 0.9), 4.0)
FILLB = light("AREA", "fill_below", (10, -60, -120), (20, 0, -12), 160000, (0.55, 0.82, 0.9), 220)
RIM = light("AREA", "rim", (80, 90, 40), (20, 0, -12), 90000, (0.8, 0.95, 1.0), 120)
KEY = light("AREA", "key", (-90, -110, 50), (20, 0, -12), 140000, (1.0, 0.97, 0.92), 140)
INSIDE = light("AREA", "inside", (-40, 0, -14), (19, 0, -14), 0, (1.0, 0.95, 0.9), 30)

cd = bpy.data.cameras.new("Cam"); cd.lens = 50; cd.clip_start = 0.5; cd.clip_end = 6000
CAM = bpy.data.objects.new("Cam", cd); COL.objects.link(CAM); sc.camera = CAM
cd.dof.use_dof = False
def look(loc, tgt, lens=50, roll=0.0, focus=None, fstop=None):
    loc = Vector(loc); tgt = Vector(tgt)
    CAM.location = loc; q = (tgt - loc).to_track_quat("-Z", "Y"); CAM.rotation_euler = (q @ Euler((0, 0, roll)).to_quaternion()).to_euler(); cd.lens = lens
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.dof.focus_distance = (Vector(focus) - loc).length if focus is not None else (tgt - loc).length
    else: cd.dof.use_dof = False

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 16; sc.cycles.volume_bounces = 1; sc.cycles.adaptive_threshold = 0.05
sc.cycles.volume_step_rate = 4.0
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = 0.0
