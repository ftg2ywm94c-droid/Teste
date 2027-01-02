# Flecha — mundo W3 (beats 3–5, 3,00–25,60 s): o ombro em corte, escala real. A câmera entra pelo canal do ferimento
# (sempre na frente do plano do corte, y < 0: nunca dentro do tecido), mostra o que as lâminas cortaram, a haste como
# rolha com o sangue represado pulsando, e o puxão: as lâminas voltam cortando, os vasos se soltam e o sangue escapa.
#   blender -b -P anim_W3.py -- <saida> <f0> <f1> [passo]   (CHECK / CAMTEST / TT / RES / SPP: ver anim_comum.py)
# Variáveis: MAO=0 desliga a mão do personagem (cache mao_W3.json do W2); por padrão entra se o cache existir.
import bpy, sys, os, math, json
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'anim_comum.py')).read())
bpy.ops.wm.read_factory_settings(use_empty=True)
import ombro as O, flecha_obj as F
sc = bpy.context.scene; sc.render.fps = FPS
T0_W3, T1_W3 = 3.00, 25.60

# ---------------- estado do ferimento no tempo (puxão, vasos se soltando, sangue escapando)
T_PUXA0, T_PUXA1 = 20.25, 23.20
def estado(t):
    pull = 0.030 * E('pico_suave', T_PUXA0, T_PUXA1, t)
    open_ = E('pico_suave', 21.00, 24.00, t)
    sangue = E('pico_suave', 21.60, 25.40, t)
    return round(pull, 4), round(open_, 2), round(sangue, 2)
def pulso(t):           # coração acelerado (~2,1 batidas/s): sístole curta e forte, diástole longa
    ph = (t * 2.1) % 1.0
    return math.exp(-((ph - 0.12) / 0.07) ** 2) + 0.35 * math.exp(-((ph - 0.34) / 0.08) ** 2)

O.luzes_e_fundo()

