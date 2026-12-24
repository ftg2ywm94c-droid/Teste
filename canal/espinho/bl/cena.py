# Espinho de limoeiro: reaproveita o dedo (mão MPFB) e o bloco da pele em corte da farpa (aprovados),
# troca o objeto-herói por um espinho modelado (haste cônica curva, sulcos, ponta destacável com fratura fibrosa),
# tira gordura/pus/pinça, põe um capilar ao lado do canal. Unidade: cm. Mundo A (dedo) na origem; mundo B (corte) em BX.
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'cena_farpa_base.py')).read()
_src = _src.replace("Z_DE = 0.85; Z_FAT = 1.3", "Z_DE = 1.7; Z_FAT = 2.2")      # só epiderme e derme no quadro (sem gordura)
exec(_src)

def hideo(o, h=True):
    if o is None: return
    o.hide_render = h; o.hide_viewport = h
    for c in o.children: hideo(c, h)
for n in ['splinter', 'splinterB', 'splinterOut', 'pus', 'board', 'tweezers', 'minicap', 'minispl', 'septa', 'vbig', 'vbigL', 'rbcs']:
    hideo(bpy.data.objects.get(n))
for o in list(bpy.data.objects):
    if o.name.startswith(('caps', 'flake', 'tw')): hideo(o)
for c in CELLS: hideo(c)

# ---------------------------------------------------------------- fundo limpo de laboratório
w = sc.world; wn = w.node_tree; wn.nodes.clear()
wo = wn.nodes.new('ShaderNodeOutputWorld'); bg = wn.nodes.new('ShaderNodeBackground'); grd = wn.nodes.new('ShaderNodeTexGradient')
tc = wn.nodes.new('ShaderNodeTexCoord'); mp = wn.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, math.radians(90), 0)
wn.links.new(tc.outputs['Generated'], mp.inputs[0]); wn.links.new(mp.outputs[0], grd.inputs[0])
wr = wn.nodes.new('ShaderNodeValToRGB'); wr.color_ramp.elements[0].color = (*L3((0.70, 0.74, 0.78)), 1); wr.color_ramp.elements[1].color = (*L3((0.90, 0.92, 0.93)), 1)
wn.links.new(grd.outputs['Fac'], wr.inputs[0]); wn.links.new(wr.outputs[0], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.9
wn.links.new(bg.outputs[0], wo.inputs[0])

# ---------------------------------------------------------------- materiais do espinho
def thorn_mat():
    m, nt, out = node_mat('thorn')
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'u'           # 0 = ponta, 1 = base
    gv = nt.nodes.new('ShaderNodeAttribute'); gv.attribute_name = 'groove'      # 1 = fundo do sulco
    col = ramp(nt, at.outputs['Fac'], [(0.0, (0.38, 0.26, 0.14)), (0.10, (0.50, 0.40, 0.20)), (0.22, (0.55, 0.52, 0.26)), (0.55, (0.47, 0.55, 0.24)), (1.0, (0.36, 0.48, 0.20))])
    n1 = noise(nt, 60, 8, 0.6); n2 = noise(nt, 9, 4, 0.5)
    mps = nt.nodes.new('ShaderNodeMapping'); mps.inputs['Scale'].default_value = (90, 90, 2.5); nt.links.new(texco(nt), mps.inputs[0])
    ns = nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1.0; ns.inputs['Detail'].default_value = 6; nt.links.new(mps.outputs[0], ns.inputs['Vector'])
    c2 = mixc(nt, math_(nt, 'MULTIPLY', gv.outputs['Fac'], 0.6), col.outputs['Color'], (0.20, 0.22, 0.09))
    c2b = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', ns.outputs['Fac'], 0.45), 0.9), c2, (0.70, 0.66, 0.40))   # estrias de fibra ao longo do eixo
    c3 = mixc(nt, math_(nt, 'MULTIPLY', n2.outputs['Fac'], 0.25), c2b, (0.62, 0.58, 0.36))
    b = P(nt, **{'Roughness': 0.45, 'Coat Weight': 0.12, 'Coat Roughness': 0.3, 'Subsurface Weight': 0.15, 'Subsurface Radius': (0.6, 0.9, 0.3), 'Subsurface Scale': 0.02})
    nt.links.new(c3, b.inputs['Base Color'])
    rr = math_(nt, 'ADD', 0.30, math_(nt, 'MULTIPLY', at.outputs['Fac'], 0.30)); nt.links.new(rr, b.inputs['Roughness'])    # ponta mais lisa e dura
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(texco(nt), sep.inputs[0])
    st = math_(nt, 'MULTIPLY', n1.outputs['Fac'], 1.0)
    bb = bump(nt, math_(nt, 'ADD', st, ns.outputs['Fac']), 0.35, 0.002); nt.links.new(bb.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0])
