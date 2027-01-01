# Personagem fixo do Raio-X Curioso — gerado UMA vez com MPFB 2 (MakeHuman) e salvo em assets/personagem-raio-x.blend.
#   blender -b --factory-startup -P build_personagem.py
# Reaproveita as funções de pele/olhos/expressão/cabelo da skill zack-history-short (chars1582.py, hair.py, costume.py).
import bpy, sys, os, math
from mathutils import Vector
SK = '/home/user/Teste/.claude/skills/zack-history-short/scripts'
TEX = '/home/user/Teste/.claude/skills/zack-history-short/template/tex'
OUTBLEND = '/home/user/Teste/assets/personagem-raio-x.blend'
sys.argv = [sys.argv[0], '--', '/tmp/x', '8', '64', 'none']
src = open(os.path.join(SK, 'chars1582.py')).read()
src = src[:src.index('OLD = any(')]
src = src.replace('os.path.join(HERE, "tex", eye_tex)', 'os.path.join(%r, eye_tex)' % TEX)
src = src.replace('hs.inputs["Saturation"].default_value = 1.18', 'hs.inputs["Saturation"].default_value = 1.0')
src = src.replace('HERE = os.path.dirname(os.path.abspath(__file__))', 'HERE = %r' % SK)
g = {'__name__': 'chars'}; exec(compile(src, 'chars1582_part', 'exec'), g)
make, EXPR, T, sym = g['make'], g['EXPR'], g['T'], g['sym']
_src_skin = g['new_skin']
sys.path.insert(0, SK); import doc_pose as D, hair as HR, costume as C

# ---------------- expressões do canal (neutro, dor/surpresa, alívio)
EXPR['dor'] = sym(browInnerUp=2.0, browOuterUp_=1.3, eyeWide_=1.3, eyeSquint_=0.2, jawOpen=1.25, mouthStretch_=0.9,
                  mouthLowerDown_=1.1, mouthUpperUp_=0.7, noseSneer_=0.6, cheekSquint_=0.35, mouthFunnel=0.2)
EXPR['alivio'] = sym(mouthSmile_=0.45, browInnerUp=0.45, eyeSquint_=0.35, eyeBlink_=0.25, cheekSquint_=0.35, mouthPress_=0.15, jawOpen=0.05)
g['POSE'].update({'dor': (-6, 3), 'alivio': (4, -3)})
g['ALLKEYS'] |= set(EXPR['dor']) | set(EXPR['alivio'])

# ---------------- o personagem: homem adulto (~32), pele morena clara, rosto comum e simpático
arm, body, new = make("Raio",
    {"gender": 1.0, "age": 0.60, "muscle": 0.56, "weight": 0.56, "height": 0.68, "proportions": 0.55,
     "race": {"caucasian": 0.55, "african": 0.33, "asian": 0.12}},
    [T("head-square", 0.35), T("chin-width-incr", 0.35), T("chin-bones-incr", 0.3), T("chin-prominent-incr", 0.2),
     T("neck-scale-horiz-incr", 0.3), T("nose-width1-incr", 0.25), T("r-eye-scale-incr", 0.15), T("l-eye-scale-incr", 0.15)],
    "short02", "eyebrow001", ["male_casualsuit06", "shoes05"], "young_caucasian_male", (0.52, 0.39, 0.29), 0.45,
    eye_tex="eye_mom.png", hair_col=(0.06, 0.04, 0.03))
arm.name = "Raio_rig"; body.name = "Raio_body"
for o in new:
    if o.type == 'MESH' and ('eyebrow' in o.name.lower()):
        for sl in o.material_slots:
            nt = sl.material.node_tree; pr = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
            if pr.inputs['Base Color'].is_linked:
                lk = pr.inputs['Base Color'].links[0]; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
                mx.inputs['Factor'].default_value = 1.0; mx.inputs[7].default_value = (0.18, 0.13, 0.10, 1)
                nt.links.new(lk.from_socket, mx.inputs[6]); nt.links.new(mx.outputs[2], pr.inputs['Base Color'])

