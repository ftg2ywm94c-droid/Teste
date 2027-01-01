# Animação completa do tubarão (33,0 s = 990 quadros a 30 fps), dois mundos: EXT (fora) e CUT (corte transversal).
# Uso: blender -b -P tub_anim.py -- <saida_dir> <amostras> <largura> <f0> <f1> [CHECK=1 no ambiente: só mede contato]
# Um processo só, quadro a quadro (o sangue é simulado em sequência). Para retomar, f0 > 0 avança a simulação sem renderizar.
import sys, os, math, time
A = sys.argv[sys.argv.index("--") + 1:]
OUT, SPP, WID, FA, FB = A[0], int(A[1]), int(A[2]), int(A[3]), int(A[4])
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "tub_world.py")).read())
exec(open(os.path.join(HERE, "tub_pose.py")).read())
exec(open(os.path.join(HERE, "tub_blood.py")).read())
exec(open(os.path.join(HERE, "fast.py")).read())
CHECK = bool(os.environ.get("CHECK")); CHECK_EVERY = int(os.environ.get("CHECK_EVERY", "6"))
FPS = 30; NF = 990
ONLY = set(int(x) for x in os.environ.get("ONLY", "").split(",") if x)
sc.cycles.samples = SPP
sc.render.resolution_x = WID; sc.render.resolution_y = int(WID * 16 / 9) // 2 * 2
for w in ("EXT", "CUT"): os.makedirs(os.path.join(OUT, w), exist_ok=True)
os.makedirs(os.path.join(OUT, "vdb"), exist_ok=True)

zc, ANG = solve_bite_pose(); build_leg(zc)
ZB = LEG_ZC - R_BOT; ZT = LEG_ZC + R_TOP

# ---------------------------------------------------------------- curvas com easing (nunca linear)
def ease(u, kind="io"):
    u = min(max(u, 0.0), 1.0)
    if kind == "in": return u * u * u
    if kind == "out": return 1 - (1 - u) ** 3
    return u * u * u * (u * (6 * u - 15) + 10)
def kf(t, keys):
    """keys: [(t, valor[, easing do trecho que termina nesta chave])]; valores podem ser float ou Vector."""
    if t <= keys[0][0]: return keys[0][1]
    for i in range(1, len(keys)):
        if t <= keys[i][0]:
            t0, v0 = keys[i - 1][0], keys[i - 1][1]; t1, v1 = keys[i][0], keys[i][1]
            k = keys[i][2] if len(keys[i]) > 2 else "io"
            u = ease((t - t0) / max(t1 - t0, 1e-6), k)
            return v0 + (v1 - v0) * u
    return keys[-1][1]

# ---------------------------------------------------------------- dentes de referência e tabelas (penetração -> ângulo/protrusão)
FT = [d for d in TEETH if not d["reserve"] and any(abs(d["y"] - s) < 1e-3 for s in FACE_TEETH)]
REF_L = min([d for d in FT if d["lower"]], key=lambda d: abs(d["y"]))
REF_U = min([d for d in FT if not d["lower"]], key=lambda d: abs(d["y"]))
def pen_of(td):
    b, tip, d, M = tooth_world(td)
    return (tip.z - leg_surface_z(tip.x, tip.y, False)) if td["lower"] else (leg_surface_z(tip.x, tip.y, True) - tip.z)
angs = np.linspace(ANG - 4, ANG + 40, 120); penL = []
for a in angs:
    set_jaw(a, 1.0); bpy.context.view_layer.update(); penL.append(pen_of(REF_L))
penL = np.array(penL); o = np.argsort(penL); TAB_L = (penL[o], angs[o])
prs = np.linspace(-0.6, 1.2, 80); penU = []
for p in prs:
    set_jaw(ANG, p); bpy.context.view_layer.update(); penU.append(pen_of(REF_U))
penU = np.array(penU); o = np.argsort(penU); TAB_U = (penU[o], prs[o])
print("TAB L", TAB_L[0].min(), TAB_L[0].max(), "U", TAB_U[0].min(), TAB_U[0].max())
def ang_for(L): return float(np.interp(L, *TAB_L))
def prot_for(U): return float(np.interp(U, *TAB_U))

