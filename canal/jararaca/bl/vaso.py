# Jararaca, mundo do vaso (cena 4 e cena 9 por dentro). Uso: blender -b -P vaso.py -- f0 f1 passo  (env RES, SPP, THREADS, OUTA, TT, FORCE)
# Túnel de um vaso (raio 1). Cena 4 (12,35-15,35 s): hemácias passam, fios amarelo-palha (fibrinogênio) flutuam; o veneno âmbar pega
# os fios e eles se desfazem até o último sumir no "coagular" (14,21 s). Cena 9 (31,45-33,65 s): anticorpos azul-claros grudam no veneno
# no "funciona" (32,25 s). Cena mais escura do vídeo: o vaso tem luz própria quente + luz que viaja com a câmera.
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
from mathutils import Vector
BX = Vector((0.0, 0.0, 0.0)); ENTRY = Vector((0.0, 0.0, -999.0))
exec(open(os.path.join(HERE, '_base.py')).read())
V = Vector; FPS = 30
def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def ease_out(x): x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3
R = random.Random(7)

# ---------- materiais ----------
m, nt, out = node_mat('endo'); co = texco(nt)
mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.35, 1.6, 1.6); nt.links.new(co, mp.inputs['Vector'])
ce = nt.nodes.new('ShaderNodeTexVoronoi'); ce.feature = 'DISTANCE_TO_EDGE'; ce.inputs['Scale'].default_value = 7; nt.links.new(mp.outputs[0], ce.inputs['Vector'])
cc = nt.nodes.new('ShaderNodeTexVoronoi'); cc.inputs['Scale'].default_value = 7; nt.links.new(mp.outputs[0], cc.inputs['Vector'])
col = ramp(nt, cc.outputs['Color'], [(0.0, (0.62, 0.16, 0.16)), (0.5, (0.74, 0.24, 0.22)), (1.0, (0.82, 0.34, 0.3))]).outputs['Color']
col = mixc(nt, 0.5, col, ramp(nt, ce.outputs['Distance'], [(0.0, (0.6, 0.3, 0.3)), (0.06, (1, 1, 1))]).outputs['Color'], 'MULTIPLY')
nuc = nt.nodes.new('ShaderNodeTexVoronoi'); nuc.inputs['Scale'].default_value = 7; nuc.feature = 'F1'; nt.links.new(mp.outputs[0], nuc.inputs['Vector'])
col = mixc(nt, math_(nt, 'MULTIPLY', ramp(nt, nuc.outputs['Distance'], [(0.0, (1, 1, 1)), (0.12, (0, 0, 0))]).outputs['Color'], 0.35), col, (0.5, 0.14, 0.2))
b = P(nt, **{'Roughness': 0.25, 'Subsurface Weight': 0.8, 'Subsurface Radius': (1, 0.25, 0.2), 'Subsurface Scale': 0.15, 'Coat Weight': 0.6, 'Coat Roughness': 0.1,
             'Emission Color': (*L3((0.9, 0.3, 0.22)), 1), 'Emission Strength': 0.22})
