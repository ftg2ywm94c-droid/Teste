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
        def thick(x): u = clamp(1 - abs(x - XF) / L); return 0.04 + 0.2 * ac ** 0.7 * math.sin(u * math.pi / 2) ** 0.6 * (1 + 0.12 * vnoise(x * 3, 2))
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

# ---------------- células ----------------
def mat_cell(name, col, nuc):
    m, nt, out = node_mat(name); co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    n = noise(nt, 6.0, 5, 0.6, co)
    # núcleo: mais escuro no centro do objeto
    ln = N(nt, 'ShaderNodeVectorMath', operation='LENGTH'); nt.links.new(co, ln.inputs[0])
    mr = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); mr.inputs['From Min'].default_value = 0.45; mr.inputs['From Max'].default_value = 0.75; nt.links.new(ln.outputs['Value'], mr.inputs['Value'])
    cmix = N(nt, 'ShaderNodeMixRGB'); cmix.inputs['Color1'].default_value = (*L3(nuc), 1); cmix.inputs['Color2'].default_value = (*L3(col), 1); nt.links.new(mr.outputs['Result'], cmix.inputs['Fac'])
    b = P(nt, **{'Roughness': 0.15, 'Subsurface Weight': 0.8, 'Subsurface Radius': (1.0, 0.9, 0.8), 'Subsurface Scale': 0.05, 'Coat Weight': 0.8, 'Coat Roughness': 0.05})
    nt.links.new(cmix.outputs[0], b.inputs['Base Color']); bp = bump(nt, n.outputs['Fac'], 0.3, 0.01); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0]); return m
M['defcell'] = mat_cell('defcell', (0.97, 0.93, 0.8), (0.75, 0.6, 0.45))
M['repcell'] = mat_cell('repcell', (0.8, 0.7, 0.95), (0.5, 0.36, 0.7))
def make_cell(name, mat, k, stretch=1.0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0); o = bpy.context.object; o.name = name
    for v in o.data.vertices:
        d = v.co.normalized(); v.co = d * (1 + 0.18 * vnoise(d.x * 3 + k * 7, k) + 0.1 * vnoise(d.z * 4 + d.y * 2, k + 3)); v.co.x *= stretch
    bpy.ops.object.shade_smooth(); o.data.materials.append(mat); o.hide_render = True; return o
DEFC = [make_cell('def%d' % k, M['defcell'], k) for k in range(4)]
REPC = [make_cell('rep%d' % k, M['repcell'], k + 10, 1.9) for k in range(9)]
CHIP0 = [(c.location.copy(), c.scale.copy()) for c in CHIPS]
def arc(p0, p1, u, h):
    p = p0.lerp(p1, u); p.z += h * math.sin(math.pi * u); return p
