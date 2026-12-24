# Calcula, com a versão ANTIGA da animação, o retângulo (em pixels 720x1280) que o calendário ocupa em cada quadro.
import bpy, os, json, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
src = open(os.environ['SRC']).read()
g = {'__file__': '/home/user/Teste/canal/chiclete/bl/anim.py', '__name__': '__main__'}
exec(compile(src, 'anim.py', 'exec'), g)
sc, CAM = g['sc'], g['CAM']; objs = [g['CAL_BACK'], *g['CAL_PAGES']]
W, H = 720, 1280; out = {}
for f in range(int(os.environ['F0']), int(os.environ['F1'])):
    g['state'](f / 30.0)
    xs, ys = [], []
    for o in objs:
        if o.hide_render: continue
        for c in o.bound_box:
            v = world_to_camera_view(sc, CAM, o.matrix_world @ Vector(c))
            if v.z > 0: xs.append(v.x * W); ys.append((1 - v.y) * H)
    if xs:
        x0, x1, y0, y1 = max(0, min(xs)), min(W, max(xs)), max(0, min(ys)), min(H, max(ys))
        if x1 > x0 and y1 > y0: out[f] = [x0, y0, x1, y1]
json.dump(out, open(os.environ['OUT'], 'w')); print('CALBOX', len(out), sorted(map(int, out))[:3], sorted(map(int, out))[-3:])
