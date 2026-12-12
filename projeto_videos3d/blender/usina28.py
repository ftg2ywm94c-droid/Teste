# Vídeo 28 (Chernobyl): a usina modelada no Blender. Ilustrativa, não é uma reconstrução exata:
# o bloco da frente (com a porta de serviço), o salão do reator com o topo destruído e brilho por dentro, a chaminé listrada
# com a treliça, e a válvula de gaveta com volante (usada no porão). Eixos: three.js (x, y, z) = Blender (x, -y, z) -> (x, z, -y)
# Uso: blender -b -P blender/usina28.py -- <saida.glb> [preview.png]
import bpy, bmesh, math, sys, random
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]; OUT = argv[0]; PREV = argv[1] if len(argv) > 1 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(28)
def mat(name, col, rough=0.8, metal=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = 3
    return m
M = dict(concreto=mat("concreto", (0.55, 0.55, 0.52)), concreto2=mat("concreto2", (0.42, 0.42, 0.4)), janela=mat("janela", (0.03, 0.035, 0.04), 0.3),
         metal=mat("metal", (0.4, 0.4, 0.42), 0.5, 1.0), ferrugem=mat("ferrugem", (0.3, 0.15, 0.08), 0.8, 0.4),
         vermelho=mat("vermelho", (0.55, 0.06, 0.04), 0.7), branco=mat("branco", (0.8, 0.8, 0.78), 0.7),
         brilho=mat("brilho", (1.0, 0.4, 0.1), 1, emit=(1.0, 0.35, 0.08)), entulho=mat("entulho", (0.3, 0.29, 0.27)),
         volante=mat("volante", (0.5, 0.08, 0.05), 0.6, 0.3))
def T(x, y, z): return Vector((x, -z, y))   # three.js -> Blender
def box(name, x0, y0, z0, x1, y1, z1, m):
    """caixa em coordenadas three.js"""
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name
    a, b = T(x0, y0, z0), T(x1, y1, z1)
    o.location = (a + b) / 2; o.scale = (abs(b.x - a.x), abs(b.y - a.y), abs(b.z - a.z)); bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(M[m]); return o
def boolean(o, cutter, op="DIFFERENCE"):
    md = o.modifiers.new("b", "BOOLEAN"); md.object = cutter; md.operation = op; md.solver = "EXACT"
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="b"); bpy.data.objects.remove(cutter)
def uv_box(o, size=4.0):
    """UV por projeção de caixa em metros (1 UV = size m): as texturas PBR repetem no three.js"""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            p = o.matrix_world @ l.vert.co
            u, v = [(p.y, p.z), (p.x, p.z), (p.x, p.y)][ax]
            l[uv].uv = (u / size, v / size)
    bm.to_mesh(me); bm.free()
def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = name; return o
def jag(o, zmin, amp, seed):
    """amassa os vértices acima de zmin (Blender z = altura): o topo destruído"""
    r = random.Random(seed)
    for v in o.data.vertices:
        if v.co.z > zmin: v.co.z -= r.random() * amp; v.co.x += (r.random() - 0.5) * amp * 0.25; v.co.y += (r.random() - 0.5) * amp * 0.25

parts = []
# ---- o bloco da frente: 80 × 24 m, 26 m de altura; fachada em z = 0 com a porta de serviço (x ±1,2, até 2,6 m) ----
front = box("frente", -40, 0, -24, 40, 26, 0, "concreto")
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.subdivide(number_cuts=6); bpy.ops.object.mode_set(mode="OBJECT")
boolean(front, box("c_porta", -1.25, -0.1, -0.6, 1.25, 2.65, 0.5, "concreto"))
boolean(front, box("c_sala", -5.35, -0.1, -10.35, 5.35, 3.75, -0.34, "concreto"))
boolean(front, box("c_escada", -0.35, -0.2, -24.5, 3.15, 3.0, -10.2, "concreto"))
parts.append(front)
# pilastras e faixas de janelas na fachada
for i in range(-6, 7):
    x = i * 6.0
    if abs(x) < 3: continue
    parts.append(box(f"pil{i}", x - 0.35, 0, -0.1, x + 0.35, 26, 0.45, "concreto2"))
for y in (6.5, 12.5, 18.5):
    for s in (-1, 1):
        parts.append(box(f"jan{y}{s}", s * 3.2 if s > 0 else -38, y, -0.05, 38 if s > 0 else -3.2, y + 1.6, 0.05, "janela"))
parts.append(box("cornija", -40.5, 25.6, -24.5, 40.5, 26.4, 0.6, "concreto2"))
# a marquise da porta
parts.append(box("marquise", -2.2, 2.9, 0, 2.2, 3.1, 1.4, "concreto2"))
# v2 (pente fino: fachada lisa demais): rodapé, caixilhos nas faixas de janela, duas portas de carga de enrolar, a tubulação
# horizontal em consolos, venezianas de ventilação e casas de máquinas na cobertura
parts.append(box("rodapeE", -40.2, 0, -0.05, -1.5, 1.1, 0.22, "concreto2")); parts.append(box("rodapeD", 1.5, 0, -0.05, 40.2, 1.1, 0.22, "concreto2"))
for y in (6.5, 12.5, 18.5):
    for k in range(-29, 30):
        x = k * 1.3
        if abs(x) < 3.3: continue
        parts.append(box(f"cx{y}{k}", x - 0.05, y, 0.0, x + 0.05, y + 1.6, 0.14, "concreto2"))
    parts.append(box(f"peit{y}", -38, y - 0.12, -0.05, 38, y, 0.2, "concreto2"))
