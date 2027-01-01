# Mosquito-da-dengue (fêmea de Aedes aegypti), feito em código. Unidade interna = 1 mm; a raiz "Mosq" tem escala 0.001.
# X = frente (cabeça), Z = cima. Pernas e asas são cadeias de empties (juntas) para animar por rotação.
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(3)

def lerp(a, b, t): return a + (b - a) * t
def smooth_obj(ob):
    for p in ob.data.polygons: p.use_smooth = True

# ------------------------------------------------------------------ materiais
def _nodes(m):
    m.use_nodes = True; nt = m.node_tree; return nt, nt.nodes, nt.links.new
def scale_bump(nt, N, L, bs, scale=30.0, strength=0.35, coord="Object"):
    tc = N.new("ShaderNodeTexCoord")
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = scale; vo.feature = "F1"
    L(tc.outputs[coord], vo.inputs["Vector"])
    no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = scale * 0.25; L(tc.outputs[coord], no.inputs["Vector"])
    mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = 0.4
    L(vo.outputs["Distance"], mx.inputs[0]); L(no.outputs["Fac"], mx.inputs[2])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = 0.02
    L(mx.outputs[0], bp.inputs["Height"]); L(bp.outputs["Normal"], bs.inputs["Normal"])
    return tc, vo
DARK = (0.016, 0.012, 0.009, 1); WHITE = (0.82, 0.81, 0.77, 1)
def mat_chitin(name="Quitina", base=DARK, rough=0.58, sheen=0.25):
    m = bpy.data.materials.new(name); nt, N, L = _nodes(m); bs = N["Principled BSDF"]
    bs.inputs["Base Color"].default_value = base; bs.inputs["Roughness"].default_value = rough
    bs.inputs["Coat Weight"].default_value = 0.06; bs.inputs["Coat Roughness"].default_value = 0.35
    bs.inputs["Sheen Weight"].default_value = sheen; bs.inputs["Sheen Tint"].default_value = (0.45, 0.4, 0.34, 1)
    scale_bump(nt, N, L, bs, 70.0, 0.12)
    return m
def mat_banded(name, white_if):
    """white_if(N, L, uv) -> socket 0..1 máscara branca. Mistura quitina escura com escamas brancas."""
    m = bpy.data.materials.new(name); nt, N, L = _nodes(m); bs = N["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.58; bs.inputs["Coat Weight"].default_value = 0.05
    bs.inputs["Sheen Weight"].default_value = 0.25; bs.inputs["Sheen Tint"].default_value = (0.45, 0.4, 0.34, 1)
    tc, vo = scale_bump(nt, N, L, bs, 70.0, 0.12)
    uv = N.new("ShaderNodeUVMap")
    mask = white_if(N, L, uv.outputs["UV"])
    mixc = N.new("ShaderNodeMix"); mixc.data_type = "RGBA"; mixc.inputs["A"].default_value = DARK; mixc.inputs["B"].default_value = WHITE
    L(mask, mixc.inputs["Factor"]); L(mixc.outputs["Result"], bs.inputs["Base Color"])
    return m
def sep_uv(N, L, uv):
    s = N.new("ShaderNodeSeparateXYZ"); L(uv, s.inputs["Vector"]); return s
def m_math(N, L, op, a, b=None, clamp=False):
    n = N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L(x, n.inputs[i])
    return n.outputs[0]

# ------------------------------------------------------------------ geometria
def tube(name, pts, rad, mat, sides=14, parent=None, caps=True, ell=None, twist_up=Vector((0, 0, 1))):
    """malha tubular ao longo de pts (lista Vector), raio por ponto (float ou (ry,rz)). UV: u ao longo, v em volta."""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    rings = []; n = len(pts)
    acc = [0.0]
    for i in range(1, n): acc.append(acc[-1] + (pts[i] - pts[i - 1]).length)
    tot = acc[-1] or 1.0
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        up = twist_up - t * twist_up.dot(t)
        if up.length < 1e-6: up = Vector((0, 1, 0)) - t * t.y
        up.normalize(); side = t.cross(up).normalized()
        r = rad[i]; ry, rz = (r, r) if isinstance(r, (int, float)) else r
        ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            ring.append(bm.verts.new(p + side * math.cos(a) * ry + up * math.sin(a) * rz))
        rings.append(ring)
    for i in range(n - 1):
        for k in range(sides):
            k2 = (k + 1) % sides
            f = bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            for lp, (ii, kk) in zip(f.loops, ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))):
                lp[uvl].uv = (acc[ii] / tot, kk / sides)
    if caps:
        for ring, rev in ((rings[0], True), (rings[-1], False)):
            c = bm.verts.new(sum((v.co for v in ring), Vector()) / sides)
            for k in range(sides):
                a, b = ring[k], ring[(k + 1) % sides]
                f = bm.faces.new((c, b, a) if rev else (c, a, b))
                for lp in f.loops: lp[uvl].uv = (0.0 if rev else 1.0, 0.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat); smooth_obj(ob)
    if parent: ob.parent = parent
    return ob
