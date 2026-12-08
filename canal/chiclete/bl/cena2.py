# Peças das cenas 2 a 6 e 8 a 10 (executado no fim de cena.py).

# ================= estômago, esôfago e começo do intestino em corte (vistas por dentro) =================
M['sto_in'] = mat_mucosa('sto_in', [(0.25, (0.74, 0.32, 0.34)), (0.6, (0.9, 0.5, 0.5)), (0.9, (0.97, 0.68, 0.64))], folds=0.9, sss=0.6, fade='STOA')
M['sto_out'] = mat_mucosa('sto_out', [(0.3, (0.86, 0.55, 0.52)), (0.8, (0.96, 0.74, 0.68))], sss=0.6, fade='STOA')
M['sto_cut'] = mat_mucosa('sto_cut', [(0.2, (0.8, 0.38, 0.38)), (0.5, (0.95, 0.72, 0.62)), (0.8, (0.85, 0.45, 0.42))], sss=0.4, fade='STOA')
STW = {'c': -99.0, 'a': 0.0}                                 # onda de contração do estômago (centro em cm, força 0-1)
def r_stoc(s, f):
    r = r_sto(s, f)
    if STW['a'] > 0: r -= STW['a'] * r * 0.36 * math.exp(-((s - STW['c']) / 2.6) ** 2)
    return r
STO_WALL = 0.45
STOC = Tube('sto_cut', STO_PATH, STO_LEN, r_stoc, 48, [M['sto_in'], M['sto_out'], M['sto_cut']], half=True, wall=STO_WALL)
ESOC = Tube('eso_cut', ESO_PATH, ESO_LEN, lambda s, f: 1.15, 24, [M['sto_in'], M['sto_out'], M['sto_cut']], half=True, wall=0.3)
GUTA_C = Tube('gut_acut', _pa, _la, lambda s, f: GUT_R + 0.05 * math.sin(s * 2.4 + f * 3) * 0.3, 40, [M['gut_in'], M['gut_out'], M['gut_cut']], half=True, wall=0.32, ridge=0.12, s_off=-GS0)
GUTB_C = Tube('gut_bout', _pb, _lb, lambda s, f: GUT_R, 20, [M['gut_out']])
for o in (STOC.ob, ESOC.ob, GUTA_C.ob, GUTB_C.ob): o.hide_render = True
def sto_at(s):
    n = len(STO_PATH); x = max(0.0, min(n - 1.001, s / STO_LEN * (n - 1))); i = int(x); u = x - i
    p = STO_PATH[i].lerp(STO_PATH[i + 1], u); T, Fv, Bv = STOC.fr[i]; return p, T, Fv, Bv
def down_in_ring(T):
    d = Vector((0, 0, -1)); d = d - T * d.dot(T); return d.normalized() if d.length > 1e-4 else Vector((0, 0, -1))
def gutfull_at(s):
    """posição no intestino inteiro (s em cm desde o piloro)."""
    n = len(GUT_PATH); x = max(0.0, min(n - 1.001, s / GUT_LEN * (n - 1))); i = int(x); u = x - i
    p = GUT_PATH[i].lerp(GUT_PATH[i + 1], u); T = (GUT_PATH[min(n - 1, i + 1)] - GUT_PATH[i]).normalized()
    Fv = Vector((0, -1, 0)); Fv = (Fv - T * Fv.dot(T)).normalized(); return p, T, Fv, T.cross(Fv)
# fundo do estômago: o ponto mais baixo do caminho (onde fica o suco)
_iz = min(range(len(STO_PATH)), key=lambda i: STO_PATH[i].z)
S_REST = STO_LEN * _iz / (len(STO_PATH) - 1)
_pr, _Tr, _Fr, _Br = sto_at(S_REST)
REST = _pr + down_in_ring(_Tr) * (r_sto(S_REST, 0) - STO_WALL - 0.82) + _Fr * 0.05     # bolinha parada no fundo, um fio à frente do corte
JZ0 = REST.z + 2.6                                           # nível do suco
print('S_REST', round(S_REST, 1), 'REST', tuple(round(c, 1) for c in REST), 'JZ0', round(JZ0, 1))

