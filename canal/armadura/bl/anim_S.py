# Armadura — mundo S (beats 3–5, 4,90–17,50 s): corte transversal do peito.
#   beat 3 (4,90–8,90): a lâmina na placa curva escorrega pela tangente, para o lado ("curva" 6,21 s);
#   beat 4 (8,90–12,70): a câmera desce da placa para o acolchoado ("acolchoado" 12,00 s);
#   beat 5 (12,70–16,90): o golpe se repete na seção: a placa afunda ~1,6 mm, o acolchoado comprime e volta ("pancada" 14,35 s).
# Fusões: E1×S 4,90–5,50 · S×E2 16,90–17,50.
#   blender -b -P anim_S.py -- <saida> <quadro_ini> <quadro_fim> [passo]
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'anim_comum.py')).read())
_argv = sys.argv; sys.argv = ['blender', '--', A_OUT, 'climax', str(A_SPP), '0.5']
_src = open(os.path.join(HERE, 'quadros.py')).read()
exec(_src[:_src.index("checar_lamina = True")])
sys.argv = _argv
Z = Vector((0, 0, 1))

# ---------------- geometria fixa do corte
z_cut = pc.z - 0.11
P0, N0 = ponto_couraca(0.03, z_cut)
cy0 = (arm.matrix_world @ P['spine01'].head).y + 0.01
th0 = math.atan2(P0.y - cy0, P0.x - 0.0) % (2 * math.pi)
def dir_lam(N_, ang=12.0):
    """no corte a lâmina fica quase horizontal: inclinada como no golpe ela bateria na fralda logo abaixo e ficaria longe da placa."""
    t_ = Vector((1, 0, 0)); t_ = (t_ - N_ * t_.dot(N_)).normalized()
    d_ = (t_ * math.cos(math.radians(ang)) - Z * math.sin(math.radians(ang))); return (d_ - N_ * d_.dot(N_)).normalized()
materiais_corte(); _mc = materiais_corte
materiais_corte = lambda: None                                   # materiais criados uma vez só (corte() é refeito a cada quadro)
LUZ_OK = [False]
CRIADOS = []
def limpa():
    for o in CRIADOS:
        try: bpy.data.objects.remove(o, do_unlink=True)
        except ReferenceError: pass
    CRIADOS.clear()

# ---------------- tempos do golpe na seção
T_HIT = 14.35
def amassado(t):
    """placa: 0 → 1,6 mm no impacto e fica (aço deforma de leve e não abre)."""
    return 0.0016 * E('freio', T_HIT, T_HIT + 0.12, t) if t > T_HIT else 0.0
def compressao(t):
    """acolchoado: comprime como espuma (6 mm) e devolve com 1–2 quadros de atraso e um quique amortecido."""
    if t <= T_HIT + 0.033: return 0.0
    u = t - (T_HIT + 0.033)
    sobe = E('freio', 0.0, 0.10, u)
    volta = math.exp(-u / 0.22) * (1 + 0.12 * math.sin(u / 0.18 * math.pi))
    return 0.006 * sobe * min(1.0, volta) if u > 0.10 else 0.006 * sobe

