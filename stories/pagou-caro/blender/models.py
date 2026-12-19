"""Ele pagou caro pra perder: objetos-herói modelados no Blender 5.2.6 LTS (versão oficial) e exportados como .npz.

Convenção (igual à vila): X = direita, Y = frente da pista (Z da engine), Z = cima. Cada face leva o número do material
do visual pintado (look.glsl): 102 asfalto, 101 acostamento, 103 faixa branca, 104 faixa amarela, 105 concreto,
107 vermelho do posto, 108 metal claro, 109 borracha/escuro, 110 vidro, 111 lâmpada, 112 madeira, 113 amarelo de máquina,
114 pedra, 116 copa, 117 tronco, 119 laranja, 120 moeda, 121 papel, 123 cor da cabine, 124 amarelo de placa,
125 branco refletivo, 126 letreiro que acende, 127 vitrine, 128 sofá, 129 parede, 130 telhado, 131 planta azul.
As rachaduras da pista são animadas no shader (uniform crack), sobre o asfalto modelado aqui.

Uso: cd stories/pagou-caro/blender && blender -b --factory-startup --python models.py
"""

import math
from pathlib import Path

import bpy  # noqa: I001  (bpy first: it provides bmesh and mathutils)
import bmesh
import numpy as np
from mathutils import Vector

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat_slot(obj, k):
    name = f"k{k}"
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    names = [s.name if s else None for s in obj.data.materials]  # 5.2: a boolean can leave an empty slot
    if name not in names:
        obj.data.materials.append(m)
        names.append(name)
    return names.index(name)


def set_mat(obj, k):
    i = mat_slot(obj, k)
    for p in obj.data.polygons:
        p.material_index = i


def rounded_box(name, size, loc, bevel, segs=4, k=32):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new("bevel", "BEVEL")
    b.width, b.segments, b.limit_method = bevel, segs, "NONE"
    set_mat(o, k)
    return o


def cylinder(name, r, depth, loc, rot=(0, 0, 0), k=8, verts=24, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object
    o.name = name
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.limit_method = bevel, 3, "NONE"
    set_mat(o, k)
    return o


def boolean(target, cutter, op="DIFFERENCE"):
    m = target.modifiers.new("bool", "BOOLEAN")
    m.object, m.operation, m.solver = cutter, op, "EXACT"
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def export(name, smooth_angle=40):
    deps = bpy.context.evaluated_depsgraph_get()
    P, N, T, K = [], [], [], []
    base = 0
    for o in bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(deps)
        me = ev.to_mesh()
        me.transform(o.matrix_world)
        me.calc_loop_triangles()
        slots = [int(s.name[1:]) if s and s.name.startswith("k") else 32 for s in o.data.materials] or [32]
        # split normals: one vertex per loop so hard edges stay hard
        cos = smooth_angle * math.pi / 180
        for tri in me.loop_triangles:
            fn = Vector(tri.normal)
            for li, vi in zip(tri.loops, tri.vertices):
                v = me.vertices[vi]
                vn = Vector(v.normal)
                n = vn if vn.dot(fn) > math.cos(math.radians(smooth_angle)) else fn
                x, y, z = v.co
                P.append((x, z, y))
                N.append((n.x, n.z, n.y))
                K.append(slots[min(tri.material_index, len(slots) - 1)])
            T.append((base + 0, base + 2, base + 1))  # axis swap flips handedness: reverse winding
            base += 3
        ev.to_mesh_clear()
    np.savez_compressed(OUT / f"{name}.npz", pos=np.array(P, "f4"), normal=np.array(N, "f4"),
                        tri=np.array(T, "i4"), mat=np.array(K, "i4"))
    print(name, len(T), "triângulos")


def grid(name, X, Y, Z, k):
    """Malha a partir de uma grade de vértices (linhas x colunas)."""
    rows, cols = X.shape
    me = bpy.data.meshes.new(name)
    verts = [(float(X[i, j]), float(Y[i, j]), float(Z[i, j])) for i in range(rows) for j in range(cols)]
    faces = [(i * cols + j, i * cols + j + 1, (i + 1) * cols + j + 1, (i + 1) * cols + j)
             for i in range(rows - 1) for j in range(cols - 1)]
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    set_mat(o, k)
    return o


def solid(o, t, offset=-1.0):
    s = o.modifiers.new("solid", "SOLIDIFY")
    s.thickness, s.offset = t, offset
    return o


def bump(x, y, s=1.0):
    """Irregularidade de miniatura feita à mão (determinística)."""
    return s * (0.006 * np.sin(1.7 * x + 0.9 * y) + 0.004 * np.sin(0.37 * y + 2.1 * x) + 0.003 * np.sin(3.1 * y))


# ------------------------------------------------------------------ módulo de pista (20 m, 7 m de asfalto)
ROAD_W, LEN = 7.0, 20.0


def crown(x):
    return 0.10 + 0.045 * (1 - (2 * x / ROAD_W) ** 2)


def road_module():
    reset()
    xs = np.linspace(-ROAD_W / 2, ROAD_W / 2, 15)
    ys = np.linspace(-LEN / 2, LEN / 2, 41)
    X, Y = np.meshgrid(xs, ys)
    Z = crown(X) + bump(X, Y)
    a = grid("asfalto", X, Y, Z, 102)
    solid(a, 0.14)
    b = a.modifiers.new("bevel", "BEVEL")
    b.width, b.segments, b.limit_method = 0.03, 2, "ANGLE"
    for s in (-1, 1):  # acostamento de cascalho com borda que desce até o capim
        u = np.linspace(0, 1, 7)
        xs2 = s * (ROAD_W / 2 + u * 1.5)
        X2, Y2 = np.meshgrid(xs2, ys)
        U = np.meshgrid(u, ys)[0]
        Z2 = 0.085 - 0.11 * U ** 2.2 + bump(X2, Y2, 0.6)
        g = grid(f"acostamento{s}", X2, Y2, Z2, 101)
        solid(g, 0.1)
        # faixa de borda branca contínua, colada à coroa
        x0 = s * (ROAD_W / 2 - 0.32)
        xe = np.array([x0 - 0.08, x0 + 0.08])
        Xe, Ye = np.meshgrid(xe, ys)
        grid(f"borda{s}", Xe, Ye, crown(Xe) + bump(Xe, Ye) + 0.004, 103)
        # tachões refletivos e marcos do acostamento
        for yy in np.arange(-LEN / 2 + 2, LEN / 2, 5.0):
            rounded_box(f"marco{s}{yy}", (0.12, 0.12, 0.7), (s * (ROAD_W / 2 + 1.2), yy, 0.35), 0.03, 2, 108)
            rounded_box(f"refl{s}{yy}", (0.13, 0.13, 0.12), (s * (ROAD_W / 2 + 1.2), yy, 0.6), 0.02, 2, 119)
    for i in range(5):  # faixa central amarela tracejada (2 m traço / 2 m vão)
        y0 = -LEN / 2 + 1 + i * 4.0
        yd = np.linspace(y0, y0 + 2.0, 5)
        xd = np.array([-0.07, 0.07])
        Xd, Yd = np.meshgrid(xd, yd)
        grid(f"traco{i}", Xd, Yd, crown(Xd) + bump(Xd, Yd) + 0.004, 104)
    export("road_module", 35)


# ------------------------------------------------------------------ letras modeladas (texto em 3D, não textura)
FONT = None


def font():
    global FONT
    try:
        FONT.name  # reset() apaga os dados: recarrega a fonte quando preciso
    except (AttributeError, ReferenceError):
        FONT = None
    if FONT is None:
        for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                  str(Path(bpy.utils.resource_path("LOCAL")) / "datafiles" / "fonts" / "Inter.woff2")):
            if Path(p).exists():
                FONT = bpy.data.fonts.load(p)
                break
    return FONT