# roupa neutra: camiseta lisa cinza-azulada + calça jeans escura (sem logo), tênis
waist = (arm.matrix_world @ arm.data.bones["root"].head_local).z + 0.02
tee = C.fabric("Camiseta", (0.30, 0.36, 0.42), rough=0.9, weave=1600, bump=0.3, sheen=0.3)
jeans = C.fabric("Jeans", (0.10, 0.15, 0.26), rough=0.85, weave=1100, bump=0.45, sheen=0.2, pattern=None)
tenis = C.fabric("Tenis", (0.75, 0.74, 0.72), rough=0.7, weave=500, bump=0.2, sheen=0.1)
for o in new:
    if o.type != 'MESH': continue
    n = o.name.lower()
    if 'casualsuit' in n: C.split_retex(o, tee, jeans, waist)
    elif 'shoes' in n: C.retex(o, tenis)

# cabelo curto escuro e barba curta: fios de verdade (Curves), não o cabelo-capacete do MPFB
for o in new:
    if 'short0' in o.name.lower(): o.hide_render = True; o.hide_viewport = True
from mathutils.bvhtree import BVHTree
def surface_bvh():
    """pele como ela é renderizada (com subdivisão, sem pose): as raízes dos fios têm que ficar NESSA superfície"""
    st = [(m, m.show_viewport) for m in body.modifiers]
    for m, _ in st: m.show_viewport = (m.type == 'SUBSURF')
    bpy.context.view_layer.update()
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); W = body.matrix_world
    vs = [W @ v.co for v in me.vertices]; fs = [tuple(pl.vertices) for pl in me.polygons]
    ev.to_mesh_clear()
    for m, v in st: m.show_viewport = v
    return BVHTree.FromPolygons(vs, fs)
def to_surface(S, bvh, lift=0.00015):
    moved = 0
    for st in S:
        r = st[0]; hit = bvh.find_nearest(r)
        if hit[0] is None: continue
        off = hit[0] - r
        if off.dot(hit[1]) > 0 or off.length > 0.0003:
            d = off + hit[1].normalized() * lift; moved += 1
            for i in range(len(st)): st[i] = st[i] + d
    return moved
SURF = surface_bvh()
HM = HR.hair_mat("CabeloRaio", 0.97, 0.08, rough=0.5, random_color=0.15)
hc, c, top = C.skull(arm, body)
tang = lambda d, n: (d - n * d.dot(n)).normalized()
def sstep(e0, e1, x): t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
# cabelo crespo curto com degradê nas laterais e na nuca (referência do Bruno, 27/12):
# em cima ~1 cm de fios em espiral fechada; nas laterais o comprimento e a densidade caem até quase a pele.
def fade(p): return sstep(c.z - 0.050, c.z + 0.065, Vector(p).z)          # 0 = embaixo do degradê, 1 = topo
import random as _rh
_rh.seed(31)
def coil_strands(roots, seed=7):
    rng = _rh.Random(seed); S = []; npts = 12
    for p, n in roots:
        p = Vector(p); n = Vector(n).normalized(); f = fade(p)
        L = (0.0009 + 0.0115 * f * f) * rng.uniform(0.8, 1.15)
        ax = (n * 0.85 + tang(Vector((0, 0.25, 0.2)) + Vector((rng.gauss(0, .3), rng.gauss(0, .3), rng.gauss(0, .3))), n) * 0.35).normalized()
        u = ax.orthogonal().normalized(); v = ax.cross(u)
        rc = min(0.0008, L * 0.16) * rng.uniform(0.7, 1.2); pitch = rng.uniform(0.0011, 0.0016); ph = rng.uniform(0, 6.283)
        turns = L / pitch; pts = [p.copy()]
        r0 = (p - hc).length
        for i in range(1, npts):
            t = i / (npts - 1); ang = ph + 6.283 * turns * t; rr = rc * min(1.0, t * 3)
            q = p + ax * (L * t) + (u * math.cos(ang) + v * math.sin(ang)) * rr - (u * math.cos(ph) + v * math.sin(ph)) * rr * (1 - min(1.0, t * 3))
            rv = q - hc
            if rv.length < r0 + 0.0004 * i: q = hc + rv.normalized() * (r0 + 0.0004 * i)
            pts.append(q)
        S.append(pts)
    return S
