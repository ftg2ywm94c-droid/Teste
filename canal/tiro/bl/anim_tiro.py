# Tiro — animação (rascunho 540x960 / final), quadro a quadro, RETOMÁVEL (quadro pronto é pulado).
# Cada quadro reconstrói a cena no estado do tempo t (a cena inteira monta em ~6 s), então a geometria que muda
# (pele afundando, túnel crescendo atrás da bala, cavidade temporária, casca de cicatriz) é exata em todo quadro.
#   blender -b -P anim_tiro.py -- <saida> <fora|corte> <f0> <f1> [spp] [res_scale]
# Mundos: fora (W0 cano + voo + W1 pele, 0–3,80 s) e corte (W2 seção, 3,40–18,80 s e 20,95–32,00 s).
# O beat 7 (luva + soro, 18,40–21,35 s) é o t4_luva.py em modo animação. Fusões de 0,4 s entre mundos (sem corte seco).
# Variáveis: THREADS, EXPO, CAMTEST=1 (só teste de velocidade da câmera), CHECK=1 (check_contact em cada quadro).
import bpy, bmesh, sys, os, math, time, importlib
sys.stdout.reconfigure(line_buffering=True)
import numpy as np
from mathutils import Vector, Matrix, Quaternion
argv = sys.argv[sys.argv.index('--') + 1:]
OUT, MUNDO, F0, F1 = argv[0], argv[1], int(argv[2]), int(argv[3])
SPP = int(argv[4]) if len(argv) > 4 else 8; RS = float(argv[5]) if len(argv) > 5 else 0.5
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, '/home/user/Teste/tools')
os.makedirs(OUT, exist_ok=True)
import camera_num as CN
FPS = 30
D_CANO = 0.45                      # a boca do cano fica 45 cm antes da pele (câmera lenta extrema: 2,4 s de voo)
L_B, R_B = 0.0155, 0.0045