def text(body, size, loc, k, depth=0.012, face="-Y", align="CENTER", spacing=1.0):
    """Texto extrudado e convertido em malha. face: lado para onde as letras olham (-Y = frente dos modelos)."""
    bpy.ops.object.text_add(location=loc)
    o = bpy.context.object
    o.data.body = body
    if font():
        o.data.font = FONT
    o.data.size, o.data.extrude = size, depth
    o.data.align_x, o.data.align_y = align, "CENTER"
    o.data.space_character = spacing
    o.rotation_euler = {"-Y": (math.pi / 2, 0, 0), "+Y": (math.pi / 2, 0, math.pi),
                        "-X": (math.pi / 2, 0, -math.pi / 2), "+X": (math.pi / 2, 0, math.pi / 2),
                        "+Z": (0, 0, 0)}[face]
    o.scale.x = -1  # a troca de eixos Blender->engine é um espelho: espelha as letras para lerem certo na engine
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    set_mat(bpy.context.object, k)
    return bpy.context.object


def turned(name, size, loc, bevel, segs, k, rot):
    """Caixa arredondada girada em torno do PRÓPRIO centro (rounded_box aplica a posição na malha)."""
    o = rounded_box(name, size, (0, 0, 0), bevel, segs, k)
    o.rotation_euler = rot
    o.location = loc
    return o


def plate(name, w, h, loc, k_face, k_border=125, r=0.06, t=0.03, border=0.05, shape="rect"):
    """Chapa de placa: fundo metálico escuro atrás, borda refletiva e face colorida (frente para -Y)."""
    x, y, z = loc
    if shape == "circle":
        cylinder(name + "_tras", w / 2, t, (x, y + t, z), rot=(math.pi / 2, 0, 0), k=109, verts=48, bevel=0.008)
        cylinder(name + "_borda", w / 2, t, (x, y, z), rot=(math.pi / 2, 0, 0), k=k_border, verts=48, bevel=0.006)
        cylinder(name + "_face", w / 2 - border, t, (x, y - 0.006, z), rot=(math.pi / 2, 0, 0), k=k_face, verts=48)
        return
    if shape == "diamond":
        q = (0, math.pi / 4, 0)
        turned(name + "_tras", (w * 0.7, t, w * 0.7), (x, y + t, z), r, 3, 109, q)
        turned(name + "_borda", (w * 0.7, t, w * 0.7), (x, y, z), r, 3, k_border, q)
        turned(name + "_face", (w * 0.7 - border * 1.6, t, w * 0.7 - border * 1.6), (x, y - 0.006, z), r * 0.7, 3, k_face, q)
        return
    rounded_box(name + "_tras", (w, t, h), (x, y + t, z), r, 3, 109)
    rounded_box(name + "_borda", (w, t, h), (x, y, z), r, 3, k_border)
    rounded_box(name + "_face", (w - 2 * border, t, h - 2 * border), (x, y - 0.006, z), r * 0.7, 3, k_face)


def post(name, x, z_top, y=0.0, r=0.055):
    cylinder(name, r, z_top, (x, y + 0.08, z_top / 2), k=108, verts=14, bevel=0.01)
    cylinder(name + "_tampa", r * 1.15, 0.05, (x, y + 0.08, z_top), k=109, verts=14, bevel=0.01)
    cylinder(name + "_base", r * 2.2, 0.12, (x, y + 0.08, 0.06), k=105, verts=16, bevel=0.02)


def clamp(x, z, y=0.0):
    rounded_box("abracadeira", (0.16, 0.08, 0.05), (x, y + 0.06, z), 0.015, 2, 109)


# ------------------------------------------------------------------ placas de trânsito (cada uma olha para -Y)
def km_sign():
    """Marco quilométrico: placa verde de rodovia com borda branca, 'km' pequeno e o número grande."""
    reset()
    post("poste_e", -0.6, 2.9)
    post("poste_d", 0.6, 2.9)
    plate("km", 1.7, 1.0, (0, 0, 2.45), 106)
    for x in (-0.6, 0.6):
        for z in (2.2, 2.7):
            clamp(x, z)
    text("km", 0.26, (0.52, -0.04, 2.62), 125, align="CENTER")  # x positivo aparece à esquerda na engine
    text("2.314", 0.5, (-0.12, -0.04, 2.36), 125, spacing=0.95)
    export("km_sign")


def speed_sign():
    """Velocidade máxima 80: círculo branco com anel vermelho."""
    reset()
    post("poste", 0, 2.5)
    plate("vel", 0.95, 0.95, (0, 0, 2.35), 125, k_border=107, border=0.13, shape="circle")
    clamp(0, 2.15)
    clamp(0, 2.55)
    text("80", 0.42, (0, -0.045, 2.33), 109, spacing=0.9)
    export("speed_sign")


def toll_ahead_sign():
    """Aviso de pedágio: painel verde 'PEDÁGIO 500 m' com moeda desenhada."""
    reset()
    post("poste_e", -0.85, 3.1)
    post("poste_d", 0.85, 3.1)
    plate("ped", 2.3, 1.15, (0, 0, 2.6), 106)
    for x in (-0.85, 0.85):
        clamp(x, 2.3)
        clamp(x, 2.9)
    text("PEDÁGIO", 0.3, (-0.15, -0.04, 2.78), 125)
    text("500 m", 0.26, (-0.15, -0.04, 2.38), 125)
    cylinder("moeda", 0.2, 0.03, (0.8, -0.04, 2.6), rot=(math.pi / 2, 0, 0), k=120, verts=32, bevel=0.01)
    text("$", 0.24, (0.8, -0.06, 2.6), 109)
    export("toll_ahead_sign")


