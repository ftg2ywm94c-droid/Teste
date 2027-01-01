# Cachalote — base comum da animação (exec no começo de cada mundo).
# Uso de cada mundo:  blender -b -P anim_<mundo>.py -- <saida> <quadro_ini> <quadro_fim> [passo]
#   CHECK=1   não renderiza: mede contato/autocolisão (tools/check_contact.py + tools/check_corpo.py) a cada CHECK_STEP quadros
#   CAMTEST=1 não renderiza: tabela da câmera numérica + teste de velocidade (tools/camera_num.py) -> camera_<mundo>.md
#   TT=3.5,6.8 renderiza só esses instantes (quadros de conferência)
#   RES=720x1280 SPP=11 (final, ampliado depois para 1080x1920)
import os, sys, math, json
from mathutils import Vector, Matrix
_ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
A_OUT = _ARGS[0]; A_F0 = int(_ARGS[1]); A_F1 = int(_ARGS[2]); A_STEP = int(_ARGS[3]) if len(_ARGS) > 3 else 1
os.makedirs(A_OUT, exist_ok=True)
FPS = 30; DUR = 36.3; NF = 1089
CHECK = bool(os.environ.get('CHECK')); CAMTEST = bool(os.environ.get('CAMTEST')); CHECK_STEP = int(os.environ.get('CHECK_STEP', 10))
TT = [float(x) for x in os.environ['TT'].split(',')] if os.environ.get('TT') else None
A_RES = tuple(int(x) for x in os.environ.get('RES', '720x1280').split('x')); A_SPP = int(os.environ.get('SPP', 11))
ROOT = '/home/user/Teste'
exec(open(os.path.join(ROOT, 'tools', 'camera_num.py')).read())
UP = Vector((0, 0, 1))

