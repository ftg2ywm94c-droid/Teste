# Vídeo 35 (Juliane): o avião e a cabine modelados no Blender.
#  - aviao35.glb: quadrimotor a hélice genérico (fuselagem por seções + subdivisão, asa baixa, 4 naceles, cauda), branco com faixa azul,
#    SEM logo nem nome de empresa. Partido em "frente" e "traseira" (o raio parte o avião no meio) + "helice_0..3" (giram no three.js).
#  - cabine35.glb: o interior (casco com piso e teto, painéis de parede por fileira, janelas como placas para o three.js pintar o céu,
#    bagageiros com portas que abrem, luzes do teto) + "fileira3" e "fileira2" (cadeiras com cinto) para instanciar.
# Eixos do Blender: frente em +Y, alto em +Z (no glTF/three.js: frente em −z, alto em +y). Medidas em metros.
# Uso: blender -b -P blender/aviao35.py -- <pasta_saida> [preview.png]
import bpy, bmesh, math, sys
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]; OUTD = argv[0]; PREV = argv[1] if len(argv) > 1 else None
bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name, col, rough=0.5, metal=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = 1.5
    return m
M = dict(
    white=mat("pintura_branca", (0.86, 0.87, 0.88), 0.35), blue=mat("faixa_azul", (0.06, 0.2, 0.55), 0.35), metal=mat("metal", (0.55, 0.57, 0.6), 0.3, 1.0),
    dark=mat("escuro", (0.04, 0.045, 0.05), 0.6), glass=mat("vidro_cabine", (0.08, 0.12, 0.18), 0.08), prop=mat("helice", (0.1, 0.1, 0.11), 0.4),
    wall=mat("parede_cabine", (0.82, 0.8, 0.74), 0.6), floor=mat("carpete", (0.22, 0.2, 0.3), 0.95), ceil=mat("teto_cabine", (0.9, 0.89, 0.85), 0.55),
    bin=mat("bagageiro", (0.78, 0.76, 0.7), 0.5), frame=mat("moldura_janela", (0.68, 0.66, 0.62), 0.45), sky=mat("janela_ceu", (0.6, 0.65, 0.72), 0.2),
    lamp=mat("luz_teto", (1.0, 0.95, 0.85), 0.3, emit=(1.0, 0.94, 0.8)), seat=mat("tecido_cadeira", (0.16, 0.26, 0.5), 0.9),
    seat2=mat("tecido_encosto", (0.85, 0.83, 0.78), 0.85), arm=mat("braco_cadeira", (0.3, 0.3, 0.33), 0.5), belt=mat("cinto", (0.12, 0.12, 0.13), 0.8),
    buckle=mat("fivela", (0.75, 0.76, 0.78), 0.2, 1.0), leg=mat("pe_cadeira", (0.45, 0.46, 0.5), 0.35, 1.0))

def obj_from_bm(bm, name, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(M[m]); return o
def apply_mods(o):
    bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
def subsurf(o, lv=2):
    md = o.modifiers.new("s", "SUBSURF"); md.levels = lv; md.render_levels = lv; apply_mods(o)
def bevel(o, w=0.02, seg=3):
    md = o.modifiers.new("bv", "BEVEL"); md.width = w; md.segments = seg; md.limit_method = "ANGLE"; apply_mods(o)
def smooth(o, ang=40):
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang)); o.select_set(False)
def box(x0, x1, y0, y1, z0, z1, name, m):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); o = obj_from_bm(bm, name, m)
    o.scale = ((x1 - x0), (y1 - y0), (z1 - z0)); o.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.select_set(False); return o
def cyl(r, d, loc, axis, name, m, seg=24, r2=None):
    rot = (0, math.pi / 2, 0) if axis == "X" else (math.pi / 2, 0, 0) if axis == "Y" else (0, 0, 0)
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, vertices=seg, location=loc, rotation=rot)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=d, vertices=seg, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(M[m]); return o
def circ_ring(y, r, zc, N=32, sx=1.0):
    return [(sx * r * math.cos(2 * math.pi * i / N), y, zc + r * math.sin(2 * math.pi * i / N)) for i in range(N)]
def loft(rings, name, m, cap=True):
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in rings]; N = len(rings[0])
    for a, b in zip(R, R[1:]):
        for i in range(N): bm.faces.new((a[i], a[(i + 1) % N], b[(i + 1) % N], b[i]))
    if cap: bm.faces.new(list(reversed(R[0]))); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return obj_from_bm(bm, name, m)
