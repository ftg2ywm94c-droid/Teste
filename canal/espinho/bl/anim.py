# Animação do espinho (31,6 s de narração + 0,8 s de respiro). state(t, mundo) posiciona tudo no tempo t.
# Mundo A = polpa do dedo + espinho (o espinho se move; a câmera fica presa ao dedo — o fundo é liso, o movimento relativo é o mesmo).
# Mundo B = corte da pele em BX. Passagens A->B e B->A por mergulho com fusão (nunca corte seco).
# Uso:  RES=540x960 SPP=10 blender -b -P anim.py -- <saida> <quadro_ini> <quadro_fim> [passo]
#       CHECK=1 ... -> não renderiza; mede contato (tools/check_contact.py) e grava contato_<ini>_<fim>.md + pontos.json
import bpy, os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'cena.py')).read())
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
exec(open(os.path.join(HERE, '..', '..', '..', 'tools', 'check_contact.py')).read())
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FPS = 30; DUR = 32.4
CHECK = bool(os.environ.get('CHECK'))

def V(*a): return Vector(a)
def b(x, y, z): return BX + Vector((x, y, z))
def look(cam_loc, tgt, lens, focus=None, fstop=4.0):
    CAM.location = cam_loc; CAM.rotation_euler = (Vector(tgt) - Vector(cam_loc)).to_track_quat('-Z', 'Y').to_euler()
    CAM.data.lens = lens; CAM.data.dof.focus_distance = max(0.05, ((Vector(focus) if focus is not None else Vector(tgt)) - Vector(cam_loc)).length); CAM.data.dof.aperture_fstop = fstop
def herm(keys, t):
    """Hermite cúbica pelos pontos-chave (t, valor); tangente zero no primeiro e no último (sai e chega devagar)."""
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    for i in range(len(keys) - 1):
        if keys[i][0] <= t <= keys[i + 1][0]: break
    (t0, p0), (t1, p1) = keys[i], keys[i + 1]; h = t1 - t0; u = (t - t0) / h
    def tan(j):
        if j == 0 or j == len(keys) - 1: return p0 * 0.0
        return (keys[j + 1][1] - keys[j - 1][1]) / (keys[j + 1][0] - keys[j - 1][0])
    m0, m1 = tan(i) * h, tan(i + 1) * h
    h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
    return p0 * h00 + m0 * h10 + p1 * h01 + m1 * h11
def hcam(keys, t):
    loc = herm([(k[0], k[1]) for k in keys], t); tgt = herm([(k[0], k[2]) for k in keys], t)
    lens = herm([(k[0], Vector((k[3], 0, 0))) for k in keys], t).x; return loc, tgt, lens
def kf(t, keys):
    """Interpolação suave (smoothstep) entre pontos-chave escalares."""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1: return v0 + (v1 - v0) * sstep(t0, t1, t)
    return keys[-1][1]
def lights(a_on):
    for l, e in ((KEY, 5.5), (RIM, 1400), (FILL, 140), (FRONT, 110), (BOUNCE, 70)): l.data.energy = e * a_on
    for l, e in ((BKEY, 900), (BFILL, 450), (BRIM, 300)): l.data.energy = e * (1 - a_on)

# ---------------- tempos das passagens entre os mundos
SEGS = [('A', 0.0, 8.6), ('B', 8.1, 30.3), ('A', 29.8, 99.0)]
def worlds_at(t):
    on = [s for s in SEGS if s[1] <= t < s[2]]
    if len(on) == 1: return [(on[0][0], 1.0)]
    out_, in_ = on[0], on[1]
    return [(out_[0], 1.0), (in_[0], sstep(in_[1], out_[2], t))]

# =====================================================================================  MUNDO A: dedo + espinho
FK = FINGER.data.shape_keys.key_blocks
FK['cone'].slider_min = -1.0
# nódulo do fim: a polpa estufa um pouco para fora (−Z) no ponto de entrada
skn = FINGER.shape_key_add(name='nod', from_mix=False)
for i, v in enumerate(FINGER.data.vertices):
    dd = (Vector((v.co.x, v.co.y, 0)) - Vector((T_AT.x, T_AT.y, 0))).length
    if dd < 0.3 and v.co.z < T_AT.z + 0.25: skn.data[i].co = Vector(v.co) + Vector((0, 0, -0.09 * math.exp(-(dd / 0.16) ** 2)))
