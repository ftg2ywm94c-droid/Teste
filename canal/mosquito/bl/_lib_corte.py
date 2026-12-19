# ================================================================ util
def L3(c): return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def sm(x):
    x = np.clip(x, 0.0, 1.0); return x * x * (3 - 2 * x)
def sm1(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def ramp_t(t, a, b): return sm1((t - a) / (b - a))

def node_mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")
def P(nt, **kw):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    for k, v in kw.items(): b.inputs[k].default_value = v
    return b
def rest(nt, scale=(1, 1, 1)):
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_type = "GEOMETRY"; a.attribute_name = "rest"
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale; nt.links.new(a.outputs["Vector"], mp.inputs["Vector"])
    return mp.outputs[0], a.outputs["Vector"]
def noise(nt, co, scale, detail=6, rough=0.6):
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
    nt.links.new(co, n.inputs["Vector"]); return n
def voro(nt, co, scale, feature="F1", rand=1.0):
    v = nt.nodes.new("ShaderNodeTexVoronoi"); v.feature = feature; v.inputs["Scale"].default_value = scale; v.inputs["Randomness"].default_value = rand
    nt.links.new(co, v.inputs["Vector"]); return v
def ramp(nt, inp, stops):
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    while len(e) > 1: e.remove(e[-1])
    e[0].position, e[0].color = stops[0][0], (*L3(stops[0][1]), 1)
    for p, c in stops[1:]: x = e.new(p); x.color = (*L3(c), 1)
    nt.links.new(inp, r.inputs[0]); return r.outputs["Color"]
def mixc(nt, fac, a, b, blend="MIX"):
    n = nt.nodes.new("ShaderNodeMixRGB"); n.blend_type = blend
    for i, x in ((0, fac), (1, a), (2, b)):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        elif isinstance(x, tuple): n.inputs[i].default_value = (*L3(x), 1)
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]
def math_(nt, op, a, b=None, c=None):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]
def value(nt, name, v=0.0):
    n = nt.nodes.new("ShaderNodeValue"); n.name = name; n.outputs[0].default_value = v; return n.outputs[0]
def bump(nt, h, strength, dist):
    b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = dist; nt.links.new(h, b.inputs["Height"]); return b.outputs["Normal"]
def sep(nt, v):
    s = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(v, s.inputs[0]); return s.outputs
def maprange(nt, v, a, b, c=0.0, d=1.0):
    m = nt.nodes.new("ShaderNodeMapRange"); m.inputs["From Min"].default_value = a; m.inputs["From Max"].default_value = b
    m.inputs["To Min"].default_value = c; m.inputs["To Max"].default_value = d; nt.links.new(v, m.inputs["Value"]); return m.outputs["Result"]
def finish(nt, out, b, col, h=None, hs=0.3, hd=0.004):
    nt.links.new(col, b.inputs["Base Color"])
    if h is not None: nt.links.new(bump(nt, h, hs, hd), b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs[0])


def tube_mesh(paths, radii, n=8, ymin=None):
    V = []; F = []
    for path, r in zip(paths, radii):
        Pp = [Vector(p) for p in path]; o = len(V)
        for i, p in enumerate(Pp):
            t = (Pp[min(i + 1, len(Pp) - 1)] - Pp[max(i - 1, 0)])
            t = t.normalized() if t.length > 1e-9 else Vector((0, 0, 1))
            up = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((0, 0, 1))
            a = t.cross(up).normalized(); b2 = a.cross(t).normalized(); rad = r[i] if isinstance(r, (list, tuple)) else r
            for k in range(n):
                th = 2 * math.pi * k / n; q = p + a * rad * math.cos(th) + b2 * rad * math.sin(th)
                if ymin is not None: q.y = max(q.y, ymin)
                V.append(tuple(q))
        for i in range(len(Pp) - 1):
            for k in range(n):
                a0 = o + i * n + k; a1 = o + i * n + (k + 1) % n; F.append((a0, a1, a1 + n, a0 + n))
        F.append(tuple(o + k for k in range(n))[::-1]); F.append(tuple(o + (len(Pp) - 1) * n + k for k in range(n)))
    return V, F
