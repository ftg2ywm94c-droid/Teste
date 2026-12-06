# Animação do Short do osso (44,5 s, 30 fps) no Blender/Cycles. Tudo é função do tempo t.
# Uso: blender -b -P anim.py -- F0 F1 [STEP]     env: RES=WxH, SPP, OUTA (pasta); TT="2.0,12.0" renderiza só esses tempos.
import os, sys, math, json
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'cena.py')).read())
DUR, FPS = 44.5, 30
# ---------------- linha do tempo (s), batendo com a narração ----------------
T_XR0, T_XR1 = 0.6, 3.4          # faixa de raio-X passa pelo braço
T_CUT0, T_CUT1 = 6.5, 8.8        # o corte abre
T_BLD0, T_BLD1 = 10.0, 13.4      # sangue escorre e vira coágulo
T_DEF0, T_DEF1 = 13.6, 16.9      # células de defesa comem as lascas
T_REP0, T_REP1 = 17.0, 20.6      # células de reparo chegam
T_SOFT0, T_SOFT1 = 20.8, 25.2    # calo mole
T_HARD0, T_HARD1 = 25.5, 29.8    # calo duro
T_REM0, T_REM1 = 30.0, 36.0      # regeneração
T_CLOSE, T_SPLIT, T_LAND = 36.3, 37.6, 38.4
def win(t, a, b, c, d): return sstep(a, b, t) * (1 - sstep(c, d, t))
RCX, RCZ = c_rad(XF)              # centro do rádio na fratura
print('RAD at fracture', round(RCX, 2), round(RCZ, 2), 'r', round(r_rad(XF), 2))

# ---------------- coágulo: preenche o vão + punho em volta das pontas ----------------
CLOT = []
def clot_build(a):
    """a de 0 a 1: quanto do coágulo já se formou."""
    for o in CLOT: bpy.data.meshes.remove(o.data)
    CLOT.clear()
    if a <= 0.001: return
    ag = sstep(0.0, 0.6, a)                   # o vão enche primeiro
    rr = r_rad(XF) - 0.02
    def rg(x, p):                             # o sangue desce: começa embaixo do vão e sobe
        return rr * min(1.0, ag * 1.25)
    gc = lambda x: (RCX, RCZ - rr * (1 - min(1.0, ag * 1.25)) * 0.6)
    CLOT.append(tube('clot_gap', lambda p: XF - GAP / 2, lambda p: XF + GAP / 2, 6, rg, M['clot'], M['clot'], half=True, capy=-0.18, center=gc, rows=10,
                     xz=(lambda z: XF - GAP / 2 + jz(z) - 0.05, lambda z: XF + GAP / 2 + jz(z + SHIFT[1]) + 0.1)))
    ac = sstep(0.25, 1.0, a)                  # depois envolve as pontas por fora
    if ac > 0.01:
        L = 0.35 + 1.0 * ac
        def thick(x): u = clamp(1 - abs(x - XF) / L); return 0.05 + 0.3 * ac ** 0.7 * math.sin(u * math.pi / 2) ** 0.8 * (1 + 0.15 * vnoise(x * 3, 2))
        CLOT.append(tube('clot_cuff', lambda p: XF - L, lambda p: XF + L, 30, lambda x, p: r_rad(x) + thick(x) * (1 + 0.1 * vnoise(p * 3 + x * 2, 4)),
                         M['clot'], M['clot'], rin=lambda x, p: r_rad(x) - 0.02, half=True, capy=-0.18, center=lambda x: (lerp(c_rad(x)[0], c_rad_p(x)[0], sstep(XF - 0.6, XF + 0.6, x)), lerp(c_rad(x)[1], c_rad_p(x)[1], sstep(XF - 0.6, XF + 0.6, x)))))
# medula fica vermelha perto da fratura quando os vasos se rompem
def marrow_red_setup():
    for nm in ('marrow',):
        nt = bpy.data.materials[nm].node_tree; b = nt.nodes['BONEB']; src = b.inputs['Base Color'].links[0].from_socket
        sp = N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(pos(nt), sp.inputs[0])
        d = math_(nt, 'ABSOLUTE', math_(nt, 'SUBTRACT', sp.outputs['X'], XF))
        v = nt.nodes.new('ShaderNodeValue'); v.name = 'MRED_R'; v.outputs[0].default_value = 0.0
        mr = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
        nt.links.new(d, mr.inputs['Value']); nt.links.new(v.outputs[0], mr.inputs['From Max'])
        k = nt.nodes.new('ShaderNodeValue'); k.name = 'MRED_K'; k.outputs[0].default_value = 0.0
        f = math_(nt, 'MULTIPLY', mr.outputs['Result'], k.outputs[0])
        mx = N(nt, 'ShaderNodeMixRGB'); mx.inputs['Color2'].default_value = (*L3((0.5, 0.05, 0.05)), 1)
        nt.links.new(f, mx.inputs['Fac']); nt.links.new(src, mx.inputs['Color1']); nt.links.new(mx.outputs[0], b.inputs['Base Color'])
marrow_red_setup()
def marrow_red(r, k):
    nt = bpy.data.materials['marrow'].node_tree; nt.nodes['MRED_R'].outputs[0].default_value = r; nt.nodes['MRED_K'].outputs[0].default_value = k
