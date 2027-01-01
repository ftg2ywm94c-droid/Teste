# Animação do mundo de fora (a perna). Mesmos tempos da narração que anim.py (mundo de dentro).
# Mundo de fora: 0 a 13,6 s e 25,58 a 32,8 s. As transições com o mundo de dentro são misturas (sem corte seco) feitas no compose.
import bpy, os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'perna.py')).read())
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FPS = 30; DUR = 32.8
LABELS = []

def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def closure(t):
    """0 = aberto, 1 = bordas encostadas. Antecipação (abre um pouco) antes do puxão, assentamento elástico depois, e a 'porta' forçando."""
    c = -0.08 * math.sin(math.pi * ease((t - 5.5) / 0.4)) * (t < 5.9)
    c += ease((t - 5.85) / 1.56) * 1.0
    if t > 7.41: c += 0.04 * math.sin((t - 7.41) * 9) * math.exp(-(t - 7.41) * 4)
    c -= 0.12 * math.sin(math.pi * ease((t - 11.6) / 1.0)) * (11.6 < t < 12.6)
    return max(-0.1, min(1.03, c))
def reveal(t):
    """Fração do fio já costurada (o ponto contínuo descendo o corte)."""
    return 0.17 + 0.83 * ease((t + 0.6) / 6.2) ** 0.9 if t < 5.6 else 1.0

def place_needle(t, pts):
    if t > 6.4: NEEDLE.hide_render = True; hide(HOLD, True); return
    NEEDLE.hide_render = False; hide(HOLD, False)
    g = reveal(t); n = len(pts); i0 = max(0, int(g * (n - 1)) - 4); i1 = min(n - 1, i0 + 38)
    seg = pts[i0:i1 + 1]
    if len(seg) < 2: seg = pts[-2:]
    if t > 5.6:                                    # sai da pele e sobe para fora do quadro
        p, nn, lat = frame_at(ZB); k = ease((t - 5.6) / 0.8)
        seg = [q + nn * (9 * k) + V((0, 0, -3 * k)) for q in seg]
    Vt, Ft, Ut = tube_u_geo(seg, 0.1, 10)
    for j in range(len(Ut)):                       # ponta afiada na frente (fim do segmento)
        if Ut[j] > 0.85:
            ring = j // 10; c = seg[ring]; s = max(0.05, (1 - Ut[j]) / 0.15)
            Vt[j] = c + (Vt[j] - c) * s
    me = NEEDLE.data; me.clear_geometry(); me.from_pydata([tuple(v) for v in Vt], [], Ft); me.shade_smooth(); me.update()
    mid = seg[len(seg) * 2 // 3]; pz, nz, lz = frame_at(min(max(mid.z, Z1), Z2))
    hh = (nz * 0.7 + lz * 0.55 + V((0, 0, 0.35))).normalized()
    orient(HOLD, -hh, (seg[-1] - seg[0]).normalized()); HOLD.location = mid

def state(t):
    LABELS.clear()
    c = closure(t)
    heal = ease((t - 25.9) / 2.6)
    scar = 0.1 * heal
    gap = 0.32 * (1 - c) + 0.012; depth = 0.45 * (1 - min(c, 1.0)) + 0.04 * (1 - heal)
    set_wound(gap, depth, scar, 0.1 * heal)
    LEG.data.materials[0].node_tree.nodes['HEAL'].outputs[0].default_value = heal
    # o fio: frouxo (eixo raso) durante a costura, apertado (eixo fundo) depois do puxão, afrouxa um pouco quando a pele já se segura
    dax = 0.12 + 0.95 * max(0.0, min(1.0, c)) - 0.2 * ease((t - 27.3) / 0.9)
    pts, Rh = helix_pts(dax)
    set_tube_u(THREAD, pts, R_TH, 8)
    pull = ease((t - 29.94) / 1.2) ** 1.5          # a pinça puxa o nó de cima: o fio desliza para fora pelo próprio caminho
    THREAD['grow'] = reveal(t) * 1.001 * (1 - pull) if pull > 0 else reveal(t) * 1.001
    THREAD['grow0'] = -0.01
    THREAD.hide_render = pull > 0.995
    place_needle(t, pts)
    up = V((0, 0, 1))
    # nó no topo e a pontinha; na remoção, a pinça levanta o nó e o fio sai esticado pela entrada de cima
    p, n, lat = frame_at(ZT + 0.35); kp0 = p + n * 0.09 - lat * 0.35
    lift = ease((t - 29.6) / 0.3) * 0.25                                   # antecipação: a pinça levanta o nó um pouco antes do puxão
    hd = (n * 0.75 + up * 0.6 - lat * 0.2).normalized()
    kp = kp0 + hd * (lift + 9.0 * pull)
    KNOT.hide_render = pull > 0.995
    if not KNOT.hide_render:
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.11)
        for v in bm.verts: v.co = kp + V((v.co.x * 1.3, v.co.y, v.co.z * 0.8))
        bm.to_mesh(KNOT.data); bm.free(); KNOT.data.shade_smooth()
    set_tube_u(TAILT, [kp, kp + n * 0.25 - lat * 0.5 + up * 0.5, kp + n * 0.3 - lat * 0.9 + up * 1.1], R_TH, 8)
    TAILT.hide_render = KNOT.hide_render
    if t > 29.6 and not KNOT.hide_render:
        set_tube_u(PULLSEG, [pts[0], pts[0].lerp(kp, 0.5), kp], R_TH, 8); PULLSEG.hide_render = False
    else: PULLSEG.hide_render = True
    # pontinha de baixo: a tesoura corta (29,53 s) e o pedaço cortado cai
    pb, nb, lb = frame_at(ZB - 0.4); bp = pb + nb * 0.05 + lb * 0.3
    tip = bp + nb * 0.35 + lb * 0.6 + up * -1.0
    fall = max(0.0, t - 29.53)
    if fall > 0:
        g = 0.5 * 980 * fall ** 2 * 0.02 + 0.0                              # cai acelerando (gravidade)
        cut = bp + nb * 0.12 + lb * 0.15
        set_tube_u(TAILB, [cut + nb * 0.6 * min(1, fall * 4) - up * g, tip + nb * 0.6 * min(1, fall * 4) - up * g], R_TH, 8)
    else:
        set_tube_u(TAILB, [bp, bp.lerp(tip, 0.5) + nb * 0.1, tip], R_TH, 8)
    TAILB.hide_render = t < 5.6 or fall > 0.7
    tools(t, kp, n, lat, bp + nb * 0.12 + lb * 0.15, nb, lb, hd)
    # câmera
    cam_at(t)
    # rótulo "ponto" numa das voltas (cena 3)
    a = ease((t - 8.65) / 0.3) * (1 - ease((t - 12.6) / 0.35))
    if a > 0.01:
        k = int(len(pts) * 0.45); pl = pts[k] if k < len(pts) else pts[-1]
        uv = to_screen(pl); LABELS.append(('ponto', uv[0], uv[1] - 0.06, a))

