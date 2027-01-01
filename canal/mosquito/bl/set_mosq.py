# Sala de casa brasileira de tarde + a moça (mesma da bolha) sentada no sofá mexendo no celular.
# uso: blender -b ../bolha/renders/cast_bolha.blend -P set_mosq.py -- renders/set_mosq.blend
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "bolha"))
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = a[0] if a else None
sc = bpy.context.scene
def upd(): bpy.context.view_layer.update()
# ------------------------------------------------------------------ limpa o que era da bolha
for n in ("Plane", "Plane.001", "Catch", "Fill", "Key", "RimL", "RimR"):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
for n in ("Moca_TenisL", "Moca_TenisR", "Moca_Meia"):
    o = bpy.data.objects[n]; o.hide_render = True; o.hide_viewport = True
arm = bpy.data.objects["Moca_rig"]; body = bpy.data.objects["Moca_body"]
# roupa do episódio: camiseta amarelo-mostarda, short de moletom cinza
for m in bpy.data.materials:
    if m.name.startswith("AlgodaoVerdeAgua") or m.name.startswith("Jeans"):
        for nd in m.node_tree.nodes:
            for inp in nd.inputs:
                if inp.type == "RGBA" and inp.name in ("Base Color", "Color", "A", "B", "Color1", "Color2") and not inp.is_linked:
                    c = inp.default_value
                    if m.name.startswith("Algodao") and (c[1] > c[0]):              # tons verde-água -> mostarda
                        k = (c[0] + c[1] + c[2]) / 3 / 0.49
                        inp.default_value = (min(1, 0.70 * k), min(1, 0.42 * k), min(1, 0.05 * k), 1)
                    if m.name.startswith("Jeans") and (c[2] > c[0]):                 # azul jeans -> cinza mescla
                        k = (c[0] + c[1] + c[2]) / 3 / 0.21
                        inp.default_value = (min(1, 0.40 * k), min(1, 0.40 * k), min(1, 0.41 * k), 1)
# ------------------------------------------------------------------ pose sentada (pernas, tronco, braço apoiado, celular)
P = arm.pose.bones
def aim(pb, d):
    upd(); M = arm.matrix_world @ pb.matrix
    q = (M.to_3x3() @ Vector((0, 1, 0))).normalized().rotation_difference(Vector(d).normalized())
    h = M.translation.copy()
    pb.matrix = arm.matrix_world.inverted() @ Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ M
def rot_world(pb, axis, deg):
    upd(); h = arm.matrix_world @ pb.head
    R = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-h)
    pb.matrix = arm.matrix_world.inverted() @ R @ arm.matrix_world @ pb.matrix
for pb in P: pb.rotation_mode = "QUATERNION"
for s, sx in (("L", 1), ("R", -1)):
    aim(P["upperleg01." + s], (sx * 0.10, -1.0, 0.04))
    if P.get("upperleg02." + s): aim(P["upperleg02." + s], (sx * 0.10, -1.0, 0.04))
    aim(P["lowerleg01." + s], (sx * 0.05, -0.22, -1.0))
    if P.get("lowerleg02." + s): aim(P["lowerleg02." + s], (sx * 0.05, -0.22, -1.0))
    aim(P["foot." + s], (sx * 0.08, -0.75, -0.62))
# tronco levemente reclinado no encosto, cabeça baixa olhando o celular
for n in ("spine05", "spine04", "spine03"): rot_world(P[n], (1, 0, 0), -3.0)
for n in ("neck01", "neck02"):
    if P.get(n): rot_world(P[n], (1, 0, 0), 9.0)
