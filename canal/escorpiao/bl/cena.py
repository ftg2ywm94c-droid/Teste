# Cena do escorpião-amarelo no Blender/Cycles (1 unidade = 1 cm).
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'base.py')).read())

# ================= materiais do personagem =================
M = {}
M['skin'] = mat_skin('skin'); M['lips'] = mat_skin('lips', (0.7, 0.4, 0.38))
M['shirt'] = mat_cloth('shirt', (0.2, 0.42, 0.62)); M['pants'] = mat_cloth('pants', (0.2, 0.22, 0.27))

# ================= personagem (MPFB) =================
_before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, '..', '..', 'abelha', 'assets', 'mao_s.glb'))
_new = [o for o in bpy.data.objects if o not in _before]
RIG = [o for o in _new if o.type == 'ARMATURE'][0]; BODY = bpy.data.objects['Human']
for o in _new:
    if o.name.startswith('Icosphere') or 'shoes' in o.name or 'short02' in o.name: bpy.data.objects.remove(o, do_unlink=True)
_new = [o for o in bpy.data.objects if o.type in ('MESH', 'ARMATURE')]
for o in _new:
    for c in o.users_collection: c.objects.unlink(o)
    COL.objects.link(o)
bpy.ops.object.select_all(action='DESELECT')
for o in _new: o.select_set(True)
bpy.context.view_layer.objects.active = RIG
RIG.scale = (100, 100, 100); bpy.context.view_layer.update(); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
SUIT = None
for o in _new:
    if o.type != 'MESH': continue
    for p in o.data.polygons: p.use_smooth = True
    for i, mm in enumerate(list(o.data.materials)):
        nm = mm.name if mm else ''
        if o is BODY: o.data.materials[i] = M['lips'] if 'lips' in nm else M['skin']
        elif 'casualsuit' in o.name: SUIT = o
if SUIT:   # roupa lisa: camiseta em cima, calça escura embaixo (pela altura de cada face na pose de pé)
    SUIT.data.materials.clear(); SUIT.data.materials.append(M['shirt']); SUIT.data.materials.append(M['pants'])
    for p in SUIT.data.polygons: p.material_index = 1 if p.center.z < 96.0 else 0
for o in _new:
    if o.type == 'MESH' and o is not BODY and 'high-poly' not in o.name:
        s = o.modifiers.new('sub', 'SUBSURF'); s.levels = 0; s.render_levels = 1
_sb = BODY.modifiers.new('sub', 'SUBSURF'); _sb.levels = 0; _sb.render_levels = 1
for pb in RIG.pose.bones: pb.rotation_mode = 'QUATERNION'
_bm = bmesh.new(); _bm.from_mesh(BODY.data)
bmesh.ops.remove_doubles(_bm, verts=_bm.verts, dist=1e-4); _bm.verts.ensure_lookup_table()
_seen, _isl = set(), []
for v0 in _bm.verts:
    if v0 in _seen: continue
    st, comp = [v0], []; _seen.add(v0)
    while st:
        x = st.pop(); comp.append(x)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in _seen: _seen.add(y); st.append(y)
    _isl.append(comp)
_isl.sort(key=len)
bmesh.ops.delete(_bm, geom=[v for c in _isl[:-1] for v in c], context='VERTS'); _bm.to_mesh(BODY.data); _bm.free(); BODY.data.update()
CHAR = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == RIG] + [BODY]; CHAR = list(dict.fromkeys(CHAR))
bpy.context.view_layer.update()

# ---- pé direito na pose de repouso (de pé, sola em z~0): moldura do osso do pé e vértices do pé ----
FOOT_REST = (RIG.matrix_world @ RIG.data.bones['foot_r'].matrix_local).copy()
_vg = {g.index: g.name for g in BODY.vertex_groups}
FOOT_V = []
for v in BODY.data.vertices:
    if v.co.x < -4 and v.co.z < 16.0: FOOT_V.append(v.index)
_fz = [BODY.data.vertices[i].co.z for i in FOOT_V]; _fy = [BODY.data.vertices[i].co.y for i in FOOT_V]
FOOT_ZMIN, TOE_Y, HEEL_Y = min(_fz), min(_fy), max(_fy)
print('PE', len(FOOT_V), 'zmin', round(FOOT_ZMIN, 2), 'dedo', round(TOE_Y, 1), 'calcanhar', round(HEEL_Y, 1))

# ================= sentado na beira da cama: IK nas pernas =================
SEAT_DZ = -44.0
RIG.location.z = SEAT_DZ
IKT, IKC = {}, {}
for side, sx in (('l', 1), ('r', -1)):
    t_ = bpy.data.objects.new('ikt_' + side, None); COL.objects.link(t_); p_ = bpy.data.objects.new('ikp_' + side, None); COL.objects.link(p_)
    p_.location = (sx * 16, -80, 60)
    c = RIG.pose.bones['calf_' + side].constraints.new('IK'); c.target = t_; c.pole_target = p_; c.chain_count = 2; c.pole_angle = -math.pi / 2
    IKT[side] = t_; IKC[side] = c
def foot_world(side, Mw):
    """põe o osso do pé (e o tornozelo, pelo IK) na matriz de mundo Mw."""
    IKT[side].location = Mw.to_translation(); bpy.context.view_layer.update()
    pb = RIG.pose.bones['foot_' + side]; pb.matrix = RIG.matrix_world.inverted() @ Mw; bpy.context.view_layer.update()

# ================= tênis: oco do pé (com folga) varrido por todas as poses de entrada =================
SOLE = 2.4                       # altura da sola embaixo do pé
SH_POS = Vector((-27.0, -46.0, 0.0)); SH_ROT = math.radians(-8)
FR_C = Vector((FOOT_REST.to_translation().x, FOOT_REST.to_translation().y, 0.0))
SHOE_M = Matrix.Translation(SH_POS) @ Matrix.Rotation(SH_ROT, 4, 'Z') @ Matrix.Translation(Vector((0, 0, SOLE - FOOT_ZMIN)) - FR_C)   # espaço "de pé" -> mundo
TOE_SPACE = 1.4                  # folga na ponta
STOP_BACK = 4.6                  # o pé para antes do fim: o escorpião está na ponta
LIFT = []                         # (k, quanto subir) para os dedos nunca passarem da palmilha
def lift_at(k):
    if not LIFT: return 0.0
    for (k0, a), (k1, b) in zip(LIFT, LIFT[1:]):
        if k <= k1: return lerp(a, b, (k - k0) / (k1 - k0))
    return LIFT[-1][1]
def foot_off(k):
    """k=0: pé fora, acima do tênis; k=1: pé parado na picada. Espaço 'de pé' (antes de SHOE_M)."""
    back = lerp(17.0, STOP_BACK, k); up = 13.0 * (1 - sstep(0.0, 0.45, k)); pitch = lerp(0.6, 0.36, sstep(0.3, 1.0, k))
    piv = Vector((FR_C.x, TOE_Y + 2.0, FOOT_ZMIN))      # gira em volta dos dedos (calcanhar alto)
    up += lift_at(k)
    return Matrix.Translation(Vector((0, back, up))) @ Matrix.Translation(piv) @ Matrix.Rotation(pitch, 4, 'X') @ Matrix.Translation(-piv)