def hide(o, h):
    o.hide_render = h
    for ch in o.children: ch.hide_render = h
def orient(o, xdir, zhint):
    x = xdir.normalized(); y = zhint.cross(x).normalized(); z = x.cross(y)
    from mathutils import Matrix
    o.rotation_euler = Matrix((x, y, z)).transposed().to_euler()
def tools(t, kp, n, lat, cutp, nb, lb, hd):
    up = V((0, 0, 1))
    # tesoura: entra em arco, corta a pontinha de baixo (clique em 29,53 s) e sai
    vis = 28.95 < t < 30.4; hide(SCI, not vis)
    if vis:
        a_in = ease((t - 28.95) / 0.45); a_out = ease((t - 29.7) / 0.6)
        d = (lb * 0.75 - nb * 0.3 - up * 0.3).normalized() * -1
        off = (lb * 3.0 + nb * 2.0 - up * 1.5) * (1 - a_in) + (lb * 2.5 + nb * 3.5 - up * 2.0) * a_out
        orient(SCI, d, nb); SCI.location = cutp - d * (0.35 * 2.2) + off
        op = 1 - ease((t - 29.42) / 0.11) if t < 29.7 else ease((t - 29.7) / 0.3) * 0.5
        for bl_, sd in zip(BLADES, (-1, 1)): bl_.rotation_euler = (math.radians(18) * op * sd, 0, 0)
    # pinça: chega, segura o nó (29,8 s) e puxa o fio para fora
    vis = 29.1 < t < 31.9; hide(TWZ, not vis)
    if vis:
        a_in = ease((t - 29.1) / 0.7); out = ease((t - 31.15) / 0.7)
        orient(TWZ, -hd, lat)
        TWZ.location = kp + hd * (7 * (1 - a_in)) + hd * 7 * out
        grip = ease((t - 29.75) / 0.12)
        for a_, sd in zip(TWA, (-1, 1)): a_.rotation_euler = (0, 0, -sd * math.radians(3.5) * grip)

# ---------------- câmera ----------------
def look(pos, tgt, lens, up):
    f = (tgt - pos).normalized(); r = f.cross(up).normalized(); u2 = r.cross(f)
    from mathutils import Matrix
    CAM.location = pos; CAM.rotation_euler = Matrix((r, u2, -f)).transposed().to_euler(); CAM.data.lens = lens
    CAM.data.dof.focus_distance = (tgt - pos).length
def wpt(z, du=0.0, h=0.0):
    p, n, lat = frame_at(z); return p + lat * du + n * h, n, lat
