# Quintal com casa americana (pedido do Bruno: casa vista de fora, quintal com grama, a câmera desce dando zoom na grama
# até o montinho onde a toupeira já está saindo). Executado por anim.py depois de VD/MID e antes de camplan.py.
# A casa fica atrás do montinho, na direção em que a câmera olha (−VD no plano), de frente para o montinho.
import bmesh
_hd = Vector((-VD.x, -VD.y, 0.0)).normalized()                   # do montinho para a casa
HOUSE_D = 17.0                                                    # distância do montinho até a frente da casa (m)
_rot = Vector((0, 1, 0)).rotation_difference(_hd).to_matrix().to_4x4()
_org = Matrix.Translation(MOUND + _hd * HOUSE_D) @ _rot           # casa local: frente em y=0 virada para −y, fundo para +y
QCOL = []
def _q(name, me, mat):
    if isinstance(mat, str): mat = matget(mat)
    me.materials.append(mat); o = bpy.data.objects.new(name, me); COL.objects.link(o); o.matrix_world = _org; QCOL.append(o); return o
def _box(name, c, s, mat, bev=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((c[0] + v.co.x * s[0], c[1] + v.co.y * s[1], c[2] + v.co.z * s[2]))
    if bev: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=2, affect='EDGES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return _q(name, me, mat)
def _prism(name, x0, x1, y0, y1, z0, ridge_h, over, mat):
    """telhado de duas águas: cumeeira ao longo de x, beiral 'over' em volta."""
    bm = bmesh.new(); yc = (y0 + y1) / 2; X0, X1, Y0, Y1 = x0 - over, x1 + over, y0 - over, y1 + over
    zl = z0 - over * ridge_h / ((y1 - y0) / 2); t = 0.12
    pts = [(X0, Y0, zl), (X0, yc, z0 + ridge_h), (X0, Y1, zl)]
    for off in (0.0, t):
        pass
    vs = {}
    for xi, X in enumerate((X0, X1)):
        for k, (yy, zz) in enumerate(((Y0, zl), (yc, z0 + ridge_h), (Y1, zl))):
            vs[(xi, k, 0)] = bm.verts.new((X, yy, zz)); vs[(xi, k, 1)] = bm.verts.new((X, yy, zz - t))
    for a in (0, 1):
        bm.faces.new([vs[(0, a, 0)], vs[(1, a, 0)], vs[(1, a + 1, 0)], vs[(0, a + 1, 0)]])
        bm.faces.new([vs[(0, a + 1, 1)], vs[(1, a + 1, 1)], vs[(1, a, 1)], vs[(0, a, 1)]])
        for xi in (0, 1):
            f = [vs[(xi, a, 0)], vs[(xi, a + 1, 0)], vs[(xi, a + 1, 1)], vs[(xi, a, 1)]]
            bm.faces.new(f if xi else f[::-1])
    for k in (0, 2):
        f = [vs[(0, k, 0)], vs[(0, k, 1)], vs[(1, k, 1)], vs[(1, k, 0)]]; bm.faces.new(f if k == 0 else f[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return _q(name, me, mat)
def _gable(name, x, y0, y1, z0, ridge_h, mat):
    """empena triangular (parede do oitão) no lado x."""
    bm = bmesh.new(); yc = (y0 + y1) / 2
    v = [bm.verts.new((x, y0, z0)), bm.verts.new((x, y1, z0)), bm.verts.new((x, yc, z0 + ridge_h))]
    bm.faces.new(v if x > 0 else v[::-1])
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.10) if hasattr(bmesh.ops, 'solidify') else None
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return _q(name, me, mat)

# ---------------- materiais
def _siding():
    m = bpy.data.materials.new('casa_tabua'); nt = m.node_tree; N = nt.nodes; b = N['Principled BSDF']; Ln = nt.links.new
    tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.wave_profile = 'SAW'
    wv.inputs['Scale'].default_value = 1.0 / 0.16 / 1.0; wv.inputs['Distortion'].default_value = 0.0; Ln(tc.outputs['Object'], wv.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; Ln(tc.outputs['Object'], nz.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].color = (*L3((0.66, 0.73, 0.78)), 1); e[1].color = (*L3((0.74, 0.80, 0.84)), 1)
    Ln(nz.outputs['Fac'], cr.inputs[0]); Ln(cr.outputs[0], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; bp.inputs['Distance'].default_value = 0.02; Ln(wv.outputs['Fac'], bp.inputs['Height']); Ln(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.55; return m
def _shingle():
    m = bpy.data.materials.new('casa_telha'); nt = m.node_tree; N = nt.nodes; b = N['Principled BSDF']; Ln = nt.links.new
    tc = N.new('ShaderNodeTexCoord'); br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.6, 4.4, 4.4); Ln(tc.outputs['Object'], mp.inputs['Vector']); Ln(mp.outputs['Vector'], br.inputs['Vector'])
    br.inputs['Color1'].default_value = (*L3((0.25, 0.25, 0.27)), 1); br.inputs['Color2'].default_value = (*L3((0.33, 0.32, 0.33)), 1); br.inputs['Mortar'].default_value = (*L3((0.15, 0.15, 0.16)), 1)
    br.inputs['Mortar Size'].default_value = 0.012; Ln(br.outputs['Color'], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5; Ln(br.outputs['Fac'], bp.inputs['Height']); Ln(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.85; return m
def _glass():
    m = bpy.data.materials.new('casa_vidro'); b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*L3((0.18, 0.22, 0.26)), 1); b.inputs['Roughness'].default_value = 0.05; b.inputs['Specular IOR Level'].default_value = 0.9; return m
def _brick():
    m = bpy.data.materials.new('casa_tijolo'); nt = m.node_tree; N = nt.nodes; b = N['Principled BSDF']; Ln = nt.links.new
    br = N.new('ShaderNodeTexBrick'); tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (4, 4, 8)
    Ln(tc.outputs['Object'], mp.inputs['Vector']); Ln(mp.outputs['Vector'], br.inputs['Vector'])
    br.inputs['Color1'].default_value = (*L3((0.55, 0.27, 0.20)), 1); br.inputs['Color2'].default_value = (*L3((0.45, 0.22, 0.17)), 1); br.inputs['Mortar'].default_value = (*L3((0.75, 0.72, 0.68)), 1)
    Ln(br.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.9; return m
SID, SHI, GLA, BRI = _siding(), _shingle(), _glass(), _brick()
WHT = plain('casa_branco', (0.92, 0.92, 0.90), 0.45); DOOR = plain('casa_porta', (0.48, 0.10, 0.10), 0.35, coat=0.3)
SHUT = plain('casa_veneziana', (0.10, 0.14, 0.20), 0.5); CONC = plain('casa_concreto', (0.70, 0.69, 0.66), 0.85, nsc=25, nstr=0.3)

# ---------------- casa de dois andares com varanda na frente (10 x 8 m)
W2, Dp, H1, H2 = 5.0, 8.0, 0.5, 6.0                                # meia largura, fundo, base, altura das paredes
_box('casa_base', (0, Dp / 2, H1 / 2), (2 * W2 + 0.1, Dp + 0.1, H1), CONC)
_box('casa_paredes', (0, Dp / 2, H1 + (H2 - H1) / 2), (2 * W2, Dp, H2 - H1), SID)
_prism('casa_telhado', -W2, W2, 0.0, Dp, H2, 2.6, 0.45, SHI)
for sx in (-1, 1): _gable('casa_oitao%d' % sx, sx * W2, 0.0, Dp, H2, 2.6, SID)
_box('casa_chamine', (W2 - 1.2, Dp * 0.62, H2 + 1.9), (0.9, 0.7, 3.4), BRI)
_box('casa_beiral', (0, -0.05, H2 - 0.10), (2 * W2 + 0.9, 0.12, 0.22), WHT)
for sx in (-1, 1): _box('casa_canto%d' % sx, (sx * (W2 - 0.04), 0.0, H1 + (H2 - H1) / 2), (0.16, 0.16, H2 - H1), WHT)
def window(name, x, z, w=1.0, h=1.45, shutters=True):
    _box(name + '_moldura', (x, -0.04, z), (w + 0.18, 0.08, h + 0.18), WHT)
    _box(name + '_vidro', (x, -0.085, z), (w, 0.02, h), GLA)
    _box(name + '_cruz_v', (x, -0.10, z), (0.05, 0.02, h), WHT); _box(name + '_cruz_h', (x, -0.10, z), (w, 0.02, 0.05), WHT)
    _box(name + '_peitoril', (x, -0.10, z - h / 2 - 0.10), (w + 0.30, 0.16, 0.06), WHT)
    if shutters:
        for sx in (-1, 1): _box(name + '_ven%d' % sx, (x + sx * (w / 2 + 0.36), -0.06, z), (0.42, 0.05, h + 0.10), SHUT)
for i, x in enumerate((-3.4, -1.15, 1.15, 3.4)): window('jan_cima%d' % i, x, 4.45)
for i, x in enumerate((-3.4, -2.0, 2.0, 3.4)): window('jan_baixo%d' % i, x, 2.05, shutters=(abs(x) > 3))
_box('porta_moldura', (0, -0.05, H1 + 1.12), (1.25, 0.10, 2.35), WHT); _box('porta', (0, -0.10, H1 + 1.08), (0.98, 0.04, 2.15), DOOR)
_box('porta_macaneta', (0.38, -0.14, H1 + 1.0), (0.05, 0.04, 0.05), plain('casa_latao', (0.75, 0.6, 0.3), 0.3, metal=1.0))
# varanda: piso, degraus, colunas, guarda-corpo e telhadinho
PV = 2.4
_box('varanda_piso', (0, -PV / 2, H1 - 0.06), (2 * W2 - 0.6, PV, 0.12), WHT)
_box('varanda_saia', (0, -PV / 2, (H1 - 0.12) / 2), (2 * W2 - 0.7, PV - 0.1, H1 - 0.12), CONC)
for k in range(3): _box('degrau%d' % k, (0, -PV - 0.18 - k * 0.30, H1 - 0.17 - k * 0.165), (1.8, 0.32, 0.12 + (2 - k) * 0.0), CONC)
for i, x in enumerate((-W2 + 0.45, -1.2, 1.2, W2 - 0.45)): _box('coluna%d' % i, (x, -PV + 0.2, H1 + 1.35), (0.20, 0.20, 2.7), WHT, bev=0.02)
for sx in (-1, 1):
    x0, x1 = (sx * 1.2, sx * (W2 - 0.45)); xm = (x0 + x1) / 2; L_ = abs(x1 - x0)
    _box('corrimao%d' % sx, (xm, -PV + 0.2, H1 + 0.95), (L_, 0.10, 0.08), WHT); _box('rodape%d' % sx, (xm, -PV + 0.2, H1 + 0.12), (L_, 0.10, 0.06), WHT)
    for k in range(int(L_ / 0.14)): _box('balaustre%d_%d' % (sx, k), (min(x0, x1) + 0.07 + k * 0.14, -PV + 0.2, H1 + 0.53), (0.04, 0.04, 0.78), WHT)
_box('varanda_viga', (0, -PV + 0.2, H1 + 2.78), (2 * W2 - 0.6, 0.26, 0.20), WHT)
bm = bmesh.new(); X = W2 - 0.1
v = [bm.verts.new(p) for p in ((-X, -PV - 0.1, H1 + 2.88), (X, -PV - 0.1, H1 + 2.88), (X, 0.0, H1 + 3.55), (-X, 0.0, H1 + 3.55))]
bm.faces.new(v); bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.10) if hasattr(bmesh.ops, 'solidify') else None
me = bpy.data.meshes.new('varanda_telhado'); bm.to_mesh(me); bm.free(); _q('varanda_telhado', me, SHI)
# calçada até a varanda, cerca branca baixa nas laterais do terreno
_box('calcada', (0, -PV - 0.5 - 4.5, 0.004), (1.3, 9.0, 0.03), CONC)
for sx in (-1, 1):
    for k in range(30):
        y = -14.0 + k * 0.5
        _box('cerca%d_%d' % (sx, k), (sx * 9.5, y, 0.45), (0.09, 0.025, 0.9), WHT)
    _box('cerca_trilho_a%d' % sx, (sx * 9.5, -6.75, 0.30), (0.03, 15.0, 0.07), WHT); _box('cerca_trilho_b%d' % sx, (sx * 9.5, -6.75, 0.70), (0.03, 15.0, 0.07), WHT)
# arbustos de fundação na frente da varanda e duas árvores
for o in list(BUSHES):                                            # tira a cerca viva/arbustos que tampariam a casa vista do montinho
    p = o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8.0); rel = p - MOUND
    if rel.dot(_hd) > 0 and (rel - _hd * rel.dot(_hd)).length < 6.5: o.hide_render = True; PERM.add(o.name)
for o in bpy.data.objects:
    if o.name.startswith('flor'):
        rel = o.location - MOUND
        if rel.dot(_hd) > 0 and (rel - _hd * rel.dot(_hd)).length < 6.5: o.hide_render = True; PERM.add(o.name)
_loc = lambda x, y, z=0.0: _org @ Vector((x, y, z))
for i, x in enumerate((-4.2, -2.8, 2.8, 4.2)): bush('casa_arbusto%d' % i, tuple(_loc(x, -PV - 0.35)), 0.55, 'folha_cerca', 260, 0.08)
for i, (x, y, r) in enumerate(((-7.6, -3.0, 2.2), (7.8, 1.5, 2.6))):
    p = _loc(x, y); _box('tronco%d' % i, (x, y, 1.6), (0.32, 0.32, 3.2), plain('casca', (0.30, 0.23, 0.17), 0.9, nsc=60, nstr=0.6))
    bush('copa%d' % i, tuple(p + Vector((0, 0, 3.4))), r, 'folha_clara', 900, 0.20)
# gramado até a casa (chão + grama em pelo mais rala longe da câmera)
GCH = bpy.data.materials.new('gramado_chao'); _n = GCH.node_tree.nodes; _b = _n['Principled BSDF']; _nz = _n.new('ShaderNodeTexNoise'); _nz.inputs['Scale'].default_value = 6.0
_cr = _n.new('ShaderNodeValToRGB'); _e = _cr.color_ramp.elements; _e[0].color = (*L3((0.20, 0.30, 0.10)), 1); _e[1].color = (*L3((0.30, 0.42, 0.15)), 1)
GCH.node_tree.links.new(_nz.outputs['Fac'], _cr.inputs[0]); GCH.node_tree.links.new(_cr.outputs[0], _b.inputs['Base Color']); _b.inputs['Roughness'].default_value = 0.9
_g = grid('gramado_casa', -14, 14, -HOUSE_D - 6, 6, 28, 30, lambda x, y: 0.0, 'gramado_chao'); _g.matrix_world = _org; _g.location.z -= 0.004
# o chão de terra do mundo A vira gramado longe do montinho (perto dele continua a terra aprovada entre as folhas)
_cm = matget('terra_gramado').copy(); _cm.name = 'chao_misto'; _nt = _cm.node_tree; _N = _nt.nodes
_pb = [n for n in _N if n.type == 'BSDF_PRINCIPLED'][0]; _lk = _pb.inputs['Base Color'].links
_mx = _N.new('ShaderNodeMix'); _mx.data_type = 'RGBA'
if _lk: _nt.links.new(_lk[0].from_socket, _mx.inputs[6])
else: _mx.inputs[6].default_value = _pb.inputs['Base Color'].default_value
_mx.inputs[7].default_value = (*L3((0.22, 0.38, 0.10)), 1)
_tc = _N.new('ShaderNodeTexCoord'); _vl = _N.new('ShaderNodeVectorMath'); _vl.operation = 'LENGTH'
_sub = _N.new('ShaderNodeVectorMath'); _sub.operation = 'SUBTRACT'; _sub.inputs[1].default_value = tuple(MOUND)
_nt.links.new(_tc.outputs['Object'], _sub.inputs[0]); _nt.links.new(_sub.outputs[0], _vl.inputs[0])
_mr = _N.new('ShaderNodeMapRange'); _mr.inputs['From Min'].default_value = 0.45; _mr.inputs['From Max'].default_value = 0.85; _mr.interpolation_type = 'SMOOTHSTEP'
_nt.links.new(_vl.outputs['Value'], _mr.inputs['Value']); _nt.links.new(_mr.outputs['Result'], _mx.inputs['Factor'])
_nt.links.new(_mx.outputs[2], _pb.inputs['Base Color'])
GROUND.data.materials[0] = _cm
# gramado único e uniforme do montinho até a varanda (sem faixas de densidade diferente), sem grama na calçada.
# A grama longe do mundo A sai (o gramado novo cobre o fundo dos planos de perto com a mesma grama).
GRASS_FAR.hide_render = True; PERM.add(GRASS_FAR.name)
_src = open(os.path.join(HERE, 'mundo_a.py')).read(); _i = _src.index('def hair_patch'); _j = _src.index('\nGRASS_NEAR', _i)
exec(_src[_i:_j].replace('def hair_patch', 'def hair_patch_fino').replace('int(sx * 8)', 'int(sx * 24)').replace('int(sy * 8)', 'int(sy * 24)'))   # malha 3x mais fina: o buraco do montinho fica redondo
GQ = hair_patch_fino('grama_quintal', 0.0, -(HOUSE_D + PV) / 2 - 1.5, 12.5, (HOUSE_D - PV) / 2 + 4.0, 90000, 0.07, 7, 'grama', rr=0.0013,
                avoid=(0.0, -HOUSE_D, 1.42), seed=31)
_vg = GQ.vertex_groups['dens']
for v in GQ.data.vertices:                                        # calçada: densidade zero (com 12 cm de borda)
    if abs(v.co.x) < 0.80 and -PV - 0.5 - 9.0 < v.co.y < -PV + 0.2: _vg.add([v.index], 0.0, 'REPLACE')
GQ.matrix_world = _org; GQ.data.materials[0] = _cm
# emenda sem degrau entre a grama densa do montinho (quadrado de 1,4 m) e o gramado: uma some aos poucos enquanto a outra entra
def _sq(p): return math.hypot(p.x - MOUND.x, p.y - MOUND.y)   # redondo (sem quadrado)
for v in GQ.data.vertices:
    p = _org @ v.co
    _vg.add([v.index], sstep(0.30, 0.45, _sq(p)) * (0.0 if abs(v.co.x) < 0.80 and -PV - 0.5 - 9.0 < v.co.y < -PV + 0.2 else 1.0), 'REPLACE')   # sem o buraco redondo do avoid
_vn = GRASS_NEAR.vertex_groups['dens']
for v in GRASS_NEAR.data.vertices:
    p = GRASS_NEAR.matrix_world @ v.co
    try: w0 = _vn.weight(v.index)
    except RuntimeError: w0 = 1.0
    _vn.add([v.index], w0 * (1.0 - sstep(0.40, 0.75, _sq(p))), 'REPLACE')
# céu que a câmera vê: azul claro com nuvens altas (a luz do mundo continua a da manhã nublada aprovada)
_wn = sc.world.node_tree; _W = _wn.nodes; _out = [n for n in _W if n.type == 'OUTPUT_WORLD'][0]; _old = _out.inputs[0].links[0].from_socket
_tcs = _W.new('ShaderNodeTexCoord'); _sp = _W.new('ShaderNodeSeparateXYZ'); _wn.links.new(_tcs.outputs['Generated'], _sp.inputs[0])
_ramp = _W.new('ShaderNodeValToRGB'); _re = _ramp.color_ramp.elements
_re[0].position = 0.50; _re[0].color = (*L3((0.80, 0.86, 0.92)), 1); _re[1].position = 0.62; _re[1].color = (*L3((0.52, 0.68, 0.88)), 1)
_wn.links.new(_sp.outputs[2], _ramp.inputs[0])
_cl = _W.new('ShaderNodeTexNoise'); _cl.inputs['Scale'].default_value = 3.5; _cl.inputs['Detail'].default_value = 6.0; _wn.links.new(_tcs.outputs['Generated'], _cl.inputs['Vector'])
_clr = _W.new('ShaderNodeMapRange'); _clr.inputs['From Min'].default_value = 0.50; _clr.inputs['From Max'].default_value = 0.68; _wn.links.new(_cl.outputs['Fac'], _clr.inputs['Value'])
_mxs = _W.new('ShaderNodeMix'); _mxs.data_type = 'RGBA'; _wn.links.new(_clr.outputs['Result'], _mxs.inputs['Factor'])
_wn.links.new(_ramp.outputs[0], _mxs.inputs[6]); _mxs.inputs[7].default_value = (*L3((0.95, 0.96, 0.97)), 1)
_bgc = _W.new('ShaderNodeBackground'); _bgc.inputs['Strength'].default_value = 1.15; _wn.links.new(_mxs.outputs[2], _bgc.inputs[0])
_lp = _W.new('ShaderNodeLightPath'); _ms = _W.new('ShaderNodeMixShader')
_flag = _W.new('ShaderNodeValue'); _flag.name = 'ceu_camera'; _flag.outputs[0].default_value = 1.0
_fm = _W.new('ShaderNodeMath'); _fm.operation = 'MULTIPLY'; _wn.links.new(_lp.outputs['Is Camera Ray'], _fm.inputs[0]); _wn.links.new(_flag.outputs[0], _fm.inputs[1])
_wn.links.new(_fm.outputs[0], _ms.inputs[0]); _wn.links.new(_old, _ms.inputs[1]); _wn.links.new(_bgc.outputs[0], _ms.inputs[2])
_wn.links.new(_ms.outputs[0], _out.inputs[0])
_set_world0 = set_world
def set_world(w):                                                 # o céu azul só no mundo A (o quintal); C e D ficam como estavam
    _set_world0(w); _flag.outputs[0].default_value = 1.0 if w in ('A', 'E') else 0.0
print('QUINTAL OK', tuple(round(c, 2) for c in _hd), 'objetos', len(QCOL))
GRASS_NEAR.data.materials[0] = _cm                                 # chão sob a grama fina também verde fora do montinho
for _o in (GRASS_NEAR, GQ): _o.show_instancer_for_render = False      # só a grama aparece; a malha-base fica invisível (sem quadrado no gramado)
_st = GRASS_NEAR.particle_systems[0].settings; _st.count = 1000   # mesma densidade de antes perto do montinho (a área com grama fina encolheu de 7,5 para ~0,7 m²)
bpy.context.view_layer.update()
GRASS_NEAR.hide_render = True; PERM.add(GRASS_NEAR.name)          # a grama fina do montinho sai: o gramado único chega até a terra (sem mancha quadrada)
# grama mais cheia perto do montinho (mesma grama do gramado, só mais densa, sumindo aos poucos até 2,8 m — redonda, sem emenda)
GM = hair_patch_fino('grama_montinho', 0.0, -HOUSE_D, 3.0, 3.0, 11000, 0.07, 7, 'grama', rr=0.0013, avoid=(0.0, -HOUSE_D, 0.3), seed=41)
_vm = GM.vertex_groups['dens']
for v in GM.data.vertices:
    r = math.hypot(v.co.x, v.co.y + HOUSE_D); _vm.add([v.index], sstep(0.28, 0.36, r) * (1.0 - sstep(0.5, 1.4, r)), 'REPLACE')
GM.matrix_world = _org; GM.data.materials[0] = _cm; GM.show_instancer_for_render = False
_mr.inputs['From Min'].default_value = 0.33; _mr.inputs['From Max'].default_value = 0.55   # terra solta só colada no montinho
