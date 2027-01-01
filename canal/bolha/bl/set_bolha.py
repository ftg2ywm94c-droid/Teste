# Bolha no pé: calçada de bairro brasileiro (helpers do set1582 da skill).
# Opens renders/cast1582.blend, removes the studio and builds three sets:
#   bedroom (origin), kitchen with hearth (x = 12), town square (x = 40).
# Run: blender -b renders/cast1582.blend -P set1582.py -- <out_dir|none> <samples> <width> <views> [save.blend]
#   views: bed_wide, bed_cal, kitchen_wide, square_wide (comma list)
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "none"
SAMPLES = int(argv[1]) if len(argv) > 1 else 32
WIDTH = int(argv[2]) if len(argv) > 2 else 540
VIEWS = argv[3].split(",") if len(argv) > 3 else ["bed_wide"]
SAVE = argv[4] if len(argv) > 4 else None
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "assets"); TEX = os.path.join(HERE, "tex")
sc = bpy.context.scene; rnd = random.Random(7)

for n in ("Plane", "Plane.001", "Key", "Fill", "RimL", "RimR", "Catch"):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)

# ================================================================ materials
def tex_mat(name, tex, scale, rough=None, tint=None, bump=0.5, wash=0.0):
    """Poly Haven texture, box-projected in object space (objects are built in metres around origin 0)."""
    m = bpy.data.materials.new(name); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale,) * 3; L(tc.outputs["Object"], mp.inputs["Vector"])
    d = os.path.join(A, "tex_" + tex)
    def img(kind, nc=False):
        f = next((os.path.join(d, x) for x in os.listdir(d) if f"_{kind}." in x), None)
        if not f: return None
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(f, check_existing=True)
        n.projection = "BOX"; n.projection_blend = 0.25
        if nc: n.image.colorspace_settings.name = "Non-Color"
        L(mp.outputs["Vector"], n.inputs["Vector"]); return n
    dif = img("Diffuse")
    if dif and tint:
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1
        L(dif.outputs["Color"], mx.inputs["A"]); mx.inputs["B"].default_value = (*tint, 1); L(mx.outputs["Result"], b.inputs["Base Color"])
    elif dif: L(dif.outputs["Color"], b.inputs["Base Color"])
    if dif and wash:                                               # pull the photo toward a flat limewash colour
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; L(mp.outputs["Vector"], nz.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.70, 0.62, 0.50, 1); cr.color_ramp.elements[1].color = (0.86, 0.80, 0.68, 1)
        L(nz.outputs["Fac"], cr.inputs["Fac"])
        mw = nt.nodes.new("ShaderNodeMix"); mw.data_type = "RGBA"; mw.inputs["Factor"].default_value = wash
        src = b.inputs["Base Color"].links[0].from_socket
        L(src, mw.inputs["A"]); L(cr.outputs["Color"], mw.inputs["B"]); L(mw.outputs["Result"], b.inputs["Base Color"])
    r = img("Rough", True)
    if r and rough is None: L(r.outputs["Color"], b.inputs["Roughness"])
    else: b.inputs["Roughness"].default_value = rough if rough is not None else 0.7
    n = img("nor_gl", True)
    if n:
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
        L(n.outputs["Color"], nm.inputs["Color"]); L(nm.outputs["Normal"], b.inputs["Normal"])
    return m

def plain(name, col, rough=0.5, metal=0.0, emit=0.0, coat=0.0):
    m = bpy.data.materials.new(name); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m

def image_mat(name, path, rough=0.75):
    m = bpy.data.materials.new(name); nt = m.node_tree; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path)
    b = nt.nodes["Principled BSDF"]; nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    return m

# ================================================================ geometry helpers (world-space verts, origin 0)
def link(ob, parent=None):
    sc.collection.objects.link(ob)
    if parent: ob.parent = parent
    return ob

def box(name, c, s, mat, bevel=0.2, parent=None, rot=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    M = Matrix.Translation(c) @ (rot.to_4x4() if rot else Matrix.Identity(4)) @ Matrix.Diagonal((*s, 1))
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me), parent); me.materials.append(mat)
    if bevel:
        bv = ob.modifiers.new("b", "BEVEL"); bv.width = min(min(s) * bevel, 0.015); bv.segments = 2
    return ob

def mesh(name, verts, faces, mat, parent=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    ob = link(bpy.data.objects.new(name, me), parent); me.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return ob

def quad(name, pts, mat, parent=None):
    return mesh(name, pts, [(0, 1, 2, 3)], mat, parent)

def cyl(name, c, r, h, mat, verts=24, parent=None, r2=None, rot=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r if r2 is None else r2, depth=h)
    M = Matrix.Translation(c) @ (rot.to_4x4() if rot else Matrix.Identity(4))
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me), parent); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return ob

