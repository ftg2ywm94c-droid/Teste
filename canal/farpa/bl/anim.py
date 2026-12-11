# Animação da farpa: state(t) posiciona tudo no tempo t (s) e grava os rótulos projetados.
import bpy, os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'cena.py')).read())
from mathutils import Vector, Quaternion
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FPS = 30; DUR = 47.1
LABELS = []
def proj(p):
    from bpy_extras.object_utils import world_to_camera_view
    c = world_to_camera_view(sc, CAM, Vector(p)); return c.x, 1 - c.y
def look(cam_loc, tgt, lens, focus=None, fstop=4.0):
    CAM.location = cam_loc; CAM.rotation_euler = (Vector(tgt) - Vector(cam_loc)).to_track_quat('-Z', 'Y').to_euler()
    CAM.data.lens = lens; CAM.data.dof.focus_distance = ((Vector(focus) if focus else Vector(tgt)) - Vector(cam_loc)).length; CAM.data.dof.aperture_fstop = fstop
def world(a_on):
    for l, e in ((KEY, 5.5), (RIM, 1400), (FILL, 140), (FRONT, 110), (BOUNCE, 70)): l.data.energy = e * a_on
    for l, e in ((BKEY, 900), (BFILL, 450), (BRIM, 300)): l.data.energy = e * (1 - a_on)
DIR_IN = Vector((0.85, 0.0, 0.5)).normalized()   # direção em que a farpa entra na polpa (para frente e para cima)
def splinter_a(depth):
    """depth: quanto da farpa já entrou (0..1 do comprimento)."""
    tip = ENTRY + DIR_IN * (SL * depth)
    SPL.rotation_quaternion = Vector((1, 0, 0)).rotation_difference(-DIR_IN)
    SPL.location = tip
def label(txt, p, a):
    if a <= 0.01: return
    bpy.context.view_layer.update(); u, v = proj(p); LABELS.append([txt, u, v, a])
def state(t):
    LABELS.clear()
    for c in CELLS:
        c.hide_render = True
        for ch in c.children: ch.hide_render = True
    sk = FINGER.data.shape_keys.key_blocks
    if t < 10.01:
        # ---------- cena 1: a farpa entra (antecipação: a pele afunda antes de ceder) ----------
        world(1.0)
        press = sstep(1.85, 2.15, t) * (1 - sstep(2.15, 2.45, t))
        depth = 0.5 * sstep(2.1, 2.7, t)
        sk['dimple'].value = 0.6 * press + 0.25 * sstep(2.2, 2.8, t)
        jerk = sstep(3.65, 3.95, t) - 0.25 * sstep(3.95, 4.4, t)       # tranco para trás com follow-through
        FINGER.location = Vector((-0.12 * jerk, 0, 0.05 * jerk))
        FINGER.rotation_euler = (0, math.radians(-4 * jerk), 0)
        bpy.context.view_layer.update()
        M = FINGER.matrix_world
        tip_w = M @ (ENTRY + DIR_IN * (SL * depth)); dir_w = (M.to_3x3() @ DIR_IN).normalized()
        SPL.rotation_quaternion = Vector((1, 0, 0)).rotation_difference(-dir_w); SPL.location = tip_w
        if depth < 0.02:   # antes de entrar: a lasca vem da tábua até encostar na pele
            k = sstep(0.0, 2.1, t); SPL.location = tip_w - dir_w * 0.4 * (1 - k)
        nodes = bpy.data.materials['skin'].node_tree.nodes; nodes['RED'].outputs[0].default_value = 0.5 * sstep(2.3, 4.0, t)
        cx = -0.9 - 0.05 * sstep(0, 4.3, t)
        look(Vector((cx + 0.35, -4.4 + 0.4 * sstep(0, 4.3, t), -0.85)), Vector((cx + 0.15, 0.0, -0.5)), 34, M @ ENTRY + Vector((0, -0.3, 0.05)), 0.32)
    else:
        # ---------- cena 4: células e bolsinha de pus (teste) ----------
        world(0.0)
        bpy.data.materials['derm'].node_tree.nodes['INF'].outputs[0].default_value = 0.4 + 0.4 * sstep(11.3, 16.0, t)
        g = sstep(14.4, 15.6, t); osc = 1 + 0.05 * math.sin(max(0.0, t - 14.6) * 6) * math.exp(-max(0.0, t - 15.4) * 2)
        PUS.scale = (max(0.001, g * osc),) * 3; PUS.hide_render = g < 0.01
        k_cerca = sstep(12.4, 13.6, t)
        for k, c in enumerate(CELLS):
            c.hide_render = False
            for ch in c.children: ch.hide_render = False
            ring = cell_ring(k, len(CELLS), 1.0 + 0.12 * g)
            src = BX + Vector((VES[0] - 0.05, -0.02, VES[1] + 0.02 * (k % 5)))
            kk = sstep(11.5 + 0.05 * k, 13.0 + 0.05 * k, t)
            c.location = src.lerp(ring, kk) + Vector((0, 0, 0.05 * math.sin(kk * math.pi)))
        cen = BX + Vector((SPC[0], 0, SPC[1]))
        look(BX + Vector((-0.9, -3.0, 1.35)), cen + Vector((0.05, 0, -0.25)), 34, cen + Vector((0, -0.05, 0)), 0.6)
        label('pus', cen + Vector((-0.1, -0.1, 0.42)), sstep(15.2, 15.6, t))
def render_frames(times, outdir, names):
    os.makedirs(outdir, exist_ok=True)
    for t, nm in zip(times, names):
        fp = os.path.join(outdir, nm + '.png')
        if os.path.exists(fp) and not os.environ.get('FORCE'): continue
        state(t); sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
        json.dump(LABELS, open(os.path.join(outdir, nm.replace('f_', 'l_') + '.json'), 'w'))
OUTA = os.environ.get('OUTA', os.path.join(HERE, 'out'))
if os.environ.get('TT'):
    ts = [float(x) for x in os.environ['TT'].split(',')]
    render_frames(ts, OUTA, ['f_%04d' % round(x * FPS) for x in ts])
elif len(args) >= 2:
    f0, f1 = int(args[0]), int(args[1]); st = int(args[2]) if len(args) > 2 else 1
    fs = list(range(f0, min(f1, int(round(DUR * FPS))), st))
    render_frames([f / FPS for f in fs], OUTA, ['f_%04d' % f for f in fs])
