# Cachalote — mundo A: o mar (beat 1; vídeo 0,00–2,75 s; fusão com a língua em 2,15–2,75).
# O personagem nada (pernadas, braços remando com as palmas na água); a cabeça do cachalote sobe em volta dele e a mandíbula fecha
# a partir do 1º segundo, parando com folga medida (nunca encosta). Ondas do Ocean andando no tempo.
import bpy, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'anim_comum.py')).read())
_my = sys.argv[:]; sys.argv = ['b', '--', A_OUT, 'boca', str(A_SPP), '0.6667']
os.environ['JAW'] = '18'                                   # o modelo é montado já com a boca no ângulo FINAL (18°); a animação abre para 30° no começo
_src = open(os.path.join(HERE, 'personagem_mar.py')).read()
exec(_src[:_src.index("r = sc.render; r.engine = 'CYCLES'")])
sys.argv = _my
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

# nova busca de posição: o personagem fica NO MEIO do vão (entre cabeça e mandíbula, |dy| <= 0,15 m), o mais fundo possível
# com folga >= 9 cm já com a boca no ângulo final — assim ela fecha de verdade e nunca encosta
_c2 = [(_folga(xs, dy, yw), xs, dy, yw) for yw in (-15, 0, 15) for xs in (2.8, 3.2, 3.6, 4.0, 4.4) for dy in (-0.15, 0.0, 0.15)]
_ok2 = [c for c in _c2 if c[0] >= 0.09]; _f, XS, _dy, _yw = min(_ok2, key=lambda c: (c[1], -c[0])) if _ok2 else max(_c2)
print('BUSCA2 folga %.0f mm em XS=%.1f dy=%.2f yaw=%d' % (_f * 1000, XS, _dy, _yw)); WH['root'].matrix_world = _Mw(XS, _dy, _yw); upd()
POSE0 = snapshot_pose(arm)
JAW_OBJ = WH['mandibula']; ROT_Y0 = JAW_OBJ.rotation_euler.y; JAW_B = 18.0; JAW0 = 30.0       # rotation_y = radians(-rest + jaw)
def poe_jaw(a): JAW_OBJ.rotation_euler.y = ROT_Y0 + math.radians(a - JAW_B)
ROOT0 = WH['root'].matrix_world.copy()
WOBS = [WH['corpo'], WH['mandibula']] + WH['dentes'] + [o for o in WH['extras'] if o.type == 'MESH']
def folga_corpo():
    upd(); dg = bpy.context.evaluated_depsgraph_get(); e = body.evaluated_get(dg); m = e.to_mesh(); vb = [body.matrix_world @ v.co for v in m.vertices][::5]; e.to_mesh_clear()
    best = 1e9
    for o in WOBS:
        eo = o.evaluated_get(dg); mo = eo.to_mesh(); bv = BVHTree.FromPolygons([o.matrix_world @ v.co for v in mo.vertices], [p.vertices[:] for p in mo.polygons]); eo.to_mesh_clear()
        for v in vb:
            r_ = bv.find_nearest(v, 3.0)
            if r_[0] is not None: best = min(best, r_[3])
    return best
if os.environ.get('DBGJ'): exec(open(os.environ['DBGJ']).read())
# até onde a mandíbula pode fechar com folga >= 7 cm (medido, com o cachalote já na altura final)
JAW_FIM = 30.0
for a in (26, 23, 20, 18):
    poe_jaw(a); fo_ = folga_corpo(); print('FOLGA_JAW', a, round(fo_ * 1000))
    if fo_ >= 0.07: JAW_FIM = a
    else: break
poe_jaw(JAW0); print('JAW_FIM', JAW_FIM)

