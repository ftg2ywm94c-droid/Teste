"""Ele pagou caro pra perder: objetos-herói modelados no Blender 5.2.6 LTS (versão oficial) e exportados como .npz.

Convenção (igual à vila): X = direita, Y = frente da pista (Z da engine), Z = cima. Cada face leva o número do material
do visual pintado (look.glsl): 102 asfalto, 101 acostamento, 103 faixa branca, 104 faixa amarela, 105 concreto,
107 vermelho do posto, 108 metal claro, 109 borracha/escuro, 110 vidro, 111 lâmpada, 119 laranja, 37 placa com texto.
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


# ------------------------------------------------------------------ placa de km (texto colocado na engine)
def km_sign():
    reset()
    for x in (-0.55, 0.55):
        cylinder(f"poste{x}", 0.05, 2.6, (x, 0, 1.3), k=108, verts=12)
    rounded_box("moldura", (1.6, 0.08, 0.9), (0, 0, 2.35), 0.03, 2, 109)
    export("km_sign")


# ------------------------------------------------------------------ pedágio pequeno
def toll():
    reset()
    rounded_box("ilha", (1.4, 3.2, 0.25), (0, 0, 0.12), 0.06, 3, 105)
    rounded_box("cabine", (1.2, 1.4, 2.2), (0, 0, 1.35), 0.08, 3, 108)
    rounded_box("faixa", (1.24, 1.44, 0.22), (0, 0, 1.0), 0.04, 2, 107)
    rounded_box("janela", (1.25, 0.9, 0.8), (0, 0.05, 1.75), 0.05, 2, 110)
    rounded_box("teto", (1.7, 1.9, 0.18), (0, 0, 2.55), 0.06, 3, 107)
    cylinder("lampada", 0.12, 0.08, (0, 0, 2.66), k=111, verts=16)
    rounded_box("caixa", (0.5, 0.4, 0.9), (0.85, -1.1, 0.7), 0.05, 2, 109)
    cylinder("pivo", 0.12, 0.3, (0.85, 1.2, 1.05), k=109, verts=16)
    for i in range(8):  # cancela listrada
        rounded_box(f"cancela{i}", (0.42, 0.1, 0.1), (1.1 + i * 0.42, 1.2, 1.15), 0.02, 2, 119 if i % 2 == 0 else 108)
    export("toll")


# ------------------------------------------------------------------ posto solitário
def station():
    reset()
    rounded_box("patio", (14.0, 10.0, 0.16), (0, 0, 0.0), 0.05, 2, 105)
    for x in (-3.6, 3.6):  # pilares e cobertura
        for y in (-2.0, 2.0):
            cylinder(f"pilar{x}{y}", 0.2, 5.0, (x, y, 2.5), k=108, verts=20)
    rounded_box("cobertura", (9.0, 6.0, 0.45), (0, 0, 5.15), 0.08, 3, 108)
    rounded_box("faixa_verm", (9.08, 6.08, 0.32), (0, 0, 5.05), 0.04, 2, 107)
    for x in (-2.4, 0.0, 2.4):
        for y in (-1.3, 1.3):
            cylinder(f"luz{x}{y}", 0.32, 0.05, (x, y, 4.9), k=111, verts=20)
    rounded_box("ilha", (2.8, 1.0, 0.22), (0, 0, 0.19), 0.06, 3, 105)
    for x in (-0.7, 0.7):  # bombas
        rounded_box(f"bomba{x}", (0.75, 0.55, 1.8), (x, 0, 1.2), 0.1, 4, 107)
        rounded_box(f"topo{x}", (0.8, 0.6, 0.25), (x, 0, 2.2), 0.06, 3, 108)
        rounded_box(f"visor{x}", (0.5, 0.6, 0.35), (x, 0, 1.65), 0.04, 2, 110)
        cylinder(f"bico{x}", 0.06, 0.35, (x + 0.42, 0.05, 1.25), k=109, verts=12)
        bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0))
        c = bpy.context.object
        c.data.bevel_depth, c.data.bevel_resolution = 0.025, 2
        p = c.data.splines[0].bezier_points
        p[0].co, p[0].handle_left, p[0].handle_right = (x + 0.38, 0.0, 1.9), (x + 0.38, 0, 2.0), (x + 0.75, 0, 1.6)
        p[1].co, p[1].handle_left, p[1].handle_right = (x + 0.42, 0.05, 1.42), (x + 0.75, 0, 1.0), (x + 0.4, 0, 1.6)
        bpy.ops.object.convert(target="MESH")
        set_mat(bpy.context.object, 109)
    # lojinha com caixa registradora visível pela vitrine
    rounded_box("loja", (4.2, 3.4, 3.2), (0, 4.6, 1.68), 0.06, 2, 108)
    rounded_box("loja_faixa", (4.26, 3.46, 0.5), (0, 4.6, 3.05), 0.03, 2, 107)
    vit = rounded_box("vitrine_corte", (2.6, 1.0, 1.4), (-0.4, 2.9, 1.6), 0.02, 1, 108)
    boolean(bpy.data.objects["loja"], vit)
    rounded_box("vidro", (2.6, 0.05, 1.4), (-0.4, 3.12, 1.6), 0.01, 1, 110)
    rounded_box("porta", (0.9, 0.08, 2.2), (1.45, 2.88, 1.18), 0.03, 2, 109)
    rounded_box("balcao", (2.2, 0.7, 1.0), (-0.4, 3.75, 0.58), 0.05, 2, 112)
    rounded_box("caixa_reg", (0.55, 0.45, 0.35), (-0.4, 3.7, 1.25), 0.05, 2, 109)
    rounded_box("visor_reg", (0.4, 0.05, 0.14), (-0.4, 3.46, 1.36), 0.01, 1, 111)
    cylinder("luz_loja", 0.25, 0.05, (-0.4, 4.4, 3.2), k=111, verts=16)
    # totem com painel (letreiro colocado na engine)
    cylinder("totem", 0.18, 7.5, (5.6, -3.4, 3.75), k=108, verts=16)
    rounded_box("painel", (2.4, 0.4, 2.0), (5.6, -3.4, 7.0), 0.1, 3, 107)
    for z in (6.1, 7.9):
        rounded_box(f"neon{z}", (2.3, 0.44, 0.08), (5.6, -3.4, z), 0.02, 1, 111)
    export("station")


road_module()
km_sign()
toll()
station()
