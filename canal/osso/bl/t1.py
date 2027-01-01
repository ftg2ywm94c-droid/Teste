import os, sys, bpy
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cena.py')).read())
O = '/tmp/claude-0/-home-user-Teste/75ff0b99-2c2f-5544-a27b-445f0a9300f0/scratchpad/osso/t'
views = {
 'a': dict(cam=((-25, -60, 30), (3, 0, -1)), g={}),
 'b': dict(cam=((5, -22, 3), (4, 0, 0)), g=dict(W0=-0.5, W1=16.5)),
 'c': dict(cam=((-12, -32, 10), (2, 0, 0)), g=dict(XRC=3.0, XRA=1.0, XRW=2.5)),
 'd': dict(cam=((-30, -30, 20), (-8, 0, 0)), g={}),
}
for k in os.environ.get('V', 'abc'):
    v = views[k]; set_g(**{'W0': 99, 'W1': 99, 'XRA': 0.0, **v['g']}); cam_set(*v['cam'])
    CUTL.data.energy = 3000 if 'W0' in v['g'] else 0
    sc.render.filepath = os.path.join(O, 'v_%s.png' % k); bpy.ops.render.render(write_still=True)
