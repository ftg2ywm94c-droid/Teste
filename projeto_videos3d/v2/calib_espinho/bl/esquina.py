# C1 v3 (NÃO POSTAR): esquina da cidade, igual aos quadros 8 s e 11 s da referência.
# uso: blender -b --python esquina.py -- <saida.png> <camera: q11|q08> [amostras] [largura]
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector as V, Quaternion as Q, Euler
from base import *
import cidade as C

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/esquina.png"; CAM = argv[1] if len(argv) > 1 else "q11"
SPP = int(argv[2]) if len(argv) > 2 else 24; LARG = int(argv[3]) if len(argv) > 3 else 540

sc = reset(); sc.cycles.samples = SPP; sc.render.resolution_x = LARG; sc.render.resolution_y = LARG * 16 // 9
M = C.mats()
GLB = "/home/user/Teste/teste_xavier/public/calib/carro_conceito.glb"
HDR = "/home/user/Teste/teste_xavier/public/carteiro/ph/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky_2k.hdr"

# ---------- céu e sol ----------
w = bpy.data.worlds.new("mundo"); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links
bg = N["Background"]; env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(HDR)
tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(150))
L.new(tc.outputs["Generated"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], env.inputs["Vector"])
hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.8; L.new(env.outputs["Color"], hs.inputs["Color"]); L.new(hs.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.5   # fill do céu mais forte: sombra azulada clara, nunca preta
# o céu visto pela câmera é claro e lavado como na referência (azul-pastel com nuvem fina); a luz da cena continua vindo do HDRI
hc = N.new("ShaderNodeHueSaturation"); hc.inputs["Saturation"].default_value = 0.85; hc.inputs["Value"].default_value = 1.4; L.new(env.outputs["Color"], hc.inputs["Color"])
pastel = N.new("ShaderNodeMix"); pastel.data_type = "RGBA"; pastel.inputs["Factor"].default_value = 0.65
L.new(hc.outputs["Color"], pastel.inputs[6]); pastel.inputs[7].default_value = (*hexc("#8ea4dc"), 1)
lp = N.new("ShaderNodeLightPath"); bgc = N.new("ShaderNodeBackground"); bgc.inputs["Strength"].default_value = 0.95; L.new(pastel.outputs[2], bgc.inputs["Color"])
ms = N.new("ShaderNodeMixShader"); L.new(lp.outputs["Is Camera Ray"], ms.inputs[0]); L.new(bg.outputs[0], ms.inputs[1]); L.new(bgc.outputs[0], ms.inputs[2])
L.new(ms.outputs[0], N["World Output"].inputs["Surface"])
sd = bpy.data.lights.new("sol", "SUN"); sd.energy = 9.0; sd.color = (1.0, 0.90, 0.76); sd.angle = math.radians(1.5)
so = link(bpy.data.objects.new("sol", sd)); dirv = V((-0.75, -0.3, -0.55)).normalized()  # sol da direita e um pouco atrás (como na referência): sombra longa para a esquerda e para a câmera
so.rotation_euler = dirv.to_track_quat("-Z", "Y").to_euler()

# ---------- chão: asfalto, calçadas, meio-fio, faixas ----------
box("asfalto", (-200, -200, -0.2), (200, 200, 0.0), M["asfalto"])
DY = cfg_dy = {"q08": 2.0}.get(CAM, 12.0)  # profundidade: tudo da rua A para lá fica 12 m mais longe (a referência tem muito mais fundo)
XR, YA0, YA1, HC = 4.6, 20.0 + DY, 29.0 + DY, 0.15
branca = solid("tinta_branca", hexc("#f2f2ee"), 0.55)
YC0, YC1 = -2.0, 6.0  # rua C (lateral, à esquerda do poste de PARE)
blocos = [(-200, -XR, -200, YC0), (-200, -XR, YC1, YA0), (XR, 200, -200, YA0), (-200, 200, YA1, 200)]
for i, (x0, x1, y0, y1) in enumerate(blocos):
    box(f"calcada{i}", (x0, y0, 0), (x1, y1, HC - 0.01), M["calcada"])
    bordas = []
    if abs(x1) < 199: bordas.append((x1 - 0.18, x1, y0, y1))
    if abs(x0) < 199: bordas.append((x0, x0 + 0.18, y0, y1))
    if abs(y1) < 199: bordas.append((x0, x1, y1 - 0.18, y1))
    if abs(y0) < 199: bordas.append((x0, x1, y0, y0 + 0.18))
    for k, (a, b, c, d) in enumerate(bordas):
        box(f"meiofio{i}_{k}", (max(a, -120), max(c, -120), 0), (min(b, 120), min(d, 120), HC), M["meiofio"], bevel=0.02)
for k in range(7):  # faixa de pedestres na rua C, junto da esquina
    y = YC0 + 0.6 + k * 1.0; box(f"zebra_c{k}", (-7.6, y, 0), (-5.2, y + 0.55, 0.006), branca)
amarela = solid("tinta_amarela", hexc("#f2c418"), 0.55)
for k in range(9):  # faixa de pedestres atravessando a rua B
    x = -XR + 0.6 + k * 1.0; box(f"zebra_b{k}", (x, 17.2 + DY, 0), (x + 0.55, 19.6 + DY, 0.006), branca)
box("linha_parada", (0.2, 16.5 + DY, 0), (XR, 16.8 + DY, 0.006), branca)
for k in range(-12, 1):  # eixo da rua B, tracejado amarelo duplo
    y = k * 4.0; box(f"eixo{k}a", (-0.12, y, 0), (-0.02, y + 2.6, 0.006), amarela); box(f"eixo{k}b", (0.02, y, 0), (0.12, y + 2.6, 0.006), amarela)

# ---------- prédios ----------
# Secretaria (verde-água): cópia do prédio da referência, desenhada peça por peça em cidade.secretaria (9 baias de 2,4 m)
SX = {"q08": 4.0}.get(CAM, 14.0)
H = C.secretaria(M, TEX, SX, SX + 21.6, 31.5 + DY)
# prédio bege alto atrás, à direita
C.predio("bege", 44.0, 70.0, 58.0 + DY, 16, 8, 3.4, M["reboco"], M, terreo=True, janela=(1.0, 1.5), passo=2.4, arco=True)
# tijolo à esquerda da secretaria (lado de lá da rua A)
if CAM != "q08": C.predio("tijolo1", -24.0, -5.0, 36.0 + DY, 12, 3, 3.5, M["tijolo"], M, terreo=True, cor_moldura=solid("verde_corn", hexc("#2f7d4a"), 0.5))
# prédio creme com último andar amarelo, à esquerda da Secretaria (aparece entre o poste e a Secretaria na referência)
if CAM != "q08": C.predio("creme", -4.0, 12.5, 54.0 + DY, 14, 5, 3.4, C.liso("creme", "#e9dfc4", 0.7), M, terreo=True, janela=(1.0, 1.6), passo=2.3, cor_moldura=solid("creme_m", hexc("#f3c94a"), 0.5))
C.predio("tijolo2", -48.0, -29.0, 40.0 + DY, 12, 5, 3.4, M["reboco_r"], M, terreo=True)
# arranha-céus no fundo
ar = M["arranha"]
for (x, y, w_, d, h, top) in [(-10, 152, 22, 22, 80, None), (68, 234, 16, 16, 66, "pir"), (99, 217, 16, 16, 80, None), (140, 280, 18, 14, 95, None), (30, 280, 20, 18, 110, None), (190, 320, 16, 16, 120, None), (-30, 330, 22, 20, 100, None), (240, 360, 20, 20, 130, None)]:
    box(f"torre{x}", (x - w_ / 2, y - d / 2, 0), (x + w_ / 2, y + d / 2, h), ar)
    box(f"torre{x}_t", (x - w_ / 2 - 0.4, y - d / 2 - 0.4, h), (x + w_ / 2 + 0.4, y + d / 2 + 0.4, h + 1.2), M["moldura"])
    if top == "pir":
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=w_ * 0.72, radius2=0, depth=14, location=(x, y, h + 8.2), rotation=(0, 0, math.pi / 4))
        bpy.context.object.data.materials.append(solid("pir", hexc("#3c5f9e"), 0.25, 0.4))