# dente que quebra e fica (lado +y) e dente que rasga a artéria (lado -y); dente-herói da cena 3 (de cima, lado -y)
LOWF = [d for d in FT if d["lower"]]
STUCK = min(LOWF, key=lambda d: abs(d["y"] - 2.4)); ARTT = min(LOWF, key=lambda d: abs(d["y"] + 2.4))
HERO = min([d for d in TEETH if not d["lower"] and not d["reserve"] and d["side"] < 0], key=lambda d: abs(d["y"] + 3.8))
RES_OF_STUCK = [d for d in TEETH if d["reserve"] and d["lower"] and d["k"] == STUCK["k"] and d["side"] == STUCK["side"]][0]
globals()["ART_Y"] = ARTT["y"]
# alvéolo do dente que ficou na perna: gengiva fechando o buraco (sem buraco preto)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0)
PLUG = bpy.context.active_object; PLUG.name = "alveolo"; PLUG.data.materials.append(bpy.data.materials["gum"])
for p_ in PLUG.data.polygons: p_.use_smooth = True
PLUG.parent = LJ; PLUG.matrix_basis = STUCK["M0"] @ Matrix.Diagonal((STUCK["Wb"] * 0.62, STUCK["Th"] * 0.9, 0.22, 1.0))
print("STUCK", STUCK["ob"].name, STUCK["y"], "ART", ARTT["ob"].name, ARTT["y"], "HERO", HERO["ob"].name)

# ---------------------------------------------------------------- linha do tempo (tempos da narração aprovada)
T_REL = 17.55            # mandíbula começa a soltar (fala "solta" em 17,97)
L_KEYS = [(0.0, -1.3), (0.35, -1.9), (1.25, 0.30, "in"), (1.5, 0.36, "out"), (10.95, 0.38),
          (11.79, 0.55), (12.48, 1.0), (13.97, 1.7), (14.6, 2.3), (15.25, 2.72, "in"), (17.55, 2.66)]
U_KEYS = [(0.0, -0.5), (0.35, -0.75), (1.2, 0.30, "in"), (1.6, 0.62, "out"), (10.95, 0.66),
          (12.48, 0.85), (13.6, 1.03), (17.55, 1.0)]
OPEN_KEYS = [(0.0, 0.0), (T_REL, 0.0), (18.25, 30.0), (25.0, 22.0), (27.5, 14.0), (33.0, 10.0)]        # abertura extra da mandíbula (graus)
PROT_REL = [(T_REL, 1.0), (18.2, 0.0)]
# o tubarão vai embora: levanta a cabeça (sai de cima da perna), recua girando e nada para longe
SH_KEYS = [(0.0, Vector((0, 0, 0))), (T_REL, Vector((0, 0, 0))), (18.2, Vector((0.0, 0.0, 2.2))),
           (19.0, Vector((22.0, 0.0, 2.8)), "in"), (20.0, Vector((62.0, 16.0, -6.0))), (23.0, Vector((170.0, 120.0, -30.0)), "out"), (26.7, Vector((260.0, 200.0, -40.0)))]
SHR_KEYS = [(0.0, 0.0), (18.6, 0.0), (20.0, 22.0, "in"), (26.7, 70.0)]
SWIM_AMP = [(0.0, 0.0), (18.0, 0.0), (19.6, 9.0), (26.7, 10.0)]
EYE_KEYS = [(0.0, 0.0), (4.70, 0.0), (5.25, 1.0, "out"), (10.0, 1.0)]
JERK = lambda t: 1.6 * math.exp(-max(0, t - 4.72) * 5.0) * math.sin(max(0, t - 4.72) * 2 * math.pi * 3.0) if t > 4.72 else 0.0
ART_KEYS = [(0.0, 0.0), (15.1, 0.0), (15.5, 0.35), (18.6, 0.55), (21.44, 1.0), (33.0, 1.0)]
RES_UP = [(0.0, 0.0), (31.15, 0.0), (31.63, 1.0, "out")]
GLASS = [(0.0, 0.0), (29.4, 0.0), (29.9, 0.85), (33.0, 0.85)]

def world_of(f):
    t = f / FPS; w = []
    if t < 11.1: w.append("EXT")
    if 10.7 <= t < 27.1: w.append("CUT")
    if t >= 26.7: w.append("EXT")
    return w