def sstep(a, b, x):
    if b == a: return 1.0 if x >= b else 0.0
    x = min(1.0, max(0.0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
def E(curve, a, b, t): return bezier(curve, (t - a) / (b - a))
def kf(t, keys, curve=None):
    """pontos-chave com slow-in/slow-out (smoothstep ou curva nomeada) entre eles — nunca linear."""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            e = bezier(curve, (t - t0) / (t1 - t0)) if curve else sstep(t0, t1, t)
            return v0 + (v1 - v0) * e
    return keys[-1][1]

def pchip(t, keys):
    """curva monotônica suave pelos pontos (Hermite, Fritsch–Carlson): sem parar nos pontos do meio, sem passar do valor; 0 nas pontas."""
    xs = [k[0] for k in keys]; ys = [k[1] for k in keys]; n = len(keys)
    if t <= xs[0]: return ys[0]
    if t >= xs[-1]: return ys[-1]
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0: m[i] = 0.0
        else:
            w1 = 2 * (xs[i + 1] - xs[i]) + (xs[i] - xs[i - 1]); w2 = (xs[i + 1] - xs[i]) + 2 * (xs[i] - xs[i - 1])
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    for i in range(n - 1):
        if t <= xs[i + 1]:
            h = xs[i + 1] - xs[i]; u = (t - xs[i]) / h
            h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
            return h00 * ys[i] + h10 * h * m[i] + h01 * ys[i + 1] + h11 * h * m[i + 1]
def fr(alvo, direcao, altura, lente, up=0.0):
    """enquadramento: câmera olhando para alvo, vinda de 'direcao', mostrando 'altura' (m) na vertical com a lente dada."""
    d = Vector(direcao).normalized(); dist = altura * lente / 24.0
    return (Vector(alvo) + d * dist + Vector((0, 0, up)), Vector(alvo).copy(), float(lente))
def _closer(F, s):
    L, T, N = F; return (T + (L - T) / s, T, N)

def snapshot_pose(arm):
    return {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
def restore_pose(arm, snap):
    for pb in arm.pose.bones: pb.matrix_basis = snap[pb.name]

def set_faces(obs, vals):
    for ob in obs:
        if not (ob.type == 'MESH' and ob.data.shape_keys): continue
        for kb in ob.data.shape_keys.key_blocks:
            if kb.name.startswith('!ex-'): kb.value = vals.get(kb.name[4:], 0.0)

def render_setup(sc):
    r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = A_SPP; sc.cycles.use_denoising = True
    r.resolution_x, r.resolution_y = A_RES; r.resolution_percentage = 100
    r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 4)); r.use_persistent_data = True
    r.image_settings.file_format = 'PNG'

def lista_quadros():
    if TT: return [int(round(t * FPS)) for t in TT]
    return list(range(A_F0, A_F1, A_STEP))

def camtest_md(nome, rigs, follow=None, fusoes=()):
    """rigs: [(nome, t0, t1, Rig)] ; follow(t) -> Vector somado a câmera e alvo (acompanha o personagem)."""
    def fmt(x): return ('%.2f' % x).replace('.', ',')
    L = ['# Câmera numérica — cachalote, mundo %s' % nome, '',
         'Curvas: pico = cubic-bezier(0.825, 0, 0.15, 1) · pico suave = (0.695, 0, 0.29, 1) · freio = (0.35, 0, 0, 1). Nenhum movimento linear.',
         'Escala = tamanho aparente do assunto (lente ÷ distância), 1,00 no começo do movimento. Deslocamento em % da distância até o alvo. Deslize: → direita, ← esquerda.', '']
    fail = []; series = {}
    for rn, s0, s1, rig in rigs:
        def samp(t, rig=rig):
            Lc, Tc, Nc = rig.at(t)
            if follow: f_ = follow(t); Lc = Lc + f_; Tc = Tc + f_
            return Lc, Tc, Nc
        L += ['## %s (%s–%s s)' % (rn, fmt(s0), fmt(s1)), '',
              '| # | Início→chegada (s) | Palavra de chegada | Movimento | Curva | Escala | Deslocamento | Deslize | Sobreposição com o anterior |',
              '|---|---|---|---|---|---|---|---|---|']
        prev = None; psd = None; kinds = []
        for i, m in enumerate(rig.moves):
            Lb, Tb, Nb = rig._eval(rig.moves[:i + 1], m.t1); Lc_, Tc_, Nc_ = rig._eval(rig.moves[:i], m.t1)
            sc_ = apparent(Lb, Tb, Nb) / apparent(Lc_, Tc_, Nc_); disp = (Lb - Lc_).length / max(1e-6, (Tc_ - Lc_).length) * 100
            ov = '—' if prev is None else '%s s' % fmt(prev.t1 - m.t0)
            if prev is not None and not (0.3 - 1e-6 <= prev.t1 - m.t0 <= 1.3 + 1e-6): fail.append('%s #%d sobreposição %s s' % (rn, i + 1, fmt(prev.t1 - m.t0)))
            sd = rig.slide_dir(i)
            if prev is not None and sd == psd and sd != 0: fail.append('%s #%d deslize repetido' % (rn, i + 1))
            kinds.append(m.kind.split(' (')[0])
            if len(kinds) >= 3 and kinds[-1] == kinds[-2] == kinds[-3]: fail.append('%s #%d mesmo movimento 3x' % (rn, i + 1))
            L.append('| %d | %s→%s | "%s" | %s | %s | 1,00→%s | %.0f%% | %s | %s |' % (i + 1, fmt(m.t0), fmt(m.t1), m.word, m.kind, m.curve.replace('_', ' '),
                     fmt(sc_), disp, {1: '→', -1: '←', 0: '— (só escala)'}[sd], ov))
            prev = m; psd = sd
        ser = speed_series(samp, s0, s1); series[rn] = ser
        rows, _vs, gap = speed_test(ser)
        L += ['', 'Teste de velocidade (mínimo entre dois picos ÷ menor pico; passa entre 10% e 85%):', '',
              '| Pico 1 (s) | Pico 2 (s) | Mínimo entre eles (s) | Razão | Resultado |', '|---|---|---|---|---|']
        for (ta, va, tb, vb, tj, vj, r, ok) in rows:
            L.append('| %s | %s | %s | %.0f%% | %s |' % (fmt(ta), fmt(tb), fmt(tj), r * 100, 'passa' if ok else 'REPROVA'))
            if r < 0.10: fail.append('%s: picos %s/%s razão %.0f%%' % (rn, fmt(ta), fmt(tb), r * 100))
        L += ['', 'Maior intervalo entre picos: %s s (limite 3,5 s) — %s.' % (fmt(gap), 'passa' if gap <= 3.5 else 'REPROVA')]
        if gap > 3.5: fail.append('%s: intervalo entre picos %s s' % (rn, fmt(gap)))
        vmin = min(ser[2:-2], key=lambda x: x[1]); vmax = max(ser, key=lambda x: x[1])
        L += ['', 'Velocidade mínima: %.3f/s aos %s s (%.0f%% do pico %.3f/s aos %s s) — %s.' % (vmin[1], fmt(vmin[0]), vmin[1] / vmax[1] * 100, vmax[1], fmt(vmax[0]),
              'a câmera nunca para (limite 0,008/s = deriva de ~0,8%/s)' if vmin[1] > 0.008 else 'QUASE PAROU'), '']
        if vmin[1] <= 0.008: fail.append('%s: câmera quase parou aos %s s' % (rn, fmt(vmin[0])))
    L += ['', '**Resultado: %s**' % ('PASSOU' if not fail else 'REPROVOU — ' + '; '.join(fail))]
    out = os.path.join(A_OUT, 'camera_%s.md' % nome); open(out, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
    json.dump({k: v for k, v in series.items()}, open(os.path.join(A_OUT, 'vel_%s.json' % nome), 'w'))
    return not fail

# ---------------- instâncias leves (gotas, bolhas, muco): várias esferinhas numa malha só, refeita por quadro
def mat_gota(nome, cor=(0.95, 0.97, 1.0), ior=1.33, rough=0.02, alpha_cor=None):
    import bpy
    m = bpy.data.materials.get(nome)
    if m: return m
    m = bpy.data.materials.new(nome); b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Transmission Weight'].default_value = 1.0
    b.inputs['IOR'].default_value = ior; b.inputs['Roughness'].default_value = rough
    return m
def esferas(nome, itens, mat, sub=2):
    """itens: [(centro Vector, raio, escala Vector ou None, eixo Vector ou None)] -> um objeto com todas as esferas."""
    import bpy, bmesh
    from mathutils import Matrix, Vector
    o = bpy.data.objects.get(nome)
    if o: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    bm = bmesh.new()
    for c, r, esc, eixo in itens:
        M = Matrix.Translation(c)
        if eixo is not None: M = M @ Vector((0, 0, 1)).rotation_difference(eixo).to_matrix().to_4x4()
        e = esc or Vector((1, 1, 1)); M = M @ Matrix.Diagonal((r * e.x, r * e.y, r * e.z, 1.0))
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0, matrix=M)
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat); o.visible_shadow = False
    return o
