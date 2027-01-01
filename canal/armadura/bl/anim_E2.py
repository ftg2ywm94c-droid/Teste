# Armadura — mundo E2 (beats 6–8, 16,90–29,20 s), fora do corpo, em macro:
#   beat 6 (16,90–19,90): a lâmina recua do peitoral e gira ("mudava" 19,38 s);
#   beat 7 (19,90–24,00): a manopla do atacante fecha no meio da lâmina ("lâmina" 21,93 s) e a espada vira lança curta;
#   beat 8 (24,00–28,90): a ponta procura a fresta; o braço do defensor abaixa um pouco (antecipação) e sobe ("levanta" 28,35 s),
#                         abrindo a axila ("axila" 26,96 s).
# Fusões: S×E2 16,90–17,50 · E2×X 28,60–29,20.
#   blender -b -P anim_E2.py -- <saida> <quadro_ini> <quadro_fim> [passo]
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'anim_comum.py')).read())
_argv = sys.argv; sys.argv = ['blender', '--', A_OUT, 'manopla', str(A_SPP), '0.5']
_src = open(os.path.join(HERE, 'quadros.py')).read()
exec(_src[:_src.index("checar_lamina = True")])
SHOT = 'manopla'
Z = Vector((0, 0, 1))

# ---------------- braço direito do defensor: pose baixa (atual) e pose levantada (a do quadro de teste aprovado da axila)
BR = ['upperarm01.R', 'upperarm02.R', 'lowerarm01.R', 'lowerarm02.R']
for n in BR: P[n].rotation_mode = 'QUATERNION'
Q_BAIXO = {n: P[n].rotation_quaternion.copy() for n in BR}
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
D.aim(arm, P['upperarm01.R'], nrm(-0.86, -0.18, 0.48)); D.aim(arm, P['upperarm02.R'], nrm(-0.86, -0.18, 0.48))
D.aim(arm, P['lowerarm01.R'], nrm(-0.45, -0.55, 0.70)); D.aim(arm, P['lowerarm02.R'], nrm(-0.45, -0.55, 0.70))
bpy.ops.object.mode_set(mode='OBJECT'); upd()
for n in BR: P[n].rotation_mode = 'QUATERNION'
Q_CIMA = {n: P[n].rotation_quaternion.copy() for n in BR}
def qpow(q0, q1, k):
    """q0 → q1 com fator k (aceita k < 0 e k > 1: antecipação e overshoot)."""
    d = q0.inverted() @ q1; ax, an = d.to_axis_angle(); return q0 @ Quaternion(ax, an * k)
def braco(k):
    for n in BR: P[n].rotation_quaternion = qpow(Q_BAIXO[n], Q_CIMA[n], k)
braco(0.0); upd()
def k_braco(t):
    """abaixa um pouco (antecipação 26,40–26,85), sobe com freio até 28,35 ('levanta'), passa 2% e assenta em 1,00 (follow-through)."""
    ant = -0.035 * E('pico_suave', 26.40, 26.85, t) * (1 - E('freio', 26.85, 27.50, t))
    sobe = 1.02 * E('freio', 26.85, 28.35, t)
    ass = -0.02 * E('pico_suave', 28.35, 28.95, t)
    return ant + sobe + ass

# ---------------- manopla do atacante (mesmo bloco do quadro de teste aprovado)
_m0 = _src.index("if SHOT == 'manopla':"); _m1 = _src.index("def malha_aneis")
exec('if True:' + _src[_m0 + len("if SHOT == 'manopla':"):_m1])
F_M = (cam.location.copy(), cf + dirD * 0.07, 30.0)                        # enquadramento aprovado da manopla
M_F = LAM.matrix_world.copy(); ARM2_0 = arm2.matrix_world.copy()
DEDOS = [b.name for b in arm2.pose.bones if b.name.startswith('finger') and b.name.endswith('.L')]
FA = {n: arm2.pose.bones[n].rotation_euler.copy() for n in DEDOS}
for o_ in list(bpy.data.objects):
    if o_.name == '_luva_ck': bpy.data.objects.remove(o_, do_unlink=True)
