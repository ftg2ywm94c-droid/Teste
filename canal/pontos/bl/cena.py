# Pontos: bloco de pele em corte transversal (camada córnea, epiderme, derme, gordura) com um corte aberto em V no meio.
# Agulha curva de aço, fio azul de nylon, coágulo, células de defesa, colágeno, vasos novos, pinça e tesoura.
# Um mundo só, centrado na origem. Plano do corte em y = 0 (a câmera olha de -y para +y); profundidade = -z.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
from mathutils import Vector
BX = Vector((0.0, 0.0, 0.0))
ENTRY = Vector((0.0, 0.0, 0.0))
exec(open(os.path.join(HERE, '_base.py')).read())       # ajudantes, pele, tecidos, célula, tubo, pinça (vindos da farpa)

# ================= MATERIAIS NOVOS =================
def grow_mat(name, col, rough, sss, sssr, coat, nscale=200, emit=None):
    """Material com máscara de crescimento: só aparece onde o atributo 'u' do tubo é menor que a propriedade 'grow' do objeto."""
    m, nt, out = node_mat(name)
    b = P(nt, **{'Base Color': (*L3(col), 1), 'Roughness': rough, 'Subsurface Weight': sss, 'Subsurface Radius': sssr, 'Subsurface Scale': 0.006, 'Coat Weight': coat, 'Coat Roughness': 0.12})
    bp = bump(nt, noise(nt, nscale, 5, 0.6, texco(nt)).outputs['Fac'], 0.25, 0.002); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    au = nt.nodes.new('ShaderNodeAttribute'); au.attribute_type = 'GEOMETRY'; au.attribute_name = 'u'
    ag = nt.nodes.new('ShaderNodeAttribute'); ag.attribute_type = 'OBJECT'; ag.attribute_name = 'grow'
    msk = math_(nt, 'LESS_THAN', au.outputs['Fac'], ag.outputs['Fac'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(msk, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0]); return m
# fio de nylon azul, monofilamento brilhante
m, nt, out = node_mat('thread')
b = P(nt, **{'Base Color': (*L3((0.1, 0.24, 0.72)), 1), 'Roughness': 0.18, 'Coat Weight': 0.9, 'Coat Roughness': 0.04, 'Specular IOR Level': 0.6, 'Subsurface Weight': 0.25, 'Subsurface Radius': (0.3, 0.5, 1.0), 'Subsurface Scale': 0.004})
nt.links.new(b.outputs[0], out.inputs[0])
# agulha: aço inox polido
m, nt, out = node_mat('needle')
b = P(nt, **{'Base Color': (*L3((0.86, 0.86, 0.88)), 1), 'Metallic': 1.0, 'Roughness': 0.13, 'Anisotropic': 0.5})
nt.links.new(b.outputs[0], out.inputs[0])
# coágulo: vermelho-escuro, úmido, granulado
m, nt, out = node_mat('clot'); co = texco(nt)
vgr = nt.nodes.new('ShaderNodeTexVoronoi'); vgr.inputs['Scale'].default_value = 60; nt.links.new(co, vgr.inputs['Vector'])
cgr = ramp(nt, vgr.outputs['Distance'], [(0.0, (0.3, 0.03, 0.04)), (0.35, (0.5, 0.07, 0.07)), (0.7, (0.42, 0.05, 0.05))])
b = P(nt, **{'Roughness': 0.22, 'Subsurface Weight': 0.5, 'Subsurface Radius': (1, 0.15, 0.1), 'Subsurface Scale': 0.01, 'Coat Weight': 0.6, 'Coat Roughness': 0.08})
nt.links.new(cgr.outputs['Color'], b.inputs['Base Color'])
bp = bump(nt, vgr.outputs['Distance'], 0.4, 0.01); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
simple('granule', (0.36, 0.04, 0.05), 0.3, 0.4, (1, 0.15, 0.1), 0.5, 0.005, 300)
# linha do corte (cicatriz): do vermelho-escuro do coágulo ao rosa-claro (valor SCAR)
m, nt, out = node_mat('seam')
sv = value(nt, 'SCAR', 0.0)
b = P(nt, **{'Roughness': 0.35, 'Subsurface Weight': 0.5, 'Subsurface Radius': (1, 0.3, 0.2), 'Subsurface Scale': 0.006, 'Coat Weight': 0.3})
nt.links.new(mixc(nt, sv, (0.42, 0.06, 0.07), (0.93, 0.66, 0.62)), b.inputs['Base Color']); nt.links.new(b.outputs[0], out.inputs[0])
grow_mat('collagen', (0.93, 0.7, 0.72), 0.35, 0.5, (1.0, 0.75, 0.7), 0.5)
grow_mat('sprout', (0.66, 0.08, 0.08), 0.25, 0.7, (1, 0.2, 0.15), 0.5)
simple('fibro', (0.95, 0.86, 0.84), 0.4, 0.5, (1, 0.8, 0.8), 0.2, 0.006, 150)

# ================= BLOCO DE PELE =================
XB, YB = 1.6, 1.6
Z_SC = 0.06; Z_EP = 0.17; Z_DE = 0.85; ZW = 0.38; G0 = 0.2       # córnea, epiderme, derme, fundo do corte em V, meia-abertura no topo
def zsurf(x, y): return 0.0035 * math.sin(x * 23 + 1.3 * math.sin(y * 9)) * math.sin(y * 19 + x * 3) + 0.0015 * math.sin(x * 61 + y * 47)
def junc(x, y): return -(Z_EP + 0.022 * (0.5 + 0.5 * math.cos(x * 2 * math.pi / 0.11) * math.cos(y * 2 * math.pi / 0.11 + 0.4)) ** 1.5)
def dbot(x, y): return -(Z_DE + 0.02 * math.sin(x * 7) + 0.01 * math.sin(x * 19 + 1))
def G(z):
    """Meia-abertura do corte em V na profundidade z (z <= 0)."""
    return G0 * max(0.0, min(1.0, 1.0 + min(z, 0.0) / ZW))
def kclose(ax, g):
    """Quanto a pele em |x| = ax acompanha a borda quando o corte fecha (1 na borda, 0 longe)."""
    if g <= 0: return 0.0
    return sstep(0.85, g, ax)
def deform(p, c):
    """Leva um ponto da pele aberta para a pele com fechamento c (0 aberto, 1 fechado)."""
    side = 1.0 if p.x >= 0 else -1.0; g = G(p.z); ax = abs(p.x)
    return Vector((p.x - side * c * g * kclose(ax, g), p.y, p.z))
ys = [0.0, 0.003, 0.008, 0.02, 0.04, 0.08, 0.15, 0.3, 0.6, 1.0, YB]
def grid_faces(ns, ny):
    F = []; off = ns * ny
    for j in range(ny - 1):
        for i in range(ns - 1):
            a = j * ns + i; F.append((a, a + 1, a + 1 + ns, a + ns)); F.append((off + a, off + a + ns, off + a + 1 + ns, off + a + 1))
    for i in range(ns - 1):
        F.append((off + i, off + i + 1, i + 1, i)); a = (ny - 1) * ns + i; F.append((a, a + 1, off + a + 1, off + a))
    for j in range(ny - 1):
        a = j * ns; F.append((a, a + ns, off + a + ns, off + a)); a = j * ns + ns - 1; F.append((off + a, off + a + ns, a + ns, a))
    return F
def half(name, side, ftop, fbot, mat, ns=300):
    """Metade do bloco (side = -1 esquerda, +1 direita) com a parede do corte em V; shape key 'close' fecha o corte."""
    V0 = []; V1 = []
    for f in (ftop, fbot):
        for y in ys:
            for s in np.linspace(0, 1, ns):
                s2 = s ** 0.7                                        # mais malha perto da borda do corte
                xg = side * (XB - s2 * (XB - G0)); z = f(xg, y); g = G(z)
                x0 = side * (XB - s2 * (XB - g)); z = f(x0, y)
                V0.append((x0, y, z)); V1.append((x0 - side * g * kclose(abs(x0), g), y, z))
    F = grid_faces(ns, len(ys))
    if side > 0: F = [tuple(reversed(f)) for f in F]
    ob = mesh_obj(name, V0, F, mat)
    ob.shape_key_add(name='base'); k = ob.shape_key_add(name='close'); k.slider_min = -0.5
    for i, v in enumerate(V1): k.data[i].co = v
    return ob
def full(name, ftop, fbot, mat, ns=281):
    V = []
    for f in (ftop, fbot):
        for y in ys:
            for x in np.linspace(-XB, XB, ns): V.append((x, y, f(x, y)))
    return mesh_obj(name, V, grid_faces(ns, len(ys)), mat)
tissue('corneum', [(0.0, (0.86, 0.72, 0.58)), (1.0, (0.95, 0.86, 0.74))], 0.0, -Z_SC, sss=0.2, sscale=0.004)
tissue('epid', [(0.0, (0.72, 0.46, 0.36)), (0.6, (0.86, 0.62, 0.5)), (1.0, (0.9, 0.7, 0.56))], -Z_SC, -Z_EP - 0.05, cells=True, sss=0.3, sscale=0.006)
tissue('derm', [(0.0, (0.84, 0.48, 0.46)), (0.6, (0.9, 0.56, 0.52)), (1.0, (0.94, 0.66, 0.6))], -Z_EP, -Z_DE, fiber=True, sss=0.45, sscale=0.01, redc=(0.0, 0.0, -0.2))
HALVES = []
for sd in (-1, 1):
    tag = 'L' if sd < 0 else 'R'
    c_ = half('corneum' + tag, sd, lambda x, y: zsurf(x, y), lambda x, y: -Z_SC + 0.3 * zsurf(x, y), 'corneum')
    c_.data.materials.append(bpy.data.materials['skin'])
    for f in c_.data.polygons:
        if f.normal.z > 0.5 and f.center.z > -0.02: f.material_index = 1
    e_ = half('epid' + tag, sd, lambda x, y: -Z_SC + 0.3 * zsurf(x, y) - 0.0004, junc, 'epid')
    d_ = half('dermU' + tag, sd, lambda x, y: junc(x, y) - 0.0004, lambda x, y: -ZW, 'derm')
    HALVES += [c_, e_, d_]
DERML = full('dermL', lambda x, y: -ZW - 0.0004, dbot, 'derm')
SEPTA = full('septa', lambda x, y: dbot(x, y) - 0.0004, lambda x, y: -2.3, 'septa', 141)
def set_close(c):
    for o in HALVES: o.data.shape_keys.key_blocks['close'].value = c
# linhas finas da camada córnea no plano do corte
for k in range(1, 4):
    zz = -Z_SC * k / 4
    for sd in (-1, 1):
        xs_ = np.linspace(sd * XB, sd * 0.2, 120)
        V = []; F = []
        for i, x in enumerate(xs_): V += [(x, -0.0004, zz + 0.0012 + 0.0015 * math.sin(x * 50 + k)), (x, -0.0004, zz - 0.0012 + 0.0015 * math.sin(x * 50 + k))]
        for i in range(len(xs_) - 1): F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        mesh_obj('lam%d%d' % (k, sd), V, F, 'epid')

# ================= TUBOS COM PARÂMETRO 'u' =================
def tube_geo(path, r, n=12):
    P_ = [Vector(p) for p in path]; V = []; F = []; U = []; m = len(P_)
    for i, p in enumerate(P_):
        t = (P_[min(i + 1, m - 1)] - P_[max(i - 1, 0)]); t = t.normalized() if t.length > 1e-9 else Vector((1, 0, 0))
        up = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((0, 0, 1))
        a = t.cross(up).normalized(); b2 = a.cross(t).normalized(); rad = r(i / max(1, m - 1)) if callable(r) else r
        for k in range(n):
            th = 2 * math.pi * k / n; V.append(p + a * rad * math.cos(th) + b2 * rad * math.sin(th)); U.append(i / max(1, m - 1))
    for i in range(m - 1):
        for k in range(n): a0 = i * n + k; a1 = i * n + (k + 1) % n; F.append((a0, a1, a1 + n, a0 + n))
    V.append(P_[0]); V.append(P_[-1]); U += [0.0, 1.0]; c0, c1 = len(V) - 2, len(V) - 1     # tampas
    for k in range(n): F.append((c0, (k + 1) % n, k)); F.append((c1, (m - 1) * n + k, (m - 1) * n + (k + 1) % n))
    return V, F, U
def tube_u(name, path, r, mat, n=12):
    V, F, U = tube_geo(path, r, n); ob = mesh_obj(name, V, F, mat)
    at = ob.data.attributes.new('u', 'FLOAT', 'POINT'); at.data.foreach_set('value', U); ob['grow'] = 1.0; return ob
def set_tube(ob, path, r, n=10):
    """Troca a malha do tubo (o fio muda de forma a cada quadro)."""
    V, F, U = tube_geo(path, r, n); me = bpy.data.meshes.new(ob.name + 'm'); me.from_pydata([tuple(v) for v in V], [], F); me.shade_smooth()
    me.materials.append(ob.data.materials[0]); old = ob.data; ob.data = me; bpy.data.meshes.remove(old)

# ================= VASOS =================
ZPL = -0.66
tube_u('plexus', [(x, 0.012, ZPL + 0.012 * math.sin(x * 4)) for x in np.linspace(-XB, XB, 80)], 0.026, 'vessel', 14)
VES = (0.62, -0.6)
tube('vbig', [(VES[0] + 0.01 * i, -0.05 + 0.05 * i, VES[1]) for i in range(6)], 0.11, 'vessel', 32, ymin=-0.03)
tube('vbigL', [(VES[0] + 0.01 * i, -0.05 + 0.05 * i, VES[1]) for i in range(6)], 0.092, 'blood', 32, ymin=-0.031)
rr2 = random.Random(8); rb = [(Vector((VES[0] + rr2.uniform(-0.055, 0.055), rr2.uniform(0.0, 0.01), VES[1] + rr2.uniform(-0.055, 0.055))), 0.018) for _ in range(12)]
sphere_cloud('rbcs', rb, 'rbc', flat=(1, 0.5, 1), ymin=None).location = (0, -0.004, 0)
for i in range(-14, 15):                               # capilares nas papilas
    x = i * 0.11
    if abs(x) < 0.25: continue
    pts_ = [(x - 0.01, 0.0, -0.17)] + [(x - 0.01 * math.cos(a), 0.0, -0.13 - 0.01 * (1 - math.sin(a))) for a in np.linspace(0, math.pi, 10)] + [(x + 0.01, 0.0, -0.17)]
    tube('cap%d' % (i + 14), [(p[0], 0.003, p[2]) for p in pts_], 0.005, 'vessel', 8, ymin=None)
# brotos de vasos novos (cena 6): saem do plexo e sobem até o reparo
SPROUTS = []
for k, (x0, x1, z1) in enumerate(((-0.42, -0.06, -0.3), (-0.22, -0.03, -0.18), (0.18, 0.04, -0.24), (0.4, 0.07, -0.33), (-0.05, 0.0, -0.1))):
    path = []
    for u in np.linspace(0, 1, 40):
        x = x0 + (x1 - x0) * (u ** 1.3) + 0.02 * math.sin(u * 7 + k); z = ZPL + (z1 - ZPL) * u + 0.03 * math.sin(u * math.pi) * (1 if k % 2 else -1)
        path.append((x, -0.004, z))
    s_ = tube_u('sprout%d' % k, path, lambda u: 0.016 - 0.007 * u, 'sprout', 10); s_['grow'] = 0.0; SPROUTS.append((s_, path))
BEADS = []
def _sphere(name, r, mat, seg=(14, 8)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=r)
    V = [v.co.copy() for v in bm.verts]; F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); return mesh_obj(name, V, F, mat)
