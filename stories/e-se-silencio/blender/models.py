"""Objetos-herói modelados no Blender (Blender 5.2.6 LTS, versão oficial do projeto) e exportados para a engine como malhas .npz.

Convenção: modela-se em Blender com X = lado do motorista, Y = frente do carro (Z da engine), Z = cima (Y da engine).
Cada face leva o número do material da engine (8 escuro, 13 branco, 24 neve, 31 creme, 32 vermelho, 35 marinho,
44 madeira, 46 luz quente, 48 latão). Saída: ../assets/<nome>.npz com pos, normal, tri, mat (engine: x, y=cima, z=frente).

Uso: blender -b --factory-startup --python models.py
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


# ------------------------------------------------------------------ car body (no cabin pillars: engine keeps those)
def car():
    reset()
    # lower body, rounded, with wheel arches
    body = rounded_box("body", (2.3, 4.4, 0.95), (0, 0, 0.8), 0.22, 5)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier="bevel")
    for x in (-1.3, 1.3):
        for y in (1.45, -1.45):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.56, depth=0.9, location=(x, y, 0.46),
                                                rotation=(0, math.pi / 2, 0), vertices=32)
            boolean(body, bpy.context.object)
    set_mat(body, 32)
    # hood: gentle crown, slightly lower at the nose
    hood = rounded_box("hood", (2.18, 1.55, 0.12), (0, 1.62, 1.27), 0.05, 3)
    hood.rotation_euler = (math.radians(-4), 0, 0)
    trunk = rounded_box("trunk", (2.18, 1.2, 0.12), (0, -1.75, 1.27), 0.05, 3)
    # rounded fenders over the arches
    for x in (-1.0, 1.0):
        for y in (1.45, -1.45):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.6, minor_radius=0.13, location=(x * 1.1, y, 0.46),
                                             rotation=(0, math.pi / 2, 0), major_segments=40, minor_segments=10)
            f = bpy.context.object
            bpy.ops.mesh.primitive_cube_add(size=2, location=(x * 1.1, y, -0.3))
            boolean(f, bpy.context.object)
            set_mat(f, 32)
    # cream belt line and chrome-ish bumpers
    belt = rounded_box("belt", (2.36, 4.46, 0.09), (0, 0, 0.98), 0.03, 2, k=31)
    for y in (2.5, -2.5):
        rounded_box("bumper", (2.44, 0.22, 0.24), (0, y, 0.42), 0.09, 4, k=31)
    # tyres (torus) with dark hubs and brass caps
    for x in (-1.0, 1.0):
        for y in (1.45, -1.45):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.32, minor_radius=0.15, location=(x * 1.1, y, 0.46),
                                             rotation=(0, math.pi / 2, 0), major_segments=36, minor_segments=12)
            set_mat(bpy.context.object, 8)
            cylinder("hub", 0.2, 0.22, (x * 1.1, y, 0.46), (0, math.pi / 2, 0), k=31, verts=28, bevel=0.04)
            cylinder("cap", 0.08, 0.26, (x * 1.12, y, 0.46), (0, math.pi / 2, 0), k=48, verts=20, bevel=0.03)
    # headlights: brass bezel + warm lens; tail lights
    for x in (-0.72, 0.72):
        cylinder("bezel", 0.27, 0.1, (x, 2.42, 0.88), (math.pi / 2, 0, 0), k=48, verts=32, bevel=0.03)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=(x, 2.46, 0.88), segments=28, ring_count=14)
        s = bpy.context.object
        s.scale = (1, 0.35, 1)
        set_mat(s, 46)
        rounded_box("tail", (0.36, 0.08, 0.2), (x, -2.43, 0.88), 0.03, 2, k=34)
    # grille with slats
    rounded_box("grille", (0.9, 0.08, 0.34), (0, 2.44, 0.74), 0.03, 2, k=48)
    for i in range(6):
        rounded_box("slat", (0.05, 0.1, 0.28), (-0.3 + 0.12 * i, 2.47, 0.74), 0.01, 1, k=35)
    # door seams, handles
    for x in (-1.16, 1.16):
        for y in (0.2, -1.15):
            rounded_box("seam", (0.02, 0.04, 0.78), (x, y, 0.85), 0.005, 1, k=35)
        rounded_box("handle", (0.05, 0.3, 0.07), (x * 1.01, -0.15, 1.08), 0.02, 2, k=48)
    export("car_body")


# ------------------------------------------------------------------ one plate of packed snow (roof-sized)
def snow_plate():
    """Roof-sized slab of packed snow: flat base at z=-0.21, soft rounded edges, gently lumpy top, a slight lip."""
    reset()
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object
    o.scale = (2.04, 1.62, 0.42)
    bpy.ops.object.transform_apply(scale=True)
    bev = o.modifiers.new("bevel", "BEVEL")
    bev.width, bev.segments, bev.limit_method = 0.13, 5, "NONE"
    bpy.ops.object.modifier_apply(modifier="bevel")
    sub = o.modifiers.new("sub", "SUBSURF")
    sub.subdivision_type, sub.levels = "SIMPLE", 3
    bpy.ops.object.modifier_apply(modifier="sub")
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    rng = np.random.default_rng(7)
    lumps = [(rng.uniform(-0.85, 0.85), rng.uniform(-0.65, 0.65), rng.uniform(0.22, 0.4), rng.uniform(0.02, 0.05))
             for _ in range(12)]
    for v in bm.verts:
        x, y, z = v.co
        if z > 0.0:  # top: low dome + soft lumps, fading to nothing at the rounded edge
            w = min(1.0, z / 0.21)
            dome = 0.07 * max(0.0, 1 - (x / 1.02) ** 2) * max(0.0, 1 - (y / 0.81) ** 2)
            bump = sum(h * math.exp(-((x - a) ** 2 + (y - b) ** 2) / (r * r)) for a, b, r, h in lumps)
            v.co.z += w * (dome + bump)
        if z < -0.17:  # tuck the base: the top overhangs a little (snow lip)
            v.co.x *= 0.97
            v.co.y *= 0.97
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    set_mat(o, 13)
    export("snow_plate", smooth_angle=70)


# ------------------------------------------------------------------ cannon carriage (barrel stays an engine lathe)
def carriage():
    reset()
    # two stepped cheeks (classic garrison carriage), local: Y = barrel forward, Z = up, unit trunnion at origin
    for x in (-0.36, 0.36):
        bpy.ops.mesh.primitive_cube_add(size=1)
        c = bpy.context.object
        c.scale = (0.13, 1.3, 0.5)
        c.location = (x, -0.2, -0.25)
        bpy.ops.object.transform_apply(scale=True, location=True)
        for (yy, zz) in ((-0.55, 0.12), (-0.25, 0.05)):  # steps at the back
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, yy - 0.35, zz + 0.12))
            cut = bpy.context.object
            cut.scale = (0.3, 0.7, 0.3)
            boolean(c, cut)
        b = c.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.limit_method = 0.025, 2, "NONE"
        set_mat(c, 44)
        # trunnion cap (brass strap)
        rounded_box("strap", (0.15, 0.22, 0.06), (x, 0.0, 0.03), 0.02, 2, k=48)
    rounded_box("transom", (0.6, 0.18, 0.2), (0, -0.55, -0.32), 0.03, 2, k=44)
    rounded_box("bed", (0.6, 0.9, 0.08), (0, -0.25, -0.48), 0.02, 2, k=44)
    rounded_box("trail", (0.5, 0.6, 0.12), (0, -1.05, -0.48), 0.03, 2, k=44)
    # wheels: wooden felloe + 8 spokes + brass hub
    for x in (-0.52, 0.52):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.38, minor_radius=0.055, location=(x, 0, -0.2),
                                         rotation=(0, math.pi / 2, 0), major_segments=40, minor_segments=8)
        w = bpy.context.object
        w.scale = (1, 1, 1)
        set_mat(w, 44)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.43, minor_radius=0.025, location=(x, 0, -0.2),
                                         rotation=(0, math.pi / 2, 0), major_segments=40, minor_segments=6)
        set_mat(bpy.context.object, 35)  # iron tyre
        for j in range(8):
            a = j * math.pi / 4
            cylinder("spoke", 0.022, 0.36, (x, 0.18 * math.sin(a), -0.2 + 0.18 * math.cos(a)), (a, 0, 0), k=44, verts=8)
        cylinder("hub", 0.09, 0.16, (x, 0, -0.2), (0, math.pi / 2, 0), k=48, verts=20, bevel=0.02)
    cylinder("axle", 0.05, 1.2, (0, 0, -0.2), (0, math.pi / 2, 0), k=35, verts=12)
    export("cannon_carriage")


car()
snow_plate()
carriage()