def sphere(name, c, s, mat, parent=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*s, 1)), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me), parent); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return ob

def place(asset, loc, rot_z=0.0, scale=1.0, name=None, keep=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(A, asset, asset + ".gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    if keep:
        for o in [o for o in new if not any(k in o.name for k in keep)]:
            new.remove(o); bpy.data.objects.remove(o, do_unlink=True)
    root = bpy.data.objects.new(name or ("P_" + asset), None); sc.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rot_z)); root.scale = (scale,) * 3
    return root

M_CLAY = plain("ClayGlaze", (0.36, 0.17, 0.07), 0.3, coat=0.5)
def clay(root):
    """Re-skin a prop as plain brown glazed earthenware (the scanned jug has a modern flower print)."""
    for o in root.children_recursive:
        if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(M_CLAY)
    return root

def picture(name, path, c, w, h, normal="-y"):
    x, y, z = c
    if normal == "-y": pts = [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)]
    elif normal == "+x": pts = [(x, y + w / 2, z - h / 2), (x, y - w / 2, z - h / 2), (x, y - w / 2, z + h / 2), (x, y + w / 2, z + h / 2)]
    else: pts = [(x, y - w / 2, z - h / 2), (x, y + w / 2, z - h / 2), (x, y + w / 2, z + h / 2), (x, y - w / 2, z + h / 2)]
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in pts]; f = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
    for l, cc in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): l[uv].uv = cc
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me)); me.materials.append(image_mat(name, path)); return ob

def point(name, loc, energy, col, soft=0.05):
    l = bpy.data.lights.new(name, "POINT"); l.energy = energy; l.color = col; l.shadow_soft_size = soft
    o = link(bpy.data.objects.new(name, l)); o.location = loc; return o

def area(name, loc, target, size, energy, col=(1, 1, 1)):
    l = bpy.data.lights.new(name, "AREA"); l.size = size; l.energy = energy; l.color = col
    o = link(bpy.data.objects.new(name, l)); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