# ---------------- mão direita do personagem (mesma malha e escala do W2), vinda do cache de poses do segmento B do W2
CACHE_DIR = os.environ.get('CACHE_DIR', '/tmp/claude-0/s/911050853812/scratchpad/fl')
MAO_JS = os.path.join(CACHE_DIR, 'mao_W3.json'); MAO = os.environ.get('MAO', '1') != '0' and os.path.exists(MAO_JS)
ARM = BODY = None
if MAO:
    sys.path.insert(0, '/home/user/Teste/.claude/skills/zack-history-short/scripts'); import doc_pose as D
    J = json.load(open(MAO_JS))
    with bpy.data.libraries.load('/home/user/Teste/assets/personagem-raio-x.blend', link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in ('Raio_rig', 'Raio_body')]
    for o in dst.objects: sc.collection.objects.link(o)
    ARM, BODY = bpy.data.objects['Raio_rig'], bpy.data.objects['Raio_body']
    # só a mão e o antebraço direitos aparecem (o resto do corpo fica fora do mundo do corte)
    gvis = BODY.vertex_groups.new(name='W3vis'); gid = {g.index: g.name for g in BODY.vertex_groups}
    keep = [v.index for v in BODY.data.vertices if any(g.weight > 0.15 and gid[g.group].endswith('.R') and gid[g.group].split('.')[0].rstrip('0123456789-') in ('finger', 'metacarpal', 'wrist', 'lowerarm') for g in v.groups)]
    gvis.add(keep, 1.0, 'REPLACE')
    mk = BODY.modifiers.new('SoMao', 'MASK'); mk.vertex_group = 'W3vis'
    while BODY.modifiers.find('SoMao') > 0: BODY.modifiers.move(BODY.modifiers.find('SoMao'), 0)
    def _mat(L_): return Matrix([list(r_) for r_ in L_])
    POSES = {k: {n: _mat(m) for n, m in J[k].items()} for k in ('GRIP', 'HOVER', 'PRE', 'MID', 'CORPO')}
    HP = [{n: _mat(m) for n, m in q.items()} for q in J['HP']]; GP = [{n: _mat(m) for n, m in q.items()} for q in J['GP']]
    def _trecho(L_, u):
        x = min(max(u, 0.0), 1.0) * (len(L_) - 1); i = min(int(x), len(L_) - 2); return L_[i], L_[i + 1], x - i
    def _fr(o, x, up):
        x = Vector(x).normalized(); z = (Vector(up) - x * Vector(up).dot(x)).normalized(); y = z.cross(x)
        M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = Vector(o); return M
    M_MAP = _fr((0, 0, 0), (1, 0, 0), (0, 0, 1)) @ _fr(J['E'], J['AX'], (0, 0, 1)).inverted()
    ARM_MW0 = M_MAP @ _mat(J['ARM_MW'])
    PB = ARM.pose.bones
    for pb in PB: pb.rotation_mode = 'QUATERNION'
    CAD = [n for n in PB.keys() if n.endswith('.R') and any(n.startswith(b) for b in ('upperarm', 'lowerarm', 'wrist'))]
    DED = [n for n in PB.keys() if n.endswith('.R') and any(n.startswith(b) for b in ('finger', 'metacarpal'))]
    def _bl(a, b, k):
        la, ra, sa = a.decompose(); lb, rb, sb = b.decompose(); return Matrix.LocRotScale(la.lerp(lb, k), ra.slerp(rb, k), sa.lerp(sb, k))
    T_SEG3 = 19.50            # agarra aqui (hesita 19,27–19,50 a ~6 cm, tremendo); antes disso a mão paira perto da haste
    def fase_W3(t):
        G, H, Pp = POSES['GRIP'], POSES['HOVER'], POSES['PRE']
        if t < T_SEG3 - 0.70: return H, H, 0.0, 0.0, 1.0
        if t < T_SEG3 - 0.27: A_, B_, w = _trecho(HP, E('pico_suave', T_SEG3 - 0.70, T_SEG3 - 0.27, t)); return A_, B_, w, w, 0.8
        if t < T_SEG3: return Pp, Pp, 0.0, 0.0, 0.22          # hesita ~0,27 s a ~6 cm, tremor leve (Seção 16)
        M_ = POSES['MID']; u = E('freio', T_SEG3, T_SEG3 + 0.32, t); wd = E('pico_suave', T_SEG3 + 0.18, T_SEG3 + 0.45, t)
        if u < 0.6: A_, B_, w = _trecho(GP, u / 0.6); return A_, B_, w, w, 0.45
        return M_, G, (u - 0.6) / 0.4, wd, 0.45
    def pose_mao(t, pull):
        A_, B_, wb, wd, trem = fase_W3(t)
        for n, m in POSES['CORPO'].items(): PB[n].matrix_basis = m
        for n in CAD: PB[n].matrix_basis = _bl(A_[n], B_[n], wb)
        for n in DED: PB[n].matrix_basis = _bl(A_[n], B_[n], wd)
        ARM.matrix_world = Matrix.Translation((-pull, 0, 0)) @ ARM_MW0
        bpy.context.view_layer.update()
        if t > T_SEG3 + 0.45: trem *= 0.5
        D.rot_world(ARM, PB['wrist.R'], Vector((1, 0, 0)), 0.9 * trem * math.sin(2 * math.pi * 9.0 * t))
        D.rot_world(ARM, PB['wrist.R'], Vector((0, 0, 1)), 0.6 * trem * math.sin(2 * math.pi * 7.3 * t + 1.0))
        bpy.context.view_layer.update()
_EST = [None]; _OBS = [None]; _BASE = set(o.name for o in bpy.data.objects)   # (mão e luzes ficam; o ferimento é refeito quando o estado muda)
def construir(st):
    if _EST[0] == st: return _OBS[0]
    for o in [o for o in bpy.data.objects if o.name not in _BASE]:
        d = o.data; bpy.data.objects.remove(o)
        if d is not None and d.users == 0:
            for coll in (bpy.data.meshes, bpy.data.metaballs):
                if d.name in coll and coll[d.name] == d: coll.remove(d); break
    pull, open_, sangue = st
    obs = O.construir(pull=pull, open_=open_, sangue=sangue)
    meta = next(o for o in obs['sangue'] if o.type == 'META')
    obs['_r0'] = [e.radius for e in meta.data.elements]
    _EST[0] = st; _OBS[0] = obs
    if CAM_OB.name not in bpy.data.objects: pass
    return obs
def aplica_pulso(obs, t, st):
    k = pulso(t) * (1.0 - st[2])             # depois que a rolha sai, o sangue não fica mais represado
    meta = next(o for o in obs['sangue'] if o.type == 'META')
    for e, r0 in zip(meta.data.elements, obs['_r0']): e.radius = r0 * (1.0 + 0.07 * k)
    for o in obs['sangue']:
        if o.name.startswith('SangueRepresado'): o.scale = (1.0, 1.0 + 0.035 * k, 1.0 + 0.035 * k)
    for o in obs['vasos']:
        if '_luz_' in o.name:                  # a luz do vaso incha um pouco a cada batida (pressão atrás da rolha)
            o.scale = (1.0 + 0.05 * k, 1.0, 1.0)

