# câmera lateral baixa que acompanha o quadril: para julgar contato do tênis com o chão
import bpy, sys
from mathutils import Vector
sc = bpy.context.scene; arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
cd = bpy.data.cameras.new("SideCam"); cd.lens = 35; cam = bpy.data.objects.new("SideCam", cd); sc.collection.objects.link(cam)
for f in range(1, 220):
    sc.frame_set(f); r = arm.matrix_world @ arm.pose.bones["root"].head
    cam.location = (r.x, r.y - 2.4, 0.35); cam.rotation_euler = (1.5, 0, 0); cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
sc.camera = cam
for m in sc.timeline_markers: m.camera = cam
exec(open("preview_fast.py").read())