# ---------- detalhe de rua: toldos, letreiros de loja, ar-condicionado, remendos, marca de pneu ----------
def toldo(nome, x0, x1, yf, z, tex, prof=1.3):
    o = plane(nome, x1 - x0, prof, ((x0 + x1) / 2, yf - prof / 2 * math.cos(0.45), z - prof / 2 * math.sin(0.45)), (math.pi / 2 - 0.45, 0, 0), imgmat("m_" + tex + nome, f"{TEX}/{tex}.png", 0.6, alpha=True))
    box(nome + "_sanefa", (x0, yf - prof * math.cos(0.45) - 0.02, z - prof * math.sin(0.45) - 0.28), (x1, yf - prof * math.cos(0.45), z - prof * math.sin(0.45)), solid(nome + "_san", hexc("#c82828" if "verm" in tex else "#227848"), 0.6))
    for x in (x0 + 0.1, x1 - 0.1): cyl(nome + f"_braco{x:.0f}", (x, yf - 0.05, z - 0.05), 0.02, 0.05, M["metal"])
def letreiro_loja(nome, cx, yf, z, w, tex):
    box(nome + "_caixa", (cx - w / 2 - 0.05, yf - 0.14, z - w * 0.1125 - 0.05), (cx + w / 2 + 0.05, yf, z + w * 0.1125 + 0.05), M["moldura_esc"])
    plane(nome, w, w * 0.225, (cx, yf - 0.15, z), (0, 0, 0), imgmat("m_" + tex, f"{TEX}/{tex}.png", 0.4))
