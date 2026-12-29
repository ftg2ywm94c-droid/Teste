# Cachalote — mundo C: estômago em corte (beats 6 e 7; vídeo 25,00–36,30 s; fusão com a garganta em 25,00–25,60).
#   beat 6 (25,2–29,8): a 1ª câmara muscular se contrai em volta do personagem (cede pelo corpo, nunca atravessa); bicos de lula no fundo
#   beat 7 (29,8–36,3): a câmera revela a dobra e a 2ª câmara com o líquido digestivo; os olhos fecham em 33,3–33,8 s; o líquido nunca encosta nele
import bpy, bmesh, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'anim_comum.py')).read())
_my = sys.argv[:]; sys.argv = ['b', '--', A_OUT, 'camara2', str(A_SPP), '0.6667']
_isrc = open(os.path.join(HERE, 'interior.py')).read()
exec(_isrc[:_isrc.index("if SHOT in ('garganta', 'escuro'):")])
_a = _isrc.index("elif SHOT in ('camara1', 'camara2'):"); _b = _isrc.index("elif SHOT == 'lingua':")
_blk = _isrc[_a:_b].split('\n', 1)[1]
exec('\n'.join(l[4:] if l.startswith('    ') else l for l in _blk.split('\n')))
sys.argv = _my
import random

# estado parado (o que a cena-teste aprovada mostra) = câmara contraída; antes disso ela está relaxada (maior) e vai fechando
POSE0 = snapshot_pose(arm); ARM0 = arm.matrix_world.copy()
for b_ in bicos: b_['p0'] = b_.location.copy()
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.name == 'Dentro': L_DENTRO = o
    if o.type == 'LIGHT' and o.name == 'Key': L_KEY = o
    if o.type == 'LIGHT' and o.name == 'Fill': L_FILL = o
E_KEY, E_FILL, E_DENTRO = L_KEY.data.energy, L_FILL.data.energy, L_DENTRO.data.energy
FACE_APERTO = {'browInnerUp': 0.6, 'browDownLeft': 0.4, 'browDownRight': 0.4, 'eyeSquintLeft': 0.6, 'eyeSquintRight': 0.6, 'jawOpen': 0.05,
               'mouthPressLeft': 0.5, 'mouthPressRight': 0.5}
FACE_SUSTO = {'browInnerUp': 1.0, 'browOuterUpLeft': 0.6, 'browOuterUpRight': 0.6, 'eyeWideLeft': 0.7, 'eyeWideRight': 0.7, 'jawOpen': 0.18}
FACE_APAGOU = {'eyeBlinkLeft': 1.0, 'eyeBlinkRight': 1.0, 'jawOpen': 0.08}
MALHAS = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys]

def relax(t):                       # 1,0 = câmara contraída (cena aprovada); 1,20 = relaxada
    return 1.0 + 0.20 * (1 - E('freio', 25.0, 29.04, t)) if t < 29.04 else 1.0 + 0.012 * math.sin((t - 29.04) * 1.9) ** 2   # depois: pulsa de leve
def sobe(t):
    k = relax(t); return (k - 1) * (R1.z + 0.16) + 0.20 * max(0.0, k - 1)
def pose_t(t):
    restore_pose(arm, POSE0)
    dz = 0.07 * (1 - E('freio', 25.0, 27.6, t)) if t < 27.6 else 0.0          # chega de cima e assenta
    arm.matrix_world = Matrix.Translation((0, 0, dz + sobe(t))) @ ARM0; upd()
    vivo = 1 - sstep(33.3, 34.2, t)                                             # depois de apagar, só a respiração some
    D.rot_world(arm, P['neck01'], Vector((1, 0, 0)), (2.5 * math.sin(t * 1.7) * vivo) + 6 * sstep(33.3, 34.4, t))   # a cabeça pende ao apagar
    for s_, sg in (('L', 1), ('R', -1)):
        D.rot_world(arm, P['lowerarm01.' + s_], Vector((1, 0, 0)), 3.0 * math.sin(t * 2.3 + sg) * vivo - 4 * sstep(33.3, 34.6, t))
    upd()
    a = sstep(25.3, 26.4, t) * (1 - sstep(33.0, 33.5, t))
    f = {k: v * (1 - a) * (1 - sstep(33.0, 33.5, t)) for k, v in FACE_SUSTO.items()}
    for k, v in FACE_APERTO.items(): f[k] = max(f.get(k, 0), v * a)
    ap = sstep(33.3, 33.8, t)
    for k, v in FACE_APAGOU.items(): f[k] = f.get(k, 0) * (1 - ap) + v * ap
    set_faces(MALHAS, f)

