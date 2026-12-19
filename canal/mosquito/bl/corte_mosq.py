# Mosquito - mundo do corte transversal da pele (cenas 3 a 7), Blender 5.2, Cycles.
# Escala real: 1 unidade = 1 mm. Plano do corte em y = 0 (câmera em -y olhando +y), pele em y >= 0, profundidade = -z.
# O mosquito (modelo mosq_model) fica atrás do plano, pousado na pele; a tromba desce até o plano do corte.
# O feixe de seis agulhas entra na pele e fica deitado na face cortada (meio exposto), como num corte de livro.
# Uso: blender -b -P corte_mosq.py -- <saida> <amostras> <largura> <quadro:S3|S4|S5|S6|S7> [mais quadros separados por vírgula]
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "tf/corte"
SAMPLES = int(argv[1]) if len(argv) > 1 else 16
WIDTH = int(argv[2]) if len(argv) > 2 else 360
SHOTS = (argv[3] if len(argv) > 3 else "S3,S4").split(",")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; COL = sc.collection
R = random.Random(11)
XB, YB = 2.6, 2.2
exec(open(os.path.join(HERE, "_lib_corte.py")).read())
import mosq_model as MM

# ================================================================ camadas da pele do antebraço (mm)
Z_C = -0.018                  # fundo da camada córnea (fina no antebraço)
Z_B = -0.085                  # junção epiderme/derme (média)
Z_D = -1.1                    # fundo da derme
def zsurf(x): return 0.0025 * np.sin(x * 37 + 0.4) * np.sin(x * 9.1) + 0.001 * np.sin(x * 113)
def junc(x): return Z_B + 0.016 * np.sin(x * 2 * math.pi / 0.11 + 0.9) + 0.003 * np.sin(x * 61)
def dbot(x): return Z_D + 0.02 * np.sin(x * 5.3)

