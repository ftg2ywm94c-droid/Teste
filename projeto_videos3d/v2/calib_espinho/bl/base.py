# C1 v3 (NÃO POSTAR): base do Blender. Materiais PBR de foto (Poly Haven, CC0) com projeção em caixa em metros (não estica),
# texto 3D com Poppins, placas desenhadas (PIL), personagem desenhado em plano que olha para a câmera.
import bpy, bmesh, math, os, mathutils
from mathutils import Vector as V
ROOT = "/home/user/Teste/projeto_videos3d"
PH = ROOT + "/assets/ph"; PH2 = "/home/user/Teste/teste_xavier/public"
FONT = "/home/user/Teste/teste_xavier/public/calib/Poppins-Bold.ttf"
TEX = ROOT + "/v2/calib_espinho/bl/tex"; os.makedirs(TEX, exist_ok=True)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
    sc.render.resolution_x, sc.render.resolution_y = 540, 960; sc.render.fps = 30
    sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
    sc.render.film_transparent = False
    return sc

def ph_path(name, kind):
    for base, res in [(PH, "2k"), (PH2 + "/corrida/ph", "1k"), (PH2 + "/carteiro/ph", "1k")]:
        p = f"{base}/{name}/{name}_{kind}_{res}.jpg"
        if os.path.exists(p): return p
    return None

_img = {}
def img(path, color=True):
    if path not in _img:
        im = bpy.data.images.load(path, check_existing=True); im.colorspace_settings.name = "sRGB" if color else "Non-Color"; _img[path] = im
    return _img[path]

def pbr(name, tex, tile=2.0, tint=None, sat=1.0, val=1.0, rough_mul=1.0, metal=0.0, nstr=0.6, spec=0.5):
    """material de foto em projeção de caixa nas coordenadas do objeto (metros): tile = metros por repetição"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    bs = N["Principled BSDF"]; bs.inputs["Metallic"].default_value = metal
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / tile,) * 3
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    def it(kind, color):
        p = ph_path(tex, kind)
        if not p: return None
        n = N.new("ShaderNodeTexImage"); n.image = img(p, color); n.projection = "BOX"; n.projection_blend = 0.25; L.new(mp.outputs["Vector"], n.inputs["Vector"]); return n
    d = it("diff", True); r = it("rough", False); nr = it("nor_gl", False)
    if d:
        out = d.outputs["Color"]
        if tint or sat != 1 or val != 1:
            hsv = N.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = sat; hsv.inputs["Value"].default_value = val; L.new(out, hsv.inputs["Color"]); out = hsv.outputs["Color"]
            if tint:
                mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
                L.new(out, mix.inputs[6]); mix.inputs[7].default_value = (*tint, 1); out = mix.outputs[2]
        L.new(out, bs.inputs["Base Color"])
    if r:
        mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = rough_mul; L.new(r.outputs["Color"], mm.inputs[0]); L.new(mm.outputs[0], bs.inputs["Roughness"])
    if nr:
        nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = nstr; L.new(nr.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], bs.inputs["Normal"])
    return m

def solid(name, col, rough=0.5, metal=0.0, emit=None, estr=0.0, alpha=1.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*col, 1); bs.inputs["Roughness"].default_value = rough; bs.inputs["Metallic"].default_value = metal
    if coat: bs.inputs["Coat Weight"].default_value = coat
    if emit: bs.inputs["Emission Color"].default_value = (*emit, 1); bs.inputs["Emission Strength"].default_value = estr
    if alpha < 1: bs.inputs["Alpha"].default_value = alpha
    return m

def imgmat(name, path, rough=0.5, emit=0.0, alpha=False, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(path, True); t.interpolation = "Cubic"
    nt.links.new(t.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough; bs.inputs["Metallic"].default_value = metal
    if alpha: nt.links.new(t.outputs["Alpha"], bs.inputs["Alpha"])
    if emit: nt.links.new(t.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emit
    return m

def hexc(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def link(o, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o); return o

def box(name, mn, mx, mat, bevel=0.0, coll=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = V((mn[i] + mx[i]) / 2 + v.co[i] * (mx[i] - mn[i]) for i in range(3))
    bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me), coll); me.materials.append(mat)
    if bevel > 0: md = o.modifiers.new("bv", "BEVEL"); md.width = bevel; md.segments = 2; md.limit_method = "ANGLE"
    for p in me.polygons: p.use_smooth = bevel > 0
    return o

def cyl(name, p, r, h, mat, verts=24, rot=(0, 0, 0), r2=None, coll=None):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r if r2 is None else r2, depth=h, location=(p[0], p[1], p[2] + h / 2), rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(mat)
    if coll: bpy.context.scene.collection.objects.unlink(o); coll.objects.link(o)
    for f in o.data.polygons: f.use_smooth = True
    o.data.shade_smooth() if hasattr(o.data, "shade_smooth") else None
    return o

def text3d(name, s, p, size, mat, rot=(math.pi / 2, 0, 0), extrude=0.01, align="CENTER", coll=None):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = "CENTER"
    o = link(bpy.data.objects.new(name, cu), coll); o.location = p; o.rotation_euler = rot; cu.materials.append(mat); return o

def plane(name, w, h, p, rot, mat, coll=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    for (x, y) in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]: bm.verts.new((x, 0, y))
    f = bm.faces.new(bm.verts); bm.to_mesh(me); bm.free()
    uv = me.uv_layers.new(); [setattr(uv.data[i], "uv", c) for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)])]
    o = link(bpy.data.objects.new(name, me), coll); o.location = p; o.rotation_euler = rot; me.materials.append(mat); return o