def ar_cond(nome, x, yf, z):
    box(nome, (x - 0.4, yf - 0.32, z), (x + 0.4, yf, z + 0.5), solid("ar_branco", hexc("#e9e9e4"), 0.5), bevel=0.02)
    for k in range(6): box(nome + f"_g{k}", (x - 0.32, yf - 0.335, z + 0.08 + k * 0.06), (x + 0.32, yf - 0.32, z + 0.1 + k * 0.06), solid("ar_grade", hexc("#9a9c9e"), 0.5))
    cyl(nome + "_cano", (x + 0.3, yf - 0.05, z - 0.6), 0.012, 0.6, M["metal"])
toldo("toldo_pizza", 46.0, 54.0, 58.0 + DY, 2.75, "toldo_vermelho"); letreiro_loja("placa_pizza", 50.0, 57.95 + DY, 3.05 + 0.0, 7.0, "loja_pizza")
toldo("toldo_auto", -13.0, -6.0, 36.0 + DY, 2.8, "toldo_verde"); letreiro_loja("placa_auto", -9.5, 35.95 + DY, 3.1, 6.5, "loja_autoescola")
# (sem ar-condicionado na Secretaria: a fachada da referência é limpa)
for (k, a) in [(0, 1), (3, 2), (5, 1), (2, 4), (6, 3), (1, 5)]:
    ar_cond(f"ar_bege{k}{a}", 44.0 + 1.5 + 2.4 * (k + 0.5), 58.0 + DY, a * 3.4 + 0.15)
remendo = pbr("remendo", "asphalt_track", 3.0, sat=0.3, val=0.62)
for i, (x0, y0, x1, y1) in enumerate([(-2.2, -9.5, -0.6, -8.2), (0.6, 1.0, 2.4, 2.6), (-9.0, -1.2, -7.9, 0.5), (1.2, -12.0, 3.4, -10.6), (-1.8, 9.0, -0.4, 10.2)]):
    box(f"remendo{i}", (x0, y0, 0), (x1, y1, 0.004), remendo)