# ---------------- materiais (cores fixas do storyboard)
m, nt, out = node_mat("corneum"); co, rv = rest(nt)
wv = nt.nodes.new("ShaderNodeTexWave"); wv.bands_direction = "Z"; wv.inputs["Scale"].default_value = 30; wv.inputs["Distortion"].default_value = 6
mpw = nt.nodes.new("ShaderNodeMapping"); mpw.inputs["Scale"].default_value = (0.25, 1, 18.0); nt.links.new(co, mpw.inputs["Vector"]); nt.links.new(mpw.outputs[0], wv.inputs["Vector"])
col = ramp(nt, wv.outputs["Fac"], [(0.0, (0.86, 0.74, 0.5)), (0.5, (0.96, 0.88, 0.68)), (1.0, (0.9, 0.79, 0.56))])
b = P(nt, **{"Roughness": 0.42, "Subsurface Weight": 0.5, "Subsurface Radius": (1.0, 0.85, 0.5), "Subsurface Scale": 0.01, "Coat Weight": 0.15})
finish(nt, out, b, col, wv.outputs["Fac"], 0.2, 0.001)
m, nt, out = node_mat("skin_top"); co, rv = rest(nt)
vp = voro(nt, co, 40); pm = ramp(nt, vp.outputs["Distance"], [(0.0, (0.55, 0.4, 0.32)), (0.08, (1, 1, 1))])
vc = voro(nt, co, 9, "DISTANCE_TO_EDGE", 0.9); crs = ramp(nt, vc.outputs["Distance"], [(0.0, (0.75, 0.62, 0.55)), (0.04, (1, 1, 1))])
col = mixc(nt, 1.0, mixc(nt, 0.6, (0.66, 0.43, 0.31), pm, "MULTIPLY"), crs, "MULTIPLY")
b = P(nt, **{"Roughness": 0.48, "Subsurface Weight": 0.6, "Subsurface Radius": (1.0, 0.4, 0.25), "Subsurface Scale": 0.02, "Coat Weight": 0.1})
finish(nt, out, b, col, math_(nt, "ADD", vp.outputs["Distance"], math_(nt, "MULTIPLY", vc.outputs["Distance"], 3.0)), 0.25, 0.002)
cells_mat("cells", (0.95, 0.7, 0.7), (0.74, 0.44, 0.48), (0.6, 0.38, 0.62), 0.85, 1.25, 75)
m, nt, out = node_mat("derm"); co, rv = rest(nt)
wvf = nt.nodes.new("ShaderNodeTexWave"); wvf.bands_direction = "Z"; wvf.inputs["Scale"].default_value = 60; wvf.inputs["Distortion"].default_value = 12; wvf.inputs["Detail"].default_value = 6
mpp = nt.nodes.new("ShaderNodeMapping"); mpp.inputs["Scale"].default_value = (0.4, 1, 1); nt.links.new(co, mpp.inputs["Vector"]); nt.links.new(mpp.outputs[0], wvf.inputs["Vector"])
col = ramp(nt, wvf.outputs["Fac"], [(0.0, (0.8, 0.42, 0.45)), (0.45, (0.93, 0.6, 0.61)), (1.0, (0.83, 0.47, 0.5))])
vn = voro(nt, co, 150); nuc = ramp(nt, vn.outputs["Distance"], [(0.0, (0.6, 0.38, 0.56)), (0.06, (1, 1, 1))]); col = mixc(nt, 0.8, col, nuc, "MULTIPLY")
b = P(nt, **{"Roughness": 0.45, "Subsurface Weight": 0.45, "Subsurface Radius": (1.0, 0.4, 0.3), "Subsurface Scale": 0.01, "Coat Weight": 0.12})
finish(nt, out, b, col, wvf.outputs["Fac"], 0.3, 0.002)
simple("vessel", (0.72, 0.1, 0.1), 0.25, 0.7, (1, 0.2, 0.15), 0.5, 0.004, 900)
simple("vessel_in", (0.36, 0.025, 0.03), 0.35, 0.15, (1, 0.2, 0.15), 0.1, 0.002, 900)
simple("rbc", (0.7, 0.04, 0.04), 0.3, 0.35, (1, 0.25, 0.2), 0.45, 0.001, 1500)
# agulhas: quitina âmbar-acastanhada translúcida, ponta mais clara (gradiente pelo atributo "u" = 0 base, 1 ponta)
m, nt, out = node_mat("stylet")
at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "u"
col = ramp(nt, at.outputs["Fac"], [(0.0, (0.3, 0.15, 0.05)), (0.75, (0.45, 0.24, 0.07)), (1.0, (0.72, 0.48, 0.2))])
b = P(nt, **{"Roughness": 0.28, "Subsurface Weight": 0.45, "Subsurface Radius": (1.0, 0.6, 0.3), "Subsurface Scale": 0.004,
            "Coat Weight": 0.6, "Coat Roughness": 0.15, "Transmission Weight": 0.15, "Specular IOR Level": 0.6})
tco = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
finish(nt, out, b, col, noise(nt, tco, 2500, 4, 0.5).outputs["Fac"], 0.15, 0.0003)

# ---------------- blocos de pele (fatia com a face cortada em y = 0)
YS = (0.0, 0.03, 0.12, 0.4, 0.9, 1.5, YB)
SKC = slab("corneum", -XB, XB, zsurf, lambda x: Z_C + 0.3 * zsurf(x), "corneum", dx=0.004, ys=YS, mat_top="skin_top")
EPI = slab("epi", -XB, XB, lambda x: Z_C + 0.3 * zsurf(x) - 0.0003, junc, "cells", dx=0.003, ys=YS)
DER = slab("derm", -XB, XB, lambda x: junc(x) - 0.0003, dbot, "derm", dx=0.006, ys=YS)
# pele na frente do corte só à esquerda (o corte é um degrau aberto na pele): as patas do lado da câmera pisam nela
XW = -0.8; YSF = (-2.6, -1.2, -0.4, -0.1, 0.0)
slab("corneumF", -XB, XW, zsurf, lambda x: Z_C + 0.3 * zsurf(x), "corneum", dx=0.004, ys=YSF, mat_top="skin_top")
slab("epiF", -XB, XW, lambda x: Z_C + 0.3 * zsurf(x) - 0.0003, junc, "cells", dx=0.003, ys=YSF)
slab("dermF", -XB, XW, lambda x: junc(x) - 0.0003, dbot, "derm", dx=0.006, ys=YSF)