# ---------------- lâmina (3D, cortada no plano a cada quadro)
def pose_lamina(t):
    """beat 3: encostada na placa e escorrega pela tangente; depois sai do quadro. beat 5: volta de fora e acerta em 14,35 s."""
    if t < 8.9:
        k = E('pico_suave', 5.0, 8.6, t); x = 0.03 + 0.045 * k
        P_, N_ = ponto_couraca(x, z_cut)
        fo_ = pousa_lamina(P_, N_, dir_lam(N_, 12.0 - 22.0 * k), 0.50 - 0.10 * k, folga=0.0004, alvos=PEC + [GB, body])
        if TT: print('DBG_FOLGA', round(t, 2), 'deslocou_mm', round(((LAM.matrix_world.translation - (P_ + N_ * (0.0004 + larg(0.50 - 0.10 * k) / 2) - dir_lam(N_, 12.0 - 22.0 * k) * (0.50 - 0.10 * k))).length) * 1000, 1))
        if t > 7.9:                                                       # passa da curva: sai pela tangente
            tg = Vector((-N_.y, N_.x, 0)).normalized(); tg = tg if tg.x > 0 else -tg
            LAM.matrix_world = Matrix.Translation((tg * 0.10 + N_ * 0.05) * E('pico_suave', 7.9, 8.9, t)) @ LAM.matrix_world
        return True
    if t < 11.4: return False                                             # fora do quadro enquanto a câmera desce ao acolchoado
    pousa_lamina(P0, N0, dir_lam(N0), 0.50, folga=0.0004, alvos=PEC + [GB, body]); M_C = LAM.matrix_world.copy()
    if t < T_HIT:                                                         # aproximação acelerando até o contato
        u = min(1.0, max(0.0, (t - 11.4) / (T_HIT - 11.4))); w = max(0.0, 1.0 - u ** 2 * (1.6 - 0.6 * u))
        LAM.matrix_world = Matrix.Translation(N0 * 0.16 * w + Z * 0.02 * w) @ M_C
    else:                                                                 # acompanha o amassado e a compressão; depois recua devagar
        rec = E('pico_suave', 15.6, 17.4, t)
        LAM.matrix_world = Matrix.Translation(-N0 * (amassado(t) + compressao(t)) + N0 * 0.05 * rec) @ M_C
    return True

def monta(t):
    limpa(); upd()
    S_ = corte(z_cut, th_dent=th0, dent=amassado(t), comp_mm=compressao(t))
    CRIADOS.extend([S_['corpo'], S_['gamb']] + S_['placas'] + S_['caps'] + S_['ossos'])
    if not LUZ_OK[0]:
        cc_ = S_['c']; luz('FillBaixo', 'AREA', cc_ + Vector((0.0, -0.9, -0.35)), cc_ + Vector((0, 0, -0.10)), 160, (0.92, 0.95, 1.0), 1.6)
        luz('FillLado', 'AREA', cc_ + Vector((-0.9, -0.3, -0.25)), cc_ + Vector((0, 0, -0.10)), 110, (1.0, 0.96, 0.9), 1.4); LUZ_OK[0] = True
    LAM.hide_render = True
    for o in PUNHO: o.hide_render = True
    lc = None
    vis = pose_lamina(t)
    if vis and t >= T_HIT:                                                 # lâmina reta sobre a placa amassada: afasta até não entrar em nenhum ponto
        upd(); bv = mesh_bvh([o for o in S_['placas']] + [S_['gamb']])
        for _ in range(25):
            pior = 1.0
            for v in LAM.data.vertices:
                q = LAM.matrix_world @ v.co; h = bv.find_nearest(q, 0.03)
                if h[0] is None: continue
                sd = (q - h[0]).dot(h[1]) if (q - h[0]).length > 1e-9 else 0.0
                pior = min(pior, sd)
            if pior >= 0.0004 - 1e-5: break
            LAM.matrix_world = Matrix.Translation(N0 * (0.0004 - pior + 0.0002)) @ LAM.matrix_world; upd()
    if vis:
        upd(); lc = congela(LAM, 'lamina_corte'); corta(lc, z_cut)
        bm = bmesh.new(); bm.from_mesh(lc.data); bnd = [e for e in bm.edges if e.is_boundary]
        if bnd: bmesh.ops.holes_fill(bm, edges=bnd, sides=0)
        bm.to_mesh(lc.data); bm.free(); lc.data.materials.clear(); lc.data.materials.append(M_LAM_C); CRIADOS.append(lc)
    upd(); return S_, lc
M_LAM_C = mat_aco_polido('aco_lamina_c', (0.60, 0.62, 0.64), 0.16, 0.28)

# ---------------- câmera numérica (chega no quadro de teste aprovado do clímax em 14,35 s)
ALVO = P0 + Vector((-0.012, 0.040, 0.0))
F_C = (ALVO + Vector((0.03, -0.055, 0.235)), ALVO + Vector((0, -0.01, 0)), 30.0)
def gira(F, ang, s):                                                       # F afastado por s e girado em volta do alvo (eixo vertical)
    L_, T_, N_ = F; v = (L_ - T_) * s; v = Matrix.Rotation(math.radians(ang), 3, 'Z') @ v; return (T_ + v, T_.copy(), N_)
