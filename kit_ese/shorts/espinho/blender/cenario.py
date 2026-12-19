# Espinho · CENÁRIO E OBJETOS modelados no Blender (o personagem continua o do kit).
#   blender -b -P shorts/espinho/blender/cenario.py -- q11     →  public/models/cena_q11.glb
# Tudo é montado em coordenadas do three.js (x direita, y cima, z para a câmera, metros) dentro de um objeto RAIZ girado 90° em X;
# o exportador glTF (Y para cima) devolve exatamente essas coordenadas. Números da esquina iguais aos de layout.ts.
import bpy, bmesh, math, os, sys, random
from mathutils import Matrix, Vector

SHOTS = {  # igual a layout.ts (SHOTS)
    "q11": dict(secX=10.98, secZ=-28.2, car=(-3.2, 4.85, "vermelho"), car2=(-3.05, -2.3, "verde", 0), white=(-12, -1.6, math.pi / 2), pole=(-5.46, 3.56), extra=False, poleYaw=0.55),
    # calibração de 60 s: uma cidade só (a esquina do 11 s), sem carros (os carros são GLBs separados e se movem no three.js)
    "cidade": dict(secX=10.98, secZ=-28.2, pole=(-5.46, 3.56), extra=True, caida=True, poleYaw=0.45, blitz=(0.35, -0.8)),
    "q08": dict(secX=13.8, secZ=-37.2, car=(-3.05, -2.54, "verde"), car2=(-10.5, -4.2, "branco", math.pi / 2), taxi=(-8.2, 2.4, -math.pi / 2 + 0.55), pole=(-5.6, 2.28), extra=True, poleYaw=0.35, blitz=(0.35, -0.8)),
}
ID = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "q11"
S = SHOTS.get(ID, SHOTS["q11"])
HERE = os.path.dirname(os.path.abspath(__file__)); PUB = os.path.normpath(os.path.join(HERE, "..", "..", "..", "public"))
TEX = os.path.join(PUB, "tex"); OUT = os.path.join(PUB, "models"); os.makedirs(OUT, exist_ok=True)
CURB, ROAD_X, ROAD_C = 0.15, 4.6, (-6.0, 2.0)
OFF_X, OFF_Z = S["secX"] - 14, S["secZ"] + 43.5
ROAD_A = (-41 + OFF_Z, -32 + OFF_Z)
rnd = random.Random(7)

bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------- materiais (Principled → glTF) ----------------
MATS = {}
def img(name, data=False):
    p = os.path.join(TEX, name); i = bpy.data.images.load(p, check_existing=True)
    if data: i.colorspace_settings.name = "Non-Color"
    return i
def mat(name, color=(0.8, 0.8, 0.8), rough=0.6, metal=0.0, col=None, nor=None, nor_k=1.0, emit=None, emit_k=1.0, coat=0.0, uv=1.0, pbr=None, tint=True):
    """uv = tamanho (m) de uma repetição da textura na projeção de caixa; uv=None: UV próprio da peça (placa com texto)
    pbr = textura PBR 2k da Poly Haven (public/tex/ph2k, baixar_texturas.py): cor, normal e rugosidade de verdade;
          tint=True multiplica a versão sem cor (_alb) pela cor do material (paredes pintadas, asfalto, calçada); tint=False usa a cor da foto"""
    if name in MATS: return name
    if pbr:
        col = col or (f"ph2k/{pbr}_alb_2k.jpg" if tint else f"ph2k/{pbr}_diff_2k.jpg"); nor = f"ph2k/{pbr}_nor_gl_2k.jpg"
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.05
    if col:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(col)
        if pbr and tint:   # cor do material × textura sem cor (o glTF leva como baseColorFactor × baseColorTexture)
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
            mx.inputs[7].default_value = (*color, 1); nt.links.new(t.outputs["Color"], mx.inputs[6]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        else: nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if pbr:
        r = nt.nodes.new("ShaderNodeTexImage"); r.image = img(f"ph2k/{pbr}_rough_2k.jpg", True); nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    if nor:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(nor, True); n = nt.nodes.new("ShaderNodeNormalMap"); n.inputs["Strength"].default_value = nor_k
        nt.links.new(t.outputs["Color"], n.inputs["Color"]); nt.links.new(n.outputs["Normal"], b.inputs["Normal"])
    if emit:
        b.inputs["Emission Strength"].default_value = emit_k
        if emit == "tex" and col: nt.links.new([n for n in nt.nodes if n.type == "TEX_IMAGE"][0].outputs["Color"], b.inputs["Emission Color"])
        else: b.inputs["Emission Color"].default_value = (*emit, 1)
    MATS[name] = dict(m=m, uv=uv, bm=bmesh.new(), smooth=False)
    return name
def hexc(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))

# ---------------- primitivas (vértices já em coordenadas three) ----------------
def M4(p=(0, 0, 0), r=(0, 0, 0), s=(1, 1, 1)):
    return Matrix.Translation(Vector(p)) @ Matrix.Rotation(r[1], 4, "Y") @ Matrix.Rotation(r[0], 4, "X") @ Matrix.Rotation(r[2], 4, "Z") @ Matrix.Diagonal((*s, 1))
STACK = [Matrix.Identity(4)]
RXU = Matrix.Rotation(-math.pi / 2, 4, "X")   # eixo z do bmesh → +y
CUTS = {}   # material da pintura → matrizes dos cortadores das caixas de roda
class at:
    def __init__(s, p=(0, 0, 0), r=(0, 0, 0), sc=(1, 1, 1)): s.m = M4(p, r, sc)
    def __enter__(s): STACK.append(STACK[-1] @ s.m)
    def __exit__(s, *a): STACK.pop()
def _put(mname, build, smooth=None):
    """roda build(bm_tmp) num bmesh novo, aplica a matriz da pilha e junta no bmesh do material"""
    t = bmesh.new(); build(t); t.transform(STACK[-1])
    if smooth is not None:
        for f in t.faces: f.smooth = smooth(f)
    me = bpy.data.meshes.new("t"); t.to_mesh(me); t.free(); MATS[mname]["bm"].from_mesh(me); bpy.data.meshes.remove(me)
def box(mn, w, h, d, p=(0, 0, 0), r=(0, 0, 0), bev=0.0):
    def b(t):
        bmesh.ops.create_cube(t, size=1.0, matrix=M4(p, r, (w, h, d)))
        if bev > 0: bmesh.ops.bevel(t, geom=list(t.edges), offset=min(bev, w / 2.2, h / 2.2, d / 2.2), segments=2, affect="EDGES", profile=0.5)
    _put(mn, b)
def cyl(mn, r, h, p=(0, 0, 0), rot=(0, 0, 0), n=16, r2=None, caps=True):
    def b(t):
        # cilindro em pé (eixo y, raio de baixo r, de cima r2); rot gira depois: (0, 0, pi/2) = eixo x
        bmesh.ops.create_cone(t, cap_ends=caps, cap_tris=False, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h, matrix=M4(p, rot) @ RXU)
    _put(mn, b, lambda f: len(f.verts) == 4)
def ball(mn, r, p=(0, 0, 0), s=(1, 1, 1), sub=2, noise=0.0, seed=1):
    def b(t):
        bmesh.ops.create_icosphere(t, subdivisions=sub, radius=r)
        if noise:
            rr = random.Random(seed)
            for v in t.verts: k = 1 + noise * (math.sin(v.co.x * 9 + seed) * math.sin(v.co.y * 7) * math.sin(v.co.z * 8 + rr.random()) + rr.uniform(-0.4, 0.4)); v.co *= k
        t.transform(M4(p, (0, 0, 0), s))
    _put(mn, b, lambda f: True)
def quad(mn, w, h, p=(0, 0, 0), r=(0, 0, 0), uvr=(0, 0, 1, 1)):
    """placa plana virada para +z com UV próprio (texto)"""
    def b(t):
        uvl = t.loops.layers.uv.new("UVMap")
        vs = [t.verts.new(M4(p, r) @ Vector(c)) for c in ((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0))]
        f = t.faces.new(vs)
        for l, (u, v) in zip(f.loops, ((uvr[0], uvr[1]), (uvr[2], uvr[1]), (uvr[2], uvr[3]), (uvr[0], uvr[3]))): l[uvl].uv = (u, v)
    _put(mn, b)
def poly(mn, pts2, p=(0, 0, 0), r=(0, 0, 0), depth=0.0, uvbox=None):
    """polígono 2D (x, y) virado para +z, com espessura opcional; uvbox=(x0,y0,x1,y1) dá UV 0-1 na frente"""
    def b(t):
        uvl = t.loops.layers.uv.new("UVMap"); m = M4(p, r)
        front = [t.verts.new(m @ Vector((x, y, depth / 2))) for x, y in pts2]; f = t.faces.new(front)
        if uvbox:
            for l in f.loops:
                q = m.inverted() @ l.vert.co; l[uvl].uv = ((q.x - uvbox[0]) / (uvbox[2] - uvbox[0]), (q.y - uvbox[1]) / (uvbox[3] - uvbox[1]))
        if depth > 0:
            back = [t.verts.new(m @ Vector((x, y, -depth / 2))) for x, y in pts2]; t.faces.new(list(reversed(back)))
            for i in range(len(pts2)): j = (i + 1) % len(pts2); t.faces.new((front[i], back[i], back[j], front[j]))
    _put(mn, b)

# ---------------- materiais do cenário ----------------
ASF = mat("asfalto", hexc("#9a9ca3"), rough=0.85, pbr="asphalt_02", uv=4.0)
ASF2 = mat("asfalto_remendo", hexc("#7a7b82"), rough=0.9, pbr="asphalt_02", uv=3.0)
CALC = mat("calcada", hexc("#cfcdcd"), rough=0.8, pbr="concrete_pavement", uv=1.55)
JUNTA = mat("junta", hexc("#6a686d"), rough=0.9)
GUIA = mat("meio_fio", hexc("#d6d4d0"), rough=0.7, pbr="smooth_concrete_floor", uv=1.2)
FAIXA = mat("faixa_branca", hexc("#f4f3ef"), rough=0.6, pbr="asphalt_02", uv=4.0)
AMAR = mat("faixa_amarela", hexc("#e6be32"), rough=0.6)
FERRO = mat("ferro_tampa", hexc("#6c6e75"), rough=0.6, metal=0.25)
TEAL = mat("verde_agua", hexc("#16b5a2"), rough=0.55, pbr="white_plaster_rough_01", uv=2.5)
TEAL2 = mat("verde_agua_lateral", hexc("#2a9fa6"), rough=0.6, pbr="white_plaster_rough_01", uv=2.5)
MARROM = mat("pilastra", hexc("#6e4a3a"), rough=0.6, pbr="concrete_wall_008", uv=1.5)
BRANCO = mat("friso_branco", hexc("#f2efe8"), rough=0.5, pbr="painted_plaster_wall", uv=2.0)
REBOCO = mat("reboco", hexc("#ece5d7"), rough=0.7, pbr="plastered_wall_02", uv=2.5)
PEDRA = mat("base_pedra", rough=0.6, pbr="granite_tile", tint=False, uv=1.2)
VIDRO = mat("vidro_cortina", rough=0.08, metal=0.25, col="espinho/cortina.png", uv=None)
VIDRO_ESC = mat("vidro_escuro", hexc("#2d3a4c"), rough=0.06, metal=0.5)
CAIXILHO = mat("caixilho", hexc("#f6f4ef"), rough=0.4)
METAL = mat("metal_poste", hexc("#c2c6cd"), rough=0.3, metal=0.9, nor="ph2k/metal_plate_nor_gl_2k.jpg", nor_k=0.4, uv=1.0)
METAL_ESC = mat("metal_escuro", hexc("#3f4852"), rough=0.4, metal=0.7)
PRETO = mat("plastico_preto", hexc("#1f2126"), rough=0.5)

