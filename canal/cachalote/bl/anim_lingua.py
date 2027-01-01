# Cachalote — mundo L: a mão na língua (beat 2; vídeo 2,15–4,90 s; fusões com o mar em 2,15–2,75 e com a garganta em 4,30–4,90).
# Mesmo personagem, mesmo lugar e mesma pose do mar (a câmera é a mesma: cam_AL.py) — o mar se dissolve na língua em volta da mão.
# A palma afunda 2,2 cm na língua (Freio longo, 2,30→3,40 "língua") e a mão escorrega 1 cm (3,40→4,19 "Mas").
# A língua é refeita a cada quadro e cede pela mão (nada atravessa); a unha nunca fura.
import bpy, bmesh, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'anim_comum.py')).read())
_my = sys.argv[:]; sys.argv = ['b', '--', A_OUT, 'lingua', str(A_SPP), '0.6667']
_isrc = open(os.path.join(HERE, 'interior.py')).read()
exec(_isrc[:_isrc.index("if SHOT in ('garganta', 'escuro'):")])
sys.argv = _my
exec(_src[_src.index('# ---------------- pose:'):_src.index('# ---------------- mar:')])          # mesma pose do mar
exec(_src[_src.index("NIVEL = (W('upperarm01.L')"):_src.index("palm_z = ")])                   # mesmo ajuste do antebraço do mar (palma 2 cm abaixo da linha d'água)
upd()
POSE0 = snapshot_pose(arm)
H = W('head'); CH = W('spine04') if 'spine04' in P else W('spine03')
def pose_t(t):
    restore_pose(arm, POSE0); upd()
    D.rot_world(arm, P['head'], Vector((0, 0, 1)), 4.0)                         # igual ao fim do mar
    slip = 0.010 * E('freio', 3.40, 4.19, t) if t > 3.40 else 0.0               # a mão escorrega 1 cm para longe do tronco
    return slip
upd()
wr = arm.matrix_world @ P['wrist.R'].head; f3 = arm.matrix_world @ P['finger3-3.R'].tail; HP0 = (wr + f3) / 2
CHB = arm.matrix_world @ P['spine03'].head
DIRB = Vector((HP0.x - CHB.x, HP0.y - CHB.y, 0)).normalized()
M_LING = mat_lingua(); M_GOTA = mat_gota('saliva', (0.97, 0.96, 0.95), 1.34, 0.01)
import random as _r; _rg = _r.Random(21)
GOTAS_L = []
while len(GOTAS_L) < 170:
    gx, gy = _rg.uniform(-0.30, 0.30), _rg.uniform(-0.30, 0.30)
    if math.hypot(gx, gy) < 0.32: GOTAS_L.append((gx, gy, _rg.uniform(0.0012, 0.0042) * (1.6 if _rg.random() < 0.12 else 1.0)))