def frac_mat():
    m, nt, out = node_mat('thorn_frac')
    co = texco(nt); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 40); nt.links.new(co, mp.inputs[0])
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 60; wv.inputs['Distortion'].default_value = 4; wv.inputs['Detail'].default_value = 6
    nt.links.new(mp.outputs[0], wv.inputs['Vector'])
    col = ramp(nt, wv.outputs['Fac'], [(0.0, (0.74, 0.70, 0.48)), (0.5, (0.88, 0.85, 0.64)), (1.0, (0.80, 0.80, 0.55))])
    b = P(nt, **{'Roughness': 0.75, 'Sheen Weight': 0.3})
    nt.links.new(col.outputs['Color'], b.inputs['Base Color'])
    bb = bump(nt, wv.outputs['Fac'], 0.6, 0.004); nt.links.new(bb.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0])
def bark_mat():
    m, nt, out = node_mat('twig')
    n1 = noise(nt, 14, 8, 0.6); col = ramp(nt, n1.outputs['Fac'], [(0.3, (0.30, 0.40, 0.16)), (0.7, (0.44, 0.50, 0.24))])
    b = P(nt, **{'Roughness': 0.75, 'Coat Weight': 0.0}); nt.links.new(col.outputs['Color'], b.inputs['Base Color'])
    bb = bump(nt, n1.outputs['Fac'], 0.3, 0.01); nt.links.new(bb.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
thorn_mat(); frac_mat(); bark_mat()

# ---------------------------------------------------------------- espinho: eixo local +Z da ponta (z=0) até a base (z=TL)
TL = 1.5; TRB = 0.115; TZF = 0.40          # comprimento, raio na base, altura da fratura (tamanho do fragmento)
NR = 6                                     # sulcos longitudinais
def t_r(z):
    u = max(z, 0.0) / TL; return TRB * (u ** 0.8) + 0.0015
def t_off(z):                              # curvatura leve
    u = z / TL; return Vector((0.10 * u * u, 0.0, 0.0))
def t_rad(th, z):
    u = z / TL; amp = 0.15 * min(1.0, max(0.0, (u - 0.05) / 0.25))          # ponta lisa, sulcos aparecem depois
    g = 0.5 - 0.5 * math.cos(NR * th)                                        # 1 = crista
    return t_r(z) * (1.0 - amp + amp * 2.0 * (g ** 0.6) * 0.5 + amp * 0.5), 1.0 - g
FR = random.Random(5)
_fj = [(FR.uniform(0, 6.28), FR.uniform(0.002, 0.005), FR.randint(5, 13)) for _ in range(4)]
def frac_h(th, rho):
    """Superfície de fratura: plano inclinado + lascas fibrosas (rho 0..1 do raio)."""
    h = TZF + 0.018 * math.cos(th) * rho
    for ph, a, k in _fj: h += a * math.sin(k * th + ph) * (0.4 + rho)
    h += 0.004 * math.sin(th * 23 + 1.3) * rho ** 2
    return h
def thorn_part(name, z0, z1, cap_lo, cap_hi, gap=0.0):
    """Anel de seções de z0 a z1; cap_lo/cap_hi: 'tip' (fecha em ponta), 'frac' (face de fratura), 'flat' (base)."""
    nth = 48; nz = 70; V = []; F = []; U = []; G = []; MI = []
    zs = list(np.linspace(z0, z1, nz))
    for j, z in enumerate(zs):
        for i in range(nth):
            th = 2 * math.pi * i / nth; zz = z
            if cap_lo == 'frac': zz = max(z, frac_h(th, 1.0) + gap) if j else frac_h(th, 1.0) + gap
            if cap_hi == 'frac': zz = min(z, frac_h(th, 1.0) - gap) if j < nz - 1 else frac_h(th, 1.0) - gap
            r, gr = t_rad(th, zz); o = t_off(zz)
            V.append((o.x + r * math.cos(th), o.y + r * math.sin(th), zz)); U.append(zz / TL); G.append(gr)
    for j in range(nz - 1):
        for i in range(nth):
            a = j * nth + i; b = j * nth + (i + 1) % nth; F.append((a, b, b + nth, a + nth)); MI.append(0)
    def cap(j, kind, top):
        base = j * nth; zc = zs[j]
        if kind in ('tip', 'flat'):
            o = t_off(zc); c = len(V); V.append((o.x, o.y, zc - (0.0 if kind == 'flat' else 0.0))); U.append(zc / TL); G.append(0.0)
            for i in range(nth):
                a = base + i; b = base + (i + 1) % nth; F.append((a, c, b) if not top else (b, c, a)); MI.append(0)
            return
        # fratura: discos concêntricos com a altura frac_h e fibras levantadas
        rings = 6; prev = [base + i for i in range(nth)]
        for k in range(1, rings + 1):
            rho = 1.0 - k / rings; cur = []
            for i in range(nth):
                th = 2 * math.pi * i / nth
                fib = 0.005 * (math.modf(abs(math.sin(i * 12.9898 + k * 78.233)) * 43758.5453)[0] ** 3)   # fibras: mesmo relevo nas duas faces (encaixam sem se cruzar)
                zz = frac_h(th, rho) - fib + (gap if not top else -gap)
                r, _ = t_rad(th, zz); o = t_off(zz)
                if k == rings: cur.append(None); continue
                V.append((o.x + r * rho * math.cos(th), o.y + r * rho * math.sin(th), zz)); U.append(zz / TL); G.append(0.0); cur.append(len(V) - 1)
            if k == rings:
                o = t_off(TZF); c = len(V); V.append((o.x, o.y, frac_h(0, 0) + (gap if not top else -gap))); U.append(TZF / TL); G.append(0.0)
                for i in range(nth):
                    a = prev[i]; b = prev[(i + 1) % nth]; F.append((a, b, c) if not top else (b, a, c)); MI.append(1)
            else:
                for i in range(nth):
                    a = prev[i]; b = prev[(i + 1) % nth]; c2 = cur[(i + 1) % nth]; d = cur[i]
                    F.append((a, b, c2, d) if not top else (b, a, d, c2)); MI.append(1)
                prev = cur
    cap(0, cap_lo, False); cap(nz - 1, cap_hi, True)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    bm_ = bmesh.new(); bm_.from_mesh(me); bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces); bm_.to_mesh(me); bm_.free()
    me.materials.append(matget('thorn')); me.materials.append(matget('thorn_frac'))
    for p, mi in zip(me.polygons, MI): p.material_index = mi; p.use_smooth = (mi == 0)
    me.attributes.new('u', 'FLOAT', 'POINT').data.foreach_set('value', U)
    me.attributes.new('groove', 'FLOAT', 'POINT').data.foreach_set('value', G)
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob); return ob
GAP = 0.0012
THORN_TIP = thorn_part('thorn_tip', 0.0, TZF + 0.06, 'tip', 'frac', GAP)          # fragmento (ponta)
THORN_SHAFT = thorn_part('thorn_shaft', TZF - 0.06, TL, 'frac', 'flat', GAP)       # parte que sai com o galho
# o anel de cima do fragmento / de baixo da haste segue frac_h; vértices além da fratura não existem (z clamp acima)
# galhinho: cilindro com casca, passando pela base do espinho e saindo do quadro
def twig_mesh():
    V = []; F = []; n = 24; P_ = [Vector((x, 0.0, TL + 0.12 + 0.02 * x * x)) for x in np.linspace(-6, 3, 40)]
    for p in P_:
        for k in range(n):
            th = 2 * math.pi * k / n; r = 0.2 * (1 + 0.04 * math.sin(p.x * 3 + k))
            V.append((p.x, r * math.cos(th), p.z + r * math.sin(th)))
    for i in range(len(P_) - 1):
        for k in range(n): a = i * n + k; b = i * n + (k + 1) % n; F.append((a, b, b + n, a + n))
    return mesh_obj('twig', V, F, 'twig')