# ---------------------------------------------------------------- pose do quadro
def pose(t):
    L = kf(t, L_KEYS); U = kf(t, U_KEYS)
    a = ang_for(L) + kf(t, OPEN_KEYS)
    pr = prot_for(U) * kf(t, PROT_REL) if t > T_REL else prot_for(U)
    set_jaw(a, pr)
    p = kf(t, SH_KEYS); SH.location = p; SH.rotation_euler = (0, 0, math.radians(kf(t, SHR_KEYS)))
    HEAD.rotation_euler = (0, math.radians(0.6 * JERK(t)), math.radians(JERK(t)))
    amp = kf(t, SWIM_AMP); phase = 2 * math.pi * 1.1 * max(0.0, t - 18.0) * 1.0
    deform_upper(max(pr, 0.0), phase, amp)
    set_eye(kf(t, EYE_KEYS))
    # o dente quebra e fica na perna no instante em que a mandíbula começa a soltar
    if t >= T_REL and STUCK["ob"].parent is not None:
        bpy.context.view_layer.update(); Mw = STUCK["ob"].matrix_world.copy(); STUCK["ob"].parent = None; STUCK["ob"].matrix_world = Mw
    PLUG.hide_render = t < T_REL + 0.05
    RES_OF_STUCK["ob"].matrix_basis = reserve_matrix(RES_OF_STUCK, kf(t, RES_UP))
    bpy.data.materials["gum"].node_tree.nodes["gum_glass"].outputs[0].default_value = kf(t, GLASS)
    bpy.context.view_layer.update()
    FREEZE[0] = t > T_REL + 0.25
    st = tooth_state()
    if t > T_REL + 0.7:          # dentes já fora da perna: o canal fica (elasticidade), não importa onde o tubarão esteja
        for s_ in st:
            if s_["td"] is not STUCK: s_["pen"] = -1.0
    bleed = min(1.0, 0.35 + 0.05 * max(0, t - 1.5)) if t > 1.5 else 0.0
    deform_leg(st, bleed=bleed)
    deform_face(st, bleed=0.32 if t > T_REL else 0.6, art_tear=kf(t, ART_KEYS))
    return st

# ---------------------------------------------------------------- sangue (uma simulação contínua)
BL = Blood(seed=11); DT = 1.0 / FPS
bpy.data.materials["blood"].node_tree.nodes["Math"].inputs[1].default_value = 0.55
def holes(upper_side):
    H = []; D = []
    for td in TEETH:
        if td["reserve"] or td["lower"] == upper_side or "seg" not in td: continue
        a, b, d = td["seg"]
        for k in range(4): H.append(a + (b - a) * (k + 0.5) / 4); D.append(-d)
    return np.array(H), np.array(D)
def blood_step(t):
    if os.environ.get("NOBLOOD"): return
    pulse = 0.06 + 0.94 * max(0.0, math.sin(2 * math.pi * 1.2 * (t - 18.6))) ** 4
    Hu, Du = holes(True); Hl, Dl = holes(False)
    if len(Hu): BL.emit(Hu, Du, 2 if t < T_REL else 14, speed=0.6, spread=0.6, mass=0.05 if t < T_REL else 0.10)       # fios que sobem dos furos de cima
    if len(Hl) and t > 11.7: BL.emit(Hl, Dl, 2 if t < T_REL else 40, speed=1.2, spread=0.5, mass=0.05 if t < T_REL else 0.09)
    if t > T_REL + 0.3:
        m = np.abs(Hl[:, 1] - ARTT["y"]) < 1.2 if len(Hl) else np.zeros(0, bool)
        if m.any():
            g = 1.0 if t > 18.6 else 0.4
            BL.emit(Hl[m], Dl[m], int(380 * pulse * g), speed=(12.0 * pulse + 3.0) * g, spread=0.22, mass=0.16)
    cur = (0.4, 0.4, 0.9) if t < T_REL else (0.9, 0.6, -0.15)
    BL.step(DT, current=cur, sink=(-0.35 if t < T_REL else 0.2), turb=(2.5 if t < T_REL else 5.0), drag=1.2)
def blood_grid(f, world):
    if len(BL.P) == 0: return False
    vp = os.path.join(OUT, "vdb", f"{world}_{f:04d}.vdb")
    if world == "CUT":
        cp = CAM.matrix_world.translation.copy(); R = 0.0   # cena 7: sem nuvem colada na lente
        base = lambda X, Y, Z: np.maximum(np.clip((X - x_face(Y, Z) + 0.15) / 0.25, 0, 1), np.clip((ZB - 0.4 - Z) / 0.8, 0, 1))
        clip = (lambda X, Y, Z: base(X, Y, Z) * np.clip((np.sqrt((X - cp.x) ** 2 + (Y - cp.y) ** 2 + (Z - cp.z) ** 2) - R) / 5.0, 0, 1)) if R > 0 else base
    else: clip = None
    BL.grid(vp, vox=0.12, clip=clip); blood_object(vp); return True

