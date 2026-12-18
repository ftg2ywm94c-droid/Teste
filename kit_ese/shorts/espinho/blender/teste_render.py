# Teste de custo: renderiza o cenário do quadro aprovado (8,7 s) no próprio Blender 5.2 (Cycles, CPU), sem personagem.
#   blender -b -P shorts/espinho/blender/teste_render.py -- <amostras> <saida.png>
import bpy, math, os, sys, time
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; SPP = int(a[0]); OUT = a[1]
HERE = os.path.dirname(os.path.abspath(__file__)); PUB = os.path.normpath(os.path.join(HERE, "..", "..", "..", "public"))
bpy.ops.wm.read_factory_settings(use_empty=True)
for n, p in [("cidade", (0, 0, 0)), ("carro_esporte_vermelho", (-3.3, 0, 6.5)), ("carro_seda_verde", (0.2, 0, -7.6))]:
    bpy.ops.import_scene.gltf(filepath=os.path.join(PUB, "models", f"cena_{n}.glb"))
    for o in bpy.context.selected_objects:
        if o.parent is None: o.location = (p[0], -p[2], p[1])   # three (x, y, z) → Blender (x, -z, y)
B = lambda v: Vector((v[0], -v[2], v[1]))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.scene.collection.objects.link(cam)
pos, tgt = B((-7.82, 1.213, 9.79)), B((-2.85, 1.95, 0.4))
cam.location = pos; cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
cam.data.sensor_fit = "VERTICAL"; cam.data.angle = math.radians(43.5); bpy.context.scene.camera = cam
w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(PUB, "sky", "kloppenheim_06_puresky_2k.hdr"))
nt.links.new(env.outputs["Color"], nt.nodes["Background"].inputs["Color"]); nt.nodes["Background"].inputs["Strength"].default_value = 1.0
sun = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN")); bpy.context.scene.collection.objects.link(sun)
sun.data.energy = 4.0; sun.data.angle = math.radians(1.5); d = B((0.75, 0.55, 0.4)).normalized(); sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = SPP; s.cycles.use_denoising = True
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1080, 1920, 50
s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Punchy" if "AgX - Punchy" in [l.name for l in []] else "None"
s.render.filepath = OUT; t = time.time(); bpy.ops.render.render(write_still=True); print("TEMPO_RENDER", round(time.time() - t, 1), "s", SPP, "amostras")