for i, (x, y, rz, comp) in enumerate([(-1.0, -4.0, 0.12, 5.0), (1.6, -2.0, -0.08, 6.0), (-6.5, 2.2, 1.45, 4.0)]):
    plane(f"pneu{i}", 0.6, comp, (x, y, 0.007), (-math.pi / 2, 0, rz), imgmat(f"m_pneu{i}", f"{TEX}/pneu.png", 0.7, alpha=True))

# ---------- câmeras ----------
CAMS = {
    "q11": dict(p=(-6.77, -8.08, 1.39), alvo=(4.13, 8.68, 1.93), fov=75, agente=(-5.05, -5.2, HC), expr="feliz_aponta", pp=(-5.6, -2.69), carro=-3.57, carx=-3.15, carrz=0.0),  # pose resolvida a partir de 6 pontos da referência (fit11.py), lente mais aberta como no estilo medido
    "dbg": dict(p=(-12.0, -14.0, 9.0), alvo=(-5.05, -5.2, 0.5), fov=40, carro=-2.9, carx=-2.3, carrz=0.12, agente=(-5.05, -5.2, HC), expr="feliz_aponta", pp=(-5.3, -2.45)),
    "q08": dict(p=(-6.95, -6.89, 1.44), alvo=(-0.35, 11.94, 2.82), fov=70, agente=(-5.05, -3.1, HC), expr="raiva_dobrado", pp=(-6.19, -2.45), carro=3.94, carx=-3.15, carrz=0.0),  # pose resolvida a partir da referência (fit08.py)
}
cfg = CAMS[CAM]; PORTA = cfg.get("porta", 0.0)
# ---------- mobiliário ----------
# poste de PARE empilhado (perto da câmera, à esquerda)
PP = tuple(cfg.get("pp", (-8.2, -8.6))) + (HC,)
C.placa_poste("pare1", PP, M, [("pare", 0.85, 0.85, 3.75, 0.0, 0.0, 0.0)] + ([("pare", 0.8, 0.8, 4.1, -0.25, 0.35, 0.5)] if CAM == "q08" else []) + [
                                ("pare", 0.85, 0.85, 2.3, 0.05, 0.0, 0.0), ("todos", 0.7, 0.2, 1.72, 0.0, 0.0, 0.0), ("por_favor", 0.9, 0.42, 1.25, 0.06, -0.06, 0.05)], altura=4.45)
cz = plane("cartaz", 0.36, 0.48, (PP[0], PP[1] - 0.045, HC + 0.72), (0, 0, 0.05), imgmat("m_cartaz", f"{TEX}/cartaz.png", 0.7))
box("pare_base", (PP[0] - 0.3, PP[1] - 0.3, HC), (PP[0] + 0.3, PP[1] + 0.3, HC + 0.05), M["metal"])
caida = plane("pare_caida", 0.8, 0.8, (PP[0] - 0.95, PP[1] - 0.5, HC + 0.012), (math.radians(-90), 0, 0.4), imgmat("m_pare_caida", f"{TEX}/pare.png", 0.35, alpha=True))
C.cone("cone1", (PP[0] + 0.7, PP[1] + 1.6, HC), M, deitado=True, rz=1.2)
C.cone("cone2", (PP[0] + 0.3, PP[1] + 2.4, HC), M, deitado=True, rz=-0.6)
C.cone("cone3", (-5.0, 3.0, 0.0), M)
# semáforo com braço sobre a rua B (esquina de cá, à direita)
MS = (12.5, 26.0, HC); preto = M["preto"]
cyl("sem_mastro", MS, 0.13, 6.2, preto); box("sem_braco", (-1.5, MS[1] - 0.09, 5.8), (MS[0], MS[1] + 0.09, 5.98), preto)
vermelho = solid("luz_verm", hexc("#300806"), 0.3, emit=hexc("#ff2a1a"), estr=0.0)
verde_on = solid("luz_verde", hexc("#0a3010"), 0.3, emit=hexc("#2aff6a"), estr=18.0)
amar = solid("luz_amar", hexc("#302606"), 0.3)
for (x, nm) in [(1.6, "a"), (-1.0, "b"), (MS[0], "c")]:
    z0 = 4.1 if nm != "c" else 3.0
    box(f"sem_{nm}", (x - 0.2, MS[1] - 0.22, z0), (x + 0.2, MS[1] + 0.12, z0 + 1.2), preto, bevel=0.03)
    for j, m in enumerate([vermelho, amar, verde_on]):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=(x, MS[1] - 0.2, z0 + 0.95 - j * 0.37)); bpy.context.object.scale.y = 0.4; bpy.context.object.data.materials.append(m)
        box(f"sem_{nm}_v{j}", (x - 0.15, MS[1] - 0.42, z0 + 1.03 - j * 0.37), (x + 0.15, MS[1] - 0.22, z0 + 1.06 - j * 0.37), preto)