# ---------------------------------------------------------------- câmeras
EYE = SH.matrix_world @ T.eye_pos(-1)
def xf(y, z): return float(x_face(y, z))
def cam_ext(t):
    bpy.context.view_layer.update()
    b, tip, d, M = tooth_world(HERO)
    xa = M.col[0].to_3d().normalized(); ya = M.col[1].to_3d().normalized()
    def tooth_cam(u, dist):
        tg = b.lerp(tip, u); return tg + ya * dist + xa * (0.2 * dist) + Vector((0, 0, 0.11 * dist)), tg
    c3a, g3a = tooth_cam(0.35, 7.5); c3b, g3b = tooth_cam(0.92, 6.0); c3c, g3c = tooth_cam(1.0, 4.6)
    keys_loc = [(0.0, Vector((-27, -13, LEG_ZC - 6.5))), (4.4, Vector((-21, -11.5, LEG_ZC - 4.5))),
                (6.4, EYE + Vector((-15, -17, -3))), (7.6, EYE + Vector((-11, -13, -4))),
                (8.3, c3a), (10.4, c3b), (11.1, c3c)]
    keys_tg = [(0.0, Vector((T.X_AP + 2, -3, LEG_ZC + 4))), (4.4, Vector((T.X_AP + 2, -3, LEG_ZC + 3.5))),
               (6.4, EYE + Vector((-3, 0, -1.5))), (7.6, EYE + Vector((-2, 0, -2))),
               (8.3, g3a), (10.4, g3b), (11.1, g3c)]
    keys_lens = [(0.0, 27.0), (4.4, 30.0), (6.4, 35.0), (7.6, 38.0), (8.3, 60.0), (11.1, 60.0)]
    if t < 26.0:
        loc = kf(t, keys_loc); tg = kf(t, keys_tg); lens = kf(t, keys_lens)
        fs = (tg - loc).length
        return loc, tg, lens, fs
    # cena 8: câmera presa ao tubarão (ele nada; a câmera acompanha), de frente para a mandíbula de baixo
    Msh = SH.matrix_world
    gap = STUCK["M0"].translation; gapw = LJ.matrix_world @ gap
    R3 = Msh.to_3x3()
    tgl = gapw + R3 @ Vector((0.5, 0, 1.0))
    lo = gapw + R3 @ Vector((-17, -6, -1.0)); lo2 = gapw + R3 @ Vector((-10, -3.5, 0.2)); lo3 = gapw + R3 @ Vector((-36, -12, -2.0))
    tg3 = Msh @ Vector((T.X_AP + 2, 0, T.z_mouth(T.X_AP) - 2))
    loc = kf(t, [(26.0, lo), (29.4, lo2), (31.7, lo2 + R3 @ Vector((-0.8, 0, 0.3))), (33.0, lo3)])
    lens = kf(t, [(26.0, 38.0), (29.4, 45.0), (31.7, 45.0), (33.0, 32.0)])
    tg = kf(t, [(26.0, tgl), (31.7, tgl), (33.0, tg3)])
    return loc, tg, lens, (tgl - loc).length
def cam_cut(t):
    f0 = Vector((xf(0, LEG_ZC - 1), 0, LEG_ZC - 1))
    L = kf(t, L_KEYS)
    tipz = ZB + max(L, 0.3)
    tgA = Vector((xf(0, tipz + 0.8), 0, tipz + 0.8))
    whole = Vector((xf(0, LEG_ZC - 1.5), 0, LEG_ZC - 1.5))
    art = Vector((xf(ARTT["y"], ZB + 3.2), ARTT["y"], ZB + 3.2))
    wide4 = Vector((xf(0, LEG_ZC - 3), -0.5, LEG_ZC - 6.5))
    stk = Vector((xf(STUCK["y"], ZB + 1.2), STUCK["y"], ZB + 1.2))
    keys = [(10.7, (f0, 30.0, 50.0)), (11.6, (tgA, 26.0, 50.0)), (14.4, (tgA, 22.0, 50.0)),
            (15.8, (whole, 62.0, 45.0)), (18.0, (whole, 64.0, 45.0)), (19.2, (wide4, 48.0, 46.0)),
            (20.94, (art, 26.0, 50.0)), (22.6, (art, 30.0, 48.0)), (23.6, (wide4, 44.0, 46.0)),
            (25.1, (stk, 24.0, 50.0)), (26.6, (stk, 15.0, 50.0)), (27.1, (stk, 13.0, 50.0))]
    tg = kf(t, [(k, v[0]) for k, v in keys]); dist = kf(t, [(k, v[1]) for k, v in keys]); lens = kf(t, [(k, v[2]) for k, v in keys])
    dr = Vector((-1.0, -0.07, 0.06)).normalized()
    drift = Vector((0, 0.6 * math.sin(t * 0.7), 0.3 * math.sin(t * 0.9)))
    return tg + dr * dist + drift, tg, lens, dist

