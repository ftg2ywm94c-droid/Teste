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
def leg_swell(sw, rb, ind=0.0, cap=False, holes=True):
    dth = np.angle(np.exp(1j * (LTH - TH_B)))
    arc = dth * LR; dz = LZ - Z_B; dist = np.sqrt(arc ** 2 + dz ** 2)
    zin = np.clip((LZ - 2.6) / 2.5, 0, 1); zin = zin * zin * (3 - 2 * zin)
    k = 1 + sw * np.exp(-(dz / 10.0) ** 2) * (0.6 + 0.4 * np.cos(dth)) * (LZ < 30) * zin
    k = k * (1 - ind * np.exp(-((LZ - 17.0) / 1.5) ** 2)) * (1 + 0.5 * ind * np.exp(-((np.abs(LZ - 17.0) - 2.3) / 0.9) ** 2))
    P_ = np.stack([LX * k, LY * k, LZ], -1)
    LEG.data.vertices.foreach_set('co', P_.reshape(-1))
    mott = 1.0
    bru = np.clip((rb - dist) / 6.0, 0, 1) * np.exp(-(dist / 9.0) ** 2) ** 0.6 * mott
    if cap: bru = np.maximum(bru, np.clip((17.0 - 1.8 - LZ) / 4.0, 0, 1) * np.clip((LZ + 1) / 3, 0, 1) * 0.55 * min(1.0, rb / 20)) * np.clip((17.0 - 1.6 - LZ) / 1.0, 0, 1)
    LEG.data.attributes['bru'].data.foreach_set('value', bru.astype(np.float32))
    hole = np.zeros_like(dist)
    for sd in (-1, 1):
        dd = np.sqrt((arc - sd * 0.55) ** 2 + dz ** 2); hole = np.maximum(hole, np.clip(1 - dd / 0.16, 0, 1))
    if not holes: hole = hole * 0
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
    pos = V((-22, -24, 42)).lerp(V((-34, -30, 54)), w); tg = V((16, 0, 4)).lerp(V((14, 0, 4)), w); lens = 34 - 6 * w
    o = ease_out((t - 20.55) / 0.6)                  # zoom-out rápido no "Em horas": sai colado na picada até a perna inteira
    bpy.context.view_layer.update(); bw = bite_world()
    look((bw + (pos - bw).normalized() * 6.0).lerp(pos, o), bw.lerp(tg, o), 50 * (1 - o) + lens * o)
def bite_world():
    r = leg_radius(TH_B, Z_B); return LEG.matrix_world @ V((r * math.cos(TH_B), r * math.sin(TH_B), Z_B))
def band_world():
    return LEG.matrix_world @ V((0, 0, Z_T))
def scene7(t):
    scene6(23.45); show_snakes(True)
    RIMV.outputs[0].default_value = ease((t - 26.3) / 0.35)
    for k, (ob, h) in enumerate(SNAKES):            # nunca parado: respiração leve do corpo e da cabeça
        h.location.z += 0.0; ob.location = (0, 0, 0.12 * math.sin(t * 2.0 + k))
    a = ease((t - 23.46) / 1.1); d = ease((t - 24.56) / 2.6)
    pos = V((-34, -30, 54)).lerp(V((104, -150, 150)), a) + V((-6 * d, 6 * d, -14 * d))
    tg = V((14, 0, 4)).lerp(V((104, -68, 0)), a) + V((-4 * d, 2 * d, 0))
    lens = 30
    b = ease((t - 27.1) / 0.55)                     # desce de volta para a perna (torniquete)
    if b > 0:
        bpy.context.view_layer.update(); bw = band_world()
        pos = pos.lerp(bw + V((-8, -30, 30)), b); tg = tg.lerp(bw, b); lens = 28 + 6 * b
    look(pos, tg, lens)