for xc in (-15.0, 15.0):
    parts.append(box(f"pcq{xc}", xc - 2.6, 0, 0, xc + 2.6, 4.7, 0.3, "concreto2"))
    parts.append(box(f"pcr{xc}", xc - 2.25, 0.02, 0.28, xc + 2.25, 4.3, 0.34, "metal"))
    for k in range(28):
        parts.append(box(f"pcs{xc}{k}", xc - 2.25, 0.1 + k * 0.15, 0.34, xc + 2.25, 0.13 + k * 0.15, 0.37, "ferrugem"))
    parts.append(box(f"pct{xc}", xc - 2.5, 4.3, 0.3, xc + 2.5, 4.75, 0.75, "metal"))
def tubo(name, x0, x1, y, z, r, m):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=x1 - x0, vertices=16); o = bpy.context.object; o.name = name
    o.rotation_euler = (0, math.pi / 2, 0); o.location = T((x0 + x1) / 2, y, z); o.data.materials.append(M[m]); return o
for side in (-1, 1):
    x0, x1 = (3.6, 39.5) if side > 0 else (-39.5, -3.6)
    for j, (y, r) in enumerate(((4.9, 0.22), (5.35, 0.14))):
        parts.append(tubo(f"tb{side}{j}", x0, x1, y, 0.75 + j * 0.1, r, "ferrugem"))
    for k in range(int((x1 - x0) / 3) + 1):
        x = x0 + k * 3
        parts.append(box(f"cons{side}{k}", x - 0.06, 4.55, 0.0, x + 0.06, 4.65, 1.05, "metal"))
for xc in (-27.0, -9.0, 9.0, 27.0):
    parts.append(box(f"vq{xc}", xc - 1.4, 9.0, -0.02, xc + 1.4, 11.2, 0.12, "concreto2"))
    for k in range(9):
        parts.append(box(f"vl{xc}{k}", xc - 1.3, 9.15 + k * 0.22, 0.1, xc + 1.3, 9.23 + k * 0.22, 0.26, "metal"))
for i, (x, z, w, h) in enumerate(((-30, -8, 6, 3), (-12, -16, 4, 2.4), (14, -6, 8, 3.6), (31, -14, 5, 2.6))):
    parts.append(box(f"cm{i}", x - w / 2, 26.4, z - 2, x + w / 2, 26.4 + h, z + 2, "concreto2"))
# ---- o salão do reator: 36 × 32 m, até 62 m, com o topo destruído e o brilho por dentro ----
hall = box("salao", -18, 0, -56, 18, 62, -24, "concreto")
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.subdivide(number_cuts=14); bpy.ops.object.mode_set(mode="OBJECT")
# o rombo: um corte irregular no canto de cima (a câmera vê o interior aceso)
cut = box("c_rombo", -14, 44, -52, 20, 70, -20, "concreto")
for v in cut.data.vertices:
    if v.co.z < 50: v.co.z += random.random() * 8
boolean(hall, cut)
jag(hall, 42, 6.0, 4)
parts.append(hall)
# o interior aceso (brasa) e o entulho por cima
glow = box("brasa", -15, 30, -53, 15, 44, -27, "brilho"); parts_glow = [glow]
for i in range(28):
    x, z = random.uniform(-16, 16), random.uniform(-54, -26); y = random.uniform(38, 44)
    d = random.uniform(0.5, 1.8)
    o = box(f"ent{i}", x - d, y - d * 0.4, z - d * 0.7, x + d, y + d * 0.4, z + d * 0.7, "entulho" if random.random() < 0.8 else "ferrugem")
    o.rotation_euler = (random.random(), random.random(), random.random()); parts.append(o)
# vigas retorcidas no rombo
for i in range(12):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.18, depth=random.uniform(8, 16), vertices=6)
    o = bpy.context.object; o.location = T(random.uniform(-15, 15), random.uniform(46, 56), random.uniform(-50, -28)); o.rotation_euler = (random.uniform(0.3, 1.3), random.uniform(-1, 1), random.random() * 3)
    o.data.materials.append(M["ferrugem"]); parts.append(o)
# ---- a chaminé de ventilação: listras vermelhas e brancas e a treliça ----
SX, SZ, SH = -46.0, -40.0, 150.0
stack = []
nb = 10
for i in range(nb):
    y0, y1 = SH * i / nb, SH * (i + 1) / nb; r0, r1 = 3.2 - 1.0 * i / nb, 3.2 - 1.0 * (i + 1) / nb
    bpy.ops.mesh.primitive_cone_add(radius1=r0, radius2=r1, depth=y1 - y0, vertices=32, end_fill_type="NOTHING")
    o = bpy.context.object; o.location = T(SX, (y0 + y1) / 2, SZ)
    o.data.materials.append(M["vermelho" if i >= nb - 3 and (nb - i) % 2 == 1 else ("branco" if i >= nb - 3 else "concreto2")]); stack.append(o)