CAMS = [CAM1]
def poe_camara(t):
    k = relax(t)
    me = CAMS[0].data; bpy.data.objects.remove(CAMS[0]); bpy.data.meshes.remove(me)
    bvh_, V_ = corpo_bvh()
    Ck = C1 + Vector((0, 0, sobe(t)))                                           # o fundo fica no lugar (a dobra não entra na câmara): ela fecha em direção ao chão
    c = camara('camara_1', Ck, Vector((R1.x * k, R1.y * k, R1.z * k)), 0.16, bvh_, pts=V_); CAMS[0] = c
    for b_ in bicos: b_.location = Ck + (Vector(b_['p0']) - C1) * k
    return c, bvh_
def poe_luz(t):
    u = sstep(25.0, 26.6, t)                                                     # sai do escuro da garganta
    L_KEY.data.energy = E_KEY * (0.25 + 0.75 * u); L_FILL.data.energy = E_FILL * (0.35 + 0.65 * u); L_DENTRO.data.energy = E_DENTRO * (0.4 + 0.6 * u)
import random as _r2
_rb = _r2.Random(44)
BOL_A = [(_rb.uniform(-0.8, 0.8), _rb.uniform(0.03, 0.16), _rb.uniform(0.0, 1.0), _rb.uniform(0.018, 0.045), _rb.uniform(0.6, 1.4)) for _ in range(90)]
M_BOLA = mat_gota('bolha_acido', (1.0, 1.0, 1.0), 1.0 / 1.34, 0.0)
def poe_bolhas_acido(t):
    """beat 7: bolhas subindo no líquido da 2ª câmara (só dentro do líquido; longe do personagem, que está na 1ª câmara)."""
    vis = sstep(29.6, 30.4, t); it = []
    if vis > 0:
        for (u, v, ph, rb, sp) in BOL_A[:int(len(BOL_A) * vis)]:
            zz = ((ph + 0.18 * sp * t) % 1.0)                                   # 0 = fundo, 1 = superfície
            x = C2.x + u * R2.x * 0.80; y = C2.y + v * R2.y * 0.85
            zb = C2.z - R2.z * 0.85 + zz * (NIV - 0.008 - rb - (C2.z - R2.z * 0.85))
            p_ = Vector((x, y, zb)); q = Vector(((p_.x - C2.x) / (R2.x - 0.02 - rb), (p_.y - C2.y) / (R2.y - 0.02 - rb), (p_.z - C2.z) / (R2.z - 0.02 - rb)))
            if q.length >= 1.0: continue                                        # fica dentro da câmara (não encosta na parede)
            it.append((p_, rb, None, None))
    o = esferas('bolhas_acido', it, M_BOLA); o.hide_render = not it
def state(t):
    pose_t(t); c, bvh_ = poe_camara(t); poe_luz(t); poe_bolhas_acido(t)
    if NEVOA: poe_nevoa(t)
    return c, bvh_

# ---------------- névoa leve dentro da 1ª câmara + feixe entrando pelo corte (storyboard: luz volumétrica só nos beats 6 e 7)
NEVOA = os.environ.get('NEVOA', '1') == '1'
if NEVOA:
    import bmesh as _bm
    b_ = _bm.new(); _bm.ops.create_uvsphere(b_, u_segments=48, v_segments=32, radius=1.0)
    for v in b_.verts: v.co = Vector((v.co.x * R1.x * 0.97, v.co.y * R1.y * 0.97, v.co.z * R1.z * 0.97))
    g_ = b_.verts[:] + b_.edges[:] + b_.faces[:]; _bm.ops.bisect_plane(b_, geom=g_, plane_co=(0, 0.02, 0), plane_no=(0, -1, 0), clear_outer=True)
    _bm.ops.holes_fill(b_, edges=[e for e in b_.edges if e.is_boundary])
    me_ = bpy.data.meshes.new('nevoa'); b_.to_mesh(me_); b_.free(); NEV = bpy.data.objects.new('nevoa', me_); sc.collection.objects.link(NEV)
    mv = bpy.data.materials.new('nevoa'); nt_ = mv.node_tree; nt_.nodes.remove(nt_.nodes['Principled BSDF'])
    pv = nt_.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value = 0.35; pv.inputs['Anisotropy'].default_value = 0.45
    pv.inputs['Color'].default_value = (1.0, 0.86, 0.80, 1); nt_.links.new(pv.outputs[0], nt_.nodes['Material Output'].inputs['Volume']); NEV.data.materials.append(mv)
    NEV.visible_shadow = False
    L_FEIXE = luz('Feixe', 'SPOT', C1 + Vector((-0.55, -1.6, 0.9)), C1 + Vector((0.1, 0.25, -0.1)), 160, (1.0, 0.93, 0.85))
    L_FEIXE.data.spot_size = math.radians(22); L_FEIXE.data.spot_blend = 0.6
    sc.cycles.volume_bounces = 0; sc.cycles.volume_step_rate = 4.0
    def poe_nevoa(t):
        k = relax(t); NEV.location = Vector((0, 0, sobe(t))); NEV.scale = (k, k, k)
        pv.inputs['Density'].default_value = 0.35 * sstep(25.2, 26.4, t)
