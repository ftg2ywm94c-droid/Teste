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
hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.05; L.new(env.outputs["Color"], hs.inputs["Color"]); L.new(hs.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.35
sd = bpy.data.lights.new("sol", "SUN"); sd.energy = 5.2; sd.color = (1.0, 0.90, 0.76); sd.angle = math.radians(1.5)
so = link(bpy.data.objects.new("sol", sd)); dirv = V((-0.55, -0.5, -0.62)).normalized()
so.rotation_euler = dirv.to_track_quat("-Z", "Y").to_euler()

# ---------- chão: asfalto, calçadas, meio-fio, faixas ----------
box("asfalto", (-200, -200, -0.2), (200, 200, 0.0), M["asfalto"])
XR, YA0, YA1, HC = 4.6, 20.0, 29.0, 0.15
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
    x = -XR + 0.6 + k * 1.0; box(f"zebra_b{k}", (x, 17.2, 0), (x + 0.55, 19.6, 0.006), branca)
box("linha_parada", (0.2, 16.5, 0), (XR, 16.8, 0.006), branca)
for k in range(-12, 1):  # eixo da rua B, tracejado amarelo duplo
    y = k * 4.0; box(f"eixo{k}a", (-0.12, y, 0), (-0.02, y + 2.6, 0.006), amarela); box(f"eixo{k}b", (0.02, y, 0), (0.12, y + 2.6, 0.006), amarela)

# ---------- prédios ----------
# Secretaria (verde-água), esquina de lá à direita
H = C.predio("secretaria", -4.5, 16.5, 31.5, 14, 2, 3.7, M["verde"], M, terreo=True, janela=(1.15, 1.9), passo=2.3)
# lateral esquerda da secretaria (aparece na referência)
for a in range(1, 3):
    for k in range(4):
        y = 33.5 + k * 2.8; z0 = a * 3.7 + 0.9
        box(f"sec_lat_{a}{k}", (-4.52, y - 0.6, z0), (-4.3, y + 0.6, z0 + 1.9), M["interior"])
        box(f"sec_latm_{a}{k}", (-4.65, y - 0.7, z0 - 0.1), (-4.5, y + 0.7, z0 + 2.0), M["moldura"])
        plane(f"sec_latv_{a}{k}", 1.2, 1.9, (-4.56, y, z0 + 0.95), (0, 0, -math.pi / 2), M["vidro"])
for k in range(10):  # pilastras escuras entre as janelas
    x = -3.85 + k * 2.3
    if x < 16.2: box(f"sec_pil{k}", (x - 0.13, 31.38, 3.6), (x + 0.13, 31.5, H - 0.45), solid("pilastra", hexc("#0f6f66"), 0.6))
letreiro = plane("letreiro", 14.0, 0.9, (6.0, 31.08, H - 0.28), (0, 0, 0), imgmat("m_letreiro", f"{TEX}/letreiro_dp.png", 0.3, alpha=True, metal=0.6))
# varanda com placar (versão simples nesta etapa; detalhe completo na etapa 2)
box("placar_caixa", (3.6, 29.9, 4.6), (8.4, 31.4, 6.9), solid("placar_verde", hexc("#127a5a"), 0.4), bevel=0.03)
box("placar_moldura", (3.8, 29.86, 4.85), (8.2, 29.9, 6.65), M["moldura"])
box("placar_tela", (4.1, 29.84, 5.05), (7.9, 29.86, 6.45), solid("placar_tela", hexc("#1a1c1c"), 0.3))
box("varanda_piso", (3.2, 29.5, 4.4), (8.8, 31.5, 4.6), M["moldura"], bevel=0.02)
# prédio bege alto atrás, à direita
C.predio("bege", 21.0, 42.0, 50.0, 16, 7, 3.4, M["reboco"], M, terreo=True, janela=(1.0, 1.7), passo=2.4)
# tijolo à esquerda da secretaria (lado de lá da rua A)
C.predio("tijolo1", -24.0, -5.0, 36.0, 12, 3, 3.5, M["tijolo"], M, terreo=True, cor_moldura=solid("verde_corn", hexc("#2f7d4a"), 0.5))
C.predio("tijolo2", -48.0, -29.0, 40.0, 12, 5, 3.4, M["reboco_r"], M, terreo=True)
# arranha-céus no fundo
ar = M["arranha"]
for (x, y, w_, d, h, top) in [(24, 170, 14, 14, 62, "pir"), (48, 190, 16, 16, 82, None), (85, 210, 18, 14, 70, None), (-30, 200, 20, 18, 90, None), (120, 220, 16, 16, 85, None)]:
    box(f"torre{x}", (x - w_ / 2, y - d / 2, 0), (x + w_ / 2, y + d / 2, h), ar)
    box(f"torre{x}_t", (x - w_ / 2 - 0.4, y - d / 2 - 0.4, h), (x + w_ / 2 + 0.4, y + d / 2 + 0.4, h + 1.2), M["moldura"])
    if top == "pir":
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=w_ * 0.72, radius2=0, depth=14, location=(x, y, h + 8.2), rotation=(0, 0, math.pi / 4))
        bpy.context.object.data.materials.append(solid("pir", hexc("#3c5f9e"), 0.25, 0.4))