# ---------------- câmera numérica (enquadramento = alvo, direção, altura visível em m, lente)
def quadro(alvo, direcao, altura, lente=50.0):
    d = Vector(direcao).normalized(); dist = altura * lente / 36.0
    return (Vector(alvo) + d * dist, Vector(alvo), float(lente))
TIP0 = O.DEPTH
F0 = quadro((-0.010, 0, 0.000), (-0.60, -0.75, 0.25), 0.16)        # fora: camiseta rasgada e a haste entrando (fusão do W2)
MOVES = [
    Move(2.70, 4.04, 'pico_suave', 'push-in no ombro (sobe)', 'caminho', to=quadro((-0.010, 0, 0.004), (-0.60, -0.75, 0.25), 0.115)),
    Move(2.95, 5.76, 'freio', 'avança pelo canal até o gume', 'pior', to=quadro((TIP0 - 0.017, 0, 0.004), (-0.18, -0.95, 0.22), 0.065)),
    Move(4.60, 6.71, 'pico_suave', 'sobe revelando as lâminas', 'lâminas', to=quadro((TIP0 - 0.017, 0, 0.010), (-0.18, -0.95, 0.22), 0.075)),
    Move(5.50, 8.44, 'pico_suave', 'desliza pela haste até a pele', 'pele', to=quadro((0.003, 0, 0.006), (-0.05, -1.0, 0.12), 0.070)),
    Move(7.30, 9.69, 'pico_suave', 'desce até os vasos', 'vasos', to=quadro((0.040, 0, -0.006), (0.05, -1.0, 0.08), 0.066)),
    Move(8.50, 10.47, 'pico', 'push-in no gume', 'bisturis', to=quadro((0.041, 0, 0.006), (0.05, -1.0, 0.16), 0.042)),
    Move(9.30, 12.05, 'pico_suave', 'pull-out (a haste)', 'haste', to=quadro((0.020, 0, 0.000), (-0.05, -1.0, 0.10), 0.130)),
    Move(10.80, 13.31, 'pico_suave', 'desliza pelo ferimento', 'ferimento', to=quadro((0.032, 0, 0.002), (0.0, -1.0, 0.10), 0.150)),
    Move(12.30, 15.11, 'pico_suave', 'pull-out de revelação (rolha)', 'rolha', to=quadro((0.024, 0, 0.000), (-0.07, -1.0, 0.10), 0.200)),
    Move(13.82, 17.09, 'pico_suave', 'sobe até os vasos cortados', 'cortados', to=quadro((0.026, 0, 0.024), (-0.07, -1.0, 0.10), 0.175)),
    Move(15.90, 18.79, 'pico_suave', 'desliza até a mão na borda', 'sangue', to=quadro((-0.012, 0, 0.006), (-0.10, -1.0, 0.10), 0.175)),
    Move(17.60, 19.88, 'pico_suave', 'sobe até a mão', 'puxar', to=quadro((-0.012, 0, 0.022), (-0.10, -1.0, 0.16), 0.185)),
    Move(18.70, 22.30, 'freio', 'segue a ponta voltando (push-in)', 'cortam', to=quadro((TIP0 - 0.030 - 0.012, 0, 0.000), (0.14, -1.0, -0.18), 0.060)),
    Move(21.00, 23.48, 'pico_suave', 'desliza com o canal alargando', 'outra vez', to=quadro((TIP0 - 0.030 - 0.018, 0, 0.000), (0.10, -1.0, -0.14), 0.070)),
    Move(22.30, 25.10, 'pico', 'pull-out até os vasos abertos', 'junto', to=quadro((0.030, 0, -0.012), (0.05, -1.0, 0.05), 0.110)),
    Move(24.00, 26.00, 'pico_suave', 'deriva (escala)', '(corte)', scale=1.08, lift=0.002),
]
CAM = Rig(*F0, MOVES)
if CAMTEST:
    ok = camtest_md('W3', [('W3 (ombro em corte)', T0_W3, T1_W3, CAM)]); raise SystemExit
cam_d = bpy.data.cameras.new('Cam'); CAM_OB = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(CAM_OB); sc.camera = CAM_OB
cam_d.clip_start = 0.004; cam_d.sensor_fit = 'AUTO'; cam_d.dof.use_dof = True
_BASE.add('Cam')
def pose_cam(t):
    L, T, N = CAM.at(t); CAM_OB.location = L
    CAM_OB.rotation_euler = (T - L).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = N
    cam_d.dof.focus_distance = (T - L).length; cam_d.dof.aperture_fstop = 11 if (T - L).length < 0.12 else 16

render_setup(sc); r = sc.render
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = float(os.environ.get('EXPO', 0.0))
sc.cycles.max_bounces = 8