def station_ahead_sign():
    """Aviso amarelo de serviço (losango) + plaqueta 'POSTO 2 km'."""
    reset()
    post("poste", 0, 2.9)
    plate("serv", 1.0, 1.0, (0, 0, 2.55), 124, k_border=109, border=0.06, shape="diamond")
    # bomba estilizada no losango
    rounded_box("pict", (0.2, 0.02, 0.3), (0.04, -0.05, 2.5), 0.03, 2, 109)          # corpo da bomba
    rounded_box("pict_visor", (0.12, 0.025, 0.07), (0.04, -0.056, 2.58), 0.01, 1, 124)
    rounded_box("pict_base", (0.26, 0.02, 0.04), (0.04, -0.05, 2.34), 0.01, 1, 109)
    rounded_box("pict_mang", (0.03, 0.02, 0.2), (-0.11, -0.05, 2.5), 0.01, 1, 109)    # mangueira
    rounded_box("pict_mang2", (0.08, 0.02, 0.03), (-0.08, -0.05, 2.61), 0.01, 1, 109)
    plate("posto2", 1.1, 0.34, (0, 0, 1.7), 124, k_border=109, border=0.03, r=0.03)
    text("POSTO 2 km", 0.16, (0, -0.04, 1.7), 109)
    clamp(0, 1.7)
    clamp(0, 2.45)
    export("station_ahead_sign")


# ------------------------------------------------------------------ pedágio pequeno
def toll():
    reset()
    rounded_box("ilha", (1.4, 3.2, 0.25), (0, 0, 0.12), 0.06, 3, 105)
    for i in range(6):  # nariz zebrado da ilha
        rounded_box(f"zebra{i}", (1.42, 0.1, 0.26), (0, -1.6 + 0.05 + i * 0.2, 0.13), 0.01, 1, 124 if i % 2 == 0 else 109)
    rounded_box("cabine", (1.2, 1.4, 2.2), (0, 0, 1.35), 0.08, 3, 108)
    rounded_box("faixa", (1.24, 1.44, 0.22), (0, 0, 1.0), 0.04, 2, 107)
    rounded_box("janela", (1.25, 0.9, 0.8), (0, 0.05, 1.75), 0.05, 2, 110)
    rounded_box("teto", (1.7, 1.9, 0.18), (0, 0, 2.55), 0.06, 3, 107)
    rounded_box("letreiro", (1.9, 0.12, 0.42), (0, -0.2, 2.92), 0.04, 2, 106)
    text("PEDÁGIO", 0.26, (0, -0.27, 2.92), 125)
    cylinder("lampada", 0.12, 0.08, (0, 0.5, 2.66), k=111, verts=16)
    rounded_box("caixa", (0.5, 0.4, 0.9), (0.85, -1.1, 0.7), 0.05, 2, 109)
    cylinder("pivo", 0.12, 0.3, (0.85, 1.2, 1.05), k=109, verts=16)
    for i in range(8):  # cancela listrada
        rounded_box(f"cancela{i}", (0.42, 0.1, 0.1), (1.1 + i * 0.42, 1.2, 1.15), 0.02, 2, 119 if i % 2 == 0 else 108)
    export("toll")


# ------------------------------------------------------------------ posto solitário (frente para -Y, a pista)
def pump(x):
    rounded_box(f"bomba_base{x}", (0.85, 0.62, 0.18), (x, 0, 0.39), 0.03, 2, 109)
    rounded_box(f"bomba{x}", (0.78, 0.55, 1.75), (x, 0, 1.33), 0.12, 4, 107)
    rounded_box(f"bomba_lado{x}", (0.8, 0.5, 1.2), (x, 0, 1.15), 0.08, 3, 108)
    rounded_box(f"topo{x}", (0.86, 0.62, 0.32), (x, 0, 2.32), 0.08, 4, 107)
    rounded_box(f"visor_moldura{x}", (0.56, 0.06, 0.42), (x, -0.27, 1.82), 0.03, 2, 109)
    rounded_box(f"visor{x}", (0.48, 0.05, 0.16), (x, -0.30, 1.9), 0.01, 1, 126)
    rounded_box(f"visor2{x}", (0.48, 0.05, 0.1), (x, -0.30, 1.72), 0.01, 1, 126)
    text("5,89", 0.09, (x, -0.33, 1.9), 109, depth=0.004)
    rounded_box(f"teclado{x}", (0.22, 0.05, 0.18), (x - 0.12, -0.28, 1.45), 0.02, 2, 109)
    for s in (-1, 1):  # suportes e bicos dos dois lados
        rounded_box(f"suporte{x}{s}", (0.12, 0.2, 0.22), (x + s * 0.45, -0.05, 1.45), 0.03, 2, 109)
        cylinder(f"bico{x}{s}", 0.045, 0.3, (x + s * 0.5, -0.12, 1.42), rot=(0.4, 0, 0), k=109, verts=12, bevel=0.01)
        bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0))
        c = bpy.context.object
        c.data.bevel_depth, c.data.bevel_resolution = 0.025, 3
        p = c.data.splines[0].bezier_points
        p[0].co, p[0].handle_left, p[0].handle_right = (x + s * 0.3, -0.1, 2.15), (x + s * 0.3, -0.1, 2.3), (x + s * 0.75, -0.25, 2.0)
        p[1].co, p[1].handle_left, p[1].handle_right = (x + s * 0.5, -0.12, 1.55), (x + s * 0.85, -0.3, 1.2), (x + s * 0.45, -0.1, 1.7)
        bpy.ops.object.convert(target="MESH")
        set_mat(bpy.context.object, 109)
    text("GASOLINA", 0.07, (x, -0.29, 2.32), 125, depth=0.006)