import math
RC = [r for r in HR.sample(body, lambda p: True, 150000, seed=11, group="scalp") if _rh.random() < 0.6 + 0.4 * fade(r[0])]
S = coil_strands(RC)
print("raizes cabelo ajustadas", to_surface(S, SURF), len(S))
HR.make_curves("Raio_Cabelo", S, HM, 0.00017, arm, "head")
# barba curta e bem aparada (referência do Bruno, 27/12): linha da bochecha reta e nítida, bigode cheio ligado à barba
# nos cantos da boca, cavanhaque logo abaixo do lábio, linha do pescoço limpa — LÁBIOS SEM NENHUM PELO
c2, iod, nose, lip = C.face_pts(arm, body)
import random as _rnd
from mathutils.kdtree import KDTree
def sstep(e0, e1, x): t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
Vr0, _, Tr0, wg0 = HR._rest_mesh(body)
WSC = wg0('scalp')
wl = wg0("lips"); LIPV = [Vector(Vr0[i]) for i in range(len(Vr0)) if wl[i] > 0.3]
KL = KDTree(len(LIPV))
for i, v in enumerate(LIPV): KL.insert(v, i)
KL.balance()
lip_top = max(v.z for v in LIPV); lip_bot = min(v.z for v in LIPV); lip_w = max(abs(v.x - c.x) for v in LIPV)
print('NARIZ z', round(nose.z,4), 'olho c.z', round(c.z,4)); print('LÁBIOS (grupo do MPFB):', len(LIPV), 'vértices; z', round(lip_bot, 4), '..', round(lip_top, 4), ' meia largura', round(lip_w, 4))
from mathutils.bvhtree import BVHTree as _BVH
_lipT = [tuple(t) for t in Tr0 if all(wl[i] > 0.6 for i in t)]               # só o vermelho do lábio (o grupo do MPFB passa um pouco da borda)
BL = _BVH.FromPolygons([Vector(v) for v in Vr0], _lipT)
def lipd(p): return BL.find_nearest(Vector(p))[3]                              # distância à SUPERFÍCIE do lábio, não aos vértices
def dens(p):
    p = Vector(p); ax = abs(p.x - c.x)
    d = sstep(0.0006, 0.0014, lipd(p))                                                    # borda limpa de ~1 mm em volta dos lábios
    if d <= 0: return 0.0
    t = sstep(c.y - 0.016, c.y + 0.060, p.y)                                               # 0 no canto da boca -> 1 na costeleta
    top0 = nose.z - 0.007                                                                  # na frente a linha começa na altura do bigode
    top = top0 + t * (c.z - 0.018 - top0)                                                  # linha da bochecha: reta do canto da boca à costeleta
    d *= 1.0 - sstep(top - 0.003, top, p.z)
    low = lip_bot - 0.058 + 0.050 * sstep(c.y + 0.005, c.y + 0.058, p.y)                     # linha do pescoço: rente embaixo do queixo
    d *= sstep(low - 0.004, low, p.z)
    d *= 1.0 - sstep(c.y + 0.062, c.y + 0.070, p.y)                                       # borda de trás da costeleta
    if ax < lip_w + 0.004 and p.z > lip_top - 0.002:                                      # bigode: do lábio até a base do nariz
        d *= 1.0 - sstep(nose.z - 0.008, nose.z - 0.005, p.z)
    return 0.8 * d
on_jaw = lambda p: p.z < lip_bot - 0.004 and abs(p.x - c.x) < 0.05
RB = [r for r in HR.sample(body, lambda p: lip_bot - 0.085 < p.z < c.z and p.y < c.y + 0.085 and abs(p.x - c.x) < 0.09, 520000, seed=12) if _rnd.random() < 0.5 * dens(r[0])]   # rala: a pele aparece entre os fios   # borda definida pela raiz, não pelo triângulo
HB = HR.hair_mat("BarbaRaio", 0.98, 0.04, rough=0.42, random_color=0.12)
def blen(p):
    p = Vector(p)
    if p.z > lip_top - 0.002 and abs(p.x - c.x) < lip_w + 0.004: return _rnd.uniform(0.0025, 0.0038)   # bigode
    if p.z < lip_bot - 0.010: return _rnd.uniform(0.0030, 0.0045)                                     # queixo um pouco mais cheio
    return _rnd.uniform(0.0022, 0.0034)                                                               # bochechas
