# Tiro — quadros de teste 1080x1920: T1 (2,60 s gancho: bala afundando a pele), T2 (8,90 s túnel), T3 (11,40 s cavidade temporária),
# T5 (30,50 s casca de cicatriz). T4 (luva + soro) fica num script próprio (mão do personagem fixo + check_corpo).
#   blender -b -P t_tiro.py -- <saida> <T1|T2|T3|T5> [spp] [res_scale]
import bpy, sys, os, math, time
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; MODE = argv[1]; SPP = int(argv[2]) if len(argv) > 2 else 32; RS = float(argv[3]) if len(argv) > 3 else 1.0
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
import coxa as X
sc = bpy.context.scene
cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam; cam_d.clip_start = 0.002
from mathutils import Matrix
def look(loc, tgt, lens, fstop, foco=None, up=(0, 0, 1)):
    f = (Vector(tgt) - Vector(loc)).normalized(); r_ = f.cross(Vector(up)).normalized(); u_ = r_.cross(f)
    cam.matrix_world = Matrix.Translation(loc) @ Matrix((r_, u_, -f)).transposed().to_4x4(); cam_d.lens = lens
    cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = fstop; cam_d.dof.focus_distance = foco or (Vector(tgt) - Vector(loc)).length
tecido = []
if MODE == 'T0':
    partes, lo, hi = X.pistola(); TIP = 0.0185
    b = X.projetil(TIP); parts = [b]; tecido = partes
    X.gas_e_clarao()
    w = bpy.data.worlds.new('Rua'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes
    env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(X.HDRI_RUA); w.node_tree.links.new(env.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = 1.0
    area = X.luzes((0, 0, 0)); sc.world = w
    area('Key', (0.05, -0.25, 0.25), 0.3, 6.0, (1.0, 0.95, 0.88)); area('FillP', (-0.15, -0.20, -0.05), 0.4, 4.0, (0.85, 0.9, 1.0)); area('Rim', (0.10, 0.20, 0.12), 0.15, 8.0, (1.0, 0.95, 0.9))
    t = Vector((0.000, 0, 0.0)); look(t + Vector((0.055, -0.125, 0.040)), t, 85, 11, up=(0.55, 0, 0.83))
elif MODE == 'T1':
    DENT = 0.0060; TIP = DENT
    pele = X.pele_externa(dent=DENT, tip_x=TIP); b = X.projetil(TIP); tecido = [pele]
    area = X.luzes((0, 0, 0))
    w = sc.world; N = w.node_tree.nodes; env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(X.HDRI_RUA); w.node_tree.links.new(env.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = 0.8
    area('Janela', (-0.06, -0.12, 0.20), 0.25, 7.0, (1.0, 0.90, 0.78)); area('Fill', (-0.20, 0.30, -0.10), 0.5, 5.0, (0.88, 0.92, 1.0))
    area('Rim', (0.02, 0.18, 0.16), 0.12, 6.0, (1.0, 0.96, 0.9))
    # barra da bermuda jeans desfocada no alto, atrás
    import bpy as _b
    m = bpy.data.materials.new('Jeans'); m.use_nodes = True; bb = m.node_tree.nodes['Principled BSDF']; bb.inputs['Base Color'].default_value = (0.10, 0.16, 0.30, 1); bb.inputs['Roughness'].default_value = 0.9
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.004, 0.0, 0.085)); j = bpy.context.object; j.scale = (0.01, 0.16, 0.03); j.data.materials.append(m)
    t = Vector((TIP - 0.007, 0, 0.0)); look(t + Vector((-0.017, -0.085, 0.004)), t + Vector((0.004, 0, 0)), 100, 22, up=(-1, 0, 0))
    parts = [b]
else:
    if MODE == 'T2': TIP = 0.0560; obs = X.bloco_corte(tunel_ate=TIP - X.L_B, tip_x=TIP)
    elif MODE == 'T3': TIP = 0.0620; obs = X.bloco_corte(tunel_ate=TIP - X.L_B, tip_x=TIP, cavidade=(0.045, 0.021, 0.0135))
    else: TIP = 0.0640; obs = X.bloco_corte(tip_x=TIP, cicatriz=True)
    b = X.projetil(TIP); parts = [b]; tecido = [obs[n] for n, *_ in X.LAY]
    area = X.luzes((0.04, 0, 0), quente=False)
    area('Key', (-0.25, -0.22, 0.28), 0.25, 5.0, (1.0, 0.93, 0.85)); area('Fill', (0.30, -0.20, -0.16), 0.35, 2.4, (0.86, 0.90, 1.0))
    area('Dentro', (TIP - 0.01, -0.07, 0.05), 0.06, 0.9, (1.0, 0.88, 0.78)); area('Rim', (TIP - 0.01, 0.06, 0.10), 0.12, 2.5, (1.0, 0.95, 0.9))
    m = bpy.data.materials.new('Fundo'); m.use_nodes = True; bb = m.node_tree.nodes['Principled BSDF']; bb.inputs['Base Color'].default_value = (0.42, 0.30, 0.25, 1); bb.inputs['Roughness'].default_value = 1
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.05, 0.2, 0.0), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(m)
    c = Vector((TIP - X.L_B * 0.55, 0, 0))
    UP = (-1, 0, 0)          # quadro em pé: a pele fica em cima e a bala desce (o eixo +X aponta para baixo na tela)
    if MODE == 'T2': t = Vector((0.036, 0, 0)); look(t + Vector((0.0, -0.118, 0.016)), t, 55, 11, up=UP)
    elif MODE == 'T3': t = Vector((0.040, 0, 0)); look(t + Vector((0.0, -0.150, 0.014)), t, 50, 11, up=UP)
    else: t = Vector((0.050, 0, 0)); look(t + Vector((0.004, -0.115, 0.016)), t, 50, 11, up=UP)
    if 'casca' in obs: tecido.append(obs['casca'])
    tecido += obs.get('vasos', [])
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8
r.resolution_x, r.resolution_y = int(1080 * RS), int(1920 * RS); r.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = float(os.environ.get('EXPO', 0.0))
r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 2))
bpy.context.view_layer.update()
exec(open('/home/user/Teste/tools/check_contact.py').read())
CK = ContactCheck(fps=30, tol_mm=0.05, unit_mm=1000)
for o in parts: CK.pair('bala × tecido', o, tecido, mode='ray')
CK.camera(cam, tecido + parts); CK.frame(0)
CK.report(os.path.join(OUT, 'contato_%s.md' % MODE), 'Contato — %s (bala × tecido, câmera)' % MODE)
print('DIM bala (mm):', tuple(round(d * 1000, 2) for d in b.dimensions))
if os.environ.get('NORENDER'): sys.exit(0)
t0 = time.time(); r.filepath = os.path.join(OUT, '%s.png' % MODE); bpy.ops.render.render(write_still=True); print('OK %s %.0f s' % (MODE, time.time() - t0))
