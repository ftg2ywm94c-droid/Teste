# C1 calibração: prepara o CarConcept (Khronos glTF-Sample-Assets, CC-BY 4.0, Eric Chadwick / DGG, a partir de modelo CC0 de "Unity Fan")
# para o nosso padrão: frente para -z (three), chão em y=0, motorista em x<0, volante movido para o banco do motorista,
# porta do motorista com dobradiça ("porta"), eixo do volante ("volante", +Y local aponta para o motorista), rodas com pivô ("roda_*").
import bpy, mathutils, sys, numpy as np
src, dst, SC = sys.argv[-3], sys.argv[-2], float(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
O = bpy.data.objects
W = lambda o: [o.matrix_world @ v.co for v in o.data.vertices]
# 1) volante para o banco esquerdo do arquivo (x≈+0.41 no Blender = motorista depois da rotação)
seat = [v for v in W(O['InteriorSeatsColor1']) if v.x > 0]; sx = (min(v.x for v in seat) + max(v.x for v in seat)) / 2
for n in ['InteriorSteeringCylinder', 'InteriorSteeringBase', 'InteriorSteeringDash', 'InteriorSteeringDashColumn', 'InteriorSteeringHandleL', 'InteriorSteeringHandleR']:
    o = O[n]; mw = o.matrix_world.copy(); mw.translation.x += sx; o.matrix_world = mw
bpy.context.view_layer.update()
# 2) eixo do volante pelo anel (PCA)
P = np.array([[*v] for v in W(O['InteriorSteeringWheel02'])]); c = P.mean(0); _, _, vt = np.linalg.svd(P - c); nrm = mathutils.Vector(vt[2])
if nrm.y < 0: nrm = -nrm          # para trás (+y no Blender = para o motorista, a frente é -y)
R = max(np.linalg.norm((P - c) - np.outer((P - c) @ vt[2], vt[2]), axis=1))
ev = O.new if False else None
def empty(name, loc, rot=None):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.location = loc
    if rot is not None: e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = rot
    return e
vol = empty('volante', mathutils.Vector(c), mathutils.Vector((0, 0, 1)).rotation_difference(nrm))
bpy.context.view_layer.update()
for n in ['InteriorSteeringCylinder']:
    o = O[n]; mw = o.matrix_world.copy(); o.parent = vol; o.matrix_world = mw
# 3) porta do motorista com dobradiça na frente
d = O['BodyDoorLColor1']; dv = W(d); hinge = mathutils.Vector((max(v.x for v in dv) - 0.05, min(v.y for v in dv) + 0.04, d.matrix_world.translation.z))
por = empty('porta', hinge); bpy.context.view_layer.update(); mw = d.matrix_world.copy(); d.parent = por; d.matrix_world = mw
# 4) rodas: pivô limpo
for n in ['WheelFrontL', 'WheelFrontR', 'WheelRearL', 'WheelRearR']:
    w = O[n]; e = empty('roda_' + n[5:], w.matrix_world.translation.copy()); bpy.context.view_layer.update(); mw = w.matrix_world.copy(); w.parent = e; w.matrix_world = mw
# 5) raiz: gira 180° (frente para +y no Blender = -z no three), chão em 0, centro entre eixos, escala
root = empty('carro_conceito', (0, 0, 0)); bpy.context.view_layer.update()
for o in list(O):
    if o.parent is None and o is not root: mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = mw
tread = [v for n in O.keys() if 'Tiretread' in n or 'Tire' in n for v in (W(O[n]) if O[n].type == 'MESH' else [])]
allz = [v.z for o in O if o.type == 'MESH' and o.name.startswith('Wheel') for v in W(o)]
z0 = min(allz); yc = (O['roda_FrontL'].location.y + O['roda_RearL'].location.y) / 2
root.location = (0, 0, 0); root.rotation_euler = (0, 0, np.pi); root.scale = (SC, SC, SC)
bpy.context.view_layer.update()
# desloca: chão e centro (antes da rotação: y -> -y)
root.location = (0, yc * SC, -z0 * SC)
bpy.context.view_layer.update()
import json
info = {k: list(O[k].matrix_world.translation) for k in ['volante', 'porta', 'roda_FrontL', 'roda_RearL']}
info['volante_R'] = R * SC; info['banco_x'] = sx * SC
cush = [v for v in W(O['InteriorSeatsColor1']) if v.z < 0.55 * SC + 1 and v.x < 0]
allm = [v for o in O if o.type == 'MESH' for v in W(o)]
info['bbox'] = [[min(v[i] for v in allm) for i in range(3)], [max(v[i] for v in allm) for i in range(3)]]
print('INFO', json.dumps(info))
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_apply=False, export_yup=True)