# ---------------- câmera numérica
cc = (C1 + C2) / 2
F_C1 = fr(C1 + Vector((0.10, 0.1, 0.02)), Vector((0.02, -1, 0.06)), 2.3, 30)
F_M = fr((C1 * 0.62 + C2 * 0.38) + Vector((0.10, 0.2, 0.0)), Vector((-0.05, -1, 0.02)), 3.4, 30)
F_W = fr(cc + Vector((0.05, 0.2, 0.0)), Vector((0.0, -1, 0.05)), 4.6, 30)
C_MOVES = [
    Move(23.70, 29.04, 'freio', 'M6 pull-out de revelação: a câmara fechando em volta dele', 'engolida', scale=1.20 / 1.45, truck=+0.30, lift=-0.16),
    Move(27.90, 31.74, 'pico_suave', 'M7a desce até a dobra: aparece a câmara seguinte', 'seguinte', to=F_M),
    Move(31.00, 35.33, 'pico_suave', 'M7b abre nas duas câmaras (ácido ao lado, ele parado)', 'digerido', to=F_W),
    Move(34.20, 37.40, 'pico_suave', 'D7 deriva final (segue depois do último quadro)', '(fim)', scale=1.05, truck=-0.10, lift=+0.05),
]
CAM_C = Rig(*_closer(F_C1, 1.45), C_MOVES)
def poe_cam(t):
    L_, T_, N_ = CAM_C.at(t); cam.location = L_; cam.rotation_euler = (T_ - L_).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = N_; cam_d.dof.use_dof = False

if CAMTEST:
    camtest_md('C', [('C (estômago)', 25.00, 36.30, CAM_C)]); raise SystemExit

render_setup(sc); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
sc.cycles.max_bounces = 8; sc.cycles.transmission_bounces = 8
exec(open(os.path.join(ROOT, 'tools', 'check_corpo.py')).read()); exec(open(os.path.join(ROOT, 'tools', 'check_contact.py')).read())
LOG = []
for f in lista_quadros():
    t = f / FPS
    out = os.path.join(A_OUT, 'f_%04d.png' % f)
    if not CHECK and not TT and os.path.exists(out): continue
    if CHECK and (f - A_F0) % CHECK_STEP: continue
    c, bvh_ = state(t); poe_cam(t)
    if CHECK:
        RC = corpo_check(arm, [body, cal], tol_mm=0.3); lc, okc = corpo_relatorio(RC, 'C %.2f s' % t); LOG.append('%.2f s: autocolisão %s' % (t, 'ok' if okc else 'FALHA ' + ' | '.join(lc)))
        CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000); CK.pair('corpo x camara', body, [c], mode='ray'); CK.pair('calcao x camara', cal, [c], mode='ray')
        CK.pair('corpo x bicos/dobra/liquido', body, bicos + [DOB, LIQ], mode='ray'); CK.camera(cam, [body, cal, c, CAM2, DOB, LIQ] + bicos); CK.frame(f)
        LOG.append('%.2f s: contato %s' % (t, 'ok' if not CK.fails else '; '.join('%s %s' % (x[2], x[3]) for x in CK.fails)))
        print(LOG[-2]); print(LOG[-1]); continue
    sc.render.filepath = out if not TT else os.path.join(A_OUT, 'tt_%05.2f.png' % t); bpy.ops.render.render(write_still=True)
if CHECK:
    open(os.path.join(A_OUT, 'check_C_%d_%d.md' % (A_F0, A_F1)), 'w').write('# Checagem — estômago\n\n' + '\n'.join('- ' + x for x in LOG) + '\n')
