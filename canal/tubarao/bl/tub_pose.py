# Pose e deformações do tubarão e da perna (executado depois de tub_world.py, mesmo namespace).
UPEN_MAX, LPEN_MAX, PIERCE = 1.05, 3.30, 0.42

def tooth_world(td):
    M = td["ob"].matrix_world
    base = M @ Vector((0, 0, 0)); tip = M @ Vector((0, 0, td["Hc"])); d = (tip - base).normalized()
    return base, tip, d, M
def hw_tooth(td, v):
    v = np.clip(v, 0.0, 1.0)
    if td["lower"]: return td["Wb"] * (1 - v) ** 1.25 * (1 + 0.35 * v * (1 - v))
    return td["Wb"] * (1 - v) ** 0.93 * (1 + 0.22 * np.sin(np.pi * v) * (1 - v))

def leg_surface_z(x, y, top=True, zc=None):
    zc = LEG_ZC if zc is None else zc
    s = leg_scale(y); e = 2.25
    q = np.clip(np.abs(x - LEG_XC) / (R_SIDE * s), 0, 0.999)
    r = (R_TOP if top else R_BOT) * s * (1 - q ** e) ** (1 / e)
    return zc + r if top else zc - r

def set_jaw(ang_deg, prot):
    LJ.matrix_basis = Matrix.Translation(HINGE) @ Matrix.Rotation(-math.radians(ang_deg), 4, "Y") @ Matrix.Translation(-HINGE)
    UJ.matrix_basis = Matrix.Translation(Vector((-0.7 * prot, 0, -1.25 * prot)))

LIP_W = None
def deform_upper(prot, body_phase=0.0, body_amp=0.0):
    """Lábio de cima recua (mostra a gengiva) e o corpo ondula (nado)."""
    global LIP_W
    V = UP_REST.copy()
    if LIP_W is None:
        x, y, z = V[:, 0], V[:, 1], V[:, 2]
        xe = np.clip(x, T.X_AP, T.X_S1); ze = T.z_mouth(xe); ye = T.y_edge(xe)
        inmouth = (x > T.X_AP - 1.5) & (x < T.X_S1 + 2)
        dz = z - ze
        lw = np.exp(-(np.maximum(dz, 0) / 2.2) ** 2) * (dz > -0.2) * inmouth * (PAL < 0.5)
        LIP_W = lw
    if prot > 0:
        V[:, 2] += LIP_W * 1.5 * prot
        V[:, 0] -= LIP_W * 0.5 * prot
    if body_amp > 0:
        x = V[:, 0]; a = body_amp * np.clip((x - 60) / 300, 0, 1) ** 1.6
        V[:, 1] += a * np.sin(2 * np.pi * (x / 330.0) - body_phase)
    upper.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); upper.data.update()
    if body_amp > 0:
        for ob, Vf in FINOBS:
            Vn = Vf.copy(); x = Vn[:, 0]; a = body_amp * np.clip((x - 60) / 300, 0, 1) ** 1.6
            Vn[:, 1] += a * np.sin(2 * np.pi * (x / 330.0) - body_phase)
            ob.data.vertices.foreach_set("co", Vn.astype(np.float32).ravel()); ob.data.update()

def set_eye(roll):
    for e, p, sd in EYES:
        R = Matrix.Rotation(sd * math.radians(155) * roll, 4, "Z")   # gira para trás (cauda)
        base = Matrix.Translation(p) @ (Matrix.Rotation(math.pi, 4, "Z") if sd < 0 else Matrix())
        e.matrix_basis = Matrix.Translation(p) @ R @ Matrix.Translation(-p) @ base

def solve_bite_pose():
    """Ângulo da mandíbula e altura da perna para a mordida completa: dentes de cima param na tíbia, os de baixo afundam na panturrilha."""
    global LEG_ZC
    set_jaw(0, 1.0); bpy.context.view_layer.update()
    tu = [td for td in TEETH if not td["lower"] and not td["reserve"] and abs(td["y"]) < 2]
    b, tip, d, _ = tooth_world(tu[0])
    top = tip.z + UPEN_MAX
    zc = top - R_TOP * leg_scale(tip.y) * (1 - (abs(tip.x - LEG_XC) / (R_SIDE * leg_scale(tip.y))) ** 2.25) ** (1 / 2.25)
    LEG_ZC = zc
    tl = [td for td in TEETH if td["lower"] and not td["reserve"] and abs(td["y"]) < 0.5][0]
    best = None
    for a in np.linspace(5, 45, 801):
        set_jaw(a, 1.0); bpy.context.view_layer.update()
        b, tip, d, _ = tooth_world(tl)
        zb = leg_surface_z(tip.x, tip.y, False, zc)
        pen = tip.z - zb
        if best is None or abs(pen - LPEN_MAX) < abs(best[1] - LPEN_MAX): best = (a, pen)
    set_jaw(best[0], 1.0); bpy.context.view_layer.update()
    fit_face_planes(zc)
    return zc, best[0]