# ================= suco gástrico: piscina que segue a parede de dentro do estômago =================
def mat_juice(name):
    m, nt, out = node_mat(name)
    tr = N(nt, 'ShaderNodeBsdfTransparent', Color=(*L3((0.86, 0.95, 0.5)), 1))
    pb = P(nt, **{'Base Color': (*L3((0.75, 0.88, 0.35)), 1), 'Roughness': 0.04, 'Coat Weight': 1.0, 'Coat Roughness': 0.02})
    lw = N(nt, 'ShaderNodeLayerWeight', Blend=0.35)
    mx = N(nt, 'ShaderNodeMixShader'); nt.links.new(lw.outputs['Fresnel'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(pb.outputs[0], mx.inputs[2])
    em = N(nt, 'ShaderNodeEmission', Color=(*L3((0.8, 0.95, 0.4)), 1), Strength=0.35)
    ad = N(nt, 'ShaderNodeAddShader'); nt.links.new(mx.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs[0]); return m
M['juice'] = mat_juice('juice')
_V0 = STOC.verts(); _NA = STOC.na; _RING = 2 * _NA
def _inner(V, i): return V[i * _RING + _NA: i * _RING + 2 * _NA]
_rows = [i for i in range(STOC.n) if min(v.z for v in _inner(_V0, i)) < JZ0]
J_I0, J_I1 = max(0, _rows[0] - 1), min(STOC.n - 1, _rows[-1] + 1)
NCH = 10
JLOOP = _NA + NCH - 1
RIP = {'src': [], 't': 0.0}                                  # ondas na superfície: lista de (centro, t0, força)
def juice_pts(V, t):
    pts = []
    for i in range(J_I0, J_I1 + 1):
        inn = _inner(V, i); c = STO_PATH[i]
        loop = [c + (v - c) * 0.985 for v in inn]
        a, b = loop[-1], loop[0]
        loop += [a.lerp(b, k / NCH) for k in range(1, NCH)]
        for p in loop:
            zs = JZ0
            for (q, t0, amp) in RIP['src']:
                dt = t - t0
                if dt <= 0: continue
                r = math.hypot(p.x - q.x, p.y - q.y)
                zs += amp * math.exp(-dt / 0.7) * math.sin(5.0 * r - 14.0 * dt) * sstep(9.0 * dt + 0.6, 9.0 * dt - 0.6, r) * math.exp(-r / 6)
            pts.append(Vector((p.x, p.y, min(p.z, zs))))
    return pts
def _juice_faces():
    F = []; nr = J_I1 - J_I0 + 1
    for r in range(nr - 1):
        a0, a1 = r * JLOOP, (r + 1) * JLOOP
        for k in range(JLOOP):
            k2 = (k + 1) % JLOOP; F.append((a0 + k, a0 + k2, a1 + k2, a1 + k))
    F.append(tuple(range(JLOOP))[::-1]); F.append(tuple((nr - 1) * JLOOP + k for k in range(JLOOP)))
    return F
_jme = bpy.data.meshes.new('juice'); _jme.from_pydata(juice_pts(_V0, 0.0), [], _juice_faces()); _jme.update()
_jme.materials.append(M['juice']); _jme.polygons.foreach_set('use_smooth', [True] * len(_jme.polygons))
JUICE = bpy.data.objects.new('juice', _jme); COL.objects.link(JUICE); JUICE.hide_render = True
def juice_update(t):
    V = [v.co.copy() for v in STOC.ob.data.vertices]
    flat = [c for p in juice_pts(V, t) for c in p]; JUICE.data.vertices.foreach_set('co', flat); JUICE.data.update()
DROPS = []
for k in range(10):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1.0); o = bpy.context.object; o.name = 'drop%d' % k
    bpy.ops.object.shade_smooth(); o.data.materials.append(M['juice']); o.hide_render = True; DROPS.append(o)

# ================= enzimas, açúcar e sabor =================
def mat_enz(name):
    m, nt, out = node_mat(name)
    pb = P(nt, **{'Base Color': (*L3((0.55, 0.92, 0.55)), 1), 'Roughness': 0.25, 'Subsurface Weight': 0.5, 'Subsurface Radius': (0.4, 1.0, 0.4), 'Subsurface Scale': 0.05})
    em = N(nt, 'ShaderNodeEmission', Color=(*L3((0.5, 1.0, 0.55)), 1), Strength=2.2)
    ad = N(nt, 'ShaderNodeAddShader'); nt.links.new(pb.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1])
    tr = N(nt, 'ShaderNodeBsdfTransparent'); mx = N(nt, 'ShaderNodeMixShader'); mx.inputs[0].default_value = 0.25
    nt.links.new(ad.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0]); return m
