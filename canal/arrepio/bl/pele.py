# Arrepio — mundos B (macro da pele por fora) e C (corte em cunha). Blender 5.2.6, Cycles. 1 unidade = 1 mm.
# x = direita, y = profundidade (câmera em -y), z = cima. Superfície da pele em z = 0. Plano do corte em y = 0.
# Bloco de trás (y >= 0) com a face cortada em y = 0; na frente (y < 0) duas abas de pele que abrem como portas (a cunha).
# O folículo, o músculo eretor (objeto-herói), o nervo e os fios ficam deitados na face cortada (metade virada para a câmera).
# Lido por exec() depois de base_arrepio (precisa de COL, np, bpy, Vector, Matrix, math, random). Expõe state_pele(t).
exec(open('/home/user/Teste/canal/mosquito/bl/_lib_corte.py').read().split('REST = {}')[0])

XB, YB, YF, DB, DF = 6.0, 8.0, 3.2, 2.4, 3.4   # meia largura, fundo do bloco de trás, fundo das abas, fundo da derme, fundo da gordura (mm)
E_T = 0.13                                  # epiderme (exagerada para ler)
E_ANG0, E_ANG1 = 45.0, 80.0                 # inclinação do fio: repouso -> contraído (graus acima da pele)
F_LEN, R_FOL, R_HAIR, HAIR_L = 1.25, 0.105, 0.027, 3.2
RM0 = 0.095                                 # raio do músculo em repouso

# ---------------------------------------------------------------- materiais
m, nt, out = node_mat("pele_topo"); co, rv = rest(nt)
vp = voro(nt, co, 9.0); pm = ramp(nt, vp.outputs["Distance"], [(0.0, (0.50, 0.34, 0.27)), (0.07, (1, 1, 1))])        # poros
vc = voro(nt, mixc(nt, 0.25, co, noise(nt, co, 1.2, 3, 0.5).outputs["Color"], "LINEAR_LIGHT"), 1.6, "DISTANCE_TO_EDGE", 0.9); crs = ramp(nt, vc.outputs["Distance"], [(0.0, (0.91, 0.82, 0.76)), (0.025, (1, 1, 1))])   # sulcos
nz = noise(nt, co, 3.0, 5, 0.55)
col = mixc(nt, 1.0, mixc(nt, 0.55, (0.80, 0.56, 0.43), pm, "MULTIPLY"), crs, "MULTIPLY"); col = mixc(nt, 0.10, col, nz.outputs["Color"], "OVERLAY")
b = P(nt, **{"Roughness": 0.46, "Subsurface Weight": 0.55, "Subsurface Radius": (1.0, 0.45, 0.28), "Subsurface Scale": 0.35, "Coat Weight": 0.12, "Coat Roughness": 0.3})
finish(nt, out, b, col, math_(nt, "ADD", vp.outputs["Distance"], math_(nt, "MULTIPLY", vc.outputs["Distance"], 2.5)), 0.30, 0.02)
cells_mat("gordura", (0.98, 0.88, 0.56), (0.86, 0.70, 0.42), (0.97, 0.87, 0.58), 1.0, 1.0, 5)
cells_mat("epiderme", (0.93, 0.80, 0.66), (0.72, 0.55, 0.45), (0.55, 0.40, 0.48), 1.0, 1.0, 26)
m, nt, out = node_mat("derme"); co, rv = rest(nt, (0.35, 1.0, 2.6))                       # colágeno: fibras deitadas, onduladas e suaves
nf = noise(nt, co, 3.0, 8, 0.62); nf2 = noise(nt, rest(nt, (1, 1, 1))[0], 9.0, 4, 0.5)
col = ramp(nt, nf.outputs["Fac"], [(0.30, (0.88, 0.60, 0.58)), (0.50, (0.95, 0.71, 0.68)), (0.70, (0.90, 0.63, 0.61))])
col = mixc(nt, 0.10, col, nf2.outputs["Color"], "OVERLAY")
vn = voro(nt, rest(nt, (1, 1, 1))[0], 14.0); nuc = ramp(nt, vn.outputs["Distance"], [(0.0, (0.70, 0.46, 0.58)), (0.045, (1, 1, 1))]); col = mixc(nt, 0.55, col, nuc, "MULTIPLY")
b = P(nt, **{"Roughness": 0.45, "Subsurface Weight": 0.4, "Subsurface Radius": (1.0, 0.45, 0.35), "Subsurface Scale": 0.15, "Coat Weight": 0.15})
finish(nt, out, b, col, nf.outputs["Fac"], 0.2, 0.02)
# músculo eretor: rosa-avermelhado fibroso, estrias ao longo da faixa (atributo 'u' = 0..1 ao longo, 'v' = volta)
m, nt, out = node_mat("musculo")
au = nt.nodes.new("ShaderNodeAttribute"); au.attribute_name = "uv2"
sx = sep(nt, au.outputs["Vector"])
wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Y"; wv.inputs["Scale"].default_value = 9.0; wv.inputs["Distortion"].default_value = 1.6; wv.inputs["Detail"].default_value = 3
nt.links.new(au.outputs["Vector"], wv.inputs["Vector"])
col = ramp(nt, wv.outputs["Fac"], [(0.0, (0.62, 0.13, 0.14)), (0.5, (0.80, 0.27, 0.27)), (1.0, (0.68, 0.17, 0.18))])
b = P(nt, **{"Roughness": 0.32, "Subsurface Weight": 0.45, "Subsurface Radius": (1.0, 0.3, 0.25), "Subsurface Scale": 0.08, "Coat Weight": 0.45, "Coat Roughness": 0.18})
nt.links.new(value(nt, "tensao", 0.0), b.inputs["Emission Strength"]); b.inputs["Emission Color"].default_value = (*L3((1.0, 0.45, 0.4)), 1)
finish(nt, out, b, col, wv.outputs["Fac"], 0.35, 0.01)
simple("bainha", (0.96, 0.86, 0.76), 0.4, 0.45, (1, 0.7, 0.5), 0.3, 0.06, 30)
m, nt, out = node_mat("fio")                                                # queratina com brilho direcional
b = P(nt, **{"Base Color": (*L3((0.16, 0.10, 0.07)), 1), "Roughness": 0.28, "Anisotropic": 0.7, "Coat Weight": 0.3, "Specular IOR Level": 0.6})
nt.links.new(b.outputs[0], out.inputs[0])
simple("nervo", (0.88, 0.78, 0.42), 0.62, 0.3, (1, 0.9, 0.5), 0.05, 0.05, 40)
simple("nora", (1.0, 0.85, 0.4), 0.3, 0.0, (1, 1, 1), 0.0, 0.01, 50, emit=((1.0, 0.82, 0.35), 6.0))
m, nt, out = node_mat("ar")                                                  # camada de ar: azulada, translúcida, leve
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*L3((0.62, 0.80, 1.0)), 1)
em.inputs[1].default_value = 0.8; mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(value(nt, "ar_alfa", 0.0), mx.inputs[0])
nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])