plane("placa_rua", 1.6, 0.36, (3.6, MS[1] - 0.12, 6.35), (0, 0, 0), imgmat("m_rua", f"{TEX}/rua.png", 0.3))
cyl("rua_haste", (3.6, MS[1], 5.98), 0.02, 0.2, preto)
# poste de luz (esquina de lá, à esquerda)
for (px, py, ang) in [(5.4, 24.5, 0.0), (-5.3, -30.0, 0.0)]:
    cyl(f"luz_poste{py}", (px, py, HC), 0.1, 7.5, M["metal"], r2=0.07)
    box(f"luz_braco{py}", (px, py - 0.05, 7.4), (px + 2.2, py + 0.05, 7.5), M["metal"])
    box(f"luz_cabeca{py}", (px + 1.8, py - 0.2, 7.3), (px + 2.6, py + 0.2, 7.45), M["metal"], bevel=0.03)
# cavalete da blitz do cinto (à direita, na rua)
BX = (-0.4, 1.2) if CAM == "q08" else (40.0, 2.8)
for dx in (-1.25, 1.25):
    for dy in (-0.25, 0.25):
        o = box(f"cav_perna{dx}{dy}", (-0.03, -0.03, 0), (0.03, 0.03, 1.15), M["metal"]); o.location = (BX[0] + dx, BX[1] + dy * 0.2, 0); o.rotation_euler = (math.copysign(0.22, dy), 0, 0)
for z in (0.55, 0.9):
    plane(f"cav_tabua{z}", 2.8, 0.26, (BX[0], BX[1] - 0.05, z), (0, 0, 0), imgmat("m_listras", f"{TEX}/listras.png", 0.4))
    plane(f"cav_tabuab{z}", 2.8, 0.26, (BX[0], BX[1] + 0.05, z), (0, 0, math.pi), imgmat("m_listras", f"{TEX}/listras.png", 0.4))
cyl("blitz_haste", (BX[0] - 1.0, BX[1], 0), 0.025, 2.4, M["metal"]); cyl("blitz_haste2", (BX[0] + 0.2, BX[1], 0), 0.025, 2.4, M["metal"])
plane("blitz_placa", 1.5, 1.17, (BX[0] - 0.4, BX[1] - 0.06, 1.85), (0, 0, 0), imgmat("m_blitz", f"{TEX}/blitz.png", 0.35))
# árvores simples ao longe
folha = solid("folha", hexc("#5b8f2e"), 0.8); tronco = solid("tronco", hexc("#5a4030"), 0.9)
for (tx, ty) in [(-12, 31.0 + DY), (-16, 31.5 + DY), (26.0, 31.5 + DY), (-12, -2), (5.6, 21.0), (5.6, 27.5)]:
    cyl(f"tr{tx}{ty}", (tx, ty, HC), 0.15, 2.6, tronco)
    for j in range(4):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.1 - j * 0.12, location=(tx + random.uniform(-0.6, 0.6), ty + random.uniform(-0.6, 0.6), HC + 3.0 + j * 0.45))
        bpy.context.object.data.materials.append(folha)

