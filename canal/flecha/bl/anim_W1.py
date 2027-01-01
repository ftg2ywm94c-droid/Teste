# Flecha — mundo W1 (beat 1, 0,00–1,55 s): flecha de caça em voo, câmera viajando junto, alvo crescendo até o impacto.
#   blender -b -P anim_W1.py -- <saida> <f0> <f1> [passo]   (CHECK / CAMTEST / TT / RES / SPP: ver anim_comum.py)
# Câmera lenta 0,25x: 31 m de voo real a 80 m/s mostrados em 1,55 s (20 m/s aparentes). O travelling que acompanha a
# flecha é rolagem de fundo (regra 7); por cima dele, os movimentos numéricos do storyboard (M1 pico suave, M2 pico).
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'anim_comum.py')).read())
bpy.ops.wm.read_factory_settings(use_empty=True)
import flecha_obj as F
sc = bpy.context.scene; sc.render.fps = FPS
T_IMP = 1.55; V = 31.0 / T_IMP; ZC = 1.37
sun, sd = F.campo(sun_strength=4.5, hdri_strength=1.0, rot_z=math.radians(96), sun_elev=12)
disc, legs = F.alvo(center=(0, 0, ZC))
arrow = F.flecha()

def tip_at(t):
    """ponta da flecha no tempo t: voo reto para +Y com o arco de gravidade (2 cm no trecho), chega no alvo em T_IMP."""
    d = V * (T_IMP - t); u = min(1.0, max(0.0, t / T_IMP))
    return Vector((0.004, -d - 0.040, ZC + 0.02 * (1 - (2 * u - 1) ** 2))), u    # -4 cm: a face do alvo (espessura 8 cm)

def pose_flecha(t):
    p, u = tip_at(t)
    vib = 0.0030 * math.exp(-t / 0.9) * math.sin(2 * math.pi * 7.5 * t)             # paradoxo do arqueiro: ±3 mm amortecendo
    arrow.location = p + Vector((vib * 0.6, 0, vib))
    yaw = math.radians(90 + 0.35 * math.exp(-t / 0.9) * math.sin(2 * math.pi * 7.5 * t + 1.2))
    pitch = math.radians(1.2 * (1 - 2 * u))                                          # acompanha o arco
    arrow.rotation_euler = (math.radians(35) + 2 * math.pi * 1.1 * t, pitch, yaw)    # penas giram a flecha no próprio eixo
    return p

# câmera em coordenadas que andam com a ponta (travelling = rolagem); movimentos numéricos por cima
OFF = Vector((-0.025, -0.24, -0.055)); AHEAD = Vector((0.0, 0.45, 0.015))              # mira à frente (entre a ponta e o alvo)
MOVES = [
    Move(0.00, T_IMP, 'pico_suave', 'deriva (escala)', 'acerta', scale=1.12, lift=0.04),
    Move(0.90, T_IMP, 'pico', 'push-in no alvo', 'acerta', scale=1.45 / 1.12),
]
CAM = Rig(OFF, AHEAD, 35.0, MOVES)
if CAMTEST:
    camtest_md('W1', [('W1 (flecha em voo)', 0.0, 1.53, CAM)]); raise SystemExit
cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam_d.clip_start = 0.01; cam_d.sensor_fit = 'AUTO'; cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 22

def pose_cam(t):
    p = pose_flecha(t); L, T, N = CAM.at(t)
    cam.location = p + L; tgt = p + T
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = N
    cam_d.dof.focus_distance = (arrow.matrix_world.translation - cam.location).length + 0.01

render_setup(sc); r = sc.render
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.6

def key_at(f):           # chaves em f-0,5 / f / f+0,5 para o borrão de movimento de meio obturador
    for df in (-0.5, 0.0, 0.5):
        t = (f + df) / FPS; pose_cam(t)
        for ob, props in ((arrow, ('location', 'rotation_euler')), (cam, ('location', 'rotation_euler'))):
            for pr in props: ob.keyframe_insert(pr, frame=f + df)
        cam_d.keyframe_insert('lens', frame=f + df)

if CHECK:
    exec(open('/home/user/Teste/tools/check_contact.py').read())
    parts = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Flecha_')]
    CK = ContactCheck(fps=FPS, tol_mm=0.0, unit_mm=1000)
    for o in parts: CK.pair('flecha × alvo', o, [disc] + legs, mode='ray')
    CK.camera(cam, parts + [disc] + legs + [bpy.data.objects['Chao']])
    for f in range(A_F0, A_F1, int(os.environ.get('CHECK_STEP', 3))):
        pose_cam(f / FPS); bpy.context.view_layer.update(); CK.frame(f)
    CK.report(os.path.join(A_OUT, 'check_W1.md'), 'Contato — W1 (flecha em voo, quadros %d–%d)' % (A_F0, A_F1 - 1)); raise SystemExit

for f in lista_quadros():
    t = f / FPS
    r.filepath = os.path.join(A_OUT, ('tt_%05.2f.png' % t) if TT else ('f_%04d.png' % f))
    if os.path.exists(r.filepath) and not TT: continue
    if arrow.animation_data: arrow.animation_data_clear()
    if cam.animation_data: cam.animation_data_clear()
    if cam_d.animation_data: cam_d.animation_data_clear()
    key_at(f); sc.frame_set(f)
    bpy.ops.render.render(write_still=True); print('OK', f, flush=True)