for i in range(4):
    a = math.pi / 4 + i * math.pi / 2
    bpy.ops.mesh.primitive_cylinder_add(radius=0.35, depth=SH * 0.92, vertices=8)
    o = bpy.context.object; o.location = T(SX + 6.5 * math.cos(a), SH * 0.46, SZ + 6.5 * math.sin(a)); o.data.materials.append(M["branco"]); stack.append(o)
for k in range(1, 12):
    y = SH * 0.92 * k / 12
    bpy.ops.mesh.primitive_torus_add(major_radius=6.5, minor_radius=0.18, major_segments=4, minor_segments=6)
    o = bpy.context.object; o.location = T(SX, y, SZ); o.rotation_euler = (0, 0, math.pi / 4); o.data.materials.append(M["vermelho" if k % 2 else "branco"]); stack.append(o)
    for i in range(4):   # diagonais
        a0, a1 = math.pi / 4 + i * math.pi / 2, math.pi / 4 + (i + 1) * math.pi / 2
        p0 = Vector((SX + 6.5 * math.cos(a0), y - SH * 0.92 / 12, SZ + 6.5 * math.sin(a0))); p1 = Vector((SX + 6.5 * math.cos(a1), y, SZ + 6.5 * math.sin(a1)))
        d = p1 - p0; bpy.ops.mesh.primitive_cylinder_add(radius=0.1, depth=d.length, vertices=6); o = bpy.context.object
        o.location = T(*((p0 + p1) / 2)); bd = Vector((d.x, -d.z, d.y)); o.rotation_euler = bd.to_track_quat("Z", "Y").to_euler(); o.data.materials.append(M["branco"]); stack.append(o)
usina = join(parts, "usina"); uv_box(usina, 4.0)
brasa = join(parts_glow, "brasa")
chamine = join(stack, "chamine"); uv_box(chamine, 3.0)
# ---- a válvula de gaveta com volante (no porão): origem no centro do cano, haste para cima (+y three), volante a 0,75 m ----
vp = []
bpy.ops.mesh.primitive_cylinder_add(radius=0.2, depth=0.6, vertices=24); o = bpy.context.object; o.rotation_euler = (0, math.pi / 2, 0); o.data.materials.append(M["metal"]); vp.append(o)   # corpo
for s in (-1, 1):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=0.06, vertices=24); o = bpy.context.object; o.location = (s * 0.3, 0, 0); o.rotation_euler = (0, math.pi / 2, 0); o.data.materials.append(M["metal"]); vp.append(o)   # flanges
    for k in range(8):
        a = k * math.pi / 4; bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=0.12, vertices=6); o = bpy.context.object; o.location = (s * 0.3, 0.22 * math.cos(a), 0.22 * math.sin(a)); o.rotation_euler = (0, math.pi / 2, 0); o.data.materials.append(M["ferrugem"]); vp.append(o)
bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = (0.34, 0.26, 0.42); o.location = (0, 0, 0.32); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(M["metal"]); vp.append(o)   # castelo
bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=0.4, vertices=8); o = bpy.context.object; o.location = (0, 0, 0.62); o.data.materials.append(M["metal"]); vp.append(o)   # haste
valv = join(vp, "valvula"); uv_box(valv, 0.6)
wp = []
bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.028, major_segments=40, minor_segments=10); o = bpy.context.object; o.data.materials.append(M["volante"]); wp.append(o)
for k in range(5):
    a = k * 2 * math.pi / 5; bpy.ops.mesh.primitive_cylinder_add(radius=0.016, depth=0.3, vertices=6); o = bpy.context.object
    o.location = (0.15 * math.cos(a), 0.15 * math.sin(a), 0); o.rotation_euler = (0, math.pi / 2, a); o.data.materials.append(M["volante"]); wp.append(o)
bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.06, vertices=12); o = bpy.context.object; o.data.materials.append(M["volante"]); wp.append(o)
volante = join(wp, "volante")   # origem no centro do volante, eixo em +y three (Blender z)
for o in (usina, brasa, chamine, valv, volante): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True, export_yup=True)
print("ok", OUT, {o.name: len(o.data.polygons) for o in (usina, brasa, chamine, valv, volante)})
if PREV:
    for o in (valv, volante): o.hide_render = True
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.render.resolution_x = 720; sc.render.resolution_y = 1280; sc.render.filepath = PREV
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.025, 0.05, 1)
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 50)); bpy.context.object.data.energy = 2; bpy.context.object.rotation_euler = (0.9, 0.2, 0.6)
    bpy.ops.object.camera_add(location=T(60, 30, 90)); cam = bpy.context.object; sc.camera = cam
    d = T(0, 35, -30) - cam.location; cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 22
    bpy.ops.render.render(write_still=True)
