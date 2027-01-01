# Teste do Sculta — quadro 1080x1920: a ponta de flecha (GLB do Sculta) na palma da mão direita do personagem fixo do Raio-X,
# em macro, com a luz do vídeo da flecha. Só LÊ o personagem e as funções da flecha: nenhum arquivo dos canais é alterado.
# Uso: blender -b -P cena_teste.py -- <saida.png> [regua.png]
import bpy, bmesh, sys, os, math, time, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
T0 = time.time()
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]; OUT_REGUA = A[1] if len(A) > 1 else None
AQUI = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath='/home/user/Teste/assets/personagem-raio-x.blend')     # aberto só para leitura (não é salvo)
sys.path.insert(0, '/home/user/Teste/canal/flecha/bl'); import flecha_obj as F             # campo() e mat_aco() da flecha, só leitura
sys.path.insert(0, '/home/user/Teste/.claude/skills/zack-history-short/scripts'); import doc_pose as D
sc = bpy.context.scene; arm = bpy.data.objects['Raio_rig']; body = bpy.data.objects['Raio_body']; P = arm.pose.bones
ESCALA = 1.70 / 1.975; arm.scale = (ESCALA,) * 3; arm.location = (0, 0, arm.location.z * ESCALA)    # mesma escala da cena da flecha
def upd(): bpy.context.view_layer.update()
def W(b, tail=False): upd(); pb = P[b]; return arm.matrix_world @ (pb.tail if tail else pb.head)

# ---------------- pose: braço direito junto ao corpo, antebraço para a frente, palma para cima, dedos levemente curvos
D.aim(arm, P['upperarm01.R'], Vector((-0.10, -0.30, -1.0))); D.aim(arm, P['upperarm02.R'], Vector((-0.10, -0.30, -1.0)))
D.aim(arm, P['lowerarm01.R'], Vector((0.22, -1.0, 0.12))); D.aim(arm, P['lowerarm02.R'], Vector((0.22, -1.0, 0.12)))
D.aim(arm, P['wrist.R'], Vector((0.22, -1.0, 0.05)))
# braço esquerdo relaxado, um pouco afastado da coxa (na pose do arquivo a mão esquerda entra na calça)
D.aim(arm, P['upperarm01.L'], Vector((0.26, 0.03, -1.0))); D.aim(arm, P['upperarm02.L'], Vector((0.26, 0.03, -1.0)))
D.aim(arm, P['lowerarm01.L'], Vector((0.30, -0.15, -1.0))); D.aim(arm, P['lowerarm02.L'], Vector((0.30, -0.15, -1.0)))
def palma():
    a_, b_, c_ = W('finger2-1.R'), W('finger5-1.R'), W('wrist.R'); n = (b_ - c_).cross(a_ - c_).normalized()
    return (W('wrist.R') + W('finger3-1.R')) / 2, -n     # -n: lado da palma (conferido no quadro de prévia)
ax = (W('wrist.R', tail=True) - W('lowerarm01.R')).normalized(); melhor = None
for g in range(0, 360, 5):                                    # gira o antebraço no próprio eixo até a palma olhar para cima
    D.rot_world(arm, P['lowerarm02.R'], ax, 5 if g else 0); c_, n_ = palma()
    if melhor is None or n_.z > melhor[1]: melhor = (g, n_.z)
D.rot_world(arm, P['lowerarm02.R'], ax, melhor[0] - 355)
for b_ in [b for b in P.keys() if b.endswith('.R') and b.startswith('finger') and not b.startswith('finger1')]:
    pb = P[b_]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(18 if b_.endswith('-1.R') else 24), 0, 0)
for j, a_ in ((1, 8), (2, 10), (3, 8)):
    pb = P['finger1-%d.R' % j]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(a_), 0, 0)
upd(); PC, PN = palma(); print('PALMA normal', tuple(round(x, 2) for x in PN), 'centro', tuple(round(x, 3) for x in PC))

# ---------------- importa o GLB do Sculta (metros; glTF é Y-up e o importador converte para Z-up)
bpy.ops.import_scene.gltf(filepath=os.path.join(AQUI, 'ponta.glb'))
pt = [o for o in bpy.context.selected_objects if o.type == 'MESH'][0]; pt.name = 'Ponta_Sculta'
for o in bpy.context.selected_objects:
    if o != pt and o.type == 'EMPTY': pt.parent = None
