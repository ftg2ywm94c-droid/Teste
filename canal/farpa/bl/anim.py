# Animação da farpa: state(t, mundo) posiciona tudo no tempo t (s) e grava os rótulos projetados.
# Um mundo só com dois lugares: A = o dedo na mesa do jardim, B = o corte da pele (em BX). A câmera viaja entre eles
# mergulhando na pele (as passagens são mergulhos com fusão de 0,3 a 0,7 s, nunca corte duro).
import bpy, os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'cena.py')).read())
from mathutils import Vector, Quaternion, Matrix
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FPS = 30; DUR = 47.1
LABELS = []
def proj(p):
    from bpy_extras.object_utils import world_to_camera_view
    c = world_to_camera_view(sc, CAM, Vector(p)); return c.x, 1 - c.y
def look(cam_loc, tgt, lens, focus=None, fstop=4.0):
    CAM.location = cam_loc; CAM.rotation_euler = (Vector(tgt) - Vector(cam_loc)).to_track_quat('-Z', 'Y').to_euler()
    CAM.data.lens = lens; CAM.data.dof.focus_distance = ((Vector(focus) if focus else Vector(tgt)) - Vector(cam_loc)).length; CAM.data.dof.aperture_fstop = fstop
def aim(l, loc, tgt):
    l.location = Vector(loc); l.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def label(txt, p, a):
    if a <= 0.01: return
    bpy.context.view_layer.update(); u, v = proj(p); LABELS.append([txt, u, v, a])
def herm(keys, t):
    """Curva de câmera: Hermite cúbica pelos pontos-chave (t, valor); tangente zero no primeiro e no último (sai e chega devagar)."""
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
def V(*a): return Vector(a)
def hide(o, h):
    o.hide_render = h
    for ch in o.children: hide(ch, h)
# ---------------- materiais e nós controlados ----------------
SKN = bpy.data.materials['skin'].node_tree.nodes
DRM = bpy.data.materials['derm'].node_tree.nodes
MAPZS = [bpy.data.materials[n].node_tree.nodes['MAPZ'] for n in ('corneum', 'epid')]
MAPZ0 = [tuple(m.inputs['Location'].default_value) for m in MAPZS]
for o in (MINICAP, MINISPL):              # a cápsula pequena acompanha o dedo
    o.parent = FINGER                     # o dedo está na origem sem rotação: a posição local é a mesma
L0 = {l.name: (l.location.copy(), tuple(l.data.color)) for l in (BKEY, BFILL, BRIM, KEY)}
KEY_R0 = KEY.rotation_euler.copy()
DIR_IN = Vector((0.85, 0.0, 0.5)).normalized()   # direção em que a farpa entra na polpa (para frente e para cima)
BOARD_TOP = BOARD.location.z
# ---------------- tempos das passagens entre os mundos ----------------
SEGS = [('A', 0.0, 5.4), ('B', 4.9, 29.6), ('A', 29.0, 34.5), ('B', 34.2, 43.8), ('A', 43.1, 99.0)]
def worlds_at(t):
    """Lista [(mundo, peso)]: 1 mundo fora das passagens, 2 durante a fusão (o 2º com o peso da mistura)."""
    on = [s for s in SEGS if s[1] <= t < s[2]]
    if len(on) == 1: return [(on[0][0], 1.0)]
    out_, in_ = on[0], on[1]
    return [(out_[0], 1.0), (in_[0], sstep(in_[1], out_[2], t))]

# ================= MUNDO A: o dedo =================
def finger_pose(t):
    """Tranco para trás no 'dedo' (3,65 s) com follow-through; no fim (43-46 s) volta devagar para a pose do quadro 1."""
    jerk = sstep(3.65, 3.95, t) - 0.25 * sstep(3.95, 4.4, t)
    jerk *= 1 - sstep(43.6, 46.2, t)
    FINGER.location = Vector((-0.12 * jerk, 0, 0.05 * jerk)); FINGER.rotation_euler = (0, math.radians(-4 * jerk), 0)
    bpy.context.view_layer.update(); return FINGER.matrix_world.copy()
def splinter_in_finger(M, depth, scale=1.0):
    SPL.scale = (scale,) * 3
    tip_w = M @ (ENTRY + DIR_IN * (SL * scale * depth)); dir_w = (M.to_3x3() @ DIR_IN).normalized()
    SPL.rotation_quaternion = Vector((1, 0, 0)).rotation_difference(-dir_w); SPL.location = tip_w
    return tip_w, dir_w
