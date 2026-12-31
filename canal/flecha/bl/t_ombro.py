# Flecha — quadros de teste T3 (5,00 s, lâminas cravadas no músculo), T4 (16,80 s, a rolha), T5 (22,40 s, o puxão).
#   blender -b -P t_ombro.py -- <saida_dir> <T3|T4|T5> [spp] [res_scale]
import bpy, sys, os, math, time
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; MODE = argv[1]; SPP = int(argv[2]) if len(argv) > 2 else 32; RS = float(argv[3]) if len(argv) > 3 else 1.0
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)
import ombro as O, flecha_obj as F
sc = bpy.context.scene
ST = {'T3': dict(pull=0.0, open_=0.0, sangue=0.0), 'T4': dict(pull=0.0, open_=0.0, sangue=0.0), 'T5': dict(pull=0.030, open_=1.0, sangue=1.0)}[MODE]
obs = O.construir(**ST); O.luzes_e_fundo()
tip = O.DEPTH - ST['pull']
cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam; cam_d.clip_start = 0.005
def look(loc, tgt, lens, fstop):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = lens
    cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = fstop; cam_d.dof.focus_distance = (Vector(tgt) - Vector(loc)).length
if MODE == 'T3':
    t = Vector((tip - 0.020, 0, 0.004)); look(t + Vector((-0.018, -0.095, 0.022)), t, 50, 11)
elif MODE == 'T4':
    t = Vector((0.026, 0, 0.0)); look(t + Vector((-0.02, -0.30, 0.03)), t, 50, 16)
else:
    t = Vector((tip - 0.012, 0, 0.0)); look(t + Vector((0.015, -0.11, -0.02)), t, 45, 11)
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8
r.resolution_x, r.resolution_y = int(1080 * RS), int(1920 * RS); r.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = float(os.environ.get('EXPO', 0.0))
r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 2))
# contato: flecha × tecido só pelo canal aberto (as lâminas ficam dentro das fendas que cortaram); vasos × haste encostam sem entrar; câmera fora
exec(open('/home/user/Teste/tools/check_contact.py').read())
CK = ContactCheck(fps=30, tol_mm=0.05, unit_mm=1000)
tecido = [obs[n] for n in ('Epiderme', 'Derme', 'Gordura', 'Musculo', 'Osso')]
parts = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Flecha_')]
for o in parts:
    CK.pair('flecha × tecido (%s)' % o.name.replace('Flecha_', ''), o, tecido, mode='ray')
    CK.pair('flecha × vasos (%s)' % o.name.replace('Flecha_', ''), o, obs['vasos'], mode='ray')
CK.pair('camiseta × haste', obs['camiseta'], [bpy.data.objects['Flecha_haste']], mode='ray')
CK.camera(cam, tecido + obs['vasos'] + parts + [obs['camiseta']]); CK.frame(0)
CK.report(os.path.join(OUT, 'contato_%s.md' % MODE), 'Contato — %s (flecha, canal, vasos, câmera)' % MODE)
if os.environ.get('NORENDER'): sys.exit(0)
t0 = time.time(); r.filepath = os.path.join(OUT, '%s.png' % MODE); bpy.ops.render.render(write_still=True); print('OK %s %.0f s' % (MODE, time.time() - t0))
