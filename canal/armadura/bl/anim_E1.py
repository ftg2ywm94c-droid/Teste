# Armadura — mundo E1 (beats 1–2, 0,00–5,60 s): macro do peitoral, a lâmina desce, acerta em 2,39 s ("acerta"),
# escorrega pela curva da placa e sai ("Mas ela não corta", 4,40 s). Fusão para o corte (mundo S) em 4,90–5,50 s.
#   blender -b -P anim_E1.py -- <saida> <quadro_ini> <quadro_fim> [passo]      (CHECK / CAMTEST / TT / RES / SPP: ver anim_comum.py)
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'anim_comum.py')).read())
_argv = sys.argv; sys.argv = ['blender', '--', A_OUT, 'gancho', str(A_SPP), '0.5']
_src = open(os.path.join(HERE, 'quadros.py')).read()
exec(_src[:_src.index("checar_lamina = True")])
sys.argv = _argv

# ---------------- contato e caminho da lâmina
Z = Vector((0, 0, 1))
X0, Z0 = 0.0, pc.z - 0.14                                    # ponto do golpe (o mesmo do quadro de teste aprovado)
P0, N0 = ponto_couraca(X0, Z0)
def dir_lamina(N_, inc=30.0):
    t_ = Vector((1, 0, 0)); t_ = (t_ - N_ * t_.dot(N_)).normalized()
    d_ = (t_ * math.cos(math.radians(38)) - Z * math.sin(math.radians(38))); d_ = (d_ - N_ * d_.dot(N_)).normalized()
    return (d_ - N_ * math.tan(math.radians(inc))).normalized()
ALVOS = PEC + [GB, body]
FOLGA_C = 0.0004                                               # encostada (0,4 mm: o checker usa 0,3 mm)
_BV_BORDAS = [None]
def _dentro(bv, q, d=Vector((0.31, -0.42, 0.85)).normalized()):
    n = 0; p = q.copy()
    for _ in range(16):
        h = bv.ray_cast(p, d, 1.0)
        if h[0] is None: break
        n += 1; p = h[0] + d * 1e-6
    return n % 2 == 1
def afasta_de_tubos(N_):
    """bordas das placas são tubos finos: confere por paridade de raio se algum vértice da lâmina ficou dentro e afasta pela normal."""
    if _BV_BORDAS[0] is None: _BV_BORDAS[0] = mesh_bvh([o for o in PEC if not o.name.startswith('couraca')])   # espaldares, braçais e bordas (a couraça já é tratada por pousa_lamina)
    bv = _BV_BORDAS[0]
    for _ in range(20):
        pior = 0.0
        for v in LAM.data.vertices:
            q = LAM.matrix_world @ v.co; h = bv.find_nearest(q, 0.02)
            if h[0] is None: continue
            if _dentro(bv, q): pior = max(pior, (q - h[0]).length)
        if pior <= 0.0: return
        LAM.matrix_world = Matrix.Translation(N_ * (pior + 0.0006)) @ LAM.matrix_world; upd()
def pose_contato(x, z, s_, inc=30.0):
    P_, N_ = ponto_couraca(x, z); pousa_lamina(P_, N_, dir_lamina(N_, inc), s_, folga=FOLGA_C, alvos=ALVOS); afasta_de_tubos(N_); return LAM.matrix_world.copy(), P_, N_
M_C, _, _ = pose_contato(X0, Z0, 0.66)
EIXO = (N0.cross(dir_lamina(N0))).normalized()               # eixo do arco do golpe
GRIP = M_C @ Vector((-0.10, 0, 0))                              # o golpe gira em volta do punho
T_HIT = 2.39
def golpe(t):
    """aproximação: acelera até o contato (gravidade + braço), nunca linear; gira num arco em volta do punho."""
    u = min(1.0, max(0.0, (t - 0.05) / (T_HIT - 0.05))); w = 1.0 - u * u * (3 - 2 * u) * 0.0 - u * u   # 1 → 0, velocidade cresce até o contato
    w = max(0.0, 1.0 - (u ** 2) * (1.6 - 0.6 * u))
    ang = math.radians(-12) * w; off = (N0 * 0.12 + Z * 0.12 - dir_lamina(N0) * 0.10) * w
    R = Matrix.Translation(GRIP + off) @ Matrix.Rotation(-ang, 4, EIXO) @ Matrix.Translation(-GRIP)
    return R @ M_C
# escorregar: o ponto de contato desce e vai para fora pela curva da placa; a lâmina corre também ao longo do próprio eixo
def caminho(t):
    k = E('freio', 2.55, 4.55, t)
    return X0 + 0.11 * k, Z0 - 0.10 * k, 0.66 - 0.14 * k, 30.0 + 10.0 * sstep(2.39, 2.75, t)   # o cabo se afasta do peito (não raspa no espaldar)