# ---------- carros (modelo CarConcept, CC-BY) ----------
def pintura(nome, cor, metal=0.15):
    m = solid(nome, hexc(cor), 0.42, metal, coat=0.6); m.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = 0.08; return m
vidro_carro = solid("vidro_carro", hexc("#101820"), 0.02, 0.0); vb = vidro_carro.node_tree.nodes["Principled BSDF"]
vb.inputs["Transmission Weight"].default_value = 0.75; vb.inputs["IOR"].default_value = 1.5

# o pneu do modelo desce 9,45 cm abaixo do aro; sobe o carro para o pneu só encostar (0,45 cm de amassado)
ASSENTO = 0.09
def carro(nome, cor, loc, rz=0.0, porta=0.0, cor2="#1c1c1e"):
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=GLB); novos = [o for o in bpy.data.objects if o not in antes]
    raiz = [o for o in novos if o.parent is None][0]
    e = link(bpy.data.objects.new(nome, None)); raiz.parent = e; e.location = (loc[0], loc[1], loc[2] + ASSENTO); e.rotation_euler = (0, 0, rz)
    p1 = pintura(f"{nome}_p1", cor); p2 = solid(f"{nome}_p2", hexc(cor2), 0.35, coat=0.6)
    for o in novos:
        if o.type != "MESH": continue
        if "License" in o.name or "Emblem" in o.name: o.hide_render = True; continue
        for s in o.material_slots:
            if s.material is None: continue
            n = s.material.name
            if n.startswith("Paint 1"): s.material = p1
            elif n.startswith("Paint 2"): s.material = p2
            elif n.startswith("Glass"): s.material = vidro_carro
    if porta:
        pt = [o for o in novos if o.name.startswith("porta")][0]
        pt.rotation_mode = "QUATERNION"; pt.rotation_quaternion = pt.rotation_quaternion @ Q((0, 0, 1), -porta)
    return e

if CAM != "q08": carro("vermelho", "#8a0346", (cfg.get("carx", -3.05), cfg.get("carro", -4.6), 0.0), rz=cfg.get("carrz", 0.0), porta=PORTA)
carro("verde", "#3d5a48", (cfg["carx"], cfg["carro"], 0.0) if CAM == "q08" else (-3.05, cfg.get("carro", -4.6) + 7.2, 0.0))
carro("branco", "#e8e8e8", (-14.0, 3.9, 0.0), rz=-math.pi / 2)
tx = carro("amarelo", "#f5cf14", (-9.6, -0.2, 0.0) if CAM == "q08" else (11.0, 22.6 + DY, 0.0), rz=-math.pi / 2 if CAM == "q08" else math.pi / 2)
# táxi da referência: faixa xadrez dos dois lados e luminoso no teto
for lado in (1, -1):
    fx_ = plane(f"taxi_xadrez{lado}", 3.0, 0.14, (lado * 1.13, -0.1, 0.8), (0, 0, lado * math.pi / 2), imgmat(f"m_xadrez{lado}", f"{TEX}/xadrez.png", 0.5)); fx_.parent = tx
lum = box("taxi_luminoso", (-0.32, -0.55, 1.2), (0.32, -0.3, 1.42), solid("taxi_lum", hexc("#f4f0e0"), 0.4), bevel=0.03); lum.parent = tx
for lado in (1, -1):
    tl = plane(f"taxi_txt{lado}", 0.6, 0.2, (lado * 0.33, -0.425, 1.31), (0, 0, lado * math.pi / 2), imgmat(f"m_taxi{lado}", f"{TEX}/taxi.png", 0.4)); tl.parent = tx