# ---------- câmeras ----------
CAMS = {
    "q11": dict(p=(-6.2, -8.6, 1.5), alvo=(1.3, 9.9, 2.4), fov=72, agente=(-5.05, -5.2, HC), expr="riso", pp=(-5.3, -2.45), carro=-2.9, carx=-2.3, carrz=0.12),
    "dbg": dict(p=(-3.0, -1.2, 25.0), alvo=(-3.0, -1.19, 0.0), fov=30, carro=-1.2, carx=-2.7, carrz=0.38, agente=(-5.05, -6.35, HC), expr="riso"),
    "q08": dict(p=(-6.46, -6.75, 1.45), alvo=(2.9, 16.4, 4.6), fov=70, agente=(-4.85, -2.95, HC), expr="serio", pp=(-5.3, -2.45), carro=-2.9, carx=-2.3, carrz=0.12),
}
cfg = CAMS[CAM]; PORTA = cfg.get("porta", 0.0)
# ---------- mobiliário ----------
# poste de PARE empilhado (perto da câmera, à esquerda)
PP = tuple(cfg.get("pp", (-8.2, -8.6))) + (HC,)
C.placa_poste("pare1", PP, M, [("pare", 0.85, 0.85, 3.75, 0.0, 0.0, 0.0)] + ([("pare", 0.8, 0.8, 4.1, -0.25, 0.35, 0.5)] if CAM == "q08" else []) + [
                                ("pare", 0.85, 0.85, 2.3, 0.05, 0.0, 0.0), ("todos", 0.7, 0.2, 1.72, 0.0, 0.0, 0.0), ("por_favor", 0.9, 0.42, 1.25, 0.06, -0.06, 0.05)], altura=4.45)
box("pare_base", (PP[0] - 0.3, PP[1] - 0.3, HC), (PP[0] + 0.3, PP[1] + 0.3, HC + 0.05), M["metal"])
caida = plane("pare_caida", 0.8, 0.8, (PP[0] - 0.95, PP[1] - 0.5, HC + 0.012), (math.radians(-90), 0, 0.4), imgmat("m_pare_caida", f"{TEX}/pare.png", 0.35, alpha=True))
C.cone("cone1", (PP[0] + 0.7, PP[1] + 1.6, HC), M, deitado=True, rz=1.2)
C.cone("cone2", (PP[0] + 0.3, PP[1] + 2.4, HC), M, deitado=True, rz=-0.6)
C.cone("cone3", (-5.0, 3.0, 0.0), M)
# semáforo com braço sobre a rua B (esquina de cá, à direita)
MS = (5.6, 19.4, HC); preto = M["preto"]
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
for (px, py, ang) in [(-5.3, 19.4, 0.0), (-5.3, -30.0, 0.0)]:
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
for (tx, ty) in [(-12, 31.0), (-16, 31.5), (13.5, 31.5), (-12, -2)]:
    cyl(f"tr{tx}{ty}", (tx, ty, HC), 0.15, 2.6, tronco)
    for j in range(4):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.1 - j * 0.12, location=(tx + random.uniform(-0.6, 0.6), ty + random.uniform(-0.6, 0.6), HC + 3.0 + j * 0.45))
        bpy.context.object.data.materials.append(folha)

# ---------- carros (modelo CarConcept, CC-BY) ----------
def pintura(nome, cor, metal=0.15):
    m = solid(nome, hexc(cor), 0.42, metal, coat=0.6); m.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = 0.08; return m