def cells(t):
    # defesa: cada célula vem de fora, para na lasca, a lasca encolhe até sumir, a célula sai
    for k, c in enumerate(DEFC):
        ch = CHIPS[k]; L0, S0 = CHIP0[k]
        ta = T_DEF0 + 0.15 + 0.55 * k; tb = ta + 1.1; tc = tb + 0.9; td = tc + 1.0
        vis = ta - 0.05 < t < td + 0.6 and t < T_REP1
        c.hide_render = not vis
        start = Vector((XF + (1.6 if k % 2 else -1.6), -0.34, RCZ + (1.4 if k < 2 else -1.4)))
        tgt = Vector((L0.x, -0.34, L0.z)); away = Vector((XF + (-1.8 if k % 2 else 1.8), -0.34, RCZ + (-1.5 if k < 2 else 1.5)))
        if t < tb: p = arc(start, tgt, sstep(ta, tb, t), 0.25)
        elif t < tc: p = tgt.copy()
        else: p = arc(tgt, away, sstep(tc, td + 0.6, t), -0.2)
        wob = 1 + 0.06 * math.sin(t * 7 + k)
        grow = 1 + 0.25 * win(t, tb - 0.1, tb + 0.3, tc, tc + 0.3)                  # incha ao engolir
        s = 0.17 * wob * grow * sstep(ta - 0.05, ta + 0.25, t) * (1 - sstep(td + 0.2, td + 0.6, t))
        c.location = p; c.scale = (s * (1.15 + 0.1 * math.sin(t * 5 + k)), s * 0.55, s)
        e = 1 - sstep(tb, tc, t)                                                      # lasca some dentro da célula
        ch.scale = S0 * e; ch.hide_render = e < 0.02
        ch.location = L0.lerp(tgt, 0.0)
    # reparo: chegam pelas bordas do osso (periósteo e medula) e entram no vão; depois viram o calo
    for k, c in enumerate(REPC):
        ta = T_REP0 + 0.25 * k; tb = ta + 1.6
        fade = 1 - sstep(T_SOFT0 + 0.8 + 0.15 * k, T_SOFT0 + 2.2 + 0.15 * k, t)
        vis = t > ta and fade > 0.02
        c.hide_render = not vis
        if not vis: continue
        side = -1 if k % 2 == 0 else 1; lane = (k // 2) % 3
        zs = RCZ + [r_rad(XF) + 0.35, 0.1, -r_rad(XF) - 0.35][lane]
        start = Vector((XF + side * (2.4 + 0.3 * hsh(k, 1)), -0.36, zs + 0.2 * (hsh(k, 2) - 0.5)))
        tgt = Vector((XF + side * (0.15 + 0.35 * hsh(k, 3)), -0.36, RCZ + (lane - 1) * -0.55 + 0.2 * (hsh(k, 4) - 0.5)))
        p = arc(start, tgt, sstep(ta, tb, t), 0.12 * side)
        p.x += 0.03 * math.sin(t * 3 + k); p.z += 0.03 * math.cos(t * 2.5 + k)
        s = 0.14 * sstep(ta, ta + 0.3, t) * fade
        c.location = p; c.scale = (s, s * 0.5, s); c.rotation_euler = (0, 0.3 * (hsh(k, 5) - 0.5) + (0 if side < 0 else math.pi), 0)

# ---------------- calo: cartilagem (mole) que vira osso novo (duro) ----------------
def mat_callus():
    m, nt, out = node_mat('callus'); co = pos(nt)
    n = noise(nt, 5.0, 6, 0.6, co); fine = noise(nt, 25, 4, 0.5, co)
    ccol = ramp(nt, n.outputs['Fac'], [(0.3, (0.6, 0.75, 0.93)), (0.7, (0.76, 0.87, 0.98))])
    cart = P(nt, **{'Roughness': 0.12, 'Subsurface Weight': 0.85, 'Subsurface Radius': (0.6, 0.8, 1.0), 'Subsurface Scale': 0.12, 'Coat Weight': 0.8, 'Coat Roughness': 0.05})
    nt.links.new(ccol.outputs['Color'], cart.inputs['Base Color']); bp = bump(nt, math_(nt, 'ADD', n.outputs['Fac'], math_(nt, 'MULTIPLY', fine.outputs['Fac'], 0.3)), 0.2, 0.01); nt.links.new(bp.outputs['Normal'], cart.inputs['Normal'])
    # osso novo: poroso, marfim claro, com brilho mineral sutil
    dn = noise(nt, 2.5, 3, 0.5, co); dva = N(nt, 'ShaderNodeVectorMath', operation='MULTIPLY_ADD'); dva.inputs[1].default_value = (0.35, 0.35, 0.35); nt.links.new(dn.outputs['Color'], dva.inputs[0]); nt.links.new(co, dva.inputs[2])
    vo = N(nt, 'ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', Scale=22.0); nt.links.new(dva.outputs[0], vo.inputs['Vector'])
    tb = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); tb.inputs['From Max'].default_value = 0.22; nt.links.new(vo.outputs['Distance'], tb.inputs['Value'])
    bcol = N(nt, 'ShaderNodeMixRGB'); bcol.inputs['Color1'].default_value = (*L3((0.97, 0.94, 0.86)), 1); bcol.inputs['Color2'].default_value = (*L3((0.86, 0.7, 0.5)), 1); nt.links.new(tb.outputs['Result'], bcol.inputs['Fac'])
    wov = P(nt, **{'Roughness': 0.3, 'Subsurface Weight': 0.3, 'Subsurface Radius': (1.0, 0.8, 0.5), 'Subsurface Scale': 0.04, 'Coat Weight': 0.6, 'Coat Roughness': 0.1, 'Specular IOR Level': 0.6})
    nt.links.new(bcol.outputs[0], wov.inputs['Base Color']); bp2 = bump(nt, tb.outputs['Result'], 0.4, 0.012); nt.links.new(bp2.outputs['Normal'], wov.inputs['Normal'])
    # frente de mineralização: começa longe do vão (perto do osso antigo) e anda para o centro, com pontos espalhados
    sp = N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(co, sp.inputs[0])
    d = math_(nt, 'ABSOLUTE', math_(nt, 'SUBTRACT', sp.outputs['X'], XF))
    spots = noise(nt, 9.0, 3, 0.6, co)
    dd = math_(nt, 'ADD', d, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', spots.outputs['Fac'], 0.5), 0.9))
    hv = nt.nodes.new('ShaderNodeValue'); hv.name = 'HARD'; hv.outputs[0].default_value = 0.0
    thr = math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1.0, hv.outputs[0]), 2.2)
    fac = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); fac.inputs['To Min'].default_value = 0.0; fac.inputs['To Max'].default_value = 1.0
    nt.links.new(dd, fac.inputs['Value']); nt.links.new(math_(nt, 'SUBTRACT', thr, 0.12), fac.inputs['From Min']); nt.links.new(math_(nt, 'ADD', thr, 0.12), fac.inputs['From Max'])
    mx = N(nt, 'ShaderNodeMixShader'); nt.links.new(fac.outputs['Result'], mx.inputs[0]); nt.links.new(cart.outputs[0], mx.inputs[1]); nt.links.new(wov.outputs[0], mx.inputs[2])
    # regeneração: o osso novo se organiza e fica igual ao osso antigo (marfim liso por fora)
    rv = nt.nodes.new('ShaderNodeValue'); rv.name = 'REM'; rv.outputs[0].default_value = 0.0
    mat_ = P(nt, **{'Base Color': (*L3((0.92, 0.88, 0.76)), 1), 'Roughness': 0.35, 'Subsurface Weight': 0.3, 'Subsurface Radius': (1.0, 0.7, 0.4), 'Subsurface Scale': 0.05, 'Coat Weight': 0.45, 'Coat Roughness': 0.1})
    nb = noise(nt, 9.0, 8, 0.6, co); bpm = bump(nt, nb.outputs['Fac'], 0.25, 0.015); nt.links.new(bpm.outputs['Normal'], mat_.inputs['Normal'])
    mx2 = N(nt, 'ShaderNodeMixShader'); nt.links.new(rv.outputs[0], mx2.inputs[0]); nt.links.new(mx.outputs[0], mx2.inputs[1]); nt.links.new(mat_.outputs[0], mx2.inputs[2])
    finish(nt, out, mx2.outputs[0], False, 'bone'); return m