CAM1 = (V(-0.55, -4.4, -0.85), V(-0.75, 0.0, -0.5))       # enquadramento do quadro 1 (e do último, para o loop)
def state_A(t):
    world_lights(1.0)
    for o in (SPL, TWZ): hide(o, False)
    hide_cells(True); PUS.hide_render = True; hide(SPL_OUT, True)
    for o in FLAKES: o.hide_render = True
    TWZ.location = (-0.8, -0.85, BOARD_TOP + 0.002); TWZ.rotation_euler = (0, 0, math.radians(205))
    sk = FINGER.data.shape_keys.key_blocks
    M = finger_pose(t)
    E_w = M @ ENTRY
    SKN['XR'].outputs[0].default_value = 0.0; hide(MINICAP, True); hide(MINISPL, True)
    KEY.rotation_euler = KEY_R0
    if t < 10:
        # ---------- cena 1: a farpa entra (antecipação: a pele afunda antes de ceder) ----------
        press = sstep(1.85, 2.15, t) * (1 - sstep(2.15, 2.45, t))
        depth = 0.5 * sstep(2.1, 2.7, t)
        sk['dimple'].value = 0.6 * press + 0.25 * sstep(2.2, 2.8, t)
        tip_w, dir_w = splinter_in_finger(M, depth)
        if depth < 0.02:   # antes de entrar: a lasca vem da tábua até encostar na pele
            k = sstep(0.0, 2.1, t); SPL.location = tip_w - dir_w * 0.4 * (1 - k)
        SKN['RED'].outputs[0].default_value = 0.5 * sstep(2.3, 4.0, t)
        # câmera: push-in lento; de 4,3 s mergulha na polpa, bem ao lado da farpa
        dive = sstep(4.3, 5.4, t)
        c0 = V(-0.55, -4.4 + 0.4 * sstep(0, 4.3, t), -0.85); g0 = V(-0.75 - 0.05 * sstep(0, 4.3, t), 0.0, -0.5)
        c1 = E_w + V(0.05, -0.75, -0.18); g1 = E_w
        look(c0.lerp(c1, dive), g0.lerp(g1, dive), 34 + 16 * dive, (M @ ENTRY + V(0, -0.3, 0.05)).lerp(E_w, dive), 0.32 + 0.3 * dive)
    elif t < 40:
        # ---------- cena 7: a farpa sai sozinha e cai na mesa; a pinça fica parada ----------
        sk['dimple'].value = 0.25 * (1 - sstep(29.0, 31.0, t))
        SKN['RED'].outputs[0].default_value = 0.35 * (1 - sstep(29.5, 33.0, t))
        tr = 30.71; sc_ = 0.7
        if t < tr:
            depth = 0.18 - 0.1 * sstep(29.0, 30.3, t) - 0.08 * sstep(30.3, tr, t)
            splinter_in_finger(M, depth, sc_)
        else:
            tip_w, dir_w = splinter_in_finger(M, 0.0, sc_)
            q0 = SPL.rotation_quaternion.copy(); p0 = tip_w + dir_w * 0.02
            zb = BOARD_TOP + 0.035; h = max(0.01, p0.z - zb); g = 40.0
            t1 = math.sqrt(2 * h / g); v2 = 0.3 * g * t1; t2 = 2 * v2 / g; dt = t - tr
            if dt < t1: z = p0.z - 0.5 * g * dt * dt
            elif dt < t1 + t2: z = zb + v2 * (dt - t1) - 0.5 * g * (dt - t1) ** 2
            else: z = zb
            qf = Quaternion((0, 0, 1), math.radians(160))          # deitada na tábua
            k = sstep(0.0, t1 + t2 * 0.8, dt); SPL.rotation_quaternion = q0.slerp(qf, k)
            slide = 0.18 * sstep(0.0, t1 + t2 + 0.3, dt)
            SPL.location = V(p0.x - slide, p0.y - 0.05 * k, z)
        # câmera: sai da polpa (fusão) e recua até ver dedo, mesa e pinça; push-in leve na farpa caída
        keys_c = [(29.0, E_w + V(0.05, -0.75, -0.18)), (30.3, V(-0.3, -3.6, -0.75)), (32.2, V(-0.4, -3.6, -0.6)), (34.5, V(-0.6, -2.9, -0.7))]
        keys_g = [(29.0, E_w), (30.3, V(-0.8, 0.0, -0.75)), (32.2, V(-1.1, 0.0, -0.95)), (34.5, V(-1.3, 0.0, -1.0))]
        lens = 50 - 16 * sstep(29.0, 30.3, t) - 4 * sstep(31.0, 33.0, t)
        look(herm(keys_c, t), herm(keys_g, t), lens, herm(keys_g, t), 0.62 - 0.22 * sstep(29.0, 30.3, t))
    else:
        # ---------- cena 10: a pele fica translúcida e mostra a cápsula; a luz varre cada vez mais rápido ----------
        hide(SPL, True); sk['dimple'].value = 0.0; SKN['RED'].outputs[0].default_value = 0.0
        xr = 0.55 * sstep(43.4, 44.4, t) * (1 - sstep(46.3, 47.0, t))
        SKN['XR'].outputs[0].default_value = xr; hide(MINICAP, xr < 0.02); hide(MINISPL, xr < 0.02)
        ph = 0.0 if t < 45.2 else 2 * math.pi * (0.35 * (t - 45.2) + 0.55 * (t - 45.2) ** 2)
        KEY.rotation_euler = (KEY_R0.x, KEY_R0.y, KEY_R0.z + 0.6 * math.sin(ph))
        cap_w = M @ (ENTRY + V(-0.45, 0, 0.32))
        keys_c = [(43.1, E_w + V(0.05, -0.75, -0.18)), (44.4, cap_w + V(0.4, -3.4, -0.35)), (46.4, CAM1[0]), (47.2, CAM1[0])]
        keys_g = [(43.1, E_w), (44.4, cap_w), (46.4, CAM1[1]), (47.2, CAM1[1])]
        u = sstep(43.1, 44.4, t)
        foc = E_w.lerp(cap_w, u).lerp(M @ ENTRY + V(0, -0.3, 0.05), sstep(44.6, 46.4, t))
        look(herm(keys_c, t), herm(keys_g, t), 50 - 16 * u, foc, 0.62 + 0.3 * u * (1 - sstep(44.6, 46.4, t)) - 0.3 * sstep(44.6, 46.4, t))