bpy.ops.object.select_all(action='DESELECT'); pt.select_set(True); bpy.context.view_layer.objects.active = pt
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True); upd()
V0 = [v.co.copy() for v in pt.data.vertices]
mn = Vector([min(v[i] for v in V0) for i in range(3)]); mx = Vector([max(v[i] for v in V0) for i in range(3)])
MEDIDA = tuple(round((mx[i] - mn[i]) * 1000, 2) for i in range(3)); print('MEDIDA no Blender (mm)', MEDIDA)
# aço escovado: mesma textura CC0 da lâmina da flecha (Metal012, ambientCG), com o risco do escovado na escala da peça
m = F.mat_aco('AcoEscovado', rough=0.30, tint=(0.56, 0.57, 0.59))
m.node_tree.nodes['Mapping'].inputs['Scale'].default_value = (60, 60, 60); m.node_tree.nodes['Principled BSDF'].inputs['Anisotropic'].default_value = 0.6
pt.data.materials.clear(); pt.data.materials.append(m)
for p_ in pt.data.polygons: p_.use_smooth = False

# ---------------- apoia na palma: eixo da flecha ao longo dos dedos (girado 18°), lâmina deitada; assenta por busca de contato
dg = bpy.context.evaluated_depsgraph_get(); eb = body.evaluated_get(dg); mb = eb.to_mesh()
BV = [body.matrix_world @ v.co for v in mb.vertices]; BT = BVHTree.FromPolygons(BV, [tuple(p.vertices) for p in mb.polygons]); eb.to_mesh_clear()
dedos = (W('finger3-1.R') - W('wrist.R')); dedos = (dedos - PN * dedos.dot(PN)).normalized()
fx = (Matrix.Rotation(math.radians(18), 3, PN) @ dedos).normalized(); fy = PN.cross(fx).normalized()
def pose_ponta(incl, centro, rol=0.0):
    R3 = Matrix.Rotation(math.radians(rol), 3, fx) @ Matrix.Rotation(math.radians(incl), 3, fy) @ Matrix((fx, fy, PN)).transposed()
    return Matrix.Translation(centro) @ R3.to_4x4()
def folgas(M):
    out = []
    for v in V0:
        p = M @ v; h = BT.ray_cast(p, -PN, 0.2)
        out.append((h[3] if h[0] is not None else 1.0, v))
    return out
melhor = None
for incl, rol in [(x * 0.5, y * 1.0) for x in range(-60, 61) for y in range(-16, 17, 2)]:
    M = pose_ponta(incl, PC + PN * 0.03, rol); fs = folgas(M); d0 = min(f for f, v in fs)
    M = Matrix.Translation(-PN * (d0 - 0.0002)) @ M; fs = [(f - d0 + 0.0002, v) for f, v in fs]
    g_fio = min(f for f, v in fs if v.x > 0.012); g_haste = min(f for f, v in fs if v.x < -0.002)
    sc_ = max(g_fio, g_haste)
    if melhor is None or sc_ < melhor[0]: melhor = (sc_, incl, M, g_fio, g_haste, rol)
pt.matrix_world = melhor[2]; upd()
print('APOIO inclinação %.1f° rolagem %.0f°  folga fio %.2f mm  folga haste %.2f mm' % (melhor[1], melhor[5], melhor[3] * 1000, melhor[4] * 1000))

# ---------------- checagens (Seção 14): ponta × mão (check_contact) e autocolisão do corpo (check_corpo)
exec(open('/home/user/Teste/tools/check_contact.py').read())
CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000); CK.pair('ponta × mão', pt, [body])
cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
ALVO = pt.matrix_world @ Vector((0.004, 0, 0)) + fx * 0.012; VIS = (PN * 0.72 + fx * 0.40 - fy * 0.50).normalized()
cam_d.lens = 85; cam_d.clip_start = 0.005; DIST = 0.125 * 85 / 36; cam.location = ALVO + VIS * DIST
cam.rotation_euler = (ALVO - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam_d.dof.use_dof = True; cam_d.dof.focus_distance = DIST; cam_d.dof.aperture_fstop = 8.0
CK.camera(cam, [body, pt]); CK.frame(1)
ok_ck = CK.report(os.path.join(AQUI, 'check_contato.md'), 'Contato — ponta do Sculta na mão do personagem (quadro de teste)')
exec(open('/home/user/Teste/tools/check_corpo.py').read())
ROUPA = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm and o != body and o.visible_get()]
RC = corpo_check(arm, [body] + ROUPA, tol_mm=0.3); lc_, ok_c = corpo_relatorio(RC, 'quadro de teste')
open(os.path.join(AQUI, 'check_corpo.md'), 'w').write('\n'.join(lc_) + '\n')