nt.links.new(col, b.inputs['Base Color'])
nt.links.new(bump(nt, math_(nt, 'MULTIPLY_ADD', ce.outputs['Distance'], 0.8, ramp(nt, nuc.outputs['Distance'], [(0.0, (1, 1, 1)), (0.15, (0, 0, 0))]).outputs['Color']), 0.4, 0.04).outputs['Normal'], b.inputs['Normal'])
nt.links.new(b.outputs[0], out.inputs[0])
m, nt, out = node_mat('rbcv'); co = texco(nt)
b = P(nt, **{'Base Color': (*L3((0.72, 0.05, 0.06)), 1), 'Roughness': 0.3, 'Subsurface Weight': 0.7, 'Subsurface Radius': (1, 0.15, 0.1), 'Subsurface Scale': 0.08, 'Coat Weight': 0.5, 'Coat Roughness': 0.15})
nt.links.new(bump(nt, noise(nt, 30, 4, 0.5, co).outputs['Fac'], 0.1, 0.01).outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
def fadeable(name, col, rough, emis, tr=0.0, sss=0.6):
    m, nt, out = node_mat(name); co = texco(nt)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = 'dis'
    b = P(nt, **{'Base Color': (*L3(col), 1), 'Roughness': rough, 'Subsurface Weight': sss, 'Subsurface Radius': (1, 0.9, 0.6), 'Subsurface Scale': 0.05,
                 'Transmission Weight': tr, 'Coat Weight': 0.6, 'Coat Roughness': 0.08, 'Emission Color': (*L3(col), 1), 'Emission Strength': emis})
    nt.links.new(bump(nt, noise(nt, 25, 5, 0.6, co).outputs['Fac'], 0.2, 0.01).outputs['Normal'], b.inputs['Normal'])
    tp = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(at.outputs['Fac'], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tp.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
fadeable('fib', (0.96, 0.86, 0.52), 0.3, 0.12, 0.25)          # fios de coagulação: amarelo-palha translúcido
fadeable('ven', (1.0, 0.66, 0.12), 0.08, 0.6, 0.35, 0.4)      # veneno: âmbar (código visual do canal)
fadeable('ab', (0.62, 0.84, 1.0), 0.25, 0.5, 0.15)            # anticorpos do soro: azul-claro

# ---------- túnel ----------
NX, NT_ = 220, 48; L0, L1 = -4.0, 34.0; Vt = []; Ft = []
for i in range(NX):
    x = L0 + (L1 - L0) * i / (NX - 1)
    for k in range(NT_):
        th = 2 * math.pi * k / NT_; r = 1.0 + 0.04 * math.sin(x * 2.1 + th * 3) + 0.03 * math.sin(x * 5.3 - th * 2)
        Vt.append((x, r * math.cos(th), r * math.sin(th)))
for i in range(NX - 1):
    for k in range(NT_): a = i * NT_ + k; b_ = i * NT_ + (k + 1) % NT_; Ft.append((a, a + NT_, b_ + NT_, b_))
TUN = mesh_obj('tunnel', Vt, Ft, 'endo')

# ---------- hemácia bicôncava ----------
def rbc_mesh(name):
    Vr = []; Fr = []; NR, NA = 10, 24
    for i in range(NR + 1):
        rho = 0.16 * i / NR; u = rho / 0.16
        h = 0.035 * (0.2 + 2.0 * u * u - 1.1 * u ** 4) * math.sqrt(max(0.0, 1 - u * u)) + 0.006
        for k in range(NA):
            a = 2 * math.pi * k / NA; Vr.append((rho * math.cos(a), rho * math.sin(a), h))
    top = len(Vr)
    for v in list(Vr): Vr.append((v[0], v[1], -v[2]))
    for i in range(NR):
        for k in range(NA):
            a = i * NA + k; b_ = i * NA + (k + 1) % NA
            Fr.append((a, b_, b_ + NA, a + NA)); Fr.append((top + a, top + a + NA, top + b_ + NA, top + b_))
    o = mesh_obj(name, Vr, Fr, 'rbcv'); o.modifiers.new('sub', 'SUBSURF').levels = 1; return o
RBC0 = rbc_mesh('rbc0'); RBC0.location = (0, 0, -50)
RBCS = []
for k in range(140):
    o = RBC0.copy(); COL.objects.link(o); r = 0.82 * math.sqrt(R.random()); a = R.uniform(0, 6.283)
    RBCS.append((o, R.uniform(L0, L1), r * math.cos(a), r * math.sin(a), R.uniform(0, 6.28), R.uniform(0, 6.28), R.uniform(0.6, 1.6), R.uniform(2.0, 2.8)))

def blob(name, mat, r, seed):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r); rs = random.Random(seed); ph = [rs.uniform(0, 6.28) for _ in range(4)]
    for v in bm.verts:
        u = v.co / r; v.co *= 1 + 0.18 * math.sin(u.x * 3 + ph[0]) * math.sin(u.y * 2.5 + ph[1]) + 0.1 * math.sin(u.z * 5 + ph[2])
    Vb = [v.co.copy() for v in bm.verts]; Fb = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); return mesh_obj(name, Vb, Fb, mat)