rot_world(P["head"], (1, 0, 0), 12.0); rot_world(P["head"], (0, 0, 1), -6.0)
# braço esquerdo apoiado no braço do sofá (antebraço na horizontal, para frente)
aim(P["upperarm01.L"], (0.30, -0.18, -1.0))
if P.get("upperarm02.L"): aim(P["upperarm02.L"], (0.30, -0.18, -1.0))
aim(P["lowerarm01.L"], (0.10, -1.0, -0.02))
if P.get("lowerarm02.L"): aim(P["lowerarm02.L"], (0.10, -1.0, -0.02))
aim(P["wrist.L"], (0.06, -1.0, -0.12))
# braço direito segura o celular na frente do peito
aim(P["upperarm01.R"], (-0.22, -0.30, -1.0))
if P.get("upperarm02.R"): aim(P["upperarm02.R"], (-0.22, -0.30, -1.0))
aim(P["lowerarm01.R"], (0.42, -0.75, 0.55))
if P.get("lowerarm02.R"): aim(P["lowerarm02.R"], (0.42, -0.75, 0.55))
aim(P["wrist.R"], (0.25, -0.55, 0.80))
CURL = {"1": (8, 14, 10), "2": (18, 28, 18), "3": (24, 34, 22), "4": (28, 38, 24), "5": (32, 42, 26)}
for s in ("L", "R"):
    for f, angs in CURL.items():
        for j, ang in zip((1, 2, 3), angs):
            pb = P.get(f"finger{f}-{j}.{s}")
            if pb: pb.rotation_mode = "XYZ"; pb.rotation_euler = (math.radians(ang * (1.4 if s == "R" else 1.0)), 0, 0)
upd()
# ------------------------------------------------------------------ móveis (Poly Haven, CC0)
def imp(name, loc=(0, 0, 0), rz=0.0, scale=1.0):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, "assets", name, name + ".gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    rootp = bpy.data.objects.new(name + "_root", None); sc.collection.objects.link(rootp)
    for o in new:
        if o.parent is None: o.parent = rootp
    rootp.location = loc; rootp.rotation_euler = (0, 0, math.radians(rz)); rootp.scale = (scale,) * 3; upd()
    return rootp, new
SOFA, sofa_objs = imp("sofa_02", (0, 0, 0), 0)
for o in sofa_objs:
    if o.type != "MESH": continue
    for m in o.data.materials:
        if not m or m.get("_tec"): continue
        m["_tec"] = 1; nt = m.node_tree; bs = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]
        src = bs.inputs["Base Color"].links[0].from_socket if bs.inputs["Base Color"].is_linked else None
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MIX"; mx.inputs["Factor"].default_value = 0.85
        mx.inputs["B"].default_value = (0.30, 0.25, 0.20, 1)
        if src: nt.links.new(src, mx.inputs["A"])
        nt.links.new(mx.outputs["Result"], bs.inputs["Base Color"])
        if bs.inputs["Roughness"].is_linked: nt.links.remove(bs.inputs["Roughness"].links[0])
        bs.inputs["Roughness"].default_value = 0.9; bs.inputs["Sheen Weight"].default_value = 0.5
        if bs.inputs["Metallic"].is_linked: nt.links.remove(bs.inputs["Metallic"].links[0])
        bs.inputs["Metallic"].default_value = 0.0
def ray_down(x, y, objs):
    dg = bpy.context.evaluated_depsgraph_get(); best = None
    for o in objs:
        if o.type != "MESH": continue
        Mi = o.matrix_world.inverted(); org = Mi @ Vector((x, y, 3)); dr = (Mi.to_3x3() @ Vector((0, 0, -1))).normalized()
        ok, loc, nrm, idx = o.evaluated_get(dg).ray_cast(org, dr)
        if ok:
            z = (o.matrix_world @ loc).z
            if best is None or z > best: best = z
    return best
