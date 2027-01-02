# Lookdev do cachorro: vista de lado e 3/4 de frente. Uso: blender -b -P t_cao.py -- <saida> <spp> <escala> [lado|tres4]
import bpy, sys, os, math
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
a = sys.argv[sys.argv.index('--') + 1:]; OUT, SPP, RS = a[0], int(a[1]), float(a[2]); VISTA = a[3] if len(a) > 3 else 'lado'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
import cao as C
if os.environ.get('NOPELO') == '1': C.pelo = lambda ob: None
obs = C.construir()
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes
HDR = '/tmp/claude-0/s/911050853812/scratchpad/tiro/tex/urban_street_01_2k.hdr'
env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(HDR); w.node_tree.links.new(env.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = 0.9
m = bpy.data.materials.new('Chao'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.18, 0.17, 0.16, 1); b.inputs['Roughness'].default_value = 0.9
bpy.ops.mesh.primitive_plane_add(size=6); bpy.context.object.data.materials.append(m)
def area(n, loc, size, e, col):
    l = bpy.data.lights.new(n, 'AREA'); l.size = size; l.energy = e; l.color = col; o = bpy.data.objects.new(n, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0.4)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
area('Key', (1.2, 1.4, 1.6), 1.2, 450, (1.0, 0.93, 0.84)); area('Rim', (-1.4, -0.8, 1.2), 1.0, 300, (0.9, 0.95, 1.0)); area('Fill', (0.8, -1.5, 0.6), 1.5, 120, (0.9, 0.92, 1.0))
cd = bpy.data.cameras.new('C'); cam = bpy.data.objects.new('C', cd); sc.collection.objects.link(cam); sc.camera = cam
if VISTA == 'lado': loc, tgt, lens = Vector((0.0, 1.9, 0.45)), Vector((0.0, 0, 0.40)), 50
else: loc, tgt, lens = Vector((0.95, 0.75, 0.62)), Vector((0.20, 0, 0.55)), 70
cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y = int(1080 * RS), int(1920 * RS) if VISTA != 'lado' else int(1080 * RS)
if VISTA == 'lado': r.resolution_x = int(1920 * RS)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = float(os.environ.get('EXPO', 0))
r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 2))
os.makedirs(OUT, exist_ok=True); r.filepath = os.path.join(OUT, 'cao_%s.png' % VISTA); bpy.ops.render.render(write_still=True); print('OK', VISTA)