for i in range(15):
    o = _sphere('bead%d' % i, 0.011, 'rbc'); o.scale = (1, 0.6, 1); o.hide_render = True; BEADS.append(o)

# ================= CORTE: COÁGULO, GRÂNULOS, LINHA =================
# coágulo no fundo do V, ao longo do corte (prisma em y), espremido quando as bordas fecham
V = []; F = []; zt = -0.07; zb = -ZW + 0.02
prof = [(-0.8 * G(zt), zt), (-0.8 * G(zb + 0.02), zb), (0.8 * G(zb + 0.02), zb), (0.8 * G(zt), zt)]
for y in (-0.004, YB): V += [(x, y, z) for x, z in prof]
F = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
CLOT = mesh_obj('clot', V, F, 'clot', smooth=False); CLOT.modifiers.new('sub', 'SUBSURF').levels = 2
GRAN = []
rg_ = random.Random(21)
for i in range(14):
    z = -0.05 - 0.31 * (i + rg_.random()) / 14; fx = rg_.uniform(-0.75, 0.75)
    o = _sphere('gran%d' % i, rg_.uniform(0.006, 0.012), 'granule', (10, 6)); o['fx'] = fx; o['z'] = z; GRAN.append(o)
# linha do corte no plano do corte e no topo da pele
SEAM = mesh_obj('seam', [(-0.006, -0.0015, 0.004), (0.006, -0.0015, 0.004), (0.004, -0.0015, -ZW), (-0.004, -0.0015, -ZW)], [(0, 1, 2, 3)], 'seam', smooth=False)
SEAMT = mesh_obj('seamtop', [(-0.006, -0.002, 0.0045), (0.006, -0.002, 0.0045), (0.006, YB, 0.0045), (-0.006, YB, 0.0045)], [(3, 2, 1, 0)], 'seam', smooth=False)
# epiderme nova que cobre a linha por cima (cena 7)
V = []; F = []
for y in (-0.0025, YB):
    V += [(-0.07, y, 0.003), (0.07, y, 0.003), (0.05, y, -Z_EP - 0.01), (-0.05, y, -Z_EP - 0.01)]
F = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
EPNEW = mesh_obj('epnew', V, F, 'epid', smooth=False); EPNEW.hide_render = True

# ================= CÉLULAS DE DEFESA E FIBROBLASTOS =================
CELLS = []
for k in range(12):
    c = make_cell('cell%02d' % k, 0.03 * random.Random(k).uniform(0.8, 1.15)); CELLS.append(c)
FIBROS = []
for k in range(6):
    c = make_cell('fib%02d' % k, 0.028); c.data.materials[0] = bpy.data.materials['fibro']; FIBROS.append(c)

# ================= COLÁGENO =================
FIBERS = []
rc_ = random.Random(5)
for k in range(12):
    z = -0.06 - 0.3 * (k + rc_.random()) / 12; ph = rc_.uniform(0, 6.28); amp = rc_.uniform(0.008, 0.016)
    x0, x1 = -0.2 - rc_.uniform(0, 0.06), 0.2 + rc_.uniform(0, 0.06)
    if k % 2: x0, x1 = x1, x0                                # metade nasce de cada lado
    path = [(x0 + (x1 - x0) * u, -0.008 - 0.003 * math.sin(u * 9 + ph), z + amp * math.sin(u * 22 + ph) + 0.02 * (u - 0.5) * (1 if k % 3 else -1)) for u in np.linspace(0, 1, 70)]
    f_ = tube_u('fiber%02d' % k, path, 0.0042, 'collagen', 8); f_['grow'] = 0.0; FIBERS.append((f_, z, x0))

