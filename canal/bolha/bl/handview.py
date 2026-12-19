import bpy, sys, math
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:]
out=argv[0]; frames=[int(x) for x in argv[1].split(',')]
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO'; sc.display.shading.color_type='MATERIAL'
sc.render.resolution_x=400; sc.render.resolution_y=500; sc.render.resolution_percentage=100
for o in bpy.data.objects:
    if o.type=='MESH' and not (o.parent and o.parent.name=='Moca_rig'): o.hide_render=True
arm=bpy.data.objects['Moca_rig']
cam=bpy.data.cameras.new('hc'); co=bpy.data.objects.new('hc',cam); sc.collection.objects.link(co); sc.camera=co
cam.lens=50
for f in frames:
    sc.frame_set(f)
    hip=arm.matrix_world@arm.pose.bones['pelvis' if 'pelvis' in arm.pose.bones else 'root'].head
    fwd=Vector((1,0,0)); side=Vector((0,-1,0))
    for tag,d in (('front',fwd),('side',side)):
        co.location=hip+d*2.6+Vector((0,0,0.1))
        co.rotation_euler=(hip-co.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=f'{out}/h_{f:04d}_{tag}.png'; bpy.ops.render.render(write_still=True)