LG_ = [None]
def lingua(t):
    """língua larga e úmida sob a mão; a cova acompanha a mão; press = quanto a palma afunda; slip = deslocamento da superfície (a mão escorrega)."""
    if LG_[0] is not None:
        me = LG_[0].data; bpy.data.objects.remove(LG_[0]); bpy.data.meshes.remove(me)
    press = 0.022 * E('freio', 2.30, 3.40, t) if t > 2.30 else 0.0
    slip = 0.010 * E('freio', 3.40, 4.19, t) if t > 3.40 else 0.0
    upd(); bvh, V = corpo_bvh()
    wr = arm.matrix_world @ P['wrist.R'].head; f3 = arm.matrix_world @ P['finger3-3.R'].tail; hp = (wr + f3) / 2
    hz = bvh.ray_cast(hp + Vector((0, 0, -0.005)), Vector((0, 0, -1)), 0.3); hz = hz[0].z if hz[0] is not None else hp.z - 0.02
    z0 = hz + press
    bm = bmesh.new(); n = 200; S_ = 1.3
    cx_, cy_ = HP0.x + DIRB.x * 0.18 - DIRB.x * slip, HP0.y + DIRB.y * 0.18 - DIRB.y * slip           # a superfície anda para trás = a mão escorrega para a frente
    ox, oy = -DIRB.x * slip, -DIRB.y * slip                                                        # o relevo anda junto com a superfície
    vs = [[bm.verts.new((cx_ + (i / n - 0.5) * S_, cy_ + (j / n - 0.5) * S_, 0)) for j in range(n + 1)] for i in range(n + 1)]
    for row in vs:
        for v in row:
            dx_, dy_ = v.co.x - HP0.x - ox, v.co.y - HP0.y - oy
            ex, ey = abs(v.co.x - cx_) / (S_ / 2), abs(v.co.y - cy_) / (S_ / 2); bord = max(0.0, max(ex, ey) - 0.72) / 0.28
            z = z0 - 0.04 * (dy_ / 0.6) ** 2 + 0.012 * math.sin(dx_ * 9.1) * math.cos(dy_ * 7.3) - 0.22 * bord ** 2
            top = bvh.ray_cast(Vector((v.co.x, v.co.y, z + 2.0)), Vector((0, 0, -1)), 2.5)
            if top[0] is not None:
                p = top[0]; low = p.z
                for _ in range(30):
                    h2 = bvh.ray_cast(p + Vector((0, 0, -0.0015)), Vector((0, 0, -1)), 2.5)
                    if h2[0] is None: break
                    low = h2[0].z; p = h2[0]
                fundo = low < z0 - 0.08
                if low < z + 0.016 and not fundo: z = min(z, low - 0.020)
            else: fundo = False
            v.co.z = z
            hb = bvh.ray_cast(Vector((v.co.x, v.co.y, z + 0.004)), Vector((0, 0, -1)), 0.26)
            v.tag = hb[0] is not None or fundo
    Z0 = [[vs[i][j].co.z for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n + 1):
        for j in range(n + 1):
            vs[i][j].co.z = min(Z0[ii][jj] for ii in range(max(0, i - 3), min(n + 1, i + 4)) for jj in range(max(0, j - 3), min(n + 1, j + 4)))
    for _ in range(2):
        Z1 = [[vs[i][j].co.z for j in range(n + 1)] for i in range(n + 1)]
        for i in range(1, n):
            for j in range(1, n):
                vs[i][j].co.z = min(Z1[i][j], (Z1[i-1][j] + Z1[i+1][j] + Z1[i][j-1] + Z1[i][j+1]) / 4)
    ruim = set()
    for i in range(n + 1):
        for j in range(n + 1):
            if vs[i][j].tag:
                for di in range(-3, 4):
                    for dj in range(-3, 4): ruim.add((i + di, j + dj))
    for i in range(n):
        for j in range(n):
            if any(q in ruim for q in ((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1))): continue
            f = bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1])); f.smooth = True
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    me = bpy.data.meshes.new('lingua'); bm.to_mesh(me); bm.free(); LG = bpy.data.objects.new('lingua', me); sc.collection.objects.link(LG)
    sm = LG.modifiers.new('esp', 'SOLIDIFY'); sm.thickness = 0.18; sm.offset = -1
    mp = LG.modifiers.new('relevo', 'NODES') if False else None
    LG.data.materials.append(M_LING)
    # gotas de saliva: presas na superfície (acompanham o escorregão), nunca encostando na mão
    from mathutils.bvhtree import BVHTree
    bvl = BVHTree.FromPolygons([v.co for v in me.vertices], [p_.vertices[:] for p_ in me.polygons])
    it = []
    for (gx, gy, gr) in GOTAS_L:
        q = Vector((HP0.x + gx + ox, HP0.y + gy + oy, z0 + 0.5)); h = bvl.ray_cast(q, Vector((0, 0, -1)), 1.0)
        if h[0] is None: continue
        c = h[0] + h[1] * gr * 0.30
        nb = bvh.find_nearest(c, 0.05)
        if nb[0] is not None and nb[3] < gr + 0.003: continue
        it.append((c, gr, Vector((1, 1, 0.55)), h[1]))
    esferas('saliva', it, M_GOTA)
    # a textura da mucosa anda com a superfície (escorregão visível)
    LG.location = (0, 0, 0); LG['slip'] = slip
    LG_[0] = LG; return LG