def wing(root_y, root_c, tip_y, tip_c, span, z0, dihedral, th, name, m, side):
    """asa (ou estabilizador) por um trapézio com espessura; side = +1 direita (x+), -1 esquerda"""
    bm = bmesh.new()
    def sec(x, yc, c, z):
        t = th * c
        return [bm.verts.new((x, yc + c * 0.5, z)), bm.verts.new((x, yc + c * 0.1, z + t * 0.6)), bm.verts.new((x, yc - c * 0.5, z + t * 0.1)), bm.verts.new((x, yc + c * 0.1, z - t * 0.4))]
    A = sec(0.0, root_y, root_c, z0); B = sec(side * span, tip_y, tip_c, z0 + span * math.tan(math.radians(dihedral)))
    for i in range(4): bm.faces.new((A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]) if side > 0 else (A[i], B[i], B[(i + 1) % 4], A[(i + 1) % 4]))
    bm.faces.new(list(reversed(A)) if side > 0 else A); bm.faces.new(B if side > 0 else list(reversed(B)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = obj_from_bm(bm, name, m); return o
def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(objs) > 1: bpy.ops.object.join()
    objs[0].name = name; return objs[0]
def export(objs, path):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True)
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)

# ======================= o avião (exterior) =======================
R0, ZC = 1.75, 2.4      # raio da fuselagem e altura do eixo acima do chão
# estações (y, raio, deslocamento vertical do centro): nariz arredondado em +y, cone da cauda subindo em −y
ST = [(16.0, 0.05, -0.35), (15.7, 0.55, -0.3), (15.1, 1.05, -0.18), (14.2, 1.45, -0.08), (12.8, 1.7, 0.0), (11.0, R0, 0.0),
      (-6.0, R0, 0.0), (-9.0, 1.6, 0.12), (-11.5, 1.2, 0.35), (-13.6, 0.72, 0.6), (-15.2, 0.3, 0.82), (-15.8, 0.08, 0.9)]
CUT = 0.6   # onde o raio parte o avião (entre a asa e a cauda)
def fus(y0, y1, name):
    # fatia as estações entre y0 e y1 (y1 > y0), interpolando nas pontas
    def at(y):
        for (ya, ra, za), (yb, rb, zb) in zip(ST, ST[1:]):
            if yb <= y <= ya: k = (ya - y) / (ya - yb); return ra + (rb - ra) * k, za + (zb - za) * k
        return ST[-1][1], ST[-1][2]
    ys = [y1] + [s[0] for s in ST if y0 < s[0] < y1] + [y0]
    rings = [circ_ring(y, at(y)[0], ZC + at(y)[1], 36) for y in ys]
    return loft(rings, name, "white")
front = fus(CUT, 16.0, "fus_frente"); rear = fus(-15.8, CUT, "fus_traseira")
for o in (front, rear): smooth(o, 50)
# a faixa azul ao longo da janela (anel achatado um pouco fora do casco) e as janelas (escuras)
def stripe(y0, y1, name):
    bm = bmesh.new(); N = 12
    for s in (-1, 1):
        A = []
        for i in range(N + 1):
            a = math.radians(-14 + 22 * i / N); A.append(a)
        V0 = [bm.verts.new((s * (R0 + 0.012) * math.cos(a), y0, ZC + (R0 + 0.012) * math.sin(a))) for a in A]
        V1 = [bm.verts.new((s * (R0 + 0.012) * math.cos(a), y1, ZC + (R0 + 0.012) * math.sin(a))) for a in A]
        for i in range(N): bm.faces.new((V0[i], V1[i], V1[i + 1], V0[i + 1]) if s > 0 else (V0[i], V0[i + 1], V1[i + 1], V1[i]))
    return obj_from_bm(bm, name, "blue")
st_f = stripe(CUT, 11.0, "faixa_f"); st_r = stripe(-6.0, CUT, "faixa_r")
wins_f, wins_r = [], []
for k in range(17):
    y = 10.0 - k * 1.0
    for s in (-1, 1):
        w = cyl(0.17, 0.04, (s * (R0 + 0.025), y, ZC + 0.55), "X", "janela", "glass", 16); w.scale = (1, 0.8, 1.25)
        (wins_f if y > CUT else wins_r).append(w)
# cabine de comando (para-brisa escuro no nariz)
for s in (-1, 1):
    cw = box(-0.05, 0.05, 13.4, 14.2, ZC + 0.55, ZC + 1.0, "parabrisa", "glass"); cw.location.x = s * 0.62; cw.rotation_euler = (0.25, 0, s * 0.55)