# ---------------------------------------------------------------- pelos (sítios) e contração
def sst(a, b, x): u = np.clip((x - a) / (b - a), 0.0, 1.0); return u * u * (3 - 2 * u)
def s1(a, b, x): u = min(1.0, max(0.0, (x - a) / (b - a))); return u * u * (3 - 2 * u)
RS = random.Random(23)
SITES = [dict(p=Vector((0.0, 0.0)), plane=True, main=True, t0=0.0)]                        # central (no corte)
for x in (-3.4, 3.1):                                                                       # vizinhos no corte
    SITES.append(dict(p=Vector((x, 0.0)), plane=True, main=False))
while len(SITES) < 30:                                                                      # pelos da superfície (atrás e nas abas)
    q = Vector((RS.uniform(-XB + 0.4, XB - 0.4), RS.uniform(-YF + 0.4, YB - 0.4)))
    if abs(q.y) < 0.55 and abs(q.x) < 4.5: continue                                      # a faixa do corte fica limpa
    if all((q - s['p']).length > 0.95 for s in SITES): SITES.append(dict(p=q, plane=False, main=False))
for s in SITES:
    s['az'] = 0.0 if s['plane'] else RS.uniform(-0.35, 0.35)                                # direção em que o fio deita (≈ +x)
    s['len'] = HAIR_L * (1.0 if s['main'] else RS.uniform(0.75, 1.15))
    d = s['p'].length                                                                        # onda: começa no central, corre para fora
    s['tw'] = 29.6 + 0.55 * d + RS.uniform(0.0, 0.25); s['d0'] = RS.uniform(-0.15, 0.25)
