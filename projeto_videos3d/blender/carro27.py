# Vídeo 27: o sedã modelado no Blender (carroceria por seções + subdivisão, cabine oca, vãos das janelas e das rodas por
# booleana, faróis, lanternas, grade, para-choques, retrovisores, maçanetas, placas, vidros e a roda com pneu e aro de 5 raios).
# Eixos do Blender: frente em +Y, alto em +Z (no glTF/three.js: frente em −z, alto em +y). Medidas iguais a CAR em f27.ts.
# Uso: blender -b -P blender/carro27.py -- <saida.glb> [preview.png]
import bpy, bmesh, math, sys
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]; OUT = argv[0]; PREV = argv[1] if len(argv) > 1 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name, col, rough=0.5, metal=0.0, emit=None, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = 2
    if alpha < 1: b.inputs["Alpha"].default_value = alpha; m.blend_method = "BLEND"
    return m
M = dict(paint=mat("paint", (0.45, 0.06, 0.07), 0.3), trim=mat("trim", (0.02, 0.02, 0.02), 0.6), chrome=mat("chrome", (0.8, 0.8, 0.82), 0.15, 1.0),
         glass=mat("glass", (0.2, 0.25, 0.3), 0.05, 0, alpha=0.3), lens_front=mat("lens_front", (0.9, 0.9, 0.85), 0.1, emit=(1, 1, 0.9)),
         lens_rear=mat("lens_rear", (0.6, 0.02, 0.02), 0.2, emit=(1, 0.05, 0.03)), plate=mat("plate", (0.9, 0.9, 0.88), 0.5),
         tire=mat("tire", (0.03, 0.03, 0.03), 0.9), rim=mat("rim", (0.6, 0.62, 0.65), 0.25, 1.0), liner=mat("liner", (0.01, 0.01, 0.01), 0.9))
def obj_from_bm(bm, name, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(M[m]); return o
def ring(y, w, zb, zt, n=4.0, N=28, wt=None):
    pts = []
    for i in range(N):
        a = 2 * math.pi * i / N; c, s = math.cos(a), math.sin(a)
        x = math.copysign(abs(c) ** (2 / n), c); z = math.copysign(abs(s) ** (2 / n), s)
        zz = (zb + zt) / 2 + z * (zt - zb) / 2; k = (zz - zb) / max(zt - zb, 1e-6); ww = w if wt is None else w + (wt - w) * k
        pts.append((x * ww, y, zz))
    return pts
def loft(rings, name, m):
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in rings]; N = len(rings[0])
    for a, b in zip(R, R[1:]):
        for i in range(N): bm.faces.new((a[i], a[(i + 1) % N], b[(i + 1) % N], b[i]))
    bm.faces.new(list(reversed(R[0]))); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(bm, name, m)
def apply_mods(o):
    bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
def subsurf(o, lv=2):
    md = o.modifiers.new("s", "SUBSURF"); md.levels = lv; md.render_levels = lv; apply_mods(o)
def boolean(o, cutter, op="DIFFERENCE"):
    md = o.modifiers.new("b", "BOOLEAN"); md.operation = op; md.object = cutter; md.solver = "EXACT"; apply_mods(o); bpy.data.objects.remove(cutter)
def box(x0, x1, y0, y1, z0, z1, name="cut", m="trim"):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); o = obj_from_bm(bm, name, m)
    o.scale = ((x1 - x0), (y1 - y0), (z1 - z0)); o.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.select_set(False); return o