# asas (baixas), naceles e hélices
WZ = ZC - 1.05
wl = wing(1.6, 4.2, -0.6, 1.8, 15.0, WZ, 6, 0.13, "asa_e", "white", -1); wr = wing(1.6, 4.2, -0.6, 1.8, 15.0, WZ, 6, 0.13, "asa_d", "white", 1)
naceles, helices = [], []
for k, x in enumerate((-9.2, -4.6, 4.6, 9.2)):
    z = WZ + abs(x) * math.tan(math.radians(6)) + 0.1; yc = 1.6 - (1.6 - (-0.6)) * abs(x) / 15.0 + 0.4
    n = loft([circ_ring(yc + 3.4, 0.08, z, 20), circ_ring(yc + 3.2, 0.42, z, 20), circ_ring(yc + 2.4, 0.55, z, 20), circ_ring(yc - 0.4, 0.5, z - 0.05, 20), circ_ring(yc - 2.2, 0.15, z - 0.1, 20)], f"nacele{k}", "white")
    smooth(n, 60); naceles.append(n)
    cone = cyl(0.28, 0.6, (x, yc + 3.55, z), "Y", f"cubo{k}", "metal", 20, r2=0.04); cone.location.x = x; n.location.x = x
    # hélice de 4 pás: pivô no eixo do motor (objeto próprio para girar no three.js)
    pas = []
    for j in range(4):
        b = box(-0.11, 0.11, -0.03, 0.03, 0.15, 2.0, f"pa{k}_{j}", "prop"); b.rotation_euler = (0, 2 * math.pi * j / 4, 0); bevel(b, 0.03, 2); pas.append(b)
    h = join(pas, f"helice_{k}"); h.location = (x, yc + 3.45, z); helices.append(h); naceles.append(cone)
# cauda: deriva vertical + estabilizadores
fin = wing(-13.0, 4.0, -15.4, 1.6, 5.2, 0.0, 0, 0.1, "deriva", "white", 1); fin.rotation_euler = (0, -math.pi / 2, 0); fin.location = (0, 0, ZC + 0.7)
fin_s = stripe(-15.5, -13.0, "faixa_deriva"); bpy.data.objects.remove(fin_s)
hl = wing(-13.6, 2.6, -15.0, 1.3, 5.8, ZC + 0.6, 4, 0.1, "estab_e", "white", -1); hr = wing(-13.6, 2.6, -15.0, 1.3, 5.8, ZC + 0.6, 4, 0.1, "estab_d", "white", 1)
fin_band = box(-0.06, 0.06, -15.0, -12.6, ZC + 3.6, ZC + 4.3, "faixa_cauda", "blue"); fin_band.rotation_euler = (math.radians(-28), 0, 0)
FRONT = join([front, st_f, *wins_f, wl, wr, *naceles] + [o for o in bpy.data.objects if o.name.startswith("parabrisa")], "frente")
REAR = join([rear, st_r, *wins_r, fin, hl, hr, fin_band], "traseira")
print("tris frente", tris(FRONT), "traseira", tris(REAR), "helice", tris(helices[0]))
if PREV:
    bpy.ops.object.camera_add(location=(26, 30, 12)); cam = bpy.context.active_object; cam.data.lens = 35
    d = Vector((0, 0, 2)) - cam.location; cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.camera = cam
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 20)); bpy.context.active_object.data.energy = 4; bpy.context.active_object.rotation_euler = (0.6, 0.3, 0.8)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.6, 0.7, 1)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.device = "CPU"; sc.render.resolution_x = 960; sc.render.resolution_y = 540; sc.render.filepath = PREV
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == "LIGHT"]
export([FRONT, REAR, *helices], OUTD + "/aviao35.glb")
for o in list(bpy.data.objects): bpy.data.objects.remove(o)

# ======================= as cadeiras (fileira de 3 e de 2) =======================
# origem: chão, centro da fileira; frente da cadeira em +y. Largura de cada assento 0,5 m.
def seat_row(n, name):
    parts = []; W = 0.5; X0 = -W * n / 2
    for i in range(n):
        x = X0 + W * (i + 0.5)
        s = box(x - 0.22, x + 0.22, -0.2, 0.26, 0.38, 0.5, f"{name}_assento", "seat"); bevel(s, 0.05, 3); parts.append(s)
        b = box(x - 0.22, x + 0.22, -0.3, -0.18, 0.48, 1.12, f"{name}_encosto", "seat"); b.rotation_euler = (math.radians(-10), 0, 0); bevel(b, 0.05, 3); parts.append(b)
        hc = box(x - 0.2, x + 0.2, -0.3, -0.17, 0.92, 1.1, f"{name}_capa", "seat2"); hc.rotation_euler = (math.radians(-10), 0, 0); hc.location.y -= 0.004; bevel(hc, 0.03, 2); parts.append(hc)
        # o cinto: duas tiras soltas no assento + fivela
        for sx in (-1, 1):
            t = box(x + sx * 0.12 - 0.025, x + sx * 0.12 + 0.025, -0.12, 0.16, 0.5, 0.512, f"{name}_cinto", "belt"); parts.append(t)
        parts.append(box(x - 0.045, x + 0.045, 0.1, 0.16, 0.5, 0.52, f"{name}_fivela", "buckle"))
    for i in range(n + 1):
        x = X0 + W * i
        a = box(x - 0.03, x + 0.03, -0.18, 0.24, 0.55, 0.64, f"{name}_braco", "arm"); bevel(a, 0.02, 2); parts.append(a)
    for xs in (X0 + 0.08, -X0 - 0.08):
        for ys in (-0.12, 0.18): parts.append(box(xs - 0.025, xs + 0.025, ys - 0.025, ys + 0.025, 0.0, 0.38, f"{name}_pe", "leg"))
    parts.append(box(X0 + 0.05, -X0 - 0.05, -0.15, 0.2, 0.3, 0.36, f"{name}_trilho", "leg"))
    return join(parts, name)
