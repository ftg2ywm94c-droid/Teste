# Pose da abelha no Blender: abdômen curvado com a ponta no ferrão, patas plantadas por IK (CCD), asas dobradas ou abertas.
from mathutils import Vector, Quaternion, Matrix, Euler
import math, bpy
BEE = bpy.data.objects['bee']; OB = bpy.data.objects
TIPB = Vector((-0.62, 0, -0.075))
LEGS = [(k, s) for k in (1, 2, 3) for s in (1, -1)]
LA = {1: 0.26, 2: 0.29, 3: 0.34}
for o in OB:
    if o.type == 'EMPTY': o.rotation_mode = 'QUATERNION'
BEE.rotation_mode = 'QUATERNION'
def MW(o):
    m = o.matrix_parent_inverse @ o.matrix_basis
    return MW(o.parent) @ m if o.parent else m
def upd(): pass
def leg_objs(k, s):
    sn = 'L' if s > 0 else 'R'; return OB['leg%d%s_fe' % (k, sn)], OB['leg%d%s_ti' % (k, sn)], OB['leg%d%s_ta' % (k, sn)]
def foot(k, s):
    ta = leg_objs(k, s)[2]; return MW(ta) @ Vector((0, s * LA[k] * 1.12, 0))
def leg_base(k, s, tuck=0.0):
    fe, ti, ta = leg_objs(k, s); fwd = {1: 0.6, 2: 0.05, 3: -0.6}[k]
    fe.rotation_quaternion = Euler((-s * (0.7 + 0.6 * tuck), 0, -s * fwd * (1 - tuck)), 'ZXY').to_quaternion()
    ti.rotation_quaternion = Euler((-s * (0.9 + 0.8 * tuck), 0, 0)).to_quaternion()
    ta.rotation_quaternion = Euler((-s * (-0.4 + 0.5 * tuck), 0, 0)).to_quaternion()
def solve(k, s, target, it=14):
    chain = leg_objs(k, s)
    for n in range(it):
        for J in (chain[2], chain[1], chain[0]):
            jp = MW(J).translation; ef = foot(k, s)
            v1 = (ef - jp).normalized(); v2 = (target - jp).normalized()
            q = v1.rotation_difference(v2); jw = MW(J).to_quaternion(); pw = MW(J.parent).to_quaternion()
            nl = pw.inverted() @ q @ jw
            J.rotation_quaternion = J.rotation_quaternion.slerp(nl, 0.7 if J is not chain[0] else 0.5)
def pose_bee(curl, tip_target, pitch=0.0, wings='fold', lift=0.0, surf=None, feet=None, tuck=0.0, head=(0, 0, 0)):
    BEE.rotation_quaternion = Euler((0, -pitch, 0)).to_quaternion()
    OB['abd'].rotation_quaternion = Euler((0, curl, 0)).to_quaternion()
    OB['head'].rotation_quaternion = Euler(head).to_quaternion()
    BEE.location = (0, 0, 0)
    tip = MW(OB['abd']) @ TIPB; BEE.location = Vector(tip_target) - tip
    for nm in ('wingFL', 'wingFR', 'wingHL', 'wingHR'):
        s = 1 if nm.endswith('L') else -1; hind = nm[4] == 'H'
        if wings == 'fold': q = Euler((0, -0.08, s * (math.pi - (0.16 if not hind else 0.3)))).to_quaternion()
        elif wings == 'up': q = Euler((s * 0.9, -0.15, s * (1.15 if not hind else 1.35))).to_quaternion()
        else: q = Euler((s * 0.25, -0.1, s * (math.pi - 0.45))).to_quaternion()
        OB[nm].rotation_quaternion = q
    for o in OB:
        if o.name.startswith('scape'): s = 1 if o.name.endswith('L') else -1; o.rotation_quaternion = Euler((s * -0.15, 0.25, s * 0.25)).to_quaternion()
    for k, s in LEGS:
        leg_base(k, s, tuck)
        if surf is not None:
            f = foot(k, s); tgt = feet[(k, s)] if feet and (k, s) in feet else Vector((f.x, f.y, surf(f.x, f.y) + 0.006))
            solve(k, s, tgt)
    bpy.context.view_layer.update()
