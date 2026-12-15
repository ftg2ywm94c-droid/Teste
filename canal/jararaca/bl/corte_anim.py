# Jararaca: animação do mundo de dentro (cena 3: presas, veneno, músculo dissolvendo, vasinhos rompendo).
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'corte.py')).read())
FPS = 30
def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def ease_out(x): x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3
MUSM = bpy.data.materials['muscle'].node_tree.nodes['DIS'].outputs[0]
def look(pos, tgt, lens):
    CAM.location = pos; d = V(tgt) - V(pos); CAM.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens; CAM.data.dof.focus_distance = d.length
LBL = []
rr = random.Random(7); RB = [(k % 3, V((rr.uniform(-1, 1), rr.uniform(-0.4, 0.1), rr.uniform(-1, 1))).normalized() * rr.uniform(0.2, 0.7), rr.uniform(0, 0.25)) for k in range(len(RBCS))]
BT = (11.45, 11.67, 11.91)
from bpy_extras.object_utils import world_to_camera_view
def scr(p):
    cc = world_to_camera_view(sc, CAM, p); return (cc.x, 1 - cc.y)
FX = (-0.28, 0.62)
def fang_tip(i, d): return V((FX[i] - 0.35, -0.06, d - 1.6))
def state(t):
    global LBL; LBL = []
    # presas: já cravadas na pele/gordura desde a mordida; no "fundo" (7,45 s) afundam até o músculo (antecipação: sobem um pouco antes)
    d = 1.05 + 0.03 * math.sin(t * 6) * math.exp(-(t - 3.3)) + 0.12 * ease((t - 6.55) / 0.3) - 1.37 * ease_out((t - 6.85) / 0.6)
    for i, f in enumerate(FANGS):
        f.location = (FX[i], -0.06, d); f.rotation_euler = (0, 0, 0)
    # gota de veneno saindo pela ponta da presa da direita (rótulo "veneno")
    tip = fang_tip(1, d)
    if 5.2 < t < 7.6:
        g = ease((t - 5.2) / 0.5); s_ = 0.4 + 0.8 * g + 0.4 * ease((t - 6.6) / 0.8)
        DROP.hide_render = False; DROP.location = tip + V((0.02, -0.03, -0.03 * s_)); DROP.scale = (s_, s_ * 0.8, s_ * (1 + 0.5 * ease((t - 5.8) / 0.8)))
    else: DROP.hide_render = True
    # veneno sai da ponta e forma a nuvem
    g = ease((t - 7.5) / 2.0) * 0.85 + 0.35 * ease((t - 9.5) / 3.0)
    CLOUD.scale = (max(0.001, g * 1.15), max(0.001, g * 0.6), max(0.001, g * 0.95)); CLOUD.location = VC + V((0, -0.05, -0.25 + 0.1 * math.sin(t * 1.3)))
    CLOUD.rotation_euler = (0, t * 0.15, t * 0.1)
    MUSM.default_value = ease((t - 8.95) / 1.6)
    # vasinhos rompem um por um
    for k, (o, tb) in enumerate(zip(BLEEDS, BT)):
        u = ease_out((t - tb) / 0.7); o.scale = (max(0.001, 0.55 * u), max(0.001, 0.3 * u), max(0.001, 0.42 * u))
    for (k, dv, dl), o in zip(RB, RBCS):
        tb = BT[k] + dl
        if t < tb: o.hide_render = True; continue
        u = t - tb; o.hide_render = False; o.location = BURSTS[k] + dv * (1 - math.exp(-u * 2.2)) + V((0, -0.06, -0.05 * u * u))
        o.rotation_euler = (u * 2 + k, u * 1.3, k)
    # câmera: zoom contínuo, de fora (pele vista de cima, presas cravadas) até a ponta da presa e depois para dentro do músculo
    if t < 6.45:
        u = ease((t - 3.0) / 1.5); v = ease((t - 4.5) / 1.95)
        pos = V((1.6, -6.5, 3.6)).lerp(V((0.9, -4.2, 1.2)), u).lerp(V((0.75, -2.6, -0.2)), v)
        tg = V((0.3, 0, 0.0)).lerp(V((0.35, 0, -0.25)), u).lerp(tip + V((0, 0, 0.1)), v)
        look(pos, tg, 40 + 6 * u + 8 * v)
    else:
        u = ease((t - 7.6) / 3.6); w = ease((t - 6.45) / 1.2)
        tg = (tip + V((0, 0, 0.1))).lerp(V((0.05, 0, -1.45)), u)
        pos = tg + V((0.35, -2.6, 0.15)).lerp(V((0.0, -4.8, 0.05)), u)
        look(pos, tg, 54 - 10 * u)
    if 4.42 <= t < 6.45: LBL.append(('presa',) + scr(V((FX[1] - 0.95, -0.06, d - 1.05))) + (min(1.0, (t - 4.42) / 0.2) * (1 - ease((t - 6.2) / 0.25)),))
    if 5.60 <= t < 7.0: LBL.append(('veneno',) + scr(DROP.location) + (min(1.0, (t - 5.6) / 0.2) * (1 - ease((t - 6.75) / 0.25)),))

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if len(argv) >= 2:
    f0, f1 = int(argv[0]), int(argv[1]); stp = int(argv[2]) if len(argv) > 2 else 1
    OUTA = os.environ.get('OUTA', '/tmp/jc'); os.makedirs(OUTA, exist_ok=True)
    TT = os.environ.get('TT')
    frames = [int(round(float(x) * FPS)) for x in TT.split(',')] if TT else range(f0, f1, stp)
    for f in frames:
        fp = os.path.join(OUTA, 'f_%04d.png' % f)
        if os.path.exists(fp) and not os.environ.get('FORCE'): continue
        state(f / FPS); sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
        json.dump(LBL, open(os.path.join(OUTA, 'l_%04d.json' % f), 'w'))
