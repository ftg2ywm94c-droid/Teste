import bpy, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'base.py')).read())
exec(open(os.path.join(HERE, 'mundo_a.py')).read())
os.environ['FURN'] = '2000'
exec(open(os.path.join(HERE, 'toupeira.py')).read())
for o in list(bpy.data.objects):
    if o.name.startswith(('chao', 'montinho', 'torrao', 'grama', 'cerca', 'arbusto', 'flor')): o.hide_render = True
MOLE.location = (0, 0, 0.3); MOLE.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
W = HANDS['R']['root'].matrix_world; c = W @ Vector((-0.001, 0.008, 0)); n = (W.to_3x3() @ Vector((0, 0, -1))).normalized()
look(c + n * 0.11, c, 100, c, 11)
light('AREA', 'k', tuple(c + n * 0.15 + Vector((0, 0, 0.1))), 6, 0.15, (1, 1, 1), tuple(c))
set_xr(float(os.environ.get('XR', 0))); set_glow(0.05, 0.6)
sc.render.filepath = sys.argv[-1]; bpy.ops.render.render(write_still=True)
