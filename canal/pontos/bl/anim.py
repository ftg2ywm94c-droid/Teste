# Animação dos pontos: state(t) posiciona tudo no tempo t (s) e grava os rótulos projetados.
# Um mundo só (o bloco de pele em corte); a câmera viaja sem nenhum corte duro.
import bpy, os, sys, json, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'cena.py')).read())
from mathutils import Vector, Quaternion, Matrix
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FPS = 30; DUR = 32.8
LABELS = []
def V(*a): return Vector(a)
def proj(p):
    from bpy_extras.object_utils import world_to_camera_view
    c = world_to_camera_view(sc, CAM, Vector(p)); return c.x, 1 - c.y
def look(cam_loc, tgt, lens, focus=None, fstop=2.0):
    CAM.location = cam_loc; CAM.rotation_euler = (Vector(tgt) - Vector(cam_loc)).to_track_quat('-Z', 'Y').to_euler()
    CAM.data.lens = lens; CAM.data.dof.focus_distance = ((Vector(focus) if focus else Vector(tgt)) - Vector(cam_loc)).length; CAM.data.dof.aperture_fstop = fstop
def aim(l, loc, tgt):
    l.location = Vector(loc); l.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def label(txt, p, a):
    if a <= 0.01: return
    bpy.context.view_layer.update(); u, v = proj(p); LABELS.append([txt, u, v, a])
def herm(keys, t):
    """Hermite cúbica pelos pontos-chave (t, valor); tangente zero no primeiro e no último (sai e chega devagar)."""
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    for i in range(len(keys) - 1):
        if keys[i][0] <= t <= keys[i + 1][0]: break
    (t0, p0), (t1, p1) = keys[i], keys[i + 1]; h = t1 - t0; u = (t - t0) / h
    def tan(j):
        if j == 0 or j == len(keys) - 1: return p0 * 0.0
        return (keys[j + 1][1] - keys[j - 1][1]) / (keys[j + 1][0] - keys[j - 1][0])
    m0, m1 = tan(i) * h, tan(i + 1) * h
    h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
    return p0 * h00 + m0 * h10 + p1 * h01 + m1 * h11
def hide(o, h):
    o.hide_render = h
    for ch in o.children: hide(ch, h)
def win(t, a, b, c, d): return sstep(a, b, t) * (1 - sstep(c, d, t))
def bez(p0, p1, p2, n=30):
    return [p0 * (1 - u) ** 2 + p1 * 2 * u * (1 - u) + p2 * u * u for u in (i / (n - 1) for i in range(n))]
def arclen(pts): return sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))
L0 = {l.name: (l.location.copy(), l.data.energy, tuple(l.data.color)) for l in (BKEY, BFILL, BRIM, BTOP)}
DRM = bpy.data.materials['derm'].node_tree.nodes
SEAMV = bpy.data.materials['seam'].node_tree.nodes['SCAR'].outputs[0]

# ---------------- fechamento do corte ----------------
def closure(t):
    c = -0.035 * win(t, 5.5, 5.8, 5.85, 6.05)                    # antecipação: a pele resiste antes de ceder
    c += 0.995 * sstep(5.85, 7.41, t)
    c -= 0.012 * math.sin(max(0.0, t - 7.41) * 14) * math.exp(-max(0.0, t - 7.41) * 5) * (t > 7.41)   # assenta elástico
    c -= 0.06 * win(t, 11.6, 11.95, 12.1, 12.6)                  # "porta": as bordas forçam e o fio segura
    return min(c, 0.995)

# ---------------- agulha e fio ----------------
K_TOP = V(0.0, YT, 0.035)                                      # nó em cima do corte
def alpha_tip(t):
    """Ângulo da ponta da agulha no círculo (rad): entra pela esquerda, passa por baixo do corte, sai pela direita."""
    keys = [(0.0, V(math.radians(205), 0, 0)), (2.67, V(math.radians(270), 0, 0)), (4.04, V(math.radians(358), 0, 0)), (5.5, V(math.radians(545), 0, 0))]
    return herm(keys, t).x