M['callus'] = mat_callus()
CAL = []
def cmid(x):
    k = sstep(XF - 0.6, XF + 0.6, x); a, b = c_rad(x), c_rad_p(x); return (lerp(a[0], b[0], k), lerp(a[1], b[1], k))
def callus_build(s, rem=0.0):
    for o in CAL: bpy.data.meshes.remove(o.data)
    CAL.clear()
    if s <= 0.001: return
    L = 0.5 + 1.5 * s
    shrink = 1 - 0.66 * rem                                   # sobra só um espessamento leve (adulto)
    def th(x): u = clamp(1 - abs(x - XF) / L); return 0.04 + 0.62 * s * shrink * math.sin(u * math.pi / 2) ** (0.9 + 0.8 * rem) * (1 + 0.06 * vnoise(x * 2.5, 21) * (1 - rem))
    CAL.append(tube('cal_cuff', lambda p: XF - L, lambda p: XF + L, 40, lambda x, p: r_rad(x) + th(x) * (1 + 0.06 * vnoise(p * 3 + x, 22)), M['callus'], M['callus'],
                    rin=lambda x, p: r_rad(x) - 0.03, half=True, capy=-0.2, center=cmid, rows=8, bulge=0.04))
    sg = sstep(0.15, 0.9, s); rr = r_rad(XF) - 0.01
    rin_g = (lambda x, p: rr * (1 - sg)) if sg < 0.97 else None
    CAL.append(tube('cal_gap', lambda p: XF - GAP / 2, lambda p: XF + GAP / 2, 6, lambda x, p: rr, M['callus'], M['callus'], rin=rin_g, half=True, capy=-0.2,
                    center=lambda x: (RCX, RCZ + SHIFT[1] * 0.5), rows=10, xz=(lambda z: XF - GAP / 2 + jz(z) - 0.05, lambda z: XF + GAP / 2 + jz(z + SHIFT[1]) + 0.1)))