if CHECK:
    exec(open('/home/user/Teste/tools/check_contact.py').read())
    step = int(os.environ.get('CHECK_STEP', 3)); fs = list(range(A_F0, A_F1, step))
    grupos = {}
    for f in fs:
        st = estado(f / FPS); grupos.setdefault(st, []).append(f)
    linhas = []; ok_all = True; MAO_L = []
    for st, fl in grupos.items():
        obs = construir(st)
        tecido = [obs[n] for n in ('Epiderme', 'Derme', 'Gordura', 'Musculo', 'Osso')]
        parts = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Flecha_')]
        CK = ContactCheck(fps=FPS, tol_mm=0.05, unit_mm=1000)
        for o in parts:
            CK.pair('flecha × tecido', o, tecido, mode='ray'); CK.pair('flecha × vasos', o, obs['vasos'], mode='ray')
        CK.pair('camiseta × haste', obs['camiseta'], [bpy.data.objects['Flecha_haste']], mode='ray')
        CK.camera(CAM_OB, tecido + obs['vasos'] + parts + [obs['camiseta']])
        for f in fl:
            pose_cam(f / FPS); bpy.context.view_layer.update()
            if MAO:
                pose_mao(f / FPS, st[0]); eb = BODY.evaluated_get(bpy.context.evaluated_depsgraph_get()); mb = eb.to_mesh()
                pts = [BODY.matrix_world @ v.co for v in mb.vertices]; eb.to_mesh_clear(); tipx = O.DEPTH - st[0]
                gap = min(math.hypot(p.y, p.z) for p in pts if tipx - 0.74 < p.x < tipx) - F.R_SHAFT
                inv = [p for p in pts if p.x > -0.0042 and -0.002 < p.y < O.YD + 0.002 and abs(p.z) < O.ZH]
                MAO_L.append((f, gap, len(inv)))
            CK.frame(f)
        ok = CK.report(os.path.join(A_OUT, 'check_W3_%04d.md' % fl[0]), 'Contato — W3 estado puxão %.1f mm / vasos %.2f / sangue %.2f (quadros %d–%d)' % (st[0] * 1000, st[1], st[2], fl[0], fl[-1]))
        linhas.append('| %d–%d | %.1f | %.2f | %.2f | %s |' % (fl[0], fl[-1], st[0] * 1000, st[1], st[2], 'PASSOU' if ok else 'FALHOU')); ok_all &= bool(ok)
    if MAO:
        tg = T_SEG3 + 0.45
        okm = all(g > -0.0003 and n == 0 for f, g, n in MAO_L) and all(g <= 0.0030 for f, g, n in MAO_L if f / FPS > tg) and all(g > 0.005 for f, g, n in MAO_L if f / FPS < T_SEG3)
        linhas.append('')
        linhas.append('Mão direita × haste: menor folga %.1f mm; segurando (depois de %.2f s) %s; antes de agarrar %s; mão × pele/camiseta/corte: %d pontos dentro — **%s**' % (
            min(g for f, g, n in MAO_L) * 1000, tg, ('%.1f a %.1f mm' % (min(g for f, g, n in MAO_L if f / FPS > tg) * 1000, max(g for f, g, n in MAO_L if f / FPS > tg) * 1000)) if any(f / FPS > tg for f, g, n in MAO_L) else '—',
            ('folga mínima %.1f mm' % (min(g for f, g, n in MAO_L if f / FPS < T_SEG3) * 1000)) if any(f / FPS < T_SEG3 for f, g, n in MAO_L) else '—', sum(n for f, g, n in MAO_L), 'PASSOU' if okm else 'FALHOU'))
        ok_all &= okm
    open(os.path.join(A_OUT, 'check_W3.md'), 'w').write('# Contato — W3 (a cada %d quadros)\n\n| Quadros | Puxão (mm) | Vasos soltos | Sangue | Resultado |\n|---|---|---|---|---|\n%s\n\n**Resultado: %s**\n' % (step, '\n'.join(linhas), 'PASSOU' if ok_all else 'FALHOU'))
    print('W3 CHECK', 'PASSOU' if ok_all else 'FALHOU'); raise SystemExit

for f in lista_quadros():
    t = f / FPS
    r.filepath = os.path.join(A_OUT, ('tt_%05.2f.png' % t) if TT else ('f_%04d.png' % f))
    if os.path.exists(r.filepath) and not TT: continue
    st = estado(t); obs = construir(st); aplica_pulso(obs, t, st); pose_cam(t); sc.frame_set(f)
    if MAO: pose_mao(t, st[0])
    bpy.ops.render.render(write_still=True); print('OK', f, st, flush=True)