# ---------------------------------------------------------------- luzes por mundo (rampas, sem piscar)
MOUTHL = light("POINT", "mouth_fill", (T.X_AP + 14, 0, LEG_ZC + 2), (0, 0, 0), 0, (1.0, 0.85, 0.8), 3)
MOUTHL.visible_volume_scatter = False; MOUTHL.visible_camera = False; MOUTHL.visible_glossy = False
MKEY = light("AREA", "macro_key", (0, 0, 0), (1, 0, 0), 0, (1.0, 0.97, 0.92), 4)
for o in (MKEY, INSIDE): o.visible_volume_scatter = False
LORIG = {o.name: o.matrix_world.copy() for o in (FILLB, RIM, KEY)}
def lights(world, t, loc, tg):
    if world == "EXT":
        m3 = kf(t, [(7.6, 0.0), (8.3, 1.0), (10.6, 1.0), (11.1, 0.6)])
        b, tip, d, M = tooth_world(HERO); ya = M.col[1].to_3d().normalized(); xa = M.col[0].to_3d().normalized(); g = b.lerp(tip, 0.6)
        INSIDE.location = g - ya * 6 + xa * 4 + Vector((0, 0, 1)); INSIDE.data.energy = 700 * m3; INSIDE.data.size = 2.5
        INSIDE.rotation_euler = (g - INSIDE.location).to_track_quat("-Z", "Y").to_euler()
        MKEY.location = g + ya * 8 - xa * 6 + Vector((0, 0, 4)); MKEY.data.energy = 900 * m3
        MKEY.rotation_euler = (g - MKEY.location).to_track_quat("-Z", "Y").to_euler()
        MOUTHL.location = (T.X_AP + 10, HERO["y"], LEG_ZC + 3.5); MOUTHL.data.energy = 3500 * m3
        if t > 26:
            Msh = SH.matrix_world; INSIDE.data.energy = 0; MKEY.data.energy = 0
            for o in (FILLB, RIM, KEY): o.matrix_world = Msh @ LORIG[o.name]
            MOUTHL.location = Msh @ Vector((T.X_AP + 9, 0, T.z_mouth(T.X_AP) - 3)); MOUTHL.data.energy = 6000
        else:
            for o in (FILLB, RIM, KEY): o.matrix_world = LORIG[o.name]
    else:
        INSIDE.location = Vector((xf(0, LEG_ZC) - 28, -8, LEG_ZC + 4)); INSIDE.data.size = 20
        INSIDE.data.energy = kf(t, [(10.7, 4000.0), (18.6, 4000.0), (19.5, 7000.0), (27.1, 7000.0)])
        INSIDE.rotation_euler = (Vector((xf(0, LEG_ZC), 0, LEG_ZC - 2)) - INSIDE.location).to_track_quat("-Z", "Y").to_euler()
        MKEY.data.energy = 0
        MOUTHL.location = (T.X_AP + 14, 0, LEG_ZC + 2); MOUTHL.data.energy = kf(t, [(10.7, 2500.0), (18.0, 2500.0), (19.0, 0.0)])

# luz na nuvem de sangue atrás/embaixo da perna (cenas 6-7): sem ela o volume fica quase preto contra a luz
BLOODL = light("POINT", "blood_fill", (0, 0, 0), (1, 0, 0), 0, (1.0, 0.92, 0.88), 6)
BLOODL.visible_camera = False; BLOODL.visible_glossy = False
BLOOD_E = float(os.environ.get("BLOODE", "0"))
def blood_light(w, t):
    BLOODL.location = (T.X_AP + 9, STUCK["y"] - 3, ZB - 9)
    BLOODL.data.energy = (BLOOD_E or kf(t, [(25.8, 0.0), (26.3, 1.0)]) * BLOOD_EN) if w == "CUT" else 0.0