# ---------- fios de fibrinogênio (cena 4) ----------
FIBS = []
for k in range(16):
    x0 = 1.4 + k * 0.5 + R.uniform(-0.2, 0.2); y0 = R.uniform(-0.45, 0.45); z0 = R.uniform(-0.4, 0.4); Lf = R.uniform(1.0, 1.7)
    ax = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-0.6, 0.6))).normalized(); ph = R.uniform(0, 6)
    pts = []
    for u in np.linspace(-0.5, 0.5, 30):
        p = ax * (u * Lf); p += V((0, 0.06 * math.sin(u * 9 + ph), 0.05 * math.cos(u * 7 + ph)))
        pts.append(p)
    o = tube('fib%d' % k, pts, [0.034 * (1 - 0.5 * abs(u) ** 2) for u in np.linspace(-1, 1, 30)], 'fib', 8, ymin=None)
    o.location = (x0, y0, z0); o['dis'] = 0.0
    FIBS.append(dict(o=o, x0=x0, y0=y0, z0=z0, td=0.0, ph=ph))
# o último fio a sumir é o que a câmera vê de perto no "coagular" (14,21 s)
order = sorted(range(len(FIBS)), key=lambda i: FIBS[i]['x0'])
for j, i in enumerate(order): FIBS[i]['td'] = 12.95 + (14.21 - 12.95) * j / (len(FIBS) - 1)

# ---------- veneno ----------
VENS = []
for k in range(34):
    o = blob('ven%d' % k, 'ven', R.uniform(0.035, 0.06), k); o['dis'] = 0.0
    VENS.append(dict(o=o, x0=R.uniform(-1.5, 12.0), y0=R.uniform(-0.7, 0.7), z0=R.uniform(-0.7, 0.7), ph=R.uniform(0, 6), fib=None))
for j, f in enumerate(FIBS):                      # dois grãos de veneno por fio, que vão até ele e o "comem"
    for s in range(2): VENS[(2 * j + s) % len(VENS)]['fib'] = (f, s)

# ---------- anticorpos (cena 9): "Y" de três bastões ----------
def ab_mesh(name, seed):
    rs = random.Random(seed); arms = []
    for a in (0.0, 2.2, -2.2):
        d = V((math.cos(a), math.sin(a), 0)) if a else V((-1, 0, 0)); d = V((-math.cos(a), math.sin(a) * 1.0, rs.uniform(-0.15, 0.15))).normalized()
        arms.append([d * (0.012 + 0.09 * u) for u in np.linspace(0, 1, 8)])
    objs = [tube(name + 'a%d' % i, pts, [0.022, 0.022, 0.021, 0.02, 0.02, 0.019, 0.019, 0.017], 'ab', 8, ymin=None) for i, pts in enumerate(arms)]
    root = bpy.data.objects.new(name, None); COL.objects.link(root)
    for o in objs: o.parent = root; o['dis'] = 0.0
    core = blob(name + 'c', 'ab', 0.03, seed); core.parent = root; core['dis'] = 0.0
    return root
ABS = []
for k in range(36):
    o = ab_mesh('ab%d' % k, k)
    ABS.append(dict(o=o, x0=R.uniform(-1.5, 9.0), y0=R.uniform(-0.7, 0.7), z0=R.uniform(-0.7, 0.7), ph=R.uniform(0, 6), rot=V((R.uniform(0, 6), R.uniform(0, 6), R.uniform(0, 6))), tgt=None))