def contr(s, t):
    """contração 0..1 do músculo deste pelo no tempo t (s de vídeo)."""
    if s['main']: return s1(15.73, 19.05, t)                                         # o pelo do corte ainda não disparou: dispara na explicação
    return 0.6 * s1(2.95 + s['d0'], 4.00 + s['d0'], t) + 0.4 * s1(s['tw'], s['tw'] + 1.6, t)
def dome(s, t):
    """altura da cúpula (atrasada: a pele primeiro é repuxada, depois sobe)."""
    if s['main']: return s1(17.2, 22.76, t)
    return 0.6 * s1(3.10 + s['d0'], 4.20 + s['d0'], t) + 0.4 * s1(s['tw'] + 0.4, s['tw'] + 2.0, t)
def pull(s, t):
    """repuxo antes da cúpula (a pele afunda um pouco em volta do poro e depois sobe)."""
    if s['main']: return math.sin(math.pi * s1(15.9, 18.6, t))
    return math.sin(math.pi * s1(s['tw'], s['tw'] + 1.2, t)) + math.sin(math.pi * s1(2.9 + s['d0'], 3.8 + s['d0'], t))
def fol_geo(s, c, pz=0.0):
    """folículo no plano xz: base, direção (do fundo para o poro), poro, ponto do músculo F. c = contração.
    O poro fica preso na pele (pivô); o músculo puxa o folículo por baixo e o fio fica quase em pé."""
    ang = math.radians(E_ANG0 + (E_ANG1 - E_ANG0) * c)
    dv = Vector((math.cos(ang), math.sin(ang))); pore = Vector((s['p'].x, pz)); base = pore - F_LEN * dv
    return base, dv, pore, pore - 0.55 * F_LEN * dv
# o poro se desloca com a rotação (pivô na base): a pele em volta acompanha (campo de deslocamento)
def disp_field(X, Y, Z, t):
    """deslocamento (dx, dz) da pele/derme nos pontos (X, Y, Z) no tempo t."""
    DX = np.zeros_like(X); DZ = np.zeros_like(X)
    for s in SITES:
        c = contr(s, t); h = dome(s, t); pu = pull(s, t)
        if c < 1e-4 and h < 1e-4 and pu < 1e-4: continue
        r2 = (X - s['p'].x) ** 2 + (Y - s['p'].y) ** 2
        DZ += 0.36 * h * np.exp(-r2 / 0.55 ** 2) * np.exp(np.minimum(Z, 0.0) / 0.9) - 0.035 * pu * np.exp(-r2 / 0.30 ** 2) * np.exp(np.minimum(Z, 0.0) / 0.4)
    return DX, DZ

# ---------------------------------------------------------------- malhas da pele (grades com atributo 'rest' para as texturas)
def grid_block(name, x0, x1, y0, y1, nx, ny, nz, face):
    """bloco: topo (superfície), face do corte (y = y0 ou x = ...), lados. Devolve objeto e arrays de vértices em repouso."""
    xs = np.linspace(x0, x1, nx); ys = np.linspace(y0, y1, ny)
    V = []; F = []; MI = []
    # topo
    for y in ys:
        for x in xs: V.append((x, y, 0.0))
    T = lambda j, i: j * nx + i
    for j in range(ny - 1):
        for i in range(nx - 1): F.append((T(j, i), T(j, i + 1), T(j + 1, i + 1), T(j + 1, i))); MI.append(0)
    # face do corte em y = y0 (bloco de trás) : linhas em z (epiderme fina em cima, derme embaixo)
    zs = list(np.linspace(0.0, -E_T, 4)) + list(np.linspace(-E_T, -DB, nz))[1:] + list(np.linspace(-DB, -DF, 6))[1:]
    def face_y(yc, rev):
        o = len(V)
        for z in zs:
            for x in xs: V.append((x, yc, z))
        for k in range(len(zs) - 1):
            for i in range(nx - 1):
                q = (o + k * nx + i, o + k * nx + i + 1, o + (k + 1) * nx + i + 1, o + (k + 1) * nx + i)
                F.append(q[::-1] if rev else q); MI.append(1 if zs[k + 1] >= -E_T - 1e-6 else (2 if zs[k + 1] >= -DB - 1e-6 else 3))
        return o
    def face_x(xc, rev):
        o = len(V)
        for z in zs:
            for y in ys: V.append((xc, y, z))
        for k in range(len(zs) - 1):
            for j in range(ny - 1):
                q = (o + k * ny + j, o + k * ny + j + 1, o + (k + 1) * ny + j + 1, o + (k + 1) * ny + j)
                F.append(q[::-1] if rev else q); MI.append(1 if zs[k + 1] >= -E_T - 1e-6 else (2 if zs[k + 1] >= -DB - 1e-6 else 3))
        return o
    fy0 = face_y(y0, False); fy1 = face_y(y1, True); fx0 = face_x(x0, True); fx1 = face_x(x1, False)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    for mt in ("pele_topo", "epiderme", "derme", "gordura"): me.materials.append(bpy.data.materials[mt])
    me.polygons.foreach_set("material_index", MI); me.shade_smooth()
    at = me.attributes.new("rest", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", np.array(V, np.float32).ravel())
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob)
    R = np.array(V, np.float64)
    # quais vértices pertencem a faces de corte (z abaixo da superfície): todos menos o topo seguem o campo com o fator de profundidade
    return ob, R, dict(nx=nx, ny=ny, ntop=nx * ny, zs=zs, fy0=fy0)