# ================= AGULHA, FIO, NÓ =================
RN = 0.503; CN = Vector((0.0, 0.0, 0.053)); YT = -0.022     # círculo da agulha (passa por x = ±0,5 na superfície e desce até z = -0,45)
pts_ = [(RN * math.cos(th), 0.0, -RN * math.sin(th)) for th in np.linspace(0, math.pi, 90)]
NEEDLE = tube_u('needle', pts_, lambda u: 0.018 * min(1.0, 0.25 + u * 6) if u < 0.12 else 0.018, 'needle', 14)
NEEDLE.location = CN + Vector((0, YT, 0))
THREAD = tube_u('thread', [(0, YT, 0), (0.1, YT, 0)], 0.011, 'thread', 10)
KNOT = _sphere('knot', 0.03, 'thread'); KNOT.scale = (1.3, 0.9, 0.7)
TAILS = [tube_u('tail%d' % i, [(0, YT, 0), (0.1, YT, 0.1)], 0.011, 'thread', 10) for i in range(2)]
def circ(th):
    return Vector((CN.x + RN * math.cos(th), YT, CN.z + RN * math.sin(th)))
TH_IN = math.pi + math.asin(CN.z / RN); TH_OUT = 2 * math.pi - math.asin(CN.z / RN)     # entrada (esquerda) e saída (direita) na superfície