M['enz'] = mat_enz('enz')
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0); _e = bpy.context.object; bpy.ops.object.shade_smooth()
for v in _e.data.vertices:   # proteína: bolinha irregular, com lóbulos
    n = v.co.normalized(); v.co = n * (1 + 0.22 * vnoise(n.x * 4 + n.z * 3, 1) + 0.15 * vnoise(n.y * 5 - n.x * 2, 6))
ENZ_ME = _e.data; ENZ_ME.materials.append(M['enz']); bpy.data.objects.remove(_e, do_unlink=True)
NENZ = 26
ENZ = []
for k in range(NENZ):
    o = bpy.data.objects.new('enz%d' % k, ENZ_ME); COL.objects.link(o); o.hide_render = True; ENZ.append(o)
m, nt, out = node_mat('sugar')
b = P(nt, **{'Base Color': (*L3((0.97, 0.97, 0.95)), 1), 'Roughness': 0.3, 'Coat Weight': 0.6})
em = N(nt, 'ShaderNodeEmission', Color=(1, 1, 1, 1), Strength=0.8); ad = N(nt, 'ShaderNodeAddShader')
nt.links.new(b.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs[0]); M['sugar'] = m
bpy.ops.mesh.primitive_cube_add(size=1.0); _c = bpy.context.object
bev = _c.modifiers.new('bev', 'BEVEL'); bev.width = 0.06; bev.segments = 2; bpy.ops.object.modifier_apply(modifier='bev')
SUGAR_ME = _c.data; SUGAR_ME.materials.append(M['sugar']); bpy.data.objects.remove(_c, do_unlink=True)
NSUG = 18
SUGAR = []
for k in range(NSUG):
    o = bpy.data.objects.new('sug%d' % k, SUGAR_ME); COL.objects.link(o); o.hide_render = True; SUGAR.append(o)
# sabor: fumaça rosa (volume), a força de cada nuvem vem da cor do objeto (vermelho = densidade)
m, nt, out = node_mat('smoke')
oi = N(nt, 'ShaderNodeObjectInfo'); sp = N(nt, 'ShaderNodeSeparateColor'); nt.links.new(oi.outputs['Color'], sp.inputs[0])
nz = noise(nt, 3.5, 5, 0.6, pos(nt))
gr = N(nt, 'ShaderNodeTexGradient', gradient_type='SPHERICAL'); nt.links.new(N(nt, 'ShaderNodeTexCoord').outputs['Object'], gr.inputs['Vector'])
d = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', nz.outputs['Fac'], gr.outputs['Fac']), sp.outputs['Red']), 9.0)
vol = nt.nodes.new('ShaderNodeVolumePrincipled'); vol.inputs['Color'].default_value = (*L3((1.0, 0.5, 0.72)), 1)
nt.links.new(d, vol.inputs['Density']); vol.inputs['Emission Color'].default_value = (*L3((1.0, 0.45, 0.7)), 1)
nt.links.new(math_(nt, 'MULTIPLY', d, 0.6), vol.inputs['Emission Strength'])
nt.links.new(vol.outputs[0], out.inputs['Volume']); M['smoke'] = m
NSMK = 7
SMOKE = []
for k in range(NSMK):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0); o = bpy.context.object; o.name = 'smoke%d' % k
    o.data.materials.append(M['smoke']); o.hide_render = True; SMOKE.append(o)