BACK, R_BACK, I_BACK = grid_block("pele_tras", -XB, XB, 0.0, YB, 241, 121, 26, "y")
FL_L, R_FLL, I_FLL = grid_block("aba_esq", -XB, 0.0, -YF, 0.0, 121, 65, 22, "x")
FL_R, R_FLR, I_FLR = grid_block("aba_dir", 0.0, XB, -YF, 0.0, 121, 65, 22, "x")
# fundo do corte: músculo da camada de baixo (fáscia avermelhada) onde a gordura apoia; aparece entre as abas quando a cunha abre
m, nt, out = node_mat("fascia"); co, rv = rest(nt, (0.4, 3.0, 1.0))
nf = noise(nt, co, 2.5, 8, 0.6); col = ramp(nt, nf.outputs["Fac"], [(0.3, (0.60, 0.24, 0.23)), (0.5, (0.74, 0.34, 0.31)), (0.7, (0.64, 0.27, 0.26))])
b = P(nt, **{"Roughness": 0.35, "Subsurface Weight": 0.4, "Subsurface Radius": (1.0, 0.35, 0.3), "Subsurface Scale": 0.05, "Coat Weight": 0.35})
finish(nt, out, b, col, nf.outputs["Fac"], 0.3, 0.03)
_V = [(-14, -14, -DF - 0.002), (14, -14, -DF - 0.002), (14, YB, -DF - 0.002), (-14, YB, -DF - 0.002)]
FLOOR = mesh_obj("fundo_fascia", _V, [(0, 1, 2, 3)], "fascia", smooth=False)
_a = FLOOR.data.attributes.new("rest", "FLOAT_VECTOR", "POINT"); _a.data.foreach_set("vector", np.array(_V, np.float32).ravel())
for ob, hx in ((FL_L, -XB), (FL_R, XB)):                                          # pivô da porta na borda de fora, na frente
    ob['hinge'] = (hx, 0.0)
def surf_z(R):
    """superfície em repouso: leve relevo + covinha do poro de cada pelo."""
    z = 0.006 * np.sin(R[:, 0] * 3.1 + 0.4) * np.sin(R[:, 1] * 2.3)
    for s in SITES:
        r2 = (R[:, 0] - s['p'].x) ** 2 + (R[:, 1] - s['p'].y) ** 2; z -= 0.035 * np.exp(-r2 / 0.07 ** 2)
    return z
def pose_block(ob, R, I, t, rot=None, hinge=None):
    X, Y, Z = R[:, 0].copy(), R[:, 1].copy(), R[:, 2].copy()
    top = np.zeros(len(R), bool); top[:I['ntop']] = True
    sz = surf_z(R)
    Z = np.where(top, sz, Z + np.where(Z > -E_T - 1e-6, sz * (1 + Z / E_T * 0.0), sz * np.exp(Z / 0.3)))   # face do corte: a borda de cima segue a superfície
    DXf, DZf = disp_field(X, Y, Z, t)
    P_ = np.stack([X + DXf, Y, Z + DZf], 1)
    if hinge is not None:
        P_[:, 0] -= hinge[0]; P_[:, 1] -= hinge[1]; ob.location = (hinge[0], hinge[1], 0.0); ob.rotation_euler = (0, 0, rot or 0.0)
    ob.data.vertices.foreach_set('co', P_.astype(np.float32).ravel()); ob.data.update()
    return P_