def mesh_obj(name, V, F, mat, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    if smooth: me.shade_smooth()
    me.materials.append(bpy.data.materials[mat]); ob = bpy.data.objects.new(name, me); COL.objects.link(ob); return ob


def cells_mat(name, base, edge, nuc, sx=1.0, sz=1.0, scale=26, basal=False, extra=None):
    m, nt, out = node_mat(name); co, rv = rest(nt, (sx, 1, sz))
    v = voro(nt, co, scale, "DISTANCE_TO_EDGE", 0.85); v1 = voro(nt, co, scale, "F1", 0.85)
    e = ramp(nt, v.outputs["Distance"], [(0.0, edge), (0.06, base), (1.0, base)])
    n = ramp(nt, v1.outputs["Distance"], [(0.0, nuc), (0.2, nuc), (0.27, (1, 1, 1)), (1.0, (1, 1, 1))])
    col = mixc(nt, 1.0, e, n, "MULTIPLY")
    cv = noise(nt, co, 6, 4, 0.5); col = mixc(nt, 0.12, col, cv.outputs["Color"], "OVERLAY")
    if extra: col = extra(nt, col, rv)
    b = P(nt, **{"Roughness": 0.36, "Subsurface Weight": 0.5, "Subsurface Radius": (1.0, 0.55, 0.5), "Subsurface Scale": 0.02, "Coat Weight": 0.25, "Coat Roughness": 0.22})
    h = math_(nt, "MULTIPLY_ADD", v.outputs["Distance"], 1.0, math_(nt, "MULTIPLY", v1.outputs["Distance"], -0.4))
    finish(nt, out, b, col, h, 0.35, 0.006); return m

def simple(name, col, rough, sss=0.0, sssr=(1, 0.4, 0.2), coat=0.3, scale=0.01, nscale=120, emit=None):
    m, nt, out = node_mat(name)
    b = P(nt, **{"Base Color": (*L3(col), 1), "Roughness": rough, "Subsurface Weight": sss, "Subsurface Radius": sssr, "Subsurface Scale": scale, "Coat Weight": coat, "Coat Roughness": 0.1})
    if emit: b.inputs["Emission Color"].default_value = (*L3(emit[0]), 1); b.inputs["Emission Strength"].default_value = emit[1]
    co = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    nt.links.new(bump(nt, noise(nt, co, nscale, 6, 0.6).outputs["Fac"], 0.2, 0.002), b.inputs["Normal"]); nt.links.new(b.outputs[0], out.inputs[0]); return m

REST = {}
def slab(name, x0, x1, ftop, fbot, mat, dx=0.004, ys=(0.0, 0.07, 0.2, YB), mat_top=None, jagged=False):
    nx = max(3, int((x1 - x0) / dx) + 1); xs = np.linspace(x0, x1, nx); ny = len(ys)
    V = []
    for f in (ftop, fbot):
        zz = f(xs)
        for y in ys:
            if jagged:
                u = (xs - x0) / (x1 - x0); xw = xs + jag(x0, y) * (1 - u) + jag(x1, y) * u
            else: xw = xs
            for i in range(nx): V.append((xw[i], y, zz[i]))
    off = nx * ny; F = []; MI = []
    T = lambda j, i: j * nx + i; Bm = lambda j, i: off + j * nx + i
    for j in range(ny - 1):
        for i in range(nx - 1):
            F.append((T(j, i), T(j, i + 1), T(j + 1, i + 1), T(j + 1, i))); MI.append(1)
            F.append((Bm(j, i), Bm(j + 1, i), Bm(j + 1, i + 1), Bm(j, i + 1))); MI.append(0)
    for i in range(nx - 1):
        F.append((T(0, i + 1), T(0, i), Bm(0, i), Bm(0, i + 1))); MI.append(0)
        F.append((T(ny - 1, i), T(ny - 1, i + 1), Bm(ny - 1, i + 1), Bm(ny - 1, i))); MI.append(0)
    for j in range(ny - 1):
        F.append((T(j, 0), T(j + 1, 0), Bm(j + 1, 0), Bm(j, 0))); MI.append(0)
        F.append((T(j + 1, nx - 1), T(j, nx - 1), Bm(j, nx - 1), Bm(j + 1, nx - 1))); MI.append(0)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    me.materials.append(bpy.data.materials[mat]); me.materials.append(bpy.data.materials[mat_top or mat])
    me.polygons.foreach_set("material_index", MI)
    me.shade_smooth()
    at = me.attributes.new("rest", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", np.array(V, dtype=np.float32).ravel())
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob)
    REST[name] = np.array(V, dtype=np.float64)
    return ob