# ================= chiclete aberto: metade de trás (com o corte) e metade da frente =================
def mat_gumcut(name):
    """face do corte: fibras cinza emaranhadas (borracha e resina) com um pouco do rosa entre elas."""
    m, nt, out = node_mat(name); co = N(nt, 'ShaderNodeTexCoord').outputs['Object']
    w1 = N(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='DIAGONAL', Scale=5.0, Distortion=14.0, Detail=6.0, **{'Detail Scale': 1.5}); nt.links.new(co, w1.inputs['Vector'])
    rot = N(nt, 'ShaderNodeVectorRotate', rotation_type='Y_AXIS', Angle=1.2); nt.links.new(co, rot.inputs['Vector'])
    w2 = N(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='DIAGONAL', Scale=6.5, Distortion=12.0, Detail=6.0); nt.links.new(rot.outputs[0], w2.inputs['Vector'])
    f1 = ramp(nt, w1.outputs['Fac'], [(0.0, (0, 0, 0)), (0.82, (0, 0, 0)), (0.92, (1, 1, 1))])
    f2 = ramp(nt, w2.outputs['Fac'], [(0.0, (0, 0, 0)), (0.84, (0, 0, 0)), (0.93, (1, 1, 1))])
    s1 = N(nt, 'ShaderNodeSeparateColor'); nt.links.new(f1.outputs['Color'], s1.inputs[0]); s2 = N(nt, 'ShaderNodeSeparateColor'); nt.links.new(f2.outputs['Color'], s2.inputs[0])
    fib = math_(nt, 'MAXIMUM', s1.outputs['Red'], s2.outputs['Red'])
    base = N(nt, 'ShaderNodeMixRGB'); nt.links.new(gval(nt, 'GUMCOL'), base.inputs['Fac'])
    base.inputs['Color1'].default_value = (*L3((0.86, 0.5, 0.64)), 1); base.inputs['Color2'].default_value = (*L3((0.66, 0.56, 0.58)), 1)
    c = N(nt, 'ShaderNodeMixRGB'); nt.links.new(fib, c.inputs['Fac']); nt.links.new(base.outputs[0], c.inputs['Color1']); c.inputs['Color2'].default_value = (*L3((0.84, 0.84, 0.86)), 1)
    b = P(nt, **{'Roughness': 0.55, 'Sheen Weight': 0.5, 'Subsurface Weight': 0.3, 'Subsurface Radius': (1.0, 0.6, 0.6), 'Subsurface Scale': 0.05})
    nt.links.new(c.outputs[0], b.inputs['Base Color']); nt.links.new(bump(nt, fib, 0.6, 0.03).outputs['Normal'], b.inputs['Normal'])
    em = N(nt, 'ShaderNodeEmission', Strength=0.6); nt.links.new(c.outputs[0], em.inputs['Color'])
    ad = N(nt, 'ShaderNodeAddShader'); nt.links.new(b.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs[0]); return m
M['gumcut'] = mat_gumcut('gumcut')
def half_gum(name, back):
    me = GUM.data.copy(); me.name = name; bm = bmesh.new(); bm.from_mesh(me)
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_inner=back, clear_outer=not back)
    edges = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    nf = bmesh.ops.holes_fill(bm, edges=edges, sides=0)['faces']
    bmesh.ops.triangulate(bm, faces=nf)
    for f in bm.faces:
        if abs(f.normal.y) > 0.999 and all(abs(v.co.y) < 1e-4 for v in f.verts): f.material_index = 1; f.smooth = False
    bm.to_mesh(me); bm.free()
    if len(me.materials) < 2: me.materials.append(M['gumcut'])
    o = bpy.data.objects.new(name, me); COL.objects.link(o); o.hide_render = True; return o