def set_hard(h): bpy.data.materials['callus'].node_tree.nodes['HARD'].outputs[0].default_value = h
def set_rem(r): bpy.data.materials['callus'].node_tree.nodes['REM'].outputs[0].default_value = r

# ---------------- gesso abrindo: as duas metades rolam para fora e caem na mesa ----------------
CAST_C = Vector((0.0, sum(CEN[x][0] for x in XS) / len(XS), sum(CEN[x][1] for x in XS) / len(XS)))
def _sub(o): return [v.co.copy() for v in o.data.vertices][::7]
CAST_V = {CAST_F.name: _sub(CAST_F), CAST_B.name: _sub(CAST_B)}
def fall(t, t0, t1):
    """Ângulo da queda: arranca devagar (gravidade), chega a 90° e quica pouco."""
    if t < t0: return 0.0
    u = (t - t0) / (t1 - t0)
    if u < 1: return 0.5 * math.pi * u * u
    v = t - t1; return 0.5 * math.pi - 0.12 * math.exp(-v * 7) * abs(math.sin(v * 16))
def cast_state(t):
    for o, sgn in ((CAST_F, 1), (CAST_B, -1)):
        crack = 0.035 * win(t, T_SPLIT - 0.35, T_SPLIT - 0.1, T_SPLIT, T_SPLIT + 0.1)   # antecipação: abre uma fresta antes
        th = sgn * (fall(t, T_SPLIT, T_LAND) + crack) * (1.0 if sgn > 0 else 0.92)
        R = Matrix.Rotation(th, 4, 'X')
        M0 = Matrix.Translation(CAST_C) @ R @ Matrix.Translation(-CAST_C)
        if abs(th) > 1e-4:
            low = min((M0 @ v).z for v in CAST_V[o.name])
            dz = max(0.0, TABLE_Z + 0.02 - low) if True else 0
            dy = -sgn * abs(th) * (float(os.environ.get("DYF", "11.0")) if sgn > 0 else 2.6)
            o.matrix_world = Matrix.Translation((0, dy, dz)) @ M0
        else: o.matrix_world = Matrix.Identity(4)
# ---------------- mão: depois que o gesso sai, abre (com antecipação) e o punho dobra ----------------
T_HAND = 39.2
def hand_state(t):
    ks = []
    for i in range(5):
        d = 0.07 * i                                            # dedos fora de fase (sobreposição)
        a = 1.0 + 0.15 * win(t, T_HAND + d, T_HAND + 0.35 + d, T_HAND + 0.45 + d, T_HAND + 0.6 + d)   # fecha antes (antecipação)
        o = sstep(T_HAND + 0.5 + d, T_HAND + 1.3 + d, t)
        a = a * (1 - o) + o * (0.35 - 0.08 * math.exp(-(t - T_HAND - 1.3 - d) * 4) * math.sin(max(0, t - T_HAND - 1.3 - d) * 9))
        ks.append(a)
    hand_relax(ks=ks)
    w = float(os.environ.get("WAMP", "0.55")) * win(t, T_HAND + 0.9, T_HAND + 1.9, T_HAND + 3.0, T_HAND + 4.0) - 0.05 * win(t, T_HAND + 0.6, T_HAND + 0.85, T_HAND + 0.9, T_HAND + 1.1)
    pb = RIG.pose.bones['hand_r']; pb.rotation_quaternion = Quaternion(Vector((1, 0, 0)), w * WRIST_SIGN)
WRIST_SIGN = float(os.environ.get('WSIGN', '1'))

