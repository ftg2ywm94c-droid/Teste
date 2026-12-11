# Renderiza (com a animação NOVA, sem calendário) só o retângulo onde o calendário aparecia, com margem.
import bpy, os, json
src = open('/home/user/Teste/canal/chiclete/bl/anim.py').read()
g = {'__file__': '/home/user/Teste/canal/chiclete/bl/anim.py', '__name__': '__main__'}
exec(compile(src, 'anim.py', 'exec'), g)
sc = g['sc']; W, H, M = 720, 1280, 48
box = json.load(open(os.environ['BOX'])); OUT = os.environ['OUTD']; os.makedirs(OUT, exist_ok=True)
fs = sorted(int(k) for k in box if int(os.environ['F0']) <= int(k) < int(os.environ['F1']))
for f in fs:
    fp = os.path.join(OUT, 'r_%04d.png' % f)
    if os.path.exists(fp): continue
    x0, y0, x1, y1 = box[str(f)]
    x0 = max(0, int(x0) - M); x1 = min(W, int(x1) + M + 1); y0 = max(0, int(y0) - M); y1 = min(H, int(y1) + M + 1)
    g['state'](f / 30.0)
    r = sc.render; r.use_border = True; r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = x0 / W, x1 / W
    r.border_min_y, r.border_max_y = 1 - y1 / H, 1 - y0 / H
    r.filepath = fp; bpy.ops.render.render(write_still=True)
    json.dump([x0, y0, x1, y1], open(fp[:-4] + '.json', 'w'))
