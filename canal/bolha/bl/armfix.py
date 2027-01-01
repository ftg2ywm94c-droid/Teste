# Abre os braços a partir do ombro (abdução) para a mão não entrar no quadril/short.
# Uso: blender -b IN.blend -P armfix.py -- OUT.blend BASE_GRAUS [extra.json]
import bpy, sys, json
from mathutils import Quaternion, Vector
from math import radians
argv=sys.argv[sys.argv.index('--')+1:]
out=argv[0]; base=float(argv[1]); extra=json.load(open(argv[2])) if len(argv)>2 else {}
arm=bpy.data.objects['Moca_rig']
cb=arm.animation_data.action.layers[0].strips[0].channelbag(arm.animation_data.action_slot)
for s,sg in (('L',-1),('R',1)):
    bn='upperarm01.'+s
    ax=(arm.data.bones[bn].matrix_local.to_3x3().inverted()@Vector((0,1,0))).normalized()
    fcs=sorted([fc for fc in cb.fcurves if fc.data_path==f'pose.bones["{bn}"].rotation_quaternion'],key=lambda c:c.array_index)
    for i in range(len(fcs[0].keyframe_points)):
        f=fcs[0].keyframe_points[i].co.x
        q=Quaternion([fc.keyframe_points[i].co.y for fc in fcs])
        deg=base+extra.get(s,{}).get(str(int(round(f))),0.0)
        q2=Quaternion(ax,sg*radians(deg))@q
        for fc,v in zip(fcs,q2):
            kp=fc.keyframe_points[i]; d=v-kp.co.y
            kp.co.y=v; kp.handle_left.y+=d; kp.handle_right.y+=d
    for fc in fcs: fc.update()
bpy.ops.wm.save_as_mainfile(filepath=out)
print('ARMFIX ok',base)