def bez(p0, p1, p2, n):
    return [p0 * (1 - t) ** 2 + p1 * 2 * (1 - t) * t + p2 * t * t for t in [i / (n - 1) for i in range(n)]]
def sphere(name, loc, r, mat, parent=None, scale=(1, 1, 1), seg=24):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r, calc_uvs=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; ob.scale = scale; ob.data.materials.append(mat); smooth_obj(ob)
    if parent: ob.parent = parent
    return ob
def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    e.empty_display_size = 0.3; e.parent = parent; e.location = loc; e.rotation_euler = rot; return e


def hair_mat(name, melanin=1.0, redness=0.3, rough=0.35):
    m = bpy.data.materials.new(name); nt = m.node_tree if m.use_nodes else None
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); h = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    h.parametrization = "MELANIN"; h.inputs["Melanin"].default_value = melanin; h.inputs["Melanin Redness"].default_value = redness
    h.inputs["Roughness"].default_value = rough; h.inputs["Radial Roughness"].default_value = 0.4
    nt.links.new(h.outputs[0], out.inputs["Surface"]); return m
def bristles(ob, n, length, axis, tilt_deg, mat, radius=0.0045, keep=None, seed=1):
    """cerdas curtas saindo da superfície de ob, inclinadas na direção axis (espaço local de ob)."""
    rnd = random.Random(seed); me = ob.data; vs = [v for v in me.vertices if keep is None or keep(v.co, v.normal)]
    if not vs: return None
    strands = []
    for _ in range(n):
        v = rnd.choice(vs); nrm = v.normal.normalized(); ax = (axis - nrm * axis.dot(nrm))
        ax = ax.normalized() if ax.length > 1e-6 else nrm
        a = math.radians(tilt_deg + rnd.uniform(-10, 10)); Lh = length * rnd.uniform(0.6, 1.25)
        d0 = (nrm * math.sin(a) + ax * math.cos(a)).normalized(); d1 = (nrm * math.sin(a * 0.5) + ax * math.cos(a * 0.5)).normalized()
        b = v.co - nrm * 0.004; m = b + d0 * Lh * 0.5; t = m + d1 * Lh * 0.5
        strands.append([tuple(b), tuple(m), tuple(t)])
    hc = bpy.data.hair_curves.new(ob.name + "_cerdas"); hc.add_curves([3] * len(strands))
    hc.position_data.foreach_set("vector", [c for st in strands for p in st for c in p])
    rad = hc.attributes.get("radius") or hc.attributes.new("radius", "FLOAT", "POINT")
    rad.data.foreach_set("value", [radius * f for _ in strands for f in (1.0, 0.6, 0.15)])
    hc.materials.append(mat)
    h = bpy.data.objects.new(ob.name + "_cerdas", hc); bpy.context.scene.collection.objects.link(h)
    h.parent = ob.parent; h.matrix_parent_inverse = ob.matrix_parent_inverse.copy(); h.location = ob.location; h.rotation_euler = ob.rotation_euler; h.scale = ob.scale
    return h