SEAT_Z = ray_down(0.2, -0.12, sofa_objs); ARM_Z = ray_down(0.83, 0.0, sofa_objs)
print("SOFA seat", SEAT_Z, "arm", ARM_Z)
# a moça senta no lado direito do sofá (o esquerdo dela, +X), braço esquerdo apoiado no braço do sofá
upd()
hc = (arm.matrix_world @ P["upperleg01.L"].head + arm.matrix_world @ P["upperleg01.R"].head) / 2
arm.location = (arm.location.x + (0.44 - hc.x), arm.location.y + (0.0 - hc.y), arm.location.z + (SEAT_Z + 0.045 - hc.z)); upd()
# apoia no braço do sofá: tronco inclina para a esquerda dela (+X), cabeça compensa
for n, g in (("spine03", 3.0), ("spine02", 3.0), ("spine01", 3.0)): rot_world(P[n], (0, 1, 0), g)
rot_world(P["head"], (0, 1, 0), -7.0); upd()
S = arm.matrix_world @ P["upperarm01.L"].head
Lu = (P["upperarm01.L"].tail - P["upperarm01.L"].head).length + ((P["upperarm02.L"].tail - P["upperarm02.L"].head).length if P.get("upperarm02.L") else 0)
E = Vector((0.80, S.y - 0.06, ARM_Z + 0.04)); d = (E - S)
aim(P["upperarm01.L"], d)
if P.get("upperarm02.L"): aim(P["upperarm02.L"], d)
upd(); e = arm.matrix_world @ P["lowerarm01.L"].head
fz = (ARM_Z + 0.035) - e.z                     # antebraço desce até encostar no braço do sofá
fa = Vector((-0.04, -1.0, max(-0.35, fz / 0.25)))
aim(P["lowerarm01.L"], fa)
if P.get("lowerarm02.L"): aim(P["lowerarm02.L"], fa)
aim(P["wrist.L"], (-0.02, -1.0, -0.05))
upd(); print("ELBOW", tuple(round(x, 3) for x in (arm.matrix_world @ P["lowerarm01.L"].head)), "WRIST", tuple(round(x, 3) for x in (arm.matrix_world @ P["wrist.L"].head)), "arm top", round(ARM_Z, 3))
# pés no chão: inclina a canela para frente até a planta encostar no piso
def feet_z():
    upd(); dg = bpy.context.evaluated_depsgraph_get(); e = body.evaluated_get(dg); me = e.to_mesh()
    z = min((body.matrix_world @ v.co).z for v in me.vertices if (body.matrix_world @ v.co).z < 0.35); e.to_mesh_clear(); return z
k = 0.22
for it in range(12):
    z = feet_z()
    if abs(z - 0.004) < 0.004: break
    k = max(0.0, k + (-(z - 0.004)) * 3.0)
    for s_, sx in (("L", 1), ("R", -1)):
        aim(P["lowerleg01." + s_], (sx * 0.05, -k, -1.0))
        if P.get("lowerleg02." + s_): aim(P["lowerleg02." + s_], (sx * 0.05, -k, -1.0))
        aim(P["foot." + s_], (sx * 0.08, -0.75, -0.62))
print("FEET z", round(feet_z(), 4), "k", round(k, 3))
# ------------------------------------------------------------------ celular na mão direita
bpy.ops.mesh.primitive_cube_add(size=1); ph = bpy.context.object; ph.name = "Celular"; ph.scale = (0.036, 0.0045, 0.075)
bv = ph.modifiers.new("bv", "BEVEL"); bv.width = 0.006; bv.segments = 4
pm = bpy.data.materials.new("CelularCorpo"); pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.02, 0.025, 1)
pm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.25; ph.data.materials.append(pm)
bpy.ops.mesh.primitive_plane_add(size=1); scr = bpy.context.object; scr.name = "CelularTela"; scr.scale = (0.033, 0.07, 1)
scr.rotation_euler = (math.radians(90), 0, 0); scr.location = (0, -0.0047, 0)
smat = bpy.data.materials.new("Tela"); nt = smat.node_tree; bs = nt.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1); bs.inputs["Emission Color"].default_value = (0.75, 0.85, 1.0, 1); bs.inputs["Emission Strength"].default_value = 1.6
bs.inputs["Roughness"].default_value = 0.08; scr.data.materials.append(smat); scr.parent = ph
upd()
w = arm.matrix_world @ P["wrist.R"].matrix
ph.matrix_world = w @ Matrix.Translation((0.0, 0.075, 0.028)) @ Euler((math.radians(-95), math.radians(0), math.radians(90)), "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((0.036, 0.0045, 0.075, 1.0))
mw = ph.matrix_world.copy(); ph.parent = arm; ph.parent_type = "BONE"; ph.parent_bone = "wrist.R"; upd(); ph.matrix_world = mw
# ------------------------------------------------------------------ sala: piso, paredes, janela, cortina, móveis
def tex_mat(name, tex, scale, tint=(1, 1, 1), rough=None, bump=0.3):
    m = bpy.data.materials.new(name); nt = m.node_tree; N = nt.nodes; L = nt.links.new; bs = N["Principled BSDF"]
    d = os.path.join(HERE, "assets", "tex_" + tex)
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale); L(tc.outputs["Object"], mp.inputs["Vector"])
    def img(kind, non_color=False):
        f = [x for x in os.listdir(d) if kind in x]
        if not f: return None
        n = N.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(os.path.join(d, f[0])); n.projection = "BOX"; n.projection_blend = 0.2
        if non_color: n.image.colorspace_settings.name = "Non-Color"
        L(mp.outputs["Vector"], n.inputs["Vector"]); return n
    dif = img("Diffuse"); rgh = img("Rough", True); nor = img("nor_gl", True)
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
    mx.inputs["B"].default_value = (*tint, 1); L(dif.outputs["Color"], mx.inputs["A"]); L(mx.outputs["Result"], bs.inputs["Base Color"])
    if rgh and rough is None: L(rgh.outputs["Color"], bs.inputs["Roughness"])
    else: bs.inputs["Roughness"].default_value = rough or 0.5
    if nor:
        nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump; L(nor.outputs["Color"], nm.inputs["Color"]); L(nm.outputs["Normal"], bs.inputs["Normal"])
    return m
