import bpy, os, sys, json, math, time
from mathutils import Vector, Quaternion
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cena.py')).read())
from bpy_extras.object_utils import world_to_camera_view
OUTD = os.environ.get('OUTD', '/tmp/claude-0/-home-user-Teste/75ff0b99-2c2f-5544-a27b-445f0a9300f0/scratchpad/abelha/cy')
os.makedirs(OUTD, exist_ok=True)
AXB = Vector((-0.32, 0, 1)).normalized(); SLb = 0.21
stg = bpy.data.objects['sting']; parts = {c.name: c for c in stg.children}
def set_sting(depth):
    stg.rotation_mode = 'QUATERNION'; stg.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(AXB); stg.location = AXB * (SLb - depth)
def show_after_tear(on):
    for k, o in parts.items():
        if k.startswith('torn') or k in ('sac', 'duct', 'glandL', 'glandR', 'muscBL', 'muscBR', 'plateL', 'plateR'): o.hide_render = not on
    parts['muscBL'].hide_render = True; parts['muscBR'].hide_render = True
def hide_bee(h):
    def rec(o):
        o.hide_render = h
        for c in o.children: rec(c)
    rec(bpy.data.objects['bee'])
bpy.data.objects['front'].hide_render = True
def cam_to(pos3, tgt3, fov=30):     # coordenadas do three.js -> Blender
    p = Vector((pos3[0], -pos3[2], pos3[1])); t = Vector((tgt3[0], -tgt3[2], tgt3[1]))
    cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 12 / math.tan(math.radians(fov / 2))
    cam.data.dof.focus_distance = (t - p).length; cam.data.dof.aperture_fstop = 0.3
    rim.location = t + Vector((-0.3, -0.15, 0.45)); rim.rotation_euler = (t - rim.location).to_track_quat('-Z', 'Y').to_euler()
    fil.location = p + Vector((-0.45, 0.1, 0.55)); fil.rotation_euler = (t - fil.location).to_track_quat('-Z', 'Y').to_euler()
    return t
def venom(d, s, e):
    o = bpy.data.objects['venom']; tip = AXB * (SLb - 0.16) + (-AXB) * SLb
    r = 0.012 + 0.07 * s; o.scale = (r, 1, r * 0.8); o.location = (tip.x, 0, tip.z + 0.01)
def shaft_ven(v, ph):
    n = bpy.data.materials['shaft'].node_tree.nodes; n['VEN'].outputs[0].default_value = v; n['PH'].outputs[0].default_value = ph
def sac_glow(e): bpy.data.materials['sac'].node_tree.nodes['SACB'].inputs['Emission Strength'].default_value = e
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pose.py')).read())
def cam_b(p, t, fov=30, fst=0.3):
    p = Vector(p); t = Vector(t); cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 12 / math.tan(math.radians(fov / 2))
    cam.data.dof.focus_distance = (t - p).length; cam.data.dof.aperture_fstop = fst
    rim.location = t + Vector((-0.6, 0.7, 0.6)); rim.rotation_euler = (t - rim.location).to_track_quat('-Z', 'Y').to_euler(); rim.data.size = 0.6; rim.data.energy = 2.0
    fil.location = p + Vector((-0.45, 0.1, 0.55)); fil.rotation_euler = (t - fil.location).to_track_quat('-Z', 'Y').to_euler()
    return t
SHOTS = {
  '12.8': dict(cam=([0.045, -0.078, 0.5], [0.028, -0.092, 0]), tear=False, ven=(1.5, 0.12, 0.2), sv=0.0, lab=[('ferrão', (0.035, 0, -0.08))]),
  '14':   dict(cam=([0.058, -0.105, 0.37], [0.038, -0.112, 0]), tear=False, ven=(1.8, 0.16, 0.2), sv=0.0, lab=[('ferrão', (0.035, 0, -0.08))]),
  '18.6': dict(cam=([0.0, 0.07, 1.25], [0.0, 0.06, 0]), tear=True, ven=(2.5, 0.45, 0.4), sv=0.15, lab=[]),
  '21.5': dict(cam=([0.04, 0.12, 0.95], [0.0, 0.1, 0]), tear=True, ven=(4.0, 0.75, 0.8), sv=0.15, lab=[('saco de veneno', None)]),
}
SHOTS['3.5'] = dict(bee=dict(curl=-0.55, depth=0.12, pitch=0.12, wings='fold'), front=True, camb=((-1.25, -3.0, 2.05), (0.58, 0.0, 0.3), 30, 2.2), tear=False, ven=(1, 0.0, 0), sv=0, lab=[])
SHOTS['3.5b'] = dict(bee=dict(curl=-0.55, depth=0.12, pitch=0.12, wings='fold'), front=True, camb=((2.45, -2.35, 1.9), (0.38, 0.0, 0.3), 30, 2.2), tear=False, ven=(1, 0.0, 0), sv=0, lab=[])
SHOTS['16.6'] = dict(bee=dict(curl=-0.3, depth=0.16, pitch=-0.05, wings='up', pull=0.09), front=False, camb=((0.02, -0.85, 0.06), (-0.01, 0.0, 0.0), 34, 0.8), tear=False, ven=(1, 0.3, 0), sv=0.1, lab=[])
want = sys.argv[sys.argv.index('--') + 1].split(',')
meta = {}
for k in want:
    S = SHOTS[k]; show_after_tear(S['tear']); venom(*S['ven']); shaft_ven(S['sv'], 3.0); sac_glow(0.35 if S['tear'] else 0)
    bpy.data.objects['front'].hide_render = not S.get('front', False)
    if 'bee' in S:
        B = S['bee']; set_sting(B['depth']); hide_bee(False)
        bulb = AXB * (SLb - B['depth'])
        pose_bee(B['curl'], bulb + AXB * (0.012 + B.get('pull', 0)), B.get('pitch', 0), B.get('wings', 'fold'), surf=armz)
        if B.get('lift'):
            bpy.data.objects['bee'].location.z += B['lift']
            for kk, ss in LEGS: solve(kk, ss, Vector((foot(kk, ss).x, foot(kk, ss).y, 0.006)))
    else: set_sting(0.16); hide_bee(True)
    t = cam_b(*S['camb']) if 'camb' in S else cam_to(*S['cam'])
    bpy.context.view_layer.update()
    labs = []
    for txt, wp in S['lab']:
        if wp is None:
            o = parts['sac']; vs = [o.matrix_world @ v.co for v in o.data.vertices]; wp = sum(vs, Vector()) / len(vs); du, dv = 0.36, -0.02
        else: du, dv = 0.24, 0.0
        c = world_to_camera_view(sc, cam, Vector(wp)); labs.append([txt, c.x + du, 1 - c.y + dv])
    meta[k] = labs
    if not os.environ.get('NORENDER'):
        sc.render.filepath = os.path.join(OUTD, 'c_%s.png' % k); t0 = time.time(); bpy.ops.render.render(write_still=True); print('FRAME', k, round(time.time() - t0, 1))
json.dump(meta, open(os.path.join(OUTD, 'labels.json'), 'w'), ensure_ascii=False)