_ref = set(o.get('borda') for o in bpy.data.objects if o.get('borda'))
for o_ in [o for o in bpy.data.objects if '_borda' in o.name and o.name not in _ref and o not in PEC]:
    print('DBG_BORDA_ORFA', o_.name); bpy.data.objects.remove(o_, do_unlink=True)   # sobra da primeira casca do punho (refeita com o sino)
MAO_OBJS = [MAN] + PLACAS_M; MAO_0 = {o.name: o.matrix_world.copy() for o in MAO_OBJS}
def dedos(c):
    for n in DEDOS:
        e_ = FA[n]; arm2.pose.bones[n].rotation_euler = (e_.x * c, e_.y * c, e_.z * c)

# ---------------- caminho da espada
def rigido(M_a, M_b, piv_local, k):
    """interpola duas poses rígidas girando em volta de um ponto da peça (slerp + lerp do pivô)."""
    pa = M_a @ piv_local; pb = M_b @ piv_local
    qa = M_a.to_quaternion(); qb = M_b.to_quaternion(); q = qa.slerp(qb, k)
    pk = pa.lerp(pb, k); R = q.to_matrix().to_4x4()
    return Matrix.Translation(pk) @ R @ Matrix.Translation(-piv_local)
PIV = Vector((S_POS, 0, 0))                                                 # ponto da lâmina onde a mão fecha
# início (16,90): a lâmina acabou de sair do peito, 5 cm à frente da placa (como no fim do corte)
z_e = pc.z - 0.11; P_e, N_e = ponto_couraca(0.03, z_e)
t_ = Vector((1, 0, 0)); t_ = (t_ - N_e * t_.dot(N_e)).normalized(); d_e = (t_ * math.cos(math.radians(12)) - Z * math.sin(math.radians(12))); d_e = (d_e - N_e * d_e.dot(N_e)).normalized()
pousa_lamina(P_e, N_e, d_e, 0.50, folga=0.0004, alvos=PEC + [GB, body])
M_S0 = Matrix.Translation(N_e * 0.05) @ LAM.matrix_world
LAM.matrix_world = M_F; upd()
# alvo da ponta (28,90): 5 cm fora da fresta da axila, com o braço levantado
braco(1.0); upd()
_bvg = mesh_bvh([GB]); _zA = pc.z - 0.07; _c = Vector((0.0, (arm.matrix_world @ P['spine01'].head).y + 0.01, _zA))
_h = _bvg.ray_cast(_c + Vector((-0.40, 0, 0)), Vector((1, 0, 0)), 0.5)
P_AX = _h[0] if _h[0] is not None else _c + Vector((-0.17, 0, 0)); N_AX = Vector((-1, 0, 0))
print('DBG_AX', tuple(round(x,3) for x in P_AX), 'ombro', tuple(round(x,3) for x in arm.matrix_world @ P['upperarm01.R'].head), 'pc', tuple(round(x,3) for x in pc), 'cot', tuple(round(x,3) for x in arm.matrix_world @ P['lowerarm01.R'].head), 'T_F', tuple(round(x,3) for x in (M_F @ Vector((L_LAM,0,0)))))
# malha de anéis na fresta (anéis de verdade, só onde não há placa), perfil medido com o braço levantado
_ma = _src.index("def malha_aneis"); _mb = _src.index("if SHOT == 'axila':")
exec(_src[_ma:_mb].replace("r = raio(th) + saida", "r = RAIO_Z(th, z) + saida"))
_cy = (arm.matrix_world @ P['spine01'].head).y + 0.01; _bvp = mesh_bvh(PEC); _bvgb = mesh_bvh([GB])
_TH = [math.pi + math.radians(a) for a in range(-70, 71, 2)]; _ZS = [P_AX.z - 0.06 + 0.01 * i for i in range(14)]
_PERF = {}
for z_ in _ZS:
    row = []
    for th in _TH:
        d_ = Vector((math.cos(th), math.sin(th), 0)); hh = hits(_bvgb, Vector((0.0, _cy, z_)), d_, 0.35)
        hh = [h for h in hh if h > 0.06]
        row.append(max([h for h in hh if h < hh[0] + 0.03]) if hh else 0.16)
    _PERF[z_] = row