# ---------------- vasinhos: alças nas papilas (meio-tubo saltado da face) + o vaso-alvo aberto com hemácias
paths = []; radii = []
for x in np.arange(-XB + 0.05, XB - 0.05, 0.11) + 0.11 / 4 - 0.9 * 0.11 / (2 * math.pi):
    top = float(junc(np.array([x]))[0]) - 0.012; deep = -0.2
    up = [(x - 0.007, 0.0, deep + (top - deep) * math.sin(i / 13 * math.pi / 2)) for i in range(14)]
    arc = [(x - 0.007 + 0.014 * (0.5 - 0.5 * math.cos(math.pi * s)), 0.0, top + 0.006 * math.sin(math.pi * s)) for s in np.linspace(0, 1, 9)[1:-1]]
    dn = [(x + 0.007, 0.0, deep + (top - deep) * math.sin((1 - i / 13) * math.pi / 2)) for i in range(14)]
    paths.append(up + arc + dn); radii.append(0.0042)
paths.append([(x, 0.0, -0.205 + 0.004 * math.sin(x * 9)) for x in np.linspace(-XB, XB, 200)]); radii.append(0.007)
V, F = tube_mesh(paths, radii, 10, ymin=-0.003); VESSELS = mesh_obj("vessels", V, F, "vessel")

bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
for v in bm.verts:                                        # disco bicôncavo
    r2 = min(1.0, v.co.x ** 2 + v.co.y ** 2); v.co.z *= 0.32 * (0.35 + 1.6 * r2 - 1.1 * r2 * r2)
RBC_V = [tuple(v.co) for v in bm.verts]; RBC_F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()

# ================================================================ o mosquito atrás do plano + a tromba
root, body, head, prob, abd, LEGS, WINGS = MM.build(); root.scale = (1, 1, 1)
SEC_REST = dict(MM.REST); SEC_REST["1"] = ((1.5, 0.42, 0.42), 4, -38, 3)
MM.pose_rest(LEGS, SEC_REST); MM.wings_rest(WINGS)
for c in prob.children: c.hide_render = True; c.hide_viewport = True
YM = 1.32
root.location = (0, YM, -MM.ZG); bpy.context.view_layer.update()
H = prob.matrix_world.translation.copy()
DX = math.sqrt(max(0.1, 2.0 ** 2 - (H.y) ** 2 - H.z ** 2))
root.location.x -= H.x + DX; bpy.context.view_layer.update()
H = prob.matrix_world.translation.copy(); E = Vector((0, 0, 0))
print('H', H, 'root', root.location)
LAB_MAT = bpy.data.materials["MosqLabio"]
LAB = mesh_obj("labio", [], [], "stylet"); LAB.data.materials[0] = LAB_MAT
FASC_OUT = mesh_obj("feixe_fora", [], [], "stylet")

def set_mesh(ob, V, F, uv=None):
    me = ob.data; me.clear_geometry(); me.from_pydata(V, [], F); me.update(); me.shade_smooth()
    if uv is not None:
        a = me.attributes.get("u") or me.attributes.new("u", "FLOAT", "POINT"); a.data.foreach_set("value", np.array(uv, dtype=np.float32))

def tube_u(path, rad, n=12):
    """tubo ao longo de path (lista de Vector) com raio por ponto; devolve V, F, u (0 base -> 1 ponta)"""
    Vv = []; Ff = []; U = []; N_ = len(path)
    for i, p in enumerate(path):
        t = (path[min(i + 1, N_ - 1)] - path[max(i - 1, 0)]); t = t.normalized() if t.length > 1e-12 else Vector((0, 0, -1))
        up = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))
        a = t.cross(up).normalized(); b2 = a.cross(t).normalized()
        for k in range(n):
            th = 2 * math.pi * k / n; Vv.append(tuple(p + a * rad[i] * math.cos(th) + b2 * rad[i] * math.sin(th))); U.append(i / (N_ - 1))
    for i in range(N_ - 1):
        for k in range(n): a0 = i * n + k; a1 = i * n + (k + 1) % n; Ff.append((a0, a1, a1 + n, a0 + n))
    Ff.append(tuple(range(n))[::-1]); Vv.append(tuple(path[-1])); U.append(1.0); c = len(Vv) - 1
    for k in range(n): Ff.append(((N_ - 1) * n + k, (N_ - 1) * n + (k + 1) % n, c)) if False else None
    return Vv, Ff, U


