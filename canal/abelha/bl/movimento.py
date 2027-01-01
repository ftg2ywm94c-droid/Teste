# Trecho em movimento (1,5 s) para checar cintilação do pelo com 11 amostras + denoise.
# Câmera: push-in lento com leve órbita (easing). Abelha: abdômen curvando e o ferrão entrando.
# Patas plantadas: alvos dos pés fixados no primeiro quadro.
import os, sys, math, time
sys.argv = [a for a in sys.argv[:sys.argv.index('--') + 1]] + ['3.5']
os.environ['NORENDER'] = '1'
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'teste.py')).read())
from mathutils import Vector
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 720, 1280, 100
sc.cycles.samples = int(os.environ.get('MSPP', 11)); sc.cycles.seed = 0; sc.cycles.use_animated_seed = False
N = int(os.environ.get('NFR', 45)); OUT = os.path.join(OUTD, os.environ.get('MOVD', 'mov')); os.makedirs(OUT, exist_ok=True)
def ease(t): return t * t * (3 - 2 * t)
P0, P1 = Vector((-1.25, -3.0, 2.05)), Vector((-0.95, -2.75, 1.8)); T0, T1 = Vector((0.58, 0.0, 0.3)), Vector((0.55, 0.0, 0.28))
feet = None
for i in range(N):
    u = ease(i / (N - 1))
    depth = 0.07 + 0.05 * u; curl = -0.48 - 0.07 * u
    set_sting(depth); bulb = AXB * (SLb - depth)
    pose_bee(curl, bulb + AXB * 0.012, 0.12, 'fold', surf=armz, feet=feet)
    if feet is None: feet = {(k, s): foot(k, s) for k, s in LEGS}
    cam_b(tuple(P0.lerp(P1, u)), tuple(T0.lerp(T1, u)), 30, 2.2)
    bpy.context.view_layer.update()
    f = os.path.join(OUT, 'f_%03d.png' % i)
    if os.path.exists(f) or (os.environ.get('ONLY') and i not in [int(x) for x in os.environ['ONLY'].split(',')]): continue
    sc.render.filepath = f; t0 = time.time(); bpy.ops.render.render(write_still=True); print('FR', i, round(time.time() - t0, 1), flush=True)