for j, a in enumerate(ABS): a['tgt'] = (VENS[j % 12], j // 12)      # três anticorpos por grão de veneno

# ---------- luz e câmera ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (*L3((0.35, 0.1, 0.1)), 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.4
def light(kind, name, energy, size, color):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size
    if kind == 'POINT': ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld); COL.objects.link(ob); return ob
HL = light('POINT', 'head', 22, 0.3, (1.0, 0.92, 0.84))       # luz que viaja com a câmera (logo atrás dela)
AH = light('POINT', 'ahead', 120, 0.4, (1.0, 0.82, 0.72))     # luz mais à frente no túnel: dá profundidade
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(CAM); sc.camera = CAM
CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 24; CAM.data.clip_start = 0.005; CAM.data.clip_end = 100; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 2.8
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SPP', 16)); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 16
if os.environ.get('FASTB'):  # túnel fechado: SSS Burley em vez de random walk, render bem mais rápido com o mesmo visual
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.use_nodes else []):
            if n.type == 'BSDF_PRINCIPLED': n.subsurface_method = 'BURLEY'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = float(os.environ.get('EXPO', 0.1))
RES = os.environ.get('RES', '540x960').split('x'); sc.render.resolution_x, sc.render.resolution_y = int(RES[0]), int(RES[1]); sc.render.resolution_percentage = 100
sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 4))
def look(pos, tgt, lens, focus=None):
    CAM.location = pos; d = V(tgt) - V(pos); CAM.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens
    CAM.data.dof.focus_distance = focus if focus else d.length