F3 = seat_row(3, "fileira3"); F2 = seat_row(2, "fileira2"); F2.location.x = 3.0
print("tris fileira3", tris(F3))

# ======================= a cabine (interior) =======================
# seção circular de raio 1,75 com o piso em z = 0 (o centro do círculo a 0,9 m acima do piso). Comprimento 12 m (y de −6 a +6).
RC, ZC2, L0, L1, PITCH = 1.75, 0.9, -6.0, 6.0, 0.86
def arc_pts(a0, a1, n, r=RC):
    return [(r * math.cos(a), r * math.sin(a) + ZC2) for a in [a0 + (a1 - a0) * i / n for i in range(n + 1)]]
fz = -ZC2; half_floor = math.sqrt(RC * RC - ZC2 * ZC2)
def shell_strip(pts, y0, y1, name, m, flip=False):
    bm = bmesh.new(); A = [bm.verts.new((x, y0, z)) for x, z in pts]; B = [bm.verts.new((x, y1, z)) for x, z in pts]
    for i in range(len(pts) - 1): bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]) if not flip else (A[i], B[i], B[i + 1], A[i + 1]))
    return obj_from_bm(bm, name, m)
cab = []
cab.append(box(-half_floor, half_floor, L0, L1, -0.05, 0.0, "piso", "floor"))
# teto (arco de cima) e paredes por painel (um por fileira, para o rasgo abrir só o painel dela)
cab.append(shell_strip(arc_pts(math.radians(55), math.radians(125), 10, RC - 0.02), L0, L1, "teto", "ceil", flip=True))
NP = int((L1 - L0) / PITCH)
panels = []
for k in range(NP):
    y0 = L0 + k * PITCH; y1 = y0 + PITCH
    for s in (-1, 1):
        pts = [(s * x, z) for x, z in arc_pts(math.radians(-31), math.radians(55), 10, RC - 0.02)]
        p = shell_strip(pts, y0, y1, f"painel_{'d' if s > 0 else 'e'}_{k}", "wall", flip=(s < 0)); panels.append(p)
        # moldura e janela (placa que o three.js pinta com o céu): no centro do painel, à altura do olho sentado
        a = math.radians(8); xw = s * (RC - 0.05) * math.cos(a); zw = ZC2 + (RC - 0.05) * math.sin(a); yc = (y0 + y1) / 2
        fr = cyl(0.2, 0.06, (xw, yc, zw), "X", f"moldura_{'d' if s > 0 else 'e'}_{k}", "frame", 24); fr.scale = (1, 0.72, 1.0); fr.rotation_euler = (0, math.pi / 2, s * 0.0)
        win = cyl(0.16, 0.07, (xw + s * 0.006, yc, zw), "X", f"janela_{'d' if s > 0 else 'e'}_{k}", "sky", 24); win.scale = (1, 0.72, 1.0)
        panels += [fr, win]
        # bagageiro com porta (porta separada para abrir)
        bx0, bx1 = (0.55, 1.42) if s > 0 else (-1.42, -0.55)
        bb = box(bx0, bx1, y0 + 0.01, y1 - 0.01, 1.68, 1.98, f"bagageiro_{'d' if s > 0 else 'e'}_{k}", "bin"); bevel(bb, 0.03, 2); panels.append(bb)
        dx0 = 0.55 if s > 0 else -0.57
        door = box(dx0, dx0 + 0.02, y0 + 0.03, y1 - 0.03, 1.62, 1.9, f"porta_{'d' if s > 0 else 'e'}_{k}", "bin"); bevel(door, 0.008, 2); panels.append(door)
    lamp = box(-0.12, 0.12, y0 + 0.08, y1 - 0.08, 2.5, 2.53, f"luz_{k}", "lamp"); panels.append(lamp)
CAB = join(cab, "cabine_casco")
print("cabine paineis", len(panels), "tris casco", tris(CAB))
export([CAB, F3, F2, *panels], OUTD + "/cabine35.glb")
print("ok")