def fit_face_planes(zc):
    """Planos do corte: x da face de fora (labial) dos dentes centrais, por altura z, menos uma folga."""
    for lower in (False, True):
        pts = []
        for td in TEETH:
            if td["reserve"] or td["lower"] != lower or abs(td["y"]) > 3: continue
            M = td["ob"].matrix_world
            for h in np.linspace(0, td["Hc"], 12):
                v = h / td["Hc"]; th = td["Th"] * (1 - 0.86 * v) ** 1.05
                p = M @ Vector((0, 0.5 * th * 0.8, h))
                pts.append((p.z, p.x - (x_rowc(td["y"]))))
        pts = np.array(pts); A = np.vstack([np.ones(len(pts)), pts[:, 0]]).T
        # menor x (mais perto da câmera) por altura: ajusta reta e desloca para a frente do pior ponto
        coef, *_ = np.linalg.lstsq(A, pts[:, 1], rcond=None)
        resid = pts[:, 1] - (coef[0] + coef[1] * pts[:, 0])
        a = coef[0] + resid.min() - 0.06
        if lower: FP["al"], FP["bl"] = a, coef[1]
        else: FP["au"], FP["bu"] = a, coef[1]
    FP["z0"], FP["z1"] = zc - 1.4, zc + 1.6
    print("FACE PLANES", FP)

# ---------------- deformação da perna
FREEZE = [False]          # depois que a mandíbula solta, a profundidade máxima de cada canal fica fixa
def tooth_state():
    out = []
    for td in TEETH:
        if td["reserve"] or td.get("gone"): continue
        if abs(td["y"]) > 15: continue
        base, tip, d, M = tooth_world(td)
        if td["lower"]:
            pen = tip.z - leg_surface_z(tip.x, tip.y, False)
        else:
            pen = leg_surface_z(tip.x, tip.y, True) - tip.z
        if not FREEZE[0]: td["maxpen"] = max(td.get("maxpen", -9.0), pen)
        out.append(dict(td=td, base=base, tip=tip, d=d, M=M, pen=pen))
    return out

def seg_dist(P, a, b):
    ab = b - a; L2 = max(ab.dot(ab), 1e-9)
    t = np.clip(((P - a) @ ab) / L2, 0, 1)
    C = a[None, :] + t[:, None] * ab[None, :]
    return np.linalg.norm(P - C, axis=1)

def deform_leg(st, bleed=0.0, extra=None):
    """Casca: covinha antes de furar (a pele acompanha a ponta), funil residual depois; marca 'wound'."""
    for nm in ("leg_front", "leg_back"):
        ob, V0 = LEG[nm]; V = V0.copy(); W = np.zeros(len(V))
        for s in st:
            pen = s["pen"]; td = s["td"]
            if pen < -0.3 and not td.get("pierced", False): continue
            d = np.array(s["d"]); tip = np.array(s["tip"])
            pierced = pen > PIERCE or td.get("pierced", False)
            mp = td.get("maxpen", pen); withdrawn = pierced and pen < mp - 0.05
            if pierced: td["pierced"] = True
            if not pierced:
                D = max(0.0, pen + 0.09); a = tip - d * 0.0; b = a
                sig = 0.95
            else:
                D = 0.18 + 0.30 * math.exp(-max(0.0, pen - PIERCE) * 2.5)
                # segmento: corte do dente no nível da pele (ao longo da largura da lâmina)
                h = max(0.0, min(td["Hc"], td["Hc"] - pen)); hw = hw_tooth(td, h / td["Hc"])
                c = tip - d * pen; xa = np.array(s["M"].col[0].to_3d().normalized())
                a = c - xa * hw; b = c + xa * hw; sig = 0.85
                if pen < 0: D *= max(0.0, 1 + pen / 0.3)
                if withdrawn:
                    # furo que fica: o tecido volta em parte (elasticidade), sobra um funil raso no ponto de entrada
                    D = 0.10 + 0.08 * max(0.0, min(1.0, pen / max(mp, 1e-3)))
                    a, b, d = td["seg"]
                elif pierced:
                    td["seg"] = (a.copy(), b.copy(), d.copy())
            # só afeta a parte da casca do lado do dente (cima/baixo)
            side = (V[:, 2] > LEG_ZC) if not td["lower"] else (V[:, 2] < LEG_ZC)
            dist = seg_dist(V, a, b)
            g = np.exp(-(dist / sig) ** 2) * side
            V += (g * D)[:, None] * d[None, :]
            if pierced:
                W = np.maximum(W, np.exp(-(dist / 0.55) ** 2) * side * bleed)
        if extra: V = extra(nm, V)
        ob.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); ob.data.update()
        ob.data.attributes["wound"].data.foreach_set("value", W.astype(np.float32))