_OFF = Vector((N0.x, N0.y, 0)).normalized() * 0.022 + Vector((0.012, 0, 0))   # centra na placa e na lâmina (não no coração)
F_S3 = (lambda F: (F[0] + _OFF, F[1] + _OFF, F[2]))(gira(F_C, 0, 1.32))
S_MOVES = [
    Move(3.90, 6.21, 'freio', 'pull-out de revelação girando para a seção', 'curva', to=F_S3),
    Move(5.00, 8.90, 'pico_suave', 'deriva descendo', '(lâmina sai)', scale=1.07, lift=-0.006),
    Move(7.70, 12.00, 'pico_suave', 'desce da placa para o acolchoado', 'acolchoado', scale=1.10, truck=+0.006, lift=-0.008),
    Move(11.00, 14.35, 'pico_suave', 'push-in de impacto no golpe', 'pancada', to=F_C),
    Move(13.25, 16.90, 'pico_suave', 'deriva continuando a aproximar, descendo para as costelas', 'costelas', scale=1.06, truck=+0.008, lift=-0.008),
    Move(16.20, 19.38, 'freio', 'sobe saindo do corte (fusão para o mundo E2, que faz o pull-out)', 'mudava', scale=1.03, truck=-0.012, lift=+0.030),
]
CAM_S = Rig(*gira(F_S3, -40, 1 / 1.32), S_MOVES)
def poe_cam(t):
    L_, T_, N_ = CAM_S.at(t); cam.location = L_; cam.rotation_euler = (T_ - L_).to_track_quat('-Z', 'Y').to_euler(); cd.lens = N_
    cd.dof.use_dof = True; cd.dof.focus_distance = (ALVO - L_).length; cd.dof.aperture_fstop = 8.0

if CAMTEST:
    camtest_md('S', [('S (corte do peito)', 4.90, 17.50, CAM_S)]); raise SystemExit

r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = A_SPP; sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y = A_RES; r.resolution_percentage = 100; r.use_persistent_data = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = -0.55
bg.inputs['Strength'].default_value = 0.8
if os.environ.get('THREADS'): r.threads_mode = 'FIXED'; r.threads = int(os.environ['THREADS'])
if CHECK:
    exec(open(os.path.join(ROOT, 'tools', 'check_contact.py')).read()); LOG = []; CKALL = []
for f in lista_quadros():
    t = f / FPS
    if not TT and not CHECK and os.path.exists(os.path.join(A_OUT, 'f_%04d.png' % f)): continue
    S_, lc = monta(t); poe_cam(t); upd()
    if CHECK:
        if f % CHECK_STEP: continue
        CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000)              # objetos refeitos a cada quadro: um checker por quadro
        cou = [o for o in S_['placas'] if o.name.startswith('couraca')]
        if lc:
            CK.pair('lâmina cortada x placa/acolchoado/corpo', lc, S_['placas'] + [S_['gamb'], S_['corpo']], mode='ray')
            for o_ in cou: CK.pair('placa x lâmina', o_, [lc], mode='ray')
        CK.camera(cam, [S_['corpo'], S_['gamb']] + ([lc] if lc else []) + S_['placas'] + S_['caps'] + S_['ossos']); CK.frame(f)
        rel = os.path.join(A_OUT, '_ck_%04d.md' % f); CK.report(rel, title='S %.2f s' % t)
        txt = open(rel).read(); ok = 'PASSOU' in txt
        LOG.append('%.2f s: contato %s' % (t, 'ok' if ok else 'FALHA')); CKALL.append(txt)
        continue
    r.filepath = os.path.join(A_OUT, ('tt_%05.2f.png' % t) if TT else ('f_%04d.png' % f))
    bpy.ops.render.render(write_still=True)
if CHECK:
    rel = os.path.join(A_OUT, 'check_S_%d_%d.md' % (A_F0, A_F1))
    open(rel, 'w').write('# Contato — armadura mundo S\n\n' + '\n'.join(LOG) + '\n\n' + '\n\n'.join(x for x in CKALL if 'PASSOU' not in x) + '\n')
    print('\n'.join(LOG))