def flap_open(t): return s1(4.55, 6.10, t)                                       # as abas abrem antes de a lente chegar (até 62°)
FLAP_MAX = math.radians(62)

# ---------------------------------------------------------------- folículo, fio, músculo, nervo (metade na frente do plano y = 0)
def half_tube(path, radii, n=10, y0=-0.002, uv=True, sy=1.0):
    """meio tubo deitado no plano y = y0, a metade virada para a câmera (y < y0). path: lista de Vector 3D (y = 0)."""
    V = []; F = []; UV = []
    L_ = [0.0]
    for i in range(1, len(path)): L_.append(L_[-1] + (path[i] - path[i - 1]).length)
    for i, p in enumerate(path):
        tg = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        nrm = Vector((-tg.z, 0, tg.x)).normalized(); r = radii[i]
        for k in range(n + 1):
            th = math.pi * k / n                                                          # 0..π: de um lado ao outro passando pela frente (-y)
            q = p + nrm * (r * math.cos(th)) + Vector((0, -r * sy * math.sin(th), 0)); q.y += y0
            V.append(tuple(q)); UV.append((L_[i] / max(L_[-1], 1e-6), k / n, 0.0))
    for i in range(len(path) - 1):
        for k in range(n):
            a = i * (n + 1) + k; F.append((a, a + n + 1, a + n + 2, a + 1))
    F.append(tuple(range(n + 1)))                                                       # tampa do começo (achatada no plano)
    o = (len(path) - 1) * (n + 1); F.append(tuple(range(o, o + n + 1))[::-1])
    return V, F, UV
