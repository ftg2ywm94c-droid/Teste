# Jararaca: animação do mundo de fora (cenas 1, 2, 6, 7, 8 e 10). Uso: blender -b -P trilha_anim.py -- f0 f1 passo
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'trilha.py')).read())
FPS = 30
HEAD.scale = (1.35, 1.35, 1.35)
def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def ease_in(x): x = min(1.0, max(0.0, x)); return x ** 3
def ease_out(x): x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3

# ---------- pé: calcanhar como pivô ----------
HEEL = bpy.data.objects.new('heel', None); COL.objects.link(HEEL)
SHOE.parent = HEEL; SHOE.location = (5.4, 0, 0)
FOOT_YAW = 0.0                    # o pé aponta para +y (atravessa a trilha)
HEEL_POS = V((31.0, 0.0, 0.0))           # calcanhar plantado
def foot(t):
    """Antes do contato: arco no ar; 0,9 s contato do calcanhar; até 1,25 s o pé assenta (pivô no calcanhar)."""
    tc = 0.9
    if t < tc:
        u = ease_in(t / tc) * 0.55 + 0.45 * (t / tc)            # desacelera no fim? não: o pé acelera para baixo (peso)
        u = min(1.0, t / tc); x = -12 + (HEEL_POS.x + 12) * (1 - (1 - u) ** 2)
        z = 16.0 * math.sin(math.pi * (0.35 + 0.65 * u)) * (1 - u) ** 0.8
        pos = V((x, HEEL_POS.y, z)); pitch = math.radians(-18 - 6 * (1 - u))
    else:
        pos = HEEL_POS.copy(); pitch = math.radians(-18) * (1 - ease((t - tc) / 0.35))
        pitch += math.radians(1.2) * math.sin(max(0, t - 1.25) * 9) * math.exp(-max(0, t - 1.25) * 6)   # assentamento
    HEEL.location = pos; HEEL.rotation_euler = (0, pitch, FOOT_YAW)
    # canela: inclina para frente enquanto o corpo avança sobre o pé plantado
    sh = -14 + 26 * ease((t - 0.6) / 2.4)
    ANK.rotation_euler = (0, math.radians(sh) - pitch * 0.0, 0)

# ---------- cobra ----------
LTOT = 118.0
def spiral_coil(Lc, rot, ph):
    """Espiral do rabo (centro) para fora com comprimento Lc. Devolve pontos do rabo até a ponta de fora."""
    pts = []; s = 0.0; psi = 0.0; prev = None
    while s < Lc:
        r = 5.5 + 4.6 * psi / (2 * math.pi)
        p = V((r * math.cos(psi + rot), r * math.sin(psi + rot), 1.0 + 0.25 * math.sin(psi * 3 + ph) * 0.3))
        if prev is not None: s += (p - prev).length
        pts.append(p); prev = p; psi += 0.05
    return pts
def bez(p0, p1, p2, p3, n):
    return [p0 * (1 - u) ** 3 + p1 * 3 * u * (1 - u) ** 2 + p2 * 3 * u * u * (1 - u) + p3 * u ** 3 for u in np.linspace(0, 1, n)]
def snake(t, hpos, hdir, gape, fang):
    """hpos: nuca da cabeça; hdir: direção do focinho; gape: abertura da boca (rad); fang: 0 dobrada, 1 ereta."""
    hdir = hdir.normalized()
    HEAD.location = hpos + hdir * 3.4 * HEAD.scale[0]
    HEAD.rotation_euler = hdir.to_track_quat('X', 'Z').to_euler(); HEAD.rotation_euler.rotate_axis('X', -0.45 * min(1.0, gape / 1.2))
    JAW.rotation_euler = (0, gape, 0)
    FANGP.rotation_euler = (0, math.radians(95) * (1 - fang) + math.radians(-55) * fang, 0)
    # pescoço: da nuca para trás até a espiral
    approx = 26.0
    for _ in range(3):
        coil = spiral_coil(LTOT - approx, 0.0, t * 0.8)
        th_e = math.atan2(coil[-1].y, coil[-1].x); rot = -1.9 - th_e
        cr, sr = math.cos(rot), math.sin(rot); coil = [V((p.x * cr - p.y * sr, p.x * sr + p.y * cr, p.z)) for p in coil]
        C = coil[-1]; tc_ = (coil[-1] - coil[-2]).normalized()
        nk = bez(hpos, hpos - hdir * 9, C + tc_ * 10, C, 40)
        approx = sum((b - a).length for a, b in zip(nk, nk[1:]))
    # leve ondulação no pescoço (nunca parado)
    for i, p in enumerate(nk):
        w = math.sin(math.pi * i / (len(nk) - 1))
        nk[i] = p + V((0, 0, 0.35 * w * math.sin(t * 3.1 + i * 0.3)))
    path = nk + list(reversed(coil))[1:]
    set_body(path)