FAR_L = V(-0.9, YT, 2.4); FAR_R = V(1.1, YT, 2.5)
def thread_state(t, c):
    """Devolve (pontos do fio, mostrar nó, pontas)."""
    e_in = deform(circ(TH_IN), c); e_out = deform(circ(TH_OUT), c)
    def arc(a0, a1, n=60):                                      # arco do fio dentro da pele (segue a pele que fecha)
        if a1 <= a0: return []
        return [deform(circ(a0 + (a1 - a0) * i / (n - 1)), c) for i in range(n)]
    if t < 5.75:
        a = alpha_tip(t); tail = a - math.pi
        if tail <= TH_IN:                                       # a cauda da agulha ainda está fora: o fio sobe por trás dela
            p = circ(tail); tg = V(math.sin(tail), 0, -math.cos(tail))     # tangente para trás no círculo
            return bez(p, p + tg * 0.5, FAR_L), False
        inside = arc(TH_IN, min(tail, TH_OUT))[::-1]           # da cauda até a entrada
        left = bez(e_in, e_in + V(-0.35, 0, 0.35), FAR_L)
        pts = left[::-1] + inside[::-1] if False else left[::-1] + inside[::-1]
        pts = left[::-1] + arc(TH_IN, min(tail, TH_OUT))
        if tail > TH_OUT:                                       # a agulha já saiu: o fio vai da saída até ela
            pn = NEEDLE.matrix_world @ NEEDLE.data.vertices[NEEDLE_TAIL].co
            pts += bez(e_out, e_out + V(0.2, 0, 0.25), pn)[1:]
        return pts, False
    # o nó: as duas pontas de fora encurtam até o nó em cima do corte e esticam
    k = sstep(5.75, 7.2, t)
    slack = 1 - sstep(6.9, 7.41, t)
    loose = 0.025 * sstep(27.3, 28.2, t)                        # cena 7: o fio afrouxa, já não faz força
    K = K_TOP + V(0, 0, loose * 0.6)
    endL = FAR_L.lerp(K, k); endR = FAR_R.lerp(K, k)
    left = bez(e_in, (e_in.lerp(endL, 0.5)) + V(-0.1 * slack, 0, 0.25 * slack + loose), endL)
    right = bez(e_out, (e_out.lerp(endR, 0.5)) + V(0.1 * slack, 0, 0.25 * slack + loose), endR)
    pts = left[::-1] + arc(TH_IN, TH_OUT) + right
    return pts, k > 0.85
NEEDLE_TAIL = max(range(len(NEEDLE.data.vertices)), key=lambda i: -NEEDLE.data.vertices[i].co.x)   # ponto mais à esquerda no local (θ = π)

def place_needle(t):
    a = alpha_tip(t)
    NEEDLE.location = CN + V(0, YT, 0); NEEDLE.rotation_euler = (0, -a, 0)
    lift = sstep(5.3, 6.1, t)
    NEEDLE.location += V(0.9 * lift, 0, 1.9 * lift * lift)
    hide(NEEDLE, t > 6.1)