def foot_pts_eval():
    """vértices do pé de verdade (malha deformada pelo rig), no espaço 'de pé' do tênis."""
    dg = bpy.context.evaluated_depsgraph_get(); ev = BODY.evaluated_get(dg); me = ev.to_mesh(); Mi = SHOE_M.inverted()
    pts = [Mi @ (BODY.matrix_world @ me.vertices[i].co) for i in FOOT_V]; ev.to_mesh_clear(); return pts
def _slices(pts_list, y0, y1, n):
    sl = []
    for j in range(n):
        y = lerp(y0, y1, j / (n - 1)); xs, zs = [], []
        for pts in pts_list:
            for p in pts:
                if abs(p.y - y) < 0.8 and p.z < (30.0 if y < TOE_Y + 11.0 else 9.5): xs.append(p.x); zs.append(p.z)
        sl.append((y, xs, zs))
    return sl
_KS = [0.3 + 0.7 * i / 40 for i in range(41)]
for k in _KS:
    foot_world('r', SHOE_M @ foot_off(k) @ FOOT_REST); LIFT.append((k, max(0.0, FOOT_ZMIN + 0.05 - min(p.z for p in foot_pts_eval()))))
LIFT = [(0.0, LIFT[0][1])] + LIFT
_poses = []
for k in [None] + [0.3 + 0.7 * i / 40 for i in range(41)]:
    foot_world('r', SHOE_M @ (Matrix.Identity(4) if k is None else foot_off(k)) @ FOOT_REST); _poses.append(foot_pts_eval())
TOE_Y = min(p.y for p in _poses[0]); HEEL_Y = max(p.y for p in _poses[0] if p.z < 4.0); print('PE AVALIADO dedo', round(TOE_Y, 1), 'calcanhar', round(HEEL_Y, 1))
_y0, _y1 = TOE_Y - TOE_SPACE, HEEL_Y + 0.8
_raw = _slices(_poses, _y0, _y1, 60)
CAV = []
for y, xs, zs in _raw:
    if xs: CAV.append([y, (min(xs) + max(xs)) / 2, (max(xs) - min(xs)) / 2 + 0.8, max(zs) + 1.0])
    else: CAV.append([y, None, 0.0, 0.0])
for i, c in enumerate(CAV):          # ponta: fecha arredondando (espaço do escorpião)
    if c[1] is None:
        j = next(k for k in range(len(CAV)) if CAV[k][1] is not None); c[1:] = CAV[j][1:]
for _ in range(3):                    # suaviza a forma (sem encolher: só cresce)
    CAV = [[c[0], c[1], max(c[2], (CAV[max(0, i - 1)][2] + CAV[min(len(CAV) - 1, i + 1)][2]) / 2), max(c[3], (CAV[max(0, i - 1)][3] + CAV[min(len(CAV) - 1, i + 1)][3]) / 2)] for i, c in enumerate(CAV)]
ZB = FOOT_ZMIN - 0.35                 # palmilha
def _loft(name, rings_fn, n_ring=40):
    """malha fechada a partir de anéis (lista de listas de Vector), tampada nas pontas."""
    rings = rings_fn(); bm = bmesh.new(); vs = [[bm.verts.new(p) for p in r] for r in rings]
    for a, b in zip(vs, vs[1:]):
        for k in range(len(a)): bm.faces.new((a[k], a[(k + 1) % len(a)], b[(k + 1) % len(a)], b[k]))
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); COL.objects.link(o); return o
def _sect(cx, hw, z0, z1, y, n=40, sq=3.2):
    out = []; cz = (z0 + z1) / 2; hh = (z1 - z0) / 2
    for k in range(n):
        a = 2 * math.pi * k / n; ca, sa = math.cos(a), math.sin(a)
        out.append(Vector((cx + hw * math.copysign(abs(ca) ** (2 / sq), ca), y, cz + hh * math.copysign(abs(sa) ** (2 / sq), sa))))
    return out
def _taper(i, n, m=4):                # pontas arredondadas da forma
    u = min(i, n - 1 - i) / m; return math.sqrt(max(0.05, min(1.0, u)))
def _cav_rings(pad, zpad_bot, zpad_top):
    n = len(CAV); R = []
    for i, (y, cx, hw, zt) in enumerate(CAV):
        tp = _taper(i, n); R.append(_sect(cx, (hw + pad) * tp, ZB - zpad_bot, ZB + (zt - ZB + zpad_top) * (0.55 + 0.45 * tp), y))
    return R
SH_IN = _loft('shoe_in', lambda: _cav_rings(0.0, 0.0, 0.0))
def _out_rings():
    n = len(CAV); R = []; ext = 1.0
    for i in range(n + 4):
        u = (i - 2) / (n - 1); y = lerp(CAV[0][0] - ext, CAV[-1][0] + ext, (i) / (n + 3))
        j = max(0, min(n - 1, int(round((y - CAV[0][0]) / (CAV[-1][0] - CAV[0][0]) * (n - 1)))))
        _, cx, hw, zt = CAV[j]; tp = _taper(i, n + 4, 5)
        R.append(_sect(cx, (hw + 0.85) * tp, ZB - 0.5, ZB + (zt - ZB + 0.75) * (0.6 + 0.4 * tp), y))
    return R
SH_OUT = _loft('shoe_out', _out_rings)
# corte da boca do tênis: tudo acima da linha do colarinho, do meio do pé para trás
def _zc(y):
    u = (y - (TOE_Y + 13.0)) / (HEEL_Y - TOE_Y - 13.0)
    return lerp(ZB + 6.2, ZB + 4.6, sstep(0.0, 0.45, u)) + 2.4 * sstep(0.55, 1.05, u)