# ---------- câmera ----------
def look(pos, tgt, lens, roll=0.0):
    CAM.location = pos; d = (V(tgt) - V(pos)); q = d.to_track_quat('-Z', 'Y')
    CAM.rotation_euler = q.to_euler(); CAM.rotation_mode = 'XYZ'
    CAM.data.lens = lens; CAM.data.dof.focus_distance = d.length
    if roll: CAM.rotation_euler.rotate_axis('Z', roll)

# ---------- cena 6: perna deitada, incha e arroxeia ----------
LX, LY, LZ = LEGBASE[:, 0], LEGBASE[:, 1], LEGBASE[:, 2]
LTH = np.arctan2(LY, LX); LR = np.hypot(LX, LY)
TH_B, Z_B = -2.3, 4.0                             # local da picada na perna (lado de trás-de fora, 4 cm acima do tornozelo)
def leg_swell(sw, rb):
    dth = np.angle(np.exp(1j * (LTH - TH_B)))
    arc = dth * LR; dz = LZ - Z_B; dist = np.sqrt(arc ** 2 + dz ** 2)
    zin = np.clip((LZ - 2.6) / 2.5, 0, 1); zin = zin * zin * (3 - 2 * zin)
    k = 1 + sw * np.exp(-(dz / 10.0) ** 2) * (0.6 + 0.4 * np.cos(dth)) * (LZ < 30) * zin
    P_ = np.stack([LX * k, LY * k, LZ], -1)
    LEG.data.vertices.foreach_set('co', P_.reshape(-1))
    mott = 1.0
    bru = np.clip((rb - dist) / 6.0, 0, 1) * np.exp(-(dist / 9.0) ** 2) ** 0.6 * mott
    LEG.data.attributes['bru'].data.foreach_set('value', bru.astype(np.float32))
    hole = np.zeros_like(dist)
    for sd in (-1, 1):
        dd = np.sqrt((arc - sd * 0.55) ** 2 + dz ** 2); hole = np.maximum(hole, np.clip(1 - dd / 0.16, 0, 1))
    LEG.data.attributes['hole'].data.foreach_set('value', hole.astype(np.float32))
    LEG.data.update()
BRUN = bpy.data.materials['legskin'].node_tree.nodes['BRUISE'].outputs[0]
def scene6(t):
    u = ease((t - 20.58) / 2.6)
    HEEL.location = V((31.0, 0, 0)); HEEL.rotation_euler = (0, math.radians(-88), 0); ANK.rotation_euler = (0, 0, 0.7)
    leg_swell(0.24 * u, 3 + 15 * u); BRUN.default_value = 0.35 + 0.65 * u
    HEAD.location = (0, 0, -100); BODY.location = (0, 0, -100)
    SUN.rotation_euler = (V((0, 0, 0)) - V((80 - 160 * u, -60, 120))).to_track_quat('-Z', 'Y').to_euler()
    CAN.location = (60 * u, 20 * u, 0)
    w = ease((t - 20.58) / 2.88)
    look(V((-22, -24, 42)).lerp(V((-34, -30, 54)), w), V((16, 0, 4)).lerp(V((14, 0, 4)), w), 34 - 6 * w)

# ---------- cena 2: zoom nas presas e na gota de veneno ----------
from bpy_extras.object_utils import world_to_camera_view
simple('venomliq', (0.98, 0.7, 0.18), 0.04, 0.9, (1, 0.7, 0.2), 1.0, 0.05)
bmd = bmesh.new(); bmesh.ops.create_uvsphere(bmd, u_segments=20, v_segments=14, radius=0.035)
DROP = mesh_obj('vdrop', [v.co.copy() for v in bmd.verts], [[v.index for v in f.verts] for f in bmd.faces], 'venomliq'); bmd.free(); DROP.hide_render = True
def fang_pt(i, u):
    bpy.context.view_layer.update()
    p = V((-0.28 * u * u, 0, -0.85 * math.sin(u * 1.35) / math.sin(1.35)))
    return FANGS[i].matrix_world @ p
def seat_bite(hp, hd, t, depth=0.3):
    """Move a cabeça para que as pontas das presas fiquem 'depth' cm dentro da pele da perna."""
    for _ in range(3):
        snake(t, hp, hd, math.radians(72), 1.0)
        bpy.context.view_layer.update()
        tipw = (fang_pt(0, 1.0) + fang_pt(1, 1.0)) * 0.5
        Mi = LEG.matrix_world.inverted(); tl = Mi @ tipw
        th = math.atan2(tl.y, tl.x); rl = math.hypot(tl.x, tl.y); target = leg_radius(th, tl.z) - depth
        dl = V((math.cos(th), math.sin(th), 0)) * (rl - target)
        dw = LEG.matrix_world.to_3x3() @ dl
        hp = hp - dw
    return hp