# ---------- agente de trânsito (desenho em plano que olha para a câmera) ----------
import json
SPR = json.load(open(f"{TEX}/agente.json"))
ALT = 1.7
def desenho(nome, path, forca=2.6):
    """material do desenho: emissão pura (o volume já vem pintado no PNG), recorte pelo alfa; não escurece com sombra"""
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; N2 = nt.nodes; L2 = nt.links
    for n in list(N2): N2.remove(n)
    t = N2.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); t.interpolation = "Cubic"
    hsd = N2.new("ShaderNodeHueSaturation"); hsd.inputs["Saturation"].default_value = 1.8; L2.new(t.outputs["Color"], hsd.inputs["Color"])   # compensa o AgX que lava a cor clara
    em = N2.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = forca; L2.new(hsd.outputs["Color"], em.inputs["Color"])
    tr = N2.new("ShaderNodeBsdfTransparent"); mx2 = N2.new("ShaderNodeMixShader"); L2.new(t.outputs["Alpha"], mx2.inputs[0])
    L2.new(tr.outputs[0], mx2.inputs[1]); L2.new(em.outputs[0], mx2.inputs[2])
    out = N2.new("ShaderNodeOutputMaterial"); L2.new(mx2.outputs[0], out.inputs["Surface"])
    return m

def agente(nome, expr, pos, alt=ALT):
    """plano do desenho: a sola do pé (linha SPR['pe']) fica exatamente na altura do chão em pos[2]"""
    hp = alt * SPR["H"] / (SPR["pe"] - SPR["topo"]); wp = hp * SPR["W"] / SPR["H"]
    m = desenho(f"m_{nome}", f"{TEX}/agente_{expr}.png")
    z = pos[2] - 0.01 + hp * (SPR["pe"] - SPR["H"] / 2) / SPR["H"]
    o = plane(nome, wp, hp, (pos[0], pos[1], z), (0, 0, 0), m); o.visible_shadow = False
    # sombra: cópia invisível para a câmera, virada para o sol, que projeta a silhueta inteira no chão
    sh = plane(nome + "_sombra", wp, hp, (pos[0], pos[1], z), (0, 0, math.atan2(-dirv.x, dirv.y)), m)
    sh.visible_camera = False; sh.visible_glossy = False; sh.visible_diffuse = False; sh.visible_transmission = False
    # sombra de contato escura embaixo das bolinhas dos pés
    mc = bpy.data.materials.new("contato"); mc.use_nodes = True; nc = mc.node_tree; bc = nc.nodes["Principled BSDF"]
    bc.inputs["Base Color"].default_value = (0.01, 0.01, 0.015, 1); bc.inputs["Roughness"].default_value = 1.0
    gr = nc.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"; tcc = nc.nodes.new("ShaderNodeTexCoord")
    nc.links.new(tcc.outputs["Object"], gr.inputs["Vector"]); rmp = nc.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].color = (0, 0, 0, 1); rmp.color_ramp.elements[1].position = 0.6; rmp.color_ramp.elements[1].color = (0.75, 0.75, 0.75, 1)
    nc.links.new(gr.outputs["Fac"], rmp.inputs["Fac"]); nc.links.new(rmp.outputs["Color"], bc.inputs["Alpha"])
    fx = wp * 155 / SPR["W"]   # pé do desenho a ±155 px do centro (canvas 1200, personagem antigo)
    for i, s_ in enumerate((-1, 1)):
        bpy.ops.mesh.primitive_circle_add(vertices=24, radius=1.0, fill_type="NGON", location=(0, 0, 0))
        c = bpy.context.object; c.name = f"contato_{nome}_{i}"; c.data.materials.append(mc); c.scale = (0.075, 0.05, 1)
        c["lado"] = s_; c["fx"] = fx; c.visible_shadow = False
    return o

# ---------- câmera ----------
cd = bpy.data.cameras.new("cam"); cd.sensor_fit = "VERTICAL"; cd.angle = math.radians(cfg["fov"]); cd.clip_end = 1000
cam = link(bpy.data.objects.new("cam", cd)); cam.location = cfg["p"]
cam.rotation_euler = (V(cfg["alvo"]) - V(cfg["p"])).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
ag = agente("agente", cfg["expr"], cfg["agente"])
d = V(cfg["p"]) - ag.location; ag.rotation_euler = (0, 0, math.atan2(d.x, -d.y))  # face −y do plano para a câmera
for c in [o for o in bpy.data.objects if o.name.startswith("contato_agente")]:   # sombra de contato na posição de cada pé
    rz = ag.rotation_euler.z; c.location = (cfg["agente"][0] + c["lado"] * c["fx"] * math.cos(rz), cfg["agente"][1] + c["lado"] * c["fx"] * math.sin(rz), cfg["agente"][2] + 0.003)