def RAIO_Z(th, z):
    zs = _ZS; i = max(0, min(len(zs) - 2, int((z - zs[0]) / 0.01))); w = max(0.0, min(1.0, (z - zs[i]) / 0.01))
    a = float(np.interp(th % (2 * math.pi), _TH, _PERF[zs[i]])); b = float(np.interp(th % (2 * math.pi), _TH, _PERF[zs[i + 1]])); return a * (1 - w) + b * w
M_MALHA = mat_aco_polido('aco_malha', (0.30, 0.31, 0.33), 0.30, 0.45)
MAL = malha_aneis(Vector((0.0, _cy, 0)), _TH, _PERF[_ZS[0]], _TH[0], _TH[-1], _ZS[0], _ZS[-1], M_MALHA, saida=0.0044, bv_placa=_bvp)
# tira os anéis que encostam no acolchoado/corpo/placas em qualquer pose do braço (bordas da fresta, onde o acolchoado estufa)
_rm = set(); _NR = 84
for _k in (0.0, -0.035, 0.1, 0.2, 0.3, 0.45, 0.6, 0.8, 1.0, 1.02):
    braco(_k); upd(); _bvA = mesh_bvh([GB, body] + PEC)
    for _i, _v in enumerate(MAL.data.vertices):
        if _i // _NR in _rm: continue
        _q = MAL.matrix_world @ _v.co; _hh = _bvA.find_nearest(_q, 0.004)
        if _hh[0] is None: continue
        if (_q - _hh[0]).dot(_hh[1]) < 0.0006: _rm.add(_i // _NR)
_bm = bmesh.new(); _bm.from_mesh(MAL.data); _bm.verts.ensure_lookup_table()
bmesh.ops.delete(_bm, geom=[v for v in _bm.verts if v.index // _NR in _rm], context='VERTS'); _bm.to_mesh(MAL.data); _bm.free()
print('DBG_MALHA', len(MAL.data.vertices) // _NR, 'anéis; tirados', len(_rm))
# anéis soltos (menos de 3 vizinhos) saem: na fresta a malha é contínua
_cent = [sum((MAL.data.vertices[i * _NR + j].co for j in range(_NR)), Vector()) / _NR for i in range(len(MAL.data.vertices) // _NR)]
from mathutils.kdtree import KDTree
_kd = KDTree(len(_cent))
for i, c in enumerate(_cent): _kd.insert(c, i)
_kd.balance(); _comp = [-1] * len(_cent); _nc = 0
for i0 in range(len(_cent)):
    if _comp[i0] >= 0: continue
    _st = [i0]; _comp[i0] = _nc
    while _st:
        j = _st.pop()
        for _, k, _d in _kd.find_range(_cent[j], 0.0085):
            if _comp[k] < 0: _comp[k] = _nc; _st.append(k)
    _nc += 1
_tam = [_comp.count(c) for c in range(_nc)]
_sol = [i for i, c in enumerate(_cent) if len(_kd.find_range(c, 0.0085)) < 4 or _tam[_comp[i]] < 25]   # anéis soltos e ilhas pequenas
_bm = bmesh.new(); _bm.from_mesh(MAL.data); _bm.verts.ensure_lookup_table()
bmesh.ops.delete(_bm, geom=[v for v in _bm.verts if v.index // _NR in set(_sol)], context='VERTS'); _bm.to_mesh(_bm_me := MAL.data); _bm.free()
print('DBG_SOLTOS', len(_sol))
# por baixo do espaldar (onde o acolchoado anda com o braço) a malha é de textura no próprio acolchoado (gusset de malha)
def mat_malha_tex():
    m = bpy.data.materials.new('malha_textura'); nt = m.node_tree; N = nt.nodes; Lk = nt.links.new; b = N['Principled BSDF']
    b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.38
    tc = N.new('ShaderNodeTexCoord'); def_ = []
    def anel(ofs):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 0.0052, 1 / 0.0052, 1 / 0.0052 / 0.62); mp.inputs['Location'].default_value = ofs
        Lk(tc.outputs['Object'], mp.inputs['Vector'])
        fr = N.new('ShaderNodeVectorMath'); fr.operation = 'FRACTION'; Lk(mp.outputs[0], fr.inputs[0])
        sb = N.new('ShaderNodeVectorMath'); sb.operation = 'SUBTRACT'; sb.inputs[1].default_value = (0.5, 0.5, 0.5); Lk(fr.outputs[0], sb.inputs[0])
        ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; Lk(sb.outputs[0], ln.inputs[0])
        d_ = N.new('ShaderNodeMath'); d_.operation = 'SUBTRACT'; d_.inputs[1].default_value = 0.36; Lk(ln.outputs['Value'], d_.inputs[0])
        a_ = N.new('ShaderNodeMath'); a_.operation = 'ABSOLUTE'; Lk(d_.outputs[0], a_.inputs[0])
        mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.11; mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
        Lk(a_.outputs[0], mr.inputs['Value']); return mr.outputs[0]
    a1 = anel((0, 0, 0)); a2 = anel((0.5, 0.5, 0.5))
    mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; Lk(a1, mx.inputs[0]); Lk(a2, mx.inputs[1])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.05, 0.045, 0.04, 1); cr.color_ramp.elements[1].color = (0.30, 0.31, 0.33, 1)
    Lk(mx.outputs[0], cr.inputs['Fac']); Lk(cr.outputs[0], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.9; bp.inputs['Distance'].default_value = 0.0012; Lk(mx.outputs[0], bp.inputs['Height']); Lk(bp.outputs[0], b.inputs['Normal'])
    return m
braco(1.0); upd(); _e = GB.evaluated_get(dg()); _m = _e.to_mesh(); _np = len(GB.data.polygons); _sel = []
_zsh = (arm.matrix_world @ P['upperarm01.R'].head).z
for _f in _m.polygons[:_np]:
    _c = GB.matrix_world @ _f.center
    if _c.x < -0.10 and P_AX.z - 0.02 < _c.z < _zsh + 0.02 and abs(_c.y - _cy) < 0.10: _sel.append(_f.index)
_e.to_mesh_clear()
GB.data.materials.append(mat_malha_tex()); _mi = len(GB.data.materials) - 1
for i in _sel: GB.data.polygons[i].material_index = _mi
print('DBG_GUSSET', len(_sel))
_esp = bpy.data.objects['espaldar.R']; _vge = GB.vertex_groups['sob_espaldar.R']; _ngb = len(GB.data.vertices); _sw = GB.modifiers['dentro_esp.R']
_sw.show_viewport = False; _add = set()
for _k in (0.2, 0.4, 0.6, 0.8, 0.9, 1.0, 1.02):
    braco(_k); upd(); _bve = mesh_bvh([_esp]); _e = GB.evaluated_get(dg()); _m = _e.to_mesh()
    for _i in range(min(_ngb, len(_m.vertices))):
        _q = GB.matrix_world @ _m.vertices[_i].co; _hh = _bve.find_nearest(_q, 0.015)
        if _hh[0] is not None: _add.add(_i)
    _e.to_mesh_clear()
_vge.add(sorted(_add), 1.0, 'REPLACE'); _sw.show_viewport = True; print('DBG_SOB_ESP', len(_add))
braco(0.0); upd()
TIP_L = Vector((L_LAM, 0, 0))
T_F = M_F @ TIP_L; D_F = (M_F.to_3x3() @ Vector((1, 0, 0))).normalized()
D_A = (-N_AX * 0.92 + Z * 0.20 + Vector((0, 1, 0)) * 0.30).normalized()       # entra na fresta de baixo para cima, vinda da frente
T_A = P_AX + N_AX * 0.05 - D_A * 0.0
Q_AIM = D_F.rotation_difference(D_A)
def G_lanca(t):
    """depois de agarrar: empurra 4 cm como lança (22,0–24,0) e leva a ponta até a fresta (24,0–28,9) por fora do braço."""
    k1 = E('pico_suave', 22.10, 23.90, t); k2 = E('pico_suave', 23.60, 28.80, t)
    T0 = T_F + D_F * 0.04 * k1
    W_ = T_A + Vector((0, -0.22, 0)) + N_AX * 0.06                     # espera na frente da fresta enquanto o braço sobe
    kA = E('pico_suave', 23.60, 27.60, t); kB = E('pico_suave', 27.00, 28.80, t)
    Tk = T0 + (W_ - T0) * kA + (T_A - W_) * kB
    R = Quaternion().slerp(Q_AIM, k2).to_matrix().to_4x4()
    return Matrix.Translation(Tk) @ R @ Matrix.Translation(-T_F)
def poe_cena(t):
    braco(k_braco(t))
    if t < 21.0:                                                            # a espada vem do peito até a posição da pegada
        k = E('freio', 16.90, 20.90, t); LAM.matrix_world = rigido(M_S0, M_F, PIV, k)
    else:
        LAM.matrix_world = G_lanca(t) @ M_F
    off = (fa * 0.24 - npalm * 0.03) * (1 - E('freio', 19.20, 21.15, t))   # a mão entra pelo eixo do antebraço (de onde vem o braço do atacante)   # a mão chega aberta
    G = G_lanca(t) if t >= 21.0 else Matrix()
    GT = G @ Matrix.Translation(off); arm2.matrix_world = GT @ ARM2_0
    for o in MAO_OBJS: o.matrix_world = GT @ MAO_0[o.name]
    dedos(E('pico_suave', 21.05, 21.93, t))
    upd()

# ---------------- câmera numérica
def quadro(alvo, de, dist, lens):
    return (alvo + de.normalized() * dist, alvo.copy(), lens)
F6 = (F_M[0] + Z * 0.03 - (F_M[1] - F_M[0]).normalized() * 0.05, P_e + Z * 0.04, 45.0)   # do lugar do atacante, olhando o peito: só gira e abre para a mão
_TM = T_A + D_A * 0.0
F8 = quadro(P_AX + Z * 0.05 + N_AX * 0.05 + Vector((0, -0.03, 0)), N_AX * 0.55 + Vector((0, -0.83, 0)) + Z * 0.06, 0.64, 30.0)
E2_MOVES = [
    Move(16.20, 19.38, 'freio', 'pull-out subindo, a lâmina recua do peito', 'mudava', to=F6),
    Move(18.60, 21.93, 'pico_suave', 'push-in deslizando para a manopla', 'lâmina', to=F_M),
    Move(21.40, 24.00, 'pico_suave', 'deriva descendo', '(lança)', scale=1.07, lift=-0.015),
    Move(23.40, 26.96, 'pico_suave', 'desliza para a axila e sobe', 'axila', to=F8),
    Move(25.90, 30.00, 'pico_suave', 'deriva aproximando (entra na fusão do corte)', '(fusão)', scale=1.10, truck=+0.02, lift=+0.01),
]
_S0 = quadro(P_e + Z * 0.02, N_e + Z * 0.20, 0.42, 32.0)
CAM_E2 = Rig(*_S0, E2_MOVES)
FOCO = [P_e]
def poe_cam(t):
    L_, T_, N_ = CAM_E2.at(t); cam.location = L_; cam.rotation_euler = (T_ - L_).to_track_quat('-Z', 'Y').to_euler(); cd.lens = N_
    cd.dof.use_dof = True; cd.dof.focus_distance = (T_ - L_).length; cd.dof.aperture_fstop = 5.6

if os.environ.get('DBGOBJ'): exec(open(os.environ['DBGOBJ']).read())
if CAMTEST:
    camtest_md('E2', [('E2 (manopla e axila)', 16.90, 29.20, CAM_E2)]); raise SystemExit

# ---------------- render e conferências
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = A_SPP; sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y = A_RES; r.resolution_percentage = 100; r.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
if os.environ.get('THREADS'): r.threads_mode = 'FIXED'; r.threads = int(os.environ['THREADS'])
if CHECK:
    exec(open(os.path.join(ROOT, 'tools', 'check_corpo.py')).read()); exec(open(os.path.join(ROOT, 'tools', 'check_contact.py')).read())
    CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000)
    CK.pair('lâmina x armadura/corpo', LAM, PEC + [GB, body], mode='ray'); CK.pair('armadura x lâmina', COU, [LAM], mode='ray')
    for o_ in PUNHO: CK.pair('%s x armadura/corpo' % o_.name, o_, PEC + [GB, body], mode='ray')
    CK.pair('luva x lâmina', MAN, [LAM], mode='ray'); CK.pair('lâmina x luva/placas da manopla', LAM, [MAN] + PLACAS_M, mode='ray')
    for o_ in PLACAS_M:
        if '_borda' in o_.name: continue
        CK.pair('%s x lâmina' % o_.name, o_, [LAM], mode='ray')
    CK.pair('manopla x defensor', MAN, PEC + [GB, body], mode='ray'); CK.pair('malha x acolchoado/corpo/placas', MAL, [GB, body] + PEC, mode='ray'); CK.pair('lâmina x malha', LAM, [MAL], mode='ray')
    CK.pair('corpo x placas', body, PEC, mode='ray'); CK.pair('gambeson x placas', GB, PEC, mode='ray'); CK.pair('corpo x gambeson', body, [GB], mode='ray')
    _braco = [o for o in PEC if o.name.split('_borda')[0].endswith('.R') and not o.name.startswith('_')]
    for o_ in _braco: CK.pair('%s x outras placas' % o_.name, o_, [x for x in PEC if x.name.split('_borda')[0] != o_.name.split('_borda')[0]], mode='ray')
    LOG = []
for f in lista_quadros():
    t = f / FPS
    poe_cena(t); poe_cam(t); upd()
    if os.environ.get('DBGREL'):
        _rl = arm2.matrix_world.inverted() @ LAM.matrix_world; print('DBGREL', round(t,2), [round(x,5) for x in _rl.translation], [round(x,4) for x in _rl.to_euler()])
    if CHECK:
        if f % CHECK_STEP: continue
        RC = corpo_check(arm, [body, GB], tol_mm=0.3); LC, OKC = corpo_relatorio(RC, 'armadura E2 %.2f s' % t)
        LOG.append('%.2f s: autocolisão %s' % (t, 'ok' if OKC else 'FALHA'))
        CK.camera(cam, [body, GB, LAM, MAN, MAL] + PUNHO + PEC + PLACAS_M); CK.frame(f)
        continue
    r.filepath = os.path.join(A_OUT, ('tt_%05.2f.png' % t) if TT else ('f_%04d.png' % f))
    if os.path.exists(r.filepath) and not TT: continue
    bpy.ops.render.render(write_still=True)
if CHECK:
    rel = os.path.join(A_OUT, 'check_E2_%d_%d.md' % (A_F0, A_F1)); CK.report(rel, title='Contato — armadura mundo E2')
    with open(rel, 'a') as fh: fh.write('\n' + '\n'.join(LOG) + '\n')
    print('\n'.join(LOG))
