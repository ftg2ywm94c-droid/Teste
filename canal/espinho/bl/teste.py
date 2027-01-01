# Quadros de teste do espinho (trabalho leve, enquanto o tubarão renderiza): T1 espinho-herói na covinha do dedo,
# T2 face de fratura fibrosa do pedaço que sai com o galho, T3 corte interno (fragmento no canal + capilar + células).
# Uso: SHOT=T1 SPP=24 THREADS=1 RES=540x960 nice -n 19 blender -b -P teste.py -- <saida_dir>
import bpy, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'cena.py')).read())
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
exec(open(os.path.join(HERE, '..', '..', '..', 'tools', 'check_contact.py')).read())
OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/esp'
os.makedirs(OUT, exist_ok=True)
SHOT = os.environ.get('SHOT', 'T1')

def look(cam_loc, tgt, lens, focus=None, fstop=4.0, roll=0.0):
    CAM.location = cam_loc; q = (Vector(tgt) - Vector(cam_loc)).to_track_quat('-Z', 'Y')
    if roll: q = q @ Quaternion((0, 0, 1), math.radians(roll))
    CAM.rotation_euler = q.to_euler()
    CAM.data.lens = lens; CAM.data.dof.focus_distance = ((Vector(focus) if focus else Vector(tgt)) - Vector(cam_loc)).length; CAM.data.dof.aperture_fstop = fstop
def lights(a_on):
    for l, e in ((KEY, 5.5), (RIM, 1400), (FILL, 140), (FRONT, 110), (BOUNCE, 70)): l.data.energy = e * a_on
    for l, e in ((BKEY, 900), (BFILL, 450), (BRIM, 300)): l.data.energy = e * (1 - a_on)

def skin_z_below(x, y):
    """Altura da superfície da polpa (malha avaliada, com a covinha) no ponto (x, y), vindo de baixo."""
    dg = bpy.context.evaluated_depsgraph_get(); e = FINGER.evaluated_get(dg); m = e.to_mesh(); M = FINGER.matrix_world
    V = [M @ v.co for v in m.vertices]; F = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear()
    tr = BVHTree.FromPolygons(V, F); hit = tr.ray_cast(Vector((x, y, -5.0)), Vector((0, 0, 1)))
    return hit[0].z

FK = FINGER.data.shape_keys.key_blocks
for kb in FK[1:]: kb.value = 0.0
TILT = math.radians(8)
THORN.rotation_mode = 'QUATERNION'
THORN.rotation_quaternion = Quaternion((0, 1, 0), TILT) @ Quaternion((1, 0, 0), math.pi)   # ponta para cima, galho embaixo
CK = ContactCheck(fps=30, tol_mm=0.5)
FRAME = {'T1': 30, 'T2': 150, 'T3': 450}[SHOT]

if SHOT in ('T1', 'T2'):
    lights(1.0)
    FK['cone'].value = 1.0 if SHOT == 'T1' else 0.0
    bpy.context.view_layer.update()
    zs = skin_z_below(T_AT.x, T_AT.y)
    THORN.location = Vector((T_AT.x, T_AT.y, zs - 0.0015))
    for o in (THORN_TIP, THORN_SHAFT): o.hide_render = SHOT == 'T1'
    THORN_FULL.hide_render = SHOT != 'T1'          # ponta encostada no fundo da covinha (sem atravessar)
    bpy.context.view_layer.update()
    tip_w = THORN.location.copy(); ax = (THORN.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()   # da ponta para o galho
    if SHOT == 'T1':
        tgt = tip_w + ax * 0.32
        look(tip_w + Vector((0.32, -2.3, -0.02)), tgt, 50, tip_w, 2.8)
        CK.pair('espinho inteiro x polpa', THORN_FULL, [FINGER], mode='ray')
    else:
        THORN_TIP.hide_render = True                                   # a ponta ficou dentro da pele
        THORN.location = tip_w + ax * 0.38 + Vector((0.03, 0, 0))      # a mão puxou: a haste se afasta com o galho
        bpy.context.view_layer.update()
        fr = THORN.matrix_world @ (t_off(TZF) + Vector((0, 0, TZF)))
        look(fr + Vector((-0.3, -0.62, 0.3)), fr, 85, fr, 4.0)
        CK.pair('haste x polpa', THORN_SHAFT, [FINGER], mode='ray')
    CK.camera(CAM, [FINGER, THORN_SHAFT, TWIG] + ([THORN_FULL] if SHOT == 'T1' else []))
else:
    lights(0.0)
    for o in (THORN_TIP, THORN_SHAFT, TWIG): o.hide_render = True
    # células de defesa encostadas no fragmento: a membrana achata contra a madeira (sem atravessar)
    c0 = BX + F_TOP0; n = Vector((math.cos(A_F), 0.0, math.sin(A_F)))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); e = FRAG.evaluated_get(dg); m = e.to_mesh(); M = FRAG.matrix_world
    FT = BVHTree.FromPolygons([M @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear()
    used = []
    spots = [(0.10, 1), (0.22, 1), (0.33, 1), (0.08, -1), (0.20, -1), (0.31, -1), (0.42, 1)]
    for k, (s, side) in enumerate(spots):
        c = CELLS[k]; hideo(c, False); c.hide_viewport = False
        for ch in c.children: ch.hide_render = False
        bpy.context.view_layer.update(); r = max(c.dimensions) / 2 if max(c.dimensions) > 0 else 0.05
        base = c0 + D_F * s + Vector((0, -0.045 - 0.008 * (k % 2), 0))
        hit = FT.ray_cast(base + n * side * 0.4, -n * side)                # superfície do fragmento deste lado
        surf = hit[0] if hit[0] is not None else base
        c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = Vector((1, 0, 0)).rotation_difference(n * side)
        c.scale = (0.5, 0.8, 0.85)                                        # achatada na direção do fragmento
        c.location = surf + n * side * (r * 0.5 + 0.005)
        used.append(c)
    tgt = BX + F_TOP0 + D_F * 0.22 + Vector((0.12, 0, 0))
    look(tgt + Vector((-0.08, -2.4, 0.4)), tgt, 50, BX + F_TOP0 + D_F * 0.2 + Vector((0, -0.05, 0)), 0.8)
    for c in used: CK.pair('%s x fragmento' % c.name, c, [FRAG], mode='ray')
    CK.pair('fragmento x capilar', FRAG, [CAPW], mode='ray')
    CK.pair('fragmento x plexo', FRAG, [bpy.data.objects['plexus']], mode='ray')
    CK.camera(CAM, [EPID, DERM, CORNEUM, FRAG, CAPW] + used)

sc.frame_set(FRAME); bpy.context.view_layer.update()
CK.frame(FRAME)
CK.report(os.path.join(OUT, 'contato_%s.md' % SHOT), title='Teste de contato — espinho %s' % SHOT)
# pontos de tela para os zooms de contato
from bpy_extras.object_utils import world_to_camera_view
pts = {}
if SHOT == 'T1': pts['ponta na covinha'] = tip_w
if SHOT == 'T2': pts['face de fratura'] = fr
if SHOT == 'T3':
    pts['fragmento'] = BX + F_TOP0 + D_F * 0.2
    for c in used[:3]: pts[c.name] = c.location
import json
json.dump({k: list(world_to_camera_view(sc, CAM, Vector(v)))[:2] for k, v in pts.items()}, open(os.path.join(OUT, 'pontos_%s.json' % SHOT), 'w'))
sc.render.filepath = os.path.join(OUT, '%s.png' % SHOT)
bpy.ops.render.render(write_still=True)
print('TESTE OK', SHOT)
