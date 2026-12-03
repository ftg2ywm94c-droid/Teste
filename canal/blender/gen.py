import bpy, sys, os, json
args = json.loads(sys.argv[sys.argv.index('--') + 1])
from bl_ext.user_default.mpfb.services.humanservice import HumanService
U = '/root/.config/blender/4.2/extensions/.user/user_default/mpfb/data/'
bpy.ops.wm.read_factory_settings(use_empty=True)
macro = {"gender": 1.0, "age": args.get('age', 0.5), "muscle": args.get('muscle', 0.55), "weight": args.get('weight', 0.5), "proportions": 0.6,
         "height": args.get('height', 0.55), "cupsize": 0.5, "firmness": 0.5, "race": args['race']}
bm = HumanService.create_human(macro_detail_dict=macro)
HumanService.add_builtin_rig(bm, "game_engine", import_weights=True)
HumanService.set_character_skin(U + 'skins/%s/%s.mhmat' % (args['skin'], args['skin']), bm, skin_type="MAKESKIN")
def add(p, t):
    HumanService.add_mhclo_asset(U + p, bm, asset_type=t, subdiv_levels=0, material_type="MAKESKIN")
if not args.get('nohead'):
    add('eyes/high-poly/high-poly.mhclo', 'Eyes')
    add('eyebrows/%s/%s.mhclo' % (args['brow'], args['brow']), 'Eyebrows')
    add('eyelashes/eyelashes01/eyelashes01.mhclo', 'Eyelashes')
if args.get('hair'): add('hair/%s/%s.mhclo' % (args['hair'], args['hair']), 'Hair')
for c in args['clothes']: add('clothes/%s/%s.mhclo' % (c, c), 'Clothes')
if args.get('nohead') and False:
    import bmesh
    gi = bm.vertex_groups['head'].index
    me = bm.data; b = bmesh.new(); b.from_mesh(me); dl = b.verts.layers.deform.active
    kill = [v for v in b.verts if v[dl].get(gi, 0) > 0.35]
    bmesh.ops.delete(b, geom=kill, context='VERTS'); b.to_mesh(me); b.free(); print('DELETED', len(kill))
def shell(name, keep_fn, off, hole=None):
    import bmesh
    ob = bm.copy(); ob.data = bm.data.copy(); ob.name = name; bpy.context.scene.collection.objects.link(ob)
    if ob.data.shape_keys:
        bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        bpy.ops.object.shape_key_remove(all=True, apply_mix=True); ob.select_set(False)
    for m in list(ob.modifiers):
        if m.type != 'ARMATURE': ob.modifiers.remove(m)
    names = {g.index: g.name for g in ob.vertex_groups}
    b = bmesh.new(); b.from_mesh(ob.data); dl = b.verts.layers.deform.active
    b.normal_update()
    kill = []
    for v in b.verts:
        w = {names[i]: x for i, x in v[dl].items()}
        if w.get('body', 0) < 0.5 or not keep_fn(w): kill.append(v)
    bmesh.ops.delete(b, geom=kill, context='VERTS')
    if hole:
        kf = [f for f in b.faces if hole(f.calc_center_median())]
        bmesh.ops.delete(b, geom=kf, context='FACES')
        bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
        cz = EZ - 0.002
        for v in b.verts:
            if v.is_boundary and v.co.y < EY + 0.04 and abs(v.co.z - cz) < 0.05 and abs(v.co.x) < 0.1:
                dx, dz = v.co.x / RX, (v.co.z - cz) / RZ; r = (dx * dx + dz * dz) ** 0.5
                if 0.3 < r < 1.7: v.co.x, v.co.z = v.co.x / r, cz + (v.co.z - cz) / r
    b.normal_update()
    for v in b.verts: v.co += v.normal * off(v.co)
    b.to_mesh(ob.data); b.free()
    ob.data.materials.clear(); mt = bpy.data.materials.new(name); ob.data.materials.append(mt)
    print('SHELL', name, len(ob.data.vertices))
if args.get('balaclava'):
    eyes = [o for o in bpy.data.objects if o.name.endswith('high-poly')][0]
    ev = [eyes.matrix_world @ v.co for v in eyes.data.vertices]
    ez = sum(v.z for v in ev) / len(ev); ey = min(v.y for v in ev); print('EYE', ez, ey)
    def keepH(w): return w.get('head', 0) + w.get('neck_01', 0) > 0.25 and w.get('clavicle_l', 0) + w.get('clavicle_r', 0) < 0.5
    global EZ, EY, RX, RZ
    EZ, EY, RX, RZ = ez, ey, 0.066, 0.0175
    def holeE(c): return c.y < ey + 0.03 and ((abs(c.x) / RX) ** 2 + ((c.z - ez + 0.002) / RZ) ** 2) < 1
    shell('balaclava', keepH, lambda co: 0.0045 + 0.004 * max(0, min(1, (co.z - ez - 0.03) / 0.08)), holeE)
if args.get('gloves'):
    def keepG(w): return sum(x for k, x in w.items() if any(k.startswith(p) for p in ('hand', 'index', 'middle', 'ring', 'pinky', 'thumb'))) > 0.3
    shell('gloves', keepG, lambda co: 0.0022)
for o in bpy.data.objects: print('OBJ', o.type, o.name, len(o.data.vertices) if o.type == 'MESH' else '', [m.name for m in o.material_slots] if o.type == 'MESH' else '')
bpy.ops.export_scene.gltf(filepath=args['out'], export_format='GLB', export_skins=True, export_apply=True, export_animations=False, export_morph=False, export_yup=True, export_tangents=False)
print('EXPORTED', args['out'], os.path.getsize(args['out']))