GUM_B = half_gum('gum_back', True); GUM_F = half_gum('gum_front', False)
# fibras de verdade sobre o corte (relevo): fios finos emaranhados
m, nt, out = node_mat('fiber'); b = P(nt, **{'Base Color': (*L3((0.86, 0.86, 0.88)), 1), 'Roughness': 0.45, 'Sheen Weight': 0.8})
em = N(nt, 'ShaderNodeEmission', Color=(*L3((0.86, 0.86, 0.88)), 1), Strength=0.5); ad = N(nt, 'ShaderNodeAddShader')
nt.links.new(b.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs[0]); M['fiber'] = m
cu = bpy.data.curves.new('fibers', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.011; cu.bevel_resolution = 2
rng = random.Random(11)
for k in range(34):
    sp = cu.splines.new('NURBS'); npt = 9; sp.points.add(npt - 1)
    a = rng.uniform(0, 2 * math.pi); r0 = 0.62 * math.sqrt(rng.random()); x, z = r0 * math.cos(a), r0 * math.sin(a); h = rng.uniform(0, 2 * math.pi)
    for j in range(npt):
        h += rng.uniform(-0.9, 0.9); x += 0.13 * math.cos(h); z += 0.13 * math.sin(h)
        rr = math.hypot(x / 0.95, z / 0.74)
        if rr > 0.92: x, z = x * 0.92 / rr, z * 0.92 / rr; h += math.pi * 0.6
        sp.points[j].co = (x, -0.012 - 0.008 * math.sin(j * 1.7 + k), z, 1)
    sp.use_endpoint_u = True; sp.order_u = 4
FIB = bpy.data.objects.new('fibers', cu); COL.objects.link(FIB); cu.materials.append(M['fiber']); FIB.parent = GUM_B; FIB.hide_render = True

# ================= saída do intestino: luz branca suave =================
m, nt, out = node_mat('exitlight'); em = N(nt, 'ShaderNodeEmission', Color=(*L3((1.0, 0.98, 0.95)), 1), Strength=6.0); M['exit'] = m
# borda macia: o brilho cai do centro para a borda e some (nada de disco branco de borda dura)
_tc = nt.nodes.new('ShaderNodeTexCoord'); _vl = nt.nodes.new('ShaderNodeVectorMath'); _vl.operation = 'LENGTH'; nt.links.new(_tc.outputs['Object'], _vl.inputs[0])
_mr = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); nt.links.new(_vl.outputs['Value'], _mr.inputs['Value'])
_mr.inputs['From Min'].default_value = 0.0; _mr.inputs['From Max'].default_value = 1.0; _mr.inputs['To Min'].default_value = 1.0; _mr.inputs['To Max'].default_value = 0.0
_tr = N(nt, 'ShaderNodeBsdfTransparent'); _mx = N(nt, 'ShaderNodeMixShader'); nt.links.new(_mr.outputs['Result'], _mx.inputs[0])
nt.links.new(_tr.outputs[0], _mx.inputs[1]); nt.links.new(em.outputs[0], _mx.inputs[2]); nt.links.new(_mx.outputs[0], out.inputs[0])
EXIT_EM = em
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1.0, fill_type='NGON'); EXITD = bpy.context.object; EXITD.name = 'exitdisc'; EXITD.data.materials.append(m); EXITD.hide_render = True
_pe, _Te, _, _ = gut_at(GCUT_LEN - 0.6)
EXITD.scale = (GUT_R * 0.92,) * 3; EXITD.location = _pe; EXITD.rotation_euler = _Te.to_track_quat('Z', 'Y').to_euler()
EXITL = bpy.data.objects.new('exitl', bpy.data.lights.new('exitl', 'POINT')); COL.objects.link(EXITL); EXITL.data.energy = 0.0; EXITL.data.shadow_soft_size = 1.0
EXITL.data.color = (1.0, 0.97, 0.92); EXITL.location = _pe - _Te * 0.5

# ================= palco branco do final (longe do quarto) =================
STAGE = Vector((1500.0, 0.0, 0.0))
m, nt, out = node_mat('stage'); co = pos(nt); n = noise(nt, 0.4, 3, 0.5, co)
col = ramp(nt, n.outputs['Fac'], [(0.3, (0.93, 0.93, 0.94)), (0.7, (0.97, 0.97, 0.97))]); b = P(nt, Roughness=0.45, **{'Coat Weight': 0.3})
nt.links.new(col.outputs['Color'], b.inputs['Base Color']); nt.links.new(b.outputs[0], out.inputs[0])
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); STG = bpy.context.object; STG.name = 'stage'
# chão que sobe em curva no fundo (fundo infinito de estúdio)
_bm = bmesh.new(); prof = []
for k in range(40):
    u = k / 39; yy = -60 + 120 * u
    zz = 0.0 if yy < 10 else 40 * (1 - math.cos(min(1.0, (yy - 10) / 50) * math.pi / 2))
    prof.append((yy, zz))