# ================= MUNDO B: o corte =================
def world_lights(a_on):
    for l, e in ((KEY, 5.5), (RIM, 1400), (FILL, 140), (FRONT, 110), (BOUNCE, 70)): l.data.energy = e * a_on
    for l, e in ((BKEY, 900), (BFILL, 450), (BRIM, 300)): l.data.energy = e * (1 - a_on)
    for l in (BKEY, BFILL, BRIM):
        l.data.color = L0[l.name][1]
def upper_s(t):
    """Posição da ponta quebrada da farpa ao longo de D_B (0 = na superfície; positivo = mais fundo)."""
    s = -0.2 + 0.2 * sstep(4.4, 6.0, t) + 0.17 * sstep(6.4, 7.5, t)
    for ts in (18.4, 19.6, 20.8): s -= 0.03 * sstep(ts - 0.15, ts + 0.35, t)          # 3 passos: um por "dia"
    s -= 0.14 * sstep(25.6, 28.08, t)                                                    # a pele carrega a farpa até a superfície
    return s
def spl_center(s): return E_B + D_B * (s + LB / 2)
def b(x, y, z): return BX + Vector((x, y, z))
def hide_cells(h=True):
    for c in CELLS:
        c.hide_render = h
        for ch in c.children: ch.hide_render = h