def bcomb(p, n):
    p = Vector(p); sx = 1.0 if p.x > c.x else -1.0
    if p.z > lip_top - 0.002 and abs(p.x - c.x) < lip_w + 0.004: return tang(Vector((sx * 0.8, -0.1, -0.6)), n)   # bigode para os lados, longe do lábio
    return tang(Vector((sx * 0.35, -0.1, -1.0)), n)
for part, sel, bone in (("Barba", lambda p: on_jaw(Vector(p)), "jaw"), ("BarbaRosto", lambda p: not on_jaw(Vector(p)), "head")):
    Rp = [r for r in RB if sel(r[0])]
    Sb = HR.grow(Rp, blen, bcomb, npts=5, lift=0.5, noise=0.5, clumps=0, clump=0.0, frizz=0.45)        # fio crespo e curto
    nadj = to_surface(Sb, SURF)
    n0 = len(Sb); Sb = [st for st in Sb if min(lipd(q) for q in st) > 0.0010]                          # nenhum fio encosta no lábio
    print("barba", part, "fios", len(Sb), "(removidos por chegar no lábio:", n0 - len(Sb), ") raízes ajustadas", nadj)
    HR.make_curves("Raio_" + part, Sb, HB, 0.000075, arm, bone)
    S_LIPCHK = globals().setdefault('S_LIPCHK', []); S_LIPCHK += Sb

# sombra da barba na pele (os folículos escurecem a pele embaixo dos fios — sem isso a barba parece colada)
import numpy as np
V, _, _, _ = HR._rest_mesh(body)
at = body.data.attributes.new("barba", 'FLOAT', 'POINT')
at.data.foreach_set('value', [max(0.55 * dens(v) * sstep(0.0035, 0.0065, lipd(v)), WSC[i] * (0.45 + 0.5 * fade(v))) for i, v in enumerate(V)])   # + couro cabeludo escurecido sob o crespo/degradê   # sombra da barba não vaza para o lábio (malha base é grossa)
sm = body.material_slots[0].material; nt = sm.node_tree; pr = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
lk = pr.inputs['Base Color'].links[0]
an = nt.nodes.new('ShaderNodeAttribute'); an.attribute_name = 'barba'
mf = nt.nodes.new('ShaderNodeMath'); mf.operation = 'MULTIPLY'; mf.inputs[1].default_value = 0.55; nt.links.new(an.outputs['Fac'], mf.inputs[0])
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[7].default_value = (0.22, 0.19, 0.17, 1)
nt.links.new(mf.outputs[0], mx.inputs['Factor']); nt.links.new(lk.from_socket, mx.inputs[6]); nt.links.new(mx.outputs[2], pr.inputs['Base Color'])

# ---------------- unhas e digitais (as 10 pontas dos dedos), por máscaras calculadas nos ossos da falange distal
Vr, Nr, _, _ = HR._rest_mesh(body)
MA = arm.matrix_world; nV = len(Vr)
unha = np.zeros(nV); polpa = np.zeros(nV); fp = np.zeros((nV, 3)); borda = np.zeros(nV)
Vv = np.array(Vr)
for sd in ('L', 'R'):
    for f in range(1, 6):
        bn = arm.data.bones['finger%d-3.%s' % (f, sd)]
        h = MA @ bn.head_local; t = MA @ bn.tail_local; Y = (t - h); Lb = Y.length; Y = Y / Lb
        Zp = (MA.to_3x3() @ bn.matrix_local.to_3x3().col[2]).normalized()          # lado da palma (o dedo dobra para +Z)
        Zp = (Zp - Y * Zp.dot(Y)).normalized(); Xs = Y.cross(Zp)
        rel = Vv - np.array(h); u = rel @ np.array(Y) / Lb
        rad = rel - np.outer(rel @ np.array(Y), np.array(Y)); rl = np.linalg.norm(rad, axis=1) + 1e-9
        near = (u > -0.2) & (u < 1.6) & (rl < 0.016)
        if near.sum() < 10: continue
        r = np.median(rl[near & (u > 0.2) & (u < 0.8)])
        cz = (rad @ np.array(Zp)) / rl; cx = (rad @ np.array(Xs)) / rl
        def ss(e0, e1, x): t_ = np.clip((x - e0) / (e1 - e0), 0, 1); return t_ * t_ * (3 - 2 * t_)
        # unha: dorso (oposto à palma), metade distal da falange, largura ~70% do dedo
        nm = near * ss(0.22, 0.34, u) * (1 - ss(1.02, 1.10, u)) * ss(0.35, 0.55, -cz) * (1 - ss(0.55, 0.75, np.abs(cx)))
        unha = np.maximum(unha, nm)
        borda = np.maximum(borda, near * ss(0.90, 1.0, u) * (nm > 0.3))
        # polpa: lado da palma, digitais em anéis/arcos em volta do centro da polpa
        pm = near * ss(0.05, 0.25, u) * (1 - ss(1.05, 1.25, u)) * ss(0.0, 0.35, cz)
        sel = pm > polpa
        cen = np.array(h + Y * (Lb * 0.62) + Zp * r)
        loc_ = np.stack([(Vv - cen) @ np.array(Xs), (Vv - cen) @ np.array(Y) * 0.62, (Vv - cen) @ np.array(Zp) * 0.5], 1)   # laço alongado, não alvo
        fp[sel] = loc_[sel]; polpa = np.maximum(polpa, pm)