THORN_FULL = thorn_part('thorn_full', 0.0, TL, 'tip', 'flat')                        # inteiro, antes de quebrar
TWIG = twig_mesh()
THORN = bpy.data.objects.new('THORN', None); COL.objects.link(THORN)        # pivô: ponta do espinho na origem
for o in (THORN_TIP, THORN_SHAFT, TWIG, THORN_FULL): o.parent = THORN

# covinha em cone no dedo (o espinho empurra de baixo para cima)
T_AT = Vector((ENTRY.x, -0.2, ENTRY.z))      # ponto mais baixo da polpa nessa fatia (o cone aparece no contorno)
skc = FINGER.shape_key_add(name='cone')
for i, v in enumerate(FINGER.data.vertices):
    dd = (Vector((v.co.x, v.co.y, 0)) - Vector((T_AT.x, T_AT.y, 0))).length
    if dd < 0.36 and v.co.z < T_AT.z + 0.25: skc.data[i].co = Vector(v.co) + Vector((0, 0, 0.15 * max(0.0, 1 - dd / 0.36) ** 1.6))
CONE_D = 0.15

# ---------------------------------------------------------------- corte (mundo B): fragmento no canal, capilar ao lado
FRAG = thorn_part('frag_b', 0.0, TZF + 0.06, 'tip', 'frac', GAP)            # cópia do fragmento para o corte
FRAG.rotation_mode = 'QUATERNION'
A_F = math.radians(14)                                                       # inclinação do canal (a partir da vertical)
D_F = Vector((math.sin(A_F), 0.0, -math.cos(A_F)))                           # para dentro
Y_F = -0.05                                                                  # metade do fragmento à frente do plano do corte
def place_frag(top_depth):
    """top_depth: profundidade (cm) da face de fratura; a ponta aponta para dentro ao longo de D_F."""
    top = Vector((0.0, Y_F, -top_depth)); tip = top + D_F * TZF
    FRAG.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(-D_F); FRAG.location = BX + tip
    return top, tip