# ================= PINÇA E TESOURA (cena 8) =================
TWZ = bpy.data.objects.new('tweezers', None); COL.objects.link(TWZ)
for sd in (-1, 1):
    a_ = tweezer_arm('tw%d' % sd, sd); a_.parent = TWZ; a_.modifiers.new('bev', 'BEVEL').width = 0.015
TWZ.scale = (0.17, 0.17, 0.17); TWZ.location = (-2.5, -0.3, 1.5)
def blade(name, sd):
    V = []; F = []; n = 30
    for i in range(n + 1):
        u = i / n; x = 0.35 - 1.5 * u; w = 0.03 + 0.07 * u
        for (dy, dz) in ((-0.008, -w * (0.2 if sd > 0 else 1)), (0.008, -w * (0.2 if sd > 0 else 1)), (0.008, w * (1 if sd > 0 else 0.2)), (-0.008, w * (1 if sd > 0 else 0.2))):
            V.append((x, dy, dz))
    for i in range(n):
        for k in range(4): a0 = i * 4 + k; a1 = i * 4 + (k + 1) % 4; F.append((a0, a1, a1 + 4, a0 + 4))
    F.append((0, 1, 2, 3)); F.append((n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4))
    return mesh_obj(name, V, F, 'steel', smooth=False)
