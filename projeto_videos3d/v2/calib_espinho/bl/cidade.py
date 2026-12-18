# C1 v3: peças da cidade (prédios com janelas de verdade, calçada, rua, placas, semáforo, poste, cones, cavalete)
import bpy, math, random
from mathutils import Vector as V
from base import *

def mats():
    M = {}
    M["asfalto"] = pbr("asfalto", "asphalt_track", 5.0, sat=0.5, val=1.15)
    M["calcada"] = calcada_mat()
    M["meiofio"] = pbr("meiofio", "concrete_wall_008", 1.5, tint=hexc("#d8d6d0"), sat=0.0, val=1.6)  # meio-fio de concreto claro (na referência não é amarelo)
    M["tijolo"] = pbr("tijolo", "brick_wall_09", 1.6, sat=1.15)
    M["verde"] = liso("verde_agua", "#12b8a0")
    M["reboco"] = pbr("reboco", "concrete_wall_008", 8.0, tint=hexc("#cdb4a6"), sat=0.0, val=1.25, nstr=0.2)
    M["reboco_r"] = pbr("reboco_r", "painted_concrete", 3.0, tint=hexc("#d98a6a"), sat=0.2, val=1.1)
    M["moldura"] = solid("moldura", hexc("#f2efe8"), 0.45)
    M["moldura_esc"] = solid("moldura_esc", hexc("#2a2c30"), 0.4, 0.3)
    M["vidro"] = solid("vidro", hexc("#6f8fa8"), 0.04, 0.0); b = M["vidro"].node_tree.nodes["Principled BSDF"]; b.inputs["Specular IOR Level"].default_value = 0.9; b.inputs["Coat Weight"].default_value = 1.0
    M["interior"] = solid("interior", hexc("#3a4048"), 0.9)
    M["metal"] = solid("metal", hexc("#b8bcc2"), 0.3, 1.0)
    M["preto"] = solid("preto_fosco", hexc("#1a1b1e"), 0.5, 0.2)
    M["arranha"] = arranha_mat()
    return M

