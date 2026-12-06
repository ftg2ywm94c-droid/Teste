# Abelha operária (Apis mellifera), aparelho do ferrão e pele do antebraço em corte. Unidade: centímetro.
# Eixos Blender: abelha ao longo de +X (cabeça), Z para cima. Ponto da picada na origem da pele.
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix
OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
COL = bpy.context.scene.collection
R = random.Random(7)
def mat(n): return bpy.data.materials.get(n) or bpy.data.materials.new(n)
def mesh_obj(name, V, F, m, cols=None, uvs=None, parent=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); me.update()
    if smooth: me.shade_smooth()
    if cols is not None:
        ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); d = []
        for p in me.polygons:
            for li in p.loop_indices: d.append(cols[me.loops[li].vertex_index])
        for i, c in enumerate(d): ca.data[i].color = (c[0], c[1], c[2], 1)
    if uvs is not None:
        uv = me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            for li in p.loop_indices: uv.data[li].uv = uvs[me.loops[li].vertex_index]
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob); me.materials.append(mat(m))
    if parent: ob.parent = parent
    return ob
def empty(name, loc, parent=None):
    ob = bpy.data.objects.new(name, None); COL.objects.link(ob); ob.location = loc
    if parent: ob.parent = parent
    return ob
def srgb(h): h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c]
def mix(a, b, k): return [a[i] + (b[i] - a[i]) * k for i in range(3)]
def tube(name, path, rad, m, n=24, colf=None, parent=None, cap=True, origin=(0, 0, 0)):
    """path: lista de centros; rad: lista de (ry, rz) ou r; seção elíptica orientada pela tangente."""
    P = [Vector(p) for p in path]; V = []; C = []; UV = []; F = []
    up0 = Vector((0, 0, 1))
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        up = up0 if abs(t.dot(up0)) < 0.95 else Vector((0, 1, 0))
        a = t.cross(up).normalized(); b = a.cross(t).normalized()
        r = rad[i]; ra, rb = (r, r) if not isinstance(r, (tuple, list)) else r
        for k in range(n):
            th = 2 * math.pi * k / n; q = p + a * (ra * math.cos(th)) + b * (rb * math.sin(th))
            V.append(q - Vector(origin)); UV.append((k / n, i / (len(P) - 1)))
            C.append(colf(i / (len(P) - 1), th, q) if colf else (1, 1, 1))
    for i in range(len(P) - 1):
        for k in range(n):
            a0 = i * n + k; a1 = i * n + (k + 1) % n; F.append((a0, a1, a1 + n, a0 + n))
    if cap:
        for e, rng_ in ((0, range(n)), (len(P) - 1, range(n - 1, -1, -1))):
            V.append(P[e] - Vector(origin)); UV.append((0.5, e / (len(P) - 1))); C.append(C[e * n]); ci = len(V) - 1
            for k in range(n):
                a0 = e * n + k; a1 = e * n + (k + 1) % n
                F.append((a0, a1, ci) if e == len(P) - 1 else (a1, a0, ci))
    return mesh_obj(name, V, F, m, C if colf else None, UV, parent)