# ================================================================ world: sky + sun
w = sc.world.node_tree; wn = w.nodes; bg = wn.get("Background")
try:
    sky = wn.new("ShaderNodeTexSky")
    for t in ("NISHITA", "MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "HOSEK_WILKIE"):
        try: sky.sky_type = t; break
        except Exception: pass
    for attr, val in (("sun_elevation", math.radians(28)), ("sun_rotation", math.radians(200)), ("altitude", 300.0), ("air_density", 1.0), ("dust_density", 1.5)):
        try: setattr(sky, attr, val)
        except Exception: pass
    w.links.new(sky.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.35
except Exception as e:
    print("sky fallback", e); bg.inputs["Color"].default_value = (0.55, 0.7, 0.95, 1); bg.inputs["Strength"].default_value = 0.8
sun_d = bpy.data.lights.new("Sun", "SUN"); sun_d.energy = 4.0; sun_d.color = (1.0, 0.9, 0.75); sun_d.angle = math.radians(1.5)
sun = link(bpy.data.objects.new("Sun", sun_d)); sun.rotation_euler = (math.radians(-62), 0, math.radians(200))
sun.rotation_euler = (math.radians(55), 0, math.radians(160))


# ================================================================ CALÇADA (eixo X), moça anda em +X
SOLA_Z = -0.008                     # a sola do tênis fica 8 mm abaixo do pé: o chão desce 8 mm para ela pisar em cima
M_CALC = tex_mat("Calcada", "concrete_pavers", 0.9, bump=0.8, tint=(0.95, 0.93, 0.9))
M_ASF = tex_mat("Asfalto", "asphalt_02", 0.35, bump=0.8)
M_MEIOFIO = tex_mat("MeioFio", "concrete", 1.2, bump=0.6, tint=(0.9, 0.9, 0.88))
M_MURO = tex_mat("Muro", "painted_plaster_wall", 0.45, bump=0.6, tint=(1.0, 0.86, 0.62))
M_MURO2 = tex_mat("Muro2", "yellow_plaster_02", 0.45, bump=0.6, tint=(0.75, 0.9, 0.95))
M_MURO3 = tex_mat("Muro3", "beige_wall_001", 0.45, bump=0.6)
M_GRAMA = plain("Canteiro", (0.17, 0.12, 0.07), 0.95)
X0, X1 = -14.0, 14.0
box("Calcada", Vector((0, 0.35, SOLA_Z - 0.06)), Vector((X1 - X0, 2.7, 0.12)), M_CALC, bevel=0)
box("MeioFio", Vector((0, -1.06, SOLA_Z - 0.09)), Vector((X1 - X0, 0.14, 0.18)), M_MEIOFIO, bevel=0.1)
box("Rua", Vector((0, -5.2, SOLA_Z - 0.2)), Vector((X1 - X0, 8.2, 0.1)), M_ASF, bevel=0)
box("CalcadaLonge", Vector((0, -10.4, SOLA_Z - 0.06)), Vector((X1 - X0, 2.4, 0.12)), M_CALC, bevel=0)
# muros e frentes de casa com portões (cores de bairro: creme, azul-claro, bege)
xs = [-14, -8.5, -3.2, 2.4, 8.0, 14]
mats = [M_MURO, M_MURO2, M_MURO3, M_MURO, M_MURO2]
for i in range(5):
    a, b = xs[i], xs[i + 1]
    box(f"Muro{i}", Vector(((a + b) / 2, 1.78, 1.05)), Vector((b - a - 0.02, 0.2, 2.1)), mats[i], bevel=0.05)
    box(f"MuroTopo{i}", Vector(((a + b) / 2, 1.78, 2.13)), Vector((b - a, 0.28, 0.06)), M_MEIOFIO, bevel=0.2)
    # casa atrás do muro
    box(f"Casa{i}", Vector(((a + b) / 2, 5.2, 2.4)), Vector((b - a - 1.0, 6.0, 4.8)), mats[(i + 2) % 5], bevel=0.02)
for gx in (-6.0, 0.2, 5.4, 10.8):
    place("large_iron_gate", (gx, 1.66, SOLA_Z), 0, 0.62, name=f"Portao{gx}")
# canteiro + jacarandá na calçada, postes no meio-fio
for tx in (-7.5, 4.0):
    box(f"Canteiro{tx}", Vector((tx, -0.55, SOLA_Z - 0.0)), Vector((1.0, 0.7, 0.02)), M_GRAMA, bevel=0)
    place("jacaranda_tree", (tx, -0.55, SOLA_Z), 30 + tx * 10, 0.55, name=f"Arvore{tx}")
    place("grass_medium_01", (tx + 0.2, -0.45, SOLA_Z), 0, 1.0)
place("modular_electricity_poles", (11.5, -0.95, SOLA_Z), 0, 1.0, name="Poste")
place("street_lamp_01", (9.0, -0.9, SOLA_Z), 90, 1.0, name="Luminaria")
place("metal_trash_can", (1.6, 1.45, SOLA_Z), 0, 1.0)
place("potted_plant_01", (-4.0, 1.5, SOLA_Z), 0, 1.0)
place("planter_box_01", (7.0, 1.45, SOLA_Z), 0, 1.0)
place("shrub_01", (-10.5, 1.35, SOLA_Z), 0, 1.0); place("shrub_02", (12.0, 1.35, SOLA_Z), 0, 1.0)
place("weed_plant_02", (-1.2, 1.62, SOLA_Z), 0, 1.0); place("water_manhole_cover", (2.8, -3.5, SOLA_Z - 0.15), 0, 1.0)
# sol de tarde clara: quente, sombras longas e suaves; céu dá o fill azul
sun_d.energy = 3.2; sun_d.angle = math.radians(3.0)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
bg.inputs["Strength"].default_value = 0.45

# ================================================================ personagem na calçada
moca = bpy.data.objects.get("Moca_rig")
if moca: moca.location = (0.0, 0.25, 0.0); moca.rotation_euler = (0, 0, math.radians(90))   # olhando para +X

cam = bpy.data.objects["Cam"]; cam.data.dof.use_dof = False
def aim(loc, tgt, lens):
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
SHOTS = {
    "rua_wide":  ((-3.2, -2.6, 1.5), (0.6, 0.6, 1.0), 28),
    "rua_tras":  ((-2.4, -1.0, 1.35), (0.0, 0.3, 0.9), 35),
    "calcanhar": ((-0.55, -0.15, 0.12), (0.0, 0.17, 0.05), 50),
}
for n in ("Catch",):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Punchy"
except Exception: pass
r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
r.resolution_x = WIDTH; r.resolution_y = int(WIDTH * 16 / 9); r.resolution_percentage = 100
if SAVE: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, SAVE))
if OUT != "none":
    os.makedirs(os.path.join(HERE, OUT), exist_ok=True)
    for v in VIEWS:
        aim(*SHOTS[v]); r.filepath = os.path.join(HERE, OUT, v + ".png")
        bpy.ops.render.render(write_still=True); print("RENDERED", v)