def set_mesh(ob, V, F, UV=None):
    me = ob.data; me.clear_geometry(); me.from_pydata(V, [], F); me.update(); me.shade_smooth()
    if UV is not None:
        at = me.attributes.get("uv2") or me.attributes.new("uv2", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", np.array(UV, np.float32).ravel())
def new_ob(name, mat):
    me = bpy.data.meshes.new(name); me.materials.append(bpy.data.materials[mat]); ob = bpy.data.objects.new(name, me); COL.objects.link(ob); return ob
def bez(a, b, c, d, n):
    return [a * (1 - u) ** 3 + b * 3 * u * (1 - u) ** 2 + c * 3 * u * u * (1 - u) + d * u ** 3 for u in np.linspace(0, 1, n)]
PLANE = [s for s in SITES if s['plane']]
OBJ = {}
for k, s in enumerate(PLANE):
    OBJ[k] = dict(fol=new_ob('foliculo%d' % k, 'bainha'), hair_in=new_ob('fio_dentro%d' % k, 'fio'), mus=new_ob('musculo%d' % k, 'musculo'))
HAIRS = {k: new_ob('fio%02d' % k, 'fio') for k in range(len(SITES))}                  # fio por cima da pele (redondo inteiro)
NERVE = new_ob('nervo', 'nervo')
def v3(p2, y=0.0): return Vector((p2.x, y, p2.y))
def E_of(s): return Vector((s['p'].x + 0.85, -0.20))                                  # inserção de cima: derme logo abaixo da epiderme, do lado obtuso (embaixo do fio deitado)
def pose_plane(t):
    out = {}
    for k, s in enumerate(PLANE):
        c = contr(s, t)
        _, DZp = disp_field(np.array([s['p'].x]), np.array([0.0]), np.array([0.0]), t)
        pz = float(DZp[0]) + float(surf_z(np.array([[s['p'].x, 0.0, 0.0]]))[0])
        base, dv, pore, F = fol_geo(s, c, pz)
        # bainha do folículo: do fundo (bulbo mais largo) até a superfície
        path = [v3(base + dv * (F_LEN * u)) for u in np.linspace(-0.08, 1.0, 22)]
        rad = [R_FOL * (1.25 if u < 0.12 else 1.0) for u in np.linspace(-0.08, 1.0, 22)]
        V, Fc, _ = half_tube(path, rad, 12, -0.001, sy=0.2); set_mesh(OBJ[k]['fol'], V, Fc)       # bainha aberta pelo corte: relevo baixo
        path = [v3(base + dv * (F_LEN * u)) for u in np.linspace(0.06, 1.0, 16)]
        V, Fc, _ = half_tube(path, [R_HAIR] * 16, 8, -0.002)                                 # o fio à mostra dentro da bainha aberta (sobressai 0,036 > 0,022)
        set_mesh(OBJ[k]['hair_in'], V, Fc)
        # músculo: da bainha (lado esquerdo do folículo) até a derme superior; encurta e engrossa (volume ~ constante, exagerado)
        nr = Vector((dv.y, -dv.x))                                                            # lado de baixo/direito (obtuso)
        A = F + nr * (R_FOL * 0.92); Bp = E_of(s) + Vector((0, pz))
        g0 = fol_geo(s, 0, pz); L0 = ((g0[3] + Vector((g0[1].y, -g0[1].x)) * R_FOL * 0.92) - Bp).length; Lc = (A - Bp).length
        thick = (L0 / max(Lc, 1e-6)) ** 0.95
        mid = (A + Bp) / 2 + Vector((0.0, -0.06)) * (1 - 0.6 * c)                              # repouso levemente arqueado; tenso fica reto
        pts = bez(v3(A), v3(A.lerp(mid, 0.66)), v3(Bp.lerp(mid, 0.66)), v3(Bp), 26)
        us = np.linspace(0, 1, 26); prof = np.clip(np.sin(np.pi * us) ** 0.5, 0.55, 1.0)
        V, Fc, UV = half_tube(pts, list(RM0 * thick * prof * (0.8 if not s['main'] else 1.0)), 14, -0.003)
        set_mesh(OBJ[k]['mus'], V, Fc, UV)
        out[k] = dict(base=base, dv=dv, pore=pore, F=F, A=A, B=Bp, c=c, Lc=Lc, L0=L0)
    return out
def pose_hairs(t, plane_info):
    for k, s in enumerate(SITES):
        c = contr(s, t)
        if s['plane']:
            kk = PLANE.index(s); pore = plane_info[kk]['pore']; dv = plane_info[kk]['dv']; p0 = Vector((pore.x, 0.0, pore.y)); d3 = Vector((dv.x, 0.0, dv.y))
        else:
            ang = math.radians(E_ANG0 + (E_ANG1 - E_ANG0) * c); az = s['az']
            d3 = Vector((math.cos(ang) * math.cos(az), math.cos(ang) * math.sin(az), math.sin(ang)))
            X = np.array([s['p'].x]); Y = np.array([s['p'].y]); DXp, DZp = disp_field(X, Y, np.array([0.0]), t)
            p0 = Vector((s['p'].x, s['p'].y, DZp[0] + surf_z(np.array([[s['p'].x, s['p'].y, 0.0]]))[0]))
        # fio levemente curvo (afina para a ponta), começa 0,04 mm abaixo do poro (sai do canal, sem furar pele nova)
        L_ = s['len']; n = 18; pts = []
        side = Vector((0, 0, 1)).cross(d3).normalized() if abs(d3.z) < 0.99 else Vector((1, 0, 0))
        bendv = d3.cross(side).normalized()
        for u in np.linspace(0, 1, n): pts.append(p0 - d3 * 0.04 + d3 * (L_ * u) + bendv * (0.18 * L_ * u * u) * (1 - 0.6 * c))
        if not s['plane'] and s['p'].y < 0:                                                  # pelo de uma aba: gira junto com a porta
            hx = -XB if s['p'].x < 0 else XB; th = FLAP_MAX * flap_open(t) * (-1 if s['p'].x < 0 else 1)
            Rz = Matrix.Rotation(th, 3, 'Z'); hv = Vector((hx, 0, 0)); pts = [hv + Rz @ (p - hv) for p in pts]
        V, Fc = tube_mesh([pts], [[R_HAIR * (1 - 0.65 * u) for u in np.linspace(0, 1, n)]], 8)
        set_mesh(HAIRS[k], V, Fc)
def pose_nerve(t, plane_info):
    i0 = plane_info[0]; A, B = i0['A'], i0['B']; mid = A.lerp(B, 0.55)
    tg = (B - A).normalized(); nrm_dn = Vector((tg.y, -tg.x))                                # lado de baixo do músculo
    rr = RM0 * ((i0['L0'] / max(i0['Lc'], 1e-6)) ** 0.95) * 1.0
    tip = mid + nrm_dn * (rr + 0.028)                                                         # encosta: bulbo do nervo a 0,005 mm da superfície do músculo
    start = Vector((1.9, -DB + 0.05))
    pts = bez(v3(start), v3(start + Vector((-0.4, 0.9))), v3(tip + nrm_dn * 0.8 + Vector((0.5, 0))), v3(tip), 30)
    rad = [0.034 + 0.01 * (1 - u) for u in np.linspace(0, 1, 30)]; rad[-1] = 0.022; rad[-2] = 0.03
    V, Fc, _ = half_tube(pts, rad, 10, -0.002); set_mesh(NERVE, V, Fc)
    return tip, nrm_dn, mid, rr
# partículas de noradrenalina: saem do bulbo do nervo, viajam em arco curto e somem grudadas na superfície do músculo
RN = random.Random(5); NORA = []
pm_ = bpy.data.meshes.new('nora'); bm_ = bmesh.new(); bmesh.ops.create_icosphere(bm_, subdivisions=2, radius=1.0); bm_.to_mesh(pm_); bm_.free()
pm_.materials.append(bpy.data.materials['nora']); pm_.shade_smooth()
for i in range(46):
    ob = bpy.data.objects.new('nora%02d' % i, pm_); COL.objects.link(ob)
    NORA.append(dict(ob=ob, t0=RN.uniform(13.30, 14.90), dur=RN.uniform(0.45, 0.8), off=RN.uniform(-0.22, 0.22), r=RN.uniform(0.010, 0.017), ph=RN.uniform(0, 6.28)))
def pose_nora(t, tip, nrm_dn, mid, rr):
    tg = Vector((-nrm_dn.y, nrm_dn.x))
    for N_ in NORA:
        u = (t - N_['t0']) / N_['dur']
        if u <= 0 or u >= 1.25: N_['ob'].hide_render = True; N_['ob'].location = (0, -50, 0); continue
        N_['ob'].hide_render = False
        uu = min(1.0, u); e = 1 - (1 - uu) ** 2.2                                           # sai rápido e freia ao grudar
        tgt = mid + tg * N_['off']; surf = tgt + nrm_dn * (rr + N_['r'] * 1.05)              # ponto na superfície do músculo (grudada, sem entrar)
        p = (v3(tip)).lerp(v3(surf), e) + Vector((0, -0.01 - 0.02 * math.sin(math.pi * uu), 0)) + v3(nrm_dn) * (0.05 * math.sin(math.pi * uu))
        sc_ = N_['r'] * (1.0 if u < 1.0 else max(0.0, 1 - (u - 1.0) / 0.25))               # some ali (encolhe na superfície)
        N_['ob'].location = p; N_['ob'].scale = (sc_, sc_, sc_)
# camada de ar: lençol translúcido acima da pele que sobe entre os fios e escapa (não prende nada)
AIR = new_ob('camada_ar', 'ar')
def pose_air(t):
    a = s1(23.6, 24.6, t) * (1 - s1(26.4, 28.6, t)); rise = s1(24.0, 28.6, t)
    bpy.data.materials['ar'].node_tree.nodes['ar_alfa'].outputs[0].default_value = 0.30 * a
    nx, ny = 60, 40; xs = np.linspace(-4.5, 4.5, nx); ys = np.linspace(-0.2, 4.5, ny); V = []; F = []
    for y in ys:
        for x in xs: V.append((x, y, 0.55 + 1.6 * rise + 0.12 * math.sin(x * 1.3 + t * 2.0) * math.cos(y * 1.1 + t)))
    for j in range(ny - 1):
        for i in range(nx - 1): F.append((j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i))
    set_mesh(AIR, V, F); AIR.hide_render = a < 0.01
# ---------------------------------------------------------------- estado
def state_pele(t):
    th = FLAP_MAX * flap_open(t)
    pose_block(BACK, R_BACK, I_BACK, t)
    pose_block(FL_L, R_FLL, I_FLL, t, rot=-th, hinge=FL_L['hinge']); pose_block(FL_R, R_FLR, I_FLR, t, rot=th, hinge=FL_R['hinge'])
    info = pose_plane(t); pose_hairs(t, info); tip, nd, mid, rr = pose_nerve(t, info); pose_nora(t, tip, nd, mid, rr); pose_air(t)
    vis = th > math.radians(9)                                                        # o interior só aparece com as abas já afastadas (fechadas, ele estaria dentro delas)
    for k in OBJ:
        for o in OBJ[k].values(): o.hide_render = not vis
    NERVE.hide_render = not vis
    tens = bpy.data.materials['musculo'].node_tree.nodes['tensao'].outputs[0]; tens.default_value = 0.25 * s1(15.6, 17.5, t) * (1 - s1(22.0, 24.0, t))
    return info
