# Arrepio — quadros de teste T2 (macro da bolinha, por fora), T3 (entrada pela cunha), T4 (músculo encurtado puxando o folículo).
#   blender -b -P t_pele.py -- <saida_dir> <T2|T3|T4|T4close> [spp] [res_scale]
import bpy, bmesh, sys, os, math, random
import numpy as np
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index('--') + 1:]
OUT, QT = argv[0], argv[1]; SPP = int(argv[2]) if len(argv) > 2 else 48; RSC = float(argv[3]) if len(argv) > 3 else 0.5
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; COL = sc.collection
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'pele.py')).read())
# quando: T2 = 4,40 s (thumb-3, pele já arrepiada por fora); T3 = 6,00 s (as abas abrem, a lente entra); T4 = 19,05 s ("cima", fio em pé)
TQ = {'T2': 4.40, 'T3': 5.30, 'T4': 19.05, 'T4close': 19.05}[QT]
info = state_pele(TQ)

# ---------------------------------------------------------------- luz: chave fria-neutra de cima, preenchimento de frente, contorno quente; luz própria dentro do corte
world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.70, 0.74, 0.80, 1); bg.inputs[1].default_value = 0.35
def area(name, loc, size, energy, color, tgt):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = color
    o = bpy.data.objects.new(name, l); COL.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
C0 = Vector((0.0, 0.0, -0.4))
area('Key', (-12, -4, 4.5) if QT == 'T2' else (-6, -8, 10), 6 if QT == 'T2' else 8, 1600 if QT == 'T2' else 1400, (0.95, 0.97, 1.0), C0)   # T2: luz rasante para o relevo das bolinhas
area('Fill', (5, -12, 2), 10, 700, (0.88, 0.92, 1.0), C0)
area('Rim', (2, 9, 6), 5, 900, (1.0, 0.93, 0.86), C0)
area('Dentro', (0.4, -3.0, -1.0), 2.0, 60, (1.0, 0.95, 0.92), (0.0, 0.0, -0.8))         # luz própria do interior do corte
# fundo: o braço continua desfocado (plano de pele grande, bem atrás) para não ficar "ilha" no vazio
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 40.5, -0.03)); bk = bpy.context.object
bk.data.materials.append(bpy.data.materials['pele_topo'])
me = bk.data; at = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', np.array([bk.matrix_world @ v.co for v in me.vertices], np.float32).ravel())
bpy.ops.object.modifier_add(type='SUBSURF'); bk.modifiers[0].subdivision_type = 'SIMPLE'; bk.modifiers[0].levels = bk.modifiers[0].render_levels = 6

cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); COL.objects.link(cam); sc.camera = cam
cam_d.clip_start = 0.02; cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 24.0
def look(loc, tgt, lens, fstop, focus):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = lens
    cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = fstop; cam_d.dof.focus_distance = (Vector(focus) - Vector(loc)).length
if QT == 'T2':        # rasante de frente sobre a pele: o fio central e as bolinhas em volta
    look(Vector((0.4, -6.5, 2.4)), Vector((0.3, 1.5, 0.2)), 50, 4.0, Vector((0.3, 0.8, 0.1)))
elif QT == 'T3':      # a lente chega na fenda que abre: as abas se afastam e aparece a face do corte
    look(Vector((0.1, -9.5, 2.0)), Vector((0.0, 0.0, -0.8)), 30, 5.6, Vector((0.0, 0.0, -0.7)))
elif QT == 'T4':      # dentro do corte: folículo, fio e músculo, com o fio quase em pé saindo pela superfície
    look(Vector((0.15, -4.6, 0.25)), Vector((0.15, 0.0, -0.35)), 40, 6.0, Vector((0.15, 0.0, -0.5)))
else:                 # zoom no contato: inserção do músculo no folículo e na derme
    A, B = info[0]['A'], info[0]['B']; m_ = A.lerp(B, 0.18)                       # inserção no folículo + nervo encostado embaixo
    look(Vector((m_.x + 0.05, -2.6, m_.y + 0.10)), Vector((m_.x + 0.05, 0.0, m_.y - 0.05)), 50, 8.0, Vector((m_.x, 0.0, m_.y)))
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8
r.resolution_x, r.resolution_y = int(1080 * RSC), int(1920 * RSC); r.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 4)); bpy.context.view_layer.update()

# ---------------------------------------------------------------- contato (tools/check_contact.py) + medidas do músculo
exec(open('/home/user/Teste/tools/check_contact.py').read())
CK = ContactCheck(fps=30, tol_mm=0.02, unit_mm=1.0)
solid = [o for o in COL.objects if o.type == 'MESH' and not o.hide_render and o.name not in ('camada_ar',) and not o.name.startswith('nora')]
CK.camera(cam, solid); CK.frame(int(round(TQ * 30)))
i0 = info[0]
rep = ['# Contato — %s (t = %.2f s)' % (QT, TQ), '',
       '- Músculo: comprimento %.3f mm em repouso → %.3f mm agora (%.0f%% mais curto); engrossa %.0f%% no meio' % (i0['L0'], i0['Lc'], 100 * (1 - i0['Lc'] / i0['L0']), 100 * ((i0['L0'] / i0['Lc']) ** 0.95 - 1)),
       '- Ângulo do fio: %.1f° acima da pele' % math.degrees(math.atan2(i0['dv'].y, i0['dv'].x)),
       '- Inserções travadas: na bainha do folículo (lado obtuso, a 55%% do comprimento a partir do poro) e na derme a 0,20 mm abaixo da superfície',
       '- Câmera: %s' % ('fora da geometria' if not CK.fails else '; '.join(str(f) for f in CK.fails))]
open(os.path.join(OUT, 'contato_%s.md' % QT), 'w').write('\n'.join(rep) + '\n'); print('\n'.join(rep))
r.filepath = os.path.join(OUT, '%s.png' % QT); bpy.ops.render.render(write_still=True); print('OK', QT)