# gotas de sangue saindo dos vasos da medula e descendo para o vão
DROPS = []
for k in range(7):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1.0); d = bpy.context.object; d.name = 'drop%d' % k
    bpy.ops.object.shade_smooth(); d.data.materials.append(M['clot']); DROPS.append(d)
def drops(t):
    for k, d in enumerate(DROPS):
        t0 = T_BLD0 + 0.15 + 0.32 * k; u = (t - t0) / 1.1
        if u <= 0 or u >= 1: d.hide_render = True; continue
        d.hide_render = False
        side = -1 if k % 2 == 0 else 1
        x0 = XF + side * (GAP / 2 + 0.25 + 0.3 * hsh(k, 1)); z0 = RCZ + (0.35 - 0.7 * hsh(k, 2)) * r_rad(XF)
        x1 = XF + side * 0.08; z1 = RCZ - 0.4 * r_rad(XF) + 0.3 * hsh(k, 3)
        e = u * u                                   # escorre acelerando
        s = 0.07 + 0.05 * hsh(k, 4)
        d.location = (lerp(x0, x1, sstep(0, 1, u)), -0.2, lerp(z0, z1, e))
        d.scale = (s * (1 - 0.3 * e), s * 0.4, s * (1 + 0.8 * e)) if u < 0.9 else (s * 0.6, s * 0.3, s * 0.6)

# ---------------- câmera (spline Catmull-Rom com easing nas pontas) ----------------
K_CAM = [  # t, posição, alvo, lente
    (0.0, (-26, -60, 34), (-1.0, 0, -1.5), 50),
    (3.6, (-14, -50, 21), (1.5, 0, -0.8), 50),
    (6.2, (2, -30, 14), (5.0, 0, 0.0), 50),
    (8.6, (4, -16, 3), (3.5, 0, 0.3), 50),
    (10.0, (XF + 0.6, -10, RCZ + 0.8), (XF, 0, RCZ - 0.1), 50),
    (13.6, (XF + 0.3, -7.2, RCZ + 0.4), (XF, 0, RCZ - 0.1), 50),
]
def _cr(p0, p1, p2, p3, u):
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
def cam_at(t):
    ks = K_CAM; t = clamp(t, ks[0][0], ks[-1][0])
    i = max(0, min(len(ks) - 2, max(j for j in range(len(ks)) if ks[j][0] <= t)))
    a, b = ks[i], ks[i + 1]; u = (t - a[0]) / (b[0] - a[0])
    if i == 0: u = u * u * (3 - 2 * u) * 0.5 + u * 0.5        # arranque suave
    def V(j, k): return Vector(ks[max(0, min(len(ks) - 1, j))][k])
    loc = _cr(V(i - 1, 1), V(i, 1), V(i + 1, 1), V(i + 2, 1), u); tgt = _cr(V(i - 1, 2), V(i, 2), V(i + 1, 2), V(i + 2, 2), u)
    return loc, tgt, lerp(a[3], b[3], u)

# ---------------- estado em cada instante ----------------
LABELS = []
def proj(p):
    from bpy_extras.object_utils import world_to_camera_view
    c = world_to_camera_view(sc, CAM, Vector(p)); return c.x, 1 - c.y
def state(t):
    LABELS.clear()
    loc, tgt, lens = cam_at(t); cam_set(loc, tgt, lens, 2.8)
    # raio-X do gancho: varre do punho até o meio do antebraço, desacelera na fratura
    # raio-X: o antebraço em volta da fratura vira raio-X (abre do centro para fora) e depois volta
    w = sstep(T_XR0, T_XR0 + 0.9, t) * (1 - sstep(T_XR1 - 0.3, T_XR1 + 0.3, t))
    set_g(XRC=XF + 2.0, XRW=0.3 + 5.2 * w, XRA=1.0 if w > 0.001 else 0.0)
    # corte: a janela abre a partir da fratura
    c = sstep(T_CUT0, T_CUT1, t) * (1 - sstep(T_CLOSE, T_CLOSE + 1.0, t))
    if c > 0.001: set_g(W0=XF - 0.1 - c * 8.0, W1=XF + 0.1 + c * 16.0)
    else: set_g(W0=99, W1=99)
    CUTL.data.energy = 1100 * c
    for o in TISS + [b for pr in BONES.values() for b in pr]: o.hide_render = False
    # sangue e coágulo
    clot_build(sstep(T_BLD0 + 0.6, T_BLD1, t))
    marrow_red(0.5 + 0.9 * sstep(T_BLD0, T_BLD1, t), 0.85 * sstep(T_BLD0, T_BLD0 + 1.0, t))
    drops(t)
    for ch in CHIPS: ch.hide_render = False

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
    render_frames(ts, OUTA, ['t_%05.2f' % x for x in ts])
elif len(args) >= 2:
    f0, f1 = int(args[0]), int(args[1]); st = int(args[2]) if len(args) > 2 else 1
    fs = list(range(f0, min(f1, int(DUR * FPS)), st))
    render_frames([f / FPS for f in fs], OUTA, ['f_%04d' % f for f in fs])