FACE0 = dict(FACE); MALHAS = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys]
def jaw_t(t): return JAW0 - (JAW0 - JAW_FIM) * E('pico_suave', 0.35, 2.90, t) if t > 0.35 else JAW0
def sobe_t(t): return -0.22 * (1 - E('freio', -0.2, 1.3, t)) if t < 1.3 else 0.0
def state(t):
    restore_pose(arm, POSE0); upd()
    for s_, sg in (('L', 1), ('R', -1)):                                           # remada: o antebraço varre na horizontal (as palmas ficam na água)
        D.rot_world(arm, P['lowerarm01.' + s_], Vector((0, 0, 1)), sg * 6.0 * math.sin(t * 5.2 + (0.0 if s_ == 'L' else 0.6)) * (1 - sstep(1.8, 2.4, t)))   # firma a mão antes da fusão com a língua
        ph = 0.0 if s_ == 'L' else math.pi                                        # pernada alternada (do quadril, joelho acompanha com atraso)
        D.rot_world(arm, P['upperleg01.' + s_], Vector((1, 0, 0)), 9.0 * math.sin(t * 6.0 + ph))
        D.rot_world(arm, P['lowerleg01.' + s_], Vector((1, 0, 0)), 7.0 * math.sin(t * 6.0 + ph - 0.9))
    D.rot_world(arm, P['head'], Vector((0, 0, 1)), 4.0 * sstep(0.4, 1.4, t))       # vira o rosto para a boca que fecha
    upd()
    k = 0.55 + 0.45 * sstep(0.3, 1.5, t); set_faces(MALHAS, {n: v * k for n, v in FACE0.items()})
    WH['root'].matrix_world = Matrix.Translation((0, 0, sobe_t(t))) @ ROOT0
    poe_jaw(jaw_t(t)); oc.time = 1.0 + t * 0.9
    upd()

tg = CH.lerp(H, 0.5); tg.z = NIVEL; hp = (W('wrist.R') + W('finger3-1.R')) / 2
exec(open(os.path.join(HERE, 'cam_AL.py')).read())
if CAMTEST:
    camtest_md('AL', [('A+L (mar e língua)', 0.00, 4.90, CAM_AL)]); raise SystemExit

render_setup(sc); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.cycles.max_bounces = 10; sc.cycles.transmission_bounces = 10; sc.cycles.volume_bounces = 1; sc.cycles.volume_step_rate = 4.0
exec(open(os.path.join(ROOT, 'tools', 'check_corpo.py')).read()); exec(open(os.path.join(ROOT, 'tools', 'check_contact.py')).read())
LOG = []
for f in lista_quadros():
    t = f / FPS
    out = os.path.join(A_OUT, 'f_%04d.png' % f)
    if not CHECK and not TT and os.path.exists(out): continue
    if CHECK and (f - A_F0) % CHECK_STEP: continue
    state(t); poe_cam(t); flo.location = cam.location + Vector((1.2, 0.3, 0.6)); flo.rotation_euler = (CH - flo.location).to_track_quat('-Z', 'Y').to_euler()
    if CHECK:
        RC = corpo_check(arm, [body, cal], tol_mm=0.3); lc, okc = corpo_relatorio(RC, 'A %.2f s' % t); LOG.append('%.2f s: autocolisão %s' % (t, 'ok' if okc else 'FALHA ' + ' | '.join(lc)))
        CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000); CK.pair('corpo x cachalote', body, WOBS, mode='ray'); CK.pair('calcao x cachalote', cal, WOBS, mode='ray')
        CK.camera(cam, [body, cal, sea] + WOBS); CK.frame(f); fo = folga_corpo()
        LOG.append('%.2f s: contato %s; folga corpo↔cachalote %.0f mm; mandíbula %.1f°' % (t, 'ok' if not CK.fails else '; '.join('%s %s' % (x[2], x[3]) for x in CK.fails), fo * 1000, jaw_t(t)))
        print(LOG[-2]); print(LOG[-1]); continue
    sc.render.filepath = out if not TT else os.path.join(A_OUT, 'tt_%05.2f.png' % t); bpy.ops.render.render(write_still=True)
if CHECK:
    open(os.path.join(A_OUT, 'check_A_%d_%d.md' % (A_F0, A_F1)), 'w').write('# Checagem — mar\n\n- mandíbula fecha de 30° até %.0f° (folga >= 7 cm medida)\n' % JAW_FIM + '\n'.join('- ' + x for x in LOG) + '\n')
