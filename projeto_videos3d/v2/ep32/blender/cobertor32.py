# V32: o cobertor da cama, simulado como tecido no Blender caindo sobre um corpo deitado (colisor escondido).
# Coordenadas do quarto do V32 (three.js, y para cima) -> Blender (z para cima): bx = x, by = -z, bz = y.
# Cama: x 1,2..2,2 ; z -2,1..-0,1 ; colchão até y 0,55. O corpo (cartão deitado no plano x = 1,7): pés em z -0,15,
# pernas até z -0,85 (espessura y 0,6..0,9), quadril/tronco até z -1,35 (y 0,55..0,97).
# Saída: public/pix/cobertor32.glb (só o cobertor, já na posição do mundo). Rodar: blender -b -P cobertor32.py
import bpy, bmesh, sys, os
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/home/user/Teste/teste_xavier/public/pix/cobertor32.glb"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 70

def W(x, y, z):  # three -> blender
    return Vector((x, -z, y))

def box(name, x0, x1, y0, y1, z0, z1):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object; o.name = name
    a, b = W(x0, y0, z1), W(x1, y1, z0)
    o.location = (a + b) / 2; o.scale = (abs(b.x - a.x), abs(b.y - a.y), abs(b.z - a.z))
    bpy.ops.object.transform_apply(scale=True)
    return o

def capsule(name, x, y, za, zb, r):
    # cilindro deitado ao longo de z (three) com pontas esféricas
    import math
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=abs(zb - za), vertices=24)
    c = bpy.context.object; c.name = name
    c.rotation_euler = (math.pi / 2, 0, 0); c.location = W(x, y, (za + zb) / 2)
    bpy.ops.object.transform_apply(rotation=True)
    for zz in (za, zb):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=W(x, y, zz), segments=24, ring_count=12)
    return c

def collide(o, thick=0.008):
    m = o.modifiers.new("col", "COLLISION"); o.collision.thickness_outer = thick; o.collision.cloth_friction = 8

# colisores: chão, colchão, cabeceira, travesseiro e o corpo
for o in [box("chao", -1, 3, -0.1, 0.0, -3, 1),
          box("colchao", 1.23, 2.15, 0.36, 0.55, -2.04, -0.13),
          box("cabeceira", 1.2, 2.18, 0.36, 1.05, -2.12, -2.04)]:
    collide(o)
capsule("pernas", 1.7, 0.745, -0.12, -0.86, 0.15)
capsule("tronco", 1.7, 0.76, -0.8, -1.42, 0.22)
bpy.ops.mesh.primitive_cylinder_add(radius=0.11, depth=0.5, vertices=24, location=W(1.7, 0.64, -1.78), rotation=(0, 1.5708, 0))
for o in list(bpy.data.objects):
    if o.type == "MESH" and o.name not in ("chao", "colchao", "cabeceira"):
        collide(o, 0.012)

# o cobertor: um lençol grosso que cai de cima, cobrindo do peito (z -1,38) até passar o pé da cama
W_, L_ = 1.62, 1.42
bpy.ops.mesh.primitive_grid_add(x_subdivisions=56, y_subdivisions=60, size=1)
cob = bpy.context.object; cob.name = "cobertor"
cob.scale = (W_, L_, 1); bpy.ops.object.transform_apply(scale=True)
cob.location = W(1.69, 1.12, -1.38 + L_ / 2)
cl = cob.modifiers.new("cloth", "CLOTH").settings
cl.quality = 8; cl.mass = 0.6; cl.tension_stiffness = 12; cl.compression_stiffness = 12; cl.shear_stiffness = 8; cl.bending_stiffness = 0.6
cl.air_damping = 2.5
cob.modifiers["cloth"].collision_settings.distance_min = 0.01
cob.modifiers["cloth"].collision_settings.use_self_collision = True
cob.modifiers["cloth"].collision_settings.self_distance_min = 0.008
for f in range(1, 71):
    sc.frame_set(f)
bpy.ops.object.modifier_apply(modifier="cloth")
# espessura e suavização
so = cob.modifiers.new("esp", "SOLIDIFY"); so.thickness = 0.03; so.offset = 1
sm = cob.modifiers.new("suave", "SUBSURF"); sm.levels = 1
bpy.ops.object.modifier_apply(modifier="esp"); bpy.ops.object.modifier_apply(modifier="suave")
bpy.ops.object.shade_smooth()
mat = bpy.data.materials.new("cobertor"); mat.use_nodes = True
mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.1, 0.13, 0.27, 1); mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
cob.data.materials.append(mat)
# exporta só o cobertor
for o in bpy.data.objects:
    o.select_set(o.name == "cobertor")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_format="GLB", export_apply=True, export_yup=True)
xs = [cob.matrix_world @ v.co for v in cob.data.vertices]; print("X three:", round(min(p.x for p in xs),3), round(max(p.x for p in xs),3), "Y three:", round(min(p.z for p in xs),3), round(max(p.z for p in xs),3))
zs = [v.co.z for v in cob.data.vertices]
print("COBERTOR OK", len(cob.data.vertices), "altura min/max (y three):", round(min(zs), 3), round(max(zs), 3))