def prism(poly_yz, x0, x1, name="cut", m="trim"):   # polígono no plano y-z, extrudado em x
    bm = bmesh.new(); A = [bm.verts.new((x0, y, z)) for y, z in poly_yz]; B = [bm.verts.new((x1, y, z)) for y, z in poly_yz]; n = len(A)
    bm.faces.new(A); bm.faces.new(list(reversed(B)))
    for i in range(n): bm.faces.new((A[i], B[i], B[(i + 1) % n], A[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return obj_from_bm(bm, name, m)
def cyl(r, d, loc, axis="X", name="cyl", m="trim", seg=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, vertices=seg, location=loc, rotation=(0, math.pi / 2, 0) if axis == "X" else (math.pi / 2, 0, 0) if axis == "Y" else (0, 0, 0))
    o = bpy.context.active_object; o.name = name; o.data.materials.append(M[m]); return o
# ---------------- a carroceria (embaixo da cintura) ----------------
ST = [(-2.24, 0.78, 0.38, 0.80), (-2.2, 0.85, 0.33, 0.90), (-2.0, 0.88, 0.3, 0.94), (-1.45, 0.885, 0.3, 0.96), (-0.6, 0.885, 0.3, 0.965),
      (0.4, 0.885, 0.3, 0.965), (0.85, 0.885, 0.3, 0.96), (1.4, 0.885, 0.3, 0.925), (1.9, 0.875, 0.31, 0.875), (2.15, 0.84, 0.33, 0.82),
      (2.26, 0.76, 0.38, 0.74), (2.29, 0.64, 0.44, 0.64)]
body = loft([ring(y, w, zb, zt, 5.0) for y, w, zb, zt in ST], "body", "paint"); subsurf(body, 2)
# ---------------- a estufa (vidros, colunas e teto) ----------------
GH = [(-1.52, 0.86, 0.84, 0.9, 0.98), (-1.42, 0.86, 0.8, 0.9, 1.06), (-0.95, 0.86, 0.72, 0.9, 1.4), (-0.4, 0.86, 0.72, 0.9, 1.43),
      (0.2, 0.86, 0.72, 0.9, 1.41), (0.82, 0.86, 0.8, 0.9, 1.05), (0.92, 0.86, 0.84, 0.9, 0.98)]
gh = loft([ring(y, wb, zb, zt, 6.0, wt=wt) for y, wb, wt, zb, zt in GH], "gh", "paint"); subsurf(gh, 2)
boolean(body, gh, "UNION")
# ---------------- a cabine oca, os vãos das janelas e das rodas ----------------
def prism_y(poly_xz, y0, y1, name="cut", m="trim"):   # polígono no plano x-z, extrudado em y
    bm = bmesh.new(); A = [bm.verts.new((x, y0, z)) for x, z in poly_xz]; B = [bm.verts.new((x, y1, z)) for x, z in poly_xz]; n = len(A)
    bm.faces.new(A); bm.faces.new(list(reversed(B)))
    for i in range(n): bm.faces.new((A[i], B[i], B[(i + 1) % n], A[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return obj_from_bm(bm, name, m)
# a cabine oca acompanha o afunilamento da estufa: as colunas e as laterais do teto ficam (v2, 02/12)
boolean(body, prism_y([(-0.82, 0.36), (0.82, 0.36), (0.82, 0.99), (0.74, 1.1), (0.62, 1.37), (-0.62, 1.37), (-0.74, 1.1), (-0.82, 0.99)], -1.4, 0.84))
for s in (-1, 1):
    xa, xb = (0.55, 1.2) if s > 0 else (-1.2, -0.55)
    boolean(body, prism([(-0.30, 0.99), (0.74, 0.99), (0.2, 1.355), (-0.30, 1.355)], xa, xb))      # janela da frente
    boolean(body, prism([(-1.32, 0.99), (-0.40, 0.99), (-0.40, 1.355), (-0.94, 1.355)], xa, xb))   # janela de trás
boolean(body, prism([(0.24, 1.37), (0.86, 0.99), (1.3, 0.99), (1.3, 1.7), (0.24, 1.7)], -0.66, 0.66))     # para-brisa
boolean(body, prism([(-0.94, 1.37), (-1.44, 0.99), (-1.9, 0.99), (-1.9, 1.7), (-0.94, 1.7)], -0.64, 0.64)) # vigia
for y in (-1.4, 1.4): boolean(body, cyl(0.42, 2.2, (0, y, 0.33), "X"))
bpy.context.view_layer.objects.active = body; body.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40)); body.select_set(False)
# caixas de roda por dentro
for s in (-1, 1):
    for y in (-1.4, 1.4):
        o = cyl(0.425, 0.36, (s * 0.7, y, 0.33), "X", "liner", "liner", 32); bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < 0.25 or len(f.verts) > 4], context="FACES"); bm.to_mesh(o.data); bm.free()
        for p in o.data.polygons: p.use_smooth = True
# ---------------- vidros ----------------
def pane(pts, name="glass"):
    bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in pts]); return obj_from_bm(bm, name, "glass")
pane([(-0.74, 0.86, 0.97), (0.74, 0.86, 0.97), (0.70, 0.22, 1.38), (-0.70, 0.22, 1.38)])
pane([(0.72, -1.44, 0.97), (-0.72, -1.44, 0.97), (-0.68, -0.94, 1.38), (0.68, -0.94, 1.38)])
for s in (-1, 1):
    x0, x1 = s * 0.845, s * 0.74
    pane([(x0, -0.30, 0.985), (x0, 0.74, 0.985), (x1, 0.2, 1.36), (x1, -0.30, 1.36)]); pane([(x0, -1.32, 0.985), (x0, -0.40, 0.985), (x1, -0.40, 1.36), (x1, -0.94, 1.36)])