def ss(a, b, x):
    x = min(1.0, max(0.0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
def pchip(t, keys):
    ts = [k[0] for k in keys]; ys = [k[1] for k in keys]
    if t <= ts[0]: return ys[0]
    if t >= ts[-1]: return ys[-1]
    n = len(ts); h = [ts[i + 1] - ts[i] for i in range(n - 1)]; dl = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [dl[0]] + [0.0 if dl[i - 1] * dl[i] <= 0 else 3 * (h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / dl[i - 1] + (h[i] + 2 * h[i - 1]) / dl[i]) for i in range(1, n - 1)] + [dl[-1]]
    i = max(k for k in range(n - 1) if ts[k] <= t); u = (t - ts[i]) / h[i]
    h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]

# ---------------- física da bala (ponta em x; a pele está em x = 0, a bala anda em +X)
T_TOCA, T_FURA = 2.39, 2.82
def tip(t):
    if t < T_TOCA: return -D_CANO + 0.0185 + (D_CANO - 0.0185) * (t / T_TOCA)                   # voo reto, velocidade constante (física)
    if t < T_FURA: return 0.0060 * (1 - (1 - (t - T_TOCA) / (T_FURA - T_TOCA)) ** 2)           # a pele segura: afunda 6 mm em cone
    return pchip(t, [(T_FURA, 0.0060), (3.62, 0.0165), (6.8, 0.0450), (8.9, 0.0560), (11.4, 0.0620), (13.91, 0.0640), (40, 0.0640)])
def giro(t): return 2 * math.pi * 1.6 * min(t, 3.6)             # estrias do cano: a bala gira no próprio eixo
def dent(t):
    if t < T_TOCA: return 0.0
    if t < T_FURA: return tip(t)
    return 0.0060 * (1 - ss(T_FURA, 3.5, t)) + 0.0012 * ss(T_FURA, 3.5, t)
def cavidade_k(t):                 # cavidade temporária: infla de uma vez até o "estica" (11,39 s) e volta com 2 oscilações amortecidas até 12,86 s
    if t < 9.75 or t > 13.6: return 0.0
    if t < 11.39: return CN.bezier('pico', (t - 9.75) / (11.39 - 9.75))
    u = (t - 11.39) / (13.6 - 11.39)
    return max(0.0, (1 - ss(0, 0.62, u)) + 0.22 * math.sin(math.pi * 2 * 1.05 * u + 0.2) * math.exp(-4.2 * u) * ss(0.05, 0.4, u))
def cicatriz_k(t): return 0.0 if t < 25.4 else CN.bezier('pico', (t - 25.4) / (29.9 - 25.4))
def sujeira_k(t): return ss(15.9, 17.2, t) * (1 - ss(24.5, 25.35, t))
def pinca_k(t): return ss(21.2, 21.6, t) * (1 - ss(23.5, 23.9, t))
def brilho_k(t): return ss(22.0, 22.9, t) * (1 - ss(23.7, 24.2, t))

# ---------------- câmera: âncoras somadas por curvas nomeadas (sobreposição = a velocidade nunca zera)
class Ancora:
    def __init__(self, t0, t1, curva, f, nome, palavra=''):
        self.t0, self.t1, self.curva, self.f, self.nome, self.palavra = t0, t1, curva, f, nome, palavra
    def w(self, t): return CN.bezier(self.curva, (t - self.t0) / (self.t1 - self.t0))
def quadro(tgt, d, dist, lens, up):
    d = Vector(d).normalized(); return (Vector(tgt) + d * dist, Vector(tgt), math.log(lens), Vector(up).normalized())
def soma(base, ancoras, t):
    L, T, lnL, U = base(t)
    for a in ancoras:
        w = a.w(t)
        if w <= 0: continue
        L2, T2, l2, U2 = a.f(t); L = L.lerp(L2, w); T = T.lerp(T2, w); lnL = lnL + (l2 - lnL) * w; U = U.lerp(U2, w).normalized()
    return L, T, math.exp(lnL), U
def bc(t): return Vector((tip(t) - L_B * 0.55, 0, 0))          # centro da bala
def deriva(q, t, r):
    """Deriva mínima contínua (regra: a câmera nunca para): a câmera descreve um pequeno círculo em volta do eixo de mira,
    com velocidade angular que varia devagar — nunca zera e nunca é um deslize linear."""
    L, T, lens, U = q; f = (T - L).normalized(); rt = f.cross(U).normalized(); up = rt.cross(f)
    ph = 2 * math.pi * t / 6.5 + 0.35 * math.sin(0.55 * t); rr = r * (0.8 + 0.2 * math.sin(0.31 * t + 1.0))
    return (L + (rt * math.cos(ph) + up * math.sin(ph)) * rr, T, lens, U)

UP_C = Vector((-1, 0, 0))                                         # corte: a pele em cima, a bala desce na tela
D0 = Vector((0.0, -0.118, 0.016)); DIST0 = 0.125; LENS0 = 55        # enquadramento "1,00" do corte (T2)
def rot_up(v, ang): return Quaternion(UP_C, math.radians(ang)) @ v
def q_c(tx, s, ang=0.0, lift=0.0, lens=LENS0, tz=0.0):
    tg = Vector((tx, 0, tz)); return quadro(tg + UP_C * lift * 0.0, rot_up(D0, ang), DIST0 / s, lens, UP_C) if not lift else \
        (lambda q: (q[0] + UP_C * lift, q[1] + UP_C * lift * 0.5, q[2], q[3]))(quadro(tg, rot_up(D0, ang), DIST0 / s, lens, UP_C))
CAM_C = [
    Ancora(2.90, 4.85, 'pico', lambda t: q_c(0.026, 1.00), 'M3 pull-out de revelação 1,45→1,00', 'vezes (4,85)'),
    Ancora(4.20, 7.33, 'pico_suave', lambda t: q_c(0.5 * 0.026 + 0.5 * bc(t).x, 1.10, ang=-14), 'M4 escala 1,00→1,10, deslize ←', 'bala (7,33)'),
    Ancora(6.80, 9.12, 'pico_suave', lambda t: q_c(bc(t).x - 0.012, 1.22, ang=-12, lift=0.015), 'M5 segue a bala 1,10→1,22, subida 1,5 cm', 'músculo (9,12)'),
    Ancora(9.40, 11.39, 'pico', lambda t: q_c(0.040, 1.00 * DIST0 / 0.150, ang=0, lens=50), 'M6 pull-out 1,22→1,00 (T3)', 'estica (11,39)'),
    Ancora(11.00, 13.40, 'pico_suave', lambda t: q_c(0.044, 1.10 * DIST0 / 0.150, ang=12, lens=50), 'M7 escala 1,00→1,10, deslize →', 'volta (12,86)'),
    Ancora(13.00, 15.20, 'freio', lambda t: q_c(bc(t).x, 1.30 * DIST0 / 0.150, ang=8, lens=50), 'M8 freio, push-in 1,10→1,30 até a bala', 'coxa (15,20)'),
    Ancora(15.20, 17.18, 'pico_suave', lambda t: q_c(bc(t).x - 0.004, 1.45 * DIST0 / 0.150, ang=4, lift=-0.010, lens=50), 'M9 push-in 1,30→1,45, descida 1 cm', 'bactérias (17,18)'),
    Ancora(18.00, 20.41, 'pico', lambda t: q_c(0.020, 0.80, ang=0, lift=0.020), 'M10 pull-out 1,45→1,00 e subida para fora', 'ferida (20,41)'),
    Ancora(20.50, 22.12, 'pico_suave', lambda t: q_c(0.036, 1.00, ang=-10), 'M11 push-in 1,00→1,25, deslize ←', 'dela (22,12)'),
    Ancora(22.00, 23.37, 'pico_suave', lambda t: q_c(0.040, 1.18, ang=-10, lift=0.010), 'M12 escala 1,25→1,35, subida 1 cm', 'músculo (23,37)'),
    Ancora(23.40, 24.69, 'pico_suave', lambda t: q_c(bc(t).x, 1.40 * 1.18 / 1.35, ang=15, lift=0.010), 'M13 órbita 25° em volta da bala', 'fica (24,69)'),
    Ancora(24.80, 27.87, 'pico', lambda t: q_c(0.050, DIST0 / 0.1151 * 1.0, ang=2, lens=50), 'M14 pull-out 1,40→1,05 (T5)', 'cicatriz (27,87)'),
    Ancora(27.20, 32.00, 'pico_suave', lambda t: q_c(0.050, DIST0 / 0.1151 * 1.08, ang=-6, lens=50), 'M15 deriva 1,05→1,13, deslize →', 'fim'),
]
def base_c(t): return q_c(0.012, 1.45)
def cam_corte(t): return deriva(soma(base_c, CAM_C, t), t, 0.0100)

# fora: T0 (cano, 3/4) → acompanha a bala → T1 (pele, macro)
UP0 = Vector((0.55, 0, 0.83)); UP1 = Vector((-1, 0, 0))
def q_t0(t, s=1.0, lat=0.0):
    tg = Vector((-D_CANO, 0, 0)).lerp(bc(t), 0.35); d = Vector((0.055, -0.125, 0.040)); r_ = d.normalized().cross(UP0).normalized()
    L, T, l, U = quadro(tg, d, d.length / s, 85, UP0); return (L + r_ * lat, T, l, U)
def q_voo(t):
    tg = bc(t) + Vector((0.004, 0, 0)); return quadro(tg, Vector((0.010, -0.120, 0.030)), 0.125 / 1.18, 85, Vector((0.35, 0, 0.94)))
def q_t1(t, s=1.0):
    t_ = Vector((0.006 - 0.007, 0, 0)); d = Vector((-0.017, -0.085, 0.004))
    L, T, l, U = quadro(t_ + Vector((0.004, 0, 0)), d - Vector((0.004, 0, 0)), (d - Vector((0.004, 0, 0))).length / s, 100, UP1); return L, T, l, U
CAM_F = [
    Ancora(0.00, 1.35, 'pico_suave', lambda t: q_t0(t, 1.10, lat=-0.04), 'M1 recuo lateral 4 cm com a bala, 1,00→1,10', 'acontece (1,35)'),
    Ancora(1.05, 2.20, 'pico_suave', q_voo, 'M2 travelling paralelo à bala, 1,10→1,18', 'leva (2,15)'),
    Ancora(1.95, 2.82, 'pico', lambda t: q_t1(t, 1.0), 'M3 push-in 1,18→1,45 chegando no "coxa"', 'coxa (2,82)'),
    Ancora(2.70, 3.90, 'pico_suave', lambda t: q_t1(t, 0.90), 'M3b abre 10% (começo da revelação)', ''),
]
def base_f(t): return q_t0(t, 1.0)
def cam_fora(t): return deriva(soma(base_f, CAM_F, t), t, 0.0060)


def camtest():
    linhas = ['# Câmera do tiro — teste de velocidade (regra de 23/12/2026)', '']
    for nome, fn, anc, a, b in (('fora', cam_fora, CAM_F, 0.0, 3.8), ('corte A', cam_corte, CAM_C[:8], 3.4, 18.8), ('corte B', cam_corte, CAM_C[8:], 20.95, 32.0)):
        ser = CN.speed_series(lambda t: fn(t)[:3], a, b, FPS)
        rows, vs, gap = CN.speed_test(ser)
        linhas += ['## %s (%.2f–%.2f s)' % (nome, a, b), '', '| movimento | início→chegada | palavra | curva |', '|---|---|---|---|']
        for m in anc: linhas.append('| %s | %.2f→%.2f s | %s | %s |' % (m.nome, m.t0, m.t1, m.palavra, m.curva))
        linhas += ['', '| pico A | pico B | vale | razão | resultado |', '|---|---|---|---|---|']
        ok = True
        for (ta, va, tb, vb, tj, vj, r, okk) in rows:
            linhas.append('| %.2f s (%.2f) | %.2f s (%.2f) | %.2f s (%.2f) | %.0f%% | %s |' % (ta, va, tb, vb, tj, vj, r * 100, 'PASSOU' if okk else 'FALHOU')); ok &= okk
        vmin = min(vs); linhas += ['', '- velocidade mínima no trecho: %.3f/s; maior intervalo entre picos %.2f s' % (vmin, gap), '- **%s**' % ('PASSOU' if ok and vmin > 0.005 else 'FALHOU'), '']
    open(os.path.join(OUT, 'camtest_tiro.md'), 'w').write('\n'.join(linhas)); print('\n'.join(linhas))
if os.environ.get('CAMTEST'):
    camtest(); sys.exit(0)


# ======================================================================================================================
def montar(t):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for m in ('tecidos', 'coxa'):
        if m in sys.modules: importlib.reload(sys.modules[m])
    import coxa as X
    sc = bpy.context.scene
    cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam; cam_d.clip_start = 0.002
    def pos_cam(L, T, lens, U, fstop, foco=None):
        f = (T - L).normalized(); r_ = f.cross(U).normalized(); u_ = r_.cross(f)
        cam.matrix_world = Matrix.Translation(L) @ Matrix((r_, u_, -f)).transposed().to_4x4(); cam_d.lens = lens
        cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = fstop; cam_d.dof.focus_distance = foco or (T - L).length
    tecido, parts = [], []
    x_tip = tip(t)
    if MUNDO == 'fora':
        area = X.luzes((0, 0, 0))
        w = sc.world; N = w.node_tree.nodes; env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(X.HDRI_RUA)
        w.node_tree.links.new(env.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = 0.9
        # rolagem do fundo (o único movimento linear permitido): o HDRI gira devagar acompanhando o voo
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = -0.35 * min(t, 2.9)
        w.node_tree.links.new(tc.outputs['Generated'], mp.inputs['Vector']); w.node_tree.links.new(mp.outputs[0], env.inputs['Vector'])
        k1 = ss(1.2, 2.3, t)                                         # luz do cano → luz da pele (cruzada, sem pulo)
        C0 = Vector((-D_CANO, 0, 0))
        if k1 < 1:
            for nm, off, sz, en, col in (('Key', (0.05, -0.25, 0.25), 0.3, 6.0, (1.0, 0.95, 0.88)), ('FillP', (-0.15, -0.20, -0.05), 0.4, 4.0, (0.85, 0.9, 1.0)), ('Rim', (0.10, 0.20, 0.12), 0.15, 8.0, (1.0, 0.95, 0.9))):
                o = area(nm + '0', tuple(C0.lerp(bc(t), 0.5) + Vector(off)), sz, en * (1 - k1), col)
        if k1 > 0:
            for nm, off, sz, en, col in (('Janela', (-0.06, -0.12, 0.20), 0.25, 7.0, (1.0, 0.90, 0.78)), ('Fill', (-0.20, 0.30, -0.10), 0.5, 5.0, (0.88, 0.92, 1.0)), ('Rim', (0.02, 0.18, 0.16), 0.12, 6.0, (1.0, 0.96, 0.9))):
                area(nm + '1', off, sz, en * k1, col)
        if t < 2.6:                                                # pistola (Sculta) — só a frente do ferrolho e o cano, ninguém segurando
            partes, lo, hi = X.pistola(); piv = bpy.data.objects.new('Pistola', None); sc.collection.objects.link(piv)
            for o in partes: o.parent = piv
            piv.location = (-D_CANO, 0, 0); tecido += partes
            kg = math.exp(-t / 0.22)
            if kg > 0.04: X.gas_e_clarao(x0=-D_CANO, k=kg)
        # pele: afunda em cone enquanto a ponta empurra; depois do furo, a pele volta e fica o furo com a bala entrando
        if t < T_FURA:
            pele = X.pele_externa(dent=dent(t), tip_x=(x_tip if t >= T_TOCA else None), size=0.30, n=420)
        else:
            pele = X.pele_externa(dent=dent(t), tip_x=None, size=0.30, n=420)
            bm = bmesh.new(); bm.from_mesh(pele.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if min(math.hypot(v.co.y, v.co.z) for v in f.verts) < R_B + 0.0003], context='FACES')
            bm.to_mesh(pele.data); bm.free()
            bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=R_B + 0.0001, radius2=R_B + 0.0001, depth=0.03)
            bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'Y')); bmesh.ops.translate(bm, verts=bm.verts, vec=(0.0165, 0, 0))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            for f in bm.faces: f.normal_flip()
            me = bpy.data.meshes.new('TunelFora'); bm.to_mesh(me); tu = bpy.data.objects.new('TunelFora', me); sc.collection.objects.link(tu); tu.data.materials.append(X.mat_tunel())
        tecido.append(pele)
        m = bpy.data.materials.new('Jeans'); m.use_nodes = True; bb = m.node_tree.nodes['Principled BSDF']; bb.inputs['Base Color'].default_value = (0.10, 0.16, 0.30, 1); bb.inputs['Roughness'].default_value = 0.9
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.004, 0.0, 0.095)); j = bpy.context.object; j.scale = (0.012, 0.18, 0.03); j.data.materials.append(m)
        b = X.projetil(x_tip); b.rotation_euler = (giro(t), 0, 0); parts.append(b)
        L, T, lens, U = cam_fora(t); pos_cam(L, T, lens, U, 11 if t < 2.0 else 22, foco=(bc(t) - L).length)
    else:
        kc = cicatriz_k(t); kv = cavidade_k(t)
        cav = (0.045, 0.021 * kv, 0.0135 * kv) if kv > 0.03 else None
        obs = X.bloco_corte(tunel_ate=x_tip - L_B, tip_x=x_tip, cavidade=cav, cicatriz=kc)
        b = X.projetil(x_tip); parts.append(b); tecido = [obs[n] for n, *_ in X.LAY] + obs.get('vasos', [])
        if 'casca' in obs: tecido.append(obs['casca'])
        area = X.luzes((0.04, 0, 0), quente=False)
        area('Key', (-0.25, -0.22, 0.28), 0.25, 5.0, (1.0, 0.93, 0.85)); area('Fill', (0.30, -0.20, -0.16), 0.35, 2.4, (0.86, 0.90, 1.0))
        area('Dentro', (x_tip - 0.01, -0.07, 0.05), 0.06, 0.9, (1.0, 0.88, 0.78)); area('Rim', (x_tip - 0.01, 0.06, 0.10), 0.12, 2.5, (1.0, 0.95, 0.9))
        m = bpy.data.materials.new('Fundo'); m.use_nodes = True; bb = m.node_tree.nodes['Principled BSDF']; bb.inputs['Base Color'].default_value = (0.42, 0.30, 0.25, 1); bb.inputs['Roughness'].default_value = 1
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.05, 0.2, 0.0), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(m)
        ks = sujeira_k(t)
        if ks > 0.01: sujeira(X, x_tip, ks, tecido, parts)
        if pinca_k(t) > 0.01 or brilho_k(t) > 0.01: fantasma(X, x_tip, t)
        L, T, lens, U = cam_corte(t); pos_cam(L, T, lens, U, 11, foco=(bc(t) - L).length)
    r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8
    r.resolution_x, r.resolution_y = int(1080 * RS), int(1920 * RS); r.resolution_percentage = 100
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
    sc.view_settings.exposure = float(os.environ.get('EXPO', '0.0'))
    r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 2))
    bpy.context.view_layer.update()
    return cam, tecido, parts


