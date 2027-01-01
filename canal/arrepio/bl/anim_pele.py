# Arrepio — mundo BC: macro da pele por fora (B) que abre em cunha (C). 2,80–36,00 s (quadros 84–1080). 1 unidade = 1 mm.
#   blender -b -P anim_pele.py -- <saida> <f0> <f1> [passo]   (CHECK / CAMTEST / TT / RES / SPP: ver anim_comum.py)
import bpy, bmesh, sys, os, math, random
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'anim_comum.py')).read())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; COL = sc.collection
exec(open(os.path.join(HERE, 'pele.py')).read())

# ---------------------------------------------------------------- luz (a mesma dos quadros de teste aprovados T2–T4)
world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.70, 0.74, 0.80, 1); bg.inputs[1].default_value = 0.35
def area(name, loc, size, energy, color, tgt):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = color
    o = bpy.data.objects.new(name, l); COL.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
C0 = Vector((0.0, 0.0, -0.4))
KEY = area('Key', (-12, -4, 4.5), 6, 1600, (0.95, 0.97, 1.0), C0)
area('Fill', (5, -12, 2), 10, 700, (0.88, 0.92, 1.0), C0)
area('Rim', (2, 9, 6), 5, 900, (1.0, 0.93, 0.86), C0)
area('Dentro', (0.4, -3.0, -1.0), 2.0, 60, (1.0, 0.95, 0.92), (0.0, 0.0, -0.8))
K_B = (Vector((-12, -4, 4.5)), 6, 1600); K_C = (Vector((-6, -8, 10)), 8, 1400)
def poe_luz(t):                                    # a chave sai do rasante (relevo das bolinhas, por fora) para cima (corte) enquanto as abas abrem
    k = sstep(4.40, 6.20, t); KEY.location = K_B[0].lerp(K_C[0], k); KEY.data.size = K_B[1] + (K_C[1] - K_B[1]) * k
    KEY.data.energy = K_B[2] + (K_C[2] - K_B[2]) * k; KEY.rotation_euler = (C0 - KEY.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 40.5, -0.03)); bk = bpy.context.object
bk.data.materials.append(bpy.data.materials['pele_topo'])
me = bk.data; at = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', np.array([bk.matrix_world @ v.co for v in me.vertices], np.float32).ravel())
bpy.ops.object.modifier_add(type='SUBSURF'); bk.modifiers[0].subdivision_type = 'SIMPLE'; bk.modifiers[0].levels = bk.modifiers[0].render_levels = 6

cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); COL.objects.link(cam); sc.camera = cam
cd.clip_start = 0.02; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24.0

# ---------------------------------------------------------------- câmera numérica
V3 = lambda *a: Vector(a)
F_T2 = (V3(0.4, -6.5, 2.4), V3(0.3, 1.5, 0.2), 50.0)          # quadro de teste T2 aprovado (4,40 s, thumb-3)
F_C1 = (V3(0.1, -6.2, 0.55), V3(0.0, 0.0, -0.75), 30.0)       # dentro da cunha: folículo + músculo inteiros
F_T4 = (V3(0.15, -4.6, 0.25), V3(0.15, 0.0, -0.35), 40.0)      # quadro de teste T4 aprovado (19,05 s, "cima")
F_W = (V3(-0.2, -10.5, 2.3), V3(0.1, 0.8, -0.35), 32.0)        # revelação: o corte inteiro + a pele por cima com os vizinhos
S_B0 = (V3(-0.9, -10.0, 5.2), V3(0.3, 1.5, 0.2), 50.0)          # partida (fusão com o personagem): pele do antebraço vista de cima
MOVES = [
    Move(2.80, 4.02, 'pico_suave', 'push-in para o macro da bolinha', 'bolinha', to=F_T2),
    Move(3.72, 6.31, 'freio', 'avança pela cunha que abre (revelação)', 'pelo', to=F_C1),
    Move(5.30, 9.20, 'pico_suave', 'push-in do folículo ao músculo', 'folículo', scale=1.10, truck=0.25, lift=-0.04),
    Move(8.60, 12.59, 'pico_suave', 'deriva subindo', 'nervo', scale=1.08, lift=0.10),
    Move(11.90, 14.51, 'pico_suave', 'push-in até o nervo', 'nele', scale=1.10, truck=-0.12, lift=-0.06),
    Move(13.60, 19.05, 'pico_suave', 'push-in de impacto no giro do fio', 'cima', to=F_T4),
    Move(17.90, 20.85, 'pico_suave', 'sobe para a cúpula', 'sobe', scale=1.0, lift=0.25),
    Move(19.60, 25.55, 'pico_suave', 'pull-out de revelação (ar escapando)', 'quente', to=F_W),
    Move(24.30, 27.33, 'pico_suave', 'abre deslizando para os vizinhos', 'quase', scale=0.95, truck=0.90, lift=0.10),
    Move(26.20, 31.71, 'pico_suave', 'abre subindo pela onda', 'disparam', scale=0.94, lift=0.60),
    Move(30.60, 33.65, 'pico_suave', 'desliza com a onda', 'intensa', scale=0.97, truck=-0.70, lift=0.05),
    Move(32.80, 35.22, 'pico_suave', 'sobe sobre os vizinhos', 'mandar', scale=0.97, lift=0.35),
    Move(34.40, 36.60, 'pico_suave', 'deriva final', '(fim)', scale=0.97, truck=0.30),
]
CAM = Rig(*S_B0, MOVES)
def poe_cam(t):
    L_, T_, N_ = CAM.at(t); cam.location = L_; cam.rotation_euler = (T_ - L_).to_track_quat('-Z', 'Y').to_euler(); cd.lens = N_
    fp = Vector((T_.x, min(T_.y, 0.8), T_.z)) if t < 5.0 else Vector((T_.x, 0.0, T_.z))
    cd.dof.use_dof = True; cd.dof.focus_distance = (fp - L_).length; cd.dof.aperture_fstop = 4.0 + 2.0 * sstep(4.4, 6.3, t)
if CAMTEST:
    camtest_md('BC', [('BC (pele por fora e corte)', 2.80, 36.0, CAM)]); raise SystemExit

r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = A_SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8
r.resolution_x, r.resolution_y = A_RES; r.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 4)); r.image_settings.file_format = 'PNG'
def upd(): bpy.context.view_layer.update()
if CHECK:
    exec(open(os.path.join(ROOT, 'tools', 'check_contact.py')).read())
    CK = ContactCheck(fps=30, tol_mm=0.02, unit_mm=1.0)
    CK.pair('nervo x músculo', NERVE, [OBJ[0]['mus']], mode='ray')
    CK.pair('músculo x folículo', OBJ[0]['mus'], [OBJ[0]['fol']], mode='ray')
    CK.pair('fio x pele', HAIRS[0], [BACK], mode='normal')
for f in lista_quadros():
    t = f / FPS
    state_pele(t); poe_luz(t); poe_cam(t); upd()
    if CHECK:
        if f % CHECK_STEP: continue
        solid = [o for o in COL.objects if o.type == 'MESH' and not o.hide_render and o.name != 'camada_ar' and not o.name.startswith('nora')]
        CK.camera(cam, solid); CK.frame(f); continue
    r.filepath = os.path.join(A_OUT, ('tt_%05.2f.png' % t) if TT else ('f_%04d.png' % f))
    if os.path.exists(r.filepath) and not TT: continue
    bpy.ops.render.render(write_still=True)
if CHECK:
    CK.report(os.path.join(A_OUT, 'check_BC_%d_%d.md' % (A_F0, A_F1)), title='Contato — arrepio mundo BC')
