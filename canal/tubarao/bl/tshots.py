# Quadros de teste T1..T4.  Uso: blender -b -P tshots.py -- <saida> <amostras> <largura> T1,T3
import sys, os
A = sys.argv[sys.argv.index("--") + 1:]
OUT, SPP, WID, SHOTS = A[0], int(A[1]), int(A[2]), A[3].split(",")
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "tub_world.py")).read())
exec(open(os.path.join(HERE, "tub_pose.py")).read())
zc, ang = solve_bite_pose()
print("BITE zc", zc, "jaw", ang)
build_leg(zc)
sc.cycles.samples = SPP
sc.render.resolution_x = WID; sc.render.resolution_y = int(WID * 16 / 9) // 2 * 2
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
def pose_bite(f, prot=1.0):
    set_jaw(ang * f + (ang + 14) * (1 - f), prot); deform_upper(prot); bpy.context.view_layer.update()
    st = tooth_state(); return st
CHECK = os.environ.get("CHECK")
SECTION = [False]; SHOTN = [0]
if CHECK:
    exec(open("/home/user/Teste/tools/check_contact.py").read())
    CK = ContactCheck(fps=30, tol_mm=0.5, unit_mm=10.0)
    face_teeth = [d for d in TEETH if not d["reserve"] and any(abs(d["y"] - s_) < 1e-3 for s_ in FACE_TEETH)]
    for d in face_teeth:
        CK.pair(f"dente {d['ob'].name} x pele (casca)", d["ob"], [LEG["leg_front"][0], LEG["leg_back"][0]], allowed=(lambda f, d=d: d.get("pierced", False)), sample=2)
        CK.pair(f"face do corte x dente {d['ob'].name}", LEG["leg_face"][0], [d["ob"]], allowed=(lambda f: not SECTION[0]), sample=1, mode="ray")
    CK.camera(CAM, [LEG["leg_front"][0], LEG["leg_back"][0], LEG["leg_face"][0], upper, jaw] + [d["ob"] for d in face_teeth])
def shot(nm):
    if CHECK:
        SHOTN[0] += 1; SECTION[0] = LEG["leg_face"][0].hide_render is False and nm != "T1" and nm != "T2"
        print("CHECK", nm, SHOTN[0], flush=True); CK.frame(SHOTN[0]); return
    sc.render.filepath = os.path.abspath(f"{OUT}_{nm}.png"); bpy.ops.render.render(write_still=True); print("SHOT", nm, flush=True)
if os.environ.get("PLAIN"):
    pm = bpy.data.materials.new("plain"); pm.use_nodes = True
    for o in (upper, jaw): o.data.materials[0] = pm
def reset_teeth():
    for d in TEETH:
        for k in ("pierced", "maxpen", "seg"): d.pop(k, None)
def show(ob, on):
    ob.hide_render = not on; ob.hide_viewport = not on

MOUTHL = light("POINT", "mouth_fill", (T.X_AP + 14, 0, LEG_ZC + 2), (0, 0, 0), 0, (1.0, 0.85, 0.8), 3)
MOUTHL.visible_volume_scatter = False; MOUTHL.visible_camera = False; MOUTHL.visible_glossy = False
if "T1" in SHOTS:
    reset_teeth()   # gancho: focinho, olho e as duas arcadas fechando na canela
    set_cut(False); show(LEG["leg_face"][0], False); show(LEG["leg_front"][0], True)
    st = pose_bite(float(os.environ.get("F1", "1.0"))); deform_leg(st, bleed=0.4)
    zc = LEG_ZC
    tg = Vector((T.X_AP + 2.0, -3.0, zc + 4.0))
    look(Vector((-27, -13, zc - 6.5)), tg, 27, focus=Vector((T.X_AP - 1, -5, zc + 2)), fstop=4.0)
    shot("T1")
if "T2" in SHOTS:
    reset_teeth()   # dente serrilhado em macro: a ponta encosta e a pele cede (antes de furar)
    set_cut(False); show(LEG["leg_face"][0], False); show(LEG["leg_front"][0], True)
    td = [d for d in TEETH if not d["lower"] and not d["reserve"] and abs(d["y"] - 3.8) < 0.3 and d["side"] > 0][0]
    fb = 1.0
    for f in np.linspace(0.0, 1.0, 101):
        pose_bite(1.0, f); b_, tip_, d_, M_ = tooth_world(td)
        pen = leg_surface_z(tip_.x, tip_.y, True) - tip_.z
        if pen > 0.30: fb = f; break
    st = pose_bite(1.0, fb); deform_leg(st, bleed=0.0)
    print("T2 f", fb, "pen", [round(s_["pen"], 2) for s_ in st if s_["td"] is td])
    b, tip, d, M = tooth_world(td)
    tg = b.lerp(tip, 0.55)
    xa = M.col[0].to_3d().normalized(); ya = M.col[1].to_3d().normalized()   # largura / lado de fora (labial)
    cam = tg + ya * 9.5 + xa * 2.0 + Vector((0, 0, 1.2))
    look(cam, tg, 60, focus=tg, fstop=8)
    # contraluz atrás do dente (faz a serrilha brilhar) + luz rasante lateral
    INSIDE.location = tg - ya * 6 + xa * 4 + Vector((0, 0, 1)); INSIDE.data.energy = 700; INSIDE.data.size = 2.5
    INSIDE.rotation_euler = (tg - INSIDE.location).to_track_quat("-Z", "Y").to_euler()
    k2 = light("AREA", "macro_key", tuple(tg + ya * 8 - xa * 6 + Vector((0, 0, 4))), tuple(tg), 900, (1.0, 0.97, 0.92), 4)
    MOUTHL.location = (T.X_AP + 10, td["y"], LEG_ZC + 3.5); MOUTHL.data.energy = 3500
    shot("T2"); bpy.data.objects.remove(k2); MOUTHL.data.energy = 0
