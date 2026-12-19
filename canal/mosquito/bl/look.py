# vistas rápidas (workbench) da cena: -- out
import bpy, sys, os, math
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_shadows = True
for o in bpy.data.objects:
    if o.type == "CURVES": o.hide_render = True
cam = sc.camera; cam.data.lens = 30; cam.data.clip_start = 0.01
sc.render.resolution_x = 480; sc.render.resolution_y = 640
V = {"frente": ((0.2, -3.0, 1.2), (0.45, -0.2, 0.75)), "lado": ((2.0, -1.6, 1.1), (0.5, -0.1, 0.7)), "braco": ((0.95, -0.95, 1.05), (0.85, -0.25, 0.7))}
for k, (loc, tgt) in V.items():
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{out}/{k}.png"; bpy.ops.render.render(write_still=True)