def box(name, loc, size, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(mat); return o
FLOOR = bpy.data.materials.new("PisoPorcelanato"); _nt = FLOOR.node_tree; _N = _nt.nodes; _L = _nt.links.new; _bs = _N["Principled BSDF"]
_tc = _N.new("ShaderNodeTexCoord"); _br = _N.new("ShaderNodeTexBrick"); _br.offset = 0.0; _br.squash = 1.0
_br.inputs["Scale"].default_value = 1.0 / 0.6; _br.inputs["Brick Width"].default_value = 1.0; _br.inputs["Row Height"].default_value = 1.0
_br.inputs["Mortar Size"].default_value = 0.0035; _br.inputs["Color1"].default_value = (0.80, 0.74, 0.64, 1); _br.inputs["Color2"].default_value = (0.77, 0.71, 0.61, 1)
_br.inputs["Mortar"].default_value = (0.55, 0.50, 0.44, 1); _L(_tc.outputs["Object"], _br.inputs["Vector"])
_no = _N.new("ShaderNodeTexNoise"); _no.inputs["Scale"].default_value = 3.0; _L(_tc.outputs["Object"], _no.inputs["Vector"])
_mx = _N.new("ShaderNodeMix"); _mx.data_type = "RGBA"; _mx.blend_type = "OVERLAY"; _mx.inputs["Factor"].default_value = 0.12
_L(_br.outputs["Color"], _mx.inputs["A"]); _L(_no.outputs["Color"], _mx.inputs["B"]); _L(_mx.outputs["Result"], _bs.inputs["Base Color"])
_bs.inputs["Roughness"].default_value = 0.18; _bs.inputs["Coat Weight"].default_value = 0.2
WALL = tex_mat("ParedeBranca", "white_plaster_02", 0.8, (0.97, 0.94, 0.88), 0.85, 0.12)
_m = WALL.node_tree.nodes; _mixw = [n for n in _m if n.type == "MIX"][0]
_fl = _m.new("ShaderNodeMix"); _fl.data_type = "RGBA"; _fl.inputs["Factor"].default_value = 0.82; _fl.inputs["B"].default_value = (0.74, 0.70, 0.63, 1)
WALL.node_tree.links.new(_mixw.outputs["Result"], _fl.inputs["A"]); WALL.node_tree.links.new(_fl.outputs["Result"], _m["Principled BSDF"].inputs["Base Color"])
box("Piso", (0, -1.0, -0.01), (9, 9, 0.02), FLOOR)
box("ParedeFundo", (0, 0.62, 1.4), (9, 0.1, 2.8), WALL)
# parede da direita com janela (vão) — luz de tarde entra por ela
XW = 2.3
box("ParedeDirA", (XW, -0.9, 0.45), (0.12, 3.2, 0.9), WALL)            # peitoril
box("ParedeDirB", (XW, -0.9, 2.55), (0.12, 3.2, 0.5), WALL)             # verga
box("ParedeDirC", (XW, 0.35, 1.4), (0.12, 0.7, 2.8), WALL)
box("ParedeDirD", (XW, -2.25, 1.4), (0.12, 0.6, 2.8), WALL)
box("ParedeEsq", (-2.8, -1.0, 1.4), (0.1, 9, 2.8), WALL)
FR = bpy.data.materials.new("Esquadria"); FR.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.9, 0.9, 0.88, 1)
FR.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.35
for z in (0.92, 2.28): box("Esq_h%.2f" % z, (XW, -0.9, z), (0.08, 2.0, 0.04), FR)
for y in (-1.9, -0.9, 0.1): box("Esq_v%.1f" % y, (XW, y, 1.6), (0.08, 0.04, 1.4), FR)
# cortina de linho (dobras senoidais), meio aberta
CUR = tex_mat("CortinaLinho", "rough_linen", 3.0, (0.98, 0.95, 0.88), 0.8, 0.4)
nt = CUR.node_tree; bsc = nt.nodes["Principled BSDF"]; bsc.inputs["Subsurface Weight"].default_value = 0.0
bsc.inputs["Transmission Weight"].default_value = 0.35
for y0, y1 in ((0.05, 0.55), (-2.2, -1.75)):
    bm = bmesh.new(); nx, nz = 40, 30
    vs = [[bm.verts.new((XW - 0.12 - 0.035 * math.sin((i / nx) * (y1 - y0) / 0.07 * math.pi), y0 + (y1 - y0) * i / nx, 0.05 + 2.4 * k / nz)) for i in range(nx + 1)] for k in range(nz + 1)]
    for k in range(nz):
        for i in range(nx): bm.faces.new((vs[k][i], vs[k][i + 1], vs[k + 1][i + 1], vs[k + 1][i]))
    me = bpy.data.meshes.new("cortina"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("Cortina", me); sc.collection.objects.link(o)
    o.data.materials.append(CUR); [setattr(p, "use_smooth", True) for p in o.data.polygons]
    so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = 0.004
imp("modern_coffee_table_01", (-0.15, -1.30, 0), 90)
imp("side_table_01", (1.25, 0.05, 0), 0)
imp("ceramic_vase_02", (1.25, 0.05, 0.548), 0)
imp("potted_plant_02", (-1.35, 0.25, 0), 20, 1.15)
# ------------------------------------------------------------------ luz de tarde
def area(name, loc, tgt, size, energy, color):
    l = bpy.data.lights.new(name, "AREA"); l.energy = energy; l.size = size; l.color = color
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
sun = bpy.data.lights.new("SolTarde", "SUN"); sun.energy = 2.4; sun.color = (1.0, 0.80, 0.58); sun.angle = math.radians(2.5)
so = bpy.data.objects.new("SolTarde", sun); sc.collection.objects.link(so)
so.rotation_euler = (Vector((0.4, -0.2, 0.0)) - Vector((6, -2.5, 3.2))).to_track_quat("-Z", "Y").to_euler()
area("CeuJanela", (XW + 0.3, -0.9, 1.6), (0, -0.6, 0.9), 2.0, 110, (0.70, 0.82, 1.0))
area("FillCamera", (-1.2, -3.2, 1.7), (0.5, 0, 0.9), 2.5, 55, (1.0, 0.95, 0.9))
area("RimFundo", (-0.6, 0.45, 2.3), (0.6, -0.2, 1.0), 1.0, 45, (1.0, 0.9, 0.8))
w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.72, 0.85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.22
sc.render.engine = "CYCLES"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = -0.7
sc.render.resolution_x = 720; sc.render.resolution_y = 1280; sc.render.fps = 30
cam = bpy.data.objects["Cam"]; sc.camera = cam
if SAVE: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAVE))