def sujeira(X, x_tip, k, tecido, parts):
    """Grãos de sujeira (marrons), fiapos e bactérias (bastonetes verde-oliva translúcidos, exagerados) GRUDADOS na parede do túnel
    e na bala — só na metade de trás do corte (y ≥ 0). Posição fixa (semente): grudados, não flutuam; surgem crescendo."""
    rng = np.random.default_rng(17); RW = R_B + 0.0004
    mg = X.mat_simples('Sujeira', (0.20, 0.12, 0.06), 0.85, 0.0); mb = bpy.data.materials.new('Bacteria'); bn = mb.node_tree.nodes['Principled BSDF']
    bn.inputs['Base Color'].default_value = (0.42, 0.48, 0.16, 1); bn.inputs['Transmission Weight'].default_value = 0.55; bn.inputs['Roughness'].default_value = 0.25
    bn.inputs['Subsurface Weight'].default_value = 0.4; bn.inputs['Coat Weight'].default_value = 0.3
    bm_g = bmesh.new(); bm_b = bmesh.new(); base = x_tip - L_B
    for i in range(70):                                            # grãos na parede (do túnel até a base da bala)
        x = rng.uniform(0.003, base - 0.0005); th = rng.uniform(0.15, math.pi - 0.15); s = rng.uniform(0.00012, 0.00030) * k
        n = Vector((0, math.sin(th), math.cos(th))); c = Vector((x, 0, 0)) + n * (RW - s * 0.98)
        g = bmesh.ops.create_icosphere(bm_g, subdivisions=1, radius=s, matrix=Matrix.Translation(c))
        for v in g['verts']: v.co += (v.co - c) * rng.uniform(-0.25, 0.25)
        for v in g['verts']:                                       # nada passa da parede: projeta para dentro do túnel
            r_ = math.hypot(v.co.y, v.co.z)
            if r_ > RW - 0.00002: v.co.y *= (RW - 0.00002) / r_; v.co.z *= (RW - 0.00002) / r_
    for i in range(26):                                            # grãos grudados na base da bala (a face de trás, virada para o túnel)
        rr = R_B * 0.82 * math.sqrt(rng.uniform(0, 1)); th = rng.uniform(0.05, math.pi - 0.05); s = rng.uniform(0.00010, 0.00018) * k
        c = Vector((base - s * 0.85, rr * math.sin(th), rr * math.cos(th)))
        bmesh.ops.create_icosphere(bm_g, subdivisions=1, radius=s, matrix=Matrix.Translation(c))
    for i in range(40):                                            # bactérias: bastonetes ~0,7 x 0,22 mm (exagerados)
        x = rng.uniform(0.004, base - 0.001); th = rng.uniform(0.2, math.pi - 0.2); n = Vector((0, math.sin(th), math.cos(th)))
        rb = 0.00011 * k; lb = 0.00035 * k; c = Vector((x, 0, 0)) + n * (RW - rb * 1.05)
        ax = Vector((1, 0, 0)).lerp(n.cross(Vector((1, 0, 0))), rng.uniform(0, 1)).normalized()
        M = Matrix.Translation(c) @ Vector((0, 0, 1)).rotation_difference(ax).to_matrix().to_4x4() @ Matrix.Diagonal((rb, rb, lb, 1))
        bmesh.ops.create_icosphere(bm_b, subdivisions=2, radius=1.0, matrix=M)
    for bm_, nm, mt in ((bm_g, 'Sujeira', mg), (bm_b, 'Bacterias', mb)):
        bmesh.ops.bisect_plane(bm_, geom=bm_.verts[:] + bm_.edges[:] + bm_.faces[:], plane_co=(0, 0.00005, 0), plane_no=(0, -1, 0), clear_outer=True)
        me = bpy.data.meshes.new(nm); bm_.to_mesh(me); o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mt)
        for p in o.data.polygons: p.use_smooth = True
        parts.append(o)