# ---------------- cena ----------------
def state(t):
    LABELS.clear()
    c = closure(t); set_close(c)
    # coágulo: espremido pelas bordas, depois limpo pelas células
    sq = max(0.04, 1 - c); clean = sstep(15.8, 17.3, t)
    CLOT.scale = (sq * (1 - 0.9 * clean), 1, 1); CLOT.hide_render = clean > 0.97
    for i, o in enumerate(GRAN):
        z = o['z']; g = G(z) * max(0.12, 1 - c)
        o.location = V(o['fx'] * g, -0.012, z)
        eat = sstep(15.79 + 0.06 * i, 16.4 + 0.06 * i, t)
        s_ = max(0.0, 1 - eat); o.scale = (s_,) * 3; o.hide_render = s_ < 0.02
    # linha do corte: aparece quando as bordas encostam; clareia na cena 7
    SEAM.hide_render = c < 0.9; SEAMT.hide_render = c < 0.9
    SEAMV.default_value = 0.35 * sstep(16.0, 17.5, t) + 0.6 * sstep(25.6, 28.5, t)
    DRM['INF'].outputs[0].default_value = 0.35 * sstep(13.0, 15.0, t) * (1 - sstep(24.0, 28.0, t))
    # epiderme nova (cena 7)
    ep = sstep(26.5, 27.8, t); EPNEW.hide_render = ep < 0.01; EPNEW.scale = (max(0.01, ep), 1, 1)
    # agulha e fio
    place_needle(t); bpy.context.view_layer.update()
    pts, knot = thread_state(t, c)
    # cena 8: pinça levanta o nó, tesoura corta, o fio sai pelo próprio canal
    hide(TWZ, not (28.9 < t)); hide(SCI, not (28.9 < t < 31.2))
    KNOT.hide_render = not knot
    for tl in TAILS: tl.hide_render = not knot
    kpos = K_TOP + V(0, 0, 0.025 * sstep(27.3, 28.2, t) * 0.6)
    if t >= 29.94 - 0.3:
        e_in = deform(circ(TH_IN), c)
        ang = TH_IN + (TH_OUT - TH_IN) * 1.0
        pull = sstep(29.94, 31.1, t) ** 1.6                    # o fio sai cada vez mais rápido
        arcp = [deform(circ(TH_IN + (TH_OUT - TH_IN) * i / 59), c) for i in range(60)]
        Ltot = arclen(arcp); keep = max(0.0, 1 - pull)
        nk = max(2, int(60 * keep)); inside = arcp[:nk] if keep > 0.01 else []
        L_left0 = (kpos - e_in).length
        dirk = V(-0.35, 0, 0.94).normalized()
        lift0 = 0.06 * sstep(29.17, 29.6, t)                   # antecipação: a pinça levanta o nó um pouco antes do corte
        kpos = e_in + (kpos + V(0, 0, lift0) - e_in).normalized() * L_left0
        kpos = kpos.lerp(e_in + dirk * (L_left0 + Ltot * pull + 0.06), sstep(29.94, 30.3, t))
        pts = bez(kpos, kpos.lerp(e_in, 0.5) + V(0, 0, 0.02), e_in)[:-1] + (inside if inside else [e_in])
        if len(pts) < 2: pts = [kpos, e_in]
        KNOT.hide_render = False
        hide(THREAD, t > 31.3); hide(KNOT, t > 31.3)
        for tl in TAILS: tl.hide_render = t > 31.3
    elif knot:
        hide(THREAD, False)
    else:
        hide(THREAD, False)
    if len(pts) >= 2: set_tube(THREAD, pts, 0.011)
    if not KNOT.hide_render:
        KNOT.location = kpos
        for i, tl in enumerate(TAILS):
            sd = -1 if i == 0 else 1
            cut = 0.0
            tp = [kpos, kpos + V(0.05 * sd, 0, 0.06), kpos + V(0.1 * sd, 0, 0.1 - cut)]
            set_tube(tl, tp, 0.0105, 8)
    # pinça: entra em arco, segura o nó e sobe com ele
    if 28.9 < t:
        a_in = sstep(28.9, 29.4, t)
        tip = kpos + V(-0.02, -0.01, 0.03)
        start = V(-1.6, YT - 0.05, 1.6)
        mid = start.lerp(tip, 0.5) + V(0, 0, 0.35)
        p = start * (1 - a_in) ** 2 + mid * 2 * a_in * (1 - a_in) + tip * a_in * a_in
        TWZ.location = p; TWZ.rotation_euler = (math.radians(90), math.radians(55), math.radians(180))
        grip = sstep(29.2, 29.4, t)
        for ch, sd in zip(TWZ.children, (-1, 1)): ch.rotation_euler = (0, 0, -sd * math.radians(4) * grip)
        if t > 31.0:
            out = sstep(31.0, 31.8, t); TWZ.location = p + V(-1.0 * out, 0, 1.2 * out)
            hide(TWZ, out > 0.98)
    # tesoura: entra pela direita, fecha no "tira" (clique) e sai
    if 28.9 < t < 31.2:
        a_in = sstep(29.0, 29.5, t) * (1 - sstep(30.2, 30.9, t))
        cutp = deform(circ(TH_OUT), c) + V(-0.05, 0, 0.03)
        SCI.location = cutp + V(1.4 * (1 - a_in), -0.04, 1.1 * (1 - a_in)); SCI.rotation_euler = (math.radians(90), math.radians(30), 0)
        op = 1 - sstep(29.45, 29.61, t)
        for bl_, sd in zip(BLADES, (-1, 1)): bl_.rotation_euler = (math.radians(14) * op * sd, 0, 0)
    # células de defesa (cena 4): saem espremidas do vaso e rastejam até a linha; engolem os grânulos
    for k, cl in enumerate(CELLS):
        t0 = 14.5 + 0.09 * k
        rs = random.Random(k)
        lum = V(VES[0] + rs.uniform(-0.04, 0.04), -0.03, VES[1] + rs.uniform(-0.04, 0.04))
        gz = GRAN[(k * 3) % len(GRAN)]['z']
        tgt = V((0.05 + 0.04 * (k % 3)) * (1 if k % 2 else -1) * 0.6 + 0.02, -0.035, gz + rs.uniform(-0.02, 0.02))
        kk = sstep(t0, t0 + 1.25, t)
        mid = lum.lerp(tgt, 0.5) + V(0, -0.02, 0.06)
        p = lum * (1 - kk) ** 2 + mid * 2 * kk * (1 - kk) + tgt * kk * kk
        p += V(0.005 * math.sin(t * 3 + k), 0, 0.005 * math.cos(t * 2.6 + k)) * kk
        back = sstep(17.2 + 0.05 * k, 18.4 + 0.05 * k, t)          # terminada a limpeza, voltam para o vaso
        p = p.lerp(lum + V(0.05 * (k % 3), 0, -0.05), back)
        cl.location = p
        sqz = math.exp(-((t - t0 - 0.15) / 0.13) ** 2)
        crawl = 0.08 * math.sin(t * 9 + k) * (kk * (1 - kk)) * 4
        cl.scale = (1 + 0.35 * sqz + crawl, 1, 1 - 0.3 * sqz - crawl * 0.5)
        hid = t < t0 - 0.05 or t > 18.45 + 0.05 * k
        hide(cl, hid)
    # fibroblastos e colágeno (cena 5): as fibras crescem de um lado para o outro e apertam no "costura"
    for k, fb in enumerate(FIBROS):
        sd = -1 if k % 2 == 0 else 1
        z = -0.1 - 0.05 * k
        fb.location = V(sd * (0.2 + 0.02 * (k % 3)), -0.03, z + 0.01 * math.sin(t * 2 + k))
        fb.scale = (2.0 + 0.1 * math.sin(t * 3 + k), 0.9, 0.55)
        a = sstep(17.2, 17.8, t) * (1 - sstep(25.6, 26.5, t))
        hide(fb, a < 0.02)
        if a < 1: fb.scale = (fb.scale.x * max(a, 0.02), fb.scale.y * max(a, 0.02), fb.scale.z * max(a, 0.02))
    tight = sstep(20.4, 21.6, t)
    for k, (fo, z, x0) in enumerate(FIBERS):
        fo['grow'] = sstep(17.9 + 0.11 * k, 18.9 + 0.11 * k, t) * 1.001
        fo.hide_render = fo['grow'] < 0.005
        fo.location = V(0, 0, z * 0.0); fo.scale = (1, 1, 1)
        # aperta: a ondulação diminui (escala vertical em volta da altura da fibra)
        fo.scale.z = 1 - 0.55 * tight; fo.location.z = z * 0.55 * tight
    # vasos novos (cena 6) e o sangue correndo em pulsos
    for k, (so, path) in enumerate(SPROUTS):
        so['grow'] = sstep(22.53 + 0.14 * k, 23.9 + 0.14 * k, t) * 1.001; so.hide_render = so['grow'] < 0.005
    for i, bd in enumerate(BEADS):
        so, path = SPROUTS[i % len(SPROUTS)]
        u = ((t - 24.07) * 0.55 + i * 0.21) % 1.0
        show = t > 24.07 + 0.05 * i and so['grow'] > 0.99
        bd.hide_render = not show
        if show:
            j = u * (len(path) - 1); j0 = int(j); j1 = min(j0 + 1, len(path) - 1)
            bd.location = Vector(path[j0]).lerp(Vector(path[j1]), j - j0) + V(0, -0.012, 0)
            _p = 1 + 0.25 * math.sin(2 * math.pi * 1.2 * (t - 24.07)); bd.scale = (_p, 0.6 * _p, _p)

    # ---------------- câmera (viaja sem corte) ----------------
    CAM1 = (V(0.05, -3.9, 1.0), V(0.0, 0.0, -0.3), 40)
    keys = [
        (0.0, *CAM1),
        (3.64, V(0.0, -3.35, 0.85), V(0.0, 0.0, -0.26), 40),
        (5.6, V(0.5, -3.55, 0.85), V(0.18, 0.0, -0.22), 38),
        (7.6, V(-0.25, -3.45, 0.8), V(0.0, 0.0, -0.2), 38),
        (9.3, V(0.55, -1.75, 0.25), V(0.0, 0.0, -0.14), 40),       # virada: arco até a linha
        (12.6, V(0.35, -1.6, 0.18), V(0.0, 0.0, -0.16), 40),
        (13.6, V(0.4, -1.45, -0.3), V(0.3, 0.0, -0.42), 40),       # entra na derme
        (14.9, V(0.45, -1.45, -0.4), V(0.3, 0.0, -0.4), 40),     # o vaso
        (16.6, V(0.22, -1.35, -0.28), V(0.06, 0.0, -0.24), 40),    # as células na linha
        (18.3, V(-0.25, -1.35, -0.06), V(0.0, 0.0, -0.2), 40),     # colágeno
        (21.6, V(0.25, -1.2, -0.24), V(0.0, 0.0, -0.24), 42),
        (23.2, V(0.1, -1.9, -0.6), V(0.0, 0.0, -0.45), 40),        # recua e sobe com os vasos
        (25.4, V(0.0, -2.5, -0.1), V(0.0, 0.0, -0.32), 38),
        (27.8, V(0.0, -3.6, 0.85), V(0.0, 0.0, -0.3), 38),         # o corte inteiro
        (29.3, V(0.05, -2.7, 0.9), V(0.0, 0.0, -0.02), 38),        # push-in no nó
        (30.6, V(0.05, -2.8, 0.95), V(-0.1, 0.0, 0.05), 38),
        (32.0, *CAM1), (32.8, *CAM1)]
    loc = herm([(k[0], k[1]) for k in keys], t); tgt = herm([(k[0], k[2]) for k in keys], t)
    lens = herm([(k[0], Vector((k[3], 0, 0))) for k in keys], t).x
    foc = V(tgt.x, -0.02, tgt.z)
    near = 1 - min(1.0, max(0.0, ((loc - tgt).length - 1.6) / 1.8))
    look(loc, tgt, lens, foc, 3.0 - 1.4 * near)
    # luz: fill mais frio no arco da virada; varredura de luz (passagem do tempo) na cena 7
    cool = win(t, 8.38, 9.0, 11.8, 12.9)
    BFILL.data.color = Vector(L0['bfill'][2]).lerp(Vector((0.66, 0.8, 1.0)), cool); BFILL.data.energy = L0['bfill'][1] * (1 + 0.5 * cool)
    sw = sstep(25.4, 26.9, t)
    aim(BKEY, V(-2.5 + 5.0 * sw, -3.0, 3.6 + 0.8 * math.sin(math.pi * sw)), V(0, 0, -0.3))
    BKEY.data.energy = L0['bkey'][1] * (1 + 0.25 * math.sin(math.pi * sw))
    label('ponto', K_TOP + V(0, 0, 0.16), win(t, 8.65, 9.0, 12.5, 12.95))
    label('colágeno', V(0.0, -0.01, 0.06), win(t, 18.51, 18.85, 21.6, 22.1))

def render_frames(times, outdir, names):
    os.makedirs(outdir, exist_ok=True)
    for t, nm in zip(times, names):
        fp = os.path.join(outdir, nm + '.png')
        if os.path.exists(fp) and not os.environ.get('FORCE'): continue
        state(t); sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
        json.dump(LABELS, open(os.path.join(outdir, nm.replace('f_', 'l_') + '.json'), 'w'))
for _n in filter(None, os.environ.get('HIDE', '').split(',')): bpy.data.objects[_n].hide_render = True  # diagnóstico
if os.environ.get("RAYS"): exec(open(os.environ["RAYS"]).read()); raise SystemExit
OUTA = os.environ.get('OUTA', os.path.join(HERE, 'out'))
if os.environ.get('TT'):
    ts = [float(x) for x in os.environ['TT'].split(',')]
    render_frames(ts, OUTA, ['f_%04d' % round(x * FPS) for x in ts])
elif len(args) >= 2:
    f0, f1 = int(args[0]), int(args[1]); st = int(args[2]) if len(args) > 2 else 1
    fs = list(range(f0, min(f1, int(round(DUR * FPS))), st))
    render_frames([f / FPS for f in fs], OUTA, ['f_%04d' % f for f in fs])