for nm_, arr in (('unha', unha), ('polpa', polpa), ('unha_borda', borda)):
    a_ = body.data.attributes.new(nm_, 'FLOAT', 'POINT'); a_.data.foreach_set('value', arr.astype(np.float32))
a_ = body.data.attributes.new('digital', 'FLOAT_VECTOR', 'POINT'); a_.data.foreach_set('vector', fp.astype(np.float32).ravel())
print('UNHA vértices', int((unha > 0.5).sum()), ' POLPA vértices', int((polpa > 0.5).sum()))
# shader: unha rosada translúcida com borda livre esbranquiçada, brilho próprio; digitais em relevo na polpa
pr = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); A_ = lambda n_, k='Fac': (lambda a: (setattr(a, 'attribute_name', n_), a.outputs[k])[1])(nt.nodes.new('ShaderNodeAttribute'))
lk = pr.inputs['Base Color'].links[0].from_socket
mxn = nt.nodes.new('ShaderNodeMix'); mxn.data_type = 'RGBA'; mxn.inputs[7].default_value = (0.78, 0.55, 0.50, 1)
nt.links.new(A_('unha'), mxn.inputs['Factor']); nt.links.new(lk, mxn.inputs[6])
mxb = nt.nodes.new('ShaderNodeMix'); mxb.data_type = 'RGBA'; mxb.inputs[7].default_value = (0.92, 0.86, 0.80, 1)
nt.links.new(A_('unha_borda'), mxb.inputs['Factor']); nt.links.new(mxn.outputs[2], mxb.inputs[6]); nt.links.new(mxb.outputs[2], pr.inputs['Base Color'])
rl_ = pr.inputs['Roughness']; old = rl_.links[0].from_socket if rl_.is_linked else None
mr_ = nt.nodes.new('ShaderNodeMix'); mr_.data_type = 'FLOAT'; mr_.inputs[3].default_value = 0.16
nt.links.new(A_('unha'), mr_.inputs['Factor'])
if old: nt.links.new(old, mr_.inputs[2])
else: mr_.inputs[2].default_value = rl_.default_value
nt.links.new(mr_.outputs[0], rl_)
cw = pr.inputs['Coat Weight']; nt.links.new(A_('unha'), cw); pr.inputs['Coat Roughness'].default_value = 0.12
bp_ = next(n for n in nt.nodes if n.type == 'BUMP'); hl = bp_.inputs['Height'].links[0].from_socket
wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'RINGS'; wv.rings_direction = 'SPHERICAL'
wv.inputs['Scale'].default_value = 0.314 / 0.00047      # cristas a cada ~0,47 mm (digital real: 0,4–0,5 mm); wv.inputs['Distortion'].default_value = 3.5; wv.inputs['Detail'].default_value = 3.0
wv.inputs['Detail Scale'].default_value = 1.5
nt.links.new(A_('digital', 'Vector'), wv.inputs['Vector'])
m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; nt.links.new(wv.outputs['Fac'], m1.inputs[0]); nt.links.new(A_('polpa'), m1.inputs[1])
m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = 0.55; nt.links.new(m1.outputs[0], m2.inputs[0])
m3 = nt.nodes.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = 0.9; nt.links.new(A_('unha'), m3.inputs[0])
a1 = nt.nodes.new('ShaderNodeMath'); a1.operation = 'ADD'; nt.links.new(hl, a1.inputs[0]); nt.links.new(m2.outputs[0], a1.inputs[1])
a2 = nt.nodes.new('ShaderNodeMath'); a2.operation = 'ADD'; nt.links.new(a1.outputs[0], a2.inputs[0]); nt.links.new(m3.outputs[0], a2.inputs[1])
nt.links.new(a2.outputs[0], bp_.inputs['Height'])
# a placa da unha fica 0,3 mm acima da pele (relevo de verdade, visível de perfil)
ngu = bpy.data.node_groups.new('UnhaRelevo', 'GeometryNodeTree')
ngu.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ngu.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
G = ngu.nodes; gi_ = G.new('NodeGroupInput'); go_ = G.new('NodeGroupOutput'); sp_ = G.new('GeometryNodeSetPosition'); nr_ = G.new('GeometryNodeInputNormal')
na = G.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = 'unha'
sc2 = G.new('ShaderNodeVectorMath'); sc2.operation = 'SCALE'; ngu.links.new(nr_.outputs[0], sc2.inputs[0])
mm_ = G.new('ShaderNodeMath'); mm_.operation = 'MULTIPLY'; mm_.inputs[1].default_value = 0.0003 / body.matrix_world.to_scale()[0]
ngu.links.new(na.outputs['Attribute'], mm_.inputs[0]); ngu.links.new(mm_.outputs[0], sc2.inputs['Scale'])
ngu.links.new(gi_.outputs[0], sp_.inputs['Geometry']); ngu.links.new(sc2.outputs['Vector'], sp_.inputs['Offset']); ngu.links.new(sp_.outputs[0], go_.inputs[0])
gmu = body.modifiers.new('UnhaRelevo', 'NODES'); gmu.node_group = ngu
body.modifiers.move(body.modifiers.find('UnhaRelevo'), 0)