def station():
    reset()
    rounded_box("patio", (14.0, 10.0, 0.16), (0, 0, 0.0), 0.05, 2, 105)
    # cobertura: pilares quadrados arredondados com saia vermelha e frade amarelo-preto
    for x in (-3.6, 3.6):
        for y in (-2.0, 2.0):
            rounded_box(f"pilar{x}{y}", (0.4, 0.4, 5.0), (x, y, 2.58), 0.08, 3, 108)
            rounded_box(f"saia{x}{y}", (0.46, 0.46, 0.9), (x, y, 0.53), 0.06, 3, 107)
            for i in range(3):
                cylinder(f"frade{x}{y}{i}", 0.09, 0.18, (x - 0.45 * (1 if x > 0 else -1), y, 0.17 + i * 0.18),
                         k=124 if i % 2 == 0 else 109, verts=14)
    rounded_box("cobertura", (9.2, 6.2, 0.75), (0, 0, 5.38), 0.14, 4, 108)
    rounded_box("faixa_verm", (9.3, 6.3, 0.42), (0, 0, 5.3), 0.06, 3, 107)
    rounded_box("filete", (9.34, 6.34, 0.06), (0, 0, 5.56), 0.02, 2, 108)
    rounded_box("forro", (8.6, 5.6, 0.08), (0, 0, 4.98), 0.02, 2, 105)
    for x in (-2.8, -0.95, 0.95, 2.8):
        for y in (-1.4, 1.4):
            rounded_box(f"luz{x}{y}", (0.9, 0.5, 0.06), (x, y, 4.93), 0.02, 2, 111)
    text("POSTO", 0.36, (-1.6, -3.17, 5.3), 126, depth=0.03)  # letreiro na faixa vermelha, de frente para a pista
    cylinder("logo", 0.3, 0.04, (1.7, -3.17, 5.3), rot=(math.pi / 2, 0, 0), k=124, verts=32, bevel=0.01)
    text("P", 0.34, (1.7, -3.21, 5.3), 107, depth=0.02)
    # ilha das bombas com nariz zebrado
    rounded_box("ilha", (3.2, 1.1, 0.24), (0, 0, 0.2), 0.08, 3, 105)
    for s in (-1, 1):
        for i in range(4):
            rounded_box(f"zebra{s}{i}", (0.1, 1.12, 0.25), (s * (1.62 - 0.05 - i * 0.2), 0, 0.2), 0.01, 1, 124 if i % 2 == 0 else 109)
    pump(-0.75)
    pump(0.75)
    # extras do pátio: calibrador, lixeira, extintor, óleo
    rounded_box("calib_base", (0.35, 0.35, 0.1), (-4.6, -1.2, 0.13), 0.03, 2, 105)
    rounded_box("calib", (0.25, 0.22, 1.3), (-4.6, -1.2, 0.8), 0.05, 3, 124)
    rounded_box("calib_visor", (0.18, 0.04, 0.2), (-4.6, -1.32, 1.25), 0.02, 2, 109)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.13, minor_radius=0.02, location=(-4.6, -1.34, 0.85), rotation=(math.pi / 2, 0, 0))
    set_mat(bpy.context.object, 109)
    cylinder("lixeira", 0.2, 0.7, (3.0, -0.75, 0.43), k=124, verts=20, bevel=0.02)
    cylinder("lixeira_tampa", 0.22, 0.06, (3.0, -0.75, 0.8), k=109, verts=20, bevel=0.02)
    cylinder("extintor", 0.09, 0.45, (-3.6, -2.3, 1.25), k=107, verts=14, bevel=0.03)
    rounded_box("oleo", (0.6, 0.3, 0.9), (-2.4, 0.2, 0.75), 0.03, 2, 109)
    for i in range(3):
        for j in range(2):
            rounded_box(f"frasco{i}{j}", (0.12, 0.1, 0.18), (-2.6 + i * 0.2, 0.05, 0.6 + j * 0.3), 0.02, 2, 124 if (i + j) % 2 else 107)
    # lojinha: platibanda, toldo, vitrine com caixilhos, porta de vidro, ar-condicionado
    rounded_box("loja", (4.4, 3.4, 3.2), (0, 4.6, 1.68), 0.06, 2, 108)
    rounded_box("platibanda", (4.6, 3.6, 0.55), (0, 4.6, 3.45), 0.05, 2, 107)
    text("LOJA", 0.3, (0, 2.77, 3.45), 126, depth=0.02)
    vit = rounded_box("vitrine_corte", (2.6, 1.0, 1.4), (-0.6, 2.9, 1.65), 0.02, 1, 108)
    boolean(bpy.data.objects["loja"], vit)
    rounded_box("vidro", (2.6, 0.05, 1.4), (-0.6, 3.12, 1.65), 0.01, 1, 127)
    for x in (-1.9, -0.6, 0.7):
        rounded_box(f"caixilho{x}", (0.07, 0.08, 1.46), (x, 2.92, 1.65), 0.01, 1, 109)
    for z in (0.95, 2.35):
        rounded_box(f"caixilho_h{z}", (2.68, 0.08, 0.07), (-0.6, 2.92, z), 0.01, 1, 109)
    rounded_box("porta", (0.95, 0.08, 2.2), (1.45, 2.88, 1.18), 0.03, 2, 109)
    rounded_box("porta_vidro", (0.75, 0.05, 1.7), (1.45, 2.83, 1.3), 0.02, 1, 127)
    rounded_box("macaneta", (0.04, 0.06, 0.3), (1.15, 2.8, 1.15), 0.01, 1, 108)
    for i in range(7):  # toldo listrado
        turned(f"toldo{i}", (0.4, 0.9, 0.05), (-1.8 + i * 0.4, 2.65, 2.62), 0.01, 1, 107 if i % 2 == 0 else 108, (-0.35, 0, 0))
    rounded_box("ar", (0.9, 0.6, 0.5), (-1.3, 5.2, 3.95), 0.05, 3, 108)
    rounded_box("grade_ar", (0.7, 0.05, 0.35), (-1.3, 4.88, 3.95), 0.02, 2, 109)
    cylinder("luz_porta", 0.12, 0.12, (1.45, 2.75, 2.5), rot=(math.pi / 2, 0, 0), k=111, verts=14)
    rounded_box("balcao", (2.2, 0.7, 1.0), (-0.6, 3.75, 0.58), 0.05, 2, 112)
    rounded_box("caixa_reg", (0.55, 0.45, 0.35), (-0.6, 3.7, 1.25), 0.05, 2, 109)
    rounded_box("visor_reg", (0.4, 0.05, 0.14), (-0.6, 3.46, 1.36), 0.01, 1, 126)
    for i in range(3):
        rounded_box(f"prateleira{i}", (1.6, 0.4, 0.06), (0.2, 5.9, 0.8 + i * 0.6), 0.01, 1, 112)
    cylinder("luz_loja", 0.25, 0.05, (-0.6, 4.4, 3.2), k=111, verts=16)
    # totem: base, painel com logo e preços em letras
    rounded_box("totem_base", (1.0, 0.7, 1.0), (5.6, -3.4, 0.5), 0.06, 3, 105)
    rounded_box("totem", (0.4, 0.4, 6.0), (5.6, -3.4, 3.8), 0.06, 3, 108)
    rounded_box("painel", (2.4, 0.45, 2.2), (5.6, -3.4, 7.3), 0.12, 4, 107)
    cylinder("painel_logo", 0.55, 0.06, (5.6, -3.65, 7.75), rot=(math.pi / 2, 0, 0), k=124, verts=40, bevel=0.01)
    text("P", 0.62, (5.6, -3.7, 7.75), 107, depth=0.03)
    rounded_box("precos", (2.2, 0.47, 1.2), (5.6, -3.4, 5.85), 0.06, 3, 108)
    for z, label, price in ((6.18, "GASOLINA", "5,89"), (5.6, "DIESEL", "6,19")):
        text(label, 0.17, (5.05, -3.66, z), 109, depth=0.012)
        rounded_box(f"led{z}", (0.75, 0.04, 0.36), (6.15, -3.64, z), 0.02, 2, 109)
        text(price, 0.24, (6.15, -3.68, z), 126, depth=0.012)
    for z in (6.42, 8.38):
        rounded_box(f"neon{z}", (2.3, 0.5, 0.08), (5.6, -3.4, z), 0.02, 1, 111)
    export("station")