def scene8(t):
    show_snakes(False); RIMV.outputs[0].default_value = 0.0
    HEEL.location = V((31.0, 0, 0)); HEEL.rotation_euler = (0, math.radians(-88), 0); ANK.rotation_euler = (0, 0, 0.7)
    HEAD.location = (0, 0, -100); BODY.location = (0, 0, -100); CAN.location = (60, 20, 0)
    SUN.rotation_euler = (V((0, 0, 0)) - V((-80, -60, 120))).to_track_quat('-Z', 'Y').to_euler()
    # faixa: chega frouxa, afrouxa mais (antecipação) e então aperta; a pele afunda sob o pano
    a1 = ease((t - 27.46) / 0.18); a2 = ease((t - 27.64) / 0.32)
    slack = 0.12 + 0.05 * a1 - 0.17 * a2 + 0.006 * math.sin(max(0, t - 27.96) * 25) * math.exp(-max(0, t - 27.96) * 8)
    ind = 0.09 * a2
    set_band(slack - ind); BAND.hide_render = False
    for kn in KNOT: kn.hide_render = False
    dk = ease((t - 28.2) / 0.9)                      # "piora": o veneno fica preso embaixo da faixa e a mancha escurece mais rápido
    leg_swell(0.24 + 0.05 * dk, 18 + 12 * dk, ind, cap=True); BRUN.default_value = 1.0 + 0.35 * dk
    XRN.default_value = 0.78 * ease((t - 28.25) / 0.35); VX.hide_render = False; VXDN.default_value = ease((t - 28.25) / 0.5) * (1 + 0.6 * dk)
    bpy.context.view_layer.update(); bw = band_world()
    u = ease((t - 27.6) / 1.9)
    look((bw + V((-8, -30, 30))).lerp(bw + V((-5, -19, 22)), u), bw + V((0, 0, -1.5 * u)), 34 + 4 * u)
def scene10(t):
    BAND.hide_render = True; VX.hide_render = True; XRN.default_value = 0.0; show_snakes(False)
    for kn in KNOT: kn.hide_render = True
    leg_swell(0.0, 0.0, holes=False); BRUN.default_value = 0.0
    ANK.rotation_euler = (0, math.radians(-8), 0)
    tt = t - 33.25 + 0.15
    rest = V((10.0, -4.0, 4.0)); hp = rest + V((0, 0, 0.3 * math.sin(tt * 4))); hd = V((1, 0.1, 0.05))
    snake(tt, hp, hd, 0.0, 0.0); TONGUE.scale = (1.0 if (tt % 1.3) < 0.35 else 0.01, 1, 1)
    HEAD.location = HEAD.location; BODY.location = (0, 0, 0)
    # o pé passa por cima da cobra num arco e pisa do outro lado (desvia)
    u = ease((t - 33.2) / 1.05)
    x = -24 + 70 * u; z = 26 * math.sin(math.pi * u) ** 1.2
    HEEL.location = V((x, 0, z)); HEEL.rotation_euler = (0, math.radians(-14) * math.sin(math.pi * u), 0)
    SUN.rotation_euler = (V((0, 0, 0)) - V((80, -60, 120))).to_track_quat('-Z', 'Y').to_euler(); CAN.location = (0, 0, 0)
    w = ease(tt / 3.48)
    look(V((14, -110, 16.0)).lerp(CEND, w * 0.25), V((16, 0, 11)).lerp(TEND, w * 0.25), 22 + 6 * w * 0.25)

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