# ---------------- câmera (spline Catmull-Rom com easing nas pontas) ----------------
K_CAM = [  # t, posição, alvo, lente
    (0.0, (-26, -60, 34), (-1.0, 0, -1.5), 50),
    (3.6, (-14, -50, 21), (1.5, 0, -0.8), 50),
    (6.2, (2, -30, 14), (5.0, 0, 0.0), 50),
    (8.6, (4, -16, 3), (3.5, 0, 0.3), 50),
    (10.0, (XF + 0.6, -10, RCZ + 0.8), (XF, 0, RCZ - 0.1), 50),
    (13.6, (XF + 0.3, -7.2, RCZ + 0.4), (XF, 0, RCZ - 0.1), 50),
    (17.0, (XF - 0.6, -8.4, RCZ + 0.2), (XF, 0, RCZ - 0.1), 50),
    (20.8, (XF + 0.2, -10.0, RCZ + 0.6), (XF, 0, RCZ - 0.1), 50),
    (23.2, (XF - 2.2, -9.5, RCZ + 1.6), (XF, 0, RCZ), 50),
    (25.5, (XF + 1.0, -7.5, RCZ + 0.9), (XF + 0.4, 0, RCZ + 0.3), 50),
    (30.0, (XF + 0.3, -9.0, RCZ + 0.4), (XF, 0, RCZ), 50),
    (32.6, (XF - 0.5, -10.5, RCZ + 2.6), (XF, 0, RCZ + 1.6), 50),
    (35.6, (XF + 0.4, -9.5, RCZ + 0.4), (XF, 0, RCZ), 50),
    (37.6, (-6, -42, 18), (2.5, 0, -0.5), 50),
    (40.5, (-15, -50, 22), (0.5, 0, -1.2), 50),
    (42.5, (-12, -44, 19), (2.0, 0, -0.8), 50),
    (44.5, (-11.5, -43, 18.5), (2.0, 0, -0.8), 50),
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
    gone = sstep(T_SOFT0 + 0.3, T_SOFT1 - 0.8, t)                # o calo mole toma o lugar do coágulo
    clot_build(sstep(T_BLD0 + 0.6, T_BLD1, t) * (1 - gone) * (1 + 0.04 * math.sin(t * 6) * win(t, T_REP0, T_REP0 + 0.3, T_REP1, T_SOFT0)))
    marrow_red(0.5 + 0.9 * sstep(T_BLD0, T_BLD1, t), 0.85 * sstep(T_BLD0, T_BLD0 + 1.0, t) * (1 - 0.8 * gone))
    drops(t)
    # o coágulo pulsa um brilho suave chamando as células de reparo
    bpy.data.materials['clot'].node_tree.nodes['CLOTB'].inputs['Emission Strength'].default_value = 0.25 * win(t, T_REP0, T_REP0 + 0.5, T_REP1 - 0.5, T_REP1) * (0.5 + 0.5 * math.sin(t * 5))
    for ch in CHIPS: ch.hide_render = False
    cells(t)
    rem = sstep(T_REM0, T_REM1, t)
    callus_build(sstep(T_SOFT0, T_SOFT1, t), rem)
    set_rem(sstep(T_REM0 + 1.0, T_REM1 - 0.5, t))
    # depois que o corte fecha, só ficam os ossos (aparecem no raio-X final); o resto do interior sai
    closed = t > T_CLOSE + 1.0
    for o in TISS + CHIPS + DEFC + REPC + DROPS + CLOT: o.hide_render = o.hide_render or closed
    cast_state(t); hand_state(t)
    if t > T_CLOSE + 1.0:      # raio-X final do osso já curado
        w2 = sstep(41.4, 42.3, t)
        set_g(XRC=XF + 2.5, XRW=0.3 + 5.5 * w2, XRA=1.0 if w2 > 0.001 else 0.0, XRCAST=0.0)
    else: set_g(XRCAST=1.0)
    set_hard(sstep(T_HARD0, T_HARD1, t) ** 0.6)
    # a luz da janela gira devagar (dias passando)
    ang = 0.5 * sstep(T_SOFT0, T_REM1, t); KEY.location = (-40 * math.cos(ang) + 40 * math.sin(ang) * 0.6, -40, 60 - 15 * math.sin(ang))
    KEY.rotation_euler = (Vector((6, 0, 0)) - KEY.location).to_track_quat('-Z', 'Y').to_euler()
    # rótulos (no máximo 2 no vídeo): calo mole e calo duro
    top = Vector((XF + 0.2, -0.3, RCZ + r_rad(XF) + 1.05))
    a1 = win(t, T_SOFT0 + 1.2, T_SOFT0 + 1.6, T_SOFT1 - 0.2, T_SOFT1 + 0.2); a2 = win(t, T_HARD0 + 0.8, T_HARD0 + 1.2, T_HARD1 - 0.2, T_HARD1 + 0.2)
    if a1 > 0.01: u, v = proj(top); LABELS.append(['calo mole', u, v, a1])
    if a2 > 0.01: u, v = proj(top); LABELS.append(['calo duro', u, v, a2])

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