RESID = 0.30
ART_Y = None
def deform_face(st, bleed=0.0, art_tear=0.0):
    """Face do corte: abre a fenda de cada dente (empurra o tecido para os lados), covinha antes de furar, arrasto depois."""
    ob, V0, DT, DB, MID = LEG["leg_face"]; V = V0.copy(); W = np.zeros(len(V))
    y0 = V0[:, 1]
    for s in st:
        td = s["td"]
        if not any(abs(td["y"] - sy) < 1e-3 for sy in FACE_TEETH): continue
        pen = s["pen"]
        if pen < -0.3 and not td.get("pierced", False): continue
        mp = td.get("maxpen", pen); wd = td.get("pierced", False) and pen < mp - 0.05
        rs = 1.0
        if wd: pen, rs = mp, RESID                    # dente já saiu: o canal fica, mais fechado (elasticidade)
        sy = td["y"]; base = s["base"]; tip = s["tip"]; d = s["d"]
        lower = td["lower"]
        dep = DB if lower else DT                       # profundidade a partir da pele do lado do dente
        sgn = np.sign(MID - sy)
        # lado do vértice da costura: as duas cópias ficam em tiras diferentes -> usamos a média das vizinhas (tira esquerda/direita)
        pierced = td.get("pierced", False) or pen > PIERCE
        dy = V[:, 1] - sy
        if not pierced:
            D = max(0.0, pen + 0.09)
            g = np.exp(-(dy / 0.95) ** 2) * np.exp(-dep / 1.4)
            V[:, 2] += (-1 if not lower else 1) * g * D
        else:
            # altura ao longo do dente que corresponde à profundidade do vértice
            depth_in = dep - 0.0                          # distância da pele original
            hcur = pen - depth_in                         # altura acima da ponta
            v = 1.0 - (td["Hc"] - np.clip(hcur, 0, td["Hc"])) / td["Hc"]
            v = 1.0 - np.clip(hcur, 0, None) / td["Hc"]
            hw = np.where((hcur > 0) & (depth_in > -0.2), hw_tooth(td, v) * rs + 0.045, 0.0)
            # fenda continua por baixo da ponta como uma fresta que se fecha
            hw = np.maximum(hw, np.where((hcur > -0.35) & (hcur <= 0) & (depth_in > 0), 0.02 * (1 + hcur / 0.35), 0.0))
            dd = np.abs(dy)
            push = np.sqrt(dd * dd + hw * hw) - dd
            # vértices exatamente na costura: decide pelo atributo SIDE implícito (tira) -> usamos o vizinho
            V[:, 1] += sgn * push
            # arrasto do tecido (afunda junto) e funil na pele
            drag = 0.035 * min(pen, 3.5) * np.exp(-(dd / 0.7) ** 2) * np.exp(-np.maximum(depth_in, 0) / 2.2)
            dimp = (0.18 + 0.3 * math.exp(-max(0.0, pen - PIERCE) * 2.5)) * np.exp(-(dd / 0.85) ** 2) * np.exp(-np.maximum(depth_in, 0) / 1.0)
            V[:, 2] += (-1 if not lower else 1) * (drag + dimp) * (0.35 if wd else 1.0)
            W = np.maximum(W, bleed * np.exp(-(np.maximum(dd - hw, 0) / (0.05 if wd else 0.18)) ** 2) * (hcur > -0.6) * (depth_in > -0.1))
    if art_tear > 0 and ART_Y is not None:
        # artéria rasgada pelo dente em ART_Y: sangue enche a luz do vaso e invade o canal do dente
        dyA = np.abs(V0[:, 1] - ART_Y)
        inv = np.clip((DB - 2.98) / 0.06, 0, 1) * np.clip((3.56 - DB) / 0.06, 0, 1)
        W = np.maximum(W, art_tear * inv * np.exp(-np.maximum(dyA - 0.25, 0) / (0.2 + 0.7 * art_tear)))
        chan = (DB < 3.5) * np.exp(-(np.maximum(dyA - 0.2, 0) / 0.16) ** 2)
        W = np.maximum(W, art_tear * chan)
        blot = np.exp(-(dyA ** 2 + ((DB - 3.27) * 1.6) ** 2) / (0.35 + 0.5 * art_tear) ** 2)
        W = np.maximum(W, 0.9 * art_tear * blot)
    # vértices da costura (sgn == 0) ficam duplicados: as duas cópias recebem o mesmo empurrão -> abrimos usando a ordem das tiras
    ob.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); ob.data.update()
    ob.data.attributes["wound"].data.foreach_set("value", W.astype(np.float32))