def ellip(name, c, r, m, rot=(0, 0, 0), n=24, col=None, parent=None, origin=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n // 2 + 2, radius=1)
    M = Matrix.Translation(Vector(c) - Vector(origin)) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Diagonal((r[0], r[1], r[2], 1))
    V = [M @ v.co for v in bm.verts]; F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
    return mesh_obj(name, V, F, m, [col] * len(V) if col else None, None, parent)
def bez(p0, p1, p2, p3, n):
    out = []
    for i in range(n + 1):
        t = i / n; a = (1 - t) ** 3; b = 3 * t * (1 - t) ** 2; c = 3 * t * t * (1 - t); d = t ** 3
        out.append(tuple(a * p0[k] + b * p1[k] + c * p2[k] + d * p3[k] for k in range(3)))
    return out
# ---------------- pelos (fitas finas afiladas) ----------------
def fur(name, src, count, length, width, root, tip, parent, comb=(0, 0, 0), stiff=0.6, where=None, seed=1):
    rr = random.Random(seed); me = src.data; M = src.matrix_world.copy() if False else Matrix.Identity(4)
    tris = []; areas = []
    me.calc_loop_triangles()
    for lt in me.loop_triangles:
        vs = [me.vertices[i].co for i in lt.vertices]; c = (vs[0] + vs[1] + vs[2]) / 3
        if where and not where(c): continue
        tris.append((vs, lt.normal.copy())); areas.append(lt.area)
    if not tris: return None
    cum = np.cumsum(areas); cum /= cum[-1]
    V = []; F = []; C = []; UV = []; segs = 4
    combv = Vector(comb)
    for h in range(count):
        ti = int(np.searchsorted(cum, rr.random())); vs, nrm = tris[min(ti, len(tris) - 1)]
        a, b = rr.random(), rr.random()
        if a + b > 1: a, b = 1 - a, 1 - b
        p = vs[0] + (vs[1] - vs[0]) * a + (vs[2] - vs[0]) * b
        L = length * (0.6 + 0.6 * rr.random())
        d = (nrm * stiff + combv + Vector((rr.gauss(0, 0.35), rr.gauss(0, 0.35), rr.gauss(0, 0.35)))).normalized()
        side = d.cross(Vector((rr.random() - .5, rr.random() - .5, rr.random() - .5))).normalized()
        base = len(V); q = p.copy(); dd = d.copy()
        for s in range(segs + 1):
            k = s / segs; w = width * (1 - k) ** 0.8 + 0.0003
            V.append(q - side * w); V.append(q + side * w)
            col = mix(root, tip, k ** 0.7); C += [col, col]; UV += [(0, k), (1, k)]
            dd = (dd + Vector((0, 0, -0.18)) * k + combv * 0.15).normalized(); q = q + dd * (L / segs)
        for s in range(segs): i0 = base + 2 * s; F.append((i0, i0 + 1, i0 + 3, i0 + 2))
    ob = mesh_obj(name, V, F, 'fur', C, UV, parent)
    return ob

DK = srgb('#2a1b10'); CH = srgb('#3a2414'); AMB = srgb('#e08a1e'); AMB2 = srgb('#c96f14'); PALE = srgb('#d8b878'); GOLD = srgb('#c79a52')
# ---------------- tórax (raiz da abelha) ----------------
th = [(-0.21 + 0.42 * i / 20, 0, 0.01 * math.sin(math.pi * i / 20)) for i in range(21)]
thr = [(0.205 * math.sin(math.pi * (0.06 + 0.88 * i / 20)) ** 0.55, 0.19 * math.sin(math.pi * (0.06 + 0.88 * i / 20)) ** 0.55) for i in range(21)]
bee = tube('bee', th, thr, 'cuticle', 28, lambda t, a, q: DK)
fur('fur_thorax', bee, 22000, 0.075, 0.0034, srgb('#3b2a18'), srgb('#e3c27e'), bee, comb=(-0.25, 0, 0.1), stiff=0.75, seed=2)
# ---------------- cabeça ----------------
head = empty('head', (0.2, 0, 0.02), bee)
hp = [(0.2 + 0.17 * i / 14, 0, 0.02 - 0.03 * i / 14) for i in range(15)]
hr = [(0.19 * math.sin(math.pi * (0.08 + 0.84 * i / 14)) ** 0.5, 0.165 * math.sin(math.pi * (0.08 + 0.84 * i / 14)) ** 0.5) for i in range(15)]
hd = tube('headM', hp, hr, 'cuticle', 28, lambda t, a, q: DK, head, origin=(0.2, 0, 0.02))
fur('fur_head', hd, 4000, 0.04, 0.0024, srgb('#4a3520'), srgb('#e8d3a0'), head, comb=(0.2, 0, 0.3), stiff=0.7, where=lambda c: c.z > -0.06, seed=3)
for s in (1, -1):
    ellip('eye' + ('L' if s > 0 else 'R'), (0.29, s * 0.135, 0.03), (0.055, 0.05, 0.115), 'eye', rot=(s * 0.25, 0.15, 0), n=32, parent=head, origin=(0.2, 0, 0.02))
    for k, (dx, dy) in enumerate(((0.0, 0.0), (-0.02, 0.03 * s), (-0.02, -0.03 * s)) if s > 0 else ()):
        ellip('ocel%d' % k, (0.27 + dx, dy, 0.17), (0.012, 0.012, 0.01), 'eye', n=12, parent=head, origin=(0.2, 0, 0.02))
    ellip('mand' + ('L' if s > 0 else 'R'), (0.355, s * 0.04, -0.12), (0.03, 0.018, 0.045), 'cuticle', rot=(0, 0.4, s * 0.4), n=14, col=CH, parent=head, origin=(0.2, 0, 0.02))
    # antena cotovelada: escapo + flagelo segmentado
    sc = empty('scape' + ('L' if s > 0 else 'R'), (0.355, s * 0.035, 0.06), head); sc.location = (0.155, s * 0.035, 0.04)
    p0 = Vector((0, 0, 0)); d1 = Vector((0.6, s * 0.25, 0.75)).normalized()
    tube('scM' + ('L' if s > 0 else 'R'), [tuple(p0 + d1 * (0.11 * i / 6)) for i in range(7)], [0.011] * 7, 'cuticle', 10, lambda t, a, q: DK, sc)
    fl = empty('flag' + ('L' if s > 0 else 'R'), tuple(d1 * 0.11), sc)
    pts = bez((0, 0, 0), (0.07, s * 0.04, 0.0), (0.16, s * 0.07, -0.04), (0.22, s * 0.09, -0.11), 30)
    rad = [0.0085 * (1 + 0.18 * (math.sin(i * math.pi / 3) ** 8)) for i in range(31)]
    tube('flM' + ('L' if s > 0 else 'R'), pts, rad, 'cuticle', 10, lambda t, a, q: DK, fl)
# ---------------- abdômen: 6 tergitos âmbar com listras escuras limpas ----------------
abd = empty('abd', (-0.205, 0, 0.0), bee)
NS = 120; SEGS = [0.0, 0.1, 0.27, 0.44, 0.6, 0.75, 0.88, 1.0]
def segof(t):
    for k in range(len(SEGS) - 1):
        if t < SEGS[k + 1]: return k, (t - SEGS[k]) / (SEGS[k + 1] - SEGS[k])
    return len(SEGS) - 2, 1.0
ap = []; ar = []
for i in range(NS + 1):
    t = i / NS; x = -0.62 * t; z = -0.035 * math.sin(math.pi * t) - 0.04 * t * t
    base = 0.235 * (math.sin(math.pi * min(1, 0.05 + 0.9 * t ** 0.85)) ** 0.6)
    if t < 0.06: base = 0.05 + (base - 0.05) * (t / 0.06) ** 2
    k, f = segof(t); step = 1 + (0.07 * f ** 1.5 if k > 0 else 0)
    r = max(0.012, base * step); ap.append((x, 0, z)); ar.append((r * 1.04, r * 0.9))
def abdcol(t, a, q):
    k, f = segof(t)
    if k == 0: return DK
    under = math.sin(a) < -0.55
    if f < 0.14 and 1 <= k <= 4: c = PALE                               # faixa de pelos claros
    elif f < 0.66: c = AMB if k <= 3 else (AMB2 if k == 4 else CH)       # âmbar limpo
    else: c = DK                                                         # listra escura
    if under: c = mix(c, srgb('#6b4220'), 0.5)
    return c
abdM = tube('abdM', [(p[0], p[1], p[2]) for p in ap], ar, 'cuticle', 36, abdcol, abd)
fur('fur_abd', abdM, 6000, 0.03, 0.0022, srgb('#9a7a48'), srgb('#f0dcae'), abd, comb=(-0.6, 0, 0), stiff=0.5,
    where=lambda c: (lambda kf: 1 <= kf[0] <= 4 and kf[1] < 0.16)(segof(-c.x / 0.62)), seed=4)
fur('fur_abd2', abdM, 900, 0.02, 0.0016, srgb('#5a4228'), srgb('#cdb07a'), abd, comb=(-0.7, 0, 0), stiff=0.4, seed=5)
fur('fur_waist', abdM, 1500, 0.05, 0.0026, srgb('#3b2a18'), srgb('#e3c27e'), abd, comb=(-0.3, 0, 0.2), stiff=0.7, where=lambda c: -c.x < 0.07, seed=6)
TIP = Vector((-0.62, 0, -0.075))
# ---------------- aparelho do ferrão (destacável). Local: ponta para -Z, bulbo na origem ----------------
sting = empty('sting', (0, 0, 0), None)
SL = 0.21
def shaft_path(n, off=(0, 0, 0)):
    return [(off[0] + 0.004 * math.sin(math.pi * i / n), off[1], off[2] - SL * i / n) for i in range(n + 1)]
tube('stylet', shaft_path(48), [0.0115 * (1 - i / 48) ** 0.85 + 0.0011 for i in range(49)], 'shaft', 24, None, sting)
# lancetas com farpas grandes viradas para trás (como anzol)
def lancet(name, s):
    # lanceta (par ventral) com ~10 farpas recurvadas na borda ventral (+X na vista lateral), como na anatomia real
    n = 48; off = (0.0035, s * 0.0042, -0.003); path = shaft_path(n, off); rad = [0.0068 * (1 - i / n) ** 0.75 + 0.0008 for i in range(n + 1)]
    tube(name, path, rad, 'shaft', 16, None, sting)
    V = []; F = []; NB = 10
    for b in range(NB):
        k = 0.42 + 0.55 * (b / (NB - 1)) ** 0.9; i = int(k * n); z = path[i][2]; r = rad[i]; cx = path[i][0]
        H_ = 0.0115 * (1.1 - 0.55 * k); L_ = 0.019 * (1.1 - 0.45 * k); T_ = r * 0.55          # altura, comprimento na base, espessura
        prof = []
        for j in range(9):                                     # perfil curvo: base reta no eixo, dorso convexo, ponta recurvada para trás
            u = j / 8; px = cx + r * 0.8 + H_ * (u ** 1.3); pz = z + L_ * (u * 0.55) + L_ * 0.75 * u ** 2.2
            prof.append((px, pz))
        under = [(cx + r * 0.8 + H_ * (u ** 2.4) * 0.92, z + L_ * (0.55 * u + 0.75 * u ** 2.2) + L_ * 0.35 * (1 - u) * (u > 0)) for u in [j / 8 for j in range(9)]]
        o = len(V)
        for (px, pz), (qx, qz) in zip(prof, under):
            w = T_ * (1 - 0.8 * ((px - cx) / (r + H_)))
            V += [(px, off[1] - w, pz), (px, off[1] + w, pz), (qx, off[1] - w * 0.8, qz + L_ * 0.25), (qx, off[1] + w * 0.8, qz + L_ * 0.25)]
        for j in range(8):
            a0 = o + 4 * j; a1 = a0 + 4
            F += [(a0, a1, a1 + 1, a0 + 1), (a0 + 2, a0 + 3, a1 + 3, a1 + 2), (a0, a0 + 2, a1 + 2, a1), (a0 + 1, a1 + 1, a1 + 3, a0 + 3)]
        F += [(o, o + 1, o + 3, o + 2)]
    mesh_obj(name + 'B', V, F, 'shaft', None, None, sting, smooth=True)
lancet('lancetL', 1); lancet('lancetR', -1)
# estilete: liso, com 3 farpinhas discretas perto da ponta (dorsal, -X)
V = []; F = []
for b in range(3):
    k = 0.78 + 0.08 * b; z = -SL * k; r = 0.0125 * (1 - k) ** 0.9 + 0.0012; cx = 0.004 * math.sin(math.pi * k)
    o = len(V); V += [(cx - r * 0.9, -0.0025, z), (cx - r * 0.9, 0.0025, z), (cx - r * 0.85, 0, z + 0.008), (cx - r - 0.0035, 0, z + 0.007)]
    F += [(o, o + 1, o + 3), (o + 1, o + 2, o + 3), (o + 2, o, o + 3), (o, o + 2, o + 1)]
mesh_obj('styletB', V, F, 'shaft', None, None, sting, smooth=False)
ellip('bulb', (0.004, 0, 0.022), (0.03, 0.026, 0.042), 'shaft', n=24, parent=sting)
for s in (1, -1):
    ellip('plate' + ('L' if s > 0 else 'R'), (-0.004, s * 0.036, 0.045), (0.04, 0.011, 0.058), 'musc', rot=(s * 0.25, 0.2, 0), n=22, parent=sting)
    ellip('muscB' + ('L' if s > 0 else 'R'), (0.02, s * 0.03, 0.075), (0.028, 0.02, 0.04), 'musc', rot=(s * 0.4, -0.3, 0), n=18, parent=sting)
tube('duct', bez((0.004, 0, 0.055), (0.01, 0, 0.08), (0.02, 0, 0.1), (0.025, 0, 0.12), 12), [0.0085] * 13, 'sac', 12, None, sting)
ellip('sac', (0.03, 0, 0.17), (0.05, 0.045, 0.065), 'sac', rot=(0, 0.25, 0), n=32, parent=sting)
for s in (1, -1):    # glândulas de veneno: dois filamentos longos e sinuosos
    gr = random.Random(40 + s); p = Vector((0.03, s * 0.02, 0.23)); d = Vector((0.2 * s, 0.4 * s, 1)).normalized(); pts = []
    for i in range(60):
        pts.append(tuple(p)); d = (d + Vector((gr.gauss(0, 0.35), gr.gauss(0, 0.35), gr.gauss(0.05, 0.3)))).normalized(); p = p + d * 0.007
    tube('gland' + ('L' if s > 0 else 'R'), pts, [0.0032 * (1 - 0.5 * i / 60) for i in range(60)], 'gland', 8, None, sting)
# tecido rasgado (intestino, músculos) que sai junto quando arranca
for k in range(5):
    a = k * 1.3; pts = bez((0.0, 0, 0.06), (0.03 * math.cos(a), 0.03 * math.sin(a), 0.1), (0.05 * math.cos(a + 1), 0.05 * math.sin(a + 1), 0.13), (0.06 * math.cos(a + 2), 0.06 * math.sin(a + 2), 0.12 + 0.02 * k), 12)
    tube('torn%d' % k, pts, [0.006 * (1 - i / 14) + 0.0015 for i in range(13)], 'torn', 8, None, sting)
# ---------------- asas (membrana com nervuras na textura) ----------------
def wing(name, L, Wd, loc, s, hind=False):
    piv = empty(name, loc, bee); n = 28; V = [(0, 0, 0)]; UV = [(0.0, 0.5)]
    for i in range(n + 1):
        u = i / n; ang = math.pi * u
        x = L * (0.5 - 0.5 * math.cos(ang)); y = Wd * math.sin(ang) ** 0.8 * (0.75 if u < 0.5 else 1.0)
        V.append((x, s * (y * 0.65), 0)); UV.append((x / L, 0.5 + y * 0.65 / Wd * 0.5 * (1 if True else -1)))
    for i in range(n + 1):
        u = 1 - i / n; ang = math.pi * u
        x = L * (0.5 - 0.5 * math.cos(ang)); y = Wd * math.sin(ang) ** 0.9 * 0.35
        V.append((x, -s * y, 0)); UV.append((x / L, 0.5 - y / Wd * 0.5))
    F = [(0, i, i + 1) if s > 0 else (0, i + 1, i) for i in range(1, len(V) - 1)]
    ob = mesh_obj(name + 'M', V, F, 'wingH' if hind else 'wingF', None, UV, piv, smooth=False)
    return piv
for s, sn in ((1, 'L'), (-1, 'R')):
    wing('wingF' + sn, 0.92, 0.32, (0.06, s * 0.13, 0.15), s)
    wing('wingH' + sn, 0.62, 0.2, (-0.04, s * 0.12, 0.14), s, True)
# ---------------- patas (fêmur, tíbia, tarso) mais grossas e peludas ----------------
LEGS = {1: ((0.1, 0.09, -0.12), 0.22, 0.24, 0.26, False), 2: ((0.0, 0.11, -0.14), 0.25, 0.27, 0.29, False), 3: ((-0.1, 0.1, -0.13), 0.3, 0.33, 0.34, True)}
for k, (pos, lf, lt, la, hind) in LEGS.items():
    for s, sn in ((1, 'L'), (-1, 'R')):
        fe = empty('leg%d%s_fe' % (k, sn), (pos[0], s * pos[1], pos[2]), bee)
        m1 = tube('leg%d%s_feM' % (k, sn), [(0, s * lf * i / 10, 0) for i in range(11)], [((0.036 - 0.006 * i / 10) * (0.62 + 0.38 * math.sin(math.pi * i / 10) ** 0.5), 0.03 * (0.62 + 0.38 * math.sin(math.pi * i / 10) ** 0.5)) for i in range(11)], 'cuticle', 14, lambda t, a, q: DK, fe)
        ti = empty('leg%d%s_ti' % (k, sn), (0, s * lf, 0), fe)
        _rnd = lambda i: 0.62 + 0.38 * math.sin(math.pi * i / 10) ** 0.5
        wt = (lambda i: ((0.03 + 0.022 * i / 10) * _rnd(i), 0.025 * _rnd(i))) if hind else (lambda i: ((0.028 + 0.006 * i / 10) * _rnd(i), 0.026 * _rnd(i)))
        m2 = tube('leg%d%s_tiM' % (k, sn), [(0, s * lt * i / 10, 0) for i in range(11)], [wt(i) for i in range(11)], 'cuticle', 14, lambda t, a, q: CH, ti)
        ta = empty('leg%d%s_ta' % (k, sn), (0, s * lt, 0), ti)
        rad = []
        for i in range(21):
            u = i / 20; segp = (u * 5) % 1; r = (0.03 if hind and u < 0.4 else 0.022) * (1 - 0.35 * u) * (0.85 + 0.15 * math.sin(segp * math.pi))
            rad.append((r, r * (0.8 if hind and u < 0.4 else 1)))
        m3 = tube('leg%d%s_taM' % (k, sn), [(0, s * la * i / 20, 0) for i in range(21)], rad, 'cuticle', 12, lambda t, a, q: CH, ta)
        for cs in (1, -1):    # garras
            tube('leg%d%s_cl%d' % (k, sn, cs), bez((0, s * la, 0), (0, s * (la + 0.02), cs * 0.008), (0, s * (la + 0.035), cs * 0.012 - 0.01), (0, s * (la + 0.04), cs * 0.01 - 0.025), 8), [0.004 * (1 - i / 9) + 0.0008 for i in range(9)], 'shaft', 6, None, ta)
        fur('leg%d%s_feF' % (k, sn), m1, 260, 0.035, 0.0018, srgb('#3a2a1a'), srgb('#d9c08c'), fe, stiff=0.7, seed=10 + k * 2 + (s > 0))
        fur('leg%d%s_tiF' % (k, sn), m2, 220 if hind else 160, 0.03, 0.0016, srgb('#3a2a1a'), srgb('#cdb282'), ti, stiff=0.6, seed=20 + k * 2 + (s > 0))
        fur('leg%d%s_taF' % (k, sn), m3, 160, 0.018, 0.0012, srgb('#4a3a2a'), srgb('#c9ad7d'), ta, stiff=0.5, seed=30 + k * 2 + (s > 0))
# ---------------- pele do antebraço: superfície grande com furo + bloco em corte ----------------
RA = 4.5
def armz(x, y): return math.sqrt(max(0, RA * RA - y * y)) - RA
SX, SY, DEPTH = 3.0, 2.4, 0.6
V = []; F = []; UV = []
NX, NY = 120, 90; X0, X1, Y0, Y1 = -14, 14, -4.2, 4.2
idx = {}
for j in range(NY + 1):
    for i in range(NX + 1):
        x = X0 + (X1 - X0) * i / NX; y = Y0 + (Y1 - Y0) * j / NY
        idx[i, j] = len(V); V.append((x, y, armz(x, y))); UV.append((x / 6, y / 6))
for j in range(NY):
    for i in range(NX):
        cx = X0 + (X1 - X0) * (i + .5) / NX; cy = Y0 + (Y1 - Y0) * (j + .5) / NY
        if abs(cx) < SX and abs(cy) < SY: continue
        F.append((idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]))