# ---------------- luz do vídeo da flecha (mesmo HDRI de campo, sol a 12°, azimute girado 96°), cor e exposição do W2
sun, sdir = F.campo(sun_strength=4.5, hdri_strength=1.0, rot_z=math.radians(96), sun_elev=12)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.15
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 96; sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, int(os.environ.get('PCT', 100)); r.film_transparent = False
if os.environ.get('PCT'): sc.cycles.samples = 16
r.image_settings.file_format = 'PNG'; r.filepath = OUT; bpy.ops.render.render(write_still=True)
T_R = time.time() - T0

# ---------------- régua milimetrada (conferência da escala): vista de cima, ortográfica, ponta ao lado da régua
if OUT_REGUA:
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); rg = bpy.data.meshes.new('Regua'); bm.to_mesh(rg); bm.free()
    reg = bpy.data.objects.new('Regua', rg); sc.collection.objects.link(reg); reg.scale = (0.060, 0.010, 0.0008)
    mr = bpy.data.materials.new('ReguaMat'); mr.use_nodes = True; mr.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.9, 0.85, 0.55, 1); rg.materials.append(mr)
    mk = bpy.data.materials.new('Traco'); mk.use_nodes = True; mk.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.02, 0.02, 0.02, 1)
    y0 = -0.5 * 0.010
    for i in range(0, 61):
        L_ = 0.005 if i % 10 == 0 else (0.0035 if i % 5 == 0 else 0.002)
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); me = bpy.data.meshes.new('t%d' % i); bm.to_mesh(me); bm.free(); me.materials.append(mk)
        t = bpy.data.objects.new('Traco%d' % i, me); sc.collection.objects.link(t); t.parent = None
        t.scale = (0.00022, L_, 0.0002); t.location = (-0.030 + i * 0.001, y0 + L_ / 2, 0.0005)
    grp = [reg] + [o for o in bpy.data.objects if o.name.startswith('Traco')]
    base = Vector((0.0, 0.0, 3.0))
    for o in grp: o.location = o.location + base
    cp = pt.copy(); cp.data = pt.data; sc.collection.objects.link(cp); cp.matrix_world = Matrix.Translation(base + Vector((-0.030 + 0.015, 0.014, 0.004)))   # haste começa no 0 da régua
    lt = bpy.data.lights.new('LuzRegua', 'SUN'); lt.energy = 3.0; lo = bpy.data.objects.new('LuzRegua', lt); sc.collection.objects.link(lo)
    c2 = bpy.data.cameras.new('CamRegua'); c2.type = 'ORTHO'; c2.ortho_scale = 0.070; co = bpy.data.objects.new('CamRegua', c2); sc.collection.objects.link(co)
    co.location = base + Vector((0.0, 0.006, 0.3)); co.rotation_euler = (0, 0, 0); c2.clip_end = 1.0; sc.camera = co
    r.resolution_x, r.resolution_y = 1080, 720; sc.cycles.samples = 24; r.filepath = OUT_REGUA; bpy.ops.render.render(write_still=True)
json.dump({'medida_mm': MEDIDA, 'apoio_inclinacao': melhor[1], 'folga_fio_mm': melhor[3] * 1000, 'folga_haste_mm': melhor[4] * 1000,
           'check_contact': bool(ok_ck), 'check_corpo': bool(ok_c), 'tempo_quadro_s': T_R}, open(os.path.join(AQUI, 'resultado_blender.json'), 'w'), indent=1)
print('FIM', json.load(open(os.path.join(AQUI, 'resultado_blender.json'))))