# a textura da língua usa coordenadas de objeto: desloca o mapeamento junto com o escorregão
_tc = [n for n in M_LING.node_tree.nodes if n.type == 'TEX_COORD']
_map = None
if _tc:
    _map = M_LING.node_tree.nodes.new('ShaderNodeMapping'); _tcn = _tc[0]
    for l in list(M_LING.node_tree.links):
        if l.from_node == _tcn and l.from_socket.name in ('Object', 'Generated'):
            M_LING.node_tree.links.new(_tcn.outputs[l.from_socket.name], _map.inputs['Vector']); M_LING.node_tree.links.new(_map.outputs['Vector'], l.to_socket)

def state(t):
    pose_t(t); LG = lingua(t)
    if _map: s = LG['slip']; _map.inputs['Location'].default_value = (DIRB.x * s, DIRB.y * s, 0)
    return LG

L_KEY = luz('Key', 'AREA', HP0 + Vector((-0.6, -1.2, 1.4)), HP0, 160, (1.0, 0.94, 0.88), 1.2)
L_FILL = luz('Fill', 'AREA', HP0 + Vector((0.9, -0.6, 0.5)), HP0, 50, (0.9, 0.85, 1.0), 1.0)
L_RIM = luz('Rim', 'AREA', HP0 + Vector((0.3, 1.2, 0.6)), HP0, 90, (1.0, 0.85, 0.8), 1.0)

tg = CH.lerp(H, 0.5); tg.z = NIVEL; hp = (W('wrist.R') + W('finger3-1.R')) / 2
exec(open(os.path.join(HERE, 'cam_AL.py')).read())
if CAMTEST:
    camtest_md('AL', [('A+L (mar e língua)', 0.00, 4.90, CAM_AL)]); raise SystemExit

render_setup(sc); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
sc.cycles.max_bounces = 10; sc.cycles.transmission_bounces = 10
exec(open(os.path.join(ROOT, 'tools', 'check_corpo.py')).read()); exec(open(os.path.join(ROOT, 'tools', 'check_contact.py')).read())
LOG = []
for f in lista_quadros():
    t = f / FPS
    out = os.path.join(A_OUT, 'f_%04d.png' % f)
    if not CHECK and not TT and os.path.exists(out): continue
    if CHECK and (f - A_F0) % CHECK_STEP: continue
    LG = state(t); poe_cam(t)
    if CHECK:
        RC = corpo_check(arm, [body, cal], tol_mm=0.3); lc, okc = corpo_relatorio(RC, 'L %.2f s' % t); LOG.append('%.2f s: autocolisão %s' % (t, 'ok' if okc else 'FALHA ' + ' | '.join(lc)))
        CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000); CK.pair('corpo x lingua', body, [LG], mode='ray'); CK.pair('corpo x saliva', body, [bpy.data.objects['saliva']], mode='ray'); CK.camera(cam, [body, cal, LG]); CK.frame(f)
        LOG.append('%.2f s: contato %s' % (t, 'ok' if not CK.fails else '; '.join('%s %s' % (x[2], x[3]) for x in CK.fails)))
        print(LOG[-2]); print(LOG[-1]); continue
    sc.render.filepath = out if not TT else os.path.join(A_OUT, 'tt_%05.2f.png' % t); bpy.ops.render.render(write_still=True)
if CHECK:
    open(os.path.join(A_OUT, 'check_L_%d_%d.md' % (A_F0, A_F1)), 'w').write('# Checagem — língua\n\n' + '\n'.join('- ' + x for x in LOG) + '\n')