mesh_obj('arm', V, F, 'skin', None, UV)
# bloco sólido (fechado) com o topo seguindo a curvatura; o corte é feito no navegador
V = []; F = []; UV = []; n_x, n_y = 150, 120
xs = [-SX + 2 * SX * i / n_x for i in range(n_x + 1)]; ys = [-SY + 2 * SY * j / n_y for j in range(n_y + 1)]
top = {}; bot = {}
for j, y in enumerate(ys):
    for i, x in enumerate(xs):
        top[i, j] = len(V); V.append((x, y, armz(x, y))); UV.append((x / 6, y / 6))
for j, y in enumerate(ys):
    for i, x in enumerate(xs):
        bot[i, j] = len(V); V.append((x, y, armz(x, y) - DEPTH)); UV.append((x / 6, y / 6))
for j in range(n_y):
    for i in range(n_x):
        F.append((top[i, j], top[i + 1, j], top[i + 1, j + 1], top[i, j + 1])); F.append((bot[i, j], bot[i, j + 1], bot[i + 1, j + 1], bot[i + 1, j]))
for i in range(n_x):
    F.append((bot[i, 0], bot[i + 1, 0], top[i + 1, 0], top[i, 0])); F.append((top[i, n_y], top[i + 1, n_y], bot[i + 1, n_y], bot[i, n_y]))
