# Flecha — quadro de teste T1 (beat 1, frame-herói 0,90 s): flecha em voo vista de baixo e de lado, alvo crescendo no centro.
#   blender -b -P t1_voo.py -- <saida_dir> [spp] [res_scale]
import bpy, sys, os, math
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; SPP = int(argv[1]) if len(argv) > 1 else 32; RS = float(argv[2]) if len(argv) > 2 else 1.0
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)
import flecha_obj as F
sc = bpy.context.scene; sc.render.fps = 30
sun, sd = F.campo(sun_strength=float(os.environ.get('SUN', 4.5)), hdri_strength=1.0, rot_z=math.radians(float(os.environ.get('ROTZ', 96))), sun_elev=12)
disc, legs = F.alvo(center=(0, 0, 1.37))
# voo: 31 m reais a 80 m/s mostrados em 1,55 s (0,25x) -> 20 m/s aparentes = 0,667 m por quadro; impacto no quadro 46,5
V = 31.0 / 1.55; T = 0.90; f0 = int(round(T * 30))
arrow = F.flecha()
def tip_at(t):            # ponta da flecha no tempo t (vídeo); arco de gravidade real comprimido: 2 cm no trecho
    d = V * (1.55 - t); u = t / 1.55
    return Vector((0.004, -d - 0.0, 1.37 + 0.02 * (1 - (2 * u - 1) ** 2) - 0.0)), u
for f in (f0 - 1, f0, f0 + 1):
    p, u = tip_at(f / 30); arrow.location = p; arrow.rotation_euler = (math.radians(35), math.radians(1.2 * (1 - 2 * u)), math.radians(90))
    arrow.keyframe_insert('location', frame=f); arrow.keyframe_insert('rotation_euler', frame=f)
cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam_d.lens = float(os.environ.get('LENS', 35)); cam_d.clip_start = 0.01; cam_d.sensor_fit = 'AUTO'
OFF = Vector((-0.025, -0.19, -0.07))
for f in (f0 - 1, f0, f0 + 1):
    p, u = tip_at(f / 30); cam.location = p + OFF
    dt = (Vector((0, 0, 1.37)) - cam.location).normalized(); dp = (p - cam.location).normalized()
    cam.rotation_euler = (dt * 0.42 + dp * 0.58).to_track_quat('-Z', 'Y').to_euler()     # ponta de um lado, alvo do outro, perto do centro
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
for fc in list(arrow.animation_data.action.fcurves if hasattr(arrow.animation_data.action, 'fcurves') else []) + list(cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, 'fcurves') else []):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'     # voo com velocidade constante dentro de 1 quadro (só para o borrão de movimento)
sc.frame_set(f0)
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = float(os.environ.get('FSTOP', 22)); cam_d.dof.focus_distance = (arrow.matrix_world.translation - cam.location).length + 0.01
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8
r.resolution_x, r.resolution_y = int(1080 * RS), int(1920 * RS); r.resolution_percentage = 100
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = float(os.environ.get('EXPO', 0.6)); r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 2))
# contato: a flecha ainda não toca o alvo; câmera fora de toda a geometria
exec(open('/home/user/Teste/tools/check_contact.py').read())
parts = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Flecha_')]
CK = ContactCheck(fps=30, tol_mm=0.0, unit_mm=1000)
for o in parts: CK.pair('flecha × alvo', o, [disc] + legs, mode='ray')
CK.camera(cam, parts + [disc] + legs + [bpy.data.objects['Chao']]); CK.frame(f0)
CK.report(os.path.join(OUT, 'contato_T1.md'), 'Contato — T1 (0,90 s, flecha em voo)')
print('DIST ponta-alvo m', round(-arrow.matrix_world.translation.y, 2), 'cam-ponta m', round((arrow.matrix_world.translation - cam.location).length, 3))
if os.environ.get('NORENDER'): sys.exit(0)
r.filepath = os.path.join(OUT, 'T1.png'); bpy.ops.render.render(write_still=True); print('OK T1')