# fios presos à PELE (não ao osso): seguem expressão (boca abrindo, sobrancelha) e pose — Deform Curves on Surface
rp = body.data.attributes.new('rest_position', 'FLOAT_VECTOR', 'POINT')
Vrest, _, _, _ = HR._rest_mesh(body)          # forma real do personagem (shape keys do MPFB aplicadas), sem pose
rp.data.foreach_set('vector', np.array(Vrest, dtype=np.float32).ravel())
print('MW body identidade?', body.matrix_world == body.matrix_world.Identity(4), ' arm', tuple(arm.location))
# GN no cabelo: desloca cada fio pelo deslocamento da pele (pose + expressão + subdivisão) no ponto mais próximo da raiz, achado na pele em repouso
ngd = bpy.data.node_groups.new('FiosNaPele', 'GeometryNodeTree')
ngd.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ngd.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
G2 = ngd.nodes; Lk = ngd.links.new
gi2 = G2.new('NodeGroupInput'); go2 = G2.new('NodeGroupOutput')
oi = G2.new('GeometryNodeObjectInfo'); oi.transform_space = 'RELATIVE'; oi.inputs['Object'].default_value = body
pos2 = G2.new('GeometryNodeInputPosition'); rest = G2.new('GeometryNodeInputNamedAttribute'); rest.data_type = 'FLOAT_VECTOR'; rest.inputs['Name'].default_value = 'rest_position'
sub = G2.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; Lk(pos2.outputs[0], sub.inputs[0]); Lk(rest.outputs['Attribute'], sub.inputs[1])
st = G2.new('GeometryNodeStoreNamedAttribute'); st.data_type = 'FLOAT_VECTOR'; st.inputs['Name'].default_value = 'desloc'
Lk(oi.outputs['Geometry'], st.inputs['Geometry']); Lk(sub.outputs[0], st.inputs['Value'])
spr = G2.new('GeometryNodeSetPosition'); rest2 = G2.new('GeometryNodeInputNamedAttribute'); rest2.data_type = 'FLOAT_VECTOR'; rest2.inputs['Name'].default_value = 'rest_position'
Lk(st.outputs['Geometry'], spr.inputs['Geometry']); Lk(rest2.outputs['Attribute'], spr.inputs['Position'])
dsp = G2.new('GeometryNodeInputNamedAttribute'); dsp.data_type = 'FLOAT_VECTOR'; dsp.inputs['Name'].default_value = 'desloc'
sns = G2.new('GeometryNodeSampleNearestSurface'); sns.data_type = 'FLOAT_VECTOR'
Lk(spr.outputs['Geometry'], sns.inputs['Mesh']); Lk(dsp.outputs['Attribute'], sns.inputs['Value'])
root = G2.new('GeometryNodeInputNamedAttribute'); root.data_type = 'FLOAT_VECTOR'; root.inputs['Name'].default_value = 'raiz'
Lk(root.outputs['Attribute'], sns.inputs['Sample Position'])
spc = G2.new('GeometryNodeSetPosition'); Lk(gi2.outputs[0], spc.inputs['Geometry']); Lk(sns.outputs['Value'], spc.inputs['Offset']); Lk(spc.outputs[0], go2.inputs[0])
for o in [o for o in bpy.data.objects if o.type == 'CURVES' and o.name.startswith('Raio_')]:
    mw = o.matrix_world.copy(); o.parent = body; o.parent_type = 'OBJECT'; o.matrix_parent_inverse.identity(); o.matrix_world = mw
    hcv = o.data; npc = len(hcv.points) // len(hcv.curves)
    P_ = np.zeros(len(hcv.points) * 3); hcv.attributes['position'].data.foreach_get('vector', P_); P_ = P_.reshape(-1, 3)
    R_ = np.repeat(P_[::npc], npc, axis=0)              # raiz de cada fio, repetida em todos os pontos do fio (espaço local do cabelo)
    ra = hcv.attributes.new('raiz', 'FLOAT_VECTOR', 'POINT'); ra.data.foreach_set('vector', R_.astype(np.float32).ravel())
    md = o.modifiers.new('FiosNaPele', 'NODES'); md.node_group = ngd
    print('FIOS presos na pele:', o.name, len(hcv.curves), 'fios; mw identidade?', o.matrix_world == o.matrix_world.Identity(4))

