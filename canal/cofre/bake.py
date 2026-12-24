import bpy, os, math
OUT = os.path.dirname(bpy.data.filepath)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.device = 'CPU'
sc.world = sc.world or bpy.data.worlds.new('w')
BAKE = {'floor': 2048, 'ceiling': 1024, 'wallL': 1024, 'wallR': 1024, 'wallB': 512, 'vaultWall': 2048, 'cladding': 2048, 'frame': 1024, 'door': 1024,
        'columns': 1024, 'vFloor': 1024, 'vCeil': 512, 'vBack': 1024, 'vSide-1': 1024, 'vSide1': 1024, 'boxesL': 2048, 'boxesR': 2048, 'table': 512, 'shelves': 1024, 'hinge': 512, 'keypad': 256, 'wains-1': 1024, 'wains1': 1024, 'cash': 2048, 'drill': 512, 'bag': 512, 'timeLock': 256, 'lockCase': 256, 'pinRing': 1024}
for name, res in BAKE.items():
    ob = bpy.data.objects[name]
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    me = ob.data
    ao = me.uv_layers.get('AO') or me.uv_layers.new(name='AO'); me.uv_layers.active = ao
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.01, scale_to_bounds=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    img = bpy.data.images.new('ao_' + name, res, res); origs = list(me.materials); tmps = []
    for si, orig in enumerate(origs):
        tmp = orig.copy(); me.materials[si] = tmp; tmp.use_nodes = True; tmps.append(tmp)
        n = tmp.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; tmp.node_tree.nodes.active = n
    sc.cycles.bake_type = 'AO'; sc.render.bake.margin = 8
    bpy.ops.object.bake(type='AO')
    img.filepath_raw = os.path.join(OUT, 'ao_%s.png' % name); img.file_format = 'PNG'; img.save()
    for si, orig in enumerate(origs): me.materials[si] = orig
    for tmp in tmps: bpy.data.materials.remove(tmp)
    me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True
    ob.select_set(False); print('BAKED', name, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'vault.glb'), export_format='GLB', export_apply=True, export_yup=True, export_texcoords=True, export_normals=True, export_materials='EXPORT', export_image_format='NONE')
print('EXPORTED')