for kb in FK[1:]: kb.value = 0.0
TILT = math.radians(8)
THORN.rotation_mode = 'QUATERNION'
THORN.rotation_quaternion = Quaternion((0, 1, 0), TILT) @ Quaternion((1, 0, 0), math.pi)   # ponta para cima, galho embaixo
bpy.context.view_layer.update()
AX = (THORN.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()                          # da ponta para o galho (para baixo)

_ZC = {}
def skin_z(cone, nod=0.0):
    """Altura da polpa no ponto T_AT (malha avaliada) para os valores das shape keys; cache por valor arredondado."""
    key = (round(cone, 3), round(nod, 3))
    if key in _ZC: return _ZC[key]
    FK['cone'].value = cone; FK['nod'].value = nod; bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); e = FINGER.evaluated_get(dg); m = e.to_mesh(); M = FINGER.matrix_world
    tr = BVHTree.FromPolygons([M @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear()
    z = tr.ray_cast(Vector((T_AT.x, T_AT.y, -5.0)), Vector((0, 0, 1)))[0].z; _ZC[key] = z; return z
Z0 = skin_z(0.0)
TIP0 = Vector((T_AT.x, T_AT.y, Z0))
DEPTH_IN = 0.46                                   # quanto a ponta entra (a fratura, a 0,40 da ponta, fica 0,6 mm abaixo da pele)

# gotinha de sangue no furo (aparece depois da quebra; cresce e pende com a gravidade)
simple('drop', (0.55, 0.03, 0.04), 0.08, 0.2, (1, 0.2, 0.15), 0.8)
import bmesh
_bm = bmesh.new(); bmesh.ops.create_uvsphere(_bm, u_segments=24, v_segments=16, radius=1.0)
DROP = mesh_obj('drop', [v.co.copy() for v in _bm.verts], [[v.index for v in f.verts] for f in _bm.faces], 'drop'); _bm.free()
# pontinho escuro do fragmento logo abaixo da pele (visto por transparência)
simple('dot', (0.25, 0.18, 0.10), 0.5, 0.0)
_bm = bmesh.new(); bmesh.ops.create_uvsphere(_bm, u_segments=16, v_segments=10, radius=1.0)
DOT = mesh_obj('dot', [v.co.copy() for v in _bm.verts], [[v.index for v in f.verts] for f in _bm.faces], 'dot'); _bm.free()

def thorn_tip_pos(t):
    """Posição da ponta (mundo) e valor do cone em t (fase inteira, antes da quebra)."""
    if t < 1.2:                                     # 0–1,2 s: o dedo encosta (aproximação com slow-out)
        cone = 0.0; z = Z0 - 0.0015 - 0.35 * (1 - sstep(0.0, 1.2, t))
    elif t < 2.55:                                  # a pele afunda em cone antes de furar
        cone = sstep(1.2, 2.55, t) ** 1.3; z = skin_z(cone) - 0.0015
    elif t < 2.85:                                  # fura: a pele volta (com leve rebote) e a ponta entra
        u = sstep(2.55, 2.85, t); cone = 1.0 - 1.15 * u + 0.35 * sstep(2.7, 2.85, t)
        z = skin_z(1.0) - 0.0015 + (Z0 + DEPTH_IN - skin_z(1.0)) * u
    else:
        cone = kf(t, [(2.85, 0.2), (3.6, 0.08), (4.6, 0.08), (4.95, 0.14), (5.05, 0.14), (6.3, -0.45), (6.5, -0.45)])   # antecipação e tenda ao puxar
        z = Z0 + DEPTH_IN + kf(t, [(4.6, 0.0), (4.95, 0.03), (5.05, 0.03), (6.3, -0.05)])
    return Vector((T_AT.x, T_AT.y, z)), cone
T_BREAK = 6.45
def state_A(t):
    lights(1.0); world_B_visible(False)
    for c in CELLS: hideo(c, True)
    for ob in CAPS: hideo(ob, True)
    for o in (THORN_TIP, THORN_SHAFT, THORN_FULL, TWIG, DROP, DOT): o.hide_render = True
    FK['nod'].value = 0.0
    if t < 29.0:
        if t < T_BREAK:
            tip, cone = thorn_tip_pos(t); THORN_FULL.hide_render = False; TWIG.hide_render = False
        else:                                       # quebrou: a ponta fica; a haste sai com o galho; a pele volta com follow-through
            tip, _ = thorn_tip_pos(T_BREAK - 1e-3)
            cone = kf(t, [(T_BREAK, -0.45), (T_BREAK + 0.18, 0.08), (T_BREAK + 0.45, -0.03), (T_BREAK + 0.8, 0.0)])
            pull = sstep(T_BREAK, T_BREAK + 1.0, t) ** 0.8
            tip = tip + AX * (0.9 * pull) + V(0.04 * pull, 0, 0)
            THORN_SHAFT.hide_render = False; TWIG.hide_render = False
            DOT.hide_render = False; DOT.location = TIP0 + V(0, 0, 0.012); DOT.scale = (0.022, 0.022, 0.006)
            g = sstep(T_BREAK + 0.3, 8.4, t)                                 # gotinha: cresce e pende
            if g > 0.01:
                DROP.hide_render = False; r = 0.028 * g ** 0.6
                DROP.scale = (r, r, r * (1 + 0.25 * g)); DROP.location = TIP0 + V(0.0, 0.0, -r * (1 + 0.25 * g) - 0.0005)       # pendurada, encostada sem entrar
        THORN.location = tip; FK['cone'].value = cone
    else:                                            # fim (loop com o gancho): a mesma polpa, agora com o nódulo
        FK['cone'].value = 0.0; FK['nod'].value = 1.0
        DOT.hide_render = False; DOT.location = V(TIP0.x, TIP0.y, skin_z(0.0, round(FK['nod'].value, 2)) + 0.012); DOT.scale = (0.022, 0.022, 0.006)
    bpy.context.view_layer.update()
    # ---------- câmera (presa ao dedo)
    tgt0 = TIP0 + AX * 0.32
    if t < 29.0:
        fr = THORN.matrix_world @ (t_off(TZF) + Vector((0, 0, TZF)))
        keys = [(0.0, TIP0 + V(0.32, -2.45, -0.05), tgt0, 46.0), (3.7, TIP0 + V(0.30, -2.15, -0.02), tgt0, 54.0),
                (5.0, TIP0 + V(0.25, -2.0, -0.12), TIP0 + AX * 0.4, 52.0), (6.4, TIP0 + V(0.2, -2.1, -0.3), TIP0 + AX * 0.55, 50.0)]
        loc, tg, lens = hcam(keys, t)
        if t > 6.4:                                  # acompanha a face de fratura e volta ao furo para o mergulho
            frs = THORN.matrix_world @ (t_off(TZF) + Vector((0, 0, TZF)))
            k2 = [(6.4, loc, tg, lens), (7.3, frs + V(-0.3, -0.7, 0.32), frs, 80.0), (7.75, frs + V(-0.3, -0.7, 0.32), frs, 82.0),
                  (8.6, TIP0 + V(0.05, -0.55, -0.32), TIP0, 60.0)]
            loc, tg, lens = hcam(k2, t)
        look(loc, tg, lens, (tg if t > 6.4 else TIP0 + AX * 0.08), 2.8)
    else:
        tE = TIP0 + V(0, 0, 0.16)
        loc, tg, lens = hcam([(29.8, TIP0 + V(0.05, -0.75, -0.3), TIP0, 55.0), (30.9, TIP0 + V(0.3, -1.8, -0.15), tE, 52.0),
                              (32.4, TIP0 + V(0.27, -1.5, -0.12), tE, 58.0)], t)
        look(loc, tg, lens, TIP0, 2.8)

# =====================================================================================  MUNDO B: o corte
def world_B_visible(on):
    pass   # os dois lugares estão a 300 cm um do outro: a câmera só vê um

XC = 0.05; SIG = 0.26; BULGE_A = 0.07
def disp(x, z):
    """Inchaço (cm, para cima) no ponto (x, z) relativo a BX; some com a profundidade."""
    return BULGE_A * math.exp(-((x - XC) ** 2) / (2 * SIG ** 2)) * min(1.0, max(0.0, (z + 0.75) / 0.75))
SKIP_BULGE = {'frag_b', 'canal', 'drop', 'dot'}
for o in list(bpy.data.objects):
    if o.type != 'MESH' or o.name in SKIP_BULGE or o.name.startswith(('cell', 'caps')): continue
    Mw = o.matrix_world
    if (Mw @ o.data.vertices[0].co).x < 150: continue
    if not o.data.shape_keys: o.shape_key_add(name='Basis', from_mix=False)
    kb = o.shape_key_add(name='bulge', from_mix=False); Mi = Mw.inverted()
    for i, v in enumerate(o.data.vertices):
        w = Mw @ v.co; d = disp(w.x - BX.x, w.z - BX.z)
        if d > 1e-5: kb.data[i].co = Mi @ (w + Vector((0, 0, d)))
BULGED = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys and 'bulge' in o.data.shape_keys.key_blocks]
def set_bulge(v):
    for o in BULGED: o.data.shape_keys.key_blocks['bulge'].value = v

# inflamação na derme: o centro da mancha vermelha vai para o fragmento
DRM = bpy.data.materials['derm'].node_tree.nodes
for nd in DRM:
    if nd.bl_idname == 'ShaderNodeVectorMath' and nd.operation == 'SUBTRACT': nd.inputs[1].default_value = (F_TOP0.x + 0.05, 0.0, F_TOP0.z - 0.2)
INF = DRM['INF'].outputs[0]
HEAT = bpy.data.objects.new('heat', bpy.data.lights.new('heat', 'POINT')); COL.objects.link(HEAT)
HEAT.data.color = (1.0, 0.42, 0.34); HEAT.data.shadow_soft_size = 0.4; HEAT.location = b(0.1, -0.6, -0.45)
HEAT.visible_camera = False; HEAT.visible_glossy = False

# capilar que dilata: pivô no meio da alça
CPV = bpy.data.objects.new('cappiv', None); COL.objects.link(CPV); CPV.location = b(CAPX + 0.12, 0, -0.8)
bpy.context.view_layer.update()
for o in (CAPW, CAPB):
    o.parent = CPV; o.matrix_parent_inverse = CPV.matrix_world.inverted()

# células de defesa: 6 em volta do fragmento (offsets fixos no referencial do fragmento)
N_C = Vector((math.cos(A_F), 0.0, math.sin(A_F)))
SPOTS = [(0.10, 1), (0.22, 1), (0.33, 1), (0.08, -1), (0.20, -1), (0.31, -1)]
place_frag(0.42); bpy.context.view_layer.update()
_dg = bpy.context.evaluated_depsgraph_get(); _e = FRAG.evaluated_get(_dg); _m = _e.to_mesh(); _M = FRAG.matrix_world
FT0 = BVHTree.FromPolygons([_M @ v.co for v in _m.vertices], [tuple(p.vertices) for p in _m.polygons]); _e.to_mesh_clear()
CL = []
for k, (s, side) in enumerate(SPOTS):
    c = CELLS[k]; hideo(c, False)
    bpy.context.view_layer.update(); r = max(c.dimensions) / 2
    base = BX + F_TOP0 + D_F * s + Vector((0, -0.045 - 0.008 * (k % 2), 0))
    hit = FT0.ray_cast(base + N_C * side * 0.4, -N_C * side)
    surf = hit[0] if hit[0] is not None else base
    c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = Vector((1, 0, 0)).rotation_difference(N_C * side)
    CL.append(dict(ob=c, r=r, side=side, surf_off=surf - FRAG.location, start=b(0.30, -0.05 - 0.01 * (k % 2), -0.3 - 0.075 * k),
                   t0=14.25 + 0.32 * k))
def cell_spot(C, sx):
    """Posição da célula encostada no fragmento (achatada sx na direção do fragmento), sem atravessar."""
    return FRAG.location + C['surf_off'] + N_C * C['side'] * (C['r'] * sx + 0.005)
def frag_top_depth(t):
    d = 0.42
    for ts in (21.3, 22.4, 23.5): d -= 0.10 * sstep(ts, ts + 0.85, t)            # o inchaço empurra em 3 passos
    return d
CANAL_OB = [None]
bpy.data.objects.remove(CANAL)                     # o canal fixo da cena é refeito a cada quadro (encurta quando o fragmento sobe)
def build_canal(top):
    """Fresta do canal: da pele (acima do fragmento, no eixo do canal) até a face de fratura atual."""
    if CANAL_OB[0] is not None:
        me = CANAL_OB[0].data; bpy.data.objects.remove(CANAL_OB[0]); bpy.data.meshes.remove(me)
    L = max(0.0, -top.z) / math.cos(A_F)                   # do topo do fragmento até a pele, ao longo do eixo do canal
    if L < 0.01: CANAL_OB[0] = None; return
    pts = []; rad = []
    for d in np.linspace(0.0, L, 12):
        q = top - D_F * (L - d); q.y = -0.004
        q.z += disp(q.x, q.z) * BULGE_V[0]
        pts.append(BX + q); rad.append(0.006 + 0.014 * (d / L))
    CANAL_OB[0] = tube('canal', pts, rad, 'canal', 12, ymin=-0.006)
BULGE_V = [0.0]
# cápsula do nódulo: os 3 anéis aprovados da farpa, menores, em volta do fragmento
for ob in CAPS: hideo(ob, True)
def state_B(t):
    lights(0.0)
    for o in (THORN_TIP, THORN_SHAFT, THORN_FULL, TWIG, DROP, DOT): o.hide_render = True
    for c in CELLS: hideo(c, True)
    for ob in CAPS: hideo(ob, True)
    bulge = kf(t, [(10.9, 0.0), (11.9, 0.3), (21.0, 0.3), (25.6, 1.0)]); BULGE_V[0] = bulge; set_bulge(bulge)
    inf = kf(t, [(9.4, 0.0), (13.2, 0.65), (20.0, 0.55)]); INF.default_value = inf
    HEAT.data.energy = 22.0 * kf(t, [(11.6, 0.0), (12.6, 1.0), (14.0, 0.7)])
    dil = kf(t, [(9.4, 1.0), (10.4, 1.3), (14.0, 1.25)]); CPV.scale = (dil, 1.0, 1.0)
    # fragmento sobe (com o inchaço do tecido em volta)
    top_d = frag_top_depth(t); top, tip = place_frag(top_d)
    FRAG.location.z += disp(top.x + 0.05, top.z - 0.2) * bulge
    bpy.context.view_layer.update()
    build_canal(top)
    # células: saem da parede do capilar, contornam o fragmento e achatam contra a madeira
    for k, C in enumerate(CL):
        c = C['ob']
        if t < C['t0']: continue
        hideo(c, False)
        u = sstep(C['t0'], C['t0'] + 1.25, t)
        sx = 0.5 - 0.08 * sstep(16.6, 17.4, t) * (1 - sstep(18.0, 19.0, t))                         # tentam engolir: apertam e soltam
        sl = 0.8 + 0.15 * sstep(16.6, 17.4, t) * (1 - sstep(18.0, 19.0, t))
        end = cell_spot(C, sx)
        ctrl = (FRAG.location + Vector((0, -0.05, -0.12))) if C['side'] < 0 else (C['start'] + end) * 0.5 + Vector((0, 0, 0.05))
        p = (1 - u) ** 2 * C['start'] + 2 * u * (1 - u) * ctrl + u ** 2 * end
        c.location = p
        grow = 0.35 + 0.65 * sstep(C['t0'], C['t0'] + 0.3, t)
        squash = sstep(C['t0'] + 0.9, C['t0'] + 1.25, t)                                            # só achata ao encostar
        c.scale = (grow * (1.0 - (1.0 - sx) * squash), grow * (1.0 - (1.0 - sl) * squash), grow * (1.0 - 0.15 * squash))
    # nódulo: anéis fecham um depois do outro em volta do fragmento + células
    if t > 26.0:
        cen = FRAG.location - D_F * (TZF / 2)
        for k, ob in enumerate(CAPS):
            hideo(ob, False); ob.location = Vector((cen.x, BX.y, cen.z)); ob.rotation_euler = (0, math.radians(90) - A_F, 0); ob.scale = (0.5, 1.0, 1.0)
            bpy.data.materials['capsule%d' % k].node_tree.nodes['CAPR'].outputs[0].default_value = -3.3 + 6.6 * sstep(26.3 + 0.7 * k, 27.7 + 0.7 * k, t)
    bpy.context.view_layer.update()
    # ---------- câmera
    keys = [(8.1, b(0.0, -0.9, 0.55), b(0.0, 0.0, -0.08), 40.0), (9.2, b(0.15, -2.6, 0.25), b(0.18, 0.0, -0.5), 34.0),
            (13.8, b(0.2, -2.25, 0.1), b(0.2, 0.0, -0.5), 34.0), (16.4, b(0.08, -1.5, -0.3), b(0.07, 0.0, -0.6), 40.0),
            (20.3, b(0.05, -1.4, -0.35), b(0.06, 0.0, -0.58), 40.0), (21.4, b(0.0, -2.6, 0.2), b(0.05, 0.0, -0.36), 34.0),
            (25.6, b(0.0, -2.4, 0.15), b(0.05, 0.0, -0.3), 34.0), (27.4, b(0.03, -1.6, -0.05), b(0.05, 0.0, -0.32), 40.0),
            (29.4, b(0.04, -1.25, -0.12), b(0.05, 0.0, -0.3), 44.0), (30.3, b(0.02, -0.7, 0.05), b(0.0, 0.0, -0.05), 44.0)]
    loc, tg, lens = hcam(keys, t)
    look(loc, tg, lens, FRAG.location - D_F * 0.2 + Vector((0, -0.05, 0)), 0.8)

def state(t, w):
    (state_A if w == 'A' else state_B)(t)

# ---------------- contato
CK = ContactCheck(fps=FPS, tol_mm=0.5)
CK.pair('espinho inteiro x polpa', THORN_FULL, [FINGER], allowed=lambda f: 2.55 * FPS <= f < T_BREAK * FPS, mode='ray')
CK.pair('haste x polpa', THORN_SHAFT, [FINGER], allowed=lambda f: f < (T_BREAK + 0.35) * FPS, mode='ray')
CK.pair('galho x polpa', TWIG, [FINGER], mode='ray')
CK.pair('gotinha x polpa (apoio)', DROP, [FINGER], mode='ray')
for C in CL: CK.pair('%s x fragmento' % C['ob'].name, C['ob'], [FRAG], mode='ray')
for i in range(len(CL)):
    for j in range(i + 1, len(CL)): CK.pair('%s x %s' % (CL[i]['ob'].name, CL[j]['ob'].name), CL[i]['ob'], [CL[j]['ob']], mode='ray')
CK.pair('fragmento x capilar', FRAG, [CAPW], mode='ray')
CK.pair('fragmento x plexo', FRAG, [bpy.data.objects['plexus']], mode='ray')
for ob in CAPS:
    CK.pair('%s x fragmento/células' % ob.name, ob, [FRAG] + [C['ob'] for C in CL], mode='ray')
def visible_only(obs): return [o for o in obs if not o.hide_render]

def run(f0, f1, step, out):
    os.makedirs(out, exist_ok=True); pts = {}
    for f in range(f0, min(f1, int(round(DUR * FPS))), step):
        t = f / FPS
        for j, (w, wt) in enumerate(worlds_at(t)):
            fp = os.path.join(out, 'f_%04d%s.png' % (f, '_b' if j else ''))
            if not CHECK and os.path.exists(fp) and not os.environ.get('FORCE'): continue
            state(t, w)
            if CHECK:
                if j == 0:
                    CK.cams = []; CK.camera(CAM, visible_only([FINGER, THORN_FULL, THORN_SHAFT, TWIG] if w == 'A' else
                                                             [bpy.data.objects[n] for n in ('corneum', 'epid', 'derm')] + [FRAG, CAPW] + [C['ob'] for C in CL]))
                    saved = CK.pairs; CK.pairs = [P for P in saved if not P['a'].hide_render and all(not x.hide_render for x in P['t'])]
                    CK.frame(f); CK.pairs = saved
                    pp = {'mundo': w}
                    if w == 'A':
                        pp['ponta'] = list(world_to_camera_view(sc, CAM, THORN.location))[:2]; pp['furo'] = list(world_to_camera_view(sc, CAM, TIP0))[:2]
                        if f / FPS > T_BREAK: pp['fratura'] = list(world_to_camera_view(sc, CAM, THORN.matrix_world @ (t_off(TZF) + Vector((0, 0, TZF)))))[:2]
                    else: pp['fragmento'] = list(world_to_camera_view(sc, CAM, FRAG.location - D_F * 0.2))[:2]
                    pts[f] = pp
                continue
            sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
            if j: json.dump({'w': wt}, open(os.path.join(out, 'm_%04d.json' % f), 'w'))
            print('FRAME', w, f, flush=True)
    if CHECK:
        CK.report(os.path.join(out, 'contato_%d_%d.md' % (f0, f1)), title='Teste de contato — espinho, quadros %d–%d' % (f0, f1))
        json.dump(pts, open(os.path.join(out, 'pontos_%d_%d.json' % (f0, f1)), 'w'))
if os.environ.get('TT'):
    out = args[0] if args else os.path.join(HERE, 'out')
    for x in os.environ['TT'].split(','):
        f = int(round(float(x) * FPS)); run(f, f + 1, 1, out)
elif len(args) >= 3:
    run(int(args[1]), int(args[2]), int(args[3]) if len(args) > 3 else 1, args[0])