# ------------------------------------------------------------------ objetos de cena (disputa, obra, inauguração, cachorro)
def table():
    reset()
    rounded_box("tampo", (3.2, 1.4, 0.12), (0, 0, 1.55), 0.04, 3, 112)
    for x in (-1.45, 1.45):
        for y in (-0.55, 0.55):
            rounded_box(f"perna{x}{y}", (0.12, 0.12, 1.5), (x, y, 0.75), 0.03, 2, 112)
    rounded_box("saia", (3.0, 1.2, 0.25), (0, 0, 1.38), 0.02, 2, 112)
    rounded_box("toalha", (3.3, 0.05, 0.6), (0, -0.72, 1.3), 0.02, 2, 107)  # pano vermelho na frente
    text("DISPUTA", 0.22, (0, -0.76, 1.32), 125, depth=0.01)
    export("table")


def contract():
    """Contrato gigante em pé (2,6 m), com título, linhas e selo."""
    reset()
    rounded_box("folha", (1.7, 0.04, 2.6), (0, 0, 1.6), 0.02, 2, 121)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=1.8, location=(0, 0.02, 2.95), rotation=(0, math.pi / 2, 0), vertices=20)
    set_mat(bpy.context.object, 121)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=1.8, location=(0, 0.02, 0.28), rotation=(0, math.pi / 2, 0), vertices=20)
    set_mat(bpy.context.object, 121)
    text("CONTRATO", 0.2, (0, -0.03, 2.6), 109, depth=0.006)
    for i in range(9):
        w = 1.25 if i % 3 != 2 else 0.8
        rounded_box(f"linha{i}", (w, 0.01, 0.045), (-0.02 * (i % 2), -0.025, 2.3 - i * 0.17), 0.005, 1, 109)
    cylinder("selo", 0.18, 0.02, (0.45, -0.03, 0.62), rot=(math.pi / 2, 0, 0), k=107, verts=24)
    rounded_box("assinatura", (0.6, 0.01, 0.03), (-0.35, -0.025, 0.6), 0.005, 1, 109)
    export("contract")


def blueprint():
    reset()
    rounded_box("folha", (1.0, 0.7, 0.01), (0, 0, 0), 0.005, 1, 131)
    for i in range(5):
        rounded_box(f"l{i}", (0.8 if i % 2 else 0.5, 0.015, 0.004), (0, -0.25 + i * 0.12, 0.007), 0.002, 1, 125)
    rounded_box("estrada", (0.06, 0.6, 0.004), (0.2, 0, 0.008), 0.002, 1, 125)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.72, location=(0.52, 0, 0.04), rotation=(math.pi / 2, 0, 0), vertices=16)
    set_mat(bpy.context.object, 131)
    export("blueprint")


def envelope():
    reset()
    rounded_box("env", (0.5, 0.32, 0.04), (0, 0, 0), 0.01, 2, 121)
    bm = bmesh.new()
    for v in ((-0.25, 0.16, 0.022), (0.25, 0.16, 0.022), (0, -0.02, 0.022)):
        bm.verts.new(v)
    bm.faces.new(bm.verts)
    me = bpy.data.meshes.new("aba")
    bm.to_mesh(me)
    o = bpy.data.objects.new("aba", me)
    bpy.context.collection.objects.link(o)
    solid(o, 0.006)
    set_mat(o, 108)
    cylinder("lacre", 0.045, 0.012, (0, 0.0, 0.03), k=107, verts=16)
    export("envelope")


def excavator():
    """Escavadeira: esteiras + cabine (base) e lança articulada (exportada à parte, pivô na origem)."""
    reset()
    for x in (-0.9, 0.9):
        rounded_box(f"esteira{x}", (0.55, 3.0, 0.7), (x, 0, 0.35), 0.25, 4, 109)
        for y in (-1.1, -0.37, 0.37, 1.1):
            cylinder(f"roda{x}{y}", 0.22, 0.6, (x, y, 0.35), rot=(0, math.pi / 2, 0), k=108, verts=16)
    rounded_box("giro", (1.4, 1.4, 0.3), (0, 0, 0.85), 0.08, 3, 109)
    rounded_box("corpo", (2.0, 2.4, 1.0), (0, 0.3, 1.45), 0.15, 4, 113)
    rounded_box("contrapeso", (2.0, 0.6, 0.8), (0, 1.5, 1.5), 0.2, 4, 113)
    rounded_box("cabine", (0.9, 1.0, 1.1), (-0.5, -0.4, 2.45), 0.1, 3, 113)
    rounded_box("vidro", (0.92, 0.6, 0.6), (-0.5, -0.6, 2.55), 0.05, 2, 110)
    cylinder("escape", 0.07, 0.6, (0.6, 0.9, 2.2), k=109, verts=12)
    export("excavator_base")
    reset()
    rounded_box("lanca", (0.35, 0.35, 2.6), (0, 0, 1.2), 0.08, 3, 113)
    rounded_box("braco", (0.3, 0.3, 1.8), (0, -0.7, 2.4), 0.07, 3, 113)
    bpy.data.objects["braco"].rotation_euler = (0, 0, 0)
    rounded_box("cacamba", (0.9, 0.6, 0.6), (0, -1.55, 1.6), 0.1, 3, 109)
    for z in (0.2, 2.4):
        cylinder(f"pino{z}", 0.12, 0.45, (0, -0.0 if z < 1 else -0.35, z), rot=(0, math.pi / 2, 0), k=108, verts=12)
    export("excavator_arm")


def roller():
    """Rolo compactador: corpo + cabine (o cilindro é exportado à parte para girar)."""
    reset()
    rounded_box("chassi", (1.8, 2.2, 1.0), (0, 0.9, 1.0), 0.18, 4, 113)
    rounded_box("cabine", (1.4, 1.1, 1.2), (0, 1.1, 2.1), 0.1, 3, 113)
    rounded_box("vidro", (1.42, 0.8, 0.7), (0, 0.95, 2.2), 0.05, 2, 110)
    rounded_box("teto", (1.6, 1.3, 0.12), (0, 1.1, 2.78), 0.04, 2, 109)
    rounded_box("garfo", (2.2, 0.5, 0.4), (0, -0.4, 1.2), 0.08, 3, 113)
    for x in (-0.9, 0.9):
        cylinder(f"roda_tras{x}", 0.55, 0.45, (x, 1.6, 0.55), rot=(0, math.pi / 2, 0), k=109, verts=24, bevel=0.06)
    cylinder("giroflex", 0.1, 0.15, (0, 1.4, 2.92), k=119, verts=12)
    export("roller_body")
    reset()
    cylinder("cilindro", 0.6, 1.9, (0, 0, 0), rot=(0, math.pi / 2, 0), k=108, verts=32, bevel=0.04)
    for x in (-0.97, 0.97):
        cylinder(f"tampa{x}", 0.4, 0.05, (x, 0, 0), rot=(0, math.pi / 2, 0), k=113, verts=24)
    export("roller_drum")