_bm = bmesh.new(); prof = [(y, _zc(y)) for y in [lerp(TOE_Y + 12.0, HEEL_Y + 3, k / 30) for k in range(31)]]
prof = [(TOE_Y + 12.0, 60.0)] + prof + [(HEEL_Y + 3, 60.0)]
L_ = [_bm.verts.new((-60, y, z)) for y, z in prof]; R_ = [_bm.verts.new((60, y, z)) for y, z in prof]
for k in range(len(prof)): _bm.faces.new((L_[k], L_[(k + 1) % len(prof)], R_[(k + 1) % len(prof)], R_[k]))
_bm.faces.new(L_[::-1]); _bm.faces.new(R_); bmesh.ops.recalc_face_normals(_bm, faces=_bm.faces)
_cm = bpy.data.meshes.new('shoe_cut'); _bm.to_mesh(_cm); _bm.free(); SH_CUT = bpy.data.objects.new('shoe_cut', _cm); COL.objects.link(SH_CUT)
SHOE = SH_OUT; SHOE.name = 'shoe'
for cutter in (SH_IN, SH_CUT):
    b = SHOE.modifiers.new('b', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = cutter; b.solver = 'EXACT'
    bpy.context.view_layer.objects.active = SHOE; bpy.ops.object.modifier_apply(modifier=b.name)
rm = SHOE.modifiers.new('rm', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.16; bpy.ops.object.modifier_apply(modifier='rm')
smo = SHOE.modifiers.new('sm', 'SMOOTH'); smo.factor = 0.6; smo.iterations = 6; bpy.ops.object.modifier_apply(modifier='sm')
for o in (SH_IN, SH_CUT): bpy.data.objects.remove(o, do_unlink=True)
# sola de borracha (separada, embaixo)
def _sole_rings():
    n = len(CAV); R = []
    for i, (y, cx, hw, zt) in enumerate(CAV):
        tp = _taper(i, n, 3); R.append(_sect(cx, (hw + 1.15) * tp, ZB - SOLE + FOOT_ZMIN - FOOT_ZMIN - 0.0 - (SOLE - 0.35), ZB - 0.25, y, sq=4.0))
    return R
SOLE_O = _loft('sole', _sole_rings)
for p in SHOE.data.polygons: p.use_smooth = True
for p in SOLE_O.data.polygons: p.use_smooth = True
# materiais do tênis: tecido de malha cinza-claro / borracha branca, com raio-X próprio (faixa ao longo do tênis)
def shoe_xr(nt, s):
    co = N(nt, 'ShaderNodeTexCoord').outputs['Object']; sp = N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(co, sp.inputs[0])
    d = math_(nt, 'ABSOLUTE', math_(nt, 'SUBTRACT', sp.outputs['Y'], gval(nt, 'SXC')))
    mr = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); nt.links.new(d, mr.inputs['Value']); hw = gval(nt, 'SXW')
    nt.links.new(hw, mr.inputs['From Max']); nt.links.new(math_(nt, 'MULTIPLY', hw, 0.8), mr.inputs['From Min']); mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
    k = math_(nt, 'MAXIMUM', math_(nt, 'MULTIPLY', mr.outputs['Result'], gval(nt, 'SXA')), gval(nt, 'SXALL'))
    em = N(nt, 'ShaderNodeEmission', Color=(*L3((0.25, 0.45, 0.75)), 1), Strength=1.0); tr = N(nt, 'ShaderNodeBsdfTransparent', Color=(*L3((0.9, 0.95, 1.0)), 1))
    lw = N(nt, 'ShaderNodeLayerWeight', Blend=0.4)
    gf = N(nt, 'ShaderNodeMixShader'); nt.links.new(math_(nt, 'ADD', math_(nt, 'MULTIPLY', lw.outputs['Facing'], 0.3), 0.03), gf.inputs[0])
    nt.links.new(tr.outputs[0], gf.inputs[1]); nt.links.new(em.outputs[0], gf.inputs[2])
    mx = N(nt, 'ShaderNodeMixShader'); nt.links.new(k, mx.inputs[0]); nt.links.new(s, mx.inputs[1]); nt.links.new(gf.outputs[0], mx.inputs[2]); return mx.outputs[0]
def mat_knit(name):
    """cabedal: malha cinza-clara, biqueira e contraforte em camurça cinza, faixa lateral verde-azulada (sem marca)."""
    m, nt, out = node_mat(name); co = N(nt, 'ShaderNodeTexCoord').outputs['Object']; sp = N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(co, sp.inputs[0])
    w1 = N(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='Y', Scale=9.0, Distortion=0.6); nt.links.new(co, w1.inputs['Vector'])
    w2 = N(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='Z', Scale=14.0, Distortion=0.4); nt.links.new(co, w2.inputs['Vector'])
    h = math_(nt, 'MULTIPLY', w1.outputs['Fac'], w2.outputs['Fac']); n = noise(nt, 2.0, 4, 0.5, co)
    knit = ramp(nt, math_(nt, 'ADD', math_(nt, 'MULTIPLY', h, 0.5), math_(nt, 'MULTIPLY', n.outputs['Fac'], 0.5)), [(0.3, (0.7, 0.72, 0.76)), (0.75, (0.86, 0.87, 0.9))])
    def band(v, a, b, soft=0.25):
        r = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); nt.links.new(v, r.inputs['Value']); r.inputs['From Min'].default_value = a; r.inputs['From Max'].default_value = b; return r.outputs['Result']
    toe = math_(nt, 'SUBTRACT', 1.0, band(sp.outputs['Y'], TOE_Y + 3.2, TOE_Y + 3.6))                       # biqueira
    heel = band(sp.outputs['Y'], HEEL_Y - 4.5, HEEL_Y - 4.1)                                                 # contraforte
    zline = math_(nt, 'SUBTRACT', sp.outputs['Z'], math_(nt, 'ADD', math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', sp.outputs['Y'], TOE_Y), 0.13), ZB + 1.6))
    stripe = math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1.0, band(math_(nt, 'ABSOLUTE', zline), 0.45, 0.6)),
                   math_(nt, 'MULTIPLY', band(sp.outputs['Y'], TOE_Y + 6.0, TOE_Y + 7.0), math_(nt, 'SUBTRACT', 1.0, band(sp.outputs['Y'], HEEL_Y - 5.5, HEEL_Y - 4.5))))
    sue = N(nt, 'ShaderNodeMixRGB'); nt.links.new(math_(nt, 'MAXIMUM', toe, heel), sue.inputs['Fac']); nt.links.new(knit.outputs['Color'], sue.inputs['Color1']); sue.inputs['Color2'].default_value = (*L3((0.42, 0.44, 0.48)), 1)
    st = N(nt, 'ShaderNodeMixRGB'); nt.links.new(stripe, st.inputs['Fac']); nt.links.new(sue.outputs[0], st.inputs['Color1']); st.inputs['Color2'].default_value = (*L3((0.12, 0.52, 0.56)), 1)
    seam = math_(nt, 'MULTIPLY', math_(nt, 'ADD', math_(nt, 'MULTIPLY', band(sp.outputs['Y'], TOE_Y + 3.2, TOE_Y + 3.4), 1.0), 0.0), math_(nt, 'SUBTRACT', 1.0, band(sp.outputs['Y'], TOE_Y + 3.4, TOE_Y + 3.6)))
    b = P(nt, **{'Roughness': 0.8, 'Sheen Weight': 0.7, 'Sheen Roughness': 0.35})
    nt.links.new(st.outputs[0], b.inputs['Base Color'])
    hh = math_(nt, 'ADD', math_(nt, 'MULTIPLY', h, math_(nt, 'SUBTRACT', 1.0, math_(nt, 'MAXIMUM', toe, heel))), math_(nt, 'MULTIPLY', seam, -1.0))
    nt.links.new(bump(nt, hh, 0.35, 0.05).outputs['Normal'], b.inputs['Normal'])
    nt.links.new(shoe_xr(nt, b.outputs[0]), out.inputs[0]); return m