# ---------------- vaso-alvo (vênula) aberto pelo corte: lúmen vermelho-escuro na face + paredes + hemácias soltas
def vz_of(x): return VZ + 0.006 * math.sin(x * 7)
def build_vessel():
    global RBCS
    xs = np.linspace(-XB, XB, 200); Vv = []; Ff = []
    for x in xs:
        Vv += [(x, -0.0006, vz_of(x) - VR), (x, -0.0006, vz_of(x) + VR)]
    for i in range(len(xs) - 1): a = 2 * i; Ff.append((a, a + 2, a + 3, a + 1))
    mesh_obj("vaso_lumen", Vv, Ff, "vessel_in")
    for zz in (VR + 0.0016, -VR - 0.0016):
        pth = [(x, 0.0, vz_of(x) + zz) for x in np.linspace(-XB, XB, 200)]
        Vv, Ff = tube_mesh([pth], [0.0026], 10, ymin=-0.0026); mesh_obj("vaso_parede", Vv, Ff, "vessel")
    RBCS = []
    for i in range(380):
        o = mesh_obj("rbc%d" % i, RBC_V, RBC_F, "rbc"); sc_ = 0.0036; o.scale = (sc_, sc_, sc_)
        x = R.uniform(-0.9, 0.9); o.location = (x, R.uniform(-0.0042, -0.0022), vz_of(x) + R.uniform(-VR * 0.72, VR * 0.72))
        o.rotation_euler = (math.radians(90) + R.uniform(-0.8, 0.8), R.uniform(0, 3.1), R.uniform(-0.6, 0.6)); RBCS.append(o)

# ---------------- as seis agulhas: (nome, deslocamento no plano, deslocamento em y, raio, dentes)
STY = [("labro", 0.0, 0.0, 0.0065, False), ("hipofaringe", 0.0045, -0.0055, 0.0026, False),
       ("maxila_e", -0.0115, 0.0, 0.0036, True), ("maxila_d", 0.0115, 0.0, 0.0036, True),
       ("mandibula_e", -0.019, 0.0, 0.0024, False), ("mandibula_d", 0.019, 0.0, 0.0024, False)]
STY_OB = [mesh_obj("ag_" + s[0], [], [], "stylet") for s in STY]

def inside_path(Lin, bend, wob=0.0, ns=90):
    """linha central dentro da pele no plano y=0: começa no ângulo da tromba e vai ficando mais vertical;
    nos últimos 0,07 mm a ponta dobra 'bend' graus (para +x). Devolve pontos e normais no plano."""
    d0 = Vector((DX, 0, -abs(H.z))).normalized(); th0 = math.atan2(d0.x, -d0.z)
    pts = [Vector((0, 0, 0))]; nrm = []; ds = Lin / ns; th = th0
    for i in range(ns):
        s = (i + 0.5) * ds
        th_t = th0 + (math.radians(22) - th0) * sm1(s / 0.16)
        th_t += math.radians(bend) * sm1((s - (Lin - 0.075)) / 0.06) + math.radians(wob) * math.sin(s * 40)
        th = th_t
        pts.append(pts[-1] + Vector((math.sin(th), 0, -math.cos(th))) * ds)
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; t.normalize(); nrm.append(Vector((-t.z, 0, t.x)))
    return pts, nrm

