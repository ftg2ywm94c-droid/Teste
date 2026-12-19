import bpy, sys, os
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; out, spp, w = a[0], int(a[1]), int(a[2])
views = [v.split(":") for v in a[3:]]
sc = bpy.context.scene; cam = sc.camera; cam.data.clip_start = 0.005
sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.render.resolution_x = w; sc.render.resolution_y = int(w * 16 / 9) // 2 * 2
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
for i, (loc, tgt, lens) in enumerate(views):
    loc = Vector(eval(loc)); tgt = Vector(eval(tgt)); cam.data.lens = float(lens)
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{out}_{i}.png"; bpy.ops.render.render(write_still=True)