F_TOP0, F_TIP0 = place_frag(0.42)
# canal: fresta escura do ponto de entrada até o fragmento (tecido aberto pelo espinho)
simple('canal', (0.70, 0.30, 0.28), 0.4, 0.5, (1, 0.3, 0.2), 0.3, 0.004)
CANAL = tube('canal', [Vector((BX.x + F_TOP0.x - D_F.x * (0.42 - d), BX.y - 0.004, BX.z - d)) for d in np.linspace(0.0, 0.42, 14)],
             [0.006 + 0.014 * (d / 0.42) for d in np.linspace(0.0, 0.42, 14)], 'canal', 12, ymin=-0.006)
# capilar ao lado do canal (dilata na inflamação): parede translúcida + sangue
CAPX = 0.36
def capillary(scale=1.0):
    path = [(BX.x + CAPX + 0.05 * math.sin(z * 4), BX.y + 0.0, BX.z + z) for z in np.linspace(-1.5, -0.22, 40)]
    path += [(BX.x + CAPX + 0.12 * (1 - math.cos(a)), BX.y, BX.z - 0.22 + 0.06 * math.sin(a)) for a in np.linspace(0.2, math.pi - 0.2, 12)]
    path += [(BX.x + CAPX + 0.24 + 0.05 * math.sin(z * 4 + 1), BX.y, BX.z + z) for z in np.linspace(-0.22, -1.5, 40)]
    return path
CAPW = tube('capw', capillary(), 0.045, 'vessel', 18, ymin=-0.03)
CAPB = tube('capb', capillary(), 0.036, 'blood', 18, ymin=-0.031)
print('ESPINHO OK', len(THORN_TIP.data.vertices), len(THORN_SHAFT.data.vertices), 'frag top', tuple(round(c, 3) for c in F_TOP0))