def liso(nome, cor, rough=0.6):
    """pintura lisa com leve variação (ruído) e textura fina no relevo, como a fachada verde-água da referência"""
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; bs = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35; nz.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*[x * 0.86 for x in hexc(cor)], 1); cr.color_ramp.elements[1].color = (*hexc(cor), 1)
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.65
    L.new(nz.outputs["Fac"], cr.inputs["Fac"]); L.new(cr.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough
    nf = N.new("ShaderNodeTexNoise"); nf.inputs["Scale"].default_value = 40; L.new(tc.outputs["Object"], nf.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; L.new(nf.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m

def calcada_mat():
    m = bpy.data.materials.new("calcada"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; bs = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); br = N.new("ShaderNodeTexBrick"); br.offset = 0.0; br.squash = 1.0
    br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = 1.6; br.inputs["Row Height"].default_value = 1.6; br.inputs["Mortar Size"].default_value = 0.014
    br.inputs["Color1"].default_value = (*hexc("#b4b1ab"), 1); br.inputs["Color2"].default_value = (*hexc("#aeaba5"), 1); br.inputs["Mortar"].default_value = (*hexc("#8a8680"), 1)
    L.new(tc.outputs["Object"], br.inputs["Vector"])
    p = ph_path("concrete_wall_008", "diff"); t = N.new("ShaderNodeTexImage"); t.image = img(p); t.projection = "BOX"
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.4,) * 3; L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], t.inputs["Vector"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "OVERLAY"; mx.inputs["Factor"].default_value = 0.45
    L.new(br.outputs["Color"], mx.inputs[6]); L.new(t.outputs["Color"], mx.inputs[7]); L.new(mx.outputs[2], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.8
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.4; inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    L.new(br.outputs["Fac"], inv.inputs[1]); L.new(inv.outputs[0], bump.inputs["Height"]); L.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m

def arranha_mat():
    m = bpy.data.materials.new("arranha"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; bs = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); br = N.new("ShaderNodeTexBrick"); br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = 1.6; br.inputs["Row Height"].default_value = 3.6; br.inputs["Mortar Size"].default_value = 0.12
    br.inputs["Color1"].default_value = (*hexc("#93a9c2"), 1); br.inputs["Color2"].default_value = (*hexc("#a3b7cc"), 1); br.inputs["Mortar"].default_value = (*hexc("#e4e8ec"), 1)
    L.new(tc.outputs["Object"], br.inputs["Vector"]); L.new(br.outputs["Color"], bs.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.6; rr.inputs["To Max"].default_value = 0.06; L.new(br.outputs["Fac"], rr.inputs["Value"]); L.new(rr.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Metallic"].default_value = 0.3
    return m

def predio(nome, x0, x1, yf, prof, andares, alt_andar, parede, M, terreo=True, cornija=True, janela=(1.1, 1.7), passo=2.6, coll=None, cor_moldura=None, toldo=None, arco=False):
    """fachada virada para −y em y = yf; janelas recuadas com moldura, peitoril, vidro e interior escuro"""
    H = (andares + (1 if terreo else 0)) * alt_andar
    box(nome, (x0, yf, 0), (x1, yf + prof, H), parede, coll=coll)
    mold = cor_moldura or M["moldura"]
    for a in range(1 if terreo else 0, andares + (1 if terreo else 0)):
        z0 = a * alt_andar + 0.9
        box(f"{nome}_faixa{a}", (x0 - 0.04, yf - 0.24, a * alt_andar - 0.12), (x1 + 0.04, yf, a * alt_andar + 0.08), mold, coll=coll)
        n = int((x1 - x0 - 1.0) // passo); off = (x1 - x0 - n * passo) / 2
        for k in range(n):
            cx = x0 + off + passo * (k + 0.5); w, h = janela
            box(f"{nome}_j{a}_{k}_vao", (cx - w / 2, yf - 0.01, z0), (cx + w / 2, yf + 0.4, z0 + h), M["interior"], coll=coll)
            plane(f"{nome}_j{a}_{k}_v", w, h, (cx, yf + 0.22, z0 + h / 2), (0, 0, 0), M["vidro"], coll=coll)
            for (a0, a1, b0, b1) in [(-w / 2 - 0.1, -w / 2, -0.1, h + 0.1), (w / 2, w / 2 + 0.1, -0.1, h + 0.1), (-w / 2 - 0.1, w / 2 + 0.1, h, h + 0.12), (-w / 2, w / 2, h * 0.55 - 0.03, h * 0.55 + 0.03)]:
                box(f"{nome}_j{a}_{k}_m", (cx + a0, yf - 0.06, z0 + b0), (cx + a1, yf + 0.13, z0 + b1), mold, coll=coll)
            box(f"{nome}_j{a}_{k}_mv", (cx - 0.025, yf + 0.08, z0), (cx + 0.025, yf + 0.13, z0 + h), mold, coll=coll)
            if arco:   # topo em arco (prédio bege da referência)
                semidisco(f"{nome}_j{a}_{k}_am", cx, yf - 0.065, z0 + h, w / 2 + 0.12, mold, coll)
                semidisco(f"{nome}_j{a}_{k}_av", cx, yf - 0.07, z0 + h, w / 2, M["vidro"], coll)
            box(f"{nome}_j{a}_{k}_p", (cx - w / 2 - 0.16, yf - 0.16, z0 - 0.12), (cx + w / 2 + 0.16, yf + 0.02, z0), mold, bevel=0.01, coll=coll)
    if cornija:
        box(f"{nome}_corn1", (x0 - 0.3, yf - 0.35, H - 0.1), (x1 + 0.3, yf + prof, H + 0.25), mold, bevel=0.03, coll=coll)
        box(f"{nome}_corn2", (x0 - 0.15, yf - 0.2, H - 0.45), (x1 + 0.15, yf, H - 0.1), mold, coll=coll)
        box(f"{nome}_plat", (x0, yf + 0.1, H + 0.25), (x1, yf + prof, H + 0.9), parede, coll=coll)
    if terreo:
        box(f"{nome}_vitrine", (x0 + 0.5, yf - 0.02, 0.35), (x1 - 0.5, yf + 0.3, alt_andar - 0.6), M["interior"], coll=coll)
        plane(f"{nome}_vitrine_v", x1 - x0 - 1.0, alt_andar - 0.95, ((x0 + x1) / 2, yf + 0.15, (alt_andar - 0.25) / 2), (0, 0, 0), M["vidro"], coll=coll)
        n = max(2, int((x1 - x0) // 2.2))
        for k in range(n + 1):
            x = x0 + 0.5 + (x1 - x0 - 1.0) * k / n; box(f"{nome}_mont{k}", (x - 0.06, yf - 0.05, 0.3), (x + 0.06, yf + 0.16, alt_andar - 0.6), M["moldura_esc"], coll=coll)
        box(f"{nome}_base", (x0 - 0.02, yf - 0.06, 0), (x1 + 0.02, yf + 0.1, 0.35), M["moldura_esc"], coll=coll)
        box(f"{nome}_verga", (x0 - 0.02, yf - 0.12, alt_andar - 0.62), (x1 + 0.02, yf, alt_andar - 0.3), M["moldura_esc"], coll=coll)
    return H

def placa_poste(nome, p, M, placas, altura=3.4, coll=None):
    """poste com placas: (tex, largura, altura, z, rz, ry, dx). Frente com a imagem, costas em metal cinza com o mesmo recorte"""
    cyl(f"{nome}_poste", p, 0.035, altura, M["metal"], coll=coll); cyl(f"{nome}_tampa", (p[0], p[1], p[2] + altura), 0.045, 0.05, M["metal"], coll=coll)
    for (tex, w, h, z, rz, ry, dx) in placas:
        e = bpy.data.objects.new(f"{nome}_{tex}_piv", None); link(e, coll); e.location = (p[0] + dx, p[1], p[2] + z); e.rotation_euler = (0, ry, rz)
        f = plane(f"{nome}_{tex}", w, h, (0, -0.045, 0), (0, 0, 0), imgmat(f"m_{tex}_{nome}", f"{TEX}/{tex}.png", 0.32, alpha=True), coll=coll); f.parent = e
        b = plane(f"{nome}_{tex}_c", w, h, (0, -0.035, 0), (0, 0, math.pi), costas(tex), coll=coll); b.parent = e
        box(f"{nome}_{tex}_bra", (-0.03, -0.04, -0.03), (0.03, 0.0, 0.03), M["metal"], coll=coll).parent = e

_cm = {}
def costas(tex):
    if tex in _cm: return _cm[tex]
    m = bpy.data.materials.new("costas_" + tex); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; bs = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = img(f"{TEX}/{tex}.png"); L.new(t.outputs["Alpha"], bs.inputs["Alpha"])
    bs.inputs["Base Color"].default_value = (*hexc("#9aa0a6"), 1); bs.inputs["Metallic"].default_value = 0.8; bs.inputs["Roughness"].default_value = 0.45
    _cm[tex] = m; return m

def cone(nome, p, M, deitado=False, rz=0.0, coll=None):
    lar = solid("laranja", hexc("#ff5a14"), 0.4, coat=0.3) if "lar" not in M else M["lar"]; M["lar"] = lar
    br = solid("branco_ref", hexc("#f4f4f4"), 0.3) if "bref" not in M else M["bref"]; M["bref"] = br
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.17, radius2=0.03, depth=0.7, location=(0, 0, 0.35)); c = bpy.context.object; c.name = nome; c.data.materials.append(lar)
    for f in c.data.polygons: f.use_smooth = True
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.125, depth=0.12, location=(0, 0, 0.42)); s = bpy.context.object; s.data.materials.append(br)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.02)); b = bpy.context.object; b.scale = (0.42, 0.42, 0.04); b.data.materials.append(M["preto"])
    for o in (s, b): o.parent = c
    c.location = p; c.rotation_euler = (math.pi / 2 if deitado else 0, 0, rz)
    if deitado: c.location = (p[0], p[1], 0.17)
    return c

def semidisco(nome, cx, y, zc, r, mat, coll=None, n=20):
    """meio disco virado para −y (topo de janela em arco)"""
    me = bpy.data.meshes.new(nome); bm = bmesh.new()
    vs = [bm.verts.new((cx + r * math.cos(math.pi * k / n), y, zc + r * math.sin(math.pi * k / n))) for k in range(n + 1)]
    bm.faces.new(vs); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(nome, me), coll); me.materials.append(mat); return o

def secretaria(M, TEX, x0, x1, yf, prof=14.0, alt=3.7, passo=2.4, placar_baia=(5, 6), bandeira_baia=1):
    """Secretaria de Trânsito (cópia do prédio verde-água da referência): fachada lisa verde-água, pilastras marrom-escuras salientes,
    faixas brancas grossas em cada andar, janelas claras com moldura branca e cortina, frisa branca com letras em relevo, cornija branca larga"""
    import bmesh as _b
    andares = 3; H = andares * alt + 1.3  # +1,3 m da frisa do letreiro
    verde = M["verde"]; branco = solid("sec_branco", hexc("#f4f2ea"), 0.4)
    marrom = liso("sec_pilastra", "#4a2e22", 0.55)
    box("sec_corpo", (x0, yf, 0), (x1, yf + prof, H), verde)
    cort = imgmat("sec_cortina", f"{TEX}/cortina.png", 0.8)
    vid = solid("sec_vidro", hexc("#9fb4c6"), 0.03, 0.0, alpha=0.42, coat=1.0)
    n = int(round((x1 - x0) / passo)); ps = (x1 - x0) / n
    # pilastras do térreo ao topo, salientes
    for k in range(n + 1):
        x = x0 + k * ps; w = 0.22 if k in (0, n) else 0.17
        box(f"sec_pil{k}", (x - w, yf - 0.2, 0.0), (x + w, yf + 0.02, H - 0.55), marrom, bevel=0.02)
    # faixas brancas nos andares + base
    for a in range(1, andares):
        box(f"sec_faixa{a}", (x0 - 0.06, yf - 0.28, a * alt - 0.18), (x1 + 0.06, yf, a * alt + 0.16), branco, bevel=0.02)
    box("sec_faixa_topo", (x0 - 0.06, yf - 0.28, andares * alt - 0.14), (x1 + 0.06, yf, andares * alt + 0.1), branco, bevel=0.02)
    # frisa branca do letreiro e cornija larga
    box("sec_frisa", (x0 - 0.02, yf - 0.06, andares * alt + 0.1), (x1 + 0.02, yf, H - 0.3), branco)
    box("sec_corn1", (x0 - 0.45, yf - 0.55, H - 0.3), (x1 + 0.45, yf + prof + 0.3, H), branco, bevel=0.04)
    box("sec_corn2", (x0 - 0.3, yf - 0.4, H - 0.55), (x1 + 0.3, yf, H - 0.3), branco, bevel=0.02)
    box("sec_teto", (x0, yf + 0.2, H), (x1, yf + prof, H + 0.5), verde)
    marr_l = solid("sec_letra", hexc("#5a3c20"), 0.35, 0.5)
    text3d("sec_letreiro", "SECRETARIA DE TRÂNSITO DE BATIDÓPOLIS", ((x0 + x1) / 2, yf - 0.1, andares * alt + 0.62), 0.62, marr_l, extrude=0.05)
    # janelas (andares 1 e 2) e térreo
    for a in range(andares):
        for k in range(n):
            cx = x0 + ps * (k + 0.5)
            if a == 0:
                if k in (n // 2 - 1, n // 2):  # portas de vidro da entrada
                    box(f"sec_porta{k}", (cx - 0.9, yf - 0.01, 0.0), (cx + 0.9, yf + 0.4, 2.7), M["interior"])
                    plane(f"sec_porta{k}_v", 1.8, 2.7, (cx, yf + 0.1, 1.35), (0, 0, 0), vid)
                    box(f"sec_porta{k}_m", (cx - 0.03, yf - 0.02, 0), (cx + 0.03, yf + 0.12, 2.7), M["moldura_esc"])
                    box(f"sec_porta{k}_t", (cx - 0.95, yf - 0.05, 2.7), (cx + 0.95, yf + 0.12, 2.85), M["moldura_esc"])
                    continue
                w, h, z0 = 1.3, 1.8, 0.9
            else:
                w, h, z0 = 1.2, 1.95, a * alt + 0.75
            box(f"sec_j{a}{k}_vao", (cx - w / 2, yf - 0.01, z0), (cx + w / 2, yf + 0.5, z0 + h), M["interior"])
            plane(f"sec_j{a}{k}_c", w, h, (cx, yf + 0.36, z0 + h / 2), (0, 0, 0), cort)
            plane(f"sec_j{a}{k}_v", w, h, (cx, yf + 0.16, z0 + h / 2), (0, 0, 0), vid)
            for (a0, a1, b0, b1) in [(-w / 2 - 0.12, -w / 2, -0.12, h + 0.12), (w / 2, w / 2 + 0.12, -0.12, h + 0.12), (-w / 2 - 0.12, w / 2 + 0.12, h, h + 0.14), (-w / 2, w / 2, h * 0.62 - 0.035, h * 0.62 + 0.035)]:
                box(f"sec_j{a}{k}_m{a0:.2f}{b0:.2f}", (cx + a0, yf - 0.07, z0 + b0), (cx + a1, yf + 0.2, z0 + b1), branco)
            box(f"sec_j{a}{k}_mv", (cx - 0.03, yf + 0.1, z0), (cx + 0.03, yf + 0.2, z0 + h * 0.62), branco)
            box(f"sec_j{a}{k}_p", (cx - w / 2 - 0.2, yf - 0.2, z0 - 0.14), (cx + w / 2 + 0.2, yf + 0.02, z0), branco, bevel=0.015)
            if a == 1 and k == bandeira_baia:
                plane("sec_bandeira", w * 0.86, w * 0.6, (cx, yf + 0.13, z0 + h * 0.72), (0, 0, 0), imgmat("m_bandeira", f"{TEX}/bandeira.png", 0.7))
    # placar com varanda entre as baias pedidas, no 2º andar
    xa = x0 + ps * placar_baia[0] + 0.25; xb = x0 + ps * (placar_baia[1] + 1) - 0.25; zc = alt + 2.1
    box("sec_varanda", (xa - 0.3, yf - 1.6, alt + 0.05), (xb + 0.3, yf, alt + 0.3), branco, bevel=0.03)
    box("sec_placar", (xa, yf - 1.35, zc - 1.25), (xb, yf - 0.25, zc + 1.25), solid("sec_placar_v", hexc("#1c8056"), 0.4), bevel=0.05)
    wp = xb - xa - 0.3; hp = wp * 640 / 1200
    plane("sec_placar_f", wp, hp, ((xa + xb) / 2, yf - 1.37, zc), (0, 0, 0), imgmat("m_placar_dsa", f"{TEX}/placar_dsa.png", 0.35))
    for xx in (xa + 0.1, xb - 0.1): box(f"sec_mao{xx:.0f}", (xx - 0.05, yf - 1.0, alt + 0.3), (xx + 0.05, yf - 0.9, zc - 1.25), M["metal"])
    # lateral esquerda (aparece na referência, na sombra)
    for a in range(1, andares):
        for k in range(4):
            y = yf + 1.6 + k * 3.0; z0 = a * alt + 0.75
            box(f"sec_lat{a}{k}_vao", (x0 - 0.01, y - 0.6, z0), (x0 + 0.4, y + 0.6, z0 + 1.95), M["interior"])
            plane(f"sec_lat{a}{k}_c", 1.2, 1.95, (x0 + 0.3, y, z0 + 0.975), (0, 0, math.pi / 2), cort)
            box(f"sec_lat{a}{k}_m", (x0 - 0.08, y - 0.72, z0 - 0.12), (x0 + 0.02, y + 0.72, z0 + 2.07), branco)
            box(f"sec_lat{a}{k}_vao2", (x0 - 0.09, y - 0.6, z0), (x0 - 0.081, y + 0.6, z0 + 1.95), vid)
        box(f"sec_latfaixa{a}", (x0 - 0.28, yf, a * alt - 0.18), (x0, yf + prof, a * alt + 0.16), branco)
    return H