def tapered(name, bot, top, z0, z1, loc, bevel, k, shift=0.0):
    """Caixa afunilada (bot/top = (largura, comprimento)); shift desloca o topo em Y (para-brisa inclinado)."""
    bx, by = bot[0] / 2, bot[1] / 2
    tx, ty = top[0] / 2, top[1] / 2
    v = [(-bx, -by, z0), (bx, -by, z0), (bx, by, z0), (-bx, by, z0),
         (-tx, -ty + shift, z1), (tx, -ty + shift, z1), (tx, ty + shift, z1), (-tx, ty + shift, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bm = o.modifiers.new("bevel", "BEVEL")
    bm.width, bm.segments, bm.limit_method = bevel, 4, "NONE"
    set_mat(o, k)
    return o


def truck():
    """Caminhão-baú de miniatura (rodas giram na engine). 123 = cor da cabine, trocada por instância.
    Frente em -Y. Eixos: dianteiro y=-2.6, traseiros y=1.8 e 2.9 (rodas duplas na engine), raio 0,48."""
    reset()
    for x in (-0.55, 0.55):  # longarinas
        rounded_box(f"longarina{x}", (0.18, 6.8, 0.3), (x, 0.2, 0.78), 0.03, 2, 109)
    rounded_box("parachoque", (2.35, 0.32, 0.42), (0, -3.62, 0.72), 0.1, 3, 109)
    rounded_box("placa", (0.52, 0.03, 0.15), (0, -3.79, 0.7), 0.01, 1, 125)
    for x in (-0.85, 0.85):
        cylinder(f"neblina{x}", 0.09, 0.05, (x, -3.79, 0.72), rot=(math.pi / 2, 0, 0), k=111, verts=14)
    # cabine com capô curto, cantos bem arredondados
    tapered("cabine", (2.32, 1.9), (2.18, 1.55), 1.0, 3.05, (0, -2.45, 0), 0.22, 123, shift=0.18)
    rounded_box("capo", (2.2, 0.75, 0.95), (0, -3.25, 1.35), 0.22, 4, 123)
    tapered("defletor", (2.1, 1.3), (1.9, 0.5), 3.0, 3.6, (0, -2.25, 0), 0.12, 123, shift=0.35)
    rounded_box("viseira", (2.15, 0.28, 0.1), (0, -3.32, 2.98), 0.04, 2, 109)
    turned("parabrisa", (2.0, 0.06, 0.95), (0, -3.28, 2.45), 0.05, 2, 110, (-0.12, 0, 0))
    rounded_box("coluna_meio", (0.07, 0.08, 0.95), (0, -3.32, 2.45), 0.02, 1, 109)
    for sx in (-1, 1):
        x = sx * 1.165
        rounded_box(f"janela{sx}", (0.04, 0.95, 0.7), (x, -2.4, 2.45), 0.04, 2, 110)
        rounded_box(f"porta_frisoA{sx}", (0.03, 0.03, 1.5), (x, -1.85, 1.9), 0.01, 1, 109)
        rounded_box(f"porta_frisoB{sx}", (0.03, 0.03, 1.5), (x, -3.0, 1.9), 0.01, 1, 109)
        rounded_box(f"macaneta{sx}", (0.05, 0.22, 0.06), (x + sx * 0.02, -2.05, 1.95), 0.02, 1, 108)
        for i, z in enumerate((0.55, 0.9)):  # degraus
            rounded_box(f"degrau{sx}{i}", (0.28, 0.5, 0.06), (sx * 1.05, -2.35, z), 0.02, 1, 108)
        rounded_box(f"suporte_degrau{sx}", (0.06, 0.5, 0.45), (sx * 1.17, -2.35, 0.72), 0.02, 1, 109)
        # retrovisor: braço + espelho
        rounded_box(f"braco_esp{sx}", (0.42, 0.05, 0.05), (sx * 1.35, -3.05, 2.65), 0.02, 1, 109)
        rounded_box(f"espelho{sx}", (0.1, 0.16, 0.5), (sx * 1.58, -3.02, 2.5), 0.04, 2, 109)
        rounded_box(f"espelho_vidro{sx}", (0.02, 0.12, 0.42), (sx * 1.58, -3.11, 2.5), 0.01, 1, 110)
        # para-lama dianteiro (arco) e traseiros
        cylinder(f"paralama{sx}", 0.62, 0.42, (sx * 1.0, -2.6, 0.5), rot=(0, math.pi / 2, 0), k=109, verts=24)
        o = bpy.context.object
        cylinder(f"corte{sx}", 0.54, 0.6, (sx * 1.0, -2.6, 0.5), rot=(0, math.pi / 2, 0), k=109, verts=24)
        boolean(o, bpy.context.object)
        rounded_box(f"corte_baixo{sx}", (0.7, 1.6, 0.6), (sx * 1.0, -2.6, 0.25), 0.0, 1, 109)
        boolean(o, bpy.context.object)
        rounded_box(f"paralama_tras{sx}", (0.55, 2.4, 0.08), (sx * 0.98, 2.35, 1.08), 0.03, 2, 109)
        for y in (3.55,):
            rounded_box(f"aba{sx}", (0.5, 0.04, 0.55), (sx * 0.98, y, 0.75), 0.02, 1, 109)
        # tanque de diesel e caixa de bateria
        cylinder(f"tanque{sx}", 0.3, 1.1, (sx * 0.95, -0.9, 0.85), rot=(math.pi / 2, 0, 0), k=108, verts=20, bevel=0.03)
        for y in (-1.25, -0.55):
            cylinder(f"cinta{sx}{y}", 0.315, 0.05, (sx * 0.95, y, 0.85), rot=(math.pi / 2, 0, 0), k=109, verts=20)
        # lanternas da frente
        rounded_box(f"farol{sx}", (0.42, 0.05, 0.2), (sx * 0.78, -3.63, 1.25), 0.03, 2, 111)
        rounded_box(f"seta{sx}", (0.16, 0.05, 0.2), (sx * 1.07, -3.62, 1.25), 0.03, 2, 119)
    for i in range(5):  # grade com frisos
        rounded_box(f"grade{i}", (1.0, 0.05, 0.06), (0, -3.63, 1.05 + 0.1 * i), 0.02, 1, 108)
    rounded_box("grade_fundo", (1.1, 0.03, 0.55), (0, -3.6, 1.25), 0.02, 1, 109)
    cylinder("emblema", 0.08, 0.03, (0, -3.64, 1.62), rot=(math.pi / 2, 0, 0), k=124, verts=16)
    cylinder("escape", 0.08, 1.9, (1.0, -1.5, 2.3), k=108, verts=14, bevel=0.02)
    cylinder("escape_ponta", 0.1, 0.25, (1.0, -1.5, 3.3), k=109, verts=14)
    # baú com nervuras, trilhos, portas traseiras
    rounded_box("bau", (2.4, 4.6, 2.6), (0, 1.35, 2.35), 0.06, 3, 108)
    for i in range(12):
        y = -0.8 + 0.39 * i
        for sx in (-1, 1):
            rounded_box(f"nervura{i}{sx}", (0.04, 0.06, 2.5), (sx * 1.215, y, 2.35), 0.01, 1, 108)
    for z in (1.08, 3.62):
        rounded_box(f"trilho{z}", (2.46, 4.66, 0.1), (0, 1.35, z), 0.03, 2, 109)
    rounded_box("faixa_bau", (2.44, 4.62, 0.3), (0, 1.35, 1.45), 0.02, 2, 123)
    for sx in (-1, 1):
        text("CARGA", 0.55, (sx * 1.262, 1.35, 2.55), 123, depth=0.02, face="+X" if sx > 0 else "-X")
        for z in (1.6, 2.4, 3.2):
            rounded_box(f"refletor{sx}{z}", (0.03, 0.12, 0.06), (sx * 1.22, 3.5, z), 0.01, 1, 119)
    rounded_box("porta_tras", (2.3, 0.04, 2.45), (0, 3.66, 2.35), 0.03, 2, 108)
    rounded_box("vao", (0.03, 0.05, 2.45), (0, 3.69, 2.35), 0.01, 1, 109)
    for x in (-0.45, 0.45):
        rounded_box(f"trava{x}", (0.05, 0.05, 2.4), (x, 3.7, 2.35), 0.02, 1, 109)
    for sx in (-1, 1):
        rounded_box(f"lanterna{sx}", (0.3, 0.05, 0.14), (sx * 0.9, 3.7, 0.95), 0.02, 1, 107)
    rounded_box("parachoque_tras", (2.2, 0.12, 0.14), (0, 3.62, 0.62), 0.03, 2, 109)
    export("truck")
    reset()
    wheel_model("wheel", 0.48, 0.34)
    export("wheel")


def wheel_model(name, r, w):
    """Pneu com banda de rodagem, aro estampado, cubo e porcas (eixo em X)."""
    cylinder("pneu", r, w, (0, 0, 0), rot=(0, math.pi / 2, 0), k=109, verts=32, bevel=0.06 * r / 0.48)
    for i in range(22):  # garras da banda
        a = 2 * math.pi * i / 22
        turned(f"garra{i}", (w * 0.8, 0.09 * r / 0.48, 0.05 * r / 0.48), (0, r * math.cos(a), r * math.sin(a)),
               0.01, 1, 109, (-a, 0, 0))
    for sx in (-1, 1):
        cylinder(f"aro{sx}", r * 0.6, 0.03, (sx * w / 2, 0, 0), rot=(0, math.pi / 2, 0), k=108, verts=24)
        cylinder(f"cubo{sx}", r * 0.24, 0.06, (sx * (w / 2 + 0.02), 0, 0), rot=(0, math.pi / 2, 0), k=109, verts=16)
        for i in range(8):
            a = 2 * math.pi * i / 8
            cylinder(f"porca{sx}{i}", r * 0.035, 0.05, (sx * (w / 2 + 0.03), r * 0.36 * math.cos(a), r * 0.36 * math.sin(a)),
                     rot=(0, math.pi / 2, 0), k=111, verts=6)


def car():
    """Carro de passeio de miniatura (sedã compacto), 4,2 m. 123 = cor da lataria, trocada por instância.
    Frente em -Y. Rodas na engine: x ±0.8, y -1.3 e 1.35, raio 0,33."""
    reset()
    tapered("lataria", (1.78, 4.2), (1.72, 4.0), 0.3, 0.86, (0, 0, 0), 0.2, 123)
    tapered("capo", (1.66, 1.1), (1.6, 0.95), 0.8, 0.92, (0, -1.45, 0), 0.08, 123, shift=0.05)
    tapered("tampa", (1.66, 0.8), (1.6, 0.7), 0.8, 0.94, (0, 1.65, 0), 0.08, 123)
    # estufa de vidro com teto e colunas na cor da lataria
    tapered("vidros", (1.6, 2.25), (1.3, 1.3), 0.84, 1.4, (0, 0.2, 0), 0.07, 110, shift=0.12)
    tapered("teto", (1.36, 1.4), (1.28, 1.28), 1.36, 1.47, (0, 0.33, 0), 0.06, 123)
    for sx in (-1, 1):
        for y, top_y, k in ((-0.92, -0.32, 123), (0.25, 0.3, 109), (1.32, 0.95, 123)):
            a0 = Vector((sx * 0.79 * (1 if y != 0.25 else 0.93), y, 0.86))
            a1 = Vector((sx * 0.64, top_y, 1.38))
            d = a1 - a0
            o = rounded_box(f"coluna{sx}{y}", (0.07, 0.09, d.length), (0, 0, 0), 0.02, 1, k)
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
            o.location = (a0 + a1) / 2
    for sx in (-1, 1):
        x = sx * 0.9
        rounded_box(f"friso_porta{sx}", (0.02, 0.025, 0.6), (x, 0.4, 0.68), 0.01, 1, 109)
        rounded_box(f"friso_porta2{sx}", (0.02, 0.025, 0.6), (x, -0.55, 0.68), 0.01, 1, 109)
        rounded_box(f"saia{sx}", (0.04, 2.1, 0.12), (x, 0.0, 0.38), 0.02, 1, 109)
        for y in (-0.35, 0.6):
            rounded_box(f"macaneta{sx}{y}", (0.04, 0.16, 0.04), (x + 0.01 * sx, y, 0.82), 0.015, 1, 108)
        rounded_box(f"espelho{sx}", (0.18, 0.12, 0.12), (sx * 0.95, -0.75, 1.0), 0.04, 2, 123)
        for y in (-1.3, 1.35):  # caixas de roda escuras
            cylinder(f"caixa{sx}{y}", 0.38, 0.1, (sx * 0.86, y, 0.36), rot=(0, math.pi / 2, 0), k=109, verts=24)
        rounded_box(f"farol{sx}", (0.42, 0.06, 0.16), (sx * 0.58, -2.08, 0.8), 0.04, 2, 111)
        rounded_box(f"lanterna{sx}", (0.42, 0.06, 0.16), (sx * 0.58, 2.08, 0.82), 0.04, 2, 107)
    rounded_box("grade", (0.7, 0.04, 0.16), (0, -2.09, 0.62), 0.03, 2, 109)
    rounded_box("parachoque", (1.8, 0.16, 0.18), (0, -2.08, 0.42), 0.06, 2, 109)
    rounded_box("parachoque_tras", (1.8, 0.16, 0.18), (0, 2.08, 0.42), 0.06, 2, 109)
    rounded_box("placa", (0.42, 0.02, 0.12), (0, -2.17, 0.45), 0.01, 1, 125)
    rounded_box("placa_tras", (0.42, 0.02, 0.12), (0, 2.17, 0.62), 0.01, 1, 125)
    export("car")
    reset()
    wheel_model("pneu", 0.33, 0.22)
    export("car_wheel")


def arch():
    """Arco de inauguração sobre a pista (vão de 9 m)."""
    reset()
    for x in (-4.9, 4.9):
        rounded_box(f"pilar{x}", (0.6, 0.6, 6.0), (x, 0, 3.0), 0.12, 3, 108)
        rounded_box(f"base{x}", (0.9, 0.9, 0.5), (x, 0, 0.25), 0.08, 3, 107)
        for i in range(6):
            rounded_box(f"listra{x}{i}", (0.62, 0.62, 0.25), (x, 0, 1.0 + i * 0.85), 0.05, 2, 107)
    rounded_box("viga", (10.6, 0.6, 1.3), (0, 0, 6.3), 0.15, 4, 107)
    rounded_box("faixa", (10.0, 0.62, 0.9), (0, 0, 6.3), 0.08, 3, 108)
    text("INAUGURAÇÃO", 0.5, (0, -0.33, 6.3), 107, depth=0.03)
    export("arch")


def tree():
    """Árvore de miniatura: tronco e copa em bolas (pinceladas no shader)."""
    reset()
    cylinder("tronco", 0.16, 2.4, (0, 0, 1.2), k=117, verts=10, bevel=0.03)
    for i, (x, y, z, r) in enumerate([(0, 0, 3.0, 1.2), (0.6, 0.3, 2.6, 0.8), (-0.6, -0.2, 2.7, 0.85), (0.1, -0.5, 3.6, 0.75)]):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=2, location=(x, y, z))
        set_mat(bpy.context.object, 116)
    export("tree")


def rock_cut():
    """Corte em rocha: duas paredes facetadas de 20 m ladeando a pista."""
    reset()
    rng = np.random.default_rng(3)
    for s in (-1, 1):
        ys = np.linspace(-10, 10, 21)
        zs = np.linspace(0, 4.5, 7)
        Y, Zz = np.meshgrid(ys, zs)
        X = s * (6.2 + 0.6 * Zz / 4.5 + 0.35 * rng.standard_normal(Y.shape))
        X[0, :] = s * 5.4
        o = grid(f"parede{s}", X, Y, Zz + 0.2 * rng.standard_normal(Y.shape) * (Zz > 0), 114)
        if s < 0:
            o.data.flip_normals()
    export("rock_cut", 20)


def bridge():
    """Ponte de 20 m: tabuleiro com pista, guarda-corpo e dois pilares (o rio fica no terreno)."""
    reset()
    rounded_box("tabuleiro", (9.0, 20.0, 0.6), (0, 0, -0.2), 0.08, 3, 105)
    rounded_box("asfalto", (7.0, 20.0, 0.1), (0, 0, 0.12), 0.02, 2, 102)
    for s in (-1, 1):
        rounded_box(f"mureta{s}", (0.3, 20.0, 0.7), (s * 4.3, 0, 0.45), 0.06, 3, 105)
        x0 = s * (3.5 - 0.32)
        rounded_box(f"borda{s}", (0.16, 20.0, 0.01), (x0, 0, 0.175), 0.002, 1, 103)
    for i in range(5):
        rounded_box(f"traco{i}", (0.14, 2.0, 0.01), (0, -9 + i * 4.0, 0.175), 0.002, 1, 104)
    for y in (-5, 5):
        rounded_box(f"pilar{y}", (1.2, 1.2, 4.0), (0, y, -2.4), 0.1, 3, 105)
    export("bridge")


def house():
    reset()
    rounded_box("paredes", (5.0, 4.0, 2.8), (0, 0, 1.4), 0.05, 2, 129)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=4.2, depth=1.6, location=(0, 0, 3.6), rotation=(0, 0, math.pi / 4))
    o = bpy.context.object
    o.scale = (1.25, 1.0, 1.0)
    set_mat(o, 130)
    rounded_box("porta", (0.9, 0.1, 1.9), (0.9, -2.02, 0.95), 0.03, 2, 112)
    rounded_box("janela", (1.1, 0.1, 0.9), (-1.2, -2.02, 1.6), 0.03, 2, 110)
    rounded_box("moldura", (1.25, 0.08, 1.05), (-1.2, -2.0, 1.6), 0.03, 2, 108)
    rounded_box("degrau", (1.3, 0.5, 0.15), (0.9, -2.25, 0.08), 0.03, 2, 105)
    export("house")