def pose(depth=0.0, fold=0.0, bend=0.0, spread=1.0):
    """depth: comprimento do feixe dentro da pele (mm); fold: 0 tromba reta, 1 cotovelo dobrado; bend: graus da ponta."""
    # lábio: comprimento 2 mm de H até E, curvando para trás (cotovelo) conforme o feixe entra
    ch = (E - H); Lc = ch.length; dch = ch.normalized()
    away = Vector((-1, 0, -0.15)).normalized(); away = (away - dch * away.dot(dch)).normalized()
    bow = 0.62 * fold                                     # flecha do cotovelo (mm)
    lab = []
    for i in range(40):
        s = i / 39; p = H + ch * s + away * bow * math.sin(math.pi * s) ** 1.3
        lab.append(p)
    rad = [0.032 - 0.008 * (i / 39) + 0.014 * math.exp(-((i - 38.5) / 1.6) ** 2) for i in range(40)]
    V, F, U = tube_u(lab, rad, 14); set_mesh(LAB, V, F)
    # feixe fora da pele: sai do sulco do lábio e vai reto da cabeça até a pele (só aparece quando o lábio dobra)
    fo = [H.lerp(E, i / 20) for i in range(21)]
    V, F, U = tube_u(fo, [0.011 if fold > 0.05 else 0.0005] * 21, 10); set_mesh(FASC_OUT, V, F, [0.0] * len(V))
    FASC_OUT.hide_render = fold < 0.05
    if depth <= 0.002:
        for o in STY_OB: o.hide_render = True
        return
    pts, nr = inside_path(depth, bend)
    n = len(pts)
    for (nm, off, oy, r, teeth), o in zip(STY, STY_OB):
        o.hide_render = False
        P_ = []; RR = []
        for i, (p, q) in enumerate(zip(pts, nr)):
            u = i / (n - 1); s_from_tip = depth * (1 - u)
            sp = 0.45 + 0.55 * spread * sm1(1 - s_from_tip / 0.05)     # abrem um pouco na ponta (dá para contar)
            pp = p + q * off * sp + Vector((0, oy, 0))
            P_.append(pp)
            taper = min(1.0, s_from_tip / (0.012 if nm != "labro" else 0.016)) ** 0.8
            rr = r * max(0.08, taper)
            RR.append(rr)
        # base do feixe começa um pouco acima da pele (dentro da ponta do lábio)
        P_.insert(0, P_[0] + (H - E).normalized() * 0.02); RR.insert(0, RR[0])
        V, F, U = tube_u(P_, RR, 12 if nm == "labro" else 10)
        if teeth:
            side = 1 if off > 0 else -1; m_ = len(P_)
            for k in range(1, 8):
                sft = k * 0.0058
                if sft > depth - 0.004: break
                i0 = m_ - 1 - int(round(sft / depth * (n - 1)))
                i0 = max(2, min(m_ - 2, i0))
                p = P_[i0]; t = (P_[i0 - 1] - P_[i0 + 1]).normalized()        # para a base
                q = Vector((-t.z, 0, t.x)) * side
                if q.dot(nr[min(i0 - 1, n - 1)] * side) < 0: q = -q
                base = p + q * RR[i0] * 0.7; tipp = base + (q * 0.75 + t * 0.66).normalized() * 0.0052
                o0 = len(V); a_ = t.cross(q).normalized(); w = 0.0016
                V += [tuple(base + t * w), tuple(base + a_ * w), tuple(base - t * w), tuple(base - a_ * w), tuple(tipp)]
                U += [1.0] * 5
                F += [(o0, o0 + 1, o0 + 4), (o0 + 1, o0 + 2, o0 + 4), (o0 + 2, o0 + 3, o0 + 4), (o0 + 3, o0, o0 + 4)]
        set_mesh(o, V, F, U)

