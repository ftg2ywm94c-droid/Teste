import bpy, sys, math
f = sys.argv[sys.argv.index('--') + 1]; out = sys.argv[sys.argv.index('--') + 2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f)
sc = bpy.context.scene
bpy.ops.object.light_add(type='SUN', rotation=(0.9, 0.3, 0.6)); bpy.context.object.data.energy = 4
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.6, 0.75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
bpy.ops.object.camera_add(location=(0.35, -1.25, 1.55)); cam = bpy.context.object; sc.camera = cam
c = cam.constraints.new('TRACK_TO'); e = bpy.data.objects.new('t', None); e.location = (0, 0, 1.45); sc.collection.objects.link(e); c.target = e
cam.data.lens = 50
sc.render.resolution_x, sc.render.resolution_y = 360, 540
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