if "T3" in SHOTS:
    reset_teeth()   # corte: dentes de baixo na panturrilha (pele, gordura, músculo)
    set_cut(True); show(LEG["leg_face"][0], True); show(LEG["leg_front"][0], False)
    st = pose_bite(1.0); deform_leg(st, bleed=0.6); deform_face(st, bleed=0.6)
    tg = Vector((float(x_face(0, LEG_ZC - 1.5)), 0.0, LEG_ZC - 1.5))
    look(tg + Vector((-34, -2, 2)), tg, 50); MOUTHL.data.energy = 2500
    shot("T3")
if "T3W" in SHOTS:
    reset_teeth()   # corte inteiro
    set_cut(True); show(LEG["leg_face"][0], True); show(LEG["leg_front"][0], False)
    st = pose_bite(1.0); deform_leg(st, bleed=0.6); deform_face(st, bleed=0.6)
    tg = Vector((float(x_face(0, LEG_ZC)), 0.0, LEG_ZC))
    look(tg + Vector((-70, -6, 6)), tg, 45)
    shot("T3W")
if "T4" in SHOTS:
    reset_teeth()   # cena 6 (mais escura): dentes já saíram, furos ficam, artéria rasgada, sangue na água; um dente ficou cravado
    exec(open(os.path.join(HERE, "tub_blood.py")).read())
    set_cut(True); show(LEG["leg_face"][0], True); show(LEG["leg_front"][0], False)
    st = pose_bite(1.0); deform_leg(st, bleed=0.6); deform_face(st, bleed=0.6)
    low = [d for d in TEETH if d["lower"] and not d["reserve"] and any(abs(d["y"] - s) < 1e-3 for s in FACE_TEETH)]
    stuck = min(low, key=lambda d: abs(d["y"] - 2.6)); art = min(low, key=lambda d: abs(d["y"] + 1.2))
    print("STUCK", stuck["y"], stuck["maxpen"], "ART", art["y"], art["maxpen"])
    Mw = stuck["ob"].matrix_world.copy(); stuck["ob"].parent = None; stuck["ob"].matrix_world = Mw
    T_ART_Y = art["y"]; globals()["ART_Y"] = T_ART_Y
    # buracos na pele de baixo (entrada dos dentes de baixo) -> emissores
    holes = []; hd = []
    for s in st:
        td = s["td"]
        if td["lower"] and td.get("pierced") and td is not stuck and "seg" in td:
            a, b, d = td["seg"]; w = 4.0 if td is art else 1.0
            for _ in range(int(w * 3)):
                holes.append(a + (b - a) * np.random.rand()); hd.append(-d)
    holes = np.array(holes); hd = np.array(hd)
    artmask = np.array([abs(h[1] - T_ART_Y) < 1.2 for h in holes])
    # abre a boca (dentes saem pelo mesmo caminho) e recua um pouco
    set_jaw(ang + 14, 0.0); deform_upper(0.0); bpy.context.view_layer.update()
    st2 = tooth_state()
    # na cena 6 o tubarão já soltou e foi embora: fica longe, no fundo, apagado pela água
    SH.location = (260, 650, -110); SH.rotation_euler = (0, 0, math.radians(-60)); set_cut(False); bpy.context.view_layer.update(); deform_leg(st2, bleed=0.7); deform_face(st2, bleed=0.45, art_tear=float(os.environ.get("ART", "1.0")))
    # sangue: ~2 s de simulação, jato pulsando (~1,2 Hz) no furo da artéria + filetes nos outros
    B = Blood(seed=7); dt = 1 / 30
    for i in range(96):
        t = i * dt; pulse = 0.06 + 0.94 * max(0.0, math.sin(2 * math.pi * 1.2 * t)) ** 4
        B.emit(holes[artmask], hd[artmask], int(450 * pulse), speed=14.0 * pulse + 3.0, spread=0.22, mass=0.16)
        B.emit(holes[~artmask], hd[~artmask], 90, speed=1.5, spread=0.5, mass=0.08)
        B.step(dt, current=(-1.0, 0.6, -0.1), sink=0.2, turb=5.0, drag=1.1)
    os.makedirs(os.path.join(HERE, "vdb"), exist_ok=True)
    vp = os.path.join(HERE, "vdb", "t4.vdb")
    zb = LEG_ZC - R_BOT
    B.grid(vp, vox=0.09, clip=lambda X, Y, Z: np.maximum(np.clip((X - x_face(Y, Z) + 0.15) / 0.25, 0, 1), np.clip((zb - 0.4 - Z) / 0.8, 0, 1)))
    blood_object(vp); print("BLOOD", len(B.P), B.P.min(0), B.P.max(0))
    zc = LEG_ZC
    tg = Vector((float(x_face(0, zc - 3.0)), -0.5, zc - 6.0))
    look(tg + Vector((-46, -6, 2)), tg, 46)
    INSIDE.location = tg + Vector((-25, -8, 6)); INSIDE.data.energy = 9000; INSIDE.data.size = 20
    INSIDE.rotation_euler = (tg - INSIDE.location).to_track_quat("-Z", "Y").to_euler()
    shot("T4")
if CHECK:
    CK.report(os.path.abspath(OUT + "_contato.md"), title="Teste de contato — quadros de teste do tubarão (1=T1, 2=T2, ... na ordem pedida)")