DEPTH_MAX, BEND_MAX = 0.36, 70.0
_tp = inside_path(DEPTH_MAX, BEND_MAX)[0][-1]; VR = 0.016; VZ = _tp.z + 0.002
print('VZ', VZ, 'tip', _tp)
build_vessel()
# ================================================================ luz, mundo, câmera
wd = bpy.data.worlds.new("W"); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"]
bg.inputs[0].default_value = (*L3((0.93, 0.86, 0.82)), 1); bg.inputs[1].default_value = 0.7
_wn = wd.node_tree.nodes; _wl = wd.node_tree.links
_lp = _wn.new("ShaderNodeLightPath"); _bg2 = _wn.new("ShaderNodeBackground"); _bg2.inputs[0].default_value = (*L3((0.96, 0.92, 0.86)), 1); _bg2.inputs[1].default_value = 3.2
_mx = _wn.new("ShaderNodeMixShader"); _wl.new(_lp.outputs["Is Camera Ray"], _mx.inputs[0]); _wl.new(bg.outputs[0], _mx.inputs[1]); _wl.new(_bg2.outputs[0], _mx.inputs[2])
_wl.new(_mx.outputs[0], _wn["World Output"].inputs[0])
def area(name, loc, tgt, size, energy, col):
    ld = bpy.data.lights.new(name, "AREA"); ld.size = size; ld.energy = energy; ld.color = col
    o = bpy.data.objects.new(name, ld); COL.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
KEY = area("key", (-2.6, -4.2, 2.8), (0, 0, -0.2), 4.0, 1250, L3((1.0, 0.96, 0.9)))
FILL = area("fill", (2.8, -3.6, -0.6), (0, 0, -0.3), 5.0, 500, L3((0.86, 0.9, 1.0)))
RIM = area("rim", (0.4, 3.4, 2.6), (0, 0.8, 0.6), 3.0, 1000, L3((1.0, 0.95, 0.9)))
INSIDE = area("inside", (0.0, -2.0, -0.25), (0, 0, -0.25), 1.6, 110, L3((1.0, 0.92, 0.85)))
cd = bpy.data.cameras.new("Cam"); cd.lens = 50; cd.clip_start = 0.002
CAM = bpy.data.objects.new("Cam", cd); COL.objects.link(CAM); sc.camera = CAM
def look(loc, tgt, lens=50):
    CAM.location = loc; CAM.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens

sc.render.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.cycles.device = "CPU"; sc.cycles.max_bounces = 8; sc.cycles.adaptive_threshold = 0.05
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = -0.55
sc.render.resolution_x = WIDTH; sc.render.resolution_y = int(WIDTH * 16 / 9) // 2 * 2
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
def shot(name):
    sc.render.filepath = os.path.abspath(f"{OUT}_{name}.png"); bpy.ops.render.render(write_still=True); print("SHOT", name, flush=True)

if "S3" in SHOTS:   # cena 3: a capa dobra para trás e as seis agulhas entram (vista do corte com a cabeça em cima)
    pose(depth=0.12, fold=0.8, bend=0.0); tg = Vector((-0.45, 0.3, 0.3)); look(tg + Vector((0.35, -4.0, 0.7)), tg, 50); shot("S3")
if "S4" in SHOTS:   # cena 4: dentinhos agarrando, close nas pontas
    pose(depth=0.2, fold=1.0, bend=0.0); pts, nr = inside_path(0.2, 0.0); tp = pts[-1]
    tg = tp + Vector((0, 0, 0.02)); look(tg + Vector((0.01, -0.2, 0.015)), tg, 50); shot("S4")
if "S5" in SHOTS:   # cena 5/6: ponta dobrada dentro do vaso
    pose(depth=0.36, fold=1.0, bend=70.0); pts, nr = inside_path(0.36, 70.0); tp = pts[-1]
    tg = tp + Vector((-0.02, 0, 0.02)); look(tg + Vector((0.0, -0.5, 0.03)), tg, 50); shot("S5")
if "LEGS" in SHOTS:
    pose(depth=0.12, fold=0.8); bpy.context.view_layer.update()
    for key, chain in LEGS.items():
        ys = [g.matrix_world.translation.y for g in chain]; zs = [g.matrix_world.translation.z for g in chain]
        print("LEG", key, "ymin %.3f zmin %.3f" % (min(ys), min(zs)), [(round(g.matrix_world.translation.x,2), round(g.matrix_world.translation.y,2), round(g.matrix_world.translation.z,2)) for g in chain if g.matrix_world.translation.y < 0.1])
