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
def state(t):
    global LBL; LBL = []
    # presas descem (antecipação: param por um instante na pele, depois afundam)
    d = 1.75 - 0.25 * ease((t - 6.45) / 0.35) - 1.7 * ease_out((t - 6.85) / 0.6)
    for sd, f in zip((-1, 1), FANGS):
        f.location = (sd * 0.45 + 0.17, -0.06, d); f.rotation_euler = (0, 0, 0)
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
    # câmera: começa na pele (presas entrando) e desce acompanhando o veneno
    u = ease((t - 6.45) / 5.6)
    look(V((0.1, -6.0, -0.2)).lerp(V((-0.1, -6.4, -1.35)), u), V((0.1, 0, -0.35)).lerp(V((-0.1, 0, -1.3)), u), 42 - 2 * u)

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