RISCO = []                                                     # pontos do risco fino de brilho deixado no aço
def risco_mesh(pts):
    o = bpy.data.objects.get('risco')
    if o: bpy.data.objects.remove(o, do_unlink=True)
    if len(pts) < 2: return None
    bm = bmesh.new(); L_, R_ = [], []
    for i, (p_, n_) in enumerate(pts):
        tg = (pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]).normalized(); sd = tg.cross(n_).normalized()
        w = 0.0005 * (0.4 + 0.6 * math.sin(math.pi * i / (len(pts) - 1)))
        q = p_ + n_ * 0.00012; L_.append(bm.verts.new(q - sd * w)); R_.append(bm.verts.new(q + sd * w))
    for i in range(len(pts) - 1): bm.faces.new((L_[i], R_[i], R_[i + 1], L_[i + 1]))
    me = bpy.data.meshes.new('risco'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('risco', me); sc.collection.objects.link(o)
    me.materials.append(M_RISCO); o.visible_shadow = False; return o
M_RISCO = mat_aco_polido('aco_risco', (0.90, 0.91, 0.93), 0.03, 0.07)
_cache = {}
def poe_lamina(t):
    if t <= T_HIT:
        LAM.matrix_world = golpe(t)
    elif t <= 2.55:                                            # quique curto no impacto (a placa não abre)
        b = math.sin((t - T_HIT) / 0.16 * math.pi) * math.exp(-(t - T_HIT) / 0.08)
        LAM.matrix_world = Matrix.Translation(N0 * 0.0025 * max(0.0, b)) @ M_C
    elif t <= 4.55:
        x, z, s_, inc = caminho(t)
        M_, P_, N_ = pose_contato(x, z, s_, inc)
        if t >= 2.60: RISCO.append((P_.copy(), N_.copy()))
    else:                                                      # sai da placa para baixo e para fora, desacelerando
        x, z, s_, inc = caminho(4.55); M_, P_, N_ = pose_contato(x, z, s_, inc)
        k = E('freio', 4.55, 5.60, t); LAM.matrix_world = Matrix.Translation(N_ * 0.13 * k - Z * 0.015 * k + Vector((1, 0, 0)) * 0.05 * k) @ M_
    upd()
def risco_ate(t):
    """reconstrói o risco do começo do escorregão até t (determinístico, para render em qualquer ordem)."""
    pts = []; tt = 2.60
    while tt <= min(t, 4.55) + 1e-6:
        x, z, s_, inc = caminho(tt); P_, N_ = ponto_couraca(x, z); pts.append((P_, N_)); tt += 1 / 60
    return risco_mesh(pts)

# ---------------- câmera numérica (o quadro-herói do gancho é a chegada de M1 em 2,39 s)
zl = (M_C.to_3x3() @ Vector((0, 0, 1))); zl = zl if zl.y < 0 else -zl
vd = (zl * 0.55 + N0 * 0.85 + Vector((0, 0, 0.25))).normalized()
ALVO = P0 + Vector((-0.06, 0, 0.09))
F_G = (ALVO + vd * 0.95, ALVO.copy(), 32.0)
E1_MOVES = [
    Move(-0.60, 2.39, 'pico_suave', 'push-in com deslize até o contato', 'acerta', to=F_G),
    Move(1.25, 4.40, 'pico_suave', 'push-in de impacto, sobe e vai para a direita', 'corta', scale=1.036, truck=+0.030, lift=+0.025),
    Move(3.20, 6.20, 'pico_suave', 'deriva descendo para a esquerda (entra na fusão)', '(fusão)', scale=1.08, truck=-0.035, lift=-0.020),
]
_L0, _T0, _N0 = F_G; _R = (_L0 - _T0).normalized().cross(Z).normalized()
START = (_T0 + (_L0 - _T0) * 1.40 - _R * 0.09 - Z * 0.035, _T0 - _R * 0.09 - Z * 0.035, 32.0)
CAM_E1 = Rig(*START, E1_MOVES)
def poe_cam(t):
    L_, T_, N_ = CAM_E1.at(t); cam.location = L_; cam.rotation_euler = (T_ - L_).to_track_quat('-Z', 'Y').to_euler(); cd.lens = N_
    cd.dof.use_dof = True; cd.dof.focus_distance = (P0 - L_).length; cd.dof.aperture_fstop = 4.5

if CAMTEST:
    camtest_md('E1', [('E1 (peitoral, golpe)', 0.0, 5.60, CAM_E1)]); raise SystemExit

# ---------------- render e conferências
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = A_SPP; sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y = A_RES; r.resolution_percentage = 100; r.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
bg.inputs['Strength'].default_value = 0.55
if os.environ.get('THREADS'): r.threads_mode = 'FIXED'; r.threads = int(os.environ['THREADS'])
if CHECK:
    exec(open(os.path.join(ROOT, 'tools', 'check_corpo.py')).read()); exec(open(os.path.join(ROOT, 'tools', 'check_contact.py')).read())
    CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000)
    CK.pair('lâmina x armadura/corpo', LAM, PEC + [GB, body], mode='ray'); CK.pair('armadura x lâmina', COU, [LAM], mode='ray')
    for o_ in PUNHO: CK.pair('%s x armadura' % o_.name, o_, PEC + [GB, body], mode='ray')
    LOG = []
for f in lista_quadros():
    t = f / FPS
    poe_lamina(t); risco_ate(t); poe_cam(t); upd()
    if CHECK:
        if f % CHECK_STEP: continue
        RC = corpo_check(arm, [body, GB], tol_mm=0.3); LC, OKC = corpo_relatorio(RC, 'armadura E1 %.2f s' % t)
        LOG.append('%.2f s: autocolisão %s' % (t, 'ok' if OKC else 'FALHA'))
        CK.camera(cam, [body, GB, LAM] + PUNHO + PEC); CK.frame(f)
        continue
    sc.frame_set(f); r.filepath = os.path.join(A_OUT, ('tt_%05.2f.png' % t) if TT else ('f_%04d.png' % f))
    if os.path.exists(r.filepath) and not TT: continue
    bpy.ops.render.render(write_still=True)
if CHECK:
    rel = os.path.join(A_OUT, 'check_E1_%d_%d.md' % (A_F0, A_F1)); CK.report(rel, title='Contato — armadura mundo E1')
    with open(rel, 'a') as fh: fh.write('\n' + '\n'.join(LOG) + '\n')
    print('\n'.join(LOG))