def mat_rubber(name):
    m, nt, out = node_mat(name); co = N(nt, 'ShaderNodeTexCoord').outputs['Object']
    vo = N(nt, 'ShaderNodeTexVoronoi', Scale=2.2); nt.links.new(co, vo.inputs['Vector'])
    b = P(nt, **{'Base Color': (*L3((0.94, 0.93, 0.9)), 1), 'Roughness': 0.55, 'Subsurface Weight': 0.15, 'Subsurface Radius': (1, 1, 1), 'Subsurface Scale': 0.05})
    nt.links.new(bump(nt, vo.outputs['Distance'], 0.25, 0.1).outputs['Normal'], b.inputs['Normal'])
    nt.links.new(shoe_xr(nt, b.outputs[0]), out.inputs[0]); return m
SHOE.data.materials.append(mat_knit('knit')); SOLE_O.data.materials.append(mat_rubber('rubber'))
def _cav_at(y):
    j = max(0, min(len(CAV) - 1, int(round((y - CAV[0][0]) / (CAV[-1][0] - CAV[0][0]) * (len(CAV) - 1))))); return CAV[j]
def _curve(name, pts, r, mat):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    sp.use_endpoint_u = True; sp.order_u = min(4, len(pts)); o = bpy.data.objects.new(name, cu); COL.objects.link(o); cu.materials.append(mat); return o
m, nt, out = node_mat('lace'); b = P(nt, **{'Base Color': (*L3((0.95, 0.95, 0.94)), 1), 'Roughness': 0.7, 'Sheen Weight': 0.6})
nt.links.new(shoe_xr(nt, b.outputs[0]), out.inputs[0]); M['lace'] = m
m, nt, out = node_mat('collar'); b = P(nt, **{'Base Color': (*L3((0.42, 0.44, 0.48)), 1), 'Roughness': 0.75, 'Sheen Weight': 0.8})
nt.links.new(shoe_xr(nt, b.outputs[0]), out.inputs[0]); M['collar'] = m
LACES = []
for k in range(5):     # cadarço cruzado em cima do peito do pé (fora do oco: nunca encosta no pé)
    y0 = TOE_Y + 6.2 + k * 1.15; ya, yb = (y0, y0 + 0.9) if k % 2 == 0 else (y0 + 0.9, y0)
    _, cx, hw, zt = _cav_at(y0 + 0.45); ztop = ZB + (zt - ZB + 0.75) + 0.12
    LACES.append(_curve('lace', [(cx - hw * 0.62, ya, ztop - 0.5), (cx - hw * 0.3, (ya * 2 + yb) / 3, ztop + 0.08), (cx + hw * 0.3, (ya + yb * 2) / 3, ztop + 0.08), (cx + hw * 0.62, yb, ztop - 0.5)], 0.17, M['lace']))
_rim = []                # gola acolchoada contornando a boca do tênis
for side in (-1, 1):
    ys = [lerp(TOE_Y + 12.4, HEEL_Y + 0.3, i / 16) for i in range(17)]
    pts = [(_cav_at(y)[1] + side * (_cav_at(y)[2] + 0.5 * _taper(min(16, i + 40), 60)), y, _zc(y) - 0.05) for i, y in enumerate(ys)]
    _rim.append(pts)
_, cxh, hwh, _ = _cav_at(HEEL_Y + 0.3)
COLLAR = _curve('collar', _rim[0] + [(cxh, HEEL_Y + 1.25, _zc(HEEL_Y + 0.3) - 0.05)] + _rim[1][::-1], 0.5, M['collar'])
SHOE_PARTS = [SHOE, SOLE_O, COLLAR, *LACES]
for o in SHOE_PARTS: o.matrix_world = SHOE_M
# BVH do tênis (para conferir que o pé nunca atravessa a malha)
def shoe_bvh():
    bms = []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in SHOE_PARTS:
        ev = o.evaluated_get(dg); me = ev.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world); ev.to_mesh_clear(); bms.append(bm)
    return [BVHTree.FromBMesh(b) for b in bms]
def inside(bvh, p):
    n = 0; d = Vector((0.31, 0.17, 0.93)).normalized(); q = p.copy()
    for _ in range(40):
        hit = bvh.ray_cast(q, d)
        if hit[0] is None: break
        n += 1; q = hit[0] + d * 1e-4
    return n % 2 == 1

# ================= escorpião-amarelo (Tityus serrulatus) =================
def mat_chitin(name, c0, c1, dark_end=None, sss=0.25):
    m, nt, out = node_mat(name); co = N(nt, 'ShaderNodeTexCoord').outputs['Object']; n = noise(nt, 9.0, 5, 0.55, co)
    col = ramp(nt, n.outputs['Fac'], [(0.35, c0), (0.7, c1)])
    cc = col.outputs['Color']
    if dark_end:            # escurece para a ponta (gradiente ao longo do segmento, eixo X local)
        sp = N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(co, sp.inputs[0]); g = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        nt.links.new(sp.outputs['X'], g.inputs['Value']); g.inputs['From Min'].default_value = dark_end[0]; g.inputs['From Max'].default_value = dark_end[1]
        mx = N(nt, 'ShaderNodeMixRGB'); nt.links.new(g.outputs['Result'], mx.inputs['Fac']); nt.links.new(cc, mx.inputs['Color1']); mx.inputs['Color2'].default_value = (*L3(dark_end[2]), 1); cc = mx.outputs[0]
    gr = N(nt, 'ShaderNodeTexVoronoi', Scale=60.0); nt.links.new(co, gr.inputs['Vector'])           # granulação da quitina
    h = math_(nt, 'ADD', math_(nt, 'MULTIPLY', gr.outputs['Distance'], 0.6), math_(nt, 'MULTIPLY', n.outputs['Fac'], 0.4))
    rg = N(nt, 'ShaderNodeMapRange'); rg.inputs['To Min'].default_value = 0.28; rg.inputs['To Max'].default_value = 0.5; nt.links.new(n.outputs['Fac'], rg.inputs['Value'])
    b = P(nt, **{'Subsurface Weight': sss, 'Subsurface Radius': (1.0, 0.7, 0.25), 'Subsurface Scale': 0.04, 'Coat Weight': 0.55, 'Coat Roughness': 0.18, 'Specular IOR Level': 0.45})
    nt.links.new(cc, b.inputs['Base Color']); nt.links.new(rg.outputs['Result'], b.inputs['Roughness']); nt.links.new(bump(nt, h, 0.18, 0.01).outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0]); return m