def box_uv():
    """UV por projeção de caixa em escala real (m) para os materiais com textura repetida"""
    for k, d in MATS.items():
        if d["uv"] is None: continue
        bm = d["bm"]; uvl = bm.loops.layers.uv.verify(); s = d["uv"]
        for f in bm.faces:
            n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            for l in f.loops:
                c = l.vert.co
                l[uvl].uv = ((c.x / s, c.z / s) if ax == 1 else (c.z / s, c.y / s) if ax == 0 else (c.x / s, c.y / s))

# ================= CHÃO =================
def chao():
    quad(ASF, 400, 400, (0, 0, -100), (-math.pi / 2, 0, 0)); MATS[ASF]["uv"] = 5.0
    # remendos e marcas de pneu
    for _ in range(14):
        x = rnd.uniform(-4, 4); z = rnd.uniform(-60, 25); box(ASF2, rnd.uniform(0.8, 2.6), 0.016, rnd.uniform(0.6, 2.2), (x, 0.008, z), (0, rnd.uniform(-0.3, 0.3), 0))
    for x in (-1.6, 1.6): box(ASF2, 0.5, 0.012, 90, (x, 0.006, -20))
    # quarteirões de calçada: meio-fio contínuo + placas de concreto com junta (só perto da câmera; longe, placa única)
    blocks = [(-60, -ROAD_X, ROAD_C[1], 30), (-60, -ROAD_X, ROAD_A[1], ROAD_C[0]), (ROAD_X, 60, ROAD_A[1], 30), (-60, -ROAD_X, -120, ROAD_A[0]), (ROAD_X, 60, -120, ROAD_A[0])]
    for x0, x1, z0, z1 in blocks:
        w, d = x1 - x0, z1 - z0
        box(JUNTA, w, CURB - 0.01, d, ((x0 + x1) / 2, (CURB - 0.01) / 2, (z0 + z1) / 2))
        # meio-fio de 18 cm nas bordas que dão para a rua
        for side in ("x0", "x1", "z0", "z1"):
            if side == "x1" and x1 == -ROAD_X or side == "x0" and x0 == ROAD_X:
                xx = x1 - 0.09 if side == "x1" else x0 + 0.09; box(GUIA, 0.18, CURB + 0.005, d, (xx, (CURB + 0.005) / 2, (z0 + z1) / 2), bev=0.025)
            if side == "z0" and z0 > -119 or side == "z1" and z1 < 29:
                zz = z0 + 0.09 if side == "z0" else z1 - 0.09; box(GUIA, w, CURB + 0.005, 0.18, ((x0 + x1) / 2, (CURB + 0.005) / 2, zz), bev=0.025)
        near = (-26 < x1 and x0 < 26) and (z1 > -50)
        S_ = 1.55
        if near:
            xa, xb = max(x0, -26) + (0.18 if x1 == -ROAD_X else 0), min(x1, 26) - (0.18 if x1 == -ROAD_X else 0)
            if x0 == ROAD_X: xa = x0 + 0.18
            za, zb = max(z0, -50) + (0.18 if z0 > -119 else 0), z1 - (0.18 if z1 < 29 else 0)
            nx, nz = max(1, round((xb - xa) / S_)), max(1, round((zb - za) / S_)); sx, sz = (xb - xa) / nx, (zb - za) / nz
            for i in range(nx):
                for j in range(nz):
                    h = rnd.uniform(-0.002, 0.002)
                    box(CALC, sx - 0.028, 0.03, sz - 0.028, (xa + sx * (i + 0.5), CURB - 0.015 + h, za + sz * (j + 0.5)), bev=0.004)
            # resto do quarteirão (longe)
            if x0 < -26: box(CALC, -26 - x0, 0.03, d, ((x0 - 26) / 2, CURB - 0.015, (z0 + z1) / 2))
            if x1 > 26: box(CALC, x1 - 26, 0.03, d, ((x1 + 26) / 2, CURB - 0.015, (z0 + z1) / 2))
            if z0 < -50: box(CALC, w, 0.03, -50 - z0, ((x0 + x1) / 2, CURB - 0.015, (z0 - 50) / 2))
        else:
            box(CALC, w, 0.03, d, ((x0 + x1) / 2, CURB - 0.015, (z0 + z1) / 2))
    # faixas de pedestre, faixa amarela tracejada, linha de retenção, bueiros e tampas
    st = lambda x, z, w, d: box(FAIXA, w, 0.02, d, (x, 0.01, z), bev=0.003)
    for i in range(9): st(-3.8 + i * 0.95, ROAD_A[1] + 1.6, 0.5, 2.6)
    for i in range(6): st(-6.4, ROAD_C[0] + 0.9 + i * 1.25, 2.6, 0.55)
    for i in range(9): st(6.4, ROAD_A[0] + 1.2 + i * 0.95, 2.6, 0.5)
    z = 30.0
    while z > -120:
        if z > ROAD_A[1] + 4 or z < ROAD_A[0]: box(AMAR, 0.13, 0.02, 3, (0, 0.01, z))
        z -= 6
    box(FAIXA, 4.4, 0.02, 0.4, (2.3, 0.01, ROAD_A[1] + 3.6))
    for x, z in ((-1.2, 6.5), (1.8, -9), (-0.6, ROAD_A[1] + 6)): cyl(FERRO, 0.34, 0.012, (x, 0.006, z), n=24)
    for z in (8.0, -6.5):
        box(FERRO, 0.4, 0.012, 0.9, (-ROAD_X + 0.25, 0.006, z))
        for k in range(7): box(mat("grade_bueiro", hexc("#2c2d33"), rough=0.8), 0.32, 0.004, 0.05, (-ROAD_X + 0.25, 0.013, z - 0.36 + k * 0.12))

# ================= SECRETARIA =================
def janela(x, y, z, w=1.05, h=1.6, flag=False, face=0.0, fundo=True):
    """janela com caixilho saliente, peitoril e vidro com cortina (face: rotação em y)"""
    with at((x, y, z), (0, face, 0)):
        quad(VIDRO if fundo else mat("vidro_limpo", hexc("#cfe0ee"), rough=0.03, metal=0.2), w, h, (0, 0, 0.0))
        if fundo: box(PRETO, w + 0.04, h + 0.04, 0.02, (0, 0, -0.012))
        for sx in (-1, 1): box(CAIXILHO, 0.08, h + 0.12, 0.1, (sx * (w / 2 + 0.02), 0, 0.03), bev=0.01)
        box(CAIXILHO, w + 0.12, 0.08, 0.1, (0, h / 2 + 0.02, 0.03), bev=0.01); box(CAIXILHO, 0.05, h, 0.05, (0, 0, 0.02)); box(CAIXILHO, w, 0.05, 0.05, (0, h * 0.12, 0.02))
        box(CAIXILHO, w + 0.3, 0.1, 0.22, (0, -h / 2 - 0.06, 0.09), bev=0.02)
        if flag:
            bd = mat("bandeira", rough=0.8, col="espinho/bandeira.png", uv=None)
            quad(bd, 0.62, 0.44, (-0.18, 0.25, 0.08), (0, 0, -0.05)); cyl(METAL, 0.012, 1.2, (-0.5, 0.2, 0.12), (0, 0, -0.3), n=8)
def secretaria():
    W, D, FL, NF, HF = 21.6, 16.0, 3.7, 3, 1.3
    x0, zf = 14 + OFF_X, -43.5 + OFF_Z; cx, zc, H = x0 + W / 2, zf - D / 2, NF * FL + HF
    box(TEAL, W, H, D, (cx, H / 2, zc)); box(TEAL2, 0.04, H - 0.1, D - 0.3, (x0 - 0.02, H / 2, zc))
    box(PEDRA, W + 0.2, 0.75, D + 0.2, (cx, 0.375, zc), bev=0.03)
    nP = 7; bw = (W - 0.7) / (nP - 1)
    for i in range(nP): box(MARROM, 0.55, NF * FL - 0.75, 0.32, (x0 + 0.35 + i * bw, 0.75 + (NF * FL - 0.75) / 2, zf + 0.12), bev=0.03)
    for f in range(1, NF + 1):
        box(BRANCO, W + 0.16, 0.32, 0.42, (cx, f * FL - 0.1, zf + 0.16), bev=0.03); box(BRANCO, 0.42, 0.32, D + 0.16, (x0 - 0.13, f * FL - 0.1, zc), bev=0.03)
    # friso e cornija em degraus
    box(TEAL, W + 0.3, HF, D + 0.3, (cx, NF * FL + HF / 2, zc))
    box(BRANCO, W + 0.7, 0.18, D + 0.7, (cx, NF * FL + 0.09, zc), bev=0.03)
    box(BRANCO, W + 1.0, 0.16, D + 1.0, (cx, H + 0.02, zc), bev=0.03); box(BRANCO, W + 1.3, 0.2, D + 1.3, (cx, H + 0.2, zc), bev=0.05)
    box(BRANCO, W + 0.6, 0.35, 0.25, (cx, H + 0.47, zf + 0.15)); box(BRANCO, 0.25, 0.35, D + 0.6, (x0 - 0.15, H + 0.47, zc))
    fr = mat("friso_letreiro", rough=0.6, col="espinho/friso.png", uv=None); quad(fr, W * 0.62, 0.6, (cx, NF * FL + HF / 2 + 0.02, zf + 0.165))
    # janelas: 2 por vão, 3 andares; no térreo os vãos 2 e 3 são a entrada
    for f in range(NF):
        for b in range(nP - 1):
            if b in (2, 3) and f <= 1: continue
            bx = x0 + 0.35 + bw * (b + 0.5)
            for s in (-1, 1): janela(bx + s * bw * 0.22, f * FL + 1.95, zf + 0.02, flag=(f == 2 and b == 1 and s < 0), fundo=not (ID == "cidade" and f == 1 and b in (4, 5)))
    for f in range(NF):
        for k in range(4): janela(x0 - 0.04, f * FL + 1.95, zf - 2.3 - k * 3.6, face=-math.pi / 2)
    # entrada: portas de vidro escuro, marquise, degraus
    dx = x0 + 0.35 + bw * 3
    box(VIDRO_ESC, 4.2, 2.7, 0.05, (dx, 2.1, zf + 0.0))
    for k in range(5): box(CAIXILHO, 0.07, 2.7, 0.08, (dx - 2.1 + k * 1.05, 2.1, zf + 0.04))
    box(CAIXILHO, 4.3, 0.1, 0.1, (dx, 3.45, zf + 0.04)); box(BRANCO, 5.0, 0.22, 1.5, (dx, 3.6, zf + 0.75), bev=0.04)
    for k in range(3): box(PEDRA, 5.0 - k * 0.3, 0.15, 0.4, (dx, 0.07 + k * 0.15, zf + 1.3 - k * 0.35), bev=0.01)
    # PLACAR GIGANTE sobre a entrada (o número é um quadro próprio, "placar_numero", trocado no three.js; teia e ninho somem quando ele muda)
    px, py, pz = dx, FL + 2.15, zf + 0.42
    verde = mat("placar_moldura", hexc("#1f6e45"), rough=0.35, metal=0.3); box(verde, 6.4, 3.9, 0.45, (px, py, pz - 0.2), bev=0.06)
    box(mat("placar_friso", hexc("#f3d34a"), rough=0.3, metal=0.6), 6.6, 0.12, 0.5, (px, py + 1.98, pz - 0.2), bev=0.02); box(mat("placar_friso", hexc("#f3d34a")), 6.6, 0.12, 0.5, (px, py - 1.98, pz - 0.2), bev=0.02)
    quad(mat("placar_topo", rough=0.4, col="espinho/placar_topo.png", emit="tex", emit_k=0.35, uv=None), 6.0, 1.17, (px, py + 1.15, pz + 0.04))
    box(PRETO, 3.5, 2.6, 0.1, (px, py - 0.55, pz)); quad(mat("placar_numero", rough=0.3, col="espinho/placar_0.png", emit="tex", emit_k=1.2, uv=None), 3.2, 2.4, (px, py - 0.55, pz + 0.06))
    quad(mat("teia", rough=0.8, col="espinho/teia.png", uv=None), 2.0, 2.0, (px - 0.75, py - 0.05, pz + 0.1))
    ninho = mat("ninho", hexc("#7a5a32"), rough=0.95, nor="concrete_wall_008_nor_1k.jpg", uv=0.3)
    ball(ninho, 0.32, (px + 1.5, py + 0.72, pz + 0.18), (1, 0.42, 0.8), sub=3, noise=0.25, seed=5)
    for k in range(3): ball(mat("ninho_ovo", hexc("#cfe3ea"), rough=0.5), 0.07, (px + 1.4 + k * 0.1, py + 0.82, pz + 0.2), sub=2)
    for k in range(4): ball(mat("lampada_placar", hexc("#fff4c8"), rough=0.2, emit=(1, 0.95, 0.75), emit_k=4), 0.07, (px - 2.9 + k * 1.93, py + 1.98, pz + 0.08), sub=1)
    # cobertura: caixas de ar-condicionado e mastro
    for k, (ax, az) in enumerate(((x0 + 4, zc + 2), (x0 + 9, zc - 3), (x0 + 15, zc + 1))): box(mat("ar_cond", hexc("#d9dbdf"), rough=0.4, metal=0.3), 1.6, 1.0, 1.2, (ax, H + 0.8, az), bev=0.05)
    cyl(METAL, 0.04, 4.0, (x0 + 2.5, H + 2.3, zf - 1.5), n=10)