def view(z, dist, elev, az, lens, du=0.0, tz=0.0, horiz=True):
    """Câmera olhando para a linha do corte em z, a 'dist' cm. horiz=True: o corte fica deitado no terço de cima do quadro
    (a câmera gira em volta do eixo de visão), deixando a faixa das legendas livre. horiz=False: perna em pé (planos abertos)."""
    p, n, lat = wpt(z, du); upz = V((0, 0, 1))
    d = (n * math.cos(math.radians(az)) + lat * math.sin(math.radians(az)))
    d = (d * math.cos(math.radians(elev)) + upz * math.sin(math.radians(elev))).normalized()
    fh = 2 * dist * math.tan(math.atan(12.0 / lens))                    # altura do quadro em cm na distância do alvo
    if horiz:
        up = -lat; tgt = p + lat * (0.16 * fh)                          # o corte sobe para o terço de cima
    else:
        up = upz; tgt = p + V((0, 0, tz))
    return [tgt + (p - tgt) + d * dist, tgt, lens, up]
H = False
KEYS = [
    (0.0, view(31, 45, -12, -18, 40, 0, 2, H)),
    (3.64, view(29, 30, -8, -12, 42, 0, 0, H)),
    (5.6, view(21, 15, 4, -8, 45)),
    (7.6, view(26, 20, 6, 4, 45)),
    (9.3, view(29, 5.5, 16, 26, 40, -0.2)),
    (11.0, view(26.5, 4.6, 12, 32, 40, -0.1)),
    (12.6, view(25, 3.2, 30, 15, 40)),
    (13.6, view(25, 1.0, 60, 0, 40)),
    (25.58, view(25, 1.1, 60, 0, 40)),
    (26.6, view(26, 5.0, 26, -20, 40)),
    (28.4, view(21, 6.5, 18, -26, 40)),
    (29.3, view(ZB, 7.0, 14, -18, 40)),
    (29.9, view(ZB + 1.5, 8.0, 12, -16, 40)),
    (30.9, view(ZT - 1, 12, 10, -12, 42)),
    (31.6, view(29, 32, -6, -14, 42, 0, 4, H)),
    (32.3, view(31, 60, -14, -20, 38, 0, 6, H)),
    (32.8, view(31, 62, -14, -21, 38, 0, 6, H)),
]
def cam_at(t):
    """Interpolação Catmull-Rom com slow in/out entre as chaves (nunca linear)."""
    ks = KEYS
    if t <= ks[0][0]: k0 = 0; u = 0.0
    elif t >= ks[-1][0]: k0 = len(ks) - 2; u = 1.0
    else:
        k0 = max(i for i in range(len(ks) - 1) if ks[i][0] <= t); u = (t - ks[k0][0]) / (ks[k0 + 1][0] - ks[k0][0])
    u = u * u * (3 - 2 * u) * 0.7 + u * 0.3
    def get(i, j): return ks[max(0, min(len(ks) - 1, i))][1][j]
    def cr(j):
        p0, p1, p2, p3 = get(k0 - 1, j), get(k0, j), get(k0 + 1, j), get(k0 + 2, j)
        if isinstance(p1, (float, int)): return p1 + (p2 - p1) * u
        return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
    up = get(k0, 3).lerp(get(k0 + 1, 3), u).normalized()
    look(cr(0), cr(1), cr(2), up)
    dist = (cr(1) - cr(0)).length; CAM.data.dof.aperture_fstop = 5.6 if dist > 15 else (8.0 if dist > 4 else 11.0)

def to_screen(p):
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update(); c = world_to_camera_view(sc, CAM, p); return (c.x, 1 - c.y)

def render_frames(times, outdir, names):
    os.makedirs(outdir, exist_ok=True)
    for t, nm in zip(times, names):
        fp = os.path.join(outdir, nm + '.png')
        if os.path.exists(fp) and not os.environ.get('FORCE'): continue
        state(t); sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
        json.dump(LABELS, open(os.path.join(outdir, nm.replace('f_', 'l_') + '.json'), 'w'))
if os.environ.get("RAYS"): exec(open(os.environ["RAYS"]).read()); raise SystemExit
OUTA = os.environ.get('OUTA', os.path.join(HERE, 'out_perna'))
if os.environ.get('TT'):
    ts = [float(x) for x in os.environ['TT'].split(',')]
    render_frames(ts, OUTA, ['f_%04d' % round(x * FPS) for x in ts])
elif len(args) >= 2:
    f0, f1 = int(args[0]), int(args[1]); st = int(args[2]) if len(args) > 2 else 1
    fs = [f for f in range(f0, min(f1, int(round(DUR * FPS))), st) if f / FPS < 13.6 or f / FPS >= 25.58]
    render_frames([f / FPS for f in fs], OUTA, ['f_%04d' % f for f in fs])
