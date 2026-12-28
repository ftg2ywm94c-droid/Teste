# Quadros de teste do modelo do cachalote (sem personagem): lado, boca/dentes, 3/4 de frente.  blender -b -P baleia_teste.py -- <out> <lado|dentes|frente> [spp] [rs] [jaw]
import bpy, sys, os, math
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index('--') + 1:]; OUT, SHOT = argv[0], argv[1]
SPP = int(argv[2]) if len(argv) > 2 else 24; RS = float(argv[3]) if len(argv) > 3 else 0.4; JAW = float(argv[4]) if len(argv) > 4 else 32
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; os.makedirs(OUT, exist_ok=True)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cachalote_modelo.py')).read())
Wd = build_whale(Matrix.Translation((0, 0, 0.6)), JAW)
world = bpy.data.worlds.new('Ceu'); sc.world = world; wn = world.node_tree.nodes; sk = wn.new('ShaderNodeTexSky')
try: sk.sky_type = 'MULTIPLE_SCATTERING'
except Exception: pass
try: sk.sun_elevation = math.radians(38); sk.sun_rotation = math.radians(200); sk.sun_disc = False   # o sol é a lâmpada Sol

except Exception: pass
world.node_tree.links.new(sk.outputs[0], wn['Background'].inputs[0]); wn['Background'].inputs[1].default_value = 0.10
sd = bpy.data.lights.new('Sol', 'SUN'); sd.energy = 3.2; sd.angle = math.radians(1.5); so = bpy.data.objects.new('Sol', sd); sc.collection.objects.link(so); so.rotation_euler = (math.radians(52), 0, math.radians(200))
fl = bpy.data.lights.new('Fill', 'AREA'); fl.size = 6; fl.energy = 1500; fo = bpy.data.objects.new('Fill', fl); sc.collection.objects.link(fo); fo.visible_glossy = False
cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24
def look(loc, tgt, lens):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
if SHOT == 'lado': look((2.0, -13.5, 1.2), (0.8, 0, -0.2), 24)
elif SHOT == 'dentes': look((3.4, -1.9, -1.1), (3.0, 0, -1.9), 30)
else: look((9.5, -6.0, 1.0), (2.5, 0, -0.4), 28)
fo.location = cam.location + Vector((0, 0, 3)); fo.rotation_euler = (Vector((2, 0, 0)) - fo.location).to_track_quat('-Z', 'Y').to_euler()
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; r.resolution_x, r.resolution_y = int(1080 * RS), int(1920 * RS)
r.threads_mode = 'FIXED'; r.threads = 4; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
exec(open('/tmp/claude-0/-home-user-Teste/75ff0b99-2c2f-5544-a27b-445f0a9300f0/scratchpad/cach/dbg.py').read()) if os.environ.get('DBG') else None
r.filepath = os.path.join(OUT, 'baleia_%s.png' % SHOT); bpy.ops.render.render(write_still=True); print('OK')
