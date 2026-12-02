# V27: reduz os modelos CC0 do Poly Haven (árvores, moitas, capim) para GLB leves: junta as malhas, decima até o alvo de
# triângulos e reduz as texturas para 512 px (JPEG embutido). Uso: blender -b -P blender/reduzir27.py -- <pasta_ph> <saida>
import bpy, sys, os, glob
argv = sys.argv[sys.argv.index("--") + 1:]; SRC, DST = argv
ALVO = {'fir_tree_01': 22000, 'tree_small_02': 16000, 'island_tree_02': 16000, 'shrub_01': 4000, 'shrub_03': 4000, 'grass_medium_01': 1400,
        'grass_medium_02': 1400, 'fern_02': 2000, 'dead_tree_trunk': 4000, 'boulder_01': 2000}
for name, alvo in ALVO.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g = glob.glob(f'{SRC}/{name}/*.gltf')
    if not g: print('sem', name); continue
    bpy.ops.import_scene.gltf(filepath=g[0])
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs)
    import bmesh, random
    random.seed(27)
    def is_leaf(o): return any(m and any(k in m.name.lower() for k in ('leaves', 'leaf', 'twig', 'needle', 'grass', 'fern', 'shrub')) for m in o.data.materials)
    leaf_t = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs if is_leaf(o)); wood = [o for o in obs if not is_leaf(o)]
    wood_t = tris - leaf_t
    for o in obs:
        if is_leaf(o):   # folhas/agulhas/capim: tira cartões inteiros (ilhas) ao acaso, sem colapsar a forma
            keep = min(1.0, (alvo * 0.8) / max(leaf_t, 1))
            if keep < 0.98:
                bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); seen = set(); dele = []
                for f in bm.faces:
                    if f.index in seen: continue
                    isl = []; st = [f]
                    while st:
                        g = st.pop()
                        if g.index in seen: continue
                        seen.add(g.index); isl.append(g)
                        for e in g.edges:
                            for h in e.link_faces:
                                if h.index not in seen: st.append(h)
                    if random.random() > keep: dele += isl
                bmesh.ops.delete(bm, geom=dele, context='FACES'); bm.to_mesh(o.data); bm.free()
        else:
            r = min(1.0, (alvo * 0.2 if leaf_t else alvo) / max(wood_t, 1))
            if r < 0.98:
                md = o.modifiers.new('d', 'DECIMATE'); md.ratio = r
                bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
    print(name, 'folhas?', leaf_t, 'madeira', wood_t, [m.name for o in obs for m in o.data.materials if m])
    for im in bpy.data.images:
        if im.size[0] > 512: im.scale(512, int(512 * im.size[1] / im.size[0]))
    t2 = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs)
    bpy.ops.export_scene.gltf(filepath=f'{DST}/{name}.glb', export_format='GLB', export_image_format='AUTO', export_jpeg_quality=85)
    print('ok', name, tris, '->', t2, os.path.getsize(f'{DST}/{name}.glb') // 1024, 'KB')
