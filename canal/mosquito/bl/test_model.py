import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mosq_model as MM
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
root, body, head, prob, abd, LEGS, WINGS = MM.build(); MM.pose_rest(LEGS); MM.wings_rest(WINGS)
sc = bpy.context.scene; bpy.context.view_layer.update()
# chão: z do pé mais baixo
zs = [(o.matrix_world @ v.co).z for o in bpy.data.objects if o.type == "MESH" and "garra" in o.name for v in o.data.vertices]
zmin = min(zs); print("PE z mm", round(zmin * 1000, 2))
bpy.ops.mesh.primitive_plane_add(size=0.05, location=(0, 0, zmin))
pl = bpy.context.object; m = bpy.data.materials.new("chao"); m.use_nodes = True
b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.62, 0.42, 0.31, 1); b.inputs["Roughness"].default_value = 0.6
b.inputs["Subsurface Weight"].default_value = 0.3; pl.data.materials.append(m)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.6, 0.68, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
def area(loc, e, size=0.01, col=(1, 1, 1)):
    l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = size; l.color = col
    o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = loc
    d = Vector((0, 0, 0.001)) - Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
area((0.01, -0.012, 0.015), 0.006, col=(1, 0.93, 0.85)); area((-0.012, 0.01, 0.008), 0.004, col=(0.8, 0.88, 1)); area((-0.006, -0.002, 0.012), 0.002)
cd = bpy.data.cameras.new("c"); cd.lens = 55; cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.dof.use_dof = False; cd.clip_start = 0.0005; cd.clip_end = 1.0
sc.render.engine = "CYCLES"; sc.cycles.samples = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 32; sc.cycles.use_denoising = True
sc.render.resolution_x = 640; sc.render.resolution_y = 480; sc.view_settings.view_transform = "AgX"
out = os.path.dirname(os.path.abspath(__file__)) + "/test"
os.makedirs(out, exist_ok=True)
for i, (loc) in enumerate([(0.0025, -0.006, 0.0015), (0.0, -0.001, 0.013), (0.010, 0.004, 0.0015), (-0.008, -0.007, 0.004)]):
    cam.location = loc; d = Vector((-0.0005, 0, 0.0005)) - Vector(loc); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{out}/v{i}.png"; bpy.ops.render.render(write_still=True)