# pose base relaxada (nunca a pose-T dura do MPFB)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="POSE")
D.relaxed_hands(arm); D.pose_arms(arm)
bpy.ops.object.mode_set(mode="OBJECT")

# sola do tênis apoiada no chão (z = 0): o MPFB põe o pé descalço em 0 e a sola fica abaixo
bpy.context.view_layer.update(); dg_ = bpy.context.evaluated_depsgraph_get()
zmin = 9.0
for o in new:
    if o.type == 'MESH' and 'shoes' in o.name.lower():
        e = o.evaluated_get(dg_); m_ = e.to_mesh(); zmin = min(zmin, min((o.matrix_world @ v.co).z for v in m_.vertices)); e.to_mesh_clear()
if zmin < 8: arm.location.z += -zmin + 0.0003; print('SOLA ajustada', round(-zmin * 1000, 1), 'mm')

# expressões salvas como propriedades do arquivo (reaplicar com set_expr no render)
import json
bpy.context.scene["raio_expr"] = json.dumps({k: EXPR[k] for k in ("neutral", "dor", "alivio")})
bpy.context.scene["raio_pose"] = json.dumps({k: g['POSE'][k] for k in ("neutral", "dor", "alivio")})
# info
fingers = [b.name for b in arm.data.bones if b.name.startswith("finger")]
print("DEDOS no rig:", len(fingers), sorted(fingers)[:6], '...')
print("SHAPE KEYS de expressão:", len([k for k in body.data.shape_keys.key_blocks if k.name.startswith('!ex-')]))
print('FIOS DE BARBA a menos de 1 mm do lábio:', sum(1 for st in S_LIPCHK if min(lipd(q) for q in st) <= 0.0010))
print('FACE c', tuple(round(x,3) for x in c), 'lip', round(lip.z,3), 'nose', round(nose.z,3))
print("ALTURA", round(body.dimensions.z, 3))
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUTBLEND, compress=True)
print("SALVO", OUTBLEND)