for j in range(n_y):
    F.append((top[0, j], top[0, j + 1], bot[0, j + 1], bot[0, j])); F.append((bot[n_x, j], bot[n_x, j + 1], top[n_x, j + 1], top[n_x, j]))
mesh_obj('slab', V, F, 'skin', None, UV, smooth=True)
# pelos finos do antebraço (deitados, apontando para a mão = +X)
rr = random.Random(11); V = []; F = []; C = []; UV = []
for h in range(2600):
    while True:
        x = rr.uniform(-7, 7); y = rr.uniform(-3.6, 3.6)
        if x * x / 49 + y * y / 13 < 1 and (abs(x) > 0.35 or abs(y) > 0.35): break
    p = Vector((x, y, armz(x, y))); nrm = Vector((0, y, armz(x, y) + RA)).normalized()
    d = (Vector((1, rr.gauss(0, 0.35), 0)).normalized() * 0.82 + nrm * (0.3 + 0.25 * rr.random())).normalized()
    L = rr.uniform(0.25, 0.7); side = d.cross(nrm).normalized(); base = len(V); q = p.copy()
    for s in range(6):
        k = s / 5; w = 0.0028 * (1 - k) ** 0.7 + 0.0003
        V += [q - side * w, q + side * w]; col = mix(srgb('#5a3a22'), srgb('#c8a070'), k); C += [col, col]; UV += [(0, k), (1, k)]
        d = (d - nrm * 0.12).normalized(); q = q + d * (L / 5)
    for s in range(5): i0 = base + 2 * s; F.append((i0, i0 + 1, i0 + 3, i0 + 2))
mesh_obj('hairs', V, F, 'vellus', C, UV)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'abelha.glb'), export_format='GLB', export_yup=True, export_apply=False,
                          export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_animations=False, export_morph=False)
print('EXPORTED', os.path.getsize(os.path.join(OUT, 'abelha.glb')))
