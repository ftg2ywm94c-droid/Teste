# Armadura — mundo X (beat 9, 28,60–32,50 s): PAYOFF em corte da axila. A ponta chega pela fresta, encosta nos anéis da malha
# em 30,37 s ("entrava"), empurra 1 mm e os anéis em volta afastam de leve. Para no contato: sem sangue e sem ferida.
# Fusão E2×X 28,60–29,20.
#   blender -b -P anim_X.py -- <saida> <quadro_ini> <quadro_fim> [passo]
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'anim_comum.py')).read())
_argv = sys.argv; sys.argv = ['blender', '--', A_OUT, 'axila', str(A_SPP), '0.5']
_src = open(os.path.join(HERE, 'quadros.py')).read()
exec(_src[:_src.index("checar_lamina = True")])
SHOT = 'axila'
_ma = _src.index("def malha_aneis"); _mb = _src.index("if SHOT == 'axila':"); exec(_src[_ma:_mb])
_x0 = _mb + len("if SHOT == 'axila':"); _x1 = _src.index("# ------------------------------------------------------------------ render")
exec('if True:' + _src[_x0:_x1])                                            # bloco do quadro de teste aprovado (corte, malha, ponta encostada)
Z = Vector((0, 0, 1))
M_TIP = LAM.matrix_world.copy(); DD = dd.copy()
P_C = tipP.copy()                                                           # ponto de contato da ponta
F_X = (cam.location.copy(), alvo - nd * 0.015 + Vector((0, 0, -0.01)), 34.0)

# ---------------- anéis: base e afastamento em volta da ponta
_mv = MAL.data.vertices; NV = len(_mv); BASE = np.empty(NV * 3); _mv.foreach_get('co', BASE); BASE = BASE.reshape(-1, 3)
_rel = BASE - np.array(P_C); _ax = np.array(DD)
_lat = _rel - np.outer(_rel @ _ax, _ax); _ld = np.linalg.norm(_lat, axis=1) + 1e-9
_W = np.exp(-(np.linalg.norm(_rel, axis=1) / 0.009) ** 2)
DIR_LAT = _lat / _ld[:, None]
def aneis(amp):
    co = BASE + DIR_LAT * (_W * amp)[:, None]; _mv.foreach_set('co', co.ravel()); MAL.data.update()

T_HIT = 30.37
def poe_cena(t):
    chega = 0.045 * (1 - E('freio', 28.40, T_HIT, t))                       # vem de 4,5 cm (o fim do mundo E2) até encostar
    empurra = 0.0010 * E('pico_suave', T_HIT, T_HIT + 0.25, t)              # depois do contato, empurra 1 mm
    LAM.matrix_world = Matrix.Translation(DD * (empurra - chega)) @ M_TIP
    aneis(0.0016 * E('freio', T_HIT, T_HIT + 0.22, t))                       # os anéis em volta da ponta abrem 1,6 mm (1 quadro de atraso)
    upd()

# ---------------- câmera numérica (chega no quadro aprovado da axila em "entrava")
def afasta(F, s, sobe=0.0, lado=0.0):
    L_, T_, N_ = F; v = (L_ - T_) * s; r_ = v.normalized().cross(Z).normalized()
    return (T_ + v + Z * sobe + r_ * lado, T_ + Z * sobe + r_ * lado, N_)
X_MOVES = [
    Move(28.30, T_HIT, 'pico_suave', 'push-in de impacto na ponta', 'entrava', to=F_X),
    Move(29.70, 33.20, 'pico_suave', 'deriva final aproximando e descendo', '(fim)', scale=1.05, truck=-0.004, lift=-0.004),
]
CAM_X = Rig(*afasta(F_X, 1.34, sobe=0.012, lado=0.010), X_MOVES)
def poe_cam(t):
    L_, T_, N_ = CAM_X.at(t); cam.location = L_; cam.rotation_euler = (T_ - L_).to_track_quat('-Z', 'Y').to_euler(); cd.lens = N_
    cd.dof.use_dof = True; cd.dof.focus_distance = (P_C - L_).length; cd.dof.aperture_fstop = 6.0

if CAMTEST:
    camtest_md('X', [('X (axila em corte)', 28.60, 32.50, CAM_X)]); raise SystemExit

r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = A_SPP; sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y = A_RES; r.resolution_percentage = 100; r.use_persistent_data = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = -0.55
cc_ = S_['c']; luz('FillBaixo', 'AREA', cc_ + Vector((0.0, -0.9, -0.35)), cc_ + Vector((0, 0, -0.10)), 160, (0.92, 0.95, 1.0), 1.6)
luz('FillLado', 'AREA', cc_ + Vector((-0.9, -0.3, -0.25)), cc_ + Vector((0, 0, -0.10)), 110, (1.0, 0.96, 0.9), 1.4)
bg.inputs['Strength'].default_value = 0.8
if os.environ.get('THREADS'): r.threads_mode = 'FIXED'; r.threads = int(os.environ['THREADS'])
if CHECK:
    exec(open(os.path.join(ROOT, 'tools', 'check_corpo.py')).read()); exec(open(os.path.join(ROOT, 'tools', 'check_contact.py')).read())
    CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000)
    CK.pair('ponta x malha/acolchoado/placa', LAM, [MAL, S_['gamb']] + S_['placas'], mode='ray')
    CK.pair('malha x acolchoado', MAL, [S_['gamb']], mode='ray'); CK.pair('malha x placas', MAL, S_['placas'], mode='ray')
    LOG = []
for f in lista_quadros():
    t = f / FPS
    poe_cena(t); poe_cam(t); upd()
    if CHECK:
        if f % CHECK_STEP: continue
        if not LOG:
            RC = corpo_check(arm, [body, GB], tol_mm=0.3); LC, OKC = corpo_relatorio(RC, 'armadura X')   # o corpo não se mexe neste mundo
            LOG.append('autocolisão (pose fixa do braço levantado): %s' % ('ok' if OKC else 'FALHA'))
        CK.camera(cam, [S_['corpo'], S_['gamb'], LAM, MAL] + S_['placas'] + S_['caps']); CK.frame(f)
        continue
    r.filepath = os.path.join(A_OUT, ('tt_%05.2f.png' % t) if TT else ('f_%04d.png' % f))
    if os.path.exists(r.filepath) and not TT: continue
    bpy.ops.render.render(write_still=True)
if CHECK:
    rel = os.path.join(A_OUT, 'check_X_%d_%d.md' % (A_F0, A_F1)); CK.report(rel, title='Contato — armadura mundo X')
    with open(rel, 'a') as fh: fh.write('\n' + '\n'.join(LOG) + '\n')
    print('\n'.join(LOG))