YEL0, YEL1 = (0.8, 0.6, 0.18), (0.93, 0.78, 0.36)
M['sc_yel'] = mat_chitin('sc_yel', YEL0, YEL1)
M['sc_trunk'] = mat_chitin('sc_trunk', (0.2, 0.15, 0.07), (0.34, 0.26, 0.12), sss=0.05)
M['sc_v'] = mat_chitin('sc_v', YEL0, YEL1, dark_end=(-0.2, 0.9, (0.18, 0.1, 0.05)))      # 5º anel escurece no fim (como no animal)
M['sc_tel'] = mat_chitin('sc_tel', YEL0, YEL1, dark_end=(0.35, 0.8, (0.08, 0.04, 0.03)))  # ferrão com ponta escura
m, nt, out = node_mat('sc_eye'); b = P(nt, **{'Base Color': (0.01, 0.01, 0.01, 1), 'Roughness': 0.05, 'Coat Weight': 1.0}); nt.links.new(b.outputs[0], out.inputs[0]); M['sc_eye'] = m
def seg_mesh(name, L, W, H, taper=1.0, sq=2.6, rings=14, segs=20, x0=0.0, arch=0.0):
    """segmento: elipsoide meio quadrado que vai de x=x0 até x0+L, largura W, altura H, afinando (taper) para a ponta."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co; u = (x + 1) / 2; w = lerp(1.0, taper, u)
        sy = math.copysign(abs(y) ** (2 / sq), y); sz = math.copysign(abs(z) ** (2 / sq), z)
        v.co = Vector((x0 + u * L, sy * W / 2 * w, sz * H / 2 * w + arch * math.sin(u * math.pi)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me
def add_part(name, me, mat, parent, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, me); COL.objects.link(o); me.materials.append(mat); o.parent = parent; o.location = loc; o.rotation_mode = 'XYZ'; return o
def teeth(me, xs, y, zt, size, back=True):
    """serrilha: dentinhos cônicos na quilha de cima (marca do T. serrulatus)."""
    bm = bmesh.new(); bm.from_mesh(me)
    for i, x in enumerate(xs):
        s = size * (0.6 + 0.4 * i / max(1, len(xs) - 1))
        for yy in (y, -y):
            r = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=s * 0.55, radius2=0.0, depth=s * 1.4)
            M_ = Matrix.Translation((x, yy, zt + s * 0.5)) @ Matrix.Rotation(-0.6 if back else 0.6, 4, 'Y')
            bmesh.ops.transform(bm, matrix=M_, verts=r['verts'])
    bm.to_mesh(me); bm.free()
SCORP = bpy.data.objects.new('scorpion', None); COL.objects.link(SCORP)
SC_SCALE = 1.35
SC = {}
# prossoma (carapaça), olhos
car = add_part('sc_car', seg_mesh('car', 0.6, 0.58, 0.2, taper=0.62, sq=3.0), M['sc_trunk'], SCORP, (-0.3, 0, 0.32))
for (x, y, z, r) in ((0.33, 0.045, 0.12, 0.028), (0.33, -0.045, 0.12, 0.028), (0.55, 0.13, 0.06, 0.016), (0.55, -0.13, 0.06, 0.016), (0.53, 0.15, 0.05, 0.014), (0.53, -0.15, 0.05, 0.014)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r); me = bpy.data.meshes.new('eye'); bm.to_mesh(me); bm.free(); add_part('sc_eye', me, M['sc_eye'], car, (x, y, z))
for s_ in (1, -1):   # quelíceras
    add_part('sc_chel', seg_mesh('chel', 0.16, 0.08, 0.07, taper=0.6), M['sc_yel'], car, (0.58, 0.05 * s_, 0.0))
# mesossoma: 7 placas que se sobrepõem
mes = []; x = -0.3
for k in range(7):
    L = 0.24 if k < 6 else 0.3; W = [0.62, 0.66, 0.68, 0.68, 0.66, 0.6, 0.5][k]
    me = seg_mesh('ter%d' % k, L + 0.16, W, 0.22, taper=0.97 if k < 6 else 0.6, sq=4.5)
    o = add_part('sc_ter%d' % k, me, M['sc_trunk'], SCORP, (x - L - 0.04, 0, 0.32 + 0.004 * k)); mes.append(o); x -= L
# metassoma (cauda): 5 anéis + télson. Cada anel aponta para +X local; a raiz gira 180° para trás.
TAIL = []; tail_root = bpy.data.objects.new('sc_tailroot', None); COL.objects.link(tail_root); tail_root.parent = SCORP
tail_root.location = (x + 0.05, 0, 0.34); tail_root.rotation_mode = 'XYZ'; tail_root.rotation_euler = (0, 0, math.pi)
par = tail_root
for k, (L, W) in enumerate(((0.42, 0.26), (0.46, 0.25), (0.5, 0.24), (0.54, 0.24), (0.62, 0.25))):
    me = seg_mesh('met%d' % k, L, W, W * 0.92, taper=0.92, sq=3.4)
    if k in (2, 3): teeth(me, [L * f for f in (0.45, 0.62, 0.78, 0.92)], W * 0.28, W * 0.42, 0.06 + 0.015 * k)
    o = add_part('sc_met%d' % k, me, M['sc_v'] if k == 4 else M['sc_yel'], par, (0.0 if k == 0 else TAIL[-1][1], 0, 0)); TAIL.append((o, L)); par = o
# télson: vesícula + acúleo curvo + dentinho embaixo do ferrão (tubérculo subaculear)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=1.0)
for v in bm.verts:
    x_, y_, z_ = v.co; u = (x_ + 1) / 2; v.co = Vector((u * 0.42, y_ * 0.13, z_ * 0.12 - 0.02 * math.sin(u * math.pi)))
r = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.07, radius2=0.004, depth=0.34)
for v in r['verts']:
    zz = v.co.z + 0.17; u = zz / 0.34; v.co = Vector((0.4 + u * 0.22, v.co.y, v.co.x - 0.18 * u * u))    # curvado para baixo
r2 = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.035, radius2=0.0, depth=0.09)
bmesh.ops.transform(bm, matrix=Matrix.Translation((0.36, 0, -0.12)) @ Matrix.Rotation(math.pi * 0.85, 4, 'Y'), verts=r2['verts'])
tme = bpy.data.meshes.new('tel'); bm.to_mesh(tme); bm.free()
for p in tme.polygons: p.use_smooth = True
TEL = add_part('sc_tel', tme, M['sc_tel'], par, (TAIL[-1][1], 0, 0)); TAIL.append((TEL, 0.62))
# pedipalpos (pinças finas)
PALP = {}
for s_ in (1, -1):
    fe = add_part('sc_pfe', seg_mesh('pfe', 0.55, 0.13, 0.11, taper=0.9), M['sc_yel'], car, (0.5, 0.17 * s_, 0.0))
    pa = add_part('sc_ppa', seg_mesh('ppa', 0.55, 0.14, 0.12, taper=0.9), M['sc_yel'], fe, (0.55, 0, 0))
    ha = add_part('sc_pha', seg_mesh('pha', 0.36, 0.19, 0.16, taper=0.7), M['sc_yel'], pa, (0.55, 0, 0))
    f1 = add_part('sc_pf1', seg_mesh('pf1', 0.46, 0.065, 0.06, taper=0.25, arch=0.0), M['sc_v'], ha, (0.32, 0.025 * s_, 0))
    f2 = add_part('sc_pf2', seg_mesh('pf2', 0.48, 0.065, 0.06, taper=0.25), M['sc_v'], ha, (0.3, -0.03 * s_, 0))
    PALP[s_] = (fe, pa, ha, f1, f2)
# patas: 4 pares
LEGS = {}
for s_ in (1, -1):
    for k in range(4):
        x_at = [0.12, -0.05, -0.22, -0.4][k]
        cx = add_part('sc_lcx', seg_mesh('lcx', 0.12, 0.1, 0.08), M['sc_yel'], SCORP, (x_at, 0.26 * s_, 0.28))
        fe = add_part('sc_lfe', seg_mesh('lfe', 0.42 + 0.04 * k, 0.11, 0.09, taper=0.9), M['sc_yel'], cx, (0.1, 0, 0))
        pa = add_part('sc_lpa', seg_mesh('lpa', 0.32, 0.1, 0.085, taper=0.9), M['sc_yel'], fe, (0.42 + 0.04 * k, 0, 0))
        ti = add_part('sc_lti', seg_mesh('lti', 0.34 + 0.04 * k, 0.085, 0.075, taper=0.85), M['sc_yel'], pa, (0.32, 0, 0))
        ta = add_part('sc_lta', seg_mesh('lta', 0.3, 0.06, 0.05, taper=0.5), M['sc_yel'], ti, (0.34 + 0.04 * k, 0, 0))
        LEGS[(s_, k)] = (cx, fe, pa, ti, ta)
# cerdas (pelos finos) nas patas, pinças e cauda
SCPARTS = [o for o in bpy.data.objects if o.name.startswith('sc_')]
m, nt, out = node_mat('seta'); b = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); b.parametrization = 'COLOR'; b.inputs['Color'].default_value = (*L3((0.9, 0.78, 0.45)), 1)
nt.links.new(b.outputs[0], out.inputs[0]); M['seta'] = m
for o in SCPARTS:
    if o.type != 'MESH' or not any(t in o.name for t in ('lfe', 'lpa', 'lti', 'pfe', 'ppa', 'pha', 'met')): continue
    o.data.materials.append(M['seta']); ps = o.modifiers.new('hair', 'PARTICLE_SYSTEM'); st_ = ps.particle_system.settings
    st_.type = 'HAIR'; st_.count = 14; st_.hair_length = 0.09; st_.material = len(o.data.materials); st_.root_radius = 0.004; st_.tip_radius = 0.0005
    st_.use_advanced_hair = True; st_.factor_random = 0.3; st_.child_type = 'NONE'; ps.particle_system.seed = hash(o.name) % 1000
def sc_pose(tail=None, palp=0.0, legs_ph=None, strike=0.0):
    """pose do escorpião. tail: ângulos de flexão de cada anel (rad). strike 0-1: chicotada para a frente."""
    base = [0.35, 0.6, 0.65, 0.65, 0.7, 0.8] if tail is None else tail
    st = [lerp(a, b, strike) for a, b in zip(base, [1.3, 1.3, 0.44, -0.12, 0.13, 0.26])]
    for (o, L), a in zip(TAIL, st): o.rotation_euler = (0, -a, 0)
    for s_, (fe, pa, ha, f1, f2) in PALP.items():
        fe.rotation_euler = (0, -0.25 - 0.2 * palp, s_ * (0.95 - 0.25 * palp)); pa.rotation_euler = (0, 0.1, -s_ * (1.9 - 0.3 * palp)); ha.rotation_euler = (0, 0.05, s_ * (0.85 - 0.2 * palp))
        f1.rotation_euler = (0, 0, -s_ * 0.08 * (1 - palp)); f2.rotation_euler = (0, 0, s_ * 0.12 * (1 - palp) + s_ * 0.02)
    for (s_, k), (cx, fe, pa, ti, ta) in LEGS.items():
        ph = 0.0 if legs_ph is None else legs_ph[(s_, k)]
        yaw = [0.55, 0.15, -0.3, -0.65][k] + 0.18 * math.sin(ph)
        lift = 0.25 * max(0.0, math.sin(ph + math.pi / 2))
        cx.rotation_euler = (0, 0, s_ * (math.pi / 2 - yaw))
        fe.rotation_euler = (0, -0.75 - lift, 0); pa.rotation_euler = (0, 0.9, 0); ti.rotation_euler = (0, 0.45 + 0.3 * lift, 0); ta.rotation_euler = (0, 0.35, 0)
sc_pose()

# ================= quarto: chão de madeira, cama, parede com janela =================
def mat_wood(name):
    m, nt, out = node_mat(name); co = pos(nt)
    sp = N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(co, sp.inputs[0]); plank = math_(nt, 'FLOOR', math_(nt, 'DIVIDE', sp.outputs['X'], 14.0))
    off = N(nt, 'ShaderNodeCombineXYZ'); nt.links.new(math_(nt, 'MULTIPLY', plank, 37.3), off.inputs['Y']); vs = N(nt, 'ShaderNodeVectorMath', operation='ADD'); nt.links.new(co, vs.inputs[0]); nt.links.new(off.outputs[0], vs.inputs[1])
    sc_ = N(nt, 'ShaderNodeMapping'); sc_.inputs['Scale'].default_value = (6.0, 0.25, 6.0); nt.links.new(vs.outputs[0], sc_.inputs['Vector'])
    gn = noise(nt, 0.6, 6, 0.6, sc_.outputs[0]); rn = N(nt, 'ShaderNodeTexWhiteNoise', noise_dimensions='1D'); nt.links.new(plank, rn.inputs['W'])
    col = ramp(nt, gn.outputs['Fac'], [(0.3, (0.62, 0.44, 0.28)), (0.7, (0.78, 0.6, 0.42))])
    mx = N(nt, 'ShaderNodeMixRGB', blend_type='MULTIPLY'); mx.inputs['Fac'].default_value = 0.25; nt.links.new(col.outputs['Color'], mx.inputs['Color1']); nt.links.new(rn.outputs['Color'], mx.inputs['Color2'])
    gap = math_(nt, 'LESS_THAN', math_(nt, 'FRACT', math_(nt, 'DIVIDE', sp.outputs['X'], 14.0)), 0.012)
    b = P(nt, **{'Roughness': 0.45, 'Coat Weight': 0.3, 'Coat Roughness': 0.2}); nt.links.new(mx.outputs[0], b.inputs['Base Color'])
    nt.links.new(bump(nt, math_(nt, 'ADD', math_(nt, 'MULTIPLY', gn.outputs['Fac'], 0.3), math_(nt, 'MULTIPLY', gap, -1.0)), 0.3, 0.1).outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0]); return m
bpy.ops.mesh.primitive_plane_add(size=800, location=(0, 0, 0)); FLOOR = bpy.context.object; FLOOR.name = 'floor'; FLOOR.data.materials.append(mat_wood('wood'))
def plain(name, col, rough=0.8, sheen=0.0):
    m, nt, out = node_mat(name); co = pos(nt); n = noise(nt, 0.08, 4, 0.5, co)
    c = ramp(nt, n.outputs['Fac'], [(0.3, tuple(x * 0.95 for x in col)), (0.7, col)]); b = P(nt, Roughness=rough, **{'Sheen Weight': sheen})
    nt.links.new(c.outputs['Color'], b.inputs['Base Color']); nt.links.new(b.outputs[0], out.inputs[0]); return m
def box(name, size, loc, mat, bevel=1.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = size
    bpy.context.view_layer.update(); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = bevel; bv.segments = 4; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
BED = box('bed', (200, 150, 30), (-10, 75, 38), plain('sheet', (0.94, 0.94, 0.95), 0.9, 0.5), 4.0)
BEDF = box('bedframe', (204, 154, 22), (-10, 75, 13), plain('bedwood', (0.72, 0.56, 0.4), 0.5), 1.5)
bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 260, 200), rotation=(math.pi / 2, 0, 0)); WALL = bpy.context.object; WALL.name = 'wall'; WALL.data.materials.append(plain('wallp', (0.9, 0.88, 0.84)))
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; bgn = W.node_tree.nodes['Background']
bgn.inputs['Color'].default_value = (*L3((0.86, 0.9, 0.95)), 1); bgn.inputs['Strength'].default_value = 0.6

# ================= criança (cena 7): órgãos, vasos com o veneno, relógio, tênis pequeno =================
KID = Vector((300.0, 0.0, 0.0)); KS = 0.6
KIDE = bpy.data.objects.new('kid_space', None); COL.objects.link(KIDE); KIDE.location = KID; KIDE.scale = (KS, KS, KS)
def mat_organ(name, c0, c1, glow, alpha=1.0, sss=0.5, venom=None, folds=0.0):
    """órgão no raio-X: material realista com brilho próprio. venom=(chave G, modo): o veneno âmbar toma conta."""
    m, nt, out = node_mat(name); co = N(nt, 'ShaderNodeTexCoord').outputs['Object']; n = noise(nt, 0.8, 6, 0.6, co)
    src = n.outputs['Fac']
    if folds:
        vo = N(nt, 'ShaderNodeTexVoronoi', Scale=folds); nt.links.new(co, vo.inputs['Vector']); src = math_(nt, 'ADD', math_(nt, 'MULTIPLY', src, 0.6), math_(nt, 'MULTIPLY', vo.outputs['Distance'], 0.5))
    col = ramp(nt, src, [(0.3, c0), (0.75, c1)]); cc = col.outputs['Color']
    if venom:
        key, mode = venom
        if mode == 'uv':      # frente do veneno avança ao longo do vaso (u = 0 no começo)
            uv = N(nt, 'ShaderNodeUVMap', uv_map='U'); sp = N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs[0], sp.inputs[0]); d = sp.outputs['X']
            k = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); nt.links.new(d, k.inputs['Value']); nt.links.new(gval(nt, key), k.inputs['From Max'])
            nt.links.new(math_(nt, 'SUBTRACT', gval(nt, key), 0.04), k.inputs['From Min']); k.inputs['To Min'].default_value = 1.0; k.inputs['To Max'].default_value = 0.0
        else:                 # espalha a partir do centro do objeto
            k = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); gr = N(nt, 'ShaderNodeVectorMath', operation='LENGTH'); nt.links.new(co, gr.inputs[0])
            nt.links.new(math_(nt, 'MULTIPLY', gval(nt, key), 1.15), k.inputs['Value']); nt.links.new(gr.outputs['Value'], k.inputs['From Min'])
            nt.links.new(math_(nt, 'ADD', gr.outputs['Value'], 0.25), k.inputs['From Max'])
        mx = N(nt, 'ShaderNodeMixRGB'); nt.links.new(k.outputs['Result'], mx.inputs['Fac']); nt.links.new(cc, mx.inputs['Color1']); mx.inputs['Color2'].default_value = (*L3((1.0, 0.5, 0.05)), 1); cc = mx.outputs[0]
        gl = N(nt, 'ShaderNodeMapRange'); nt.links.new(k.outputs['Result'], gl.inputs['Value']); gl.inputs['To Min'].default_value = glow; gl.inputs['To Max'].default_value = glow + 2.5; gs = gl.outputs['Result']
    else: gs = glow
    b = P(nt, **{'Roughness': 0.35, 'Subsurface Weight': sss, 'Subsurface Radius': (1.0, 0.35, 0.25), 'Subsurface Scale': 0.2, 'Coat Weight': 0.6, 'Coat Roughness': 0.1})
    nt.links.new(cc, b.inputs['Base Color']); nt.links.new(bump(nt, src, 0.3, 0.2).outputs['Normal'], b.inputs['Normal'])
    em = N(nt, 'ShaderNodeEmission'); nt.links.new(cc, em.inputs['Color'])
    if isinstance(gs, float): em.inputs['Strength'].default_value = gs
    else: nt.links.new(gs, em.inputs['Strength'])
    ad = N(nt, 'ShaderNodeAddShader'); nt.links.new(b.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); s = ad.outputs[0]
    if alpha < 1:
        tr = N(nt, 'ShaderNodeBsdfTransparent'); mx2 = N(nt, 'ShaderNodeMixShader'); mx2.inputs[0].default_value = 1 - alpha; nt.links.new(s, mx2.inputs[1]); nt.links.new(tr.outputs[0], mx2.inputs[2]); s = mx2.outputs[0]
    nt.links.new(s, out.inputs[0]); return m
def blob(name, pts_r, mat, parent, res=0.9):
    """forma orgânica: união de esferas (metaballs) convertida em malha."""
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res * 0.6
    for (p, r) in pts_r: e = mb.elements.new(); e.co = p; e.radius = r
    o = bpy.data.objects.new(name, mb); COL.objects.link(o); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o, do_unlink=True); bpy.data.metaballs.remove(mb)
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob); me.materials.append(mat); ob.parent = parent; return ob
# posições no corpo adulto de pé (o espaço da criança escala tudo por KS)
HC = Vector((2.0, -5.5, 131.0))                                  # centro do coração (um pouco para a esquerda do corpo = +X)
M['heart'] = mat_organ('heart', (0.62, 0.12, 0.14), (0.82, 0.25, 0.24), 1.2, venom=('HA', 'center'))
HEART = blob('heart', [(Vector((0, 0, 0)), 4.6), (Vector((2.0, -0.8, -2.6)), 3.9), (Vector((3.3, -0.5, -4.6)), 2.4), (Vector((-2.3, 0.4, 1.8)), 3.1), (Vector((1.5, 1.0, 2.8)), 2.8)], M['heart'], KIDE)
HEART.location = HC; HEART.rotation_euler = (0.2, -0.35, 0.3)
M['lung'] = mat_organ('lung', (0.86, 0.5, 0.52), (0.97, 0.7, 0.7), 1.0, alpha=0.78, venom=('LA', 'center'), folds=4.0)
LUNGS = []
for s_, shift in ((1, 0.0), (-1, 0.0)):
    pts = []
    for k in range(9):
        z = 124 + 2.6 * k; w = 5.2 * math.sin(math.pi * (k + 1) / 10) ** 0.6
        pts.append((Vector((s_ * (8.5 - 0.15 * k), -3.0, z - 131.0)), w)); pts.append((Vector((s_ * (11.0 - 0.3 * k), -1.0, z - 131.0)), w * 0.85))
    if s_ == 1: pts = [(p + Vector((0.8, 0, 0)), r * (0.8 if p.z < 0 and abs(p.x) < 9.5 else 1.0)) for p, r in pts]   # recorte do coração no pulmão esquerdo
    o = blob('lung', pts, M['lung'], KIDE, 1.2); o.location = Vector((0, 0, 131.0)); LUNGS.append(o)
def vessel(name, pts, r0, r1, mat, parent, n=120):
    path, Ln = spline(pts, n); fr = frames(path); bm = bmesh.new(); uvl = bm.loops.layers.uv.new('U'); na = 12; rings = []
    for i, p in enumerate(path):
        T, F, B = fr[i]; r = lerp(r0, r1, i / (n - 1)); rings.append([bm.verts.new(p + (F * math.cos(2 * math.pi * k / na) + B * math.sin(2 * math.pi * k / na)) * r) for k in range(na)])
    for i in range(n - 1):
        for k in range(na):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % na], rings[i + 1][(k + 1) % na], rings[i + 1][k]))
            for lp, (ii, kk) in zip(f.loops, ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))): lp[uvl].uv = (ii / (n - 1), kk / na)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); COL.objects.link(o); me.materials.append(mat); o.parent = parent; return o
M['ivc'] = mat_organ('ivc', (0.45, 0.06, 0.08), (0.6, 0.1, 0.12), 1.3, venom=('VF1', 'uv'))
M['pa'] = mat_organ('pa', (0.45, 0.06, 0.08), (0.6, 0.1, 0.12), 1.3, venom=('VF2', 'uv'))
VESS = []
VESS.append(vessel('ivc', [(-2.5, -3.5, 92), (-2.2, -3.8, 102), (-2.0, -4.5, 112), (-1.8, -5.0, 121), (-0.5, -5.5, 127.5)], 1.15, 1.25, M['ivc'], KIDE))   # veia cava inferior: do quadril até o coração
for sx in (1, -1):   # veias ilíacas: das pernas até a cava
    VESS.append(vessel('iliac', [(sx * 9.0, -4.5, 78), (sx * 7.0, -4.2, 84), (sx * 3.5, -3.7, 89.5), (-2.5, -3.5, 92.5)], 0.8, 1.05, M['ivc'], KIDE))
for s_ in (1, -1):   # artérias pulmonares: do coração até os pulmões
    VESS.append(vessel('pa', [(0.5, -6.0, 133.5), (s_ * 3.0, -5.0, 135.0), (s_ * 6.0, -3.5, 134.0), (s_ * 8.5, -2.5, 132.0), (s_ * 9.5, -2.0, 128.5)], 0.9, 0.6, M['pa'], KIDE))
# relógio de parede translúcido (sem números legíveis) atrás do tronco
m, nt, out = node_mat('clockface'); em = N(nt, 'ShaderNodeEmission', Color=(*L3((0.92, 0.95, 1.0)), 1), Strength=0.9); tr = N(nt, 'ShaderNodeBsdfTransparent')
mx = N(nt, 'ShaderNodeMixShader'); mx.inputs[0].default_value = 0.55; nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0]); M['clockface'] = m
m, nt, out = node_mat('clockink'); em = N(nt, 'ShaderNodeEmission', Color=(*L3((0.15, 0.2, 0.3)), 1), Strength=1.0); nt.links.new(em.outputs[0], out.inputs[0]); M['clockink'] = m
CLOCK = bpy.data.objects.new('clock', None); COL.objects.link(CLOCK)
bpy.ops.mesh.primitive_circle_add(vertices=96, radius=1.0, fill_type='NGON'); cf = bpy.context.object; cf.name = 'clock_face'; cf.data.materials.append(M['clockface']); cf.parent = CLOCK
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.035, major_segments=96, minor_segments=12); rim = bpy.context.object; rim.data.materials.append(M['clockink']); rim.parent = CLOCK
TICKS = []
for k in range(12):
    a = 2 * math.pi * k / 12; o = box('tick', (0.02, 0.012, 0.1 if k % 3 else 0.16), (0.88 * math.sin(a), 0, 0.88 * math.cos(a)), M['clockink'], 0.0)
    o.rotation_euler = (0, a, 0); o.parent = CLOCK; o.location = (0.88 * math.sin(a), -0.01, 0.88 * math.cos(a)); TICKS.append(o)
for o in [cf, rim]: o.rotation_euler = (math.pi / 2, 0, 0)
HANDS = []
for L, w in ((0.55, 0.045), (0.8, 0.03)):
    bpy.ops.mesh.primitive_cube_add(size=1); h = bpy.context.object; h.name = 'hand'
    for v in h.data.vertices: v.co = Vector((v.co.x * w, v.co.y * 0.01, (v.co.z + 0.5) * L - 0.08))
    h.data.materials.append(M['clockink']); h.parent = CLOCK; h.location = (0, -0.03, 0); h.rotation_mode = 'XYZ'; HANDS.append(h)
CLOCK_PARTS = [cf, rim] + TICKS + HANDS
for o in CLOCK_PARTS: o.hide_render = True
def clock_set(loc, R, hours):
    CLOCK.location = loc; CLOCK.scale = (R, R, R)
    HANDS[0].rotation_euler = (0, 2 * math.pi * hours / 12, 0); HANDS[1].rotation_euler = (0, 2 * math.pi * hours, 0)
# tênis pequeno (cópia do tênis, menor)
KSHOE = []
for o in SHOE_PARTS:
    c = o.copy(); c.data = o.data; COL.objects.link(c); c.hide_render = True; KSHOE.append(c)

# ================= luzes =================
def area(name, loc, target, size, energy, col):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = L3(col)
    o = bpy.data.objects.new(name, l); COL.objects.link(o); o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return o
def aim(o, loc, target): o.location = loc; d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
KEY = area('key', (-160, -120, 140), (-25, -45, 5), 110, 5.0e5, (1.0, 0.92, 0.8))        # janela quente pela esquerda
RIM = area('rim', (40, 60, 90), (-25, -45, 5), 50, 1.2e5, (0.8, 0.88, 1.0))
FILL = area('fill', (60, -200, 80), (-25, -45, 10), 140, 1.4e5, (0.95, 0.95, 1.0))
KL = area('kl', KID + Vector((-30, -90, 110)), KID + Vector((0, 0, 70)), 80, 0.0, (1.0, 0.95, 0.9))
KR = area('kr', KID + Vector((40, 60, 100)), KID + Vector((0, 0, 70)), 50, 0.0, (0.8, 0.88, 1.0))

# ================= câmera e render =================
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(CAM); sc.camera = CAM
CAM.data.lens = 50; CAM.data.sensor_width = 36; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 2.8; CAM.data.clip_start = 0.1; CAM.data.clip_end = 5000
def cam_set(loc, tgt, lens=None, fstop=None, focus=None):
    CAM.location = loc; d = Vector(tgt) - Vector(loc); CAM.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    CAM.data.dof.focus_distance = focus or d.length
    if lens: CAM.data.lens = lens
    if fstop: CAM.data.dof.aperture_fstop = fstop
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SPP', 16)); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 24; sc.cycles.seed = 0
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
res = os.environ.get('RES', '360x640').split('x'); sc.render.resolution_x, sc.render.resolution_y = int(res[0]), int(res[1]); sc.render.resolution_percentage = 100
sc.render.fps = 30
print('CENA OK')