BLOOD_EN = 14000.0
def show(ob, on): ob.hide_render = not on; ob.hide_viewport = not on
def set_world(w, t):
    cut = (w == "CUT") and SH.location.x < 24.0
    set_cut(cut)
    show(LEG["leg_face"][0], w == "CUT"); show(LEG["leg_front"][0], w == "EXT")

# ---------------------------------------------------------------- contato
if CHECK:
    exec(open("/home/user/Teste/tools/check_contact.py").read())
    CK = ContactCheck(fps=FPS, tol_mm=0.5, unit_mm=10.0); WORLD = ["EXT"]
    for d in FT:
        CK.pair(f"dente {d['ob'].name} x pele", d["ob"], [LEG["leg_front"][0], LEG["leg_back"][0]], allowed=(lambda f, d=d: d.get("pierced", False)), sample=3)
        CK.pair(f"face do corte x dente {d['ob'].name}", LEG["leg_face"][0], [d["ob"]], allowed=(lambda f: WORLD[0] != "CUT"), sample=2, mode="ray")
    CK.pair("perna x gengivas", LEG["leg_back"][0], [GUM_U, GUM_L], sample=4, mode="ray")
    CK.pair("perna x tubarão", LEG["leg_back"][0], [upper, jaw], sample=4, mode="ray")
    CK.camera(CAM, [LEG["leg_front"][0], LEG["leg_back"][0], LEG["leg_face"][0], upper, jaw, GUM_U, GUM_L] + [d["ob"] for d in FT])

# ---------------------------------------------------------------- laço principal
t_start = time.time(); PTS = {}
for f in range(0, min(FB, NF)):
    t = f / FPS
    st = pose(t)
    blood_step(t)
    if f < FA: continue
    if ONLY and f not in ONLY: continue
    for w in world_of(f):
        if CHECK and f % CHECK_EVERY: continue
        set_world(w, t)
        loc, tg, lens, fd = cam_ext(t) if w == "EXT" else cam_cut(t)
        look(loc, tg, lens, focus=tg, fstop=(5.6 if w == "EXT" else None))
        lights(w, t, loc, tg); blood_light(w, t)
        bpy.context.view_layer.update()
        if CHECK:
            WORLD[0] = w; CK.frame(f); print("CHECK", w, f, flush=True)
            from bpy_extras.object_utils import world_to_camera_view as w2c
            pts = []
            for s_ in st:
                if s_["pen"] > -0.4 or (s_["td"].get("pierced") and w == "CUT"):
                    tip = Vector(s_["tip"]) if w == "EXT" else Vector((T.X_AP, s_["td"]["y"], Vector(s_["tip"]).z))
                    q = w2c(sc, CAM, tip)
                    if 0.02 < q.x < 0.98 and 0.02 < q.y < 0.98 and q.z > 0: pts.append((round(q.x, 4), round(1 - q.y, 4)))
            PTS.setdefault(w, {})[f] = pts
            continue
        if os.path.exists(os.path.join(OUT, w, f"f{f:04d}.png")): continue      # retomada
        bpy.data.materials["blood"].node_tree.nodes["Math"].inputs[1].default_value = kf(t, [(25.8, 0.55), (26.3, 0.06)]) if w == "CUT" else 0.55
        has = False if os.environ.get("NOBLOOD") else blood_grid(f, w)
        if os.environ.get("BLOODVDB"): blood_object(os.environ["BLOODVDB"]); has = True
        if os.environ.get("BLOODK"):
            mt = bpy.data.materials["blood"].node_tree; print("BLOOD NODES", [(n.name, n.bl_idname) for n in mt.nodes])
            mt.nodes["Math"].inputs[1].default_value = float(os.environ["BLOODK"])
        if BLOOD_OB is not None: BLOOD_OB.hide_render = not has
        sc.render.filepath = os.path.join(OUT, w, f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", w, f, round(time.time() - t_start), flush=True)
if CHECK:
    import json; json.dump(PTS, open(os.path.join(OUT, f"pontos_{FA}_{FB}.json"), "w"))
    CK.report(os.path.join(OUT, f"contato_{FA}_{FB}.md"), title=f"Teste de contato — animação do tubarão, quadros {FA}–{FB} (a cada {CHECK_EVERY})")