# ---------------- faróis, lanternas, grade, para-choques, placas, retrovisores, maçanetas ----------------
for s in (-1, 1):
    lf = box(s * 0.62 - 0.16, s * 0.62 + 0.16, 2.2, 2.285, 0.635, 0.755, "lens_front", "lens_front")
    md = lf.modifiers.new("bv", "BEVEL"); md.width = 0.02; md.segments = 3; apply_mods(lf)
    rim_ = box(s * 0.62 - 0.175, s * 0.62 + 0.175, 2.18, 2.278, 0.62, 0.77, "hl_frame", "chrome"); md = rim_.modifiers.new("bv", "BEVEL"); md.width = 0.02; md.segments = 3; apply_mods(rim_)
    lr = box(s * 0.6 - 0.22, s * 0.6 + 0.22, -2.255, -2.18, 0.71, 0.81, "lens_rear", "lens_rear"); md = lr.modifiers.new("bv", "BEVEL"); md.width = 0.015; md.segments = 2; apply_mods(lr)
    mi = box(s * 0.92 - 0.04, s * 0.92 + 0.04, 0.62, 0.75, 1.0, 1.1, "mirror", "paint"); md = mi.modifiers.new("bv", "BEVEL"); md.width = 0.025; md.segments = 3; apply_mods(mi)
    box(s * 0.885 - 0.015, s * 0.885 + 0.01, 0.66, 0.70, 0.98, 1.0, "mirror_arm", "trim")
    for y in (0.1, -0.9): h = box(s * 0.89 - 0.012, s * 0.89 + 0.012, y - 0.07, y + 0.07, 0.83, 0.855, "handle", "chrome")
g = box(-0.42, 0.42, 2.2, 2.292, 0.49, 0.65, "grille", "trim"); md = g.modifiers.new("bv", "BEVEL"); md.width = 0.02; md.segments = 3; apply_mods(g)
for z in (0.53, 0.57, 0.61): box(-0.4, 0.4, 2.288, 2.296, z, z + 0.008, "grille_bar", "chrome")
for y, sgn in ((2.25, 1), (-2.2, -1)):
    b = cyl(0.085, 1.6, (0, y + sgn * 0.03, 0.4), "X", "bumper", "trim", 24); md = b.modifiers.new("bv", "BEVEL"); md.width = 0.03; md.segments = 3; apply_mods(b)
box(-0.2, 0.2, 2.33, 2.338, 0.36, 0.48, "plate_f", "plate"); box(-0.2, 0.2, -2.28, -2.272, 0.5, 0.62, "plate_r", "plate")
# ---------------- a roda (uma; o three.js clona nas quatro posições): eixo em X, centro na origem ----------------
prof = [(0.25, -0.1), (0.3, -0.1), (0.322, -0.085), (0.33, -0.05), (0.33, 0.05), (0.322, 0.085), (0.3, 0.1), (0.25, 0.1)]
bm = bmesh.new(); S = 40; R = []
for i in range(S):
    a = 2 * math.pi * i / S; R.append([bm.verts.new((dx, r * math.cos(a), r * math.sin(a))) for r, dx in prof])
for i in range(S):
    a, b2 = R[i], R[(i + 1) % S]
    for k in range(len(prof) - 1): bm.faces.new((a[k], a[k + 1], b2[k + 1], b2[k]))
tire = obj_from_bm(bm, "wheel_tire", "tire")
for p in tire.data.polygons: p.use_smooth = True
disc = cyl(0.255, 0.15, (0, 0, 0), "X", "wheel_hub", "trim", 40)
for k in range(5):
    sp = box(0.07, 0.1, -0.032, 0.032, 0.03, 0.25, "wheel_spoke", "rim"); sp.rotation_euler = (2 * math.pi * k / 5, 0, 0); bpy.context.view_layer.update()
cap = cyl(0.06, 0.2, (0, 0, 0), "X", "wheel_cap", "chrome", 16)
ring_ = cyl(0.25, 0.19, (0, 0, 0), "X", "wheel_lip", "rim", 40); bm = bmesh.new(); bm.from_mesh(ring_.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context="FACES"); bm.to_mesh(ring_.data); bm.free()
# ---------------- junta por grupo (carro / roda) e exporta ----------------
bpy.ops.object.select_all(action="DESELECT")
wheel = [o for o in bpy.data.objects if o.name.startswith("wheel")]; car = [o for o in bpy.data.objects if not o.name.startswith("wheel")]
def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); objs[0].name = name; return objs[0]
C = join(car, "carro"); W = join(wheel, "roda")
print("tris carro", sum(len(p.vertices) - 2 for p in C.data.polygons), "roda", sum(len(p.vertices) - 2 for p in W.data.polygons))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True, export_yup=True)
if PREV:
    W.location = (0.78, 1.4, 0.33)
    for (x, y) in ((-0.78, 1.4), (0.78, -1.4), (-0.78, -1.4)):
        n = W.copy(); n.location = (x, y, 0.33); bpy.context.collection.objects.link(n)
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.render.resolution_x = 1280; sc.render.resolution_y = 720; sc.render.filepath = PREV
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.55, 0.6, 1)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.collection.objects.link(cam); sc.camera = cam
    cam.location = (4.2, 5.2, 2.0); d = Vector((0, 0, 0.7)) - cam.location; cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3; sun.rotation_euler = (0.8, 0.3, 0.6); bpy.context.collection.objects.link(sun)
    bpy.ops.render.render(write_still=True)