vs = [[_bm.verts.new((x, y, z)) for (y, z) in prof] for x in (-80, 80)]
for k in range(39): _bm.faces.new((vs[0][k], vs[1][k], vs[1][k + 1], vs[0][k + 1]))
_bm.to_mesh(STG.data); _bm.free(); STG.location = STAGE; STG.data.materials.append(m)
for p in STG.data.polygons: p.use_smooth = True
STG.hide_render = True
SKEY = area('skey', STAGE + Vector((-25, -30, 45)), STAGE, 40, 0.0, (1.0, 0.96, 0.9))
SRIM = area('srim', STAGE + Vector((20, 35, 25)), STAGE, 25, 0.0, (0.85, 0.9, 1.0))
SFILL = area('sfill', STAGE + Vector((35, -30, 15)), STAGE, 50, 0.0, (0.95, 0.95, 1.0))

# ================= mão na barriga (cena 9): IK no antebraço esquerdo =================
HAND_T = bpy.data.objects.new('hand_t', None); COL.objects.link(HAND_T)
HAND_P = bpy.data.objects.new('hand_p', None); COL.objects.link(HAND_P); HAND_P.location = (48, 2, 116)
_ik = RIG.pose.bones['lowerarm_l'].constraints.new('IK'); _ik.target = HAND_T; _ik.pole_target = HAND_P; _ik.chain_count = 2; _ik.influence = 0.0; _ik.pole_angle = 0.0
IK = _ik
# camiseta: os painéis vêm soltos na costura do ombro; soldar os vértices fecha os furinhos
for _o in [o for o in bpy.data.objects if o.type == 'MESH' and 'casualsuit' in o.name]:
    _b = bmesh.new(); _b.from_mesh(_o.data); bmesh.ops.remove_doubles(_b, verts=_b.verts, dist=0.5)
    _b.to_mesh(_o.data); _b.free()
    print('WELD', _o.name, len(_o.data.vertices))
    # camiseta 0,5 cm mais folgada: cobre a pele do ombro quando o braço sobe
    _dm = _o.modifiers.new('folga', 'DISPLACE'); _dm.strength = 0.5; _dm.mid_level = 0.0
    bpy.context.view_layer.objects.active = _o
    while _o.modifiers.find('folga') > _o.modifiers.find('sub') >= 0: bpy.ops.object.modifier_move_up(modifier='folga')
# a mão deita sobre a barriga: aponta para o centro do corpo, quase na horizontal
HAND_A = bpy.data.objects.new('hand_a', None); COL.objects.link(HAND_A); HAND_A.location = (-8, -21, 115)
HTRK = RIG.pose.bones['hand_l'].constraints.new('DAMPED_TRACK'); HTRK.target = HAND_A; HTRK.track_axis = 'TRACK_Y'; HTRK.influence = 0.0
# atributo 'noxr' = peso dos ossos do braço (0 no tronco, 1 no braço e na mão)
_ARMK = ('upperarm', 'lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky')
for _o in [o for o in bpy.data.objects if o.type == 'MESH' and (o.parent == RIG or o is BODY)]:
    _gi = {g.index for g in _o.vertex_groups if any(s in g.name for s in _ARMK)}
    if not _gi: continue
    _at = _o.data.attributes.new('noxr', 'FLOAT', 'POINT')
    _at.data.foreach_set('value', [min(1.0, sum(g.weight for g in v.groups if g.group in _gi)) for v in _o.data.vertices])
CHAR = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == RIG] + [BODY]
CHAR = list(dict.fromkeys(CHAR))
print('CENA2 OK', len(CHAR), 'juice rows', J_I0, J_I1)
