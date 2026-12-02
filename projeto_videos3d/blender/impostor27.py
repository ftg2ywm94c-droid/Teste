# V27: "impostores" da vegetação: cada modelo CC0 do Poly Haven (malha completa, sem redução) é renderizado no Blender de frente,
# câmera ortográfica, fundo transparente, luz suave de cima; vira PNG com alfa + o tamanho em metros (JSON). No three.js cada
# um vira dois planos cruzados. Uso: blender -b -P blender/impostor27.py -- <pasta_ph> <saida> nome1 nome2 ...
import bpy, sys, os, glob, json, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]; SRC, DST, NAMES = argv[0], argv[1], argv[2:]
meta = json.load(open(f'{DST}/impostores.json')) if os.path.exists(f'{DST}/impostores.json') else {}
for name in NAMES:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g = glob.glob(f'{SRC}/{name}/*.gltf'); bpy.ops.import_scene.gltf(filepath=g[0])
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    x0, x1 = min(p.x for p in pts), max(p.x for p in pts); y0, y1 = min(p.y for p in pts), max(p.y for p in pts); z0, z1 = min(p.z for p in pts), max(p.z for p in pts)
    w = max(x1 - x0, y1 - y0) * 1.04; h = (z1 - z0) * 1.03; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 32
    sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    H = 1536 if h > 3 else 768; W = max(64, int(H * w / h)); sc.render.resolution_x = W; sc.render.resolution_y = H
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(w, h); cam.location = (cx, cy - 50, (z0 + z1) / 2); cam.rotation_euler = (math.pi / 2, 0, 0)
    cam.data.clip_end = 200
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.6, 0.7, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 2.2; sun.rotation_euler = (0.6, 0.2, 0.4); sc.collection.objects.link(sun)
    sc.view_settings.view_transform = 'Standard'
    sc.render.filepath = f'{DST}/{name}.png'; bpy.ops.render.render(write_still=True)
    meta[name] = dict(w=round(w, 3), h=round(h, 3), base=round(z0, 3))
    json.dump(meta, open(f'{DST}/impostores.json', 'w'), indent=1); print('ok', name, W, H, meta[name])