# ---------- cena 7: dez cobras no chão da mata; nove jararacas ganham contorno de luz forte, a décima (cinza, com chocalho) fica apagada ----------
sm = bpy.data.materials['snake']
def _bsdf(m): return [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
s9 = sm.copy(); s9.name = 'snake9'; nt9 = s9.node_tree; b9 = _bsdf(s9)
lw = nt9.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.3
RIMV = nt9.nodes.new('ShaderNodeValue'); RIMV.name = 'RIMV'; RIMV.outputs[0].default_value = 0.0
fp = math_(nt9, 'POWER', lw.outputs['Facing'], 2.6)
nt9.links.new(math_(nt9, 'MULTIPLY', fp, math_(nt9, 'MULTIPLY', RIMV.outputs[0], 18.0)), b9.inputs['Emission Strength'])
b9.inputs['Emission Color'].default_value = (*L3((1.0, 0.86, 0.6)), 1)
sc_ = sm.copy(); sc_.name = 'snakegray'; ntc = sc_.node_tree; bc = _bsdf(sc_)
lk = bc.inputs['Base Color'].links[0]; src = lk.from_socket; ntc.links.remove(lk)
hs = ntc.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.18; hs.inputs['Value'].default_value = 0.62
ntc.links.new(src, hs.inputs['Color']); ntc.links.new(hs.outputs['Color'], bc.inputs['Base Color'])
simple('rattle', (0.62, 0.58, 0.5), 0.45, 0.3, (1, 0.9, 0.8), 0.3, 0.02)
def _dup_tree(ob, parent, mat):
    c = ob.copy()
    if c.data is not None and hasattr(c.data, 'materials'):
        c.data = c.data.copy()
        for i, mm in enumerate(c.data.materials):
            if mm is not None and mm.name == 'snake': c.data.materials[i] = mat
    COL.objects.link(c); c.parent = parent
    for ch in ob.children: _dup_tree(ch, c, mat)
    return c
SNAKES = []
SPOTS = [(72, -118, 0.3, 110), (104, -122, 2.1, 95), (138, -114, 4.0, 105), (66, -84, 1.2, 90), (98, -80, 5.2, 100),
         (132, -78, 3.1, 115), (70, -46, 0.7, 98), (104, -40, 2.6, 92), (138, -44, 4.6, 108), (120, -14, 1.9, 100)]
def tight_coil(Lc, ph):
    pts = []; s = 0.0; psi = 0.0; prev = None
    while s < Lc:
        r = 2.6 + 3.7 * psi / (2 * math.pi)
        p = V((r * math.cos(psi), r * math.sin(psi), 1.2 + 0.5 * math.exp(-psi / 6)))
        if prev is not None: s += (p - prev).length
        pts.append(p); prev = p; psi += 0.05
    return pts
GRAY = 4
for k, (cx, cy, rot, Lc) in enumerate(SPOTS):
    mat = sc_ if k == GRAY else s9
    pts = tight_coil(Lc - 20, k * 1.3)
    cr, sr = math.cos(rot), math.sin(rot)
    pts = [V((cx + p.x * cr - p.y * sr, cy + p.x * sr + p.y * cr, gz(cx + p.x * cr - p.y * sr, cy + p.x * sr + p.y * cr) + p.z + 0.2)) for p in pts]
    tdir = (pts[-1] - pts[-2]).normalized(); hp0 = pts[-1] + tdir * 2.0
    # pescoço curto saindo da espiral com a cabeça apoiada
    nk = [pts[-1] + tdir * (i * 0.9) + V((0, 0, 0.9 * math.sin(math.pi * i / 22) * 0.5)) for i in range(1, 22)]
    path = list(reversed(nk)) + list(reversed(pts))
    Vb, Fb, SA, Lt = body_geo(path)
    me = bpy.data.meshes.new('sk%d' % k); me.from_pydata([tuple(v) for v in Vb], [], Fb); me.shade_smooth()
    at = me.attributes.new('sa', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', [c for v in SA for c in v]); me.materials.append(mat)
    ob = bpy.data.objects.new('sk%d' % k, me); COL.objects.link(ob); ob.modifiers.new('sub', 'SUBSURF').levels = 1
    hroot = bpy.data.objects.new('skh%d' % k, None); COL.objects.link(hroot)
    for ch in HEAD.children:
        if ch.name.startswith('tongue'): continue
        _dup_tree(ch, hroot, mat)
    hd = (nk[-1] - nk[-5]).normalized(); hd = V((hd.x, hd.y, 0)).normalized()
    hroot.scale = (1.35, 1.35, 1.35); hroot.location = nk[-1] + hd * 3.4 * 1.35 + V((0, 0, 0.6))
    hroot.rotation_euler = hd.to_track_quat('X', 'Z').to_euler()
    for ch in hroot.children_recursive:
        if ch.name.startswith('fangpivot'): ch.rotation_euler = (0, math.radians(95), 0)
    if k == GRAY:      # cascavel: ponta do rabo com chocalho (anéis de queratina), erguido
        tail = pts[0]; td = (pts[1] - pts[0]).normalized()
        for j in range(6):
            r = _rat = bmesh.new(); bmesh.ops.create_uvsphere(r, u_segments=16, v_segments=10, radius=1.0)
            Vr = [v.co.copy() for v in r.verts]; Fr = [[v.index for v in f.verts] for f in r.faces]; r.free()
            ro = mesh_obj('rat%d' % j, Vr, Fr, 'rattle'); ro.scale = (0.55 - 0.05 * j, 0.75 - 0.06 * j, 0.6 - 0.05 * j)
            ro.location = tail - td * (0.5 + 0.85 * j) + V((0, 0, 0.6 + 0.7 * j)); ro.rotation_euler = (0.3, 0.9, 0)
    SNAKES.append((ob, hroot))
def show_snakes(on):
    for ob, h in SNAKES:
        ob.hide_render = not on
        for ch in [h] + list(h.children_recursive): ch.hide_render = not on
    for o in bpy.data.objects:
        if o.name.startswith('rat'): o.hide_render = not on
show_snakes(False)

# ---------- cena 8: torniquete (faixa de pano cinza-azulado) acima da picada ----------
m, ntb, outb = node_mat('band'); cob = texco(ntb)
wvb = ntb.nodes.new('ShaderNodeTexWave'); wvb.inputs['Scale'].default_value = 4.0; wvb.bands_direction = 'Z'; ntb.links.new(cob, wvb.inputs['Vector'])
wvc = ntb.nodes.new('ShaderNodeTexWave'); wvc.inputs['Scale'].default_value = 4.0; wvc.bands_direction = 'X'; ntb.links.new(cob, wvc.inputs['Vector'])
weave = math_(ntb, 'MULTIPLY', wvb.outputs['Fac'], wvc.outputs['Fac'])
colb = ramp(ntb, noise(ntb, 3, 5, 0.6, cob).outputs['Fac'], [(0.3, (0.36, 0.42, 0.5)), (0.7, (0.46, 0.52, 0.6))]).outputs['Color']
colb = mixc(ntb, 0.3, colb, ramp(ntb, weave, [(0.0, (0.7, 0.7, 0.72)), (0.6, (1, 1, 1))]).outputs['Color'], 'MULTIPLY')
bb = P(ntb, **{'Roughness': 0.9, 'Sheen Weight': 0.6, 'Sheen Roughness': 0.4}); ntb.links.new(colb, bb.inputs['Base Color'])
ntb.links.new(bump(ntb, weave, 0.4, 0.05).outputs['Normal'], bb.inputs['Normal']); ntb.links.new(bb.outputs[0], outb.inputs[0])
Z_T = 17.0; THK = (-0.7)                         # altura da faixa na canela; lado de cima da perna deitada
NBT, NBZ = 72, 12
BAND = mesh_obj('band', [(0, 0, 0)] * (NBT * NBZ), [], 'band')
def set_band(slack):
    Vb = []; Fb = []
    for j in range(NBZ):
        zz = Z_T - 1.6 + 3.2 * j / (NBZ - 1); edge = abs(j / (NBZ - 1) - 0.5) * 2
        for i in range(NBT):
            th = 2 * math.pi * i / NBT; r = leg_radius(th, zz) * (1 + 0.06 + slack) + 0.3 + 0.06 * math.sin(th * 7 + zz) * (1 - edge) + 0.05 * edge
            Vb.append((r * math.cos(th), r * math.sin(th), zz + 0.15 * math.sin(th * 3) * slack * 5))
    for j in range(NBZ - 1):
        for i in range(NBT): a = j * NBT + i; b_ = j * NBT + (i + 1) % NBT; Fb.append((a, b_, b_ + NBT, a + NBT))
    # nó: duas pontas soltas em cima
    me = bpy.data.meshes.new('bandm'); me.from_pydata(Vb, [], Fb); me.shade_smooth(); me.materials.append(bpy.data.materials['band'])
    old = BAND.data; BAND.data = me; bpy.data.meshes.remove(old)
BAND.parent = LEG; BAND.hide_render = True
KNOT = []
for j in range(2):
    rt = leg_radius(THK, Z_T) * 1.04 + 0.5
    pts = [V((rt * math.cos(THK), rt * math.sin(THK), Z_T)) * 1.05 + V((math.cos(THK) * u * 0.9 - math.cos(THK) * u * u * 1.6, math.sin(THK) * u * 0.9 - math.sin(THK) * u * u * 1.6, (j - 0.5) * u * 3.2)) for u in np.linspace(0, 1, 10)]
    kn = tube('knot%d' % j, pts, [0.42 - 0.2 * u for u in np.linspace(0, 1, 10)], 'band', 10, ymin=None); kn.parent = LEG; kn.hide_render = True; kn.scale = (1, 1, 1); KNOT.append(kn)
# raio-X: a pele abaixo da faixa fica translúcida e mostra o veneno (âmbar) preso embaixo dela
ntl2 = bpy.data.materials['legskin'].node_tree; outl = [n for n in ntl2.nodes if n.type == 'OUTPUT_MATERIAL'][0]
srcsh = outl.inputs['Surface'].links[0].from_socket
XR = ntl2.nodes.new('ShaderNodeValue'); XR.name = 'XRAY'; XR.outputs[0].default_value = 0.0
szl = ntl2.nodes.new('ShaderNodeSeparateXYZ'); ntl2.links.new(texco(ntl2), szl.inputs[0])
mzl = ntl2.nodes.new('ShaderNodeMapRange'); mzl.inputs['From Min'].default_value = Z_T - 2.0; mzl.inputs['From Max'].default_value = Z_T - 3.5; ntl2.links.new(szl.outputs['Z'], mzl.inputs['Value'])
mzb = ntl2.nodes.new('ShaderNodeMapRange'); mzb.inputs['From Min'].default_value = -3.0; mzb.inputs['From Max'].default_value = -1.0; ntl2.links.new(szl.outputs['Z'], mzb.inputs['Value'])
fx = math_(ntl2, 'MULTIPLY', math_(ntl2, 'MULTIPLY', mzl.outputs['Result'], mzb.outputs['Result']), XR.outputs[0])
tpl = ntl2.nodes.new('ShaderNodeBsdfTransparent'); mxl = ntl2.nodes.new('ShaderNodeMixShader')
ntl2.links.new(fx, mxl.inputs[0]); ntl2.links.new(srcsh, mxl.inputs[1]); ntl2.links.new(tpl.outputs[0], mxl.inputs[2]); ntl2.links.new(mxl.outputs[0], outl.inputs['Surface'])
m, ntv, outv = node_mat('venomx'); vpx = ntv.nodes.new('ShaderNodeVolumePrincipled')
vpx.inputs['Color'].default_value = (*L3((1.0, 0.66, 0.14)), 1); vpx.inputs['Emission Color'].default_value = (*L3((1.0, 0.6, 0.1)), 1)
VXD = ntv.nodes.new('ShaderNodeValue'); VXD.name = 'VXD'; VXD.outputs[0].default_value = 0.0
nzx = noise(ntv, 0.4, 5, 0.6, texco(ntv))
ntv.links.new(math_(ntv, 'MULTIPLY', math_(ntv, 'MULTIPLY_ADD', nzx.outputs['Fac'], 1.2, -0.2), math_(ntv, 'MULTIPLY', VXD.outputs[0], 0.9)), vpx.inputs['Density'])
ntv.links.new(math_(ntv, 'MULTIPLY', VXD.outputs[0], 1.4), vpx.inputs['Emission Strength']); ntv.links.new(vpx.outputs[0], outv.inputs['Volume'])
VXV = []; VXF = []
for j in range(20):
    zz = -0.5 + (Z_T - 2.2) * j / 19
    for i in range(32):
        th = 2 * math.pi * i / 32; r = leg_radius(th, zz) * 0.78; VXV.append((r * math.cos(th), r * math.sin(th), zz))
for j in range(19):
    for i in range(32): a = j * 32 + i; b_ = j * 32 + (i + 1) % 32; VXF.append((a, b_, b_ + 32, a + 32))
nv = len(VXV); VXV += [(0, 0, -0.5), (0, 0, Z_T - 2.2)]
for i in range(32): VXF.append((nv, (i + 1) % 32, i)); VXF.append((nv + 1, 19 * 32 + i, 19 * 32 + (i + 1) % 32))
VX = mesh_obj('venomx', VXV, VXF, 'venomx'); VX.parent = LEG; VX.hide_render = True
XRN = XR.outputs[0]; VXDN = VXD.outputs[0]

CEND = V((16, -66, 12.0)); TEND = V((20, 0, 10.0)); TBITE = V((29, 0, 12.5))
LBL = []
def state(t):
    global LBL; LBL = []
    if 2.86 < t < 3.7: return scene2(t)
    if t >= 33.0: return scene10(t)
    if t >= 27.5: return scene8(t)
    if t >= 23.46: return scene7(t)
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