SCI = bpy.data.objects.new('scissors', None); COL.objects.link(SCI)
BLADES = []
for sd in (-1, 1):
    bl_ = blade('blade%d' % sd, sd); bl_.parent = SCI; BLADES.append(bl_)
SCI.location = (3, -0.3, 1.5)

# ================= LUZ, FUNDO, CÂMERA =================
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; wn = w.node_tree; bgn = wn.nodes['Background']
tcw = wn.nodes.new('ShaderNodeTexCoord'); sepw = wn.nodes.new('ShaderNodeSeparateXYZ'); wn.links.new(tcw.outputs['Generated'], sepw.inputs[0])
grw = wn.nodes.new('ShaderNodeValToRGB'); wn.links.new(sepw.outputs['Z'], grw.inputs[0])
ge = grw.color_ramp.elements; ge[0].position = 0.4; ge[0].color = (*L3((0.97, 0.93, 0.9)), 1); ge[1].position = 0.75; ge[1].color = (*L3((0.93, 0.96, 1.0)), 1)
wn.links.new(grw.outputs['Color'], bgn.inputs['Color']); bgn.inputs['Strength'].default_value = 1.7
def light(kind, name, loc, energy, size, color, target):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size
    ob = bpy.data.objects.new(name, ld); COL.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return ob
BKEY = light('AREA', 'bkey', (-2.5, -3.0, 3.6), 1000, 2.5, (1.0, 0.93, 0.84), (0, 0, -0.3))
BFILL = light('AREA', 'bfill', (2.2, -4.0, -1.2), 480, 3, (0.95, 0.95, 1.0), (0, 0, -0.4))
BRIM = light('AREA', 'brim', (0.6, 1.8, 2.4), 420, 2, (1.0, 0.95, 0.9), (0, 0, -0.1))
BTOP = light('AREA', 'btop', (0.0, -1.0, 3.2), 260, 3, (1.0, 0.97, 0.92), (0, 0, 0))
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(CAM); sc.camera = CAM
CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 24; CAM.data.clip_start = 0.01; CAM.data.clip_end = 300; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 4.0
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SPP', 16)); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 12
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
RES = os.environ.get('RES', '540x960').split('x'); sc.render.resolution_x, sc.render.resolution_y = int(RES[0]), int(RES[1]); sc.render.resolution_percentage = 100
sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 4))
print('CENA OK')
