# Armadura — quadros de teste do figurino no personagem fixo (frente, lado, peito 3/4, axila com o braço levantado).
#   blender -b -P teste_armadura.py -- <saida> <frente|lado|peito|axila> [spp] [res_scale]
import bpy, sys, os, math
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
OUT, SHOT = argv[0], argv[1]; SPP = int(argv[2]) if len(argv) > 2 else 32; RS = float(argv[3]) if len(argv) > 3 else 0.4
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='/home/user/Teste/assets/personagem-raio-x.blend')
sys.path.insert(0, '/home/user/Teste/.claude/skills/zack-history-short/scripts'); import doc_pose as D
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'armadura_personagem.py')).read())
sc = bpy.context.scene; arm = bpy.data.objects['Raio_rig']; body = bpy.data.objects['Raio_body']; P = arm.pose.bones
def upd(): bpy.context.view_layer.update()
def nrm(*v): return Vector(v).normalized()
A = vestir()
# ---- pose: braços relaxados ao lado do corpo; na "axila" o braço direito sobe (a fresta abre)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
for s, sg in (('L', 1), ('R', -1)):
    if SHOT == 'axila' and s == 'R':
        D.aim(arm, P['upperarm01.' + s], nrm(-0.86, -0.18, 0.48)); D.aim(arm, P['upperarm02.' + s], nrm(-0.86, -0.18, 0.48))
        D.aim(arm, P['lowerarm01.' + s], nrm(-0.45, -0.55, 0.70)); D.aim(arm, P['lowerarm02.' + s], nrm(-0.45, -0.55, 0.70))
    else:
        D.aim(arm, P['upperarm01.' + s], nrm(0.52 * sg, 0.02, -0.85)); D.aim(arm, P['upperarm02.' + s], nrm(0.52 * sg, 0.02, -0.85))
        D.aim(arm, P['lowerarm01.' + s], nrm(0.14 * sg, -0.30, -0.94)); D.aim(arm, P['lowerarm02.' + s], nrm(0.14 * sg, -0.30, -0.94))
upd(); bpy.ops.object.mode_set(mode='OBJECT'); upd()
# ---- luz: sol baixo lateral + preenchimento + recorte; fundo de campo nublado (cor neutra desfocada)
w = bpy.data.worlds.new('W'); sc.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (0.42, 0.46, 0.50, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
def luz(n, k, loc, tgt, e, col, size=1.0, ang=None):
    l = bpy.data.lights.new(n, k); l.energy = e; l.color = col
    if k == 'AREA': l.size = size
    if k == 'SUN': l.angle = math.radians(ang or 3)
    o = bpy.data.objects.new(n, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
pc = arm.matrix_world @ P['spine01'].head
luz('Sol', 'SUN', pc + Vector((-3, -2, 1.2)), pc, 4.0, (1.0, 0.93, 0.84), ang=2)
luz('Fill', 'AREA', pc + Vector((2.2, -2.5, 0.3)), pc, 220, (0.85, 0.90, 1.0), 2.5)
luz('Rim', 'AREA', pc + Vector((1.2, 2.2, 0.9)), pc, 260, (1.0, 0.95, 0.9), 1.5)
cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.clip_start = 0.01
def look(loc, tgt, lens):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
if SHOT == 'frente': look(pc + Vector((0, -3.2, -0.05)), pc + Vector((0, 0, -0.10)), 38)
elif SHOT == 'lado': look(pc + Vector((3.2, -0.2, -0.05)), pc + Vector((0, 0, -0.10)), 38)
elif SHOT == 'peito': look(pc + Vector((0.55, -0.85, 0.05)), pc + Vector((0.02, 0, -0.02)), 40)
elif SHOT == 'nome':
    nm_ = Vector((-0.08, -0.3, (arm.matrix_world @ P['spine01'].head).z + 0.045)); look(nm_ + Vector((0, -0.45, 0)), nm_ + Vector((0, 0.3, 0)), 60)
elif SHOT == 'axila':
    ax = arm.matrix_world @ P['upperarm01.R'].head; look(ax + Vector((-0.55, -0.75, -0.15)), ax + Vector((0.02, 0, -0.08)), 40)
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y = int(1080 * RS), int(1920 * RS); r.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
# ---- conferências: autocolisão (corpo + gambeson + placas) e contato armadura × corpo × armadura; câmera fora
exec(open('/home/user/Teste/tools/check_corpo.py').read())
corpo_objs = [o for o in (body, A['gambeson']) if o]
RC = corpo_check(arm, corpo_objs, tol_mm=0.3); LC, OKC = corpo_relatorio(RC, 'armadura %s' % SHOT)
exec(open('/home/user/Teste/tools/check_contact.py').read())
CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000)
pec = A['pecas'] + A['bordas']; suit = bpy.data.objects.get('Human.male_casualsuit06')
CK.pair('corpo x placas', body, pec, mode='ray'); CK.pair('gambeson x placas', A['gambeson'], pec, mode='ray')
CK.pair('corpo x gambeson', body, [A['gambeson']], mode='ray')
def _mesma(a_, b_):  # a borda virada é parte da própria chapa (soldada): não conta como outra peça
    return a_.name.split('_borda')[0] == b_.name.split('_borda')[0]
for i, a_ in enumerate(pec):
    outras = [b_ for j, b_ in enumerate(pec) if j != i and not _mesma(a_, b_)]
    CK.pair('%s x outras placas' % a_.name, a_, outras, mode='ray')
if os.environ.get('DBGA'): exec(open(os.environ['DBGA']).read())
CK.camera(cam, [body, A['gambeson']] + pec); CK.frame(1)
CK.report(os.path.join(OUT, 'contato_%s.md' % SHOT), title='Contato — armadura %s' % SHOT)
with open(os.path.join(OUT, 'contato_%s.md' % SHOT), 'a') as fh: fh.write('\n' + '\n'.join(LC) + '\n')
print('\n'.join(LC))
r.filepath = os.path.join(OUT, 'arm_%s.png' % SHOT); bpy.ops.render.render(write_still=True); print('OK')