def wrap(x, lo, hi): return lo + (x - lo) % (hi - lo)
def state(t):
    s9 = t > 25                                   # cena 9 (soro) ou cena 4 (coagulação)
    t0 = 31.45 if s9 else 12.35
    tau = t - t0
    # câmera: entra rápido (vem do mergulho) e desacelera, correndo junto com o fluxo
    cx = -1.2 + 2.2 * ease_out(min(tau, 0.6) / 0.6) * 0.6 + 0.75 * tau
    cy = 0.12 * math.sin(tau * 0.9); cz = 0.1 * math.sin(tau * 0.7 + 1)
    tgx = cx + 2.0
    # na cena 4 a câmera mira o último fio no "coagular"; na 9 mira o primeiro aglomerado de anticorpos
    focus_obj = None
    if not s9:
        last = FIBS[order[-1]]; fl = V((last['x0'] - 0.15 * (t - 12.35), last['y0'], last['z0']))
        k = ease((t - 13.3) / 0.8); tg = V((tgx, 0, 0)).lerp(fl, 0.7 * k)
    else:
        v0 = VENS[0]; k = ease((tau - 0.6) / 0.8); tg = V((tgx, 0, 0)).lerp(V((v0['x0'] + 0.25 * (t - t0), v0['y0'], v0['z0'])), 0.6 * k)
    cam = V((cx, cy, cz)); look(cam, tg, 17 + 6 * k, (tg - cam).length)
    HL.location = cam + V((-0.2, 0.05, 0.08)); AH.location = V((cx + 3.2, -0.2 * math.sin(tau), 0.3))
    # hemácias: fluxo ao longo de x, giram e oscilam
    for o, x0, y0, z0, r1, r2, sp, v in RBCS:
        x = wrap(x0 + v * (t - t0), L0 + 1, L1 - 1); p = V((x, y0 + 0.04 * math.sin(t * sp + r1), z0 + 0.04 * math.cos(t * sp + r2)))
        dc = p - cam
        if dc.length < 0.7 and dc.x > -0.3:                        # nenhuma hemácia gigante colada na lente
            rad = V((0, dc.y, dc.z)); rad = rad.normalized() if rad.length > 1e-4 else V((0, 1, 0))
            p = V((p.x, 0, 0)) + rad * max(0.6, V((0, p.y, p.z)).length)
        o.location = p
        o.rotation_euler = (r1 + t * sp * 0.6, r2 + t * sp * 0.4, r1 * 0.5)
    # fios: derivam devagar; na cena 4 se desfazem (encolhem, ficam transparentes) no tempo de cada um
    for f in FIBS:
        o = f['o']
        if s9: o.hide_render = True; continue
        o.hide_render = False
        x = f['x0'] + 0.25 * (t - 12.35); o.location = (x, f['y0'] + 0.03 * math.sin(t + f['ph']), f['z0'] + 0.03 * math.cos(t * 0.8 + f['ph']))
        o.rotation_euler = (0.15 * math.sin(t * 0.7 + f['ph']), 0.1 * math.sin(t * 0.5 + f['ph']), 0.12 * math.sin(t * 0.6 + f['ph']))
        d = ease((t - (f['td'] - 0.35)) / 0.5); o['dis'] = d; s_ = 1 - 0.85 * d; o.scale = (1 - 0.35 * d, s_, s_)
        o.hide_render = d >= 0.999
    # veneno
    for vv in VENS:
        o = vv['o']; base = V((vv['x0'] + 0.25 * (t - t0), vv['y0'] + 0.05 * math.sin(t * 1.3 + vv['ph']), vv['z0'] + 0.05 * math.cos(t * 1.1 + vv['ph'])))
        o['dis'] = 0.0; o.hide_render = False
        if not s9 and vv['fib']:
            f, sd = vv['fib']; fo = f['o']; fp = V(fo.location) + V(((sd - 0.5) * 0.3, 0.03, 0))
            a = ease((t - (f['td'] - 0.9)) / 0.6); p = base.lerp(fp, a)
            if t > f['td'] + 0.2: o['dis'] = ease((t - f['td'] - 0.2) / 0.4)
        else: p = base
        o.location = p; o.rotation_euler = (t * 0.7 + vv['ph'], t * 0.5, 0)
    # anticorpos: só na cena 9; nadam e, no "funciona", grudam em volta do veneno (3 por grão)
    for a in ABS:
        o = a['o']
        if not s9:
            o.location = (0, 0, -60); continue
        base = V((a['x0'] + 0.3 * (t - t0), a['y0'] + 0.06 * math.sin(t * 1.5 + a['ph']), a['z0'] + 0.06 * math.cos(t * 1.2 + a['ph'])))
        vv, j = a['tgt']; vp = V((vv['x0'] + 0.25 * (t - t0), vv['y0'], vv['z0']))
        ang = j * 2.094 + 0.4; off = V((0.03 * math.cos(ang), 0.11 * math.cos(ang + 0.5), 0.11 * math.sin(ang + 0.5)))
        k2 = ease((t - (31.95 + 0.05 * j)) / 0.45); o.location = base.lerp(vp + off, k2)
        rr = a['rot'] + V((t * 0.8, t * 0.6, t * 0.5)) * (1 - k2)
        o.rotation_euler = (rr.x, rr.y, rr.z)
        if k2 > 0.5: o.rotation_euler = (off.normalized()).to_track_quat('-X', 'Z').to_euler()
    if s9:
        for vv in VENS[:12]:
            vv['o'].location = (vv['x0'] + 0.25 * (t - t0), vv['y0'], vv['z0'])

LBL = []
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if len(argv) >= 2:
    f0, f1 = int(argv[0]), int(argv[1]); stp = int(argv[2]) if len(argv) > 2 else 1
    OUTA = os.environ.get('OUTA', '/tmp/jv'); os.makedirs(OUTA, exist_ok=True)
    TT = os.environ.get('TT')
    frames = [int(round(float(x) * FPS)) for x in TT.split(',')] if TT else range(f0, f1, stp)
    for f in frames:
        fp = os.path.join(OUTA, 'f_%04d.png' % f)
        if os.path.exists(fp) and not os.environ.get('FORCE'): continue
        state(f / FPS); sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
        json.dump(LBL, open(os.path.join(OUTA, 'l_%04d.json' % f), 'w'))
print('VASO OK')