def sofa():
    """Sofá rasgado: espuma saindo pelos rasgos."""
    reset()
    rounded_box("assento", (2.4, 1.0, 0.55), (0, 0, 0.55), 0.15, 4, 128)
    rounded_box("encosto", (2.4, 0.35, 0.9), (0, 0.4, 1.15), 0.15, 4, 128)
    for x in (-1.25, 1.25):
        rounded_box(f"braco{x}", (0.35, 1.0, 0.75), (x, 0, 0.75), 0.15, 4, 128)
    for x in (-0.95, 0.95):
        for y in (-0.35, 0.35):
            cylinder(f"pe{x}{y}", 0.05, 0.25, (x, y, 0.13), k=112, verts=8)
    rng = np.random.default_rng(5)
    for i, (x, y, z) in enumerate([(-0.5, -0.2, 0.85), (0.4, 0.3, 1.45), (1.2, 0.0, 1.1), (-0.9, 0.42, 1.3), (0.2, -0.45, 0.65)]):
        for j in range(4):
            bpy.ops.mesh.primitive_ico_sphere_add(radius=0.09 + 0.05 * rng.random(), subdivisions=1,
                                                  location=(x + 0.12 * rng.standard_normal(), y + 0.05 * rng.standard_normal(), z + 0.08 * rng.random()))
            set_mat(bpy.context.object, 125)
    export("sofa")