def state_B(t):
    world_lights(0.0)
    hide_cells(True)
    for o in FLAKES: o.hide_render = True
    for k in range(len(CAPS)): bpy.data.materials['capsule%d' % k].node_tree.nodes['CAPR'].outputs[0].default_value = -4.0
    hide(SPL_OUT, True); hide(SPL, True); hide(TWZ, True); SPL_B.scale = (1, 1, 1)
    for m, l0 in zip(MAPZS, MAPZ0): m.inputs['Location'].default_value = l0
    if t < 31:
        s = upper_s(t); U = E_B + D_B * s
        place_spl_b(U, D_B)
        cen = spl_center(s)
        # ---------- cena 2: a ponta de fora quebra e cai ----------
        if t < 10.5:
            hide(SPL_OUT, False)
            q = Vector((1, 0, 0)).rotation_difference(-D_B)
            if t < 6.35:
                SPL_OUT.rotation_quaternion = q; SPL_OUT.location = BX + Vector((U.x, YSPL, U.z))
            else:
                U0 = E_B + D_B * upper_s(6.35); dt = t - 6.35
                SPL_OUT.rotation_quaternion = Quaternion((0, 1, 0), -2.6 * dt) @ q
                SPL_OUT.location = BX + Vector((U0.x - 0.05 * dt, YSPL - 0.25 * dt, U0.z + 0.12 * dt - 0.5 * 18.0 * dt * dt))
                hide(SPL_OUT, SPL_OUT.location.z < BX.z - 3.0)
        DRM['INF'].outputs[0].default_value = 0.4 * sstep(8.0, 9.2, t) + 0.4 * sstep(11.3, 16.0, t) - 0.3 * sstep(26.0, 29.0, t)
        # ---------- bolsinha de pus (cena 4): incha como líquido viscoso; murcha quando a farpa sai ----------
        g = sstep(14.4, 15.6, t); osc = 1 + 0.05 * math.sin(max(0.0, t - 14.6) * 6) * math.exp(-max(0.0, t - 15.4) * 2)
        g *= 1 + 0.12 * sstep(17.4, 21.0, t)                    # incha por baixo e empurra
        g *= 1 - 0.55 * sstep(25.0, 28.5, t)
        PUS.scale = (max(0.001, g * osc),) * 3; PUS.hide_render = g < 0.01
        PUS.location = BX + Vector((cen.x, 0.0, cen.z)) - D_B.cross(V(0, 1, 0)) * (0.02 * sstep(17.4, 21.0, t)); PUS.rotation_euler = (0, A_B, 0)
        # ---------- células: estão no vaso (cena 3), saem espremidas pela parede e cercam a farpa (cena 4) ----------
        if t > 9.8:
            for k, c in enumerate(CELLS):
                rs = random.Random(k)
                a = rs.uniform(0, 2 * math.pi); r = rs.uniform(0.0, 0.07)
                lum = b(VES[0] + r * math.cos(a), -0.035, VES[1] + r * math.sin(a))
                back = lum + V(0, 0.35, 0)
                t0 = 11.4 + 0.035 * k
                ring = cell_ring(k, len(CELLS), (1.0 + 0.12 * g) * (1 - 0.15 * sstep(25.0, 28.5, t)), cen)
                if k >= 6: pre = back.lerp(lum, sstep(t0 - 0.5, t0, t))       # as de trás chegam pelo vaso
                else: pre = lum + V(0, 0, 0.012 * math.sin(t * 3 + k))          # as primeiras já esperam no vaso
                kk = sstep(t0, t0 + 1.0, t)
                p = pre.lerp(ring, kk) + V(0, -0.04 * math.sin(kk * math.pi), 0.06 * math.sin(kk * math.pi))
                if t > 14.0: p += V(0.006 * math.sin(t * 2.3 + k), 0, 0.006 * math.cos(t * 1.9 + k))
                c.location = p
                sq = math.exp(-((t - t0 - 0.12) / 0.12) ** 2)                 # espremida ao passar pela parede do vaso
                c.scale = (1 + 0.35 * sq, 1, 1 - 0.3 * sq)
                hid = (k >= 6 and t < t0 - 0.5) or (t > 26.8 + 0.04 * k)
                c.hide_render = hid
                for ch in c.children: ch.hide_render = hid
        # ---------- cena 6: as camadas sobem como escada rolante; flocos se soltam no alto ----------
        up = 0.12 * sstep(23.7, 24.3, t) + 0.12 * sstep(24.3, 24.9, t) + 0.12 * sstep(24.9, 25.6, t) + 0.25 * sstep(25.6, 28.5, t)
        for m, l0 in zip(MAPZS, MAPZ0): m.inputs['Location'].default_value = (l0[0], l0[1], l0[2] - up)
        for j, o in enumerate(FLAKES):
            tj = 24.14 + 0.13 * j
            if t < tj or t > 28.4: continue
            rs = random.Random(90 + j); dt = t - tj
            o.hide_render = False
            x0 = -0.95 + 0.17 * (j % 6) + rs.uniform(-0.04, 0.04); y0 = -0.12 - 0.12 * (j // 6) + rs.uniform(-0.03, 0.03)
            y0 = -y0                                                     # em cima do bloco (atrás do plano do corte)
            o.location = b(x0 + 0.02 * dt, y0 - 0.03 * dt, zsurf(x0, y0) + 0.004 + 0.035 * dt + 0.01 * math.sin(dt * 2 + j))
            o.rotation_euler = (0.5 * math.sin(dt * 1.3 + j) * min(1, dt), 0.4 * math.sin(dt * 1.1 + j * 2) * min(1, dt), j)
        # ---------- câmera ----------
        keys = [
            (4.9, b(-0.5, -0.55, 0.85), b(-0.45, 0.0, 0.0), 50),
            (6.2, b(-0.25, -2.5, 0.75), b(-0.2, 0.0, -0.12), 34),
            (9.6, b(0.1, -2.35, 0.55), b(-0.05, 0.0, -0.2), 34),
            (11.2, b(0.85, -1.0, -0.38), b(0.98, 0.0, -0.52), 34),            # cena 3: arco até o vaso
            (13.0, b(0.55, -2.0, 0.15), b(0.45, 0.0, -0.32), 34),
            (16.6, b(-0.9, -3.0, 1.35), b(0.13, 0.0, -0.46), 34),             # bolsa inteira
            (21.6, b(-0.55, -2.45, 0.95), b(0.1, 0.0, -0.33), 34),            # push-in na subida
            (25.2, b(-0.7, -2.85, 1.05), b(-0.15, 0.0, -0.12), 34),           # recua para ver as camadas
            (28.3, b(-0.5, -1.25, 0.75), b(-0.45, 0.0, 0.0), 38),
            (29.6, b(-0.47, -0.55, 0.85), b(-0.45, 0.0, 0.0), 50)]
        loc = herm([(k[0], k[1]) for k in keys], t); tgt = herm([(k[0], k[2]) for k in keys], t)
        lens = herm([(k[0], Vector((k[3], 0, 0))) for k in keys], t).x
        foc = tgt if t > 6.0 else b(-0.45, 0.0, 0.0).lerp(tgt, sstep(4.9, 6.0, t))
        if 13.0 < t < 28.0: foc = BX + Vector((cen.x, -0.05, cen.z))
        look(loc, tgt, lens, foc, 0.6)
        # luz: mais fria no mergulho até o vaso (virada) e uma varredura de "dia" em cada passo da subida
        cool = sstep(10.0, 10.8, t) * (1 - sstep(11.6, 12.6, t))
        BFILL.data.color = Vector(L0['bfill'][1]).lerp(Vector((0.62, 0.78, 1.0)), cool); BFILL.data.energy = 450 * (1 + 0.6 * cool)
        BKEY.data.energy = 900 * (1 - 0.25 * cool)
        sw = 0.0
        for j, ts in enumerate((18.4, 19.6, 20.8)):
            sw += (1 if j % 2 == 0 else -1) * sstep(ts - 0.35, ts + 0.45, t)
        aim(BKEY, b(-2.5 + 5.0 * sw, -3.0, 3.0 + 0.8 * math.sin(math.pi * sw)), b(0, 0, -0.4))
        aim(BFILL, L0['bfill'][0], b(0, 0, -0.4)); aim(BRIM, L0['brim'][0], b(0, 0, -0.3))
        label('farpa', b(cen.x - 0.05, YSPL, cen.z + 0.2), sstep(6.35, 6.7, t) * (1 - sstep(9.3, 9.8, t)))
        label('pus', b(cen.x - 0.1, -0.1, cen.z + 0.42), sstep(15.2, 15.6, t) * (1 - sstep(16.9, 17.4, t)))
    else:
        # ---------- cena 8: farpa funda, na gordura; o corpo desiste de empurrar ----------
        Dd = Vector((math.cos(A_DEEP), 0.0, -math.sin(A_DEEP))); sd = 1.1
        Ud = DEEP - Dd * (LB * sd / 2); place_spl_b(Ud, Dd, sd)
        cen = DEEP
        DRM['INF'].outputs[0].default_value = 0.1
        g = 0.75 * (0.9 + 0.1 * sstep(34.5, 36.76, t)) * (1 - 0.6 * sstep(39.0, 42.5, t))
        PUS.hide_render = False; PUS.location = BX + Vector((DEEP.x, -0.01, DEEP.z)); PUS.rotation_euler = (0, A_DEEP, 0)
        PUS.scale = (g * 1.05, g, g * 0.62)
        calm = sstep(36.76, 38.6, t)
        for k, c in enumerate(CELLS):
            rs = random.Random(300 + k)
            ring = cell_ring(k, len(CELLS), 1.18, cen, A_DEEP)
            out_ = ring + (ring - (BX + Vector((cen.x, -0.02, cen.z)))).normalized() * rs.uniform(0.25, 0.6) + V(0, 0, rs.uniform(-0.15, 0.15))
            c.location = ring.lerp(out_, calm) + V(0.008 * math.sin(t * 2 + k), 0, 0.008 * math.cos(t * 1.7 + k)) * (1 - calm)
            c.scale = (1, 1, 1)
            hid = (calm > 0.6 and k % 2 == 1) or t > 39.5
            c.hide_render = hid
            for ch in c.children: ch.hide_render = hid
        # ---------- cena 9: a cápsula se fecha, um anel depois do outro ----------
        for k, (a0, a1) in enumerate(((38.45, 40.0), (38.9, 40.5), (39.4, 41.03))):
            bpy.data.materials['capsule%d' % k].node_tree.nodes['CAPR'].outputs[0].default_value = -3.2 + 6.5 * sstep(a0, a1, t)
        # câmera: mergulho longo até a gordura; órbita lenta em volta da cápsula; sobe para a pele no fim
        keys = [
            (34.2, b(0.3, -0.55, 0.85), b(0.3, 0.0, 0.0), 50),
            (35.6, b(0.35, -2.5, -0.55), b(0.3, 0.0, -1.2), 34),
            (38.3, b(0.05, -2.35, -0.8), b(0.3, 0.0, -1.3), 34),
            (40.6, b(-0.55, -2.1, -0.95), b(0.3, 0.0, -1.3), 34),
            (42.4, b(0.75, -2.2, -1.05), b(0.3, 0.0, -1.3), 34),
            (43.8, b(0.0, -0.55, 0.85), b(0.0, 0.0, 0.0), 50)]
        loc = herm([(k[0], k[1]) for k in keys], t); tgt = herm([(k[0], k[2]) for k in keys], t)
        lens = herm([(k[0], Vector((k[3], 0, 0))) for k in keys], t).x
        look(loc, tgt, lens, tgt, 0.6)
        # luz própria do fundo: key mirando a gordura, fill azul-claro constante, rim forte na cápsula
        deep = sstep(34.4, 35.6, t) * (1 - sstep(42.6, 43.6, t))
        aim(BKEY, b(-2.5, -3.0, 3.0 - 1.2 * deep), b(0.0, 0.0, -0.4 - 0.9 * deep))
        aim(BFILL, b(2.0, -4.0, -1.5 - 0.6 * deep), b(0.0, 0.0, -0.4 - 0.9 * deep))
        aim(BRIM, b(0.5, 1.5, 2.0 - 2.4 * deep), b(0.3, 0.0, -0.3 - 1.0 * deep))
        BFILL.data.color = Vector(L0['bfill'][1]).lerp(Vector((0.7, 0.84, 1.0)), deep)
        BKEY.data.energy = 900 * (1 - 0.15 * deep); BFILL.data.energy = 450 * (1 + 0.3 * deep); BRIM.data.energy = 300 * (1 + 0.8 * deep)

def state(t, w):
    LABELS.clear()
    (state_A if w == 'A' else state_B)(t)
def render_frames(times, outdir, names):
    os.makedirs(outdir, exist_ok=True)
    for t, nm in zip(times, names):
        for j, (w, wt) in enumerate(worlds_at(t)):
            fp = os.path.join(outdir, nm + ('_b' if j else '') + '.png')
            if os.path.exists(fp) and not os.environ.get('FORCE'): continue
            state(t, w); sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
            if j == 0: json.dump(LABELS, open(os.path.join(outdir, nm.replace('f_', 'l_') + '.json'), 'w'))
            else: json.dump({'w': wt}, open(os.path.join(outdir, nm.replace('f_', 'm_') + '.json'), 'w'))
OUTA = os.environ.get('OUTA', os.path.join(HERE, 'out'))
if os.environ.get('TT'):
    ts = [float(x) for x in os.environ['TT'].split(',')]
    render_frames(ts, OUTA, ['f_%04d' % round(x * FPS) for x in ts])
elif len(args) >= 2:
    f0, f1 = int(args[0]), int(args[1]); st = int(args[2]) if len(args) > 2 else 1
    fs = list(range(f0, min(f1, int(round(DUR * FPS))), st))
    render_frames([f / FPS for f in fs], OUTA, ['f_%04d' % f for f in fs])
