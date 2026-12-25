# Ajudantes de material/malha/luz/render (copiados da base da farpa, aprovada). Unidade: metro.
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
    nt.links.new(coord if coord is not None else texco(nt), n.inputs['Vector'])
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
def sstep(a, b, x):
    if b == a: return 1.0 if x >= b else 0.0
    u = min(1.0, max(0.0, (x - a) / (b - a))); return u * u * (3 - 2 * u)
def lerp(a, b, k): return a + (b - a) * k
def light(kind, name, loc, energy, size, color, target):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size
    ob = bpy.data.objects.new(name, ld); COL.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return ob
# mundo A: janela quente à esquerda, contorno frio por trás, preenchimento suave
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(CAM); sc.camera = CAM
CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 24; CAM.data.clip_start = 0.0004; CAM.data.clip_end = 400; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 4.0
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SPP', 16)); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 16
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
RES = os.environ.get('RES', '540x960').split('x'); sc.render.resolution_x, sc.render.resolution_y = int(RES[0]), int(RES[1]); sc.render.resolution_percentage = 100
sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 4))
sc.render.fps = 30
def look(cam_loc, tgt, lens, focus=None, fstop=4.0, roll=0.0):
    CAM.location = Vector(cam_loc); q = (Vector(tgt) - Vector(cam_loc)).to_track_quat('-Z', 'Y')
    if roll: q = q @ Quaternion((0, 0, 1), math.radians(roll))
    CAM.rotation_euler = q.to_euler(); CAM.data.lens = lens
    CAM.data.dof.focus_distance = ((Vector(focus) if focus is not None else Vector(tgt)) - Vector(cam_loc)).length; CAM.data.dof.aperture_fstop = fstop
def hideo(o, h=True):
    if o is None: return
    o.hide_render = h; o.hide_viewport = h
    for c in o.children: hideo(c, h)