def fantasma(X, x_tip, t):
    """Beat 8: pinça 'fantasma' (cinza-azulada a 35%) desenhando o caminho até a bala, e as fibras boas no caminho com brilho
    vermelho na face do corte. Nada disso é físico: a pinça anda DENTRO do túnel (raio < túnel) e o brilho é um adesivo
    0,2 mm à frente da face do corte — não encosta em nada."""
    kp, kb = pinca_k(t), brilho_k(t); base = x_tip - L_B
    if kp > 0.01:
        m = bpy.data.materials.new('Fantasma'); nt = m.node_tree; N = nt.nodes; Lk = nt.links.new
        for n_ in list(N):
            if n_.type != 'OUTPUT_MATERIAL': N.remove(n_)
        out = [n_ for n_ in N if n_.type == 'OUTPUT_MATERIAL'][0]
        gl = N.new('ShaderNodeBsdfPrincipled'); gl.inputs['Base Color'].default_value = (0.62, 0.70, 0.80, 1); gl.inputs['Roughness'].default_value = 0.2; gl.inputs['Metallic'].default_value = 0.6
        em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.6, 0.75, 0.95, 1); em.inputs[1].default_value = 0.6
        ad = N.new('ShaderNodeAddShader'); Lk(gl.outputs[0], ad.inputs[0]); Lk(em.outputs[0], ad.inputs[1])
        tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.35 * kp
        Lk(tr.outputs[0], mx.inputs[1]); Lk(ad.outputs[0], mx.inputs[2]); Lk(mx.outputs[0], out.inputs['Surface'])
        avan = ss(21.3, 22.6, t); xp = -0.035 + (base - 0.0012 + 0.035) * avan     # ponta da pinça avança pelo túnel até quase a base da bala
        bm = bmesh.new()
        for sg in (1, -1):                                          # duas lâminas finas e afuniladas, pontas levemente abertas
            L = 0.075; seg = 24
            for i in range(seg):
                u0, u1 = i / seg, (i + 1) / seg
                for u in (u0,):
                    pass
            prof = []
            for i in range(seg + 1):
                u = i / seg; x = xp - L * (1 - u); w = 0.0011 * (1 - 0.55 * u); zc = sg * (0.0009 + 0.0012 * u * u)
                prof.append((x, zc, w))
            vs = []
            for (x, zc, w) in prof:
                vs.append([bm.verts.new((x, -0.0002 + dy, zc + dz)) for dy, dz in ((0.0, -w / 2), (0.0, w / 2), (0.0011, w / 2), (0.0011, -w / 2))])
            for a_, b_ in zip(vs, vs[1:]):
                for k in range(4): bm.faces.new((a_[k], a_[(k + 1) % 4], b_[(k + 1) % 4], b_[k]))
            bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
        me = bpy.data.meshes.new('PincaFantasma'); bm.to_mesh(me); o = bpy.data.objects.new('PincaFantasma', me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(m)
        o.visible_shadow = False
    if kb > 0.01:
        m = bpy.data.materials.new('BrilhoFibras'); nt = m.node_tree; N = nt.nodes; Lk = nt.links.new
        for n_ in list(N):
            if n_.type != 'OUTPUT_MATERIAL': N.remove(n_)
        out = [n_ for n_ in N if n_.type == 'OUTPUT_MATERIAL'][0]
        em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (1.0, 0.10, 0.06, 1); em.inputs[1].default_value = 2.2 * kb
        tr = N.new('ShaderNodeBsdfTransparent'); wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 900
        tc = N.new('ShaderNodeTexCoord'); Lk(tc.outputs['Object'], wv.inputs['Vector'])
        mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.25 * kb; mr.inputs['To Max'].default_value = 0.7 * kb; Lk(wv.outputs['Fac'], mr.inputs['Value'])
        mx = N.new('ShaderNodeMixShader'); Lk(mr.outputs[0], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(em.outputs[0], mx.inputs[2]); Lk(mx.outputs[0], out.inputs['Surface'])
        bm = bmesh.new()
        for sg in (1, -1):                                          # faixas dos dois lados do túnel, no músculo, até a bala
            q = [bm.verts.new((x, -0.0002, sg * z)) for x, z in ((0.0205, R_B + 0.0006), (base + 0.0004, R_B + 0.0006), (base + 0.0004, 0.0092), (0.0205, 0.0085))]
            bm.faces.new(q if sg > 0 else q[::-1])
        me = bpy.data.meshes.new('BrilhoFibras'); bm.to_mesh(me); o = bpy.data.objects.new('BrilhoFibras', me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(m)
        o.visible_shadow = False


# ======================================================================================================================
exec(open('/home/user/Teste/tools/check_contact.py').read())
CHECK = os.environ.get('CHECK', '1') == '1'
rel = open(os.path.join(OUT, 'contato_%s_%d_%d.md' % (MUNDO, F0, F1)), 'a')
for f in range(F0, F1):
    fp = os.path.join(OUT, 'f_%04d.png' % f)
    if os.path.exists(fp): continue
    t = f / FPS; t0 = time.time()
    cam, tecido, parts = montar(t)
    if CHECK:
        CK = ContactCheck(fps=FPS, tol_mm=0.05, unit_mm=1000)
        for o in parts[:1]: CK.pair('bala × tecido', o, tecido, mode='ray')
        for o in parts[1:]: CK.pair('%s × tecido' % o.name, o, tecido, mode='ray')
        CK.camera(cam, tecido + parts); CK.frame(f)
        ok = CK.report(None, 'q%d' % f)
        rel.write('q%04d (%.2f s): %s\n' % (f, t, 'ok' if ok else 'FALHOU ' + '; '.join('%s %s' % (nm, msg) for _, _, nm, msg in CK.fails[:4]))); rel.flush()
    if os.environ.get('NORENDER'): print('q%d montado %.1f s' % (f, time.time() - t0)); continue
    bpy.context.scene.render.filepath = fp; bpy.ops.render.render(write_still=True)
    print('QUADRO %d (%.2f s) %.0f s' % (f, t, time.time() - t0))
rel.close()