def bowl():
    reset()
    bpy.ops.mesh.primitive_cylinder_add(radius=0.42, depth=0.22, location=(0, 0, 0.11), vertices=32)
    o = bpy.context.object
    set_mat(o, 107)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.34, depth=0.2, location=(0, 0, 0.2), vertices=32)
    boolean(o, bpy.context.object)
    text("TOTÓ", 0.11, (0, -0.43, 0.12), 125, depth=0.006)
    export("bowl")


def medicine():
    reset()
    cylinder("frasco", 0.16, 0.42, (0, 0, 0.21), k=119, verts=20, bevel=0.03)
    cylinder("tampa", 0.17, 0.12, (0, 0, 0.47), k=125, verts=20, bevel=0.02)
    rounded_box("rotulo", (0.3, 0.02, 0.18), (0, -0.155, 0.22), 0.01, 1, 121)
    text("+", 0.14, (0, -0.17, 0.22), 107, depth=0.005)
    export("medicine")


import sys
ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for fn in (table, contract, blueprint, envelope, excavator, roller, truck, car, arch, tree, rock_cut, bridge, house, sofa,
           bowl, medicine, road_module, km_sign, speed_sign, toll_ahead_sign, station_ahead_sign, toll, station):
    if not ONLY or fn.__name__ in ONLY:
        fn()