vidro_carro = solid("vidro_carro", hexc("#101820"), 0.02, 0.0); vb = vidro_carro.node_tree.nodes["Principled BSDF"]
vb.inputs["Transmission Weight"].default_value = 0.75; vb.inputs["IOR"].default_value = 1.5

def carro(nome, cor, loc, rz=0.0, porta=0.0, cor2="#1c1c1e"):
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=GLB); novos = [o for o in bpy.data.objects if o not in antes]
    raiz = [o for o in novos if o.parent is None][0]
    e = link(bpy.data.objects.new(nome, None)); raiz.parent = e; e.location = loc; e.rotation_euler = (0, 0, rz)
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

if CAM != "q08": carro("vermelho", "#a8001c", (cfg.get("carx", -3.05), cfg.get("carro", -4.6), 0.0), rz=cfg.get("carrz", 0.0), porta=PORTA)
carro("verde", "#3d5a48", (-2.6, 5.0, 0.0) if CAM == "q08" else (-3.05, cfg.get("carro", -4.6) + 7.2, 0.0))
carro("branco", "#e8e8e8", (-14.0, 3.9, 0.0), rz=-math.pi / 2)
carro("amarelo", "#f2c20f", (-8.7, -0.75, 0.0) if CAM == "q08" else (11.0, 22.6, 0.0), rz=-math.pi / 2 if CAM == "q08" else math.pi / 2)

# ---------- agente de trânsito (desenho em plano que olha para a câmera) ----------
def agente(nome, expr, pos, alt=2.0):
    hp = alt * 2048 / 1696; wp = hp / 2
    m = imgmat(f"m_{nome}", f"{TEX}/agente_{expr}.png", 0.6, alpha=True)
    o = plane(nome, wp, hp, (pos[0], pos[1], pos[2] + hp * (1953 - 1024) / 2048), (0, 0, 0), m)
    return o

# ---------- câmera ----------
cd = bpy.data.cameras.new("cam"); cd.sensor_fit = "VERTICAL"; cd.angle = math.radians(cfg["fov"]); cd.clip_end = 1000
cam = link(bpy.data.objects.new("cam", cd)); cam.location = cfg["p"]
cam.rotation_euler = (V(cfg["alvo"]) - V(cfg["p"])).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
ag = agente("agente", cfg["expr"], cfg["agente"])
d = V(cfg["p"]) - ag.location; ag.rotation_euler = (0, 0, math.atan2(d.x, -d.y))  # face −y do plano para a câmera

sc.view_settings.exposure = 0.25
# névoa de distância (céu claro no horizonte, como na referência) + brilho leve
vl = bpy.context.view_layer; vl.use_pass_mist = True; vl.use_pass_z = True
w.mist_settings.start = 25; w.mist_settings.depth = 260; w.mist_settings.falloff = "LINEAR"
sc.use_nodes = True; nt = sc.node_tree; NN = nt.nodes; LL = nt.links
rl = NN["Render Layers"]; comp = NN["Composite"]
mx = NN.new("CompositorNodeMixRGB"); mx.blend_type = "MIX"; mx.inputs[2].default_value = (0.74, 0.84, 0.95, 1)
mm = NN.new("CompositorNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 0.42
lt = NN.new("CompositorNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 3000.0; LL.new(rl.outputs["Depth"], lt.inputs[0])
m2 = NN.new("CompositorNodeMath"); m2.operation = "MULTIPLY"; LL.new(rl.outputs["Mist"], m2.inputs[0]); LL.new(lt.outputs[0], m2.inputs[1])
LL.new(m2.outputs[0], mm.inputs[0]); LL.new(mm.outputs[0], mx.inputs[0]); LL.new(rl.outputs["Image"], mx.inputs[1])
gl = NN.new("CompositorNodeGlare"); gl.glare_type = "FOG_GLOW"; gl.quality = "HIGH"; gl.mix = -0.85; gl.threshold = 0.9; gl.size = 7
hsc = NN.new("CompositorNodeHueSat"); hsc.inputs["Saturation"].default_value = 1.15
LL.new(mx.outputs[0], gl.inputs[0]); LL.new(gl.outputs[0], hsc.inputs["Image"]); LL.new(hsc.outputs["Image"], comp.inputs[0])
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("OK", OUT)