def build(scene_link=True):
    root = empty("Mosq"); root.scale = (0.001, 0.001, 0.001)
    body = empty("Mosq_Corpo", root)                       # tudo do corpo pendurado aqui (para agachar/inclinar)
    Q = mat_chitin("MosqQuitina")
    # ---------------- tórax (escudo com a lira branca vista de cima)
    TH = bpy.data.materials.new("MosqTorax"); nt, N, L = _nodes(TH); bs = N["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.6; bs.inputs["Coat Weight"].default_value = 0.05
    bs.inputs["Sheen Weight"].default_value = 0.25; bs.inputs["Sheen Tint"].default_value = (0.45, 0.4, 0.34, 1)
    tc, _ = scale_bump(nt, N, L, bs, 70.0, 0.12)
    im = N.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.join(HERE, "tex", "escudo.png")); im.extension = "EXTEND"
    mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (0.5, 0.5, 0); mp.inputs["Scale"].default_value = (-0.62, 1.05, 1)
    # imagem: horizontal = frente->trás (x), vertical = lado (y). Mapeia objeto (x,y) -> (u,v)
    sw = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sw.inputs["Vector"])
    cb = N.new("ShaderNodeCombineXYZ"); L(sw.outputs["X"], cb.inputs["X"]); L(sw.outputs["Y"], cb.inputs["Y"])
    L(cb.outputs["Vector"], mp.inputs["Vector"]); L(mp.outputs["Vector"], im.inputs["Vector"])
    gm = N.new("ShaderNodeNewGeometry"); sn = N.new("ShaderNodeSeparateXYZ"); L(gm.outputs["Normal"], sn.inputs["Vector"])
    top = m_math(N, L, "SMOOTH_MIN", 1.0, m_math(N, L, "MULTIPLY", m_math(N, L, "SUBTRACT", sn.outputs["Z"], 0.25), 2.2))
    top = m_math(N, L, "MAXIMUM", top, 0.0)
    mixc = N.new("ShaderNodeMix"); mixc.data_type = "RGBA"; mixc.inputs["A"].default_value = DARK
    L(top, mixc.inputs["Factor"]); L(im.outputs["Color"], mixc.inputs["B"])
    # lateral do tórax: manchas prateadas (pleuras)
    lat = m_math(N, L, "MULTIPLY", m_math(N, L, "SUBTRACT", m_math(N, L, "ABSOLUTE", sn.outputs["Y"]), 0.93), 12.0, clamp=True)
    mix2 = N.new("ShaderNodeMix"); mix2.data_type = "RGBA"; mix2.inputs["B"].default_value = (0.55, 0.54, 0.5, 1)
    L(mixc.outputs["Result"], mix2.inputs["A"]); L(m_math(N, L, "MULTIPLY", lat, 0.3), mix2.inputs["Factor"])
    L(mix2.outputs["Result"], bs.inputs["Base Color"])
    tpts = [Vector((x, 0, 0.06 * math.sin((x + 0.75) / 1.5 * math.pi) + 0.04 * x)) for x in [lerp(-0.75, 0.75, i / 19) for i in range(20)]]
    trad = [(0.44 * math.sin(math.pi * (0.06 + 0.88 * i / 19)) ** 0.6, 0.55 * math.sin(math.pi * (0.06 + 0.88 * i / 19)) ** 0.55) for i in range(20)]
    thorax = tube("Mosq_Torax", tpts, trad, TH, sides=24, parent=body)
    for v in thorax.data.vertices:                        # corcunda na frente-cima
        if v.co.z > 0: v.co.z *= 1.0 + 0.25 * math.exp(-((v.co.x - 0.25) / 0.35) ** 2)
    sphere("Mosq_Escutelo", (-0.70, 0, 0.30), 0.16, Q, body, (0.7, 1.5, 0.5))
    # ---------------- cabeça + olhos compostos
    head = empty("Mosq_Cabeca", body, (0.80, 0, -0.04))
    sphere("Mosq_CabecaCap", (0.08, 0, 0), 0.25, Q, head, (1.0, 0.95, 1.0))
    EYE = bpy.data.materials.new("MosqOlho"); nt, N, L = _nodes(EYE); bs = N["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.05, 0.03, 0.025, 1); bs.inputs["Roughness"].default_value = 0.25
    bs.inputs["Coat Weight"].default_value = 0.6; bs.inputs["Thin Film Thickness"].default_value = 420; bs.inputs["Thin Film IOR"].default_value = 1.5
    tc = N.new("ShaderNodeTexCoord"); vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 55; vo.feature = "DISTANCE_TO_EDGE"
    L(tc.outputs["Object"], vo.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.01; bp.invert = True
    L(vo.outputs["Distance"], bp.inputs["Height"]); L(bp.outputs["Normal"], bs.inputs["Normal"])
    for s in (-1, 1): sphere("Mosq_Olho" + ("L" if s > 0 else "R"), (0.12, s * 0.13, 0.03), 0.21, EYE, head, (0.95, 0.85, 1.1))
    # ---------------- tromba (probóscide) — feixe dentro do lábio; aqui por fora: lábio escuro escamoso
    prob = empty("Mosq_Tromba", head, (0.28, 0, -0.08), (0, math.radians(28), 0))   # aponta para frente-baixo
    PR = mat_chitin("MosqLabio", (0.04, 0.03, 0.022, 1), 0.5)
    ppts = bez(Vector((0, 0, 0)), Vector((1.0, 0, 0.0)), Vector((2.0, 0, -0.10)), 26)
    prad = [0.055 - 0.018 * (i / 25) + 0.022 * math.exp(-((i - 24.5) / 1.4) ** 2) for i in range(26)]
    tube("Mosq_Labio", ppts, prad, PR, sides=12, parent=prob)
    # palpos curtos com ponta branca (fêmea)
    def palp_white(N, L, uv):
        s = sep_uv(N, L, uv); return m_math(N, L, "GREATER_THAN", s.outputs["X"], 0.72)
    PW = mat_banded("MosqPalpo", palp_white)
    for s in (-1, 1):
        tube("Mosq_Palpo" + ("L" if s > 0 else "R"), bez(Vector((0.27, s * 0.06, -0.05)), Vector((0.4, s * 0.08, -0.09)), Vector((0.58, s * 0.09, -0.18)), 10),
             [0.04] * 10, PW, sides=10, parent=head)
    # antenas (fêmea: verticilos de pelos curtos e esparsos)
    ANT = mat_chitin("MosqAntena", (0.06, 0.05, 0.04, 1), 0.5, 0.3)
    for s in (-1, 1):
        base = Vector((0.26, s * 0.07, 0.10))
        sphere("Mosq_Pedicelo" + ("L" if s > 0 else "R"), base, 0.065, ANT, head)
        apts = bez(base, base + Vector((0.4, s * 0.16, 0.28)), base + Vector((0.95, s * 0.42, 0.36)), 24)
        tube("Mosq_Antena" + ("L" if s > 0 else "R"), apts, [lerp(0.026, 0.011, i / 23) for i in range(24)], ANT, sides=8, parent=head)
        bm = bmesh.new()
        for j in range(2, 23, 2):
            p = apts[j]; t = (apts[j + 1] - apts[j - 1]).normalized()
            for k in range(6):
                a = 2 * math.pi * k / 6 + j
                o = t.orthogonal().normalized(); o = Matrix.Rotation(a, 3, t) @ o
                d = (o * 0.8 + t * 0.6).normalized(); Lh = 0.07 + 0.03 * random.random()
                v0 = bm.verts.new(p); v1 = bm.verts.new(p + d * Lh); bm.edges.new((v0, v1))
        me = bpy.data.meshes.new("pelos"); bm.to_mesh(me); bm.free()
        hob = bpy.data.objects.new("Mosq_AntPelos" + ("L" if s > 0 else "R"), me); bpy.context.scene.collection.objects.link(hob); hob.parent = head
        sk = hob.modifiers.new("skin", "SKIN")
        for vv in hob.data.skin_vertices[0].data: vv.radius = (0.006, 0.006)
        hob.data.materials.append(ANT)
    # ---------------- abdômen: 8 segmentos, faixas brancas na base de cada um; shape key "Cheio" (barriga de sangue)
    ABD = bpy.data.materials.new("MosqAbdomen"); nt, N, L = _nodes(ABD); bs = N["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.58; bs.inputs["Coat Weight"].default_value = 0.055
    bs.inputs["Sheen Weight"].default_value = 0.25; bs.inputs["Sheen Tint"].default_value = (0.45, 0.4, 0.34, 1)
    tc, _ = scale_bump(nt, N, L, bs, 70.0, 0.12)
    uv = N.new("ShaderNodeUVMap"); s = sep_uv(N, L, uv.outputs["UV"])
    fr = m_math(N, L, "FRACT", m_math(N, L, "MULTIPLY", s.outputs["X"], 8.0))
    band = m_math(N, L, "LESS_THAN", fr, 0.12)
    # v em volta: 0.25 = lado de cima (up). Faixa completa embaixo e nos lados, mais fina em cima
    vside = m_math(N, L, "ABSOLUTE", m_math(N, L, "SUBTRACT", s.outputs["Y"], 0.25))
    topw = m_math(N, L, "LESS_THAN", vside, 0.09)
    bandtop = m_math(N, L, "MULTIPLY", topw, m_math(N, L, "LESS_THAN", fr, 0.08))
    wmask = m_math(N, L, "MAXIMUM", m_math(N, L, "MULTIPLY", band, m_math(N, L, "SUBTRACT", 1.0, topw)), bandtop)
    head_u = m_math(N, L, "LESS_THAN", s.outputs["X"], 0.92)          # ponta sem faixa
    wmask = m_math(N, L, "MULTIPLY", wmask, head_u)
    # cheio: parede esticada fica translúcida e vermelha (o sangue dentro)
    vcheio = N.new("ShaderNodeValue"); vcheio.name = "cheio"; vcheio.label = "cheio"; vcheio.outputs[0].default_value = 0.0
    # cheio: as placas escuras de cima (tergitos) continuam escuras e se separam; a membrana esticada entre elas,
    # os lados e a barriga ficam vermelho-translúcidos (é o sangue visto por dentro)
    plate = m_math(N, L, "MULTIPLY", m_math(N, L, "GREATER_THAN", fr, 0.10), m_math(N, L, "LESS_THAN", fr, 0.66))
    plate = m_math(N, L, "MULTIPLY", plate, m_math(N, L, "LESS_THAN", vside, 0.17))
    memb = m_math(N, L, "MULTIPLY", vcheio.outputs[0], m_math(N, L, "SUBTRACT", 1.0, m_math(N, L, "MAXIMUM", plate, m_math(N, L, "MULTIPLY", wmask, 0.0))))
    wmask = m_math(N, L, "MULTIPLY", wmask, m_math(N, L, "SUBTRACT", 1.0, m_math(N, L, "MULTIPLY", vcheio.outputs[0], 0.85)))
    mixc = N.new("ShaderNodeMix"); mixc.data_type = "RGBA"; mixc.inputs["A"].default_value = DARK; mixc.inputs["B"].default_value = WHITE
    L(wmask, mixc.inputs["Factor"])
    mixr = N.new("ShaderNodeMix"); mixr.data_type = "RGBA"; mixr.inputs["B"].default_value = (0.30, 0.012, 0.015, 1)
    L(mixc.outputs["Result"], mixr.inputs["A"]); L(memb, mixr.inputs["Factor"]); L(mixr.outputs["Result"], bs.inputs["Base Color"])
    L(memb, bs.inputs["Subsurface Weight"]); bs.inputs["Subsurface Radius"].default_value = (0.9, 0.15, 0.1); bs.inputs["Subsurface Scale"].default_value = 0.4
    L(m_math(N, L, "MULTIPLY", memb, 0.15), bs.inputs["Transmission Weight"])
    L(m_math(N, L, "SUBTRACT", 0.58, m_math(N, L, "MULTIPLY", memb, 0.38)), bs.inputs["Roughness"])
    na = 64
    apts = [Vector((-0.62 - 2.6 * t, 0, -0.04 - 0.18 * t * t)) for t in [i / (na - 1) for i in range(na)]]
    def arad(t, k=1.0, kz=1.0):
        seg = 0.93 + 0.07 * math.cos(2 * math.pi * t * 8) ** 2                         # leve estrangulamento entre segmentos
        env = math.sin(math.pi * (0.03 + 0.97 * t)) ** 0.3 * (1 - 0.38 * t)
        return (0.36 * env * seg * k, 0.31 * env * seg * kz)
    abd = tube("Mosq_Abdomen", apts, [arad(i / (na - 1)) for i in range(na)], ABD, sides=20, parent=body)
    abd.shape_key_add(name="Basis"); kc = abd.shape_key_add(name="Cheio")
    # cheio: raio x1.75 (mais embaixo), comprimento x1.12
    for i, v in enumerate(abd.data.vertices):
        co = v.co.copy(); x0 = -0.62
        t = max(0.0, min(1.0, (x0 - co.x) / 2.6))
        cx = Vector((-0.62 - 2.6 * t, 0, -0.04 - 0.18 * t * t))
        rel = co - cx
        g = 1.0 + 0.85 * math.sin(math.pi * min(1, t * 1.05)) ** 0.7
        rel.y *= g; rel.z *= g * (1.15 if rel.z < 0 else 0.95)
        newc = Vector((-0.62 - 2.6 * t * 1.12, 0, -0.04 - 0.18 * t * t - 0.10 * math.sin(math.pi * t))) + rel
        kc.data[i].co = newc
    # ---------------- pernas: cadeia coxa -> fêmur -> tíbia -> tarsos (5), anéis brancos na base dos tarsômeros
    def tars_white(N, L, uv):
        s = sep_uv(N, L, uv); return m_math(N, L, "LESS_THAN", s.outputs["X"], 0.24)
    def knee_white(N, L, uv):
        s = sep_uv(N, L, uv); return m_math(N, L, "GREATER_THAN", s.outputs["X"], 0.93)
    TW = mat_banded("MosqTarso", tars_white); TWALL = mat_banded("MosqTarsoBranco", lambda N, L, uv: m_math(N, L, "ADD", 1.0, 0.0))
    FW = mat_banded("MosqFemur", knee_white)
    LEGS = {}
    spec = {  # nome: (ponto no tórax, comprimentos coxa, fêmur, tíbia, [tarsos])
        "1": (Vector((0.40, 0.17, -0.40)), 0.30, 1.5, 1.6, [0.8, 0.4, 0.25, 0.17, 0.15]),
        "2": (Vector((0.02, 0.23, -0.46)), 0.28, 1.6, 1.7, [0.9, 0.42, 0.27, 0.17, 0.15]),
        "3": (Vector((-0.34, 0.19, -0.43)), 0.30, 1.9, 2.0, [1.1, 0.55, 0.35, 0.25, 0.22]),
    }
    for nm, (att, lc, lf, lt, ltars) in spec.items():
        for s in (-1, 1):
            sd = "L" if s > 0 else "R"; key = nm + sd
            j0 = empty(f"Mosq_P{key}_coxa", body, (att.x, s * att.y, att.z))
            chain = [j0]; segs = [("coxa", lc, Q, 0.08, 0.065), ("femur", lf, FW, 0.055, 0.045), ("tibia", lt, Q, 0.042, 0.035)]
            last_white = (nm == "3")
            for k, Lk in enumerate(ltars):
                m = TWALL if (last_white and k == 4) else TW
                segs.append((f"tarso{k + 1}", Lk, m, 0.031 - 0.003 * k, 0.027 - 0.003 * k))
            par = j0
            for k, (sn, Lk, mat, r0, r1) in enumerate(segs):
                if k > 0:
                    par = empty(f"Mosq_P{key}_{sn}", chain[-1], (segs[k - 1][1], 0, 0)); chain.append(par)
                par["L"] = Lk
                n = 8
                tube(f"Mosq_P{key}_{sn}_m", [Vector((Lk * i / (n - 1), 0, 0)) for i in range(n)],
                     [lerp(r0, r1, i / (n - 1)) * (1 + 0.12 * math.exp(-((i - 0.0) / 1.0) ** 2)) for i in range(n)], mat, sides=8, parent=par)
            # garras na ponta
            cl = empty(f"Mosq_P{key}_garra", chain[-1], (segs[-1][1], 0, 0)); chain.append(cl); cl["L"] = 0.07
            j0["A"] = (att.x, s * att.y, att.z)
            for a in (-0.5, 0.5):
                tube(f"Mosq_P{key}_garra_m{a}", bez(Vector((0, 0, 0)), Vector((0.05, a * 0.05, 0)), Vector((0.07, a * 0.07, -0.05)), 5), [0.012, 0.01, 0.008, 0.006, 0.004], Q, sides=6, parent=cl)
            LEGS[key] = chain
    # ---------------- asas (dobradas sobre o abdômen em repouso) + halteres
    WG = bpy.data.materials.new("MosqAsa"); nt, N, L = _nodes(WG); bs = N["Principled BSDF"]
    im = N.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.join(HERE, "tex", "asa.png"))
    L(im.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.2
    bs.inputs["Thin Film Thickness"].default_value = 520; bs.inputs["Thin Film IOR"].default_value = 1.45
    va = N.new("ShaderNodeValue"); va.name = "alfa"; va.label = "alfa"; va.outputs[0].default_value = 1.0   # <1 no borrão do voo
    al = m_math(N, L, "MULTIPLY", im.outputs["Alpha"], va.outputs[0]); al2 = al
    L(al2, bs.inputs["Alpha"]); bs.inputs["Transmission Weight"].default_value = 0.3
    try: WG.surface_render_method = "BLENDED"
    except Exception: pass
    WINGS = {}
    for s in (-1, 1):
        sd = "L" if s > 0 else "R"
        hinge = empty(f"Mosq_Asa{sd}", body, (0.25, s * 0.30, 0.36))
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); Lw, Hw = 2.95, 0.72
        vs = [bm.verts.new((-u * Lw, s * (v - 0.5) * Hw * 1.0, 0)) for v in (0, 1) for u in (0, 1)]
        f = bm.faces.new((vs[0], vs[1], vs[3], vs[2]) if s > 0 else (vs[0], vs[2], vs[3], vs[1]))
        uvs = {0: (0, 0), 1: (1, 0), 2: (0, 1), 3: (1, 1)}
        for lp in f.loops: lp[uvl].uv = uvs[vs.index(lp.vert)] if s > 0 else (uvs[vs.index(lp.vert)][0], uvs[vs.index(lp.vert)][1])
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=6, use_grid_fill=True)
        me = bpy.data.meshes.new("asa"); bm.to_mesh(me); bm.free()
        w = bpy.data.objects.new(f"Mosq_Asa{sd}_m", me); bpy.context.scene.collection.objects.link(w); w.parent = hinge
        w.data.materials.append(WG); w.location = (0, s * 0.35 * Hw, 0)
        WINGS[sd] = hinge
        sphere(f"Mosq_Halter{sd}", (-0.48, s * 0.30, 0.16), 0.055, Q, body)
    # ---------------- cerdas (pelos finos de verdade: pernas, tórax, cabeça, abdômen)
    HD = hair_mat("MosqCerda", 1.0, 0.35); HP = hair_mat("MosqCerdaClara", 0.35, 0.5)
    for o in list(bpy.data.objects):
        if o.type != "MESH": continue
        nm = o.name
        if nm.startswith("Mosq_P") and ("femur_m" in nm or "tibia_m" in nm or "tarso" in nm and nm.endswith("_m")):
            Lk = max(v.co.x for v in o.data.vertices)
            bristles(o, int(Lk * 9) + 2, 0.09, Vector((1, 0, 0)), 20, HD, 0.008, keep=lambda co, n, Lk=Lk: abs(n.x) < 0.4 and 0.08 * Lk < co.x < 0.97 * Lk, seed=hash(nm) % 999)
    bristles(thorax, 90, 0.24, Vector((-1, 0, 0.2)), 35, HD, 0.012, keep=lambda co, n: n.z > 0.2, seed=5)
    bristles(thorax, 90, 0.16, Vector((-0.3, 0, -1)), 40, HP, 0.009, keep=lambda co, n: abs(n.y) > 0.7, seed=6)
    bristles(bpy.data.objects["Mosq_CabecaCap"], 50, 0.2, Vector((1, 0, 0.6)), 45, HD, 0.011, keep=lambda co, n: n.z > 0.1, seed=7)
    bristles(abd, 320, 0.12, Vector((-1, 0, 0)), 18, HP, 0.008, seed=8)
    return root, body, head, prob, abd, LEGS, WINGS

# ------------------------------------------------------------------ pernas por IK (espaço do corpo, mm)
def _frame(x, up):
    x = x.normalized(); z = up - x * up.dot(x)
    if z.length < 1e-6: z = Vector((0, 0, 1)) - x * x.z
    z.normalize(); y = z.cross(x)
    return Matrix((x, y, z)).transposed()
def solve_leg(chain, T, tars_dir, curl=8.0, knee_up=Vector((0, 0, 1)), coxa_dir=None, zg=None):
    """T = tornozelo (início do 1º tarso), tars_dir = direção do 1º tarso, curl = graus que cada tarsômero dobra p/ cima."""
    A = Vector(chain[0]["A"]); Ls = [j["L"] for j in chain]
    side = 1 if A.y > 0 else -1
    if coxa_dir is None:
        h = Vector((T.x - A.x, T.y - A.y, 0)).normalized()
        coxa_dir = (h * 0.45 + Vector((0, side * 0.35, 0)) + Vector((0, 0, -0.8))).normalized()
    P = [A, A + coxa_dir * Ls[0]]
    C = P[1]; a, b = Ls[1], Ls[2]; d = T - C
    dist = max(abs(a - b) + 1e-3, min(d.length, (a + b) * 0.999)); dn = d.normalized()
    pole = knee_up - dn * knee_up.dot(dn)
    if pole.length < 1e-6: pole = Vector((side * 0, side * 1, 0))
    pole.normalize()
    ca = max(-1, min(1, (a * a + dist * dist - b * b) / (2 * a * dist)))
    P.append(C + dn * a * ca + pole * a * math.sqrt(1 - ca * ca)); P.append(C + dn * dist)
    dr = tars_dir.normalized(); ax = dr.cross(Vector((0, 0, 1)))
    if ax.length < 1e-6: ax = Vector((0, 1, 0))
    ax.normalize()
    if zg is not None:
        # tarsos pousados: o 1º desce até o chão, os outros deitam na pele (ponta encosta)
        h = P[-1].z - zg - 0.035; hz = Vector((dr.x, dr.y, 0)).normalized()
        pit = -math.asin(max(0.0, min(0.95, h / Ls[3])))
        dr = hz * math.cos(pit) + Vector((0, 0, math.sin(pit)))
        for k in range(5):
            P.append(P[-1] + dr * Ls[3 + k])
            dr = (hz * math.cos(math.radians(-3)) + Vector((0, 0, math.sin(math.radians(-3))))) if k < 3 else (hz * math.cos(math.radians(-10)) + Vector((0, 0, math.sin(math.radians(-10)))))
            hz = (Matrix.Rotation(math.radians(curl * 0.6 * (1 if P[0].y > 0 else -1)), 3, "Z") @ hz)
    else:
        for k in range(5):
            P.append(P[-1] + dr * Ls[3 + k]); dr = Matrix.Rotation(math.radians(-curl), 3, ax) @ dr
    dirs = [(P[i + 1] - P[i]) for i in range(len(P) - 1)] + [dr]
    Ms = [Matrix.Translation(P[i]) @ _frame(dirs[i], Vector((0, 0, 1)) if i != 0 else -dirs[1].cross(Vector((0, 0, 1))).cross(dirs[0])).to_4x4() for i in range(len(chain))]
    chain[0].matrix_basis = Ms[0]
    for i in range(1, len(chain)): chain[i].matrix_basis = Ms[i - 1].inverted() @ Ms[i]
    return P
ZG = -1.15      # chão (pele) no espaço do corpo em repouso
def yaw_dir(deg, pitch):
    r, p = math.radians(deg), math.radians(pitch); return Vector((math.cos(r) * math.cos(p), math.sin(r) * math.cos(p), math.sin(p)))
REST = {   # tornozelo (x, |y|, z acima do chão), yaw do tarso, pitch do tarso, curl. Traseiras levantadas (típico do Aedes).
    "1": ((1.45, 0.80, 0.42), 35, -38, 9), "2": ((0.10, 1.45, 0.42), 85, -38, 9), "3": ((-1.55, 0.95, 1.25), 160, 35, -12),
}
def pose_rest(LEGS, which=REST, zg=ZG):
    for key, chain in LEGS.items():
        nm, sd = key[0], key[1]; s = 1 if sd == "L" else -1
        (x, y, z), yw, pt, cu = which[nm]
        solve_leg(chain, Vector((x, s * y, zg + z)), yaw_dir(s * yw, pt), cu, zg=(zg if pt < 0 else None))
def wings_rest(WINGS):
    for sd, h in WINGS.items():
        s = 1 if sd == "L" else -1
        h.rotation_euler = Euler((math.radians(s * 4), math.radians(-6), math.radians(-s * 8)), "XYZ")   # sobre o dorso, uma sobre a outra

if __name__ == "__main__":
    import sys
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root, body, head, prob, abd, LEGS, WINGS = build()
    pose_rest(LEGS); wings_rest(WINGS)
    if a: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[0]))