# ================= OUTROS PRÉDIOS =================
def predio(x0, x1, zf, h, d, wall, floors, cols, arch=False, band=None, shops=False, side_cols=4, tijolo=False):
    wm = mat("tijolo", rough=0.8, pbr="red_brick_03", tint=False, uv=1.6) if tijolo else mat("parede_" + wall, hexc(wall), rough=0.75, pbr="white_plaster_rough_01", nor_k=0.7, uv=2.0)
    trim = mat("acabamento_" + wall, hexc("#f2ebe0"), rough=0.5)
    w, cx = x1 - x0, (x0 + x1) / 2
    box(wm, w, h, d, (cx, h / 2, zf - d / 2))
    box(trim, w + 0.9, 0.45, d + 0.9, (cx, h + 0.1, zf - d / 2), bev=0.06)
    if band: box(mat("faixa_" + band, hexc(band), rough=0.5), w + 0.2, 1.2, d + 0.2, (cx, h - 0.75, zf - d / 2))
    fh = (h - (1.4 if band else 0.6)) / floors
    glass = mat("vidro_predio", hexc("#7c97bf"), rough=0.07, metal=0.45)
    def win(x, y, z, face, ww, hh):
        with at((x, y, z), (0, face, 0)):
            if arch:
                pts = [(-ww / 2, -hh / 2), (ww / 2, -hh / 2)] + [(ww / 2 * math.cos(a), hh / 2 - ww / 2 + ww / 2 * math.sin(a)) for a in [i * math.pi / 10 for i in range(11)]]
                poly(trim, [(x_ * 1.18, y_ * 1.08 - 0.02) for x_, y_ in pts], (0, 0, 0.0), depth=0.05); poly(glass, pts, (0, 0, 0.035))
            else:
                box(trim, ww + 0.18, hh + 0.16, 0.05, (0, 0, 0)); box(glass, ww, hh, 0.02, (0, 0, 0.03))
            box(trim, ww + 0.3, 0.08, 0.16, (0, -hh / 2 - 0.08, 0.07))
            if rnd.random() < 0.3: box(mat("cortina_clara", hexc("#efe9df"), rough=0.9), ww * 0.9, hh * 0.45, 0.01, (0, -hh * 0.2, 0.045))
    for f in range(floors):
        y = 0.4 + fh * (f + 0.5)
        box(trim, w + 0.1, 0.12, 0.1, (cx, 0.4 + fh * f, zf + 0.05))
        if shops and f == 0:
            for k in range(cols // 2):
                sx = x0 + w * (k + 0.5) / (cols // 2)
                box(VIDRO_ESC, w / (cols // 2) * 0.7, fh * 0.7, 0.04, (sx, 0.4 + fh * 0.42, zf + 0.02))
                aw = mat("toldo_%d" % (k % 3), hexc(["#c8323a", "#2d6fb0", "#e0a030"][k % 3]), rough=0.7)
                box(aw, w / (cols // 2) * 0.8, 0.08, 1.0, (sx, fh * 0.86, zf + 0.5), (0.35, 0, 0))
            continue
        for k in range(cols): win(x0 + w * (k + 0.5) / cols, y, zf + 0.0, 0, 0.9, fh * 0.6)
        for k in range(side_cols): win(x0 - 0.0, y, zf - d * (k + 0.5) / side_cols, -math.pi / 2, 0.9, fh * 0.6)
def torres():
    L = [(-10, -152, 22, 22, 80, "#c9cdd6"), (68, -234, 16, 16, 66, "#b9c2d4", True), (99, -217, 16, 16, 80, "#d2d4d8"), (140, -280, 18, 14, 95, "#bfc8d6"),
         (30, -280, 20, 18, 110, "#cdd3dc"), (190, -320, 16, 16, 120, "#c4cad4"), (-30, -330, 22, 20, 100, "#9fb3cf"), (240, -360, 20, 20, 130, "#c9ced6")]
    gl = mat("torre_vidro", rough=0.12, metal=0.4, col="espinho/torre_vidro.png", uv=4.0)
    for t in L:
        x, z, w, d, h, c = t[:6]
        box(gl, w, h, d, (x, h / 2, z))
        cm = mat("torre_" + c, hexc(c), rough=0.5, metal=0.2)
        for y in range(0, int(h), 4): box(cm, w + 0.3, 0.45, d + 0.3, (x, y + 0.2, z))
        for k in range(int(w // 3) + 1): box(cm, 0.35, h, 0.3, (x - w / 2 + k * 3, h / 2, z + d / 2 + 0.1))
        box(cm, w + 0.6, 1.5, d + 0.6, (x, h + 0.75, z))
        if len(t) > 6:
            def b(tb):
                bmesh.ops.create_cone(tb, cap_ends=True, segments=4, radius1=w * 0.72, radius2=0.2, depth=16, matrix=M4((x, h + 9.5, z), (0, math.pi / 4, 0)) @ RXU)
            _put(mat("telhado_azul", hexc("#3a5cae"), rough=0.3, metal=0.4), b)

# ================= RUA: poste de PARE, semáforo, luz, árvores, cones, barreira =================
def placa_pare(y, dz=0.06, rz=0.0, ry=0.0, x=0.0, back=False, r=0.4):
    octo = [(r * math.cos(math.pi / 8 + i * math.pi / 4), r * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
    with at((x, y, dz), (0, ry, rz)):
        poly(mat("chapa_placa", hexc("#a7adb5"), rough=0.35, metal=0.8), octo, (0, 0, 0), depth=0.012)
        if not back: poly(mat("pare", rough=0.55, col="espinho/pare.png", uv=None), [(x_ * 0.985, y_ * 0.985) for x_, y_ in octo], (0, 0, 0.0075), uvbox=(-r, -r, r, r))
        box(METAL, 0.16, 0.05, 0.05, (0, r * 0.62, -0.03)); box(METAL, 0.16, 0.05, 0.05, (0, -r * 0.62, -0.03))
def cavalete(x, z, yaw, tipo="pare"):
    """cavalete de rua (pés em A, listrado) com uma placa de PARE ou o cartaz POR FAVOR: as tentativas do chefe em volta dele"""
    y0 = CURB if abs(x) > ROAD_X else 0.0
    lst = mat("barreira", rough=0.5, col="espinho/barreira.png", uv=None)
    with at((x, y0, z), (0, yaw, 0)):
        for sx in (-1, 1):
            for sz in (-1, 1): box(mat("perna_cavalete", hexc("#8d939c"), rough=0.4, metal=0.5), 0.032, 1.2, 0.032, (sx * 0.4, 0.59, sz * 0.1), (sz * 0.16, 0, 0))
        box(lst, 1.0, 0.16, 0.03, (0, 0.95, 0.0))
        if tipo == "pare": placa_pare(1.55, 0.0, r=0.38)
        else:
            box(mat("chapa_placa", hexc("#a7adb5"), rough=0.35, metal=0.8), 1.04, 0.52, 0.02, (0, 1.4, 0.0)); quad(mat("porfavor", rough=0.6, col="espinho/porfavor.png", emit="tex", emit_k=0.1, uv=None), 1.0, 0.48, (0, 1.4, 0.0115))
def poste_pare():
    px, pz = S["pole"]
    with at((px, CURB, pz), (0, S["poleYaw"], 0)):
        cyl(METAL, 0.045, 4.45, (0, 2.225, 0), n=16); ball(METAL, 0.06, (0, 4.47, 0)); cyl(METAL, 0.17, 0.04, (0, 0.02, 0), n=20)
        for a in range(4): cyl(METAL_ESC, 0.012, 0.02, (0.12 * math.cos(a * 1.57), 0.045, 0.12 * math.sin(a * 1.57)), n=6)
        placa_pare(3.55); placa_pare(2.2)
        if S["extra"]: placa_pare(2.95, -0.05, back=True, ry=math.pi); placa_pare(3.9, 0.1, rz=-0.18, x=0.62) if ID != "cidade" else (box(METAL, 0.9, 0.05, 0.05, (0.45, 2.75, 0.02)), placa_pare(2.35, 0.08, rz=-0.32, x=0.95))
        td = mat("todos", rough=0.4, col="espinho/todos.png", emit="tex", emit_k=0.1, uv=None)
        box(mat("chapa_placa", hexc("#a7adb5")), 0.74, 0.19, 0.01, (0, 1.66, 0.055)); quad(td, 0.72, 0.17, (0, 1.66, 0.061))
        # tábua POR FAVOR (madeira com tinta) presa com duas cintas
        pf = mat("porfavor", rough=0.8, col="espinho/porfavor.png", uv=None)
        box(mat("madeira", hexc("#c9a96a"), rough=0.85), 0.97, 0.48, 0.025, (0, 1.25, 0.07), bev=0.006); quad(pf, 0.95, 0.46, (0, 1.25, 0.0835))
        for y in (1.1, 1.4): box(METAL_ESC, 0.11, 0.03, 0.11, (0, y, 0.02))
        if not S["extra"] or S.get("caida"):  # placa PARE caída no chão
            with at((0.1, 0.008, 0.95), (-math.pi / 2, 0, 0.5)): placa_pare(0, 0)
def semaforo(x, z, arm):
    cyl(METAL_ESC, 0.13, 6.6, (x, CURB + 3.3, z), n=16, r2=0.1); cyl(METAL_ESC, 0.25, 0.3, (x, CURB + 0.15, z), n=16)
    cyl(METAL_ESC, 0.07, arm, (x - arm / 2, 6.3, z), (0, 0, math.pi / 2), n=12, r2=0.05)
    cyl(METAL_ESC, 0.025, 2.2, (x - 1.0, 6.9, z), (0, 0, 1.05), n=6)
    def cabeca(hx, hy, hz):
        box(mat("caixa_semaforo", hexc("#2a2d33"), rough=0.4), 0.38, 1.1, 0.32, (hx, hy, hz), bev=0.04)
        box(PRETO, 0.52, 1.24, 0.03, (hx, hy, hz - 0.17), bev=0.01)
        for i, (c, on) in enumerate((("#5a1010", 0), ("#5a4010", 0), ("#40ff80", 1))):
            y = hy + 0.35 - i * 0.35
            if on: ball(mat("luz_verde", hexc("#40ff80"), rough=0.2, emit=(0.25, 1.0, 0.5), emit_k=6), 0.105, (hx, y, hz + 0.16), (1, 1, 0.5))
            else: ball(mat("lente_" + c, hexc(c), rough=0.15), 0.105, (hx, y, hz + 0.16), (1, 1, 0.5))
            box(PRETO, 0.28, 0.025, 0.2, (hx, y + 0.13, hz + 0.24), (0.25, 0, 0))
    for k in (0.45, 0.85): cabeca(x - arm * k, 5.6, z + 0.05)
    cabeca(x - 0.3, 3.2, z + 0.1)
    rua = mat("placa_rua", rough=0.4, col="espinho/rua.png", emit="tex", emit_k=0.1, uv=None)
    box(mat("placa_rua_verso", hexc("#1f7a46"), rough=0.4), 1.62, 0.32, 0.02, (x - arm * 0.65, 6.7, z)); quad(rua, 1.6, 0.3, (x - arm * 0.65, 6.7, z + 0.011))
def poste_luz(x, z, d=-1):
    cyl(METAL, 0.09, 7.5, (x, CURB + 3.75, z), n=14, r2=0.06)
    for i in range(8):
        a = i / 7 * 1.2; cyl(METAL, 0.045, 0.34, (x + d * (math.sin(a) * 0.9), 7.6 + math.cos(a) * 0.3 - 0.3, z), (0, 0, -d * (a + 0.3)), n=8)
    box(mat("luminaria", hexc("#d8dbe0"), rough=0.3, metal=0.5), 0.75, 0.14, 0.34, (x + d * 1.9, 7.45, z), bev=0.04)
def arvore(x, z, s=1.0, seed=1):
    tr = mat("tronco", hexc("#6b4a34"), rough=0.9, nor="concrete_wall_008_nor_1k.jpg", uv=0.6)
    cyl(tr, 0.14 * s, 2.7 * s, (x, CURB + 1.35 * s, z), n=10, r2=0.08 * s)
    cyl(tr, 0.05 * s, 1.0 * s, (x + 0.3 * s, CURB + 2.5 * s, z), (0, 0, -0.7), n=6); cyl(tr, 0.05 * s, 0.9 * s, (x - 0.28 * s, CURB + 2.4 * s, z + 0.1), (0, 0, 0.8), n=6)
    cyl(mat("grade_arvore", hexc("#3b3c40"), rough=0.5, metal=0.6), 0.6, 0.02, (x, CURB + 0.005, z), n=20)
    greens = ["#4f9a3a", "#5fae46", "#3f8a36", "#6cb84c"]
    P = [(0, 3.2, 0, 1.0), (0.75, 2.9, 0.2, 0.8), (-0.65, 3.0, -0.2, 0.85), (0.2, 3.75, -0.25, 0.8), (-0.2, 2.8, 0.6, 0.7), (0.3, 3.0, -0.65, 0.7)]
    for i, (a, b, c, r) in enumerate(P):
        ball(mat("folha_%d" % (i % 4), hexc(greens[(i + seed) % 4]), rough=0.85), r * s, (x + a * s, CURB + b * s, z + c * s), (1, 0.85, 1), sub=3, noise=0.12, seed=seed * 10 + i)
def cone(x, z, lying=None, y0=None):
    if y0 is None: y0 = CURB if abs(x) > ROAD_X else 0.0   # apoiado na superfície real: calçada ou asfalto
    lar = mat("cone_laranja", hexc("#f0641e"), rough=0.45); br = mat("cone_faixa", hexc("#f6f4f0"), rough=0.4)
    rot = (0, lying, math.pi / 2 - 0.12) if lying is not None else (0, 0, 0)
    with at((x, y0 + (0.135 if lying is not None else 0.3), z), rot):
        box(lar, 0.32, 0.03, 0.32, (0, -0.285, 0), bev=0.01)
        cyl(lar, 0.13, 0.54, (0, 0, 0), n=20, r2=0.025); cyl(br, 0.1, 0.1, (0, 0.04, 0), n=20, r2=0.081)
def blitz(x, z):
    leg = mat("perna_barreira", hexc("#e8e8ea"), rough=0.4)
    for s in (-1, 1):
        for k in (-1, 1): box(leg, 0.06, 1.15, 0.06, (x + s * 1.3, 0.55, z + k * 0.18), (k * 0.18, 0, 0))
    bar = mat("barreira", rough=0.5, col="espinho/barreira.png", uv=None)
    for y in (0.62, 0.92):
        box(leg, 2.72, 0.22, 0.03, (x, y, z)); quad(bar, 2.7, 0.2, (x, y, z + 0.016))
    cyl(leg, 0.035, 2.4, (x + 0.3, 1.2, z - 0.05), n=10)
    bl = mat("blitz", rough=0.4, col="espinho/blitz.png", emit="tex", emit_k=0.1, uv=None)
    box(leg, 1.94, 1.14, 0.03, (x + 0.3, 1.85, z - 0.03)); quad(bl, 1.9, 1.1, (x + 0.3, 1.85, z - 0.012))

# ================= CALIBRAÇÃO 60 s: fileiras de lojas, placa de 30, letreiros =================
def fileira(xr, z0, z1, lado, cores, lojas):
    """fileira de prédios ao longo da rua (frente virada para a rua): lado +1 = calçada da direita (frente para -x), -1 = esquerda"""
    with at((xr, 0, 0), (0, -lado * math.pi / 2, 0)):
        x = z0 if lado > 0 else -z1; k = 0
        while x < (z1 if lado > 0 else -z0) - 4:
            w = rnd.uniform(8, 12); h = rnd.uniform(11, 19); c = cores[k % len(cores)]
            predio(x, x + w, 0, h, 12, c, 3 + int(h > 15), 4, shops=True, side_cols=0, band=("#e6c033" if k % 3 == 1 else None))
            nome = lojas[k % len(lojas)]
            if nome:
                quad(mat("letreiro_" + nome, rough=0.4, col="espinho/%s.png" % nome, emit="tex", emit_k=0.6, uv=None), w * 0.8, w * 0.8 * 160 / 1024, (x + w / 2, (h - 1.0) / (3 + int(h > 15)) * 0.95 + 0.5, 0.08))
                for ax in (0.25, 0.75): box(mat("ar_cond", hexc("#d9dbdf"), rough=0.4, metal=0.3), 0.8, 0.5, 0.45, (x + w * ax, 6.2, 0.25), bev=0.03)
            x += w + 0.4; k += 1
def limite30(x, z, yaw=0.0):
    with at((x, CURB, z), (0, yaw, 0)):
        cyl(METAL, 0.04, 2.6, (0, 1.3, 0), n=12)
        box(mat("chapa_placa", hexc("#a7adb5")), 0.62, 0.8, 0.012, (0, 2.45, -0.01)); quad(mat("limite30", rough=0.4, col="espinho/limite30.png", emit="tex", emit_k=0.1, uv=None), 0.6, 0.77, (0, 2.45, 0.0))

def torus(mn, R, r, p=(0, 0, 0), rot=(0, 0, 0), nR=40, nr=10):
    """anel (volante): raio R, espessura r, no plano x-y local"""
    def b(t):
        rows = [[t.verts.new(M4(p, rot) @ Vector(((R + r * math.cos(v)) * math.cos(u), (R + r * math.cos(v)) * math.sin(u), r * math.sin(v))))
                 for v in [2 * math.pi * j / nr for j in range(nr)]] for u in [2 * math.pi * i / nR for i in range(nR)]]
        for i in range(nR):
            for j in range(nr): t.faces.new((rows[i][j], rows[(i + 1) % nR][j], rows[(i + 1) % nR][(j + 1) % nr], rows[i][(j + 1) % nr]))
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
    _put(mn, b)
def escritorio():
    """sala do chefe no 1º andar da Secretaria, atrás das janelas dos vãos 4 e 5 (de dentro, a fachada some e a gente vê a rua).
    Persiana de lâminas 3D, mesa, cadeira, caixa de espinhos com quantidade, cartaz, relógio, cafeteira, porta, planta."""
    W, FL, bw = 21.6, 3.7, (21.6 - 0.7) / 6; x0, zf = 14 + OFF_X, -43.5 + OFF_Z
    xa, xb, za, zb, y0, y1 = x0 + 0.35 + bw * 4 + 0.1, x0 + W - 0.35, zf - 0.32, zf - 6.2, FL + 0.02, 2 * FL - 0.1
    cx, cz = (xa + xb) / 2, (za + zb) / 2
    piso = mat("piso_madeira", rough=0.55, pbr="wood_floor", tint=False, uv=2.0)
    parede = mat("parede_sala", hexc("#e3eae3"), rough=0.85, pbr="painted_plaster_wall", uv=2.0)
    rodape = mat("rodape", hexc("#6b5440"), rough=0.6)
    box(piso, xb - xa, 0.05, za - zb, (cx, y0 - 0.025, cz)); box(parede, xb - xa, 0.05, za - zb, (cx, y1 + 0.025, cz))
    for k in range(int((xb - xa) / 0.18)): box(mat("junta_piso", hexc("#7a5636"), rough=0.7), 0.012, 0.004, za - zb, (xa + 0.09 + k * 0.18, y0 + 0.001, cz))
    box(parede, 0.06, y1 - y0, za - zb, (xa, (y0 + y1) / 2, cz)); box(parede, 0.06, y1 - y0, za - zb, (xb, (y0 + y1) / 2, cz)); box(parede, xb - xa, y1 - y0, 0.06, (cx, (y0 + y1) / 2, zb))
    for xx in (xa + 0.04, xb - 0.04): box(rodape, 0.02, 0.1, za - zb, (xx, y0 + 0.05, cz))
    box(rodape, xb - xa, 0.1, 0.02, (cx, y0 + 0.05, zb + 0.04))
    # parede da janela (por dentro): faixas entre as janelas + persianas de lâminas 3D meio abertas
    wins = [x0 + 0.35 + bw * (b + 0.5) + s * bw * 0.22 for b in (4, 5) for s in (-1, 1)]
    edges = [xa] + sum([[w - 0.56, w + 0.56] for w in wins], []) + [xb]
    for a, b in zip(edges[::2], edges[1::2]): box(parede, b - a, y1 - y0, 0.06, ((a + b) / 2, (y0 + y1) / 2, za))
    for w in wins:
        box(parede, 1.12, 4.85 - y0, 0.06, (w, (y0 + 4.85) / 2, za)); box(parede, 1.12, y1 - 6.45, 0.06, (w, (6.45 + y1) / 2, za))
        lam = mat("persiana", hexc("#eeeae2"), rough=0.5)
        for k in range(26): box(lam, 1.06, 0.045, 0.006, (w, 6.4 - k * 0.062, za - 0.08), (0.9, 0, 0))
        for dx in (-0.4, 0.4): box(lam, 0.008, 1.62, 0.008, (w + dx, 5.65, za - 0.08))
    # mesa, cadeira de escritório, computador, papéis, telefone
    mad = mat("madeira_mesa", hexc("#8a5a34"), rough=0.45, nor="concrete_wall_008_nor_1k.jpg", nor_k=0.2, uv=0.5)
    mx, mz = cx + 0.3, za - 2.4
    box(mad, 1.9, 0.05, 0.9, (mx, y0 + 0.76, mz), bev=0.01)
    for sx in (-1, 1): box(mad, 0.05, 0.74, 0.86, (mx + sx * 0.9, y0 + 0.37, mz))
    box(mad, 1.8, 0.5, 0.03, (mx, y0 + 0.45, mz - 0.4))
    box(PRETO, 0.56, 0.34, 0.03, (mx - 0.3, y0 + 1.06, mz - 0.25), bev=0.01); quad(mat("tela_pc", hexc("#2a4a6a"), rough=0.1, emit=(0.3, 0.55, 0.85), emit_k=0.8), 0.52, 0.3, (mx - 0.3, y0 + 1.06, mz - 0.234))
    box(PRETO, 0.06, 0.2, 0.04, (mx - 0.3, y0 + 0.88, mz - 0.27)); box(PRETO, 0.2, 0.01, 0.14, (mx - 0.3, y0 + 0.79, mz - 0.27))
    for k in range(3): box(mat("papel", hexc("#f6f4ee"), rough=0.9), 0.21, 0.004, 0.297, (mx + 0.35 + k * 0.02, y0 + 0.787 + k * 0.005, mz + 0.05), (0, 0.2 * k, 0))
    cad = mat("cadeira", hexc("#b8202a"), rough=0.5)
    box(cad, 0.5, 0.1, 0.5, (mx - 0.1, y0 + 0.5, mz + 0.7), bev=0.04); box(cad, 0.5, 0.65, 0.08, (mx - 0.1, y0 + 0.88, mz + 0.98), (-0.1, 0, 0), bev=0.04)
    cyl(crom_(), 0.03, 0.4, (mx - 0.1, y0 + 0.25, mz + 0.7), n=10)
    for k in range(5): a = k * 1.2566; box(crom_(), 0.3, 0.03, 0.04, (mx - 0.1 + 0.15 * math.cos(a), y0 + 0.06, mz + 0.7 + 0.15 * math.sin(a)), (0, -a, 0))
    # CAIXA DE ESPINHOS no chão, aberta, com espinhos saindo
    cxs, czs = xa + 1.3, za - 1.4
    cxm = mat("caixa_papelao", hexc("#c89a5c"), rough=0.85)
    box(cxm, 0.8, 0.5, 0.6, (cxs, y0 + 0.25, czs)); quad(mat("caixa_espinhos", rough=0.8, col="espinho/caixa_espinhos.png", uv=None), 0.76, 0.48, (cxs, y0 + 0.26, czs + 0.301))
    for sx in (-1, 1): box(cxm, 0.8, 0.02, 0.32, (cxs, y0 + 0.62, czs + sx * 0.43), (sx * 0.9, 0, 0))
    esp = mat("espinho", hexc("#e4e8ee"), rough=0.08, metal=1.0)
    r2 = random.Random(9)
    for k in range(14): cyl(esp, 0.022, 0.24, (cxs + r2.uniform(-0.3, 0.3), y0 + 0.55, czs + r2.uniform(-0.22, 0.22)), (r2.uniform(-0.4, 0.4), 0, r2.uniform(-0.4, 0.4)), n=12, r2=0.001)
    box(cxm, 0.8, 0.5, 0.6, (cxs + 0.1, y0 + 0.75, czs - 0.75), (0, 0.15, 0)); quad(mat("caixa_espinhos", rough=0.8, col="espinho/caixa_espinhos.png", uv=None), 0.76, 0.48, (cxs + 0.145, y0 + 0.76, czs - 0.45), (0, 0.15, 0))
    box(cxm, 0.8, 0.5, 0.6, (cxs + 0.1, y0 + 0.25, czs - 0.75), (0, 0.15, 0))
    # cartaz da meta, relógio de parede, cafeteira, arquivo de aço, planta
    quad(mat("cartaz_meta", rough=0.7, col="espinho/cartaz_meta.png", uv=None), 1.0, 0.75, (xb - 0.035, y0 + 1.9, cz - 0.6), (0, -math.pi / 2, 0))
    cyl(mat("relogio_aro", hexc("#202226"), rough=0.4), 0.2, 0.04, (cx + 1.2, y0 + 2.6, zb + 0.05), (math.pi / 2, 0, 0), n=32); cyl(mat("relogio_face", hexc("#f6f4ee"), rough=0.6), 0.18, 0.045, (cx + 1.2, y0 + 2.6, zb + 0.05), (math.pi / 2, 0, 0), n=32)
    box(PRETO, 0.012, 0.13, 0.005, (cx + 1.2, y0 + 2.65, zb + 0.08)); box(PRETO, 0.012, 0.09, 0.005, (cx + 1.24, y0 + 2.6, zb + 0.08), (0, 0, -1.2))
    box(mat("arquivo", hexc("#8d969f"), rough=0.35, metal=0.6), 0.5, 1.3, 0.6, (xb - 0.35, y0 + 0.65, zb + 0.5), bev=0.01)
    for k in range(4): box(crom_(), 0.16, 0.025, 0.03, (xb - 0.35, y0 + 0.2 + k * 0.32, zb + 0.81))
    box(PRETO, 0.3, 0.42, 0.3, (xb - 0.3, y0 + 1.51, zb + 0.5), bev=0.03); cyl(mat("jarra", hexc("#3a2a22"), rough=0.2), 0.07, 0.16, (xb - 0.3, y0 + 1.42, zb + 0.6), n=16)
    vaso = mat("vaso", hexc("#c46a3a"), rough=0.7); cyl(vaso, 0.18, 0.4, (xa + 0.4, y0 + 0.2, zb + 0.4), n=20, r2=0.14)
    for i in range(7): ball(mat("folha_%d" % (i % 4), hexc(["#4f9a3a", "#5fae46", "#3f8a36", "#6cb84c"][i % 4]), rough=0.85), 0.22, (xa + 0.4 + 0.15 * math.cos(i), y0 + 0.65 + 0.08 * i, zb + 0.4 + 0.15 * math.sin(i)), (1, 0.7, 1), sub=2, noise=0.15, seed=i)
    # porta na parede do lado (repórter aparece nela)
    dz = cz - 0.3
    box(mat("porta", hexc("#8a5a34"), rough=0.5), 0.05, 2.1, 0.95, (xa + 0.035, y0 + 1.05, dz)); box(rodape, 0.07, 2.2, 0.08, (xa + 0.04, y0 + 1.1, dz - 0.5)); box(rodape, 0.07, 2.2, 0.08, (xa + 0.04, y0 + 1.1, dz + 0.5)); box(rodape, 0.07, 0.08, 1.08, (xa + 0.04, y0 + 2.2, dz))
    ball(crom_(), 0.035, (xa + 0.08, y0 + 1.0, dz - 0.35))
    # luminária do teto
    box(mat("luminaria_teto", hexc("#fffaf0"), rough=0.3, emit=(1, 0.97, 0.9), emit_k=2.0), 1.2, 0.04, 0.3, (cx, y1 - 0.03, cz))
def crom_(): return mat("cromado", hexc("#d0d3d8"), rough=0.1, metal=1.0)
def cartazes():
    """dois cartazes de protesto em cabo de madeira (o three.js põe nas mãos da multidão)"""
    pau = mat("cabo_cartaz", hexc("#b08a58"), rough=0.8)
    for i, n in enumerate(("protesto1", "protesto2")):
        x = i * 2.0; cyl(pau, 0.018, 1.3, (x, 0.65, 0), n=8); box(mat("papelao_cartaz", hexc("#d9c7a0"), rough=0.9), 0.82, 0.42, 0.01, (x, 1.35, -0.012))
        quad(mat(n, rough=0.8, col="espinho/%s.png" % n, uv=None), 0.8, 0.4, (x, 1.35, 0.0)); quad(mat(n, rough=0.8, col="espinho/%s.png" % n, uv=None), 0.8, 0.4, (x, 1.35, -0.025), (0, math.pi, 0))
def carrinho():
    """carrinho de ferramentas da noite: bandejas vermelhas, rodinhas, furadeira amarela, caixa de parafusos e espinhos de aço deitados; alça para o -z"""
    verm = mat("carrinho_verm", hexc("#c8242c"), rough=0.35, metal=0.3); crom = crom_(); borr = mat("pneu", hexc("#4c4d55"), rough=0.85)
    for y in (0.25, 0.62, 0.95): box(verm, 0.55, 0.05, 0.85, (0, y, 0), bev=0.01); box(verm, 0.55, 0.1, 0.02, (0, y + 0.05, 0.42)); box(verm, 0.55, 0.1, 0.02, (0, y + 0.05, -0.42))
    for sx in (-1, 1):
        for sz in (-1, 1): cyl(crom, 0.015, 0.95, (sx * 0.26, 0.55, sz * 0.4), n=8); cyl(borr, 0.07, 0.04, (sx * 0.24, 0.07, sz * 0.36), (0, 0, math.pi / 2), n=16)
    torus(crom, 0.2, 0.015, (0, 1.12, -0.42), (0, 0, 0), nR=20, nr=6)
    am = mat("furadeira", hexc("#f2c014"), rough=0.4); box(am, 0.08, 0.16, 0.22, (0.1, 1.08, 0.05), bev=0.03); box(am, 0.07, 0.16, 0.07, (0.1, 0.98, 0.1), (0.3, 0, 0), bev=0.02)
    cyl(PRETO, 0.012, 0.12, (0.1, 1.1, -0.12), (math.pi / 2, 0, 0), n=8)
    esp = mat("espinho", hexc("#e4e8ee"), rough=0.08, metal=1.0)
    for k in range(5): cyl(esp, 0.022, 0.24, (-0.15, 0.99, -0.25 + k * 0.1), (0, 0, math.pi / 2), n=12, r2=0.001)
    box(mat("caixa_parafusos", hexc("#3b6fb5"), rough=0.4), 0.2, 0.08, 0.14, (-0.12, 0.69, 0.15), bev=0.01)
    box(mat("chave_inglesa", hexc("#9aa1aa"), rough=0.3, metal=0.9), 0.04, 0.02, 0.28, (0.15, 0.67, -0.1))
def microfone():
    """microfone de repórter com cubo da TV na cor do canal fictício"""
    cyl(PRETO, 0.018, 0.22, (0, 0.11, 0), n=12); ball(mat("grade_mic", hexc("#6c7078"), rough=0.4, metal=0.7), 0.04, (0, 0.25, 0), sub=2)
    box(mat("cubo_tv", hexc("#e0302a"), rough=0.4), 0.07, 0.06, 0.07, (0, 0.18, 0), bev=0.008)
def rodovia():
    """rodovia elevada (eixo x) com mureta, juntas, faixas e postes; embaixo, terreno, pátio de carros batidos cercado e o OUTDOOR da oficina"""
    terra = mat("terra", rough=0.95, pbr="gravel_road", tint=False, uv=3.0)
    grama = mat("grama", hexc("#8cbf52"), rough=0.95, pbr="sparse_grass", uv=2.5)
    quad(grama, 600, 600, (0, -0.02, 0), (-math.pi / 2, 0, 0)); box(terra, 60, 0.04, 34, (10, 0, 26))
    conc = mat("concreto_viaduto", hexc("#cdcac3"), rough=0.8, pbr="concrete_wall_008", uv=2.5)
    Y, Wd = 9.0, 15.0
    box(ASF, 400, 0.3, Wd, (0, Y - 0.15, 0)); box(conc, 400, 1.2, Wd + 1.2, (0, Y - 0.9, 0))
    for sz in (-1, 1): box(conc, 400, 0.9, 0.35, (0, Y + 0.45, sz * (Wd / 2 + 0.1)), bev=0.04)
    for x in range(-200, 201, 24):
        box(conc, 1.6, Y - 1.5, 3.0, (x, (Y - 1.5) / 2, 0), bev=0.05); box(conc, 2.2, 0.8, Wd, (x, Y - 1.8, 0), bev=0.05)
        if x % 48 == 0:
            for sz in (-1, 1):
                cyl(METAL, 0.1, 8, (x, Y + 4.4, sz * (Wd / 2 + 0.1)), n=12, r2=0.07); box(mat("luminaria", hexc("#d8dbe0"), rough=0.3, metal=0.5), 0.34, 0.14, 1.4, (x, Y + 8.3, sz * (Wd / 2 - 0.6)), bev=0.04)
    for z in (-3.7, 0.0, 3.7):
        x = -200.0
        while x < 200: box(FAIXA, 3.0, 0.02, 0.15, (x, Y + 0.01, z)); x += 9
    for z in (-7.0, 7.0): box(FAIXA, 400, 0.02, 0.15, (0, Y + 0.01, z))
    box(AMAR, 400, 0.02, 0.12, (0, Y + 0.012, 0.25))
    # pátio de batidos: cerca de tela, carros amassados empilhados, pneus
    tela = mat("cerca", hexc("#8d969f"), rough=0.4, metal=0.7)
    for x in range(-8, 30, 3): cyl(tela, 0.05, 2.4, (x, 1.2, 12), n=8)
    for x in range(-8, 30, 3): cyl(tela, 0.05, 2.4, (x, 1.2, 40), n=8)
    box(tela, 38, 0.04, 0.04, (11, 2.35, 12)); box(tela, 38, 0.04, 0.04, (11, 2.35, 40))
    pneu = mat("pneu", hexc("#4c4d55"), rough=0.85)
    for k in range(12): torus(pneu, 0.3, 0.12, (-4 + (k % 3) * 0.2, 0.12 + 0.24 * (k // 3), 16 + (k % 2) * 0.1), (math.pi / 2, 0, 0), nR=20, nr=8)
    # OUTDOOR da oficina com piada
    with at((14, 0, 18), (0, 0.15, 0)):
        for sx in (-1, 1): box(METAL_ESC, 0.35, 7.5, 0.35, (sx * 4.5, 3.75, -0.3))
        box(mat("outdoor_moldura", hexc("#f4f2ee"), rough=0.4), 12.4, 4.4, 0.3, (0, 7.2, -0.2), bev=0.05)
        quad(mat("outdoor", rough=0.6, col="espinho/outdoor.png", emit="tex", emit_k=0.15, uv=None), 12.0, 4.0, (0, 7.2, -0.04))
        for k in range(4): box(METAL_ESC, 0.08, 0.5, 0.6, (-4.5 + k * 3, 9.5, 0.1)); 
    torres()

def interior_completo(zf, zr, L, T):
    """interior visto de perto (cenas do volante): painel com mostradores acesos, volante com o ESPINHO no centro, airbag escondido,
    celular no suporte, copo no console, bancos com costura, cinto, retrovisor e para-sol. Nomes de material lidos pelo three.js:
    "espinho"/"espinho_base" (aparece depois da instalação), "airbag" (escala), "celular_tela" (textura trocada)."""
    macio = mat("painel_macio", hexc("#626672"), rough=0.75, nor="painted_plaster_wall_nor_1k.jpg", nor_k=0.4, uv=0.4)
    preto = mat("painel_brilho", hexc("#121316"), rough=0.15, metal=0.2, coat=1.0)
    crom = mat("cromado", hexc("#d0d3d8"), rough=0.1, metal=1.0)
    costura = mat("costura", hexc("#c9c2b4"), rough=0.6)
    couro = mat("couro_banco", hexc("#7a5a44"), rough=0.7)
    # painel: base, tampo curvo, capuz do quadro de instrumentos, saídas de ar, tela central acesa
    zd = zf - 0.62
    box(macio, 1.66, 0.34, 0.5, (0, 0.82, zd), bev=0.08); box(macio, 1.6, 0.1, 0.62, (0, 1.0, zd - 0.05), (0.12, 0, 0), bev=0.05)
    box(macio, 0.5, 0.16, 0.22, (-0.38, 1.05, zd + 0.12), (-0.25, 0, 0), bev=0.05)
    for sx in (-0.38 - 0.11, -0.38 + 0.11):
        cyl(preto, 0.085, 0.03, (sx, 0.99, zd + 0.24), (math.pi / 2 - 0.25, 0, 0), n=28)
        quad(mat("velocimetro", rough=0.2, col="espinho/velocimetro.png", emit="tex", emit_k=0.9, uv=None), 0.15, 0.15, (sx, 0.99, zd + 0.256), (-0.25, 0, 0))
        torus(crom, 0.085, 0.006, (sx, 0.99, zd + 0.258), (-0.25, 0, 0), nR=28, nr=6)
    box(preto, 0.34, 0.2, 0.03, (0.05, 0.98, zd + 0.24), (-0.3, 0, 0), bev=0.01)
    quad(mat("tela_central", hexc("#1a3a5a"), rough=0.1, emit=(0.25, 0.55, 0.9), emit_k=1.2), 0.31, 0.17, (0.05, 0.98, zd + 0.257), (-0.3, 0, 0))
    for x in (-0.72, -0.18, 0.28, 0.72): box(crom, 0.14, 0.05, 0.02, (x, 0.9, zd + 0.26), bev=0.01)
    # console central com câmbio e porta-copo com copo de café
    box(macio, 0.26, 0.36, 0.9, (0, 0.5, zf + 0.0), bev=0.05); box(preto, 0.2, 0.03, 0.4, (0, 0.69, zf - 0.15), bev=0.01)
    cyl(preto, 0.03, 0.14, (0, 0.76, zf - 0.05), n=12); ball(mat("manopla", hexc("#20222a"), rough=0.4), 0.045, (0, 0.85, zf - 0.05))
    cyl(PRETO, 0.045, 0.06, (0, 0.67, zf + 0.22), n=16)
    copo = mat("copo_cafe", hexc("#f2ede4"), rough=0.6); cyl(copo, 0.04, 0.13, (0, 0.74, zf + 0.22), n=18, r2=0.033); cyl(mat("tampa_copo", hexc("#3a2a22"), rough=0.5), 0.042, 0.015, (0, 0.81, zf + 0.22), n=18)
    # suporte do celular na saída de ar com o celular (tela trocada no three.js)
    box(PRETO, 0.06, 0.06, 0.06, (0.28, 0.9, zd + 0.29), bev=0.01)
    box(mat("celular_corpo", hexc("#1b1c20"), rough=0.3, metal=0.4), 0.085, 0.165, 0.012, (0.28, 0.96, zd + 0.33), (-0.2, 0, 0), bev=0.004)
    quad(mat("celular_tela", rough=0.1, col="espinho/celular_0.png", emit="tex", emit_k=1.0, uv=None), 0.076, 0.152, (0.28, 0.96, zd + 0.3375), (-0.2, 0, 0))
    # volante (aro, três raios, cubo) e o ESPINHO de aço parafusado no centro, apontado para o peito
    with at((-0.38, 1.0, zf - 0.12), (0.45, 0, 0)):
        torus(mat("volante", hexc("#1d1e22"), rough=0.55), 0.18, 0.017)
        for a in (math.pi / 2 + math.pi, math.pi / 2 + 2.3, math.pi / 2 - 2.3): box(macio, 0.03, 0.16, 0.02, (0.09 * math.cos(a), 0.09 * math.sin(a), 0.01), (0, 0, a - math.pi / 2), bev=0.008)
        cyl(macio, 0.065, 0.05, (0, 0, 0.02), (math.pi / 2, 0, 0), n=24)
        cyl(mat("espinho_base", hexc("#9aa1aa"), rough=0.25, metal=1.0), 0.05, 0.02, (0, 0, 0.055), (math.pi / 2, 0, 0), n=24)
        for k in range(4): cyl(mat("espinho_base", hexc("#9aa1aa")), 0.007, 0.01, (0.035 * math.cos(k * 1.57 + 0.78), 0.035 * math.sin(k * 1.57 + 0.78), 0.068), (math.pi / 2, 0, 0), n=6)
        cyl(mat("espinho", hexc("#e4e8ee"), rough=0.08, metal=1.0), 0.028, 0.17, (0, 0, 0.145), (math.pi / 2, 0, 0), n=24, r2=0.001)
        ball(mat("airbag", hexc("#f4f2ee"), rough=0.85), 0.05, (0, 0, 0.06), (1, 1, 0.6), sub=3, noise=0.04, seed=3)
        cyl(macio, 0.03, 0.18, (0, -0.06, -0.08), (math.pi / 2 + 0.3, 0, 0), n=12)
    # bancos com costura dupla, apoio de cabeça e cinto preso na coluna B
    for sx in (-1, 1):
        for y in (0.72, 0.9, 1.06): box(costura, 0.44, 0.006, 0.006, (sx * 0.38, y, zf + 0.555 + (y - 0.88) * 0.18), (-0.18, 0, 0))
        for dx in (-0.12, 0.12): box(costura, 0.006, 0.5, 0.006, (sx * 0.38 + dx, 0.88, zf + 0.555), (-0.18, 0, 0))
        box(mat("cinto", hexc("#2a2b30"), rough=0.8), 0.05, 0.5, 0.012, (sx * 0.72, 1.0, zf + 0.7), (0, 0, sx * 0.1))
        box(crom, 0.04, 0.06, 0.02, (sx * 0.72, 1.24, zf + 0.7), bev=0.005)
        box(macio, 0.05, 0.35, 0.9, (sx * 0.83, 0.75, zf + 0.1), bev=0.03); box(crom, 0.02, 0.03, 0.14, (sx * 0.81, 0.88, zf - 0.05), bev=0.008)
        box(mat("para_sol", hexc("#bdb6a8"), rough=0.8), 0.36, 0.02, 0.18, (sx * 0.38, 1.38, zf - 0.38), (-0.2, 0, 0), bev=0.01)
    box(PRETO, 0.22, 0.06, 0.02, (0, 1.36, zf - 0.42), bev=0.01); box(mat("espelho", hexc("#c8d0da"), rough=0.02, metal=1.0), 0.2, 0.05, 0.005, (0, 1.36, zf - 0.408))
    box(macio, 1.5, 0.02, 1.4, (0, 1.47, zf + 0.25))   # forro do teto
    # cabine aberta: forro das portas, assoalho com carpete, soleira que fecha a fresta entre a lataria e o vidro, tampa atrás do banco
    forro = mat("forro_porta", hexc("#8a8f9a"), rough=0.8); carp = mat("carpete", hexc("#3c3f46"), rough=0.95)
    z0, z1 = -L / 2 + L * 0.27, -L / 2 + L * 0.75
    for sx in (-1, 1):
        box(forro, 0.04, 0.62, z1 - z0, (sx * 0.82, 0.64, (z0 + z1) / 2)); box(forro, 0.14, 0.05, z1 - z0, (sx * 0.82, 0.955, (z0 + z1) / 2), bev=0.01)
        box(crom, 0.02, 0.02, 0.5, (sx * 0.795, 0.9, zf + 0.1))
    box(carp, 1.62, 0.02, z1 - z0, (0, 0.29, (z0 + z1) / 2)); box(forro, 1.62, 0.03, 0.2, (0, 0.98, z1 + 0.02))

# ================= CARRO (sedã esportivo de superfície lisa) =================
def smoothkeys(keys, u):
    for (u0, a), (u1, b) in zip(keys, keys[1:]):
        if u <= u1: t = (u - u0) / (u1 - u0); t = t * t * (3 - 2 * t); return a + (b - a) * t
    return keys[-1][1]
# perfis (u = 0 nariz → 1 traseira): esportivo (herói vermelho) e sedã (verde, branco, táxi)
TIPOS = {
    "esporte": dict(L=5.3, TOP=[(0, 0.5), (0.05, 0.66), (0.2, 0.84), (0.33, 0.95), (0.5, 0.985), (0.8, 0.985), (0.93, 0.93), (1, 0.7)],
                    BOT=[(0, 0.38), (0.07, 0.25), (0.92, 0.25), (1, 0.4)],
                    WID=[(0, 0.5), (0.04, 0.78), (0.15, 0.89), (0.5, 0.925), (0.85, 0.915), (0.97, 0.84), (1, 0.55)],
                    CTOP=[(0.25, 0.0), (0.4, 0.42), (0.55, 0.45), (0.68, 0.42), (0.82, 0.0)], cab=(0.25, 0.82), roof=(0.42, 0.7), doors=[0.33, 0.6], top_in=0.32),
    "seda": dict(L=4.7, TOP=[(0, 0.6), (0.05, 0.74), (0.2, 0.9), (0.3, 0.97), (0.5, 1.0), (0.82, 1.0), (0.95, 0.96), (1, 0.8)],
                 BOT=[(0, 0.4), (0.07, 0.27), (0.92, 0.27), (1, 0.42)],
                 WID=[(0, 0.55), (0.04, 0.8), (0.15, 0.88), (0.5, 0.91), (0.85, 0.9), (0.97, 0.84), (1, 0.6)],
                 CTOP=[(0.24, 0.0), (0.36, 0.48), (0.5, 0.52), (0.7, 0.5), (0.84, 0.0)], cab=(0.24, 0.84), roof=(0.37, 0.72), doors=[0.31, 0.52, 0.72], top_in=0.27),
}
NSEC = 34
def superellipse(th, n=4.0): c, s = math.cos(th), math.sin(th); return (math.copysign(abs(c) ** (2 / n), c), math.copysign(abs(s) ** (2 / n), s))
def carro(px, pz, yaw, cor, nome, taxi=False, tipo="esporte", full=False):
    T = TIPOS[tipo]; L = T["L"]; TOP, BOT, WID, CTOP = T["TOP"], T["BOT"], T["WID"], T["CTOP"]
    paint = mat("pintura_" + nome, hexc(cor), rough=0.3, metal=0.2, coat=1.0)
    def surf(u, th, off=0.0):
        """ponto da lataria na estação u e ângulo th, afastado `off` m para fora"""
        yt, yb, w = smoothkeys(TOP, u), smoothkeys(BOT, u), smoothkeys(WID, u); c, s = superellipse(th)
        x, y = w * c, (yt + yb) / 2 + (yt - yb) / 2 * s
        return Vector((x + math.copysign(off, c) * abs(c) ** 0.5, y + off * s, -L / 2 + L * u))
    with at((px, 0, pz), (0, yaw, 0)):
        def body(t):
            NU = 64; rows = []
            for i in range(NU + 1):
                u = 0.5 - 0.5 * math.cos(math.pi * i / NU)
                rows.append([t.verts.new(surf(u, 2 * math.pi * k / NSEC)) for k in range(NSEC)])
            for i, (a, b) in enumerate(zip(rows, rows[1:])):
                um = 0.5 - 0.5 * math.cos(math.pi * (i + 0.5) / NU)
                for k in range(NSEC):
                    if full and 0.27 < um < 0.75 and 4 <= k <= 12: continue   # cabine aberta por cima (o vidro e o teto cobrem)
                    t.faces.new((a[k], a[(k + 1) % NSEC], b[(k + 1) % NSEC], b[k]))
            for r_, flip in ((rows[0], True), (rows[-1], False)):
                c = t.verts.new((0, sum(v.co.y for v in r_) / NSEC, r_[0].co.z))
                for k in range(NSEC): t.faces.new((c, r_[(k + 1) % NSEC], r_[k]) if flip else (c, r_[k], r_[(k + 1) % NSEC]))
            bmesh.ops.recalc_face_normals(t, faces=t.faces)
        _put(paint, body, lambda f: True)
        # frisos da lataria (portas, capô, porta-malas): faixas finas escuras coladas na superfície
        friso = mat("friso_lataria", hexc("#14161a"), rough=0.6)
        def strip_u(u, th0, th1, n=14, w=0.006):
            def b(t):
                pts = [surf(u, th0 + (th1 - th0) * i / n, 0.0025) for i in range(n + 1)]
                vs = [(t.verts.new(p + Vector((0, 0, -w))), t.verts.new(p + Vector((0, 0, w)))) for p in pts]
                for (a1, a2), (b1, b2) in zip(vs, vs[1:]): t.faces.new((a1, b1, b2, a2))
                bmesh.ops.recalc_face_normals(t, faces=t.faces)
            _put(friso, b)
        for u in T["doors"]:
            strip_u(u, -0.85, 0.62); strip_u(u, math.pi - 0.62, math.pi + 0.85)
        strip_u(T["cab"][0] - 0.02, 0.95, math.pi - 0.95); strip_u(0.9, 0.95, math.pi - 0.95)
        # cromado da linha da cintura (base dos vidros) e saia lateral escura
        crom = mat("cromado", hexc("#d0d3d8"), rough=0.1, metal=1.0)
        for sx in (-1, 1):
            for i in range(12):
                u0 = T["cab"][0] + 0.02 + (T["cab"][1] - T["cab"][0] - 0.04) * i / 12; u1 = u0 + (T["cab"][1] - T["cab"][0] - 0.04) / 12
                a, b = surf(u0, 0 if sx > 0 else math.pi), surf(u1, 0 if sx > 0 else math.pi)
                y0, y1 = smoothkeys(TOP, u0) - 0.035, smoothkeys(TOP, u1) - 0.035; w0, w1 = smoothkeys(WID, u0) - 0.07, smoothkeys(WID, u1) - 0.07
                box(crom, 0.02, 0.02, abs(b.z - a.z) + 0.004, (sx * (w0 + w1) / 2, (y0 + y1) / 2, (a.z + b.z) / 2), bev=0.006)
            box(PRETO, 0.05, 0.07, L * 0.55, (sx * (smoothkeys(WID, 0.5) - 0.02), 0.3, 0.0), bev=0.02)
        glass = mat("vidro_carro_" + tipo, hexc("#1a2430"), rough=0.03, metal=0.3, coat=1.0)
        MATS[glass]["alpha"] = 0.62
        u_a, u_b = T["cab"]
        def cab(t, region):
            NU = 34; NS = 16; rows = []
            for i in range(NU + 1):
                u = u_a + (u_b - u_a) * i / NU
                base = smoothkeys(TOP, u) - 0.03; h = smoothkeys(CTOP, u) + 0.02; w = smoothkeys(WID, u)
                row = []
                for k in range(NS + 1):
                    th = math.pi * k / NS; c, s = superellipse(th, 3.0); s = max(s, 0)
                    ww = (w - 0.05) * (1 - s) + (w - T["top_in"]) * s
                    row.append(t.verts.new((ww * c, base + h * s, -L / 2 + L * u)))
                rows.append(row)
            for i, (a, b) in enumerate(zip(rows, rows[1:])):
                u = u_a + (u_b - u_a) * (i + 0.5) / NU
                for k in range(NS):
                    roof = T["roof"][0] < u < T["roof"][1] and 4 <= k < NS - 4
                    pillar = abs(u - T["doors"][1]) < 0.012 and not (4 <= k < NS - 4)   # coluna B na cor do carro
                    if (roof or pillar) == region: t.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
            bmesh.ops.delete(t, geom=[v for v in t.verts if not v.link_faces], context="VERTS"); bmesh.ops.recalc_face_normals(t, faces=t.faces)
        _put(glass, lambda t: cab(t, False), lambda f: True); _put(paint, lambda t: cab(t, True), lambda f: True)
        # INTERIOR visto pelo vidro: bancos com encosto e apoio de cabeça, painel, volante, console
        couro = mat("couro_banco", hexc("#7a5a44" if full else "#2b2c31"), rough=0.7); painel = mat("painel", hexc("#3a3d45" if full else "#1c1d21"), rough=0.5)
        zf_, zr_ = -L / 2 + L * (T["cab"][0] + 0.17), -L / 2 + L * (T["cab"][0] + 0.33)
        for sx in (-1, 1):
            box(couro, 0.5, 0.14, 0.5, (sx * 0.38, 0.55, zf_ + 0.35), bev=0.05); box(couro, 0.48, 0.58, 0.13, (sx * 0.38, 0.88, zf_ + 0.62), (-0.18, 0, 0), bev=0.05)
            box(couro, 0.26, 0.17, 0.1, (sx * 0.38, 1.23, zf_ + 0.7), bev=0.04)
        if tipo == "seda": box(couro, 1.3, 0.5, 0.15, (0, 0.82, zr_ + 0.75), (-0.15, 0, 0), bev=0.05); box(couro, 1.3, 0.14, 0.5, (0, 0.55, zr_ + 0.45), bev=0.05)
        if not full: box(painel, 1.6, 0.25, 0.42, (0, 0.88, zf_ - 0.45), bev=0.06); box(painel, 0.22, 0.3, 0.9, (0, 0.6, zf_ + 0.1), bev=0.04)   # rodada 2: no interior completo esta caixa enterrava o celular
        if not full:
            with at((-0.38, 1.0, zf_ - 0.12), (0.45, 0, 0)):
                for k in range(16):
                    a = 2 * math.pi * k / 16; box(painel, 0.035, 0.035, 0.075, (0.18 * math.cos(a), 0.18 * math.sin(a), 0), (0, 0, a))
                box(painel, 0.3, 0.04, 0.03, (0, 0, 0))
        else: interior_completo(zf_, zr_, L, T)
        # caixas de roda escuras, pneus, aros de 10 raios, disco e pinça de freio vermelha
        well = mat("caixa_roda", hexc("#4a3c52"), rough=0.9); tire = mat("pneu", hexc("#4c4d55"), rough=0.85)
        rim = mat("aro", hexc("#a3aab3"), rough=0.15, metal=1.0); disc = mat("disco", hexc("#6c7078"), rough=0.35, metal=0.8)
        pinca = mat("pinca_freio", hexc("#c8202a"), rough=0.4)
        az = 1.68 if tipo == "esporte" else 1.4
        for sz in (-1, 1):
            zc_ = sz * az
            cyl(well, 0.44, 1.72, (0, 0.36, zc_), (0, 0, math.pi / 2), n=28)
            for sx in (-1, 1):
                xw = sx * (smoothkeys(WID, 0.5) - 0.125)
                cyl(tire, 0.355, 0.25, (xw, 0.355, zc_), (0, 0, math.pi / 2), n=36)
                cyl(tire, 0.335, 0.27, (xw, 0.355, zc_), (0, 0, math.pi / 2), n=36)
                cyl(disc, 0.2, 0.02, (xw + sx * 0.06, 0.355, zc_), (0, 0, math.pi / 2), n=24)
                box(pinca, 0.06, 0.16, 0.1, (xw + sx * 0.08, 0.355 + 0.14, zc_ - sz * 0.06), (0.4 * sz, 0, 0), bev=0.02)
                cyl(rim, 0.255, 0.03, (xw + sx * 0.12, 0.355, zc_), (0, 0, math.pi / 2), n=32); cyl(well, 0.225, 0.032, (xw + sx * 0.121, 0.355, zc_), (0, 0, math.pi / 2), n=32)
                for k in range(10):
                    a = 2 * math.pi * k / 10 + (0.12 if k % 2 else -0.12)
                    box(rim, 0.022, 0.2, 0.03, (xw + sx * 0.13, 0.355 + 0.115 * math.cos(a), zc_ + 0.115 * math.sin(a)), (-a, 0, 0))
                cyl(rim, 0.06, 0.04, (xw + sx * 0.135, 0.355, zc_), (0, 0, math.pi / 2), n=14)
            CUTS.setdefault(paint, []).append(STACK[-1] @ M4((0, 0.36, zc_), (0, 0, math.pi / 2)) @ RXU)
        # traseira: lanterna contínua acesa, lanternas laterais, brake light, difusor, duas ponteiras, placa
        red = mat("lanterna", hexc("#ff2030"), rough=0.2, emit=(1.0, 0.08, 0.12), emit_k=3.0)
        ty = smoothkeys(TOP, 0.97) - 0.07
        box(red, 1.5, 0.06, 0.05, (0, ty, L / 2 - 0.1), bev=0.015)
        for sx in (-1, 1): box(red, 0.3, 0.1, 0.05, (sx * 0.68, ty - 0.02, L / 2 - 0.15), (0, sx * 0.35, 0), bev=0.02)
        box(red, 0.5, 0.03, 0.03, (0, smoothkeys(TOP, u_b) + 0.02, -L / 2 + L * u_b - 0.05))
        box(PRETO, 1.3, 0.14, 0.08, (0, 0.3, L / 2 - 0.1), bev=0.02)
        for sx in (-1, 1): cyl(crom, 0.045, 0.12, (sx * 0.45, 0.3, L / 2 - 0.04), (math.pi / 2, 0, 0), n=16)
        pc = mat("placa_carro", rough=0.4, col="espinho/placa_carro.png", uv=None); quad(pc, 0.5, 0.16, (0, 0.52, L / 2 - 0.02))
        # frente: faróis afilados acesos, grade com barras, para-choque
        far = mat("farol", hexc("#eef4ff"), rough=0.1, emit=(1, 1, 1), emit_k=2.0)
        hy = smoothkeys(TOP, 0.03) - 0.06
        for sx in (-1, 1): box(far, 0.42, 0.05, 0.05, (sx * 0.5, hy, -L / 2 + 0.12), (0, -sx * 0.4, -sx * 0.05), bev=0.015)
        box(PRETO, 0.9, 0.18, 0.06, (0, 0.38, -L / 2 + 0.06), bev=0.03)
        for k in range(3): box(crom, 0.86, 0.015, 0.02, (0, 0.32 + k * 0.05, -L / 2 + 0.035))
        # retrovisores com espelho, maçanetas cromadas, antena barbatana
        for sx in (-1, 1):
            mz = -L / 2 + L * (T["cab"][0] + 0.06); mw = smoothkeys(WID, T["cab"][0] + 0.06)
            ball(paint, 0.1, (sx * (mw + 0.1), smoothkeys(TOP, T["cab"][0]) + 0.05, mz), (1.1, 0.62, 0.9), sub=2); box(paint, 0.12, 0.04, 0.05, (sx * (mw + 0.02), smoothkeys(TOP, T["cab"][0]) + 0.02, mz + 0.03))
            ball(mat("espelho", hexc("#c8d0da"), rough=0.02, metal=1.0), 0.08, (sx * (mw + 0.14), smoothkeys(TOP, T["cab"][0]) + 0.05, mz + 0.07), (0.3, 0.5, 0.4), sub=1)
            for u in T["doors"][:-1]:
                z = -L / 2 + L * (u + 0.1); box(crom, 0.02, 0.025, 0.17, (sx * (smoothkeys(WID, u + 0.1) + 0.006), smoothkeys(TOP, u + 0.1) - 0.13, z), bev=0.008)
        box(PRETO, 0.05, 0.06, 0.16, (0, smoothkeys(TOP, T["roof"][1]) + smoothkeys(CTOP, T["roof"][1]) + 0.04, -L / 2 + L * T["roof"][1]), (0.3, 0, 0), bev=0.02)
        if taxi:
            ch = mat("xadrez", rough=0.35, col="espinho/xadrez.png", uv=None)
            for sx in (-1, 1): quad(ch, 3.2, 0.11, (sx * (smoothkeys(WID, 0.5) + 0.006), 0.7, 0.1), (0, sx * math.pi / 2, 0))
            tb = mat("taxi_placa", rough=0.4, col="espinho/taxi.png", emit="tex", emit_k=0.2, uv=None)
            ry = smoothkeys(TOP, 0.55) + smoothkeys(CTOP, 0.55) + 0.13
            box(mat("taxi_caixa", hexc("#f6f3e6"), rough=0.4), 0.28, 0.22, 0.74, (0, ry, 0.05), bev=0.03)
            for sx in (-1, 1): quad(tb, 0.7, 0.2, (sx * 0.142, ry, 0.05), (0, sx * math.pi / 2, 0))

# ================= MONTAGEM =================
CORES = {"vermelho": "#a80c2c", "verde": "#3d5a48", "branco": "#e8e8e8", "azul": "#2f5d9e", "amarelo": "#f3c814", "prata": "#b8bec6", "laranja": "#e07a28"}
if ID == "fundo":   # carro que passa ao fundo (animado em world.ts)
    carro(0, 0, 0, "#2f5d9e", "fundo", tipo="seda")
elif ID == "rodovia":
    rodovia()
    r3 = random.Random(3)
    for k, (x, z, yw, roll) in enumerate([(-2, 20, 0.4, 0), (3, 22, -0.8, 0.2), (8, 19, 1.9, 0), (12, 28, 0.2, 0.15), (18, 24, -1.2, 0), (23, 30, 2.5, 0.1), (5, 32, 1.1, 0), (0, 27, -0.3, 0)]):
        with at((x, 0, z), (0, 0, roll)): carro(0, 0, yw, r3.choice(list(CORES.values())), "batido%d" % k, tipo=r3.choice(["seda", "esporte"]))
    with at((9.5, 1.45, 23.5), (0.05, 0, 0.1)): carro(0, 0, 0.9, CORES["verde"], "batido_topo", tipo="seda")
elif ID == "lojas":   # fileiras de lojas e placa de 30 (só nos planos da cidade devagar, 45-53 s; no cruzamento elas tapariam o prédio verde)
    fileira(9.5, -18, 30, 1, ["#b5533c", "#e8d6b0", "#9c4a3a", "#d9c7a8"], ["padaria", "farmacia", "autopecas", None])
    fileira(-11.5, ROAD_A[1] + 4, 30, -1, ["#a8483a", "#e2cfa6", "#c26a48"], ["autopecas", None, "padaria"])
    limite30(5.3, -12, -math.pi / 2 + 0.3)
elif ID == "furadeira":   # broca na origem apontando para -z; corpo amarelo e preto, cabo para baixo, bateria
    amar = mat("furadeira_corpo", hexc("#f2b705"), rough=0.35); pre = mat("furadeira_preto", hexc("#1d1e22"), rough=0.5)
    cyl(mat("broca", hexc("#d8dce2"), rough=0.15, metal=1.0), 0.004, 0.05, (0, 0, 0.025), (math.pi / 2, 0, 0), n=8)
    cyl(pre, 0.016, 0.04, (0, 0, 0.07), (math.pi / 2, 0, 0), n=16, r2=0.02); cyl(amar, 0.03, 0.13, (0, 0, 0.155), (math.pi / 2, 0, 0), n=24)
    cyl(pre, 0.031, 0.02, (0, 0, 0.225), (math.pi / 2, 0, 0), n=24)
    box(pre, 0.034, 0.11, 0.04, (0, -0.07, 0.19), (-0.2, 0, 0), bev=0.008); box(amar, 0.03, 0.025, 0.012, (0, -0.035, 0.165), bev=0.004)
    box(amar, 0.06, 0.04, 0.08, (0, -0.135, 0.2), bev=0.01)
elif ID == "estacionados":   # carros parados junto ao meio-fio (densidade da avenida; mesmas posições de layout.ts PARKED)
    for k, (x, z, cor, tp) in enumerate([(-3.75, 26.0, "prata", "seda"), (-3.75, 19.5, "vermelho", "esporte"), (-3.75, 13.0, "branco", "seda"), (-3.75, 7.0, "verde", "seda"),
            (-3.75, -11.0, "laranja", "esporte"), (3.75, 26.5, "azul", "seda"), (3.75, 20.5, "prata", "esporte"), (3.75, -9.8, "verde", "seda")]):
        carro(x, z, 0 if x > 0 else math.pi, CORES[cor], "est%d" % k, tipo=tp)
elif ID == "carrinho":
    carrinho()
elif ID == "microfone":
    microfone()
elif ID == "cartazes":
    cartazes()
elif ID.startswith("carro_"):   # carro_<tipo>_<cor>[_taxi]: um carro na origem, nariz para -z
    _, tipo, cor, *extra = ID.split("_"); carro(0, 0, 0, CORES[cor], cor, taxi="taxi" in extra, tipo=tipo, full="int" in extra)
else:
    chao(); secretaria()
    # prédio de tijolo laranja logo atrás e à direita da Secretaria (referência 8-11 s): 5 andares, janelas de moldura branca
    predio(S["secX"] + 6, S["secX"] + 30, S["secZ"] - 19, 20.5, 18, "#c4643c", 5, 10, side_cols=5, tijolo=True)
    predio(44 + OFF_X + 30, 70 + OFF_X + 30, -90 + OFF_Z, 30.6, 20, "#c4a898", 9, 8, arch=True, side_cols=6)
    if ID != "cidade": predio(-4 + OFF_X, 12.5 + OFF_X, -66 + OFF_Z, 14.5, 14, "#ece0c4", 4, 6, band="#e6c033", shops=True)
    predio(-40, -14, -48 + OFF_Z, 10, 16, "#d8cebf", 3, 8, shops=True)
    torres()
    if ID == "cidade":
        escritorio()
    for (x, z, s), sd in zip([(5.6, -21, 1), (5.6, -27.5, 0.9), (36.5 + OFF_X, -40.7 + OFF_Z, 1.1), (-12, -43 + OFF_Z, 1.0), (-16, -43.5 + OFF_Z, 1.15), (-9, -40 + OFF_Z, 0.9)], range(6)): arvore(x, z, s, sd + 1)
    poste_luz(5.4, -24.5, -1); poste_luz(-6.2, -30 + OFF_Z, 1)
    if ID == "cidade":
        for z in (12, -2): poste_luz(5.4, z, -1)
        poste_luz(-5.4, 16, 1)
    px, pz = S["pole"]
    cone(px + 0.7, pz - 0.5, 0.9); cone(px + (1.9 if S["extra"] else 1.3), pz - (1.6 if ID == "cidade" else 0.4 if S["extra"] else 0.1), None if ID == "cidade" else 1.3); cone(-2.2, pz - 3.5, None)
    semaforo(12.5 + OFF_X * 0.4, -26 + OFF_Z * 0.4, 7.5)
    poste_pare()
    if "blitz" in S: blitz(*S["blitz"])
    if "car" in S:
        c = S["car"]; carro(c[0], c[1], 0, CORES[c[2]], c[2], tipo="esporte" if c[2] == "vermelho" else "seda")
        c = S["car2"]; carro(c[0], c[1], c[3], CORES[c[2]], c[2], tipo="seda")
        if "white" in S: w = S["white"]; carro(w[0], w[1], w[2], CORES["branco"], "branco", tipo="seda")
        if "taxi" in S: t = S["taxi"]; carro(t[0], t[1], t[2], "#f3c814", "taxi", taxi=True, tipo="seda")

box_uv()
root = bpy.data.objects.new("RAIZ", None); bpy.context.scene.collection.objects.link(root); root.rotation_euler = (math.pi / 2, 0, 0)
for k, d in MATS.items():
    bm = d["bm"]
    if not bm.faces: continue
    if k == "teia":
        nt = d["m"].node_tree; t = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]; nt.links.new(t.outputs["Alpha"], nt.nodes["Principled BSDF"].inputs["Alpha"]); d["m"].surface_render_method = "BLENDED"
    if "alpha" in d:
        d["m"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = d["alpha"]; d["m"].surface_render_method = "BLENDED"
    me = bpy.data.meshes.new(k); bm.to_mesh(me); bm.free(); me.materials.append(d["m"])
    o = bpy.data.objects.new(k, me); bpy.context.scene.collection.objects.link(o); o.parent = root
for k, ms in CUTS.items():
    o = bpy.data.objects[k]
    for i, m in enumerate(ms):
        t = bmesh.new(); bmesh.ops.create_cone(t, cap_ends=True, segments=36, radius1=0.44, radius2=0.44, depth=2.4, matrix=m)
        cm = bpy.data.meshes.new("corte"); t.to_mesh(cm); t.free(); c = bpy.data.objects.new("corte", cm); bpy.context.scene.collection.objects.link(c); c.parent = root
        md = o.modifiers.new("arco%d" % i, "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = c; md.solver = "EXACT"
    bpy.context.view_layer.update(); bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
for c in [o for o in bpy.data.objects if o.name.startswith("corte")]: bpy.data.objects.remove(c)
out = os.path.join(OUT, "cena_%s.glb" % ID)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_apply=True, export_image_format="WEBP", export_image_quality=88)
print("EXPORTADO", out, len(MATS), "materiais")