def scr(p):
    c = world_to_camera_view(sc, CAM, p); return (c.x, 1 - c.y)
def scene2(t):
    foot(min(t, 3.4))
    hp = V((30.3, -0.6, 15.0)); hd = V((1, -0.12, 0.1))
    pul = 0.08 * math.sin(t * 7) * math.exp(-(t - 2.86) * 1.5)                 # a cabeça ainda treme do impacto
    hp = seat_bite(hp + V((pul, 0, 0)), hd, t)
    TONGUE.scale = (0.01, 1, 1)
    fi = 0 if fang_pt(0, 0.5).y < fang_pt(1, 0.5).y else 1
    tip = fang_pt(fi, 0.92); base = fang_pt(fi, 0.15)
    # zoom contínuo: do plano da mordida até a presa (rótulo "presa") e depois até a gota (rótulo "veneno")
    u1 = ease((t - 2.86) / 0.9) * 0.6; u2 = 0.0
    tgt = TBITE.lerp(base.lerp(tip, 0.5), u1).lerp(base.lerp(tip, 0.75), u2)
    pos = CEND.lerp(tgt + V((-2.5, -9.0, 2.0)), u1).lerp(tgt + V((-1.0, -3.4, 1.4)), u2)
    look(pos, tgt, 28 + 14 * u1 + 18 * u2)
    # gota de veneno escorre pelo canal da presa até entrar na pele
    if t > 4.7:
        g = ease_in((t - 4.7) / 1.4) if t < 6.1 else 1.0
        DROP.hide_render = False; DROP.location = fang_pt(fi, 0.1 + 0.5 * g); s_ = 0.8 + 0.5 * g; DROP.scale = (s_, s_, s_ * (1 + 0.6 * g))
    else: DROP.hide_render = True
    if 4.42 <= t: LBL.append(('presa',) + scr(fang_pt(fi, 0.35)) + (min(1.0, (t - 4.42) / 0.2) * (1 - ease((t - 5.4) / 0.2)),))
    if 5.60 <= t: LBL.append(('veneno',) + scr(DROP.location) + (min(1.0, (t - 5.6) / 0.2),))

CEND = V((16, -66, 12.0)); TEND = V((20, 0, 10.0)); TBITE = V((29, 0, 12.5))
LBL = []
def state(t):
    global LBL; LBL = []
    if 2.86 < t < 3.7: return scene2(t)
    if t >= 20.5: return scene6(t)
    foot(t)
    # cabeça: repouso baixo -> antecipação (pescoço recolhe em S, cabeça sobe) -> bote no tornozelo
    rest = V((10.0, -4.0, 4.0)); cocked = V((8.0, -3.0, 9.0))
    bite = V((30.3, -0.6, 15.0))                       # nuca no momento da mordida
    if t < 1.53: hp = rest + V((0, 0, 0.3 * math.sin(t * 4))); hd = V((1, 0.1, 0.05)); gape = 0.0; fang = 0.0
    elif t < 2.55:
        u = ease((t - 1.53) / 0.6); hp = rest.lerp(cocked, u) + V((0, 0, 0.2 * math.sin(t * 9))); hd = V((1, -0.15, 0.25 * u)); gape = 0.0; fang = 0.0
    else:
        u = ease_in((t - 2.55) / 0.31) if t < 2.86 else 1.0
        hp = cocked.lerp(bite, u); hd = V((1, -0.12, 0.25 - 0.15 * u)); gape = math.radians(72) * ease((t - 2.5) / 0.25); fang = ease((t - 2.5) / 0.3)
    snake(t, hp, hd, gape, fang)
    TONGUE.scale = (1.0 if (t % 1.3) < 0.35 and t < 2.4 else 0.01, 1, 1)
    # câmera do gancho: rente ao chão, atrás da cobra, push-in lento
    u = ease(t / 3.48)
    pan = ease((t - 2.45) / 0.55)                       # a câmera acompanha o bote até a mordida
    look(V((14, -110, 16.0)).lerp(CEND, u), V((16, 0, 11)).lerp(TEND, u).lerp(TBITE, pan), 22 + 6 * u)

if __name__ == '__main__' or True:
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if len(argv) >= 2:
        f0, f1 = int(argv[0]), int(argv[1]); stp = int(argv[2]) if len(argv) > 2 else 1
        OUTA = os.environ.get('OUTA', '/tmp/jt'); os.makedirs(OUTA, exist_ok=True)
        TT = os.environ.get('TT')
        frames = [int(round(float(x) * FPS)) for x in TT.split(',')] if TT else range(f0, f1, stp)
        for f in frames:
            fp = os.path.join(OUTA, 'f_%04d.png' % f)
            if os.path.exists(fp) and not os.environ.get('FORCE'): continue
            state(f / FPS); sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
            json.dump(LBL, open(os.path.join(OUTA, 'l_%04d.json' % f), 'w'))
