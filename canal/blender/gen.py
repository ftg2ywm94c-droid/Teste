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
if args.get('nohead'):
    import bmesh
    gi = bm.vertex_groups['head'].index
    me = bm.data; b = bmesh.new(); b.from_mesh(me); dl = b.verts.layers.deform.active
    kill = [v for v in b.verts if v[dl].get(gi, 0) > 0.35]
    bmesh.ops.delete(b, geom=kill, context='VERTS'); b.to_mesh(me); b.free(); print('DELETED', len(kill))
for o in bpy.data.objects: print('OBJ', o.type, o.name, len(o.data.vertices) if o.type == 'MESH' else '', [m.name for m in o.material_slots] if o.type == 'MESH' else '')
bpy.ops.export_scene.gltf(filepath=args['out'], export_format='GLB', export_skins=True, export_apply=True, export_animations=False, export_morph=False, export_yup=True, export_tangents=False)
print('EXPORTED', args['out'], os.path.getsize(args['out']))