# profundidade de campo leve, foco no agente (primeiro plano e fundo desfocam um pouco)
cd.dof.use_dof = False  # referência: tudo nítido, sem desfoque de fundo; cd.dof.focus_object = ag; cd.dof.aperture_fstop = 5.6
sc.view_settings.exposure = 1.1  # medido: L50 da referência ≈ 66 (lab.py)
# névoa de distância (céu claro no horizonte, como na referência) + brilho leve
vl = bpy.context.view_layer; vl.use_pass_mist = True; vl.use_pass_z = True
w.mist_settings.start = 12; w.mist_settings.depth = 300; w.mist_settings.falloff = "LINEAR"
sc.use_nodes = True; nt = sc.node_tree; NN = nt.nodes; LL = nt.links
rl = NN["Render Layers"]; comp = NN["Composite"]
mx = NN.new("CompositorNodeMixRGB"); mx.blend_type = "MIX"; mx.inputs[2].default_value = (0.74, 0.84, 0.95, 1)
mm = NN.new("CompositorNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 0.3
lt = NN.new("CompositorNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 3000.0; LL.new(rl.outputs["Depth"], lt.inputs[0])
m2 = NN.new("CompositorNodeMath"); m2.operation = "MULTIPLY"; LL.new(rl.outputs["Mist"], m2.inputs[0]); LL.new(lt.outputs[0], m2.inputs[1])
LL.new(m2.outputs[0], mm.inputs[0]); LL.new(mm.outputs[0], mx.inputs[0]); LL.new(rl.outputs["Image"], mx.inputs[1])
gl = NN.new("CompositorNodeGlare"); gl.glare_type = "FOG_GLOW"; gl.quality = "HIGH"; gl.mix = -0.85; gl.threshold = 0.9; gl.size = 7
hsc = NN.new("CompositorNodeHueSat"); hsc.inputs["Saturation"].default_value = 1.35
LL.new(mx.outputs[0], gl.inputs[0]); LL.new(gl.outputs[0], hsc.inputs["Image"]); cb = NN.new("CompositorNodeColorBalance"); cb.correction_method = "LIFT_GAMMA_GAIN"   # sombra e meio-tom puxados para o lilás-azulado da referência
cb.lift = (0.96, 0.96, 1.07); cb.gamma = (0.99, 0.98, 1.05); cb.gain = (1.03, 1.0, 0.97)
LL.new(hsc.outputs["Image"], cb.inputs["Image"]); LL.new(cb.outputs["Image"], comp.inputs[0])
if len(argv) > 4 and argv[4] == "pen":
    import penetracao; penetracao.teste(CAM, cfg, ALT, HC, OUT); raise SystemExit
sc.render.filepath = OUT
# o desenho do personagem não passa pelo mapeamento de cor da cena (o AgX acinzenta o branco): a cena sai com o plano dele,
# e compor.py cola o PNG por cima com a cor exata, projetando cada pixel no plano (geometria exata, sem passe de UV)
bpy.context.view_layer.update()
json.dump({"cam": [list(r) for r in cam.matrix_world], "angulo": cd.angle, "res": [sc.render.resolution_x, sc.render.resolution_y],
           "plano": [list(r) for r in ag.matrix_world], "w": ag.dimensions.x, "h": ag.dimensions.z,
           "sprite": f"{TEX}/agente_{cfg['expr']}.png"}, open(OUT[:-4] + "_desenho.json", "w"))
bpy.ops.render.render(write_still=True)
print("OK", OUT)
